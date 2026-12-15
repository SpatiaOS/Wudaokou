"""Render a WDK1 pose or one frame of an editable walk using the optional sidebar.

Run a fresh session after loading the packed project. Keep all the Tools
files together or pass --tools. Work is in memory, never saved
back to the Blender project.
"""
import bpy,sys,os,json,time,argparse,hashlib
from pathlib import Path
def run(a):
    sys.path.insert(0,str(a.tools.resolve()))
    import WDK_Scout as panel
    if a.pose is not None:
        panel._map_probe(a.pose)
        if a.frame is not None:raise ValueError('A WDK1 pose already contains the frame.')
    elif not panel._track(a.walk) or not 1 <= (a.frame or 0) <= 1440:
        raise ValueError('Use --walk w01…w07, s000f…s912f or s000r…s912r with --frame 1…1440.')
    if not 1 <= a.threads <= 1024:raise ValueError('Invalid thread count')
    if a.out.suffix.lower()!='.jpg':raise ValueError('Give --out a .jpg filename')
    for reserved in (a.out, a.out.with_suffix('.json'), a.out.with_name('.build-'+a.out.name)):
        if reserved.exists():raise FileExistsError(reserved)
    root=bpy.context.scene
    assert root and root.get('地理原点 • WGS84') is not None
    panel.register()
    ctx=bpy.context
    area=next(k for k in ctx.screen.areas if k.type=='VIEW_3D')
    region=next(r for r in area.regions if r.type=='WINDOW')
    out=a.out.resolve()
    out.parent.mkdir(exist_ok=True,parents=True)
    with ctx.temp_override(window=ctx.window,area=area,region=region):
        if a.walk:
            assert bpy.ops.wdk.take(path_key=a.walk)=={'FINISHED'}
            ctx.scene.frame_set(a.frame)
            assert ctx.scene.camera.get('wdk_walk')==a.walk
        else:
            ctx.window_manager.wdk_pose_text=a.pose
            assert bpy.ops.wdk.take(from_map=True)=={'FINISHED'}
        s=ctx.scene;assert root!=s
        assert bpy.ops.wdk.resolution(level=a.level)=={'FINISHED'}
        s.render.threads_mode='FIXED';s.render.threads=a.threads
        s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=99
        s.cycles.device='CPU'
        tmp=out.with_name('.build-'+out.name);s.render.filepath=str(tmp)
        bag={'pose':a.pose,'eye':list(s.camera.location),'angle':list(s.camera.rotation_euler),'f':s.frame_current,'lens':s.camera.data.lens,
            'size':[getattr(s.render,k)*a.level//100 for k in ['resolution_x','resolution_y']],
            'settings':[s.cycles.samples,s.cycles.adaptive_min_samples,s.cycles.adaptive_threshold]}
        if a.walk:bag['walk']=a.walk
        print(bag,flush=True)
        tick=time.monotonic()
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        bag['sha256']=hashlib.sha256(tmp.read_bytes()).hexdigest()
        bag['seconds']=round(time.monotonic()-tick,2)
        assert bpy.ops.wdk.film(frame=1)=={'FINISHED'}
        assert ctx.scene==root and len(root.timeline_markers)==12
        out.with_suffix('.json').write_text(json.dumps(bag,indent=2))
        os.replace(tmp,out)
        print('SAVED',out.name,bag['sha256'],flush=True)
    panel.unregister()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--pose',help='WDK1 x y z yaw pitch lens frame')
    g.add_argument('--walk',type=str.lower,help='W01–W07 or S000F–S912F / S000R–S912R')
    p.add_argument('--frame',type=int,help='Integer frame, required with --walk')
    p.add_argument('--level',type=int,choices=(25,50,100),default=25)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--threads',type=int,default=5)
    run(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
