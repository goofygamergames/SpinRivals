"""Blender: turn a Tripo GLB of a faceless ruler into the files the Unity character pipeline reads.

Run inside Blender (MCP execute or `blender -b -P`), with PREP = dict(glb=..., name="Gunna_Battle", folder=..., source=...,
version="battle"|"world") set before exec. Writes:
  <folder>/<name>.fbx, <name>_Albedo.png       matte model, height 1, feet at 0, centred, facing -Y
  <folder>/<name>_Face.json                     face cell from the face skin island (chin and width)
  <folder>/<name>_Joints.json                   joints estimated from the mesh (CharacterJointFit)
  <source>/<slug>-face-polys-uv0.json           face polygons for Tools/Faces/face_mask_from_uv.py
and returns a report dict in PREP["report"].
"""
import bpy, bmesh, json, os, colorsys
import numpy as np
from collections import defaultdict
from mathutils import Vector

P = PREP
name, ver = P["name"], P["version"]
for o in list(bpy.data.objects):
    if o.name.startswith(name): bpy.data.objects.remove(o, do_unlink=True)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=P["glb"])
new = [o for o in bpy.data.objects if o not in before]
meshes = [o for o in new if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
mw = ob.matrix_world.copy()  # keep the parent node's transform (Tripo 3.1 GLBs turn the mesh in a parent node)
for o in new:
    if o != ob and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
ob.parent = None; ob.matrix_world = mw
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
ob.name = name + "_Body"; ob.data.name = name + "_Body"
me = ob.data

# Drop tiny loose pieces (Tripo sometimes leaves a stray giant triangle).
bm = bmesh.new(); bm.from_mesh(me)
seen, drop = set(), []
for f in bm.faces:
    if f in seen: continue
    comp, stack = [], [f]; seen.add(f)
    while stack:
        g = stack.pop(); comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h not in seen: seen.add(h); stack.append(h)
    if len(comp) < 12: drop += comp
bmesh.ops.delete(bm, geom=drop, context="FACES"); bm.to_mesh(me); bm.free()

# Height 1, feet at 0, centred on x and y.
co = np.array([v.co[:] for v in me.vertices])
lo, hi = co.min(0), co.max(0); s = P.get("height", 1.0) / (hi[2] - lo[2])  # height: world rulers on the base are scaled so the body matches the base's (face_cells.py)
for v in me.vertices:
    v.co = Vector(((v.co.x - (lo[0] + hi[0]) / 2) * s, (v.co.y - (lo[1] + hi[1]) / 2) * s, (v.co.z - lo[2]) * s))
me.update()

# Faces -Y? Tripo models face -Y after import; the nose/face is the front-most skin, checked below.
mat = me.materials[0]; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
img = None
for l in list(nt.links):
    if l.to_node == bsdf and l.to_socket.name == "Base Color" and l.from_node.type == "TEX_IMAGE": img = l.from_node.image
for n in list(nt.nodes):
    if n.type == "TEX_IMAGE" and n.image != img: nt.nodes.remove(n)
    elif n.type in ("NORMAL_MAP", "SEPARATE_COLOR", "SEPARATE_RGB"): nt.nodes.remove(n)
bsdf.inputs["Roughness"].default_value = 0.9; bsdf.inputs["Metallic"].default_value = 0.0
for k in (1,): pass
albedo = os.path.join(P["folder"], name + "_Albedo.png")
os.makedirs(P["folder"], exist_ok=True)
img.filepath_raw = albedo; img.file_format = "PNG"; img.save()
img.name = name + "_Albedo.png"
mat.name = name + "_Body"

# ---- face island -------------------------------------------------------------------------------
W, H = img.size; px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
uv = me.uv_layers.active.data
def colour_of_poly(p):
    u = np.mean([uv[l].uv[:] for l in p.loop_indices], axis=0)
    x = min(W - 1, max(0, int(u[0] * W))); y = min(H - 1, max(0, int(u[1] * H)))
    return px[y, x, :3]
pc = np.array([colour_of_poly(p) for p in me.polygons])
cen = np.array([p.center[:] for p in me.polygons]); nrm = np.array([p.normal[:] for p in me.polygons])
def skinlike(c):
    h, sat, v = colorsys.rgb_to_hsv(*[float(x) for x in c])
    return (h < 0.12 or h > 0.96) and 0.12 < sat < 0.75 and v > 0.3
# Turn the model so its face looks down -Y: the side of the head with the most skin-coloured area is the front.
import math
head = [i for i in range(len(cen)) if cen[i, 2] > (0.55 if ver == "battle" else 0.35) and skinlike(pc[i])]
area = np.array([me.polygons[i].area for i in range(len(cen))])
dirs = {"-Y": (1, -1), "+Y": (1, 1), "-X": (0, -1), "+X": (0, 1)}
score = {d: sum(area[i] for i in head if nrm[i, a] * sg > 0.5) for d, (a, sg) in dirs.items()}
facing = max(score, key=score.get)
# Tripo P2 GLBs all import looking down +X; the skin vote above is only reported (braids and bare arms can fool it).
facing = P.get("facing", "+X")
turn = {"-Y": 0, "+X": -90, "+Y": 180, "-X": 90}[facing]
if turn:
    from mathutils import Matrix
    me.transform(Matrix.Rotation(math.radians(turn), 4, 'Z')); me.update()
    cen = np.array([p.center[:] for p in me.polygons]); nrm = np.array([p.normal[:] for p in me.polygons])
# Rays along the centre line from the front: the head's face is the longest run of skin-like, front-facing polygons up top.
zmin_head = P.get("zmin_head", 0.55 if ver == "battle" else 0.35)
cand = [i for i in range(len(cen)) if abs(cen[i, 0]) < 0.03 and nrm[i, 1] < -0.55 and cen[i, 2] > zmin_head]
front = {}
for i in cand:
    zb = round(cen[i, 2], 2)
    if zb not in front or cen[i, 1] < cen[front[zb], 1]: front[zb] = i
zs = sorted(front); runs, cur = [], []
for z in zs:
    i = front[z]
    if skinlike(pc[i]) and (not cur or round(z - cur[-1][0], 2) <= 0.02): cur.append((z, i))
    else:
        if cur: runs.append(cur)
        cur = [(z, i)] if skinlike(pc[i]) else []
if cur: runs.append(cur)
if not runs and "cell" in P:  # no skin run on the centre line (a visor, a hat brim): the cell step below finds the face
    runs = [[(0.0, int(np.argmin(cen[:, 1])))]]
run = max(runs, key=len)
skin = np.median([pc[i] for _, i in run], axis=0)
# Grow over connected polygons of that colour that face forward.
key = {}; grp = [0] * len(me.vertices)
for v in me.vertices: grp[v.index] = key.setdefault(tuple(np.round(np.array(v.co[:]) * 1e4).astype(int)), len(key))
vp = defaultdict(set)
for p in me.polygons:
    for vi in p.vertices: vp[grp[vi]].add(p.index)
def nb(i):
    out = set()
    for vi in me.polygons[i].vertices: out |= vp[grp[vi]]
    return out
def grow(seed, tol):
    ok = lambda i: nrm[i, 1] < -0.15 and np.abs(pc[i] - skin).max() < tol
    face, stack = {seed}, [seed]
    while stack:
        i = stack.pop()
        for j in nb(i):
            if j not in face and ok(j): face.add(j); stack.append(j)
    return face
# Every polygon of the run is a seed candidate (a lens, nose tip or shine can be an island); keep the biggest island,
# with a tight colour match first and a wider one if the island stays small (a shaded or sculpted face).
face = set()
for tol in (0.12, 0.18, 0.25):
    for _, sd in run[::2]:
        if sd in face: continue
        f = grow(sd, tol)
        if len(f) > len(face): face = f
    if len(face) > 150: break
fz = cen[list(face), 2]; chin = float(fz.min()); top = float(fz.max())
chin = float(P.get("chin", chin)); top = float(P.get("top", top))  # set by hand where the island is off (a beard, a hat brim, the neck)
bpy.app.driver_namespace["prep_dbg"] = dict(face=set(face), cen=cen, nrm=nrm)
# Cell size from the face height (chin to hairline), capped by the lower-face width (the ears and a bald scalp would
# otherwise make it too big); the eye line is half the cell above the chin.
lower = [i for i in face if nrm[i, 1] < -0.6 and chin < cen[i, 2] < chin + 0.3 * (top - chin)]
width = 2 * float(np.percentile(np.abs(cen[lower, 0]), 97)) + 0.02 if lower else top - chin
S = round(min(0.95 * (top - chin), 1.4 * width) if ver == "world" else min(1.07 * (top - chin), 1.9 * width), 3)
cy = round(chin + 0.46 * S, 3)
if "cell" in P:
    # A known cell (world rulers on the base figure, Tools/Rulers/face_cells.py).
    cy, S = [round(float(x), 3) for x in P["cell"]]
    # The face is what the front camera sees inside the cell's circle (2026-12-22): every world ruler shares the base's
    # cell and faces -Y, so a ray test is enough. Growing by skin colour failed on the Tripo 3.1 textures (hat brims,
    # visors, fringes and lit-vs-albedo colour); a fringe or brim over the face would carry the features either way.
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons])
    inside = lambda i: (cen[i, 0] ** 2 + (cen[i, 2] - cy) ** 2) < (0.5 * S) ** 2
    face = set()
    for i in range(len(cen)):
        if not inside(i) or nrm[i, 1] > -0.05: continue
        hit = bvh.ray_cast(Vector((cen[i, 0], -10.0, cen[i, 2])), Vector((0, 1, 0)))
        if hit[2] == i: face.add(i)
    seed = min(face, key=lambda i: math.hypot(cen[i, 0], cen[i, 2] - cy))
    skin = pc[seed]
    fz = cen[list(face), 2]; chin = float(fz.min()); top = float(fz.max()); width = 0.0
