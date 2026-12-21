"""Writes <Name>_Skin.json for the roster rulers from their costume type and the hips height in <Name>_Joints.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from roster import ROSTER
GOWN = {"matilde", "fenna", "penny", "mortimer"}     # long gown, robe or skirt over the legs: they glide
CAPE = {"gunna", "rorik", "mortimer", "fenna"}         # cape, mantle or long hair behind the legs
FRONT = {"gunna", "rorik", "barnabus", "mortimer"}      # beard or braids hanging in front of the chest
L = ["mixamorig:LeftUpLeg", "mixamorig:RightUpLeg", "mixamorig:LeftLeg", "mixamorig:RightLeg"]
F = ["mixamorig:LeftFoot", "mixamorig:RightFoot", "mixamorig:LeftToeBase", "mixamorig:RightToeBase"]
A = [f"mixamorig:{s}{b}" for s in ("Left", "Right") for b in ("Shoulder", "Arm", "ForeArm", "Hand")]
def R(name, frm, to, **kw):
    r = {"name": name, "colourMaxSaturation": 1.0, "colourMinValue": 0.0, "colourMaxValue": 1.0}; r.update(kw)
    r["fromBones"] = frm; r["toBone"] = to; return r
for k, r in ROSTER.items():
    for v in ("Battle", "World"):
        name = f"{r['name']}_{v}"; folder = f"Assets/Art/Characters/Rulers/{r['name']}"
        jp = f"{folder}/{name}_Joints.json"
        if not os.path.exists(jp): continue
        hips = next(j["p"][2] for j in json.load(open(jp))["joints"] if j["bone"] == "Hips")
        rules = [R("hair, cape and beard off the arms", A, "mixamorig:Spine2", behindHips=0.03, minAbove=0.05, fullAbove=0.0, hemSpan=0.01, keepAtHem=0.0)]
        if k in FRONT:
            rules.append(R("beard and braids in front off the arms", A, "mixamorig:Spine2", behindHips=0.0, frontOfHips=0.05, maxHalfWidth=0.2,
                           minAbove=round(0.9 * hips, 3), fullAbove=0.0, hemSpan=0.01, keepAtHem=0.0))
        if k == "barnabus" and v == "World":
            # His beard is wider than the chest and reaches the arms: by colour (ginger, not the saturated orange robe,
            # not the white cuffs), anywhere across the front, it follows the chest.
            rules.append(R("wide ginger beard off the arms", A, "mixamorig:Spine2", colourMaxSaturation=0.75, colourMinValue=0.3, colourMaxValue=0.95,
                           behindHips=-1.0, maxHalfWidth=0.45, minAbove=0.33, fullAbove=0.0, hemSpan=0.01, keepAtHem=0.0))
        if k in GOWN:
            rules.append(R("gown and shoes off the legs", L + F, "mixamorig:Hips", behindHips=-1.0, minAbove=0.0,
                           fullAbove=round(0.75 * hips, 3), hemSpan=round(0.75 * hips, 3), keepAtHem=0.12))
        else:
            rules.append(R("tunic hem off the thighs", L[:2], "mixamorig:Hips", behindHips=-1.0, minAbove=round(0.8 * hips, 3),
                           fullAbove=round(hips + 0.04, 3), hemSpan=0.08, keepAtHem=0.3))
            if k in CAPE:
                rules.append(R("cape off the legs", L, "mixamorig:Hips", behindHips=0.03, minAbove=0.0,
                               fullAbove=round(0.75 * hips, 3), hemSpan=round(0.75 * hips, 3), keepAtHem=0.1))
        json.dump({"comment": f"{name}: generic costume rules (Tools/Rulers/make_skin.py): " + ("a long gown on the hips, she or he glides" if k in GOWN else "a tunic hem on the hips") +
                   "; hair, cape and beard behind the body follow the upper back. See Docs/Styleguide/character-pipeline.md, section 2b.",
                   "rules": rules, "smoothFur": 3, "smoothMaxSaturation": 1.0}, open(f"{folder}/{name}_Skin.json", "w"), indent=1)
        print("skin", name)
