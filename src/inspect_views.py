"""Verify that saved scouting cameras match the catalogue at their reference
times, including carriages, projection and the non-film workspace. No file
is resaved. Run with bpy 4.5 or blender -b -P src/inspect_views.py -- FILE.
"""
import sys,json,bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
filename=Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(filename),load_ui=True,use_scripts=False)
s=bpy.context.scene
points=json.loads((ROOT/'geo/views.json').read_text())
obs={o['view_id']:o for o in s.objects if o.type=='CAMERA' and 'view_id' in o}
assert set(obs)==set(p['name'] for p in points)
views=[]
for scr in bpy.data.workspaces['取景  ·  Scout'].screens:
    for a in scr.areas:
        if a.type=='VIEW_3D':views.append(a.spaces.active)
assert views
def check():
    assert all(v.use_local_camera and v.camera==obs['a03'] and v.region_3d.view_perspective=='CAMERA' for v in views)
    active=max((mk for mk in s.timeline_markers if mk.camera and mk.frame<=s.frame_current),key=lambda m:m.frame)
    assert s.camera==active.camera
out={}
for p in points:
    k=p['name']
    c=obs[k]
    s.frame_set(p['f'])
    check()
    loc=c.matrix_world.translation
    at=c.matrix_world.to_3x3()@Vector((0.,0.,-1.))
    err=(loc-Vector(p['eye'])).length
    dr=(at-(Vector(p['to'])-loc).normalized()).length
    assert err<.00025 and dr<.00014,(k,err,dr)
    assert abs(c.data.lens-p['lens'])<.0001 and abs(c.data.shift_y-p['shift'])<.0001
    assert c.get('建议拍摄帧 / Suggested frame')==p['f']
    out[k]=dict(f=p['f'],position_error_m=round(err,7),direction_error=round(dr,8),train=c.parent.name if c.parent else '')
    if 'train' in p:
        assert c.parent
        reference=c.parent.matrix_world.inverted_safe()@c.matrix_world
        maxdiff=0.
        track=[]
        for f in list(range(1,1441,48))+[1440]:
            s.frame_set(f)
            check()
            rel=c.parent.matrix_world.inverted_safe()@c.matrix_world
            track.append(c.matrix_world.translation.copy())
            maxdiff=max(maxdiff,max(abs(rel[i][j]-reference[i][j]) for i in range(4) for j in range(4)))
        travelled=(track[0]-track[-1]).length
        assert maxdiff<.00015 and travelled>140,(k,maxdiff,travelled)
        out[k].update(carriage_transform_error=round(maxdiff,7),first_to_last_m=round(travelled,4),checks=len(track))
        print('Carriage',k,out[k])
target=ROOT/'work'/('views_'+filename.stem+'.json')
target.parent.mkdir(exist_ok=True,parents=True)
target.write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('Scout',len(points),'locations and',len(s.timeline_markers),'markers verified. Max position difference',max(a['position_error_m'] for a in out.values()),'m')