# Grow 3 rings into the cell so the decal has room.
inc = lambda i: abs(cen[i, 0]) < S / 2 and abs(cen[i, 2] - cy) < S / 2 and nrm[i, 1] < 0.25
for _ in range(3):
    ring = {j for i in face for j in nb(i) if j not in face and inc(j)}
    face |= ring
polys = [[list(uv[l].uv) for l in me.polygons[i].loop_indices] for i in sorted(face)]
os.makedirs(P["source"], exist_ok=True)
slug = name.lower().replace("_", "-")
json.dump({"mesh": ob.name, "polygons": polys}, open(os.path.join(P["source"], f"{slug}-face-polys-uv0.json"), "w"))
json.dump({"comment": f"{name}: face cell from the faceless model's face skin island (chin {chin:.3f}, hairline {top:.3f}, lower-face width {width:.3f}): "
           f"size 0.95 x face height for world, 1.07 x for battle (capped by the lower-face width), centre 0.46 x size above the chin. Wears the shared {P['face']} face. See Docs/Styleguide/character-pipeline.md.",
           "centreX": 0.0, "centreY": round(cy / P.get("height", 1.0), 3), "size": round(S / P.get("height", 1.0), 3)}, open(os.path.join(P["folder"], name + "_Face.json"), "w"), indent=2)

