"""Object-space camera clearance and pack audit for the saved Blender film.

This check looks for geometry within a given distance of a sampled camera
path in a metric scene. It uses base meshes, native point distributions and
the evaluated four-channel car and train transforms. Decorative bevels and
atmospheric volumes do not participate. It does not test road regulations,
every possible collision or real survey accuracy.
"""
import sys,bpy,math,json,argparse,time
import numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import film
def args():
    p=argparse.ArgumentParser()
    p.add_argument('--file',required=True)
    p.add_argument('--out',default='work/clearance.json')
    p.add_argument('--routes')
    p.add_argument('--variants',type=int,nargs='+')
    p.add_argument('--samples')
    p.add_argument('--radius',type=float,default=2.5)
    p.add_argument('--skip-check',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def frame_rows(a):
    if a.samples:
        for i in json.loads(Path(a.samples).read_text()):yield i
    else:
        for n in range(1,len(film.NAMES)+1):
            first,last=film.times(n)
            for v in a.variants or [0]:
                for f in range(first,last+1):yield film.sample(n,f,v)
def saved_info():
    s=bpy.context.scene
    movies=[]
    for ob in s.objects:
        for mod in ob.modifiers:
            if mod.type in ['UV_PROJECT','MESH_CACHE','MESH_SEQUENCE_CACHE','OCEAN']:movies.append((ob.name,mod.type))
    aux=[(im.name,im.source) for im in bpy.data.images if im.source not in ('FILE','VIEWER','GENERATED')]
    result=dict(blender=bpy.app.version_string,scenes=len(bpy.data.scenes),
        cameras=len(bpy.data.cameras),objects=len(bpy.data.objects),meshes=len(bpy.data.meshes),
        materials=len(bpy.data.materials),lights=sum(o.type=='LIGHT' for o in s.objects),
        unique_mesh_faces=sum(len(me.polygons) for me in bpy.data.meshes),
        libraries=[l.filepath for l in bpy.data.libraries],packed_images=sum(bool(im.packed_file) for im in bpy.data.images),
        unpacked_images=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file],
        videos_or_sequences=aux,external_modifiers=movies,
        sound=[(i.name,bool(i.packed_file)) for i in bpy.data.sounds],
        frame_range=[s.frame_start,s.frame_end],fps=s.render.fps,size=[s.render.resolution_x,s.render.resolution_y],
        animated_visibility=[(fc.data_path,ac.name) for ac in bpy.data.actions for fc in ac.fcurves if 'hide_' in fc.data_path or 'visible_camera' in fc.data_path],
        native_marker_cuts=[])
    for m in sorted(s.timeline_markers,key=lambda a:a.frame):
        if not m.camera:continue
        s.frame_set(m.frame)
        pose=film.sample(film.shot(m.frame),m.frame)
        err=(s.camera.location-Vector(pose['eye'])).length
        result['native_marker_cuts'].append(dict(frame=m.frame,active=s.camera.name,bound=m.camera==s.camera,error=round(err,5)))
    s.frame_set(1)
    return result
def traffic_data(out):
    """Recover centres, bearings and axle rotations from the saved scene."""
    obs=sorted((o for o in bpy.context.scene.objects if 'route_index' in o),key=lambda o:o['route_index'])
    if not obs:return
    frames=range(1,1441)
    state=[];types=[];wheels=[]
    for i,ob in enumerate(obs):
        assert i==ob['route_index']
        types.append(ob['fleet_type'])
        fc=ob.animation_data.action.fcurves
        a=[fc.find('location',index=k) for k in (0,1)]
        a.append(fc.find('rotation_euler',index=2))
        state.append([[q.evaluate(f) for q in a] for f in frames])
        car=[]
        for child in ob.children:
            if child.animation_data and child.animation_data.action:
                q=child.animation_data.action.fcurves.find('rotation_euler',index=1)
                if q:car.append([q.evaluate(f) for f in frames])
        assert len(car)==2
        wheels.append(car)
    buses=[]
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and not o.hide_render and o.data.name.startswith('低地板公交'):
            buses.append([o.location.x,o.location.y,o.rotation_euler.z])
    np.savez_compressed(out,poses=np.array(state,dtype='f4'),model_id=np.array(types,dtype='i4'),
                        wheels=np.array(wheels,dtype='f4'),buses=np.array(buses,dtype='f4'))
    print('MOTION',len(obs),'routes and',len(buses),'buses',flush=True)
