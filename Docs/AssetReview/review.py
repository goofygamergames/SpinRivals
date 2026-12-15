#!/usr/bin/env python3
"""Asset Review for Spin Rivals: track generated art through its pipeline, review it, and feed the
lessons back into the style guide (../Styleguide).

Everything is markdown, one folder per asset:
    assets/<asset-id>/asset.md          what the asset is: name, type, style guide section
    assets/<asset-id>/<gen>.md          one file per generation: stage, who made it, how, the prompt, the review
    assets/<asset-id>/<gen>.png         the generation's image or clip (same name as its .md)
Templates are in templates/. Any .md dropped in an asset folder shows up on the review page.

Every generation belongs to a stage of the asset's pipeline (Design -> 3D -> Rig -> Unity) and a kind
within it (turnaround, key-poses, model, ...). A take can also name the part it shows (empty for the character
itself, or a prop such as "sword") and its view (front, side, back, ...). Each stage + kind + part + view is a
slot with at most one approved take, so the front, side and back views, and each prop, are approved on their own.

Verdicts: pending | approved | rejected (the design is turned down) | failed (the generation broke)
          | superseded (a later take in the same slot was approved)

Commands:
  python review.py new <id> --name "SPIN button" --type ui --section prompt-library.md --by NAME
  python review.py add <id> <image> --stage design --kind turnaround --view front [--part sword]
                        --prompt-version v1 --tool "Nano Banana" --creator-type agent --creator-name "Claude Code" [--agent-model claude-opus-5-5]
                        [--based-on g001] [--requested-by NAME] [--prompt "..." | --prompt-file FILE]
                        [--notes "..."] [--attachments a.png,b.png]
  python review.py review <id> <gen> approve|reject|fail|pending [--notes "..."] [--issues a,b]
                        [--failure blank,cut-off] [--reviewer NAME]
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
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif", ".mp4", ".webm", ".glb")
VERDICTS = ("pending", "approved", "rejected", "failed", "superseded")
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

# The pipeline stages, in order, with the kinds of take each holds (the first is the default).
STAGES = {
    "design": ("Design", "2D concepts, turnarounds and key poses",
               ["concept", "turnaround", "key-poses", "element", "other"]),
    "3d": ("3D", "3D turnarounds, models and 3D pose sheets", ["3d-turnaround", "model", "3d-key-poses", "other"]),
    "rig": ("Rig", "Rigs and animation tests", ["rig", "animation", "other"]),
    "unity": ("Unity", "In game: captures from the Editor or a build", ["in-game", "other"]),
}
KIND_LABELS = {
    "concept": "Concepts", "turnaround": "2D turnaround", "key-poses": "Key poses", "element": "Element",
    "3d-turnaround": "3D turnaround", "model": "Model", "3d-key-poses": "3D key pose sheet", "rig": "Rig",
    "animation": "Animation", "in-game": "In game", "other": "Other",
}
# Which stages each asset type goes through.
PIPELINES = {
    "ui": ["design", "unity"],
    "unit": ["design", "3d", "rig", "unity"],
    "ruler": ["design", "3d", "rig", "unity"],
    "environment": ["design", "3d", "unity"],
    "prop": ["design", "3d", "unity"],
    "vfx": ["design", "unity"],
    "screen": ["design", "unity"],
    "other": ["design", "3d", "rig", "unity"],
}

# Why a design is REJECTED. Each tag points at the style guide section that should get clearer when the tag
# keeps coming back.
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

# Why a generation FAILED: the output is broken, whatever the design.
FAILURES = {
    "blank": "Blank or broken image",
    "cut-off": "Cut off / cropped",
    "artifacts": "Glitches / artifacts",
    "wrong-subject": "Wrong subject or layout",
    "ignored-references": "Ignored the attached images",
    "wrong-format": "Wrong size, ratio or format",
    "import-error": "Broken rig, import or build",
    "tool-error": "Tool or pipeline error",
    "other": "Other",
}

# The view a take shows. Turnaround kinds need one, so their views are separate slots.
VIEWS = {"front": "Front", "side": "Side", "back": "Back", "three-quarter": "Three-quarter", "top": "Top",
         "other": "Other view"}
VIEW_KINDS = ("turnaround", "3d-turnaround")
PART_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")

ASSET_FIELDS = ["asset", "name", "type", "style_guide", "requested_by", "created", "example", "retired",
                "stage_approved"]
GEN_FIELDS = ["generation", "asset", "asset_type", "stage", "kind", "part", "view", "based_on", "image", "created", "creator_type",
              "creator_name", "agent_model", "requested_by", "tool", "prompt_version", "attachments", "verdict",
              "reviewer", "reviewed", "issues", "failure", "feedback"]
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
    image = meta.get("image") or next((path.stem + e for e in MEDIA_EXT if (path.parent / (path.stem + e)).exists()), "")
    stage = (meta.get("stage") or "design").lower()
    kind = (meta.get("kind") or (STAGES[stage][2][0] if stage in STAGES else "other")).lower()
    return {
        "id": gid,
        "asset": meta.get("asset") or asset_id,
        "assetType": meta.get("asset_type", ""),
        "stage": stage,
        "kind": kind,
        "part": (meta.get("part") or "").lower(),
        "view": (meta.get("view") or "").lower(),
        "basedOn": meta.get("based_on", ""),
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
        "failure": as_list(meta.get("failure")),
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
        "generation": g["id"], "asset": asset_id, "asset_type": g.get("assetType", ""), "stage": g.get("stage", ""),
        "kind": g.get("kind", ""), "part": g.get("part", ""), "view": g.get("view", ""),
        "based_on": g.get("basedOn", ""), "image": g.get("file", ""),
        "created": g.get("created", ""), "creator_type": g.get("creatorType", ""),
        "creator_name": g.get("creatorName", ""), "agent_model": g.get("agentModel", ""),
        "requested_by": g.get("requestedBy", ""), "tool": g.get("tool", ""),
        "prompt_version": g.get("promptVersion", ""), "attachments": ", ".join(g.get("attachments", [])),
        "verdict": g.get("verdict", "pending"), "reviewer": g.get("reviewer", ""), "reviewed": g.get("reviewed", ""),
        "issues": ", ".join(g.get("issues", [])), "failure": ", ".join(g.get("failure", [])),
        "feedback": g.get("feedback") or "",
        **g.get("_extra", {}),
    }
    if not path.exists():
        body = f"# {g['id']}\n\n" + "".join(f"## {s}\n\n" for s in GEN_SECTIONS)
        if g.get("prompt"):
            body = set_section(body, "Prompt", "```text\n" + g["prompt"].strip() + "\n```")
        if g.get("creatorNotes"):
            body = set_section(body, "Creator notes", g["creatorNotes"])
    body = set_section(body, "Review notes", g.get("notes", ""))
    write_doc(path, meta, GEN_FIELDS, body)


def gen_sort_key(g):
    m = GEN_RE.match(g["id"])
    return (0, int(m.group(1)), "") if m else (1, 0, g["created"] + g["id"])


def slot(g):
    """stage/kind/part/view: each slot holds at most one approved take."""
    return f"{g['stage']}/{g['kind']}/{g.get('part', '')}/{g.get('view', '')}"


def slot_label(g):
    """'2D turnaround · sword · Front' for the sheet and messages."""
    bits = [KIND_LABELS.get(g["kind"], g["kind"])]
    if g.get("part"):
        bits.append(g["part"])
    if g.get("view"):
        bits.append(VIEWS.get(g["view"], g["view"]))
    return " · ".join(bits)


def parse_stage_approvals(text):
    """asset.md `stage_approved: design=Jelmer 2026-12-15 14:02; 3d=...` -> {stage: {"by", "at"}}."""
    out = {}
    for item in (text or "").split(";"):
        stage, _, rest = item.strip().partition("=")
        if stage.strip():
            words = rest.strip().split()
            at = " ".join(words[-2:]) if len(words) >= 2 and re.match(r"\d{4}-\d\d-\d\d$", words[-2]) else ""
            by = " ".join(words[:-2] if at else words)
            out[stage.strip()] = {"by": by, "at": at}
    return out


def format_stage_approvals(approvals):
    return "; ".join(f"{s}={(v['by'] + ' ' + v['at']).strip()}" for s, v in approvals.items())


def stage_status(gens, signed_off=False):
    """not-started / in-review / approved (every slot with takes has an approved one, or the reviewer
    approved the whole stage) / needs-work."""
    if signed_off and gens:
        return "approved"
    if not gens:
        return "not-started"
    kinds = {slot(g) for g in gens}
    approved = {slot(g) for g in gens if g["verdict"] == "approved"}
    if any(g["verdict"] == "pending" for g in gens):
        return "in-review"
    return "approved" if kinds <= approved else "needs-work"


def pipeline_of(asset_type):
    return PIPELINES.get(asset_type, PIPELINES["other"])


def summarize(a):
    """Stages, overall status, the cover take and design-rejection warnings; computed, never stored."""
    gens = a["generations"]
    by_id = {g["id"]: g for g in gens}
    for g in gens:
        base = by_id.get(g["basedOn"]) if g["basedOn"] else None
        g["basedOnVerdict"] = base["verdict"] if base else ""
    stages = []
    order = pipeline_of(a["type"]) + [s for s in STAGES if s not in pipeline_of(a["type"])
                                      and any(g["stage"] == s for g in gens)]
    for s in order:
        sg = [g for g in gens if g["stage"] == s]
        signed = a.get("stageApprovals", {}).get(s)
        stages.append({"stage": s, "label": STAGES.get(s, (s,))[0], "status": stage_status(sg, bool(signed)),
                       "signedOff": signed if signed and sg else None,
                       "approved": [g["id"] for g in sg if g["verdict"] == "approved"],
                       "inPipeline": s in pipeline_of(a["type"]), "count": len(sg)})
    in_pipe = [x for x in stages if x["inPipeline"]]
    current = next((x["stage"] for x in in_pipe if x["status"] != "approved"), None)
    if a.get("retired"):
        status = "retired"
    elif not gens:
        status = "waiting"
    elif any(g["verdict"] == "pending" and not a.get("stageApprovals", {}).get(g["stage"]) for g in gens):
        status = "in-review"
    elif current is None:
        status = "approved"
    elif any(x["status"] == "needs-work" for x in in_pipe):
        status = "needs-work"
    else:
        status = "in-progress"
    approved = [g for g in gens if g["verdict"] == "approved"]
    cover = (sorted(approved, key=lambda g: (list(STAGES).index(g["stage"]) if g["stage"] in STAGES else -1,
                                             gen_sort_key(g)))[-1:] or gens[-1:] or [None])[0]
    a.update(stages=stages, status=status, currentStage=current, cover=cover["id"] if cover else None)
    return a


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
        "example": meta.get("example", "").lower() == "true",
        "retired": meta.get("retired", "").lower() == "true",
        "stageApprovals": parse_stage_approvals(meta.get("stage_approved", "")),
        "description": strip_comments(re.sub(r"^#\s.*$", "", body, count=1, flags=re.M)),
        "generations": gens,
        "_extra": {k: v for k, v in meta.items() if k not in ASSET_FIELDS + ["approved"]},
    }
    return summarize(a)


def save_asset_md(a):
    path = asset_dir(a["id"]) / "asset.md"
    body = read_doc(path)[1] if path.exists() else f"# {a['name']}\n\n{a.get('description', '')}\n"
    meta = {"asset": a["id"], "name": a["name"], "type": a["type"], "style_guide": a.get("styleGuide", ""),
            "requested_by": a.get("requestedBy", ""), "created": a.get("created", ""),
            "example": "true" if a.get("example") else "", "retired": "true" if a.get("retired") else "",
            "stage_approved": format_stage_approvals(a.get("stageApprovals", {})),
            **a.get("_extra", {})}
    write_doc(path, meta, ASSET_FIELDS, body)


def all_assets():
    if not ASSETS.exists():
        return []
    return [load_asset(p.name) for p in sorted(ASSETS.iterdir()) if p.is_dir() and ID_RE.match(p.name)]


def find_gen(asset, gen_id):
    for g in asset["generations"]:
        if g["id"] == gen_id:
            return g
    die(f"asset {asset['id']!r} has no generation {gen_id!r}")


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
    save_asset_md({"id": asset_id, "name": name, "type": type_, "styleGuide": section or "", "requestedBy": by or "",
                   "created": today(), "example": example, "description": description})
    return load_asset(asset_id)


def add_generation(asset_id, image, stage, kind, prompt_version, tool, creator_type, creator_name, agent_model="",
                   requested_by="", prompt="", notes="", attachments=(), based_on="", view="", part=""):
    a = load_asset(asset_id)
    if not a["registered"]:
        die(f"asset {asset_id!r} has no asset.md; create it with: python review.py new {asset_id} ...")
    if stage not in STAGES:
        die(f"--stage must be one of: {', '.join(STAGES)}")
    if stage not in pipeline_of(a["type"]):
        die(f"a {TYPES[a['type']][0]} has no {STAGES[stage][0]} stage (its stages: {', '.join(pipeline_of(a['type']))})")
    kind = kind or STAGES[stage][2][0]
    if kind not in STAGES[stage][2]:
        die(f"--kind for {stage} must be one of: {', '.join(STAGES[stage][2])}")
    view, part = (view or "").lower(), (part or "").lower()
    if view and view not in VIEWS:
        die(f"--view must be one of: {', '.join(VIEWS)}")
    if kind in VIEW_KINDS and not view:
        die(f"a {KIND_LABELS[kind]} take is one view: add --view ({', '.join(VIEWS)}); "
            "each view is approved on its own")
    if part and not PART_RE.match(part):
        die("--part is a short kebab-case name of the prop it shows, e.g. sword or great-helm")
    if based_on:
        find_gen(a, based_on)
    if creator_type not in CREATOR_TYPES:
        die("--creator-type must be agent or human")
    if not creator_name:
        die("--creator-name is required (the person's name, or the agent's name)")
    src = Path(image)
    if not src.is_file():
        die(f"file not found: {image}")
    if src.suffix.lower() not in MEDIA_EXT:
        die(f"unsupported file type {src.suffix} (use {', '.join(MEDIA_EXT)})")
    nums = [int(m.group(1)) for g in a["generations"] if (m := GEN_RE.match(g["id"]))]
    gen_id = f"g{1 + max(nums or [0]):03d}"
    dest = asset_dir(asset_id) / (gen_id + src.suffix.lower())
    shutil.copyfile(src, dest)
    g = {"id": gen_id, "assetType": a["type"], "stage": stage, "kind": kind, "part": part, "view": view,
         "basedOn": based_on or "",
         "file": dest.name, "md": gen_id + ".md", "created": today(), "creatorType": creator_type,
         "creatorName": creator_name, "agentModel": agent_model or "",
         "requestedBy": requested_by or a.get("requestedBy", ""), "tool": tool or "",
         "promptVersion": prompt_version or "", "attachments": list(attachments or []), "verdict": "pending",
         "reviewer": "", "reviewed": "", "issues": [], "failure": [], "feedback": None, "prompt": prompt or "",
         "creatorNotes": notes or "", "notes": ""}
    save_gen(asset_id, g)
    return load_asset(asset_id), g


def set_verdict(asset_id, gen_id, verdict, notes=None, issues=None, reviewer="", failure=None):
    if verdict not in ("pending", "approved", "rejected", "failed"):
        die("verdict must be approve, reject, fail or pending")
    bad = [i for i in (issues or []) if i not in ISSUES] + [f for f in (failure or []) if f not in FAILURES]
    if bad:
        die(f"unknown tag(s) {bad}; issues: {', '.join(ISSUES)}; failures: {', '.join(FAILURES)}")
    a = load_asset(asset_id)
    g = find_gen(a, gen_id)
    if notes is not None:
        g["notes"] = notes.strip()
    if issues is not None:
        g["issues"] = list(dict.fromkeys(issues))
    if failure is not None:
        g["failure"] = list(dict.fromkeys(failure))
    if verdict == "rejected" and not (g["issues"] or g["notes"]):
        die("a rejected design needs at least one issue tag or a note saying why")
    if verdict == "failed" and not (g["failure"] or g["notes"]):
        die("a failed generation needs a failure reason or a note saying what broke")
    if verdict != "rejected":
        g["issues"] = [] if verdict == "failed" else g["issues"]
    if verdict != "failed":
        g["failure"] = []

    changed = [g]
    if verdict == "approved":  # one approved take per stage + kind
        for other in a["generations"]:
            if other is not g and other["verdict"] == "approved" and slot(other) == slot(g):
                other["verdict"] = "superseded"
                changed.append(other)
    g["verdict"] = verdict
    g["reviewer"] = reviewer or g.get("reviewer", "")
    g["reviewed"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M") if verdict != "pending" else ""
    # A reviewed take with something to say is a lesson, until a feedback report picks it up.
    has_lesson = verdict in ("approved", "rejected", "failed") and (g["notes"] or g["issues"] or g["failure"])
    if has_lesson and g.get("feedback") in (None, "open"):
        g["feedback"] = "open"
    elif not has_lesson and g.get("feedback") == "open":
        g["feedback"] = None
    for x in changed:
        save_gen(asset_id, x)
    return load_asset(asset_id), [x["id"] for x in changed]


def set_stage_approval(asset_id, stage, approve=True, reviewer=""):
    """Approve a whole stage (design, 3d, rig, unity) on top of the per-take verdicts, or withdraw it.
    The takes keep their own verdicts; the stage counts as approved while the sign-off stands."""
    a = load_asset(asset_id)
    if stage not in STAGES:
        die(f"stage must be one of: {', '.join(STAGES)}")
    approvals = dict(a.get("stageApprovals", {}))
    if approve:
        if not any(g["stage"] == stage for g in a["generations"]):
            die(f"{asset_id} has no {STAGES[stage][0]} takes to approve yet")
        if not reviewer.strip():
            die("say who approves the stage (--reviewer, or the Reviewer name on the page)")
        approvals[stage] = {"by": reviewer.strip(), "at": dt.datetime.now().strftime("%Y-%m-%d %H:%M")}
    else:
        approvals.pop(stage, None)
    a["stageApprovals"] = {s: approvals[s] for s in STAGES if s in approvals}
    save_asset_md(a)
    return load_asset(asset_id)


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
    fixes, fails, keeps = {}, [], []
    for a, g in lessons:
        if g["verdict"] == "rejected":
            files = sorted({ISSUES[i][1] for i in g["issues"] if i in ISSUES}) or [a.get("styleGuide") or "prompt-library.md"]
            for f in files:
                fixes.setdefault(f.split("#")[0], []).append((a, g))
        elif g["verdict"] == "failed":
            fails.append((a, g))
        else:
            keeps.append((a, g))

    def line(a, g, tags):
        note = g["notes"].replace("\n", " ") or "(no notes)"
        where = f"{STAGES.get(g['stage'], (g['stage'],))[0]} / {KIND_LABELS.get(g['kind'], g['kind'])}"
        return (f"- **{a['name']}** `{a['id']}/{g['id']}` ({where}, prompt {g['promptVersion'] or '?'}, "
                f"{g['tool'] or 'tool ?'}, made by {g['creatorType'] or '?'}: {g['creatorName'] or '?'}; "
                f"{tags or 'no tag'}): {note}")

    out = ["---", f"report: {report_id}", "status: open", f"created: {today()}", f"lessons: {len(lessons)}", "---", "",
           f"# Feedback report {report_id}", "",
           f"{len(lessons)} reviewed generation(s) across {len({a['id'] for a, _ in lessons})} asset(s).",
           "Work through each section below: make the rule or prompt that let the problem through clearer,",
           "then fill in *Changes made to the style guide* and run",
           f"`python review.py applied {report_id} --summary \"...\"`.", "",
           "## Rejected designs: what to fix, by style guide section", ""]
    if not fixes:
        out += ["No designs rejected in this batch.", ""]
    for f in sorted(fixes):
        out += [f"### {section_title(f)} (`Styleguide/{f}`)", ""]
        out += [line(a, g, ", ".join(ISSUES[i][0] for i in g["issues"] if i in ISSUES)) for a, g in fixes[f]] + [""]
    out += ["## Failed generations", "",
            "The output broke, whatever the design. Make the prompt (`Styleguide/prompt-library.md`) or the",
            "pipeline step more reliable: a missing instruction in *Key points*, a reference that should be",
            "attached, a ratio or size to state.", ""]
    out += [line(a, g, ", ".join(FAILURES.get(f, f) for f in g["failure"])) for a, g in fails] or ["No failures in this batch."]
    out += ["", "## What worked (keep doing)", ""]
    out += [line(a, g, "") for a, g in keeps] or ["Nothing noted on approved takes."]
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
        "stage": STAGES.get(g["stage"], (g["stage"],))[0], "kind": slot_label(g),
        "based_on": g["basedOn"], "verdict": g["verdict"],
        "issues": ", ".join(ISSUES[i][0] for i in g["issues"] if i in ISSUES),
        "failure": ", ".join(FAILURES.get(f, f) for f in g["failure"]),
        "notes": g["notes"], "reviewer": g["reviewer"], "reviewed": g["reviewed"],
        "creator_type": g["creatorType"], "creator_name": g["creatorName"], "agent_model": g["agentModel"],
        "requested_by": g["requestedBy"], "tool": g["tool"], "prompt_version": g["promptVersion"],
        "created": g["created"], "feedback": g.get("feedback") or "",
        "file": f"Docs/AssetReview/assets/{a['id']}/{g['md']}", "event": event,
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
    where = f" in \"{res['sheet']}\" ({res['url']})" if res.get("sheet") else ""
    print(f"Google Sheet connected: {res.get('rows', 0)} review rows{where}.")


# ---------------------------------------------------------------- checks

def selfcheck():
    problems = []
    for a in all_assets():
        for st in a.get("stageApprovals", {}):
            if st not in STAGES:
                problems.append(f"{a['id']}: stage_approved names unknown stage {st!r}")
        where = f"assets/{a['id']}"
        if not a["registered"]:
            problems.append(f"{where}: no asset.md (copy templates/asset.md)")
        if a["type"] not in TYPES:
            problems.append(f"{where}: unknown type {a['type']!r}")
        ids = {g["id"] for g in a["generations"]}
        slots = {}
        for g in a["generations"]:
            if g["verdict"] == "approved":
                slots.setdefault(slot(g), []).append(g["id"])
        for s, gs in slots.items():
            if len(gs) > 1:
                problems.append(f"{where}: more than one approved take in {s}: {gs}")
        sg = (a.get("styleGuide") or "").split("#")[0]
        if sg and not (STYLEGUIDE / sg).exists():
            problems.append(f"{where}: style guide section {sg} not found")
        for g in a["generations"]:
            w = f"{where}/{g['md']}"
            if g["verdict"] not in VERDICTS:
                problems.append(f"{w}: bad verdict {g['verdict']!r}")
            if g["stage"] not in STAGES:
                problems.append(f"{w}: stage must be one of {', '.join(STAGES)}")
            elif g["stage"] not in pipeline_of(a["type"]):
                problems.append(f"{w}: a {a['type']} asset has no {g['stage']} stage")
            elif g["kind"] not in STAGES[g["stage"]][2]:
                problems.append(f"{w}: kind {g['kind']!r} is not a {g['stage']} kind ({', '.join(STAGES[g['stage']][2])})")
            if g["view"] and g["view"] not in VIEWS:
                problems.append(f"{w}: view must be one of {', '.join(VIEWS)}")
            if g["kind"] in VIEW_KINDS and not g["view"]:
                problems.append(f"{w}: a {KIND_LABELS[g['kind']]} take needs a view (front, side, back, ...)")
            if g["part"] and not PART_RE.match(g["part"]):
                problems.append(f"{w}: part {g['part']!r} must be a short kebab-case name")
            if g["basedOn"] and g["basedOn"] not in ids:
                problems.append(f"{w}: based_on {g['basedOn']} is not a generation of this asset")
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
            if g["verdict"] == "failed" and not (g["failure"] or g["notes"]):
                problems.append(f"{w}: failed without a failure reason or review note")
            problems += [f"{w}: unknown issue tag {i!r}" for i in g["issues"] if i not in ISSUES]
            problems += [f"{w}: unknown failure reason {f!r}" for f in g["failure"] if f not in FAILURES]
        for p in (ASSETS / a["id"]).iterdir():
            if p.suffix.lower() in MEDIA_EXT and not p.with_suffix(".md").exists():
                problems.append(f"{where}/{p.name}: file without a generation .md (copy templates/generation.md)")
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
        stages = "  ".join(f"{s['label']}:{s['status']}" for s in a["stages"] if s["inPipeline"])
        print(f"{a['id']:<28} {a['type']:<12} {a['status']:<11} {len(a['generations']):>3} takes  {stages}")
        if asset_id:
            for g in a["generations"]:
                print(f"  {g['id']}  {g['stage']:<6} {slot_label(g)[:28]:<28} {g['verdict']:<10} {g['promptVersion']:<4} "
                      f"{g['creatorType']:<5} {g['creatorName'][:16]:<16} {','.join(g['issues'] + g['failure'])}")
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
    p.add_argument("--stage", required=True, choices=list(STAGES))
    p.add_argument("--kind", default="", help="design: concept, turnaround, key-poses, element; 3d: 3d-turnaround, "
                                              "model, 3d-key-poses; rig: rig, animation; unity: in-game; or other")
    p.add_argument("--view", default="", help="the view the take shows: " + ", ".join(VIEWS) +
                   "; required for turnaround and 3d-turnaround, so each view is approved on its own")
    p.add_argument("--part", default="", help="a prop the take shows on its own (e.g. sword); leave out for the "
                                              "character itself. Each part is approved on its own")
    p.add_argument("--based-on", default="", help="the generation this one was made from (e.g. the 2D front view)")
    p.add_argument("--prompt-version", required=True)
    p.add_argument("--tool", required=True, help="tool and model, e.g. 'Nano Banana (gemini-3.1-flash)'")
    p.add_argument("--creator-type", required=True, choices=CREATOR_TYPES)
    p.add_argument("--creator-name", required=True, help="person's name, or the agent's name")
    p.add_argument("--agent-model", default="", help="the agent's model id (agents only)")
    p.add_argument("--requested-by", default="")
    p.add_argument("--prompt", default="")
    p.add_argument("--prompt-file")
    p.add_argument("--notes", default="")
    p.add_argument("--attachments", default="", help="comma-separated reference images attached to the prompt")

    p = sub.add_parser("review", help="approve, reject (design), fail (broken output) or reset a generation")
    p.add_argument("id")
    p.add_argument("gen")
    p.add_argument("verdict", choices=["approve", "reject", "fail", "pending"])
    p.add_argument("--notes")
    p.add_argument("--issues", help="why the design is rejected: " + ", ".join(ISSUES))
    p.add_argument("--failure", help="why the generation failed: " + ", ".join(FAILURES))
    p.add_argument("--reviewer", default="")

    p = sub.add_parser("approve-stage", help="approve a whole stage of an asset (a person's sign-off), or --undo it")
    p.add_argument("id")
    p.add_argument("stage", choices=list(STAGES))
    p.add_argument("--reviewer", default="")
    p.add_argument("--undo", action="store_true")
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
            _, g = add_generation(a.id, a.image, a.stage, a.kind, a.prompt_version, a.tool, a.creator_type,
                                  a.creator_name, a.agent_model, a.requested_by, prompt, a.notes,
                                  as_list(a.attachments), a.based_on, a.view, a.part)
            print(f"Added assets/{a.id}/{g['md']} + {g['file']} ({g['stage']} / {slot_label(g)}), awaiting review")
        elif a.cmd == "review":
            verdict = {"approve": "approved", "reject": "rejected", "fail": "failed", "pending": "pending"}[a.verdict]
            issues = as_list(a.issues) if a.issues is not None else None
            failure = as_list(a.failure) if a.failure is not None else None
            asset, changed = set_verdict(a.id, a.gen, verdict, a.notes, issues, a.reviewer, failure)
            print(f"{a.id}/{a.gen} -> {verdict}")
            if sheet_config():
                try:
                    sheet_post([sheet_row(asset, g, "review") for g in asset["generations"] if g["id"] in changed])
                    print("Google Sheet updated.")
                except Exception as e:  # never lose a local review over a sheet hiccup
                    print(f"WARNING: Google Sheet not updated ({e}); run: python review.py sheet-sync")
        elif a.cmd == "approve-stage":
            set_stage_approval(a.id, a.stage, not a.undo, a.reviewer)
            print(f"{a.id}: {STAGES[a.stage][0]} stage " + ("approval withdrawn" if a.undo else "approved"))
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
