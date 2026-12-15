"""Cycles preview and sequence renderer for the packed scene.
Run blender -b city.blend -P src/shoot.py -- --frames 1 601 --width 1600
Use --views A07 C04 C16 to shoot native independent cameras on copies in memory.
Use --route with --seq 1 1441 1 to export the continuous R01 camera.
The project and its film markers are never saved by this script.
"""
import bpy,sys,os,time,math,json,argparse
from pathlib import Path
from mathutils import Vector
def enable(scene,mode):
    if mode=='CPU':
        scene.cycles.device='CPU'
        return
    p=bpy.context.preferences.addons['cycles'].preferences
    for backend in (('OPTIX','CUDA','METAL') if mode=='AUTO' else (mode,)):
        try:p.compute_device_type=backend;p.refresh_devices()
        except TypeError:continue
        for d in p.devices:d.use=d.type==backend
        found=[d.name for d in p.devices if d.use]
        if found:
            scene.cycles.device='GPU';print(backend,found,flush=True)
            return
    raise RuntimeError('Cycles device unavailable: '+mode)
def get_args():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--seq',nargs=3,type=int)
    p.add_argument('--spp',type=int)
    p.add_argument('--threshold',type=float)
    p.add_argument('--min-samples',type=int)
    p.add_argument('--bits',type=int,choices=(8,16),default=8)
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--out',default='tests')
    p.add_argument('--file')
    p.add_argument('--no-blur',action='store_true')
    p.add_argument('--camera-list')
    p.add_argument('--views',nargs='+',type=str.lower)
    p.add_argument('--route',action='store_true')
    p.add_argument('--shutter',type=float)
    p.add_argument('--skip',action='store_true')
    p.add_argument('--denoise',default='OPENIMAGEDENOISE')
    p.add_argument('--device',default=os.getenv('DEVICE','AUTO'))
    p.add_argument('--threads',type=int,default=int(os.getenv('THREADS',12)))
    p.add_argument('--quality',type=int,default=0)
    p.add_argument('--exr',action='store_true')
    p.add_argument('--density',type=float)
    p.add_argument('--ev',type=float)
    p.add_argument('--prefix',default='')
    p.add_argument('--seed',type=int,default=0)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
def run(a):
    if a.file:bpy.ops.wm.open_mainfile(filepath=str(Path(a.file).absolute()))
    s=bpy.context.scene
    enable(s,a.device)
    s.render.resolution_percentage=100;s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16)
    if s.use_nodes:
        for n in s.node_tree.nodes:
            if n.type=='BLUR' and 'Edge falloff' in n.label:
                n.use_relative=False
                n.inputs['Size'].default_value=(938.*a.width/3840,864.*a.width/3840)
    if a.spp:s.cycles.samples=a.spp
    if a.threshold is not None:s.cycles.adaptive_threshold=a.threshold
    if a.min_samples is not None:s.cycles.adaptive_min_samples=a.min_samples
    if a.density is not None:
        m=bpy.data.materials.get('北京   /   Suspended haze')
        if m:
            for n in m.node_tree.nodes:
                if n.type=='VOLUME_SCATTER':n.inputs['Density'].default_value=a.density
    s.render.threads_mode='FIXED';s.render.threads=a.threads
    s.render.use_persistent_data=True
    s.cycles.denoiser=a.denoise
    s.cycles.denoising_use_gpu=a.device in ('OPTIX','AUTO','CUDA')
    s.cycles.seed=a.seed
    s.render.use_motion_blur=not a.no_blur
    fmt='exr' if a.exr else 'jpg' if a.quality else 'png'
    if a.exr:
        s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.image_settings.exr_codec='PIZ'
    elif a.quality:
        s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=a.quality
    else:
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth=str(a.bits);s.render.image_settings.compression=27
    s.render.image_settings.color_mode='RGB'
    out=Path(a.out).resolve()
    out.mkdir(exist_ok=True,parents=True)
    base_shutter=s.render.motion_blur_shutter
    if a.route:
        if a.views or a.camera_list:raise ValueError('Use one camera source')
        camera=next(o for o in s.objects if o.type=='CAMERA' and o.get('route_id')=='r01')
        for mark in list(s.timeline_markers):s.timeline_markers.remove(mark)
        s.camera=camera
    if a.views:
        if a.seq or a.camera_list:raise ValueError('Use one camera source')
        points={o['view_id']:o for o in s.objects if o.type=='CAMERA' and 'view_id' in o}
        if not set(a.views).issubset(points):raise KeyError(set(a.views)-points.keys())
        for m in list(s.timeline_markers):s.timeline_markers.remove(m)
        rows=[]
        for view in a.views:
            ob=points[view]
            for f in a.frames or [ob['建议拍摄帧 / Suggested frame']]:
                rows.append(dict(f=f,name=view+(f'_{f:04d}' if a.frames else ''),object=ob,
                                 ev=ob['建议曝光补偿 / Optional EV'],
                                 shutter=ob.get('建议快门帧数 / Optional shutter (frames)',base_shutter)))
    elif a.camera_list:
        rows=json.loads(Path(a.camera_list).read_text())
        for m in list(s.timeline_markers):s.timeline_markers.remove(m)
        c=bpy.data.cameras.new('Survey probe')
        obj=bpy.data.objects.new('Independent verification camera',c)
        c.clip_start=.05;c.clip_end=56000;c.sensor_width=36
        s.collection.objects.link(obj);s.camera=obj
        s.render.use_motion_blur=False
    else:
        frames=range(*a.seq) if a.seq else a.frames or [1]
        rows=(dict(f=i,name=f'{i:04d}') for i in frames)
    for row in rows:
        f=row['f'];name=a.prefix+row['name']
        path=out/f'{name}.{fmt}'
        if a.skip and path.exists() and path.stat().st_size>4096:continue
        t=time.monotonic();s.frame_set(f)
        if a.camera_list:
            obj.location=row['eye'];obj.rotation_euler=(Vector(row['to'])-obj.location).to_track_quat('-Z','Y').to_euler()
            c.lens=row['lens'];c.shift_y=row.get('shift',0.);s.camera=obj
        if a.views:
            s.camera=row['object']
            s.render.motion_blur_shutter=row['shutter']
        if a.shutter is not None:s.render.motion_blur_shutter=a.shutter
        ev=a.ev if a.ev is not None else row.get('ev',0.)
        if ev:s.view_settings.exposure+=ev
        tmp=out/f'.inprogress-{name}.{fmt}'
        s.render.filepath=str(tmp)
        print('START',name,'frame',f,s.camera.name,'ev',s.view_settings.exposure,'spp',s.cycles.samples,'shutter',s.render.motion_blur_shutter if s.render.use_motion_blur else 0,flush=True)
        bpy.ops.render.render(write_still=True)
        os.replace(tmp,path)
        print('RESULT',name,round(time.monotonic()-t,3),'s',path.stat().st_size,'bytes',flush=True)
if __name__=='__main__':run(get_args())