# ---- joints ------------------------------------------------------------------------------------
V = np.array([v.co[:] for v in me.vertices])
L = V[V[:, 0] > 0]
torso = V[(np.abs(V[:, 0]) < 0.05) & (V[:, 2] > 0.1) & (V[:, 2] < chin)]
yb = float(np.median(torso[:, 1])) if len(torso) else 0.0
if ver == "battle":
    hips = 0.58 * chin; armz = 0.88 * chin; foot_z = 0.055
else:
    hips = 0.45 * chin; armz = 0.9 * chin; foot_z = 0.035
feet = L[L[:, 2] < 0.03]
fx = float(np.median(feet[:, 0])) if len(feet) else 0.06
fy = float(np.median(feet[:, 1])) if len(feet) else yb
toe_y = float(np.percentile(feet[:, 1], 5)) if len(feet) else yb - 0.06
band = L[(L[:, 2] > hips - 0.12) & (L[:, 2] < armz)]
tip = band[band[:, 0].argmax()]
ax = 0.4 * float(tip[0])
arm = np.array([ax, yb, armz]); t = np.array([tip[0], float(np.median(band[band[:, 0] > tip[0] - 0.04][:, 1])), tip[2]])
lerp = lambda a, b, k: [round(float(x), 3) for x in (a + (b - a) * k)]
J = lambda b, p, **kw: dict(bone=b, p=[round(float(x), 3) for x in p], **kw)
joints = [J("Hips", [0, yb, hips])]
if ver == "world":
    n = armz + 0.03
    joints += [J("Spine", [0, yb, hips + (n - hips) * 0.25]), J("Spine1", [0, yb, hips + (n - hips) * 0.5]),
               J("Spine2", [0, yb, hips + (n - hips) * 0.75]), J("Neck", [0, yb, n]), J("Head", [0, yb, n + 0.04])]
joints += [J("LeftShoulder", [0.3 * ax, yb, armz + 0.01]), J("LeftArm", arm),
           dict(bone="LeftForeArm", p=lerp(arm, t, 0.4)), dict(bone="LeftHand", p=lerp(arm, t, 0.72)),
           dict(bone="LeftHandMiddle1", p=lerp(arm, t, 0.86), scaleSubtree=True),
           J("LeftUpLeg", [0.6 * fx, yb, hips - 0.025]), J("LeftLeg", [0.85 * fx, (yb + fy) / 2, hips * 0.54]),
           J("LeftFoot", [fx, fy, foot_z]), J("LeftToeBase", [fx, toe_y + 0.01, 0.008])]
json.dump({"comment": f"Joints of {name}, estimated from its mesh by Tools/Rulers/prep_model.py (chin {chin:.3f}, hand tip {tip[0]:.3f},{tip[2]:.3f}): "
           "hips and shoulders from the chin height, the arm along the line to the hand tip, the feet from the soles. Blender space, height 1: "
           "x = the character's left, y = towards the back, z = up. The right side is mirrored.", "joints": joints},
          open(os.path.join(P["folder"], name + "_Joints.json"), "w"), indent=1)

# ---- export ------------------------------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.shade_smooth()
bpy.ops.export_scene.fbx(filepath=os.path.join(P["folder"], name + ".fbx"), use_selection=True, object_types={"MESH"},
    bake_space_transform=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
    mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False, add_leaf_bones=False, bake_anim=False)
ob.hide_render = True; ob.hide_set(True)
P["report"] = dict(name=name, facing=facing, polys=len(me.polygons), face=len(face), chin=round(chin, 3), top=round(top, 3), width=round(width, 3),
                   cell=(cy, S), skin=[round(float(x), 2) for x in skin], tip=[round(float(x), 3) for x in tip], yb=round(yb, 3))

