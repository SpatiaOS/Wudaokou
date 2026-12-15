"""Orthographic first-hit heights for the optional camera chooser. No change to the film.

Read an already packed Blender 4.5 scene, use a vertical Cycles Z pass with a
uniform opaque surface shader so metal, foliage and glazing all contribute.
The atmosphere is excluded. Decode with linear_raw * 256 - 8 in metres.
The resulting PNG is for measurement only. It is never used by the scene.
"""
from pathlib import Path
import bpy,math,sys,argparse,time,json,os
def capture(file,grid,output,threads,step):
    cfg=json.loads(grid.read_text());x0,y0,x1,y1=cfg['bounds_m']
    w=round((x1-x0)/step);h=round((y1-y0)/step)
    bpy.ops.wm.open_mainfile(filepath=str(file.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert s.render.engine=='CYCLES'
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    cam=bpy.data.cameras.new('Elevation measurement')
    cam.type='ORTHO';cam.ortho_scale=x1-x0
    cam.clip_start=.001;cam.clip_end=400.
    q=bpy.data.objects.new('Vertical survey',cam)
    q.location=((x0+x1)/2,(y0+y1)/2,cfg['height_m'])
    s.collection.objects.link(q);s.camera=q
    s.frame_set(cfg['frame'])
    for o in s.objects:
        if o.type=='MESH' and o.display_type=='WIRE' and not o.hide_render:
            print('Ignore volume',o.name);o.hide_render=True
    m=bpy.data.materials.new('Opaque depth')
    m.use_nodes=True;m.node_tree.nodes.clear()
    target=m.node_tree.nodes.new('ShaderNodeOutputMaterial')
    e=m.node_tree.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=.125
    m.node_tree.links.new(e.outputs[0],target.inputs['Surface'])
    layer=s.view_layers[0];layer.material_override=m;layer.use_pass_z=True
    s.render.use_motion_blur=False;s.render.use_sequencer=False;s.render.use_compositing=True
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.render.pixel_aspect_x=1;s.render.pixel_aspect_y=1
    s.render.threads_mode='FIXED';s.render.threads=threads
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW';s.render.image_settings.color_depth='16'
    s.render.image_settings.compression=35;s.render.dither_intensity=0.
    s.cycles.device='CPU';s.cycles.samples=1;s.cycles.use_denoising=False
    s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=0;s.cycles.use_light_tree=False
    s.world=None
    s.view_settings.look='None';s.view_settings.view_transform='Raw'
    # Remove only scene-level lens / exposure keyframes inside this throwaway session.
    s.animation_data_clear();s.view_settings.gamma=1;s.view_settings.exposure=0.
    s.use_nodes=True;t=s.node_tree;t.animation_data_clear();t.nodes.clear()
    layer.update();bpy.context.view_layer.update()
    rl=t.nodes.new('CompositorNodeRLayers');comp=t.nodes.new('CompositorNodeComposite')
    a=t.nodes.new('CompositorNodeMath');a.operation='SUBTRACT';a.inputs[0].default_value=cfg['height_m']+8.
    b=t.nodes.new('CompositorNodeMath');b.operation='DIVIDE';b.inputs[1].default_value=256.
    t.links.new(rl.outputs['Depth'],a.inputs[1]);t.links.new(a.outputs[0],b.inputs[0]);t.links.new(b.outputs[0],comp.inputs[0])
    path=output.resolve();path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_name('.capture-'+path.name);s.render.filepath=str(tmp)
    print(w,h,cfg['frame'],s.camera.name,s.camera.location[:],step,'m/px',flush=True)
    bpy.ops.render.render(write_still=True)
    os.replace(tmp,path)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--file',type=Path,required=True)
    p.add_argument('--grid',type=Path,default=Path('geo/mapview.json'))
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--threads',type=int,default=12);p.add_argument('--step',type=float,default=.25)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);capture(a.file,a.grid,a.out,a.threads,a.step)
