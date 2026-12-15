"""Read and verify the native uninterrupted R01 camera without changing the project.

Use Blender 4.5 background with -P src/route_index.py -- --file PROJECT
--out DIRECTORY. The output samples can be passed directly to clearance.py
for a new collision audit and to the audio spatialisation pass.
"""
import bpy,sys,math,json,csv,argparse
from mathutils import Quaternion,Vector
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import through

def audit(path,out):
    out.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert len(s.timeline_markers)==12 and s.render.fps==24
    cams=[o for o in s.objects if o.type=='CAMERA' and o.get('route_id')=='r01']
    assert len(cams)==1 and all(m.camera!=cams[0] for m in s.timeline_markers)
    def channels(obj):
        # Blender 4.5 creates slots for both the object and camera lens in
        # one action. The legacy FCurves accessor returns only its first slot.
        anim=obj.animation_data
        bags=[bag for layer in anim.action.layers for strip in layer.strips
              for bag in strip.channelbags if bag.slot==anim.action_slot]
        assert len(bags)==1
        return {(fc.data_path,fc.array_index):fc for fc in bags[0].fcurves}
    c=cams[0];fc=channels(c)
    assert c.parent is None and c.rotation_mode=='QUATERNION' and c.data.type=='PERSP'
    loc=[fc['location',k] for k in range(3)]
    rot=[fc['rotation_quaternion',k] for k in range(4)]
    lens=channels(c.data)['lens',0]
    channels_all=loc+rot+[lens]
    assert all(len(ch.keyframe_points)==1444 and all(k.co.x==i-1 for i,k in enumerate(ch.keyframe_points)) for ch in channels_all)
    interp=sorted(set(k.interpolation for ch in channels_all for k in ch.keyframe_points))
    assert interp==["LINEAR"],interp
    subframe=[]
    for f in range(1,1440):
        # Compare shutter boundaries and midframes with the continuous spline.
        for offset in (.23,.5,.77):
            sub=f+offset
            t=(sub-1.)/24.
            x,y,z,a,b,bank=through.pose(t)
            a,b,bank=map(math.radians,(a,b,bank))
            u=max(0.,min(1.,(t-52.15)/7.8))
            row=dict(eye=(x,y,z),to=(x+28*math.sin(a)*math.cos(b),y+28*math.cos(a)*math.cos(b),z+28*math.sin(b)),roll=-bank,lens=22.67+5.83*u*u*(3.-2.*u))
            pos=Vector([curve.evaluate(sub) for curve in loc])
            q=Quaternion([curve.evaluate(sub) for curve in rot]).normalized()
            target=(Vector(row['to'])-Vector(row['eye'])).to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),row['roll'])
            subframe.append([(pos-Vector(row['eye'])).length,((q@Vector((0,0,-1)))-(target@Vector((0,0,-1)))).length,
                ((q@Vector((0,1,0)))-(target@Vector((0,1,0)))).length,abs(lens.evaluate(sub)-row['lens'])])
    residual=np.asarray(subframe).max(axis=0)
    print('Subframes',interp,residual,flush=True)
    assert residual[0]<.005 and max(residual[1:3])<.0002 and residual[3]<.001,residual
    pts=[];info=[];poserr=[];angerr=[];rollerr=[]
    for f in range(s.frame_start,s.frame_end+1):
        pos=Vector([curve.evaluate(f) for curve in loc])
        q=Quaternion([curve.evaluate(f) for curve in rot]).normalized()
        v=q@Vector((0,0,-1))
        row=through.sample(f)
        poserr.append((pos-Vector(row['eye'])).length)
        draft=(Vector(row['to'])-pos).normalized()
        angerr.append((v-draft).length)
        rotation=draft.to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),row['roll'])
        rollerr.append(((q@Vector((0,1,0)))-(rotation@Vector((0,1,0)))).length)
        assert abs(row['lens']-lens.evaluate(f))<1e-5
        row.update(eye=tuple(pos),to=tuple(pos+v*18))
        pts.append(row)
        info.append([f,round((f-1)/24.,7),*pos,row['yaw'],row['pitch'],math.degrees(row['roll']),lens.evaluate(f)])
    assert len(pts)==1440
    errors=[max(poserr),max(angerr),max(rollerr)]
    assert max(errors)<.00008,errors
    with open(out/'route.csv','w',encoding='utf-8-sig',newline='') as file:
        wr=csv.writer(file);wr.writerow(['frame','seconds','east_m','north_m','height_m','yaw_deg_from_north','pitch_deg','roll_deg','lens_mm'])
        wr.writerows(info)
    (out/'through.json').write_text(json.dumps(pts,separators=(',',':')))
    x=np.array(info)
    vel=np.diff(x[:,2:5],axis=0)*24
    speed=np.linalg.norm(vel,axis=1)
    acc=np.linalg.norm(np.diff(vel,axis=0)*24,axis=1)
    d=(np.diff(x[:,5:8],axis=0)+180)%360-180
    maxrate=np.abs(d*24).max(axis=0)
    results=dict(camera=c.name,interpolation=interp,subframe_max_error=residual.tolist(),subframes_checked=len(subframe),native_frames=len(pts),path_m=round(float(speed.sum()/24),3),
                 min_speed_m_s=round(float(speed.min()),3),max_speed_m_s=round(float(speed.max()),3),
                 max_acceleration_m_s2=round(float(acc.max()),3),
                 max_rates_deg_s=maxrate.round(4).tolist(),error_xyz_m=errors[0],error_forward=errors[1],error_up=errors[2])
    print('TRAVERSE',results,flush=True)
    (out/'route_stats.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    audit(a.file,a.out)
