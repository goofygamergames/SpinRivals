"""Rebuild a sculpted button nose on a Tripo battle-ruler model (Blender, run in background).

Tripo can turn the shadow under a sculpted nose into a pit that reads as a nostril. This fits a smooth
surface through the face around the nose, subdivides that patch, and sets it to the surface plus a soft
button nose like Elara's (height-1 model units: about 1.1 cm out, 1.6 cm wide), with a softer underside.
Shading elsewhere keeps the model's own normals. Model must be scaled to about 1 unit tall, facing -Y.

  blender -b --factory-startup -P Tools/Models/rebuild_nose.py -- <in.glb> <out.glb>
"""
import bpy, os, numpy as np, collections
from mathutils import Vector
import sys
a=sys.argv[sys.argv.index('--')+1:]; src,out=a[0],a[1]
if os.path.exists(out): os.remove(out)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
m=next(o for o in bpy.context.scene.objects if o.type=='MESH'); me=m.data; mw=m.matrix_world; inv=mw.inverted(); R3=np.array(mw.to_3x3())
import bmesh
W0=np.array([list(mw@v.co) for v in me.vertices]); z1=W0[:,2].max()
up0=np.where(W0[:,2]>z1-0.3)[0]; n0=W0[up0[np.argmin(W0[up0,1])]]
bm=bmesh.new(); bm.from_mesh(me)
def inpatch(v):
    p=mw@v.co; return abs(p.x-n0[0])<0.035 and -0.03<p.z-n0[2]<0.04 and p.y<n0[1]+0.03
fs=[f for f in bm.faces if all(inpatch(v) for v in f.verts)]
es=list({e for f in fs for e in f.edges})
bmesh.ops.subdivide_edges(bm,edges=es,cuts=2,use_grid_fill=True)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
print('subdivided faces',len(fs)); bm.to_mesh(me); bm.free(); me.update()
orig=np.array([list(c.vector) for c in me.corner_normals])
W=np.array([list(mw@v.co) for v in me.vertices]); z1=W[:,2].max()
up=np.where(W[:,2]>z1-0.3)[0]; ni=up[np.argmin(W[up,1])]; nose=W[ni].copy()
dx=W[:,0]-nose[0]; dz=W[:,2]-nose[2]; dn=np.hypot(dx,dz)
def feats(x,z): return np.stack([x**a*z**b for a in range(5) for b in range(5) if a+b<=4 and a%2==0],1)
# fit the face surface on a ring around the nose, front verts only
cand=np.where((np.abs(dx)<0.055)&(dz>-0.04)&(dz<0.07)&(W[:,1]<nose[1]+0.05))[0]
fit=cand[dn[cand]>0.035]
for it in range(5):
    coef,*_=np.linalg.lstsq(feats(dx[fit],dz[fit]),W[fit,1],rcond=None)
    r=W[fit,1]-feats(dx[fit],dz[fit])@coef
    fit=fit[np.abs(r)<max(3*np.sqrt((r**2).mean()),0.002)]
F=lambda i: feats(dx[i],dz[i])@coef
reg=cand[np.abs(W[cand,1]-F(cand))<0.03]
prot=F(np.array([ni]))[0]-nose[1]
# measure the clean upper flank of the original nose for its size
upper=reg[(dz[reg]>0)&(np.abs(dx[reg])<0.004)]; pu=F(upper)-W[upper,1]
half_up=dz[upper][np.argmin(np.abs(pu-prot/2))]
side=reg[(np.abs(dz[reg])<0.004)]; ps=F(side)-W[side,1]
half_x=np.abs(dx[side])[np.argmin(np.abs(ps-prot/2))]
print('nose',np.round(nose,4),'prot',round(prot,4),'half_up',round(half_up,4),'half_x',round(half_x,4),'fit',len(fit),'reg',len(reg))
prot=0.011; sx=0.008; szu=0.009; szd=0.012
cz=0.002  # bulk a little above the tip
def target(i):
    zz=dz[i]-cz; sz=np.where(zz>0,szu,szd); g=np.exp(-(dx[i]**2/(2*sx**2)+zz**2/(2*sz**2)))
    return F(i)-prot*g
ss=lambda t: np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
w=ss((0.05-np.abs(dx[reg]))/0.015)*ss((0.065-dz[reg])/0.015)*ss((dz[reg]+0.035)/0.012)
ty=target(reg); newY=W[reg,1]+w*(ty-W[reg,1])
for k,i in enumerate(reg): me.vertices[i].co=inv@Vector((W[i,0],newY[k],W[i,2]))
print('moved',int((w>0).sum()),'max shift %.4f'%np.abs(newY-W[reg,1]).max())
me.update()
# normals: in the region use position-welded geometric normals, elsewhere keep the original ones
key=[tuple(np.round(mw@v.co,5)) for v in me.vertices]; gid={}; g=[gid.setdefault(k,len(gid)) for k in key]
GN=np.zeros((len(gid),3))
for p in me.polygons:
    for vi in p.vertices: GN[g[vi]]+=np.array(p.normal)*p.area
GN/=np.linalg.norm(GN,axis=1,keepdims=True)+1e-12
wv=np.zeros(len(W)); wv[reg]=ss((0.055-np.abs(dx[reg]))/0.012)*ss((0.07-dz[reg])/0.012)*ss((dz[reg]+0.04)/0.012)
new=orig.copy()
for li,l in enumerate(me.loops):
    a=wv[l.vertex_index]
    if a>0: v=(1-a)*orig[li]+a*GN[g[l.vertex_index]]; new[li]=v/np.linalg.norm(v)
me.normals_split_custom_set([tuple(x) for x in new]); me.update()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',use_selection=True)
print('OUT',os.path.getsize(out))
