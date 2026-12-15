"""Measure coplanar areas on street-level slabs in the detailed districts.
Run in Blender. This is a broad-phase estimate; occluded soffits are included.
"""
import sys,json,math,collections,bpy,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'libs')]
import shapely as shp
def load():
    levels=collections.defaultdict(list)
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob.parent or ob.animation_data:continue
        A=ob.data
        if not len(A.polygons):continue
        m=np.array(ob.matrix_world)
        corners=np.array(ob.bound_box)@m[:3,:3].T+m[:3,3]
        lo=corners.min(0);hi=corners.max(0)
        if lo[2]>.66 or hi[2]<-.02 or lo[0]>730 or hi[0]<-1050 or lo[1]>815 or hi[1]<-680:continue
        v=np.empty(len(A.vertices)*3,'f4');A.vertices.foreach_get('co',v)
        v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        t=np.empty(len(A.loop_triangles)*3,'i4')
        A.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
        pts=v[t]
        keep=np.where((pts[:,:,2].ptp(1)<.000035)&(pts[:,0,2]>=-.021)&(pts[:,0,2]<.51)&(pts[:,:,0].max(1)>-950)&(pts[:,:,0].min(1)<636)&(pts[:,:,1].max(1)>-560)&(pts[:,:,1].min(1)<785))[0]
        if not len(keep):continue
        a=pts[keep]
        area=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,2]
        for j in np.where(area>.11)[0]:
            pos=a[j]
            tri=A.loop_triangles[keep[j]]
            material=A.materials[tri.material_index].name if len(A.materials) else '?'
            levels[round(float(pos[0,2]),4)].append((pos[:,:2],ob.name,material))
    return levels
def intersect():
    from groundcheck import base
    trace=base()
    levels=load();measures=collections.Counter();sample={}
    for z,rows in levels.items():
        if len(rows)<2:continue
        shapes=shp.polygons([r[0] for r in rows]);tree=shp.STRtree(shapes)
        a,b=tree.query(shapes,predicate='intersects')
        k=a<b
        a=a[k];b=b[k]
        if not len(a):continue
        pairs=shp.intersection(shapes[a],shapes[b])
        area=shp.area(pairs)
        for i in np.where(area>.048)[0]:
            u=rows[a[i]];v=rows[b[i]]
            xp,yp=pairs[i].representative_point().coords[0]
            if trace(xp,yp,.555)[0]-z>.001:continue
            if u[1:]==v[1:]:continue
            key=(z,u[1],u[2],v[1],v[2])
            if key not in sample or sample[key][0]<area[i]:
                sample[key]=(area[i],pairs[i].representative_point().coords[0])
            measures[key]+=area[i]
    return [dict(z=k[0],objects=[k[1],k[3]],materials=[k[2],k[4]],area=round(v,3),loc=[round(x,2) for x in sample[k][1]]) for k,v in measures.most_common()]
if __name__=='__main__':
    path,out=sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()))
    report=intersect()
    Path(out).write_text(json.dumps(report,ensure_ascii=False,indent=1))
    print('Coplanarity candidates',len(report),flush=True)
