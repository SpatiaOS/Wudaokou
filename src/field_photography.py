"""Supplementary pinhole comparisons, read-only Blender 4.5.

The camera file contains only numbers: approximate geographic pose, lens
and sensor aspect. Use --file, --cameras and --out. Read no street photos,
map tiles or external media. The script never saves changes to the city.
"""
from pathlib import Path
import math,sys,time,argparse,bpy,os,json
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from shoot import enable
def run(a):
    bpy.ops.wm.open_mainfile(filepath=str(a.file.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    enable(s,os.getenv('DEVICE','CPU'))
    s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('THREADS',12))
    s.cycles.samples=a.samples;s.cycles.adaptive_min_samples=a.minimum
    s.cycles.adaptive_threshold=a.threshold
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu=os.getenv('DEVICE','CPU') in ('OPTIX','CUDA')
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    c=bpy.data.cameras.new('Survey');c.clip_start=.06;c.clip_end=56000.;c.sensor_width=36.
    camera=bpy.data.objects.new('Sight line',c)
    s.collection.objects.link(camera);s.camera=camera
    s.render.use_motion_blur=False
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
    s.render.resolution_percentage=100
    a.out.mkdir(parents=True,exist_ok=True)
    for row in json.loads(a.cameras.read_text()):
        name=row['name']
        if a.single and name not in a.single:continue
        final=a.out.resolve()/(name+'.jpg')
        if final.exists() and final.stat().st_size>4096:continue
        tick=time.monotonic()
        w,h=row['ratio']
        s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*h/w)
        s.frame_set(row['f'])
        c.lens=row['lens'];c.shift_y=row['shift']
        camera.location=row['eye']
        camera.rotation_euler=(Vector(row['to'])-camera.location).to_track_quat('-Z','Y').to_euler()
        for n in s.node_tree.nodes:
            if n.type=='BLUR' and 'Edge falloff' in n.label:
                n.use_relative=False
                n.inputs['Size'].default_value=(938.*a.width/3840,864.*s.render.resolution_y/2160.)
        tmp=final.with_name('.draft-'+final.name)
        s.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        os.replace(tmp,final)
        print('RESULT',name,round(time.monotonic()-tick,3),'s',final.stat().st_size,'bytes',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path,required=True)
    p.add_argument('--cameras',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=196)
    p.add_argument('--threshold',type=float,default=.0103)
    p.add_argument('--minimum',type=int,default=40)
    p.add_argument('--single',nargs='+')
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
