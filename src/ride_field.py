"""Measure the street enclosure and the paths of sound emitters along R01.

Run read-only in Blender 4.5 from the source kit, passing the packed project
and a new .npz file after --. The sample data drive ride_sound.py. Only broad
fixed surfaces contribute to acoustic occlusion. This is an approximation for
an original soundtrack, not a numerical room impulse response simulator.
"""
from pathlib import Path
import sys,math,bpy
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np

def world(s,lo,hi):
    """Build a collision mesh from the main envelopes plus the road deck."""
    n=0
    xyz=[];tri=[]
    for o in s.objects:
        if o.type!='MESH' or o.hide_render or o.parent or o.animation_data or o.display_type=='WIRE':continue
        m=o.data
        if not len(m.polygons) or 'placements' in o:continue
        tr=np.array(o.matrix_world)
        box=np.array(o.bound_box)@tr[:3,:3].T+tr[:3,3]
        if (box.min(0)>hi).any() or (box.max(0)<lo).any():continue
        v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)@tr[:3,:3].T+tr[:3,3]
        a=np.empty(len(m.loop_triangles)*3,'i4')
        m.loop_triangles.foreach_get('vertices',a)
        a=a.reshape(-1,3)
        if not len(a):continue
        mid=v[a].mean(1)
        a=a[((mid>lo-220.)&(mid<hi+220.)).all(1)]
        v1,v2,v3=v[a].transpose(1,0,2)
        norm=np.linalg.norm(np.cross(v2-v1,v3-v1),axis=1)
        a=a[norm>.106]
        if not len(a):continue
        used,idx=np.unique(a,return_inverse=True)
        xyz.append(v[used]);tri.append(idx.reshape(-1,3)+n)
        n+=len(used)
    verts=np.concatenate(xyz);ids=np.concatenate(tri)
    print('Fixed acoustic surfaces',len(tri),'objects',len(ids),'triangles',flush=True)
    return BVHTree.FromPolygons(verts.tolist(),ids.tolist(),all_triangles=True),len(ids)
def evaluate(path,output):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    f=list(range(1,s.frame_end+1))
    assert len(f)==1440 and s.render.fps==24
    cam=next(o for o in s.objects if o.get('route_id')=='r01')
    def channel(o,attr,i):
        anim=o.animation_data
        c=next(t for layer in anim.action.layers for strip in layer.strips for bag in strip.channelbags
               if bag.slot==anim.action_slot for t in bag.fcurves if t.data_path==attr and t.array_index==i)
        return np.array([c.evaluate(j) for j in f])
    def pos(o):return np.column_stack([channel(o,'location',i) for i in range(3)])
    eye=pos(cam)
    rot=np.column_stack([channel(cam,'rotation_quaternion',i) for i in range(4)])
    right=np.array([Quaternion(a).normalized()@Vector((1,0,0)) for a in rot])
    tree,ntri=world(s,eye.min(0)-130,eye.max(0)+130)
    train=[];types=[];src=[]
    for o in sorted((o for o in s.objects if 'route_index' in o),key=lambda ob:ob['route_index']):
        assert o['route_index']==len(types)
        types.append(o['fleet_type'])
        src.append(np.column_stack([channel(o,'location',k) for k in (0,1)]+[np.full(len(f),.471)]))
    ncar=len(src)
    for t in ('13 001','13 006'):
        for i in range(1,7):
            o=s.objects[f'{t} · {i:02d} 车体']
            tr=pos(o)
            yaw=channel(o,'rotation_euler',2)
            for d in (-6.3,6.3):
                dot=tr+d*np.column_stack([-np.sin(yaw),np.cos(yaw),np.zeros(len(yaw))])
                dot[:,2]+=.45
                src.append(dot)
    assert ncar==172 and len(src)==196
    src=np.stack(src)
    delta=src-eye[None]
    dist=np.linalg.norm(delta,axis=2)
    direct=np.zeros(dist.shape,dtype=bool)
    # A Fibonacci distribution over the unit sphere to estimate nearby
    # reflective walls, roof, ground and the opening angle to the sky.
    N=192
    k=np.arange(N)
    z=1.-(2*k+1)/N
    az=k*math.pi*(3.-math.sqrt(5.))
    x=np.sqrt(1.-z*z)
    dirs=np.column_stack([np.cos(az)*x,np.sin(az)*x,z])
    rays=[Vector(v) for v in dirs]
    returns=np.full((len(f),N),130.,dtype='f4')
    n=0
    for j,p in enumerate(eye):
        point=Vector(p)
        for i in np.where(dist[:,j]<115.)[0]:
            n+=1
            hit,_,_,d=tree.ray_cast(point,Vector(delta[i,j]).normalized(),float(dist[i,j]-.035))
            direct[i,j]=hit is None
        for k,r in enumerate(rays):
            hit,_,_,d=tree.ray_cast(point,r,130.)
            if hit is not None:returns[j,k]=d
    assert returns.min()>.20
    output.parent.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(output,eye=eye,right=right,sources=src,types=np.array(types),audible=direct,
                        distance=dist,dirs=dirs,returns=returns,triangles=[ntri],rays=[n+N*len(f)])
    print('R01 positions',len(f),'vehicle paths',ncar,'rail emitters',len(src)-ncar,
          'visibility rays',n,'enclosure rays',len(f)*N,flush=True)
    sky=dirs[:,2]>.71
    roofs=np.median(returns[:,sky],axis=1)
    print('Covered segments',[(round((j+1)/24,2),bool(roofs[j+1]<6.)) for j in np.where(np.diff((roofs<6.).astype(int)))[0]],flush=True)
if __name__=='__main__':
    evaluate(*map(Path,sys.argv[-2:]))