def transforms(ob,frames):
    """Return prototype, world origins, Z angles, scales and optional sample ids."""
    if 'placements' in ob and ob.modifiers:
        mod=ob.modifiers[0]
        if mod.type=='NODES':
            proto=mod[mod.node_group.interface.items_tree['Prototype'].identifier]
            m=ob.data
            n=len(m.vertices)
            def fetch(attr):
                v=np.zeros(n*3,dtype='f4')
                if attr:m.attributes[attr].data.foreach_get('vector',v)
                else:m.vertices.foreach_get('co',v)
                return v.reshape(-1,3).astype('f8')
            return proto,fetch(None),fetch('spin')[:,2],fetch('size'),None
    # Child trim geometry rides the same transform as the car body.
    # The tyre volumes are included in the body scan. Wheel overlays spin
    # around local Y and are audited separately in traffic_data.
    root=ob.parent if ob.parent and 'route_index' in ob.parent else ob
    if root.animation_data and root.animation_data.action:
        fs=root.animation_data.action.fcurves
        loc=[]
        for k in range(3):
            curve=fs.find('location',index=k)
            if curve is None:break
            loc.append([curve.evaluate(f) for f in frames])
        angle=fs.find('rotation_euler',index=2)
        if len(loc)==3 and angle:
            return ob,np.array(loc).T,np.array([angle.evaluate(f) for f in frames]),np.array([ob.scale]),np.arange(len(frames))
    return ob,np.array([ob.location]),np.array([ob.rotation_euler.z]),np.array([ob.scale]),None
def check(a,rows):
    total=len(rows);radius=a.radius
    frames=[int(v['f']) for v in rows]
    eye=np.array([v['eye'] for v in rows])
    d=np.full(total,radius)
    names=['']*total
    near=np.full((total,3),0.)
    first=np.min(eye,axis=0)-radius;last=np.max(eye,axis=0)+radius
    tested=0;hits=0;meshes=0;anim=0;stat=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob.display_type=='WIRE':continue
        if ob.parent and 'route_index' in ob.parent and ob.animation_data:continue
        proto,orig,angles,scales,ids=transforms(ob,frames)
        if not len(proto.data.polygons):continue
        meshes+=1
        bb=np.array(proto.bound_box)
        lo=bb.min(axis=0);hi=bb.max(axis=0)
        b=(hi+lo)*.5;h=(hi-lo)*.5
        v=scales*b;hh=np.abs(scales*h)
        c=np.cos(angles);s=np.sin(angles)
        ctr=orig+v
        ctr[:,0]=orig[:,0]+v[:,0]*c-v[:,1]*s
        ctr[:,1]=orig[:,1]+v[:,0]*s+v[:,1]*c
        size=np.zeros_like(orig)
        size[:,0]=hh[:,0]*abs(c)+hh[:,1]*abs(s)
        size[:,1]=hh[:,0]*abs(s)+hh[:,1]*abs(c)
        size[:,2]=hh[:,2]
        low=ctr-size;high=ctr+size
        if ids is not None:
            anim+=1
            filt=np.where(np.all((low<=eye+d[:,None]) & (high>=eye-d[:,None]),axis=1))[0]
            pairs=zip(filt,filt)
        else:
            stat+=len(orig)
            keep=np.where(np.all((low<=last) & (high>=first),axis=1))[0]
            pairs=((j,k) for j in keep for k in np.where(np.all((low[j]<=eye+d[:,None]) & (high[j]>=eye-d[:,None]),axis=1))[0])
        for j,k in pairs:
            scale=scales[j if len(scales)>1 else 0]
            t=eye[k]-orig[j]
            R=Vector(((t[0]*c[j]+t[1]*s[j])/scale[0],(t[1]*c[j]-t[0]*s[j])/scale[1],t[2]/scale[2]))
            ok,pt,normal,idx=proto.closest_point_on_mesh(R,distance=float(d[k]/min(abs(scale))))
            tested+=1
            if not ok:continue
            x,y,z=np.array(pt)*scale
            q=orig[j]+np.array([x*c[j]-y*s[j],y*c[j]+x*s[j],z])
            dist=np.linalg.norm(q-eye[k])
            if dist<d[k]:
                d[k]=dist;names[k]=proto.name
                near[k]=q;hits+=1
    closest={}
    for k,row in enumerate(rows):
        name=row['name']
        label=name.rsplit('_',1)[0]
        v=dict(sample=name,frame=row['f'],distance_m=float(round(d[k],4)),object=names[k],near=near[k].round(4).tolist())
        if label not in closest or v['distance_m']<closest[label]['distance_m']:closest[label]=v
    for key,v in closest.items():print('NEAR',v['sample'],v['distance_m'],v['object'],v['near'])
    return dict(range_m=radius,samples=total,mesh_groups=meshes,animated_mesh_objects=anim,static_mesh_placements=stat,
        queries=tested,closest=closest,under_60cm=[(rows[k]['name'],float(round(d[k],4)),names[k]) for k in range(len(rows)) if d[k]<.60])
if __name__=='__main__':
    a=args()
    t=time.monotonic()
    bpy.ops.wm.open_mainfile(filepath=str(Path(a.file).resolve()))
    r=saved_info()
    print('Scene summary',r,flush=True)
    if not a.skip_check:r['camera_check']=check(a,list(frame_rows(a)))
    out=Path(a.out);out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(r,ensure_ascii=False,indent=2))
    if a.routes:traffic_data(a.routes)
    print('AUDIT',round(time.monotonic()-t,2),'seconds',flush=True)
