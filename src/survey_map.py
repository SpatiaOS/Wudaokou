"""Overhead photographic index of the set, aligned to the local metre grid.

No film camera or orthophoto is used. Render one top-down orthographic view
from a read-only copy and take its exact bounds from geo/mapview.json.
"""
from pathlib import Path
import bpy,os,sys,argparse,json,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from shoot import enable

def run(a):
    geo=json.loads((ROOT/'geo/mapview.json').read_text())
    x0,y0,x1,y1=geo['bounds_m']
    step=geo['pixel_m']*a.divisor
    w=round((x1-x0)/step)
    h=round((y1-y0)/step)
    assert abs(w*step-(x1-x0))<.0001 and abs(h*step-(y1-y0))<.0001
    bpy.ops.wm.open_mainfile(filepath=str(a.file.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    enable(s,a.device)
    s.render.use_motion_blur=False
    s.render.use_sequencer=False
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.pixel_aspect_x=s.render.pixel_aspect_y=1.
    s.render.threads_mode='FIXED'
    s.render.threads=a.threads
    s.cycles.denoising_use_gpu=a.device in ('AUTO','OPTIX','CUDA')
    s.cycles.samples=a.spp
    s.cycles.adaptive_threshold=a.threshold
    s.cycles.adaptive_min_samples=min(a.minimum,a.spp)
    s.cycles.seed=0
    if s.use_nodes:
        t=s.node_tree
        comp=next(n for n in t.nodes if n.type=='COMPOSITE')
        chroma=next(n for n in t.nodes if n.type=='HUE_SAT')
        t.links.new(chroma.outputs[0],comp.inputs[0])
    cam=bpy.data.cameras.new('Overhead  •  North up')
    cam.type='ORTHO'
    cam.ortho_scale=max(x1-x0,y1-y0)
    cam.clip_start=.1
    cam.clip_end=geo['height_m']+100.
    ob=bpy.data.objects.new('五道口  /  中心区俯拍',cam)
    ob.location=((x0+x1)/2,(y0+y1)/2,geo['height_m'])
    s.collection.objects.link(ob)
    s.camera=ob
    s.frame_set(geo['frame'])
    bpy.context.view_layer.update()
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='8'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=20
    a.out=a.out.resolve()
    a.out.parent.mkdir(exist_ok=True,parents=True)
    tmp=a.out.with_name('.tmp-'+a.out.name)
    s.render.filepath=str(tmp)
    start=time.monotonic()
    print('INDEX',s.frame_current,w,h,tuple(ob.location),step,'m/px',flush=True)
    bpy.ops.render.render(write_still=True)
    os.replace(tmp,a.out)
    print('WRITTEN',a.out.name,a.out.stat().st_size,round(time.monotonic()-start,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--device',default=os.getenv('DEVICE','CPU'))
    p.add_argument('--threads',type=int,default=int(os.getenv('THREADS',12)))
    p.add_argument('--spp',type=int,default=144)
    p.add_argument('--minimum',type=int,default=24)
    p.add_argument('--threshold',type=float,default=.013)
    p.add_argument('--divisor',type=int,default=1)
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
