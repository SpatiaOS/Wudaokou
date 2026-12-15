"""Protect linked scene copies in Blender 4.5.17 after opening the file.

Run once from rebuild.py on a freshly packed city. Two static compositor
nodes are enclosed in native groups, preserving their sockets, labels,
values and graph connections. Does not alter geometry, camera curves,
materials, sources, output settings or the original input file.
"""
from pathlib import Path
import bpy,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from WDK_Scout import group_static_optics

def run(source,target):
    """Create a new .blend, reopen it and check its shared image groups."""
    src=Path(source).resolve(strict=True)
    out=Path(target).resolve()
    if out.exists() or out.suffix!='.blend' or src==out:
        raise ValueError('Choose an unused .blend output')
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    city=bpy.context.scene
    assert len(bpy.data.scenes)==1 and city.use_nodes
    previous=len(bpy.data.node_groups)
    saved=(len(city.objects),len(city.timeline_markers),city.frame_current,city.camera.name,city.render.filepath)
    group_static_optics(city)
    assert len(bpy.data.node_groups)==previous+2
    bpy.context.preferences.filepaths.save_version=0
    status=bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    assert status=={'FINISHED'} and out.stat().st_size>0
    bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=True,use_scripts=False)
    city=bpy.context.scene
    assert len(bpy.data.node_groups)==previous+2
    assert saved==(len(city.objects),len(city.timeline_markers),city.frame_current,city.camera.name,city.render.filepath)
    nodes=[k for op in city.node_tree.nodes if op.type=='GROUP' for k in op.node_tree.nodes]
    for op in ('CompositorNodeColorBalance','CompositorNodeEllipseMask'):
        assert sum(x.bl_idname==op for x in nodes)==1
        assert not any(x.bl_idname==op for x in city.node_tree.nodes)
    print('Reopened',out.name,city.name,len(city.objects),'objects')
if __name__=='__main__':run(*sys.argv[sys.argv.index('--')+1:])
