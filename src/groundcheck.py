"""Audit vertical joins of the public street mesh and parked vehicles.

Run in Blender with -- --file city.blend --stats stats.json --out ground.json.
Evaluates horizontal contact of the independent ground and kerb meshes at four
wheel locations and a grid in the central motor lanes. This tests static base
geometry, not traffic compliance or the serviceability of every footpath.
"""
from pathlib import Path
import bpy,sys,numpy as np,math,json,argparse
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'libs')]
from siteplan import AXES,nearer
from traffic import AXLE
def base():
    xyz=[];refs=[];names=[];starts=[0];offset=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob.display_type=='WIRE':continue
        me=ob.data
        if not len(me.polygons) or ob.parent or ob.animation_data:continue
        if 'Prototype' in me.name:continue
        if not ob.users_collection:continue
        coll=ob.users_collection[0]
        if any(s in coll.name for s in ('Parked','Traffic','Moving traffic','车流','私家车','Waiting','停靠','停车位')):continue
        matrix=np.array(ob.matrix_world)
        corners=np.array(ob.bound_box)@matrix[:3,:3].T+matrix[:3,3]
        lo=corners.min(0);hi=corners.max(0)
        if lo[2]>.558 or hi[2]<-.3 or lo[0]>1700. or hi[0]<-1814. or lo[1]>920. or hi[1]<-900.:continue
        v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3]
        poly=np.empty(len(me.loop_triangles)*3,'i4')
        me.loop_triangles.foreach_get('vertices',poly)
        poly=poly.reshape(-1,3)
        z=v[poly,2]
        poly=poly[(z.min(1)<.556)&(z.max(1)>-.33)]
        if len(poly)==0:continue
        v1,v2,v3=v[poly].transpose(1,0,2)
        n=np.cross(v2-v1,v3-v1)
        keep=(np.abs(n[:,2])>.002)&(np.abs(n[:,2])>.65*np.linalg.norm(n,axis=1))
        if not np.any(keep):continue
        p=poly[keep]
        used,idx=np.unique(p,return_inverse=True)
        xyz.append(v[used]);refs.append(idx.reshape(-1,3)+offset)
        offset+=len(used)
        names.append(ob.name);starts.append(starts[-1]+len(p))
    tree=BVHTree.FromPolygons(np.concatenate(xyz).tolist(),np.concatenate(refs).tolist(),all_triangles=True)
    print('static ground triangles',starts[-1],len(names),'objects')
    import bisect
    def trace(x,y,h=.49):
        q,n,i,d=tree.ray_cast(Vector((x,y,h)),Vector((0,0,-1)),1.32)
        if i is None:return -1.,'void'
        return float(q.z),names[bisect.bisect_right(starts,i)-1]
    return trace
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--file',required=True)
    p.add_argument('--stats',required=True)
    p.add_argument('--out',required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(Path(a.file).absolute()))
    rows=json.load(open(a.stats))
    test=base()
    report={}
    for category in ('car','bike'):
        queues=rows['mobility']['stats'][category+'_positions']
        issues=[];ct=0;large=0;affected=0
        for row in queues:
            x,y,z,t,num=row
            if nearer(x,y)>580:continue
            i=int(num)
            c,s=math.cos(t),math.sin(t)
            rear,front,r,q=AXLE[i if i<11 else 7] if category=='car' else (-.533,.538,.31,.0)
            pts=[]
            for dx in (rear,front):
                for dy in ([-q+.078,q-.078] if q else (0.,)):
                    h,name=test(x+c*dx-s*dy,y+s*dx+c*dy,z+.425)
                    pts.append((round(z-h,4),name))
            ct+=1
            if any(abs(h[0])>.065 for h in pts):
                affected+=1
                if any(abs(h[0])>.181 for h in pts):large+=1
                issues.append(dict(pose=row,contact=pts))
        report[category]=dict(tested=ct,above_65mm=affected,above_181mm=large,samples=issues)
        print(category,ct,affected,large)
    for axis in AXES:
        errors=[];n=0
        for t in np.arange(2.5,axis.L-2.5,1.):
            for d in (-1,1):
                for k in range(axis.counts(t)):
                    x,y,_=axis.at(t,d*(1.85+3.26*k))
                    z,name=test(x,y)
                    n+=1
                    if abs(z)>.046:errors.append([round(x,3),round(y,3),round(z,3),name])
        print(axis.name,n,len(errors))
        report[axis.name]=dict(tested=n,above_46mm=len(errors),samples=errors)
    Path(a.out).write_text(json.dumps(report,ensure_ascii=False,indent=1))
if __name__=='__main__':run()
