"""Native perspective viewpoint library, independent of the film timeline.

install() is run once when the editable scene is built. These cameras are
unbound. They never modify the scene's film camera, objects, or render layer.
Local cameras in the scout workspace survive changes of the time cursor.
"""
from pathlib import Path
import json,math
import bpy
from mathutils import Matrix,Vector

ROOT=Path(__file__).resolve().parents[1]

def positions():
    return json.loads((ROOT/'geo'/'views.json').read_text())

def install(city):
    s=city.sc
    spots=positions()
    collection=city.collection('00  光线与镜头  •  Photography/02  取景点  •  Scout')
    default=None
    for point in spots:
        code=point['name'].upper()
        short=code+'    '+point['cn']+'   ·   f'+str(point['f'])
        data=bpy.data.cameras.new(short)
        data.clip_start=.034
        data.clip_end=56000.
        data.lens=point['lens']
        data.sensor_width=36.
        data.shift_y=point.get('shift',0.)
        data.passepartout_alpha=.872
        ob=bpy.data.objects.new(short,data)
        ob.location=point['eye']
        ob.rotation_euler=(Vector(point['to'])-ob.location).to_track_quat('-Z','Y').to_euler()
        data.display_size=.41 if ob.location.z<12. else 1.04
        if 'train' in point:
            # Recover the carriage matrix at the reference time from its own
            # baked curves. This preserves the native driver's sub-key motion.
            label=('13 001','13 006')[point['train']]
            body=bpy.data.objects[f"{label} · {point['car']+1:02d} 车体"]
            curves=body.animation_data.action.fcurves
            origin=Vector([curves.find('location',index=i).evaluate(point['f']) for i in range(3)])
            yaw=curves.find('rotation_euler',index=2).evaluate(point['f'])
            inv=Matrix.Rotation(-yaw,3,'Z')
            pos=inv@(ob.location-origin)
            rot=(inv@ob.rotation_euler.to_matrix()).to_euler()
            ob.parent=body
            ob.location=pos
            ob.rotation_euler=rot
        if 'shutter' in point:
            ob['建议快门帧数 / Optional shutter (frames)']=point['shutter']
        collection.objects.link(ob)
        ob['view_id']=point['name']
        ob['建议拍摄帧 / Suggested frame']=point['f']
        ob['朝向 / Degrees clockwise from north']=point['yaw']
        ob['建议曝光补偿 / Optional EV']=point.get('ev',0.)
        ob['取景点 / Location']=point['en']
        if code=='A03':default=ob
    assert default is not None
    # One continuous camera makes the street and intersection connections
    # inspectable on the same timeline, even when the master shot changes.
    import through
    through.install(s,collection)
    w=bpy.data.workspaces.get('Modeling')
    if w is not None:
        w.name='取景  ·  Scout'
        w.object_mode='OBJECT'
        for screen in w.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    space=area.spaces.active
                    space.use_local_camera=True
                    space.camera=default
                    v=space.region_3d
                    v.view_location=default.location+default.rotation_euler.to_matrix()@Vector((0.,0.,-18.))
                    v.view_distance=18.
                    v.view_rotation=default.rotation_euler.to_quaternion()
                    v.view_perspective='CAMERA'
                    v.view_camera_zoom=13.
                    space.show_region_ui=True
    print('Installed',len(spots),'unbound viewpoints in',collection.name,flush=True)
    return default
def notes(text):
    for area in bpy.data.screens['Scripting'].areas:
        if area.type=='TEXT_EDITOR':
            area.spaces.active.text=text
            area.spaces.active.show_word_wrap=True
            area.spaces.active.show_line_numbers=False
    text.write("""
自由取景   /   SCOUT
    主工作区 Layout 跟随影片的 12 台相机。取景 · Scout 的本地相机独立，打开后在五道口站西侧。
    在取景工作区按 N 可开关侧栏。在视图的本地摄像机下拉框输入编号，切换到相应模型坐标。
    可按小键盘 0 退出取景，使用 Shift + 重音符进入漫游。也可以用 F3 搜索 Walk Navigation。
    机名里的 f 是建议帧。A07 跟随南行第三节车厢，A14 跟随北行第四节。C16 可尝试 96 帧长曝光。
    R01 是独立的连续航线。从优盛广场经高架站下方、华清嘉园和原点大厦，一直飞到清华东南门。
    在本地摄像机选择 R01，从第 1 帧开始播放。主剪辑的场景相机和 12 个标记保持独立。
    本地取景只改变视口。F12 默认按故事板渲染。独立出片方法见项目说明。
""")
    for row in positions():
        x,y,z=row['eye']
        text.write(f"    {row['name'].upper():3s}      f {row['f']:4d}      {x:8.2f}    {y:8.2f}    {z:6.2f} m     {row['cn']}\n")
    text.cursor_set(0,character=0)
