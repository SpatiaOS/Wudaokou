"""Render a separate, map-aligned, 360 degree photograph from the packed city.
Call Blender with -b -P src/panorama.py -- --file <project> --spots <json> --out <dir>.
Every location is evaluated with a native spherical camera in the 3D scene.
Does not save to the opened project. The viewer never feeds images back to it.
"""
import os,sys,bpy,argparse,json,time,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from shoot import enable
def run(a):
    spots=json.loads(a.spots.read_text())
    if a.names:spots=[v for v in spots if v['name'] in a.names]
    if a.partition:spots=spots[a.partition[0]::a.partition[1]]
    assert spots
    bpy.ops.wm.open_mainfile(filepath=str(a.file.resolve()),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    enable(scene,a.device)
    scene.render.resolution_x=a.width;scene.render.resolution_y=a.width//2
    scene.render.resolution_percentage=100
    scene.render.use_motion_blur=False
    scene.render.use_sequencer=False
    scene.render.threads_mode='FIXED';scene.render.threads=a.threads
    scene.render.use_persistent_data=True
    scene.cycles.denoising_use_gpu=a.device in ('AUTO','CUDA','OPTIX')
    scene.cycles.samples=a.spp
    scene.cycles.adaptive_min_samples=min(a.min_samples,a.spp)
    scene.cycles.adaptive_threshold=a.threshold
    scene.cycles.seed=0
    if a.jpeg:
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=a.jpeg
    else:
        scene.render.image_settings.file_format='PNG'
        scene.render.image_settings.color_depth=str(a.bits)
        scene.render.image_settings.compression=25
    scene.render.image_settings.color_mode='RGB'
    # Light bleed and falloff of a sensor frame have no physical equivalent on
    # a sphere. Route color-graded linear pixels to the same AgX display transform.
    if scene.use_nodes:
        t=scene.node_tree
        comp=next(n for n in t.nodes if n.type=='COMPOSITE')
        chroma=next(n for n in t.nodes if n.type=='HUE_SAT')
        t.links.new(chroma.outputs[0],comp.inputs[0])
    for marker in list(scene.timeline_markers):scene.timeline_markers.remove(marker)
    c=bpy.data.cameras.new('360° • north at centre')
    ob=bpy.data.objects.new('路口实景  /  Spherical camera',c)
    c.type='PANO';c.panorama_type='EQUIRECTANGULAR'
    c.clip_start=.025;c.clip_end=56000;c.dof.use_dof=False
    ob.rotation_euler=(math.pi*.5,0.,0.)
    scene.collection.objects.link(ob);scene.camera=ob
    a.out=a.out.resolve();a.out.mkdir(exist_ok=True,parents=True)
    for point in spots:
        name=point['name'];suffix='jpg' if a.jpeg else 'png'
        dst=a.out/(name+'.'+suffix)
        if dst.is_file() and dst.stat().st_size>8192 and not a.replace:continue
        t=time.monotonic()
        scene.frame_set(point['f'])
        ob.location=point['eye']
        scene.view_settings.exposure+=point.get('ev',0.)
        bpy.context.view_layer.update()
        tmp=a.out/('.wip-'+name+'.'+suffix)
        scene.render.filepath=str(tmp)
        print('SPHERE',name,point['f'],list(ob.location),scene.view_settings.exposure,flush=True)
        bpy.ops.render.render(write_still=True)
        os.replace(tmp,dst)
        print('WRITTEN',name,dst.stat().st_size,'bytes',round(time.monotonic()-t,3),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=Path,required=True)
    p.add_argument('--spots',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--names',nargs='+')
    p.add_argument('--partition',nargs=2,type=int)
    p.add_argument('--width',type=int,default=8192)
    p.add_argument('--bits',type=int,default=8,choices=(8,16))
    p.add_argument('--jpeg',type=int)
    p.add_argument('--replace',action='store_true')
    p.add_argument('--spp',type=int,default=384)
    p.add_argument('--min-samples',type=int,default=48)
    p.add_argument('--threshold',type=float,default=.008)
    p.add_argument('--device',default=os.getenv('DEVICE','AUTO'))
    p.add_argument('--threads',type=int,default=int(os.getenv('THREADS',12)))
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
