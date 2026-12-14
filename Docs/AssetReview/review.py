#!/usr/bin/env python3
"""Asset Review for Spin Rivals: track generated art, review it, and feed the lessons back
into the style guide (../Styleguide).

Everything is markdown, one folder per asset:
    assets/<asset-id>/asset.md          what the asset is (name, type, style guide section, approved take)
    assets/<asset-id>/<gen>.md          one file per generation: who made it, how, the prompt, the review
    assets/<asset-id>/<gen>.png         the generation's image (same name as its .md)
Templates are in templates/. Any .md dropped in an asset folder shows up on the review page.

Commands:
  python review.py new <id> --name "SPIN button" --type ui --section prompt-library.md --by NAME
  python review.py add <id> <image> --prompt-version v1 --tool "Nano Banana" --creator-type agent
                        --creator-name "Claude Code" [--agent-model claude-opus-5-5] [--requested-by NAME]
                        [--prompt "..." | --prompt-file FILE] [--notes "..."] [--attachments a.png,b.png]
  python review.py review <id> <gen> approve|reject|pending [--notes "..."] [--issues a,b] [--reviewer NAME]
  python review.py status [<id>]
  python review.py feedback [--dry-run]           collect open review notes into feedback/<report>.md
  python review.py applied <report> --summary "what changed in the style guide"
  python review.py sheet-sync                     push every generation to the Google Sheet (sheet.json)
  python review.py sheet-test                     check the Google Sheet connection
  python review.py selfcheck                      validate every asset and generation file
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
FEEDBACK = ROOT / "feedback"
STYLEGUIDE = ROOT.parent / "Styleguide"
SHEET_CONFIG = ROOT / "sheet.json"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
GEN_RE = re.compile(r"^g(\d{3,})$")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif")
VERDICTS = ("pending", "approved", "rejected", "superseded")
CREATOR_TYPES = ("agent", "human")

# Asset types: label and colour. The review page draws its legend from this list.
TYPES = {
    "ui": ("UI element", "#0071e3"),
    "unit": ("Unit", "#e5484d"),
    "ruler": ("Ruler avatar", "#8e4ec6"),
    "environment": ("Environment", "#30a46c"),
    "prop": ("Prop", "#c2702a"),
    "vfx": ("VFX", "#d6409f"),
    "screen": ("Full screen", "#0d9488"),
    "other": ("Other", "#8b8d98"),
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

ASSET_FIELDS = ["asset", "name", "type", "style_guide", "requested_by", "created", "approved", "example", "retired"]
GEN_FIELDS = ["generation", "asset", "asset_type", "image", "created", "creator_type", "creator_name", "agent_model",
              "requested_by", "tool", "prompt_version", "attachments", "verdict", "reviewer", "reviewed", "issues",
              "feedback"]
GEN_SECTIONS = ["Prompt", "Creator notes", "Review notes"]


def today():
    return dt.date.today().isoformat()


class ReviewError(Exception):
    pass


def die(msg):
    raise ReviewError(msg)


# ---------------------------------------------------------------- markdown files

def read_doc(path):
    """Frontmatter (flat `key: value` lines) and body of a markdown file."""
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if m:
        body = text[m.end():]
        for line in m.group(1).splitlines():
            kv = re.match(r"^([A-Za-z_][\w-]*)\s*:\s?(.*)$", line)
            if kv:
                meta[kv.group(1).lower()] = kv.group(2).strip()
    return meta, body


def write_doc(path, meta, order, body):
    keys = order + [k for k in meta if k not in order]
    lines = ["---"] + [f"{k}: {'' if meta.get(k) is None else meta.get(k)}".rstrip() for k in keys] + ["---", ""]
    path.write_text("\n".join(lines) + body.strip() + "\n", encoding="utf-8")


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()


def get_section(body, title):
    m = re.search(r"^##\s+" + re.escape(title) + r"\s*$(.*?)(?=^##\s|\Z)", body, re.M | re.S | re.I)
    return strip_comments(m.group(1)) if m else ""


def set_section(body, title, text):
    block = f"## {title}\n\n{text.strip()}\n\n" if text.strip() else f"## {title}\n\n"
    pat = re.compile(r"^##\s+" + re.escape(title) + r"\s*$.*?(?=^##\s|\Z)", re.M | re.S | re.I)
    if pat.search(body):
        return pat.sub(lambda _: block, body, count=1)
    return body.rstrip() + "\n\n" + block


def unfence(text):
    m = re.match(r"^```[\w-]*\n(.*?)\n?```$", text.strip(), re.S)
    return m.group(1).strip() if m else text.strip()


def as_list(value):
    return [s.strip() for s in (value or "").split(",") if s.strip()]


# ---------------------------------------------------------------- loading

def asset_dir(asset_id):
    if not ID_RE.match(asset_id or ""):
        die(f"bad asset id {asset_id!r}: use lowercase letters, digits and dashes")
    return ASSETS / asset_id


def gen_from_md(path, asset_id):
    meta, body = read_doc(path)
    gid = meta.get("generation") or path.stem
    image = meta.get("image") or next((path.stem + e for e in IMAGE_EXT if (path.parent / (path.stem + e)).exists()), "")
    return {
        "id": gid,
        "asset": meta.get("asset") or asset_id,
        "assetType": meta.get("asset_type", ""),
        "file": image,
        "md": path.name,
        "created": meta.get("created", ""),
        "creatorType": meta.get("creator_type", "").lower(),
        "creatorName": meta.get("creator_name", ""),
        "agentModel": meta.get("agent_model", ""),
        "requestedBy": meta.get("requested_by", ""),
        "tool": meta.get("tool", ""),
        "promptVersion": meta.get("prompt_version", ""),
        "attachments": as_list(meta.get("attachments")),
        "verdict": (meta.get("verdict") or "pending").lower(),
        "reviewer": meta.get("reviewer", ""),
        "reviewed": meta.get("reviewed", ""),
        "issues": as_list(meta.get("issues")),
        "feedback": meta.get("feedback") or None,
        "prompt": unfence(get_section(body, "Prompt")),
        "creatorNotes": get_section(body, "Creator notes"),
        "notes": get_section(body, "Review notes"),
        "_extra": {k: v for k, v in meta.items() if k not in GEN_FIELDS},
    }


def save_gen(asset_id, g):
    path = asset_dir(asset_id) / (g.get("md") or g["id"] + ".md")
    body = read_doc(path)[1] if path.exists() else ""
    meta = {
        "generation": g["id"], "asset": asset_id, "asset_type": g.get("assetType", ""), "image": g.get("file", ""),
        "created": g.get("created", ""), "creator_type": g.get("creatorType", ""),
        "creator_name": g.get("creatorName", ""), "agent_model": g.get("agentModel", ""),
        "requested_by": g.get("requestedBy", ""), "tool": g.get("tool", ""),
        "prompt_version": g.get("promptVersion", ""), "attachments": ", ".join(g.get("attachments", [])),
        "verdict": g.get("verdict", "pending"), "reviewer": g.get("reviewer", ""), "reviewed": g.get("reviewed", ""),
        "issues": ", ".join(g.get("issues", [])), "feedback": g.get("feedback") or "",
        **g.get("_extra", {}),
    }
    if not path.exists():
        body = (f"# {g['id']}\n\n"
                + "".join(f"## {s}\n\n" for s in GEN_SECTIONS))
        if g.get("prompt"):
            body = set_section(body, "Prompt", "```text\n" + g["prompt"].strip() + "\n```")
        if g.get("creatorNotes"):
            body = set_section(body, "Creator notes", g["creatorNotes"])
    body = set_section(body, "Review notes", g.get("notes", ""))
    write_doc(path, meta, GEN_FIELDS, body)


def gen_sort_key(g):
    m = GEN_RE.match(g["id"])
    return (0, int(m.group(1)), "") if m else (1, 0, g["created"] + g["id"])


def load_asset(asset_id, must_exist=True):
    folder = asset_dir(asset_id)
    if not folder.is_dir():
        if must_exist:
            die(f"no asset {asset_id!r} (create it with: python review.py new {asset_id} ...)")
        return None
    meta, body = read_doc(folder / "asset.md") if (folder / "asset.md").exists() else ({}, "")
    gens = sorted((gen_from_md(p, asset_id) for p in folder.glob("*.md")
                   if p.name.lower() != "asset.md" and not p.name.startswith("_")), key=gen_sort_key)
    a = {
        "id": asset_id,
        "registered": (folder / "asset.md").exists(),
        "name": meta.get("name") or asset_id.replace("-", " ").capitalize(),
        "type": meta.get("type") or next((g["assetType"] for g in gens if g["assetType"]), "other"),
        "styleGuide": meta.get("style_guide", ""),
        "requestedBy": meta.get("requested_by", ""),
        "created": meta.get("created", ""),
        "approvedGeneration": meta.get("approved") or None,
        "example": meta.get("example", "").lower() == "true",
        "retired": meta.get("retired", "").lower() == "true",
        "description": strip_comments(re.sub(r"^#\s.*$", "", body, count=1, flags=re.M)),
        "generations": gens,
        "_extra": {k: v for k, v in meta.items() if k not in ASSET_FIELDS},
    }
    # the approved take is whichever generation file says so, if asset.md is out of date
    if not a["approvedGeneration"]:
        a["approvedGeneration"] = next((g["id"] for g in gens if g["verdict"] == "approved"), None)
    return a


def save_asset_md(a):
    path = asset_dir(a["id"]) / "asset.md"
    body = read_doc(path)[1] if path.exists() else f"# {a['name']}\n\n{a.get('description', '')}\n"
    meta = {"asset": a["id"], "name": a["name"], "type": a["type"], "style_guide": a.get("styleGuide", ""),
            "requested_by": a.get("requestedBy", ""), "created": a.get("created", ""),
            "approved": a.get("approvedGeneration") or "",
            "example": "true" if a.get("example") else "", "retired": "true" if a.get("retired") else "",
            **a.get("_extra", {})}
    write_doc(path, {k: v for k, v in meta.items() if v != "" or k in ("approved",)}, ASSET_FIELDS, body)


def all_assets():
    if not ASSETS.exists():
        return []
    return [load_asset(p.name) for p in sorted(ASSETS.iterdir()) if p.is_dir() and ID_RE.match(p.name)]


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


def public(obj):
    """Copy without the private _keys, for JSON output."""
    if isinstance(obj, dict):
        return {k: public(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [public(v) for v in obj]
    return obj


# ---------------------------------------------------------------- actions

def new_asset(asset_id, name, type_, section, by, description="", example=False):
    if (asset_dir(asset_id) / "asset.md").exists():
        die(f"asset {asset_id!r} already exists")
    if type_ not in TYPES:
        die(f"type must be one of: {', '.join(TYPES)}")
    asset_dir(asset_id).mkdir(parents=True, exist_ok=True)
    a = {"id": asset_id, "name": name, "type": type_, "styleGuide": section or "", "requestedBy": by or "",
         "created": today(), "approvedGeneration": None, "example": example, "description": description}
    save_asset_md(a)
    return load_asset(asset_id)


def add_generation(asset_id, image, prompt_version, tool, creator_type, creator_name, agent_model="",
                   requested_by="", prompt="", notes="", attachments=()):
    a = load_asset(asset_id)
    if not a["registered"]:
        die(f"asset {asset_id!r} has no asset.md; create it with: python review.py new {asset_id} ...")
    if creator_type not in CREATOR_TYPES:
        die("--creator-type must be agent or human")
    if not creator_name:
        die("--creator-name is required (the person's name, or the agent's name)")
    src = Path(image)
    if not src.is_file():
        die(f"image not found: {image}")
    if src.suffix.lower() not in IMAGE_EXT:
        die(f"unsupported image type {src.suffix} (use {', '.join(IMAGE_EXT)})")
    nums = [int(m.group(1)) for g in a["generations"] if (m := GEN_RE.match(g["id"]))]
    gen_id = f"g{1 + max(nums or [0]):03d}"
    dest = asset_dir(asset_id) / (gen_id + src.suffix.lower())
    shutil.copyfile(src, dest)
    g = {"id": gen_id, "assetType": a["type"], "file": dest.name, "md": gen_id + ".md", "created": today(),
         "creatorType": creator_type, "creatorName": creator_name, "agentModel": agent_model or "",
         "requestedBy": requested_by or a.get("requestedBy", ""), "tool": tool or "",
         "promptVersion": prompt_version or "", "attachments": list(attachments or []), "verdict": "pending",
         "reviewer": "", "reviewed": "", "issues": [], "feedback": None, "prompt": prompt or "",
         "creatorNotes": notes or "", "notes": ""}
    save_gen(asset_id, g)
    return load_asset(asset_id), g


def set_verdict(asset_id, gen_id, verdict, notes=None, issues=None, reviewer=""):
    if verdict not in ("pending", "approved", "rejected"):
        die("verdict must be approve, reject or pending")
    bad = [i for i in (issues or []) if i not in ISSUES]
    if bad:
        die(f"unknown issue tag(s) {bad}; known: {', '.join(ISSUES)}")
    a = load_asset(asset_id)
    g = find_gen(a, gen_id)
    changed = [g]

    if verdict == "approved":
        prev = a.get("approvedGeneration")
        if prev and prev != gen_id:
            old = find_gen(a, prev)
            old["verdict"] = "superseded"
            changed.append(old)
        a["approvedGeneration"] = gen_id
    elif a.get("approvedGeneration") == gen_id:
        a["approvedGeneration"] = None

    g["verdict"] = verdict
    if notes is not None:
        g["notes"] = notes.strip()
    if issues is not None:
        g["issues"] = list(dict.fromkeys(issues))
    g["reviewer"] = reviewer or g.get("reviewer", "")
    g["reviewed"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M") if verdict != "pending" else ""
    # A reviewed take with something to say is a lesson for the style guide, until a report picks it up.
    has_lesson = verdict in ("approved", "rejected") and (g["notes"] or g["issues"])
    if has_lesson and g.get("feedback") in (None, "open"):
        g["feedback"] = "open"
    elif not has_lesson and g.get("feedback") == "open":
        g["feedback"] = None
    for x in changed:
        save_gen(asset_id, x)
    if a["registered"]:
        save_asset_md(a)
    return load_asset(asset_id), [x["id"] for x in changed]


# ---------------------------------------------------------------- feedback loop

def open_lessons(assets=None):
    return [(a, g) for a in (assets if assets is not None else all_assets())
            for g in a["generations"] if g.get("feedback") == "open"]


def section_title(md_file):
    path = STYLEGUIDE / md_file
    if path.exists():
        m = re.search(r"^title:\s*(.+)$", path.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1).strip()
    return md_file


def next_report_id():
    FEEDBACK.mkdir(exist_ok=True)
    n = 1
    while (FEEDBACK / f"{today()}-{n}.md").exists():
        n += 1
    return f"{today()}-{n}"


def build_report(report_id, lessons):
    fixes, keeps = {}, []
    for a, g in lessons:
        if g["verdict"] == "rejected":
            files = sorted({ISSUES[i][1] for i in g["issues"] if i in ISSUES}) or [a.get("styleGuide") or "prompt-library.md"]
            for f in files:
                fixes.setdefault(f.split("#")[0], []).append((a, g))
        else:
            keeps.append((a, g))

    def line(a, g):
        tags = ", ".join(ISSUES[i][0] for i in g["issues"] if i in ISSUES) or "no tag"
        note = g["notes"].replace("\n", " ") or "(no notes)"
        who = f"{g['creatorType'] or '?'}: {g['creatorName'] or '?'}"
        return (f"- **{a['name']}** `{a['id']}/{g['id']}` (prompt {g['promptVersion'] or '?'}, "
                f"{g['tool'] or 'tool ?'}, made by {who}; {tags}): {note}")

    out = ["---", f"report: {report_id}", "status: open", f"created: {today()}", f"lessons: {len(lessons)}", "---", "",
           f"# Feedback report {report_id}", "",
           f"{len(lessons)} reviewed generation(s) across {len({a['id'] for a, _ in lessons})} asset(s).",
           "Work through each style guide section below: make the rule or prompt that let the problem",
           "through clearer, then fill in *Changes made to the style guide* and run",
           f"`python review.py applied {report_id} --summary \"...\"`.", "",
           "## What to fix, by style guide section", ""]
    if not fixes:
        out += ["Nothing rejected in this batch.", ""]
    for f in sorted(fixes):
        out += [f"### {section_title(f)} (`Styleguide/{f}`)", ""] + [line(a, g) for a, g in fixes[f]] + [""]
    out += ["## What worked (keep doing)", ""] + ([line(a, g) for a, g in keeps] or ["Nothing noted on approved takes."])
    out += ["", "## Changes made to the style guide", "", "- [ ] (file, what changed, which lessons it answers)", ""]
    return "\n".join(out)


def run_feedback(dry_run=False):
    lessons = open_lessons()
    if not lessons:
        print("No open feedback: every review note has already been fed back into the style guide.")
        return None
    report_id = next_report_id()
    text = build_report(report_id, lessons)
    if dry_run:
        print(text)
        return None
    (FEEDBACK / f"{report_id}.md").write_text(text, encoding="utf-8")
    for a, g in lessons:
        g["feedback"] = report_id
        save_gen(a["id"], g)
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
    text = text.rstrip() + "\n\n" + "\n".join("- " + s.strip() for s in summary.split(";") if s.strip()) + "\n"
    path.write_text(text, encoding="utf-8")
    print(f"Report {report_id} marked as applied.")


def list_reports():
    out = []
    if FEEDBACK.exists():
        for p in sorted(FEEDBACK.glob("*.md"), reverse=True):
            meta, _ = read_doc(p)
            out.append({"id": p.stem, "file": f"feedback/{p.name}", "status": meta.get("status", "open"),
                        "created": meta.get("created", ""), "applied": meta.get("applied", ""),
                        "lessons": int(meta.get("lessons", 0) or 0)})
    return out


# ---------------------------------------------------------------- Google Sheet

def sheet_config():
    """sheet.json: {"url": "<Apps Script /exec URL>", "token": "<TOKEN script property>"} (not committed)."""
    if not SHEET_CONFIG.exists():
        return None
    cfg = json.loads(SHEET_CONFIG.read_text(encoding="utf-8"))
    return cfg if cfg.get("url") and cfg.get("token") else None


def sheet_row(a, g, event=""):
    return {
        "key": f"{a['id']}/{g['id']}", "asset": a["id"], "asset_name": a["name"],
        "asset_type": TYPES.get(a["type"], (a["type"],))[0], "generation": g["id"],
        "verdict": g["verdict"], "issues": ", ".join(ISSUES[i][0] for i in g["issues"] if i in ISSUES),
        "notes": g["notes"], "reviewer": g["reviewer"], "reviewed": g["reviewed"],
        "creator_type": g["creatorType"], "creator_name": g["creatorName"], "agent_model": g["agentModel"],
        "requested_by": g["requestedBy"], "tool": g["tool"], "prompt_version": g["promptVersion"],
        "created": g["created"], "approved_take": "yes" if a.get("approvedGeneration") == g["id"] else "",
        "feedback": g.get("feedback") or "", "file": f"Docs/AssetReview/assets/{a['id']}/{g['md']}",
        "event": event,
    }


def sheet_post(rows, timeout=20):
    cfg = sheet_config()
    if not cfg:
        raise ReviewError("Google Sheet not set up: copy sheet.example.json to sheet.json and fill it in (README.md)")
    data = json.dumps({"token": cfg["token"], "rows": rows}).encode("utf-8")
    req = urllib.request.Request(cfg["url"], data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # Apps Script answers through a redirect; urllib follows it
        res = json.loads(r.read().decode("utf-8") or "{}")
    if res.get("error"):
        raise ReviewError("Google Sheet: " + res["error"])
    return res


def sheet_sync():
    rows = [sheet_row(a, g) for a in all_assets() for g in a["generations"]]
    res = sheet_post(rows, timeout=60)
    print(f"Google Sheet: {res.get('updated', 0)} rows updated, {res.get('added', 0)} added.")


def sheet_test():
    cfg = sheet_config()
    if not cfg:
        die("Google Sheet not set up: copy sheet.example.json to sheet.json and fill it in (README.md)")
    url = cfg["url"] + ("&" if "?" in cfg["url"] else "?") + urllib.parse.urlencode({"action": "ping", "token": cfg["token"]})
    with urllib.request.urlopen(url, timeout=20) as r:
        res = json.loads(r.read().decode("utf-8") or "{}")
    if res.get("error"):
        die("Google Sheet: " + res["error"])
    print(f"Google Sheet connected: {res.get('rows', 0)} review rows.")


# ---------------------------------------------------------------- checks

def selfcheck():
    problems = []
    for a in all_assets():
        where = f"assets/{a['id']}"
        if not a["registered"]:
            problems.append(f"{where}: no asset.md (copy templates/asset.md)")
        if a["type"] not in TYPES:
            problems.append(f"{where}: unknown type {a['type']!r}")
        approved = [g["id"] for g in a["generations"] if g["verdict"] == "approved"]
        if len(approved) > 1:
            problems.append(f"{where}: more than one approved generation {approved}")
        if a.get("approvedGeneration") not in (None, *approved):
            problems.append(f"{where}: approved {a.get('approvedGeneration')} is not an approved generation")
        sg = (a.get("styleGuide") or "").split("#")[0]
        if sg and not (STYLEGUIDE / sg).exists():
            problems.append(f"{where}: style guide section {sg} not found")
        for g in a["generations"]:
            w = f"{where}/{g['md']}"
            if g["verdict"] not in VERDICTS:
                problems.append(f"{w}: bad verdict {g['verdict']!r}")
            if not g["file"] or not (ASSETS / a["id"] / g["file"]).exists():
                problems.append(f"{w}: image {g['file'] or '(none)'} missing")
            if g["creatorType"] not in CREATOR_TYPES:
                problems.append(f"{w}: creator_type must be agent or human")
            if not g["creatorName"]:
                problems.append(f"{w}: creator_name is empty")
            if g["creatorType"] == "agent" and not g["agentModel"]:
                problems.append(f"{w}: agent_model is empty for an agent")
            if g["assetType"] and g["assetType"] != a["type"]:
                problems.append(f"{w}: asset_type {g['assetType']} differs from asset.md type {a['type']}")
            if not g["promptVersion"]:
                problems.append(f"{w}: prompt_version is empty")
            if g["verdict"] == "rejected" and not (g["issues"] or g["notes"]):
                problems.append(f"{w}: rejected without an issue tag or review note")
            for i in g["issues"]:
                if i not in ISSUES:
                    problems.append(f"{w}: unknown issue tag {i!r}")
        stray = [p.name for p in (ASSETS / a["id"]).iterdir()
                 if p.suffix.lower() in IMAGE_EXT and not (p.with_suffix(".md")).exists()]
        for s in stray:
            problems.append(f"{where}/{s}: image without a generation .md (copy templates/generation.md)")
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
        c = {v: sum(g["verdict"] == v for g in gens) for v in VERDICTS}
        print(f"{a['id']:<28} {a['type']:<12} {derived_status(a):<11} {len(gens):>3} takes  "
              f"{c['approved']} approved  {c['rejected']} rejected  {c['pending']} pending"
              + (f"  -> {a['approvedGeneration']}" if a.get("approvedGeneration") else ""))
        if asset_id:
            for g in gens:
                print(f"  {g['id']}  {g['verdict']:<10} {g['promptVersion']:<4} {g['creatorType']:<5} "
                      f"{g['creatorName'][:16]:<16} {','.join(g['issues'])}  {g['notes'][:50]}")
    print(f"Open lessons for the style guide: {len(open_lessons())}")


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("new", help="register a new asset (writes assets/<id>/asset.md)")
    p.add_argument("id")
    p.add_argument("--name", required=True)
    p.add_argument("--type", required=True, choices=list(TYPES))
    p.add_argument("--section", default="", help="style guide file (and #anchor) the asset is made from")
    p.add_argument("--description", default="")
    p.add_argument("--by", default="", help="who asked for the asset")
    p.add_argument("--example", action="store_true")

    p = sub.add_parser("add", help="add a generation: copies the image and writes its .md")
    p.add_argument("id")
    p.add_argument("image")
    p.add_argument("--prompt-version", required=True)
    p.add_argument("--tool", required=True, help="image tool and model, e.g. 'Nano Banana (gemini-3.1-flash)'")
    p.add_argument("--creator-type", required=True, choices=CREATOR_TYPES)
    p.add_argument("--creator-name", required=True, help="person's name, or the agent's name")
    p.add_argument("--agent-model", default="", help="the agent's model id (agents only)")
    p.add_argument("--requested-by", default="")
    p.add_argument("--prompt", default="")
    p.add_argument("--prompt-file")
    p.add_argument("--notes", default="")
    p.add_argument("--attachments", default="", help="comma-separated reference images attached to the prompt")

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
    sub.add_parser("sheet-sync", help="push every generation to the Google Sheet")
    sub.add_parser("sheet-test", help="check the Google Sheet connection")
    sub.add_parser("selfcheck")

    a = ap.parse_args(argv)
    try:
        if a.cmd == "new":
            new_asset(a.id, a.name, a.type, a.section, a.by, a.description, a.example)
            print(f"Created assets/{a.id}/asset.md")
        elif a.cmd == "add":
            prompt = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else a.prompt
            _, g = add_generation(a.id, a.image, a.prompt_version, a.tool, a.creator_type, a.creator_name,
                                  a.agent_model, a.requested_by, prompt, a.notes, as_list(a.attachments))
            print(f"Added assets/{a.id}/{g['md']} + {g['file']}, awaiting review")
        elif a.cmd == "review":
            verdict = {"approve": "approved", "reject": "rejected", "pending": "pending"}[a.verdict]
            issues = as_list(a.issues) if a.issues is not None else None
            asset, changed = set_verdict(a.id, a.gen, verdict, a.notes, issues, a.reviewer)
            print(f"{a.id}/{a.gen} -> {verdict}")
            if sheet_config():
                try:
                    sheet_post([sheet_row(asset, g, "review") for g in asset["generations"] if g["id"] in changed])
                    print("Google Sheet updated.")
                except Exception as e:  # never lose a local review over a sheet hiccup
                    print(f"WARNING: Google Sheet not updated ({e}); run: python review.py sheet-sync")
        elif a.cmd == "status":
            print_status(a.id)
        elif a.cmd == "feedback":
            run_feedback(a.dry_run)
        elif a.cmd == "applied":
            mark_applied(a.report, a.summary)
        elif a.cmd == "sheet-sync":
            sheet_sync()
        elif a.cmd == "sheet-test":
            sheet_test()
        elif a.cmd == "selfcheck":
            return 0 if selfcheck() else 1
    except ReviewError as e:
        print("ERROR: " + str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
