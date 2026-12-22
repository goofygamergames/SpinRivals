"""Blender: prep every faceless world model on the base figure (2026-12-21) with prep_model.py.

Run inside Blender (MCP execute, or `blender -b -P Tools/Rulers/prep_world_batch.py -- key1 key2`). For each ruler key
whose GLB exists (UnityCliGeneratedAssets/Generations/rulers/faceless/<key>-world-faceless.glb) and is not prepped yet,
writes Assets/Art/Characters/Rulers/<Name>/<Name>_World{.fbx,_Albedo.png,_Face.json,_Joints.json} and the face polygons
in SourceAssets/Characters/<Name>/. Tarn and Elara already have an older world model, so theirs are <Name>_World2.
The face cell comes from Tools/Rulers/world_face_cells.json (run face_cells.py first).
Set KEYS (list) and FORCE (bool) in the globals before exec to limit or redo. Prints one report line per ruler.
"""
import os, sys, json
R = "C:/GoofyGamerGames/SpinRivals/SpinRivals/"
sys.path.insert(0, R + "Tools/Rulers")
import roster

SEX = {k: v["sex"] for k, v in roster.ROSTER.items()}
SEX.update(tarn="male", elara="female")
G = globals()
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FORCE = G.get("FORCE") or "--force" in args
keys = G.get("KEYS") or [a for a in args if not a.startswith("--")] or sorted(SEX)
reports = []
for k in keys:
    # The Tripo 3.1 multi-view model (2026-12-22) when there is one, facing -Y; else the older Tripo P2 one, facing +X.
    glb = R + f"UnityCliGeneratedAssets/Generations/rulers/multiview/{k}-world-multiview.glb"
    facing = "-Y"
    if not os.path.exists(glb):
        glb, facing = R + f"UnityCliGeneratedAssets/Generations/rulers/faceless/{k}-world-faceless.glb", "+X"
    if not os.path.exists(glb):
        reports.append(f"{k}: no glb"); continue
    Name = k.capitalize()
    name = f"{Name}_World2" if k in ("tarn", "elara") else f"{Name}_World"
    folder = R + f"Assets/Art/Characters/Rulers/{Name}"
    if os.path.exists(f"{folder}/{name}.fbx") and not FORCE:
        reports.append(f"{k}: done already"); continue
    P = dict(glb=glb, name=name, folder=folder, source=R + f"SourceAssets/Characters/{Name}", version="world", facing=facing,
             face="MaleFace" if SEX[k] == "male" else "FemaleFace")
    cells = json.load(open(R + "Tools/Rulers/world_face_cells.json"))
    if k in cells:  # the face cell from the base, and a height that gives every ruler the base's body size (face_cells.py)
        P["height"] = round(cells[k]["height"] / cells["base"]["height"], 4)
        P["cell"] = (cells[k]["cy"] * P["height"], cells[k]["size"] * P["height"])
        if "skin" in cells[k]: P["skin_ref"] = cells[k]["skin"]
    P.update(G.get("OVERRIDES", {}).get(k, {}))
    try:
        exec(open(R + "Tools/Rulers/prep_model.py").read(), dict(PREP=P))
        reports.append(f"{k}: {P['report']}")
    except Exception as e:
        reports.append(f"{k}: FAILED {e!r}")
print("\n".join(reports))
