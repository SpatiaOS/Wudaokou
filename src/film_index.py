"""Export the time-coded camera track from the native .blend.
Run with bpy or blender -b -P src/film_index.py -- --file FILM --index ui/track.js
and optionally --csv PATH. This utility is read-only with respect to the city.
"""
import bpy,sys,math,argparse,json,csv
from pathlib import Path
from mathutils import Vector,Quaternion
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
import film
def main(a):
    bpy.ops.wm.open_mainfile(filepath=str(a.file.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    cuts=sorted((m.frame,m.camera) for m in s.timeline_markers if m.camera)
    assert tuple(k for k,c in cuts)==film.STARTS[:-1]
    assert s.render.fps==24 and s.frame_start==1 and s.frame_end==1440
    index={'fps':24,'cuts':[]}
    records=[]
    pos_err=0.;dir_err=0.
    for num,(start,camera) in enumerate(cuts,1):
        stop=film.STARTS[num]-1
        assert camera.parent is None and camera.rotation_mode=='QUATERNION'
        fc=camera.animation_data.action.fcurves
        p=[fc.find('location',index=i) for i in range(3)]
        r=[fc.find('rotation_quaternion',index=i) for i in range(4)]
        sensor=camera.data.sensor_width
        lens=camera.data.lens
        assert camera.data.sensor_fit in ('AUTO','HORIZONTAL') and camera.data.type=='PERSP'
        cn,en=film.NAMES[num-1].split('  /  ')
        clip=dict(id=num,start=start,end=stop,cn=cn,en=en,lens=round(lens,4),sensor=round(sensor,4),
                  shift=round(camera.data.shift_y,6),path=[])
        for f in range(start,stop+1):
            eye=Vector([curve.evaluate(f) for curve in p])
            rot=Quaternion([curve.evaluate(f) for curve in r]).normalized()
            view=rot@Vector([0,0,-1])
            yaw=math.degrees(math.atan2(view.x,view.y))%360
            pitch=math.degrees(math.asin(view.z))
            row=[round(v,4) for v in [*eye,yaw,pitch]]
            clip['path'].append(row)
            truth=film.sample(num,f)
            pos_err=max(pos_err,(eye-Vector(truth['eye'])).length)
            dir_err=max(dir_err,(view-(Vector(truth['to'])-eye).normalized()).length)
            assert abs(truth['lens']-lens)<.0001
            records.append([f,round((f-1)/24,6),num,cn,en,*row,clip['lens'],clip['shift']])
        index['cuts'].append(clip)
    assert pos_err<.0005 and dir_err<.0005 and len(records)==1440
    if a.csv:
        a.csv.parent.mkdir(exist_ok=True,parents=True)
        with a.csv.open('w',encoding='utf-8-sig',newline='') as file:
            wr=csv.writer(file)
            wr.writerow(['frame','seconds','shot','title_zh','title_en','east_m','north_m','height_m','yaw_deg_from_north','pitch_deg','lens_mm','shift_y'])
            wr.writerows(records)
    a.index.parent.mkdir(exist_ok=True,parents=True)
    a.index.write_text('window.FEATURE='+json.dumps(index,ensure_ascii=False,separators=(',',':'))+';\n')
    print(len(records),'native transforms',len(cuts),'cameras. Max differences (m, unit vector)',pos_err,dir_err)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path,default=BASE/'delivery/Wudaokou.blend')
    p.add_argument('--index',type=Path,default=BASE/'delivery/Tour/ui/track.js')
    p.add_argument('--csv',type=Path)
    main(p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]))

