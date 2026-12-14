#!/usr/bin/env python3
"""Asset Review for Spin Rivals: track generated art, review it, and feed the lessons back
into the style guide (../Styleguide).

Every asset is a folder:  assets/<asset-id>/asset.json  +  assets/<asset-id>/generations/<gen>.<ext>

Commands:
  python review.py new <id> --name "SPIN button" --type ui --section prompt-library.md --by NAME
  python review.py add <id> <image> --prompt-version v1 --tool "Nano Banana" --by NAME
                        [--prompt "..." | --prompt-file FILE] [--notes "..."]
  python review.py review <id> <gen> approve|reject|pending [--notes "..."] [--issues a,b] [--reviewer NAME]
  python review.py status [<id>]
  python review.py feedback [--dry-run]           collect open review notes into feedback/<report>.md
  python review.py applied <report> --summary "what changed in the style guide"
  python review.py selfcheck                     validate every asset.json
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FEEDBACK = ROOT / "feedback"
STYLEGUIDE = ROOT.parent / "Styleguide"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"}
VERDICTS = ("pending", "approved", "rejected", "superseded")

TYPES = {
    "ui": "UI element",
    "unit": "Unit",
    "ruler": "Ruler avatar",
    "environment": "Environment",
    "prop": "Prop",
    "vfx": "VFX",
    "screen": "Full screen",
    "other": "Other",
}

# Issue tags a reviewer can put on a generation. Each points at the style guide section that should
# be made clearer when the tag keeps coming back.
ISSUES = {
    "off-style": ("Off style", "core-visual-rules.md"),
    "proportions": ("Proportions / silhouette", "character-style.md"),
    "face": ("Face / expression", "character-style.md"),
    "palette": ("Colours / palette", "materials-and-color.md"),
    "outline-shading": ("Outline / shading", "core-visual-rules.md"),
    "readability": ("Not readable small", "core-visual-rules.md"),
    "composition": ("Framing / layout", "prompt-library.md"),
    "background": ("Wrong background", "prompt-library.md"),
    "text": ("Text / lettering", "ui-and-feedback.md"),
    "environment": ("Environment look", "environment-style.md"),
    "vfx": ("Effects baked in / VFX", "vfx-and-motion.md"),
    "originality": ("Too close to another game", "what-to-avoid.md"),
    "technical": ("Technical spec", "technical-spec.md"),
    "prompt-ignored": ("Prompt instruction ignored", "prompt-library.md"),
}


def today():
    return dt.date.today().isoformat()


def die(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------- storage

def asset_dir(asset_id):
    if not ID_RE.match(asset_id or ""):
        die(f"bad asset id {asset_id!r}: use lowercase letters, digits and dashes")
    return ASSETS / asset_id


def load_asset(asset_id):
    path = asset_dir(asset_id) / "asset.json"
    if not path.exists():
        die(f"no asset {asset_id!r} (create it with: python review.py new {asset_id} ...)")
    return json.loads(path.read_text(encoding="utf-8"))


def save_asset(asset):
    path = asset_dir(asset["id"]) / "asset.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asset, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def all_assets():
    if not ASSETS.exists():
        return []
    out = []
    for p in sorted(ASSETS.glob("*/asset.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            print(f"WARNING: {p} is not valid JSON ({e})", file=sys.stderr)
    return out


def find_gen(asset, gen_id):
    for g in asset["generations"]:
        if g["id"] == gen_id:
            return g
    die(f"asset {asset['id']!r} has no generation {gen_id!r}")


def derived_status(asset):
    """waiting (no art) / in-review (a take awaits review) / approved / needs-work (all rejected)."""
    if asset.get("retired"):
        return "retired"
    gens = asset.get("generations", [])
    if asset.get("approvedGeneration"):
        return "approved"
    if not gens:
        return "waiting"
    if any(g["verdict"] == "pending" for g in gens):
        return "in-review"
    return "needs-work"


# ---------------------------------------------------------------- actions

def new_asset(asset_id, name, type_, section, by, description=""):
    if (asset_dir(asset_id) / "asset.json").exists():
        die(f"asset {asset_id!r} already exists")
    if type_ not in TYPES:
        die(f"type must be one of: {', '.join(TYPES)}")
    asset = {
        "id": asset_id,
        "name": name,
        "type": type_,
        "styleGuide": section or "",
        "description": description,
        "requestedBy": by or "",
        "created": today(),
        "approvedGeneration": None,
        "generations": [],
    }
    save_asset(asset)
    return asset


def add_generation(asset_id, image, prompt_version, tool, by, prompt="", notes=""):
    asset = load_asset(asset_id)
    src = Path(image)
    if not src.is_file():
        die(f"image not found: {image}")
    if src.suffix.lower() not in IMAGE_EXT:
        die(f"unsupported image type {src.suffix} (use {', '.join(sorted(IMAGE_EXT))})")
    n = 1 + max([int(g["id"][1:]) for g in asset["generations"]] or [0])
    gen_id = f"g{n:03d}"
    dest = asset_dir(asset_id) / "generations" / (gen_id + src.suffix.lower())
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    gen = {
        "id": gen_id,
        "file": f"generations/{dest.name}",
        "promptVersion": prompt_version or "",
        "tool": tool or "",
        "createdBy": by or "",
        "created": today(),
        "prompt": prompt or "",
        "creatorNotes": notes or "",
        "verdict": "pending",
        "reviewer": "",
        "reviewed": "",
        "notes": "",
        "issues": [],
        "feedback": None,
    }
    asset["generations"].append(gen)
    save_asset(asset)
    return asset, gen


def set_verdict(asset_id, gen_id, verdict, notes=None, issues=None, reviewer=""):
    if verdict not in ("pending", "approved", "rejected"):
        die("verdict must be approve, reject or pending")
    bad = [i for i in (issues or []) if i not in ISSUES]
    if bad:
        die(f"unknown issue tag(s) {bad}; known: {', '.join(ISSUES)}")
    asset = load_asset(asset_id)
    gen = find_gen(asset, gen_id)

    if verdict == "approved":
        prev = asset.get("approvedGeneration")
        if prev and prev != gen_id:
            find_gen(asset, prev)["verdict"] = "superseded"
        asset["approvedGeneration"] = gen_id
    elif asset.get("approvedGeneration") == gen_id:
        asset["approvedGeneration"] = None

    gen["verdict"] = verdict
    if notes is not None:
        gen["notes"] = notes.strip()
    if issues is not None:
        gen["issues"] = list(dict.fromkeys(issues))
    gen["reviewer"] = reviewer or gen.get("reviewer", "")
    gen["reviewed"] = today() if verdict != "pending" else ""
    # A reviewed take with something to say is a lesson for the style guide, until a report picks it up.
    has_lesson = verdict in ("approved", "rejected") and (gen["notes"] or gen["issues"])
    if has_lesson and gen.get("feedback") in (None, "open"):
        gen["feedback"] = "open"
    elif not has_lesson and gen.get("feedback") == "open":
        gen["feedback"] = None
    save_asset(asset)
    return asset, gen


# ---------------------------------------------------------------- feedback loop

def open_lessons(assets=None):
    lessons = []
    for a in assets if assets is not None else all_assets():
        for g in a["generations"]:
            if g.get("feedback") == "open":
                lessons.append((a, g))
    return lessons


def section_title(md_file):
    path = STYLEGUIDE / md_file
    if path.exists():
        m = re.search(r"^title:\s*(.+)$", path.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1).strip()
    return md_file


def next_report_id():
    FEEDBACK.mkdir(exist_ok=True)
    base = today()
    n = 1
    while (FEEDBACK / f"{base}-{n}.md").exists():
        n += 1
    return f"{base}-{n}"


def build_report(report_id, lessons):
    fixes, keeps = {}, []
    for a, g in lessons:
        if g["verdict"] == "rejected":
            files = sorted({ISSUES[i][1] for i in g["issues"]}) or [a.get("styleGuide") or "prompt-library.md"]
            for f in files:
                fixes.setdefault(f.split("#")[0], []).append((a, g))
        else:
            keeps.append((a, g))

    def line(a, g):
        tags = ", ".join(ISSUES[i][0] for i in g["issues"]) or "no tag"
        note = g["notes"].replace("\n", " ") or "(no notes)"
        return (f"- **{a['name']}** `{a['id']}/{g['id']}` (prompt {g['promptVersion'] or '?'}, "
                f"{g['tool'] or 'tool ?'}; {tags}): {note}")

    out = [
        "---",
        f"report: {report_id}",
        "status: open",
        f"created: {today()}",
        f"lessons: {len(lessons)}",
        "---",
        "",
        f"# Feedback report {report_id}",
        "",
        f"{len(lessons)} reviewed generation(s) across {len({a['id'] for a, _ in lessons})} asset(s).",
        "Work through each style guide section below: make the rule or prompt that let the problem",
        "through clearer, then fill in *Changes made to the style guide* and run",
        f"`python review.py applied {report_id} --summary \"...\"`.",
        "",
        "## What to fix, by style guide section",
        "",
    ]
    if not fixes:
        out += ["Nothing rejected in this batch.", ""]
    for f in sorted(fixes):
        out += [f"### {section_title(f)} (`Styleguide/{f}`)", ""]
        out += [line(a, g) for a, g in fixes[f]] + [""]
    out += ["## What worked (keep doing)", ""]
    out += [line(a, g) for a, g in keeps] or ["Nothing noted on approved takes."]
    out += ["", "## Changes made to the style guide", "", "- [ ] (file, what changed, which lessons it answers)", ""]
    return "\n".join(out)


def run_feedback(dry_run=False):
    assets = all_assets()
    lessons = open_lessons(assets)
    if not lessons:
        print("No open feedback: every review note has already been fed back into the style guide.")
        return None
    report_id = next_report_id()
    text = build_report(report_id, lessons)
    if dry_run:
        print(text)
        return None
    (FEEDBACK / f"{report_id}.md").write_text(text, encoding="utf-8")
    touched = {a["id"]: a for a, _ in lessons}
    for a, g in lessons:
        g["feedback"] = report_id
    for a in touched.values():
        save_asset(a)
    print(f"Wrote feedback/{report_id}.md ({len(lessons)} lessons). Apply it to the style guide, then run:")
    print(f'  python review.py applied {report_id} --summary "..."')
    return report_id


def mark_applied(report_id, summary):
    path = FEEDBACK / f"{report_id}.md"
    if not path.exists():
        die(f"no report {report_id!r} in feedback/")
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"^status:\s*\w+$", "status: applied", text, count=1, flags=re.M)
    text = re.sub(r"^(created: .+)$", r"\1\napplied: " + today(), text, count=1, flags=re.M)
    text = text.replace("- [ ] (file, what changed, which lessons it answers)\n", "")
    text = text.rstrip() + "\n" + "\n".join("- " + s.strip() for s in summary.split(";") if s.strip()) + "\n"
    path.write_text(text, encoding="utf-8")
    print(f"Report {report_id} marked as applied.")


def list_reports():
    out = []
    if FEEDBACK.exists():
        for p in sorted(FEEDBACK.glob("*.md"), reverse=True):
            head = p.read_text(encoding="utf-8").split("---")[1] if p.read_text(encoding="utf-8").startswith("---") else ""
            meta = dict(re.findall(r"^(\w+):\s*(.*)$", head, re.M))
            out.append({"id": p.stem, "file": f"feedback/{p.name}", "status": meta.get("status", "open"),
                        "created": meta.get("created", ""), "applied": meta.get("applied", ""),
                        "lessons": int(meta.get("lessons", 0) or 0)})
    return out


# ---------------------------------------------------------------- checks

def selfcheck():
    problems = []
    for a in all_assets():
        where = f"assets/{a.get('id')}"
        if not ID_RE.match(a.get("id", "")):
            problems.append(f"{where}: bad id")
        if a.get("type") not in TYPES:
            problems.append(f"{where}: unknown type {a.get('type')!r}")
        approved = [g["id"] for g in a.get("generations", []) if g.get("verdict") == "approved"]
        if len(approved) > 1:
            problems.append(f"{where}: more than one approved generation {approved}")
        if a.get("approvedGeneration") not in (None, *approved):
            problems.append(f"{where}: approvedGeneration {a.get('approvedGeneration')} is not approved")
        sg = (a.get("styleGuide") or "").split("#")[0]
        if sg and not (STYLEGUIDE / sg).exists():
            problems.append(f"{where}: style guide section {sg} not found")
        for g in a.get("generations", []):
            if g.get("verdict") not in VERDICTS:
                problems.append(f"{where}/{g.get('id')}: bad verdict {g.get('verdict')!r}")
            if not (ASSETS / a["id"] / g.get("file", "")).exists():
                problems.append(f"{where}/{g.get('id')}: image {g.get('file')} missing")
            for i in g.get("issues", []):
                if i not in ISSUES:
                    problems.append(f"{where}/{g['id']}: unknown issue tag {i!r}")
    for i, (_, f) in ISSUES.items():
        if not (STYLEGUIDE / f).exists():
            problems.append(f"issue tag {i}: style guide file {f} not found")
    for p in problems:
        print("PROBLEM: " + p)
    print("selfcheck: OK" if not problems else f"selfcheck: {len(problems)} problem(s)")
    return not problems


def print_status(asset_id=None):
    assets = [load_asset(asset_id)] if asset_id else all_assets()
    for a in assets:
        gens = a["generations"]
        counts = {v: sum(g["verdict"] == v for g in gens) for v in VERDICTS}
        print(f"{a['id']:<28} {derived_status(a):<11} {len(gens):>3} takes  "
              f"{counts['approved']} approved  {counts['rejected']} rejected  {counts['pending']} pending"
              + (f"  -> {a['approvedGeneration']}" if a.get("approvedGeneration") else ""))
        if asset_id:
            for g in gens:
                print(f"  {g['id']}  {g['verdict']:<10} {g['promptVersion']:<4} {g['tool']:<14} "
                      f"{','.join(g['issues'])}  {g['notes'][:60]}")
    print(f"Open lessons for the style guide: {len(open_lessons())}")


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("new", help="register a new asset")
    p.add_argument("id")
    p.add_argument("--name", required=True)
    p.add_argument("--type", required=True, choices=list(TYPES))
    p.add_argument("--section", default="", help="style guide file (and #anchor) the asset was made from")
    p.add_argument("--description", default="")
    p.add_argument("--by", default="")

    p = sub.add_parser("add", help="add a generation (image) to an asset")
    p.add_argument("id")
    p.add_argument("image")
    p.add_argument("--prompt-version", default="")
    p.add_argument("--tool", default="")
    p.add_argument("--by", default="")
    p.add_argument("--prompt", default="")
    p.add_argument("--prompt-file")
    p.add_argument("--notes", default="")

    p = sub.add_parser("review", help="approve, reject or reset a generation")
    p.add_argument("id")
    p.add_argument("gen")
    p.add_argument("verdict", choices=["approve", "reject", "pending"])
    p.add_argument("--notes")
    p.add_argument("--issues", help="comma-separated tags: " + ", ".join(ISSUES))
    p.add_argument("--reviewer", default="")

    p = sub.add_parser("status")
    p.add_argument("id", nargs="?")

    p = sub.add_parser("feedback", help="collect open review notes into a report for the style guide")
    p.add_argument("--dry-run", action="store_true")

    p = sub.add_parser("applied", help="mark a feedback report as applied to the style guide")
    p.add_argument("report")
    p.add_argument("--summary", required=True, help="what changed; separate items with ;")

    sub.add_parser("selfcheck")

    a = ap.parse_args(argv)
    if a.cmd == "new":
        new_asset(a.id, a.name, a.type, a.section, a.by, a.description)
        print(f"Created assets/{a.id}/asset.json")
    elif a.cmd == "add":
        prompt = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else a.prompt
        _, g = add_generation(a.id, a.image, a.prompt_version, a.tool, a.by, prompt, a.notes)
        print(f"Added {a.id}/{g['id']} ({g['file']}), awaiting review")
    elif a.cmd == "review":
        verdict = {"approve": "approved", "reject": "rejected", "pending": "pending"}[a.verdict]
        issues = [s.strip() for s in a.issues.split(",") if s.strip()] if a.issues is not None else None
        set_verdict(a.id, a.gen, verdict, a.notes, issues, a.reviewer)
        print(f"{a.id}/{a.gen} -> {verdict}")
    elif a.cmd == "status":
        print_status(a.id)
    elif a.cmd == "feedback":
        run_feedback(a.dry_run)
    elif a.cmd == "applied":
        mark_applied(a.report, a.summary)
    elif a.cmd == "selfcheck":
        return 0 if selfcheck() else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
