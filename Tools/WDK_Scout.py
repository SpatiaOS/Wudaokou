"""五道口取景助手  ·  Optional Blender 4.5 session panel.

Run once after opening Wudaokou.blend, with Text Editor > Run Script or
blender --disable-autoexec Wudaokou.blend --python Tools/WDK_Scout.py.
The N sidebar in each 3D viewport then offers a 五道口 tab. No installation
is required. Neither image files nor the atlas are needed by this script.

The optional pose field accepts one line of numeric WDK1 parameters:
"WDK1 east north elevation bearing pitch focal_mm frame". Paste explicitly,
then select 建立. This script never inspects the clipboard or executes input as code.

Preview and walk change the viewport and playhead. Explicitly choosing
"将当前视角存为机位" or "建立" creates a linked shooting scene with independent
cameras, lens and output path. City objects remain shared. Save as a new
.blend to retain it. Preview and production do not overwrite film bindings.
Choosing a W-series walk or an 80 m street section adds a native camera.
The editable controls are stored on the camera, with no drivers or runtime data.
Use unregister() to remove the controls or close the Blender session.
"""
bl_info = {
    "name": "五道口 · Scout",
    "author": "Wudaokou",
    "version": (1, 4, 0),
    "blender": (4, 5, 0),
    "location": "View3D > Sidebar > 五道口",
    "description": "Browse the film and independent cameras in Wudaokou.blend",
    "category": "3D View",
}
import bpy
from mathutils import Vector
from bpy.props import BoolProperty, EnumProperty, StringProperty, IntProperty

SUGGESTED = '建议拍摄帧 / Suggested frame'
SECTIONS = [('a', '车站', '车站与高架'), ('b', '街区', '成府路街区'),
            ('c', '园区', '校园与园区'), ('film', '影片', '时间线上的十二个镜头')]


def _viewport(context):
    sp = context.space_data
    return bool(sp and sp.type == 'VIEW_3D' and sp.region_3d)


def _select(context, code, suggested):
    """Select the named local camera in a 3D area. Keep film markers bound."""
    scene = context.scene
    ob = next((o for o in scene.objects if o.type == 'CAMERA' and (o.get('view_id') == code or o.get('route_id') == code)), None)
    if ob is None:
        raise ValueError("该取景点在当前场景中不存在")
    if suggested:
        scene.frame_set(int(ob.get(SUGGESTED, 1)))
    sp = context.space_data
    sp.lock_camera = False
    sp.use_local_camera = True
    sp.camera = ob
    v = sp.region_3d
    v.view_camera_offset = (0., 0.)
    v.view_camera_zoom = 11.
    v.view_perspective = 'CAMERA'
    context.area.tag_redraw()
    return ob


def _release(context):
    """Start a free perspective at the current evaluated camera eye in metres."""
    sp = context.space_data
    v = sp.region_3d
    ob = sp.camera if sp.use_local_camera else context.scene.camera
    if ob is None or ob.type != 'CAMERA':
        raise ValueError("请先选一个机位")
    mat = ob.matrix_world.copy()
    q = mat.to_quaternion()
    distance = 4.
    sp.lock_camera = False
    v.view_perspective = 'PERSP'
    v.view_rotation = q
    v.view_distance = distance
    v.view_location = mat.translation + q @ Vector((0., 0., -distance))
    sp.clip_start = .035
    sp.clip_end = max(38000., sp.clip_end)
    sp.lens = min(100., max(26., 1.8 * ob.data.lens))
    context.area.tag_redraw()


def _film(context, f):
    """Follow the timeline again, optionally at the specified film frame."""
    sp = context.space_data
    sp.lock_camera = False
    sp.use_local_camera = False
    root = _original(context.scene)
    if context.window.scene != root:
        context.window.scene = root
        context.evaluated_depsgraph_get()
        root.frame_set(root.frame_current)
        context.view_layer.update()
    if f > 0:
        context.scene.frame_set(f)
    sp.camera = context.scene.camera
    sp.region_3d.view_camera_offset = (0., 0.)
    sp.region_3d.view_camera_zoom = 11.
    sp.region_3d.view_perspective = 'CAMERA'
    context.area.tag_redraw()


class WDK_OT_view(bpy.types.Operator):
    """切换当前视口的本地摄像机，保留影片的剪辑标记"""
    bl_idname = 'wdk.camera'
    bl_label = '取景'
    bl_options = {'INTERNAL'}
    code: StringProperty(name='机位')
    @classmethod
    def poll(cls, context):
        return _viewport(context)
    def execute(self, context):
        try:
            _select(context, self.code, context.window_manager.wdk_set_frame)
        except (KeyError, ValueError) as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class WDK_OT_release(bpy.types.Operator):
    """把视点移到机位处，可用中键或 Shift 加重音符继续移动。保留相机本身"""
    bl_idname = 'wdk.explore'
    bl_label = '从机位自由查看'
    bl_options = {'INTERNAL'}
    walk: BoolProperty(name='直接进入漫游', default=False)
    @classmethod
    def poll(cls, context):
        return _viewport(context)
    def execute(self, context):
        try:
            if context.space_data.region_3d.view_perspective == 'CAMERA' or not self.walk:
                _release(context)
        except ValueError as exc:
            self.report({'WARNING'}, str(exc))
            return {'CANCELLED'}
        if self.walk and not bpy.app.background:
            region = next((r for r in context.area.regions if r.type == 'WINDOW'), None)
            if region:
                with context.temp_override(area=context.area, region=region):
                    if bpy.ops.view3d.walk.poll():
                        bpy.ops.view3d.walk('INVOKE_DEFAULT')
                        return {'FINISHED'}
            self.report({'INFO'}, '将指针移入视图，用 F3 搜索 Walk Navigation')
        return {'FINISHED'}


class WDK_OT_film(bpy.types.Operator):
    """取消当前视口的本地相机选择，跟随影片相机"""
    bl_idname = 'wdk.film'
    bl_label = '回到影片'
    bl_options = {'INTERNAL'}
    frame: IntProperty(name='帧号', default=0)
    @classmethod
    def poll(cls, context):
        return _viewport(context)
    def execute(self, context):
        _film(context, self.frame)
        return {'FINISHED'}


# Linked city plates are created only from an explicit sidebar command.
# ID pointers keep the association valid across Blender scene renames.
from pathlib import Path
import json
LINK = 'wdk_original_timeline'
TAKE = 'wdk_custom_take'
def _load_observations():
    """Load pure numeric cameras. Absence of the optional file is harmless."""
    folder = Path(globals().get('__file__', 'WDK_Scout.py')).resolve().parent
    try:
        raw = json.loads((folder / 'WDK_Probes.json').read_text(encoding='utf-8'))
        return {r['name']: r for r in raw if len(r['eye']) == 3 and len(r['to']) == 3}
    except (OSError, KeyError, ValueError, TypeError):
        return {}


PROBES = _load_observations()
OPTIONS = [(r['name'], r['name'].upper() + '    ' + r['title'], '按实景方向设置镜头') for r in PROBES.values()]


def _walk_data():
    """Optional local camera paths. Load only typed control points, never code."""
    import math
    folder = Path(globals().get('__file__', 'WDK_Scout.py')).resolve().parent
    def valid(seq, lo, hi):
        if not 2 <= len(seq) <= 100 or seq[0][0] != 1 or seq[-1][0] != 1440:
            return False
        prev = 0
        for f, value, slope in seq:
            if type(f) is not int or not prev < f <= 1440:
                return False
            if not (math.isfinite(value) and lo <= value <= hi and math.isfinite(slope) and abs(slope) < 4):
                return False
            prev = f
        return True
    try:
        path = folder / 'WDK_Walks.json'
        if path.stat().st_size > 1024 * 1024:
            return {}
        bag = json.loads(path.read_text(encoding='utf-8'))
        result = {}
        bounds = [(-1000, 620), (-680, 790), (.1, 300), (-720, 720), (-89, 89)]
        for key, track in bag.items():
            if (len(key) == 3 and key[0] == 'w' and key[1:].isdigit() and
                    isinstance(track['title'], str) and isinstance(track['note'], str) and
                    12 <= track['lens'] <= 180 and 0 < track['length'] < 300 and
                    len(track['curves']) == 5 and
                    all(valid(seq, *limits) for seq, limits in zip(track['curves'], bounds))):
                result[key] = track
        return result
    except (AttributeError, IndexError, OSError, KeyError, ValueError, TypeError, OverflowError):
        return {}


WALKS = _walk_data()
WALK_OPTIONS = [(k, k.upper() + '    ' + track['title'], track['note']) for k, track in WALKS.items()]


def _street_data():
    """Load optional metric route data. Missing controls leave other tools usable."""
    import math
    path = Path(globals().get('__file__', 'WDK_Scout.py')).resolve().with_name('WDK_Street.json')
    try:
        if path.stat().st_size > 600000:
            return None
        data = json.loads(path.read_text(encoding='utf-8'))
        if (data['type'] != 'WDK street 1' or data['step'] != .5 or data['span'] != 992
                or data['lens'] != 23. or len(data['samples']) != 1985):
            return None
        limits = [(-420, 200), (-65, 400), (.5, 3), (-360, 360), (-75, 75),
                  (-360, 360), (-75, 75)] + [(-1.1, 1.1)] * 3 + [(-30, 30)] * 4
        for row in data['samples']:
            if not isinstance(row, list) or len(row) != 14 or not all(
                    type(x) in (int, float) and math.isfinite(x) and a <= x <= b
                    for x, (a, b) in zip(row, limits)):
                return None
        return data
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError):
        return None


STREET = _street_data()


def _track(key):
    """Get editable W curves or slice the shared route, in either direction.

    An S key identifies the *lower* metre of an interval and a travel direction.
    Half a metre takes nine frames at 24 fps. Retain the extra endpoint at
    frame 1441 for a correct velocity right through the end of the exposure.
    """
    if key in WALKS:
        return WALKS[key]
    if (not STREET or len(key) != 5 or key[0] != 's' or key[-1] not in 'fr'
            or not key.isascii() or not key[1:4].isdecimal()):
        return None
    lower = int(key[1:4])
    if lower > STREET['span'] - 80:
        return None
    reverse = key[-1] == 'r'
    start, end = (lower + 80, lower) if reverse else (lower, lower + 80)
    step = -1 if reverse else 1
    samples = STREET['samples']
    rows = [samples[2*start + step*i] for i in range(161)]
    columns = (0, 1, 2, 5, 6) if reverse else (0, 1, 2, 3, 4)
    curves = [[(1 + 9*j, v[k], step*v[k+7]/18.) for j, v in enumerate(rows)] for k in columns]
    title = ('向车站' if reverse else '向校门') + f'    {start} → {end} m'
    return dict(title=title, length=80., lens=STREET['lens'], curves=curves,
                note=f'成府路站东至清华东南门 · {title} · 24 fps · 1 至 1440 帧')


def _walk_camera(code, key, city, track):
    """Configure a new perspective lens. Native keyframes are added after linking."""
    from mathutils import Quaternion
    lens = bpy.data.cameras.new(code)
    lens.sensor_fit = 'HORIZONTAL'
    lens.sensor_width = 36.
    lens.clip_start = .04
    lens.clip_end = 56000.
    lens.lens = track['lens']
    lens.display_size = .35
    size = (city.render.resolution_x, city.render.resolution_y)
    return (lens, Vector((0., 0., 0.)), Quaternion(), 1, size, city.render.use_motion_blur,
            city.render.motion_blur_shutter, key.upper() + '  ' + track['title'])


def _animate_walk(ob, key, track):
    """Write unclipped cubic Hermite segments as editable Blender Bézier handles.

    Values are local east, north, up, clockwise yaw and positive upward pitch.
    The XYZ camera stays level by mapping yaw to -Z and pitch to X + 90°.
    The city timeline and the animation of other cameras stay untouched.
    """
    from math import radians
    props = [('location', i, 1., 0.) for i in range(3)]
    props += [('rotation_euler', 2, -radians(1), 0.), ('rotation_euler', 0, radians(1), radians(90))]
    # Creating the curves using keyframe_insert selects the correct action slot.
    ob.rotation_mode = 'XYZ'
    for attr, index, _, _ in props:
        ob.keyframe_insert(data_path=attr, index=index, frame=1)
    action = ob.animation_data.action
    action.name = ob.name + '  /  Walk'
    for seq, (attr, index, scale, bias) in zip(track['curves'], props):
        curve = action.fcurves.find(attr, index=index)
        keys = curve.keyframe_points
        keys.add(len(seq) - 1)
        for i, (pt, (f, value, derivative)) in enumerate(zip(keys, seq)):
            v = value * scale + bias
            d = derivative * scale
            left = (f - seq[i - 1][0]) / 3 if i else 1.
            right = (seq[i + 1][0] - f) / 3 if i + 1 < len(seq) else 1.
            pt.co = (f, v)
            pt.interpolation = 'BEZIER'
            pt.handle_left_type = pt.handle_right_type = 'FREE'
            pt.handle_left = (f - left, v - left*d)
            pt.handle_right = (f + right, v + right*d)
        curve.update()
    ob['wdk_walk'] = key
    ob['路线原长 / Initial length (m)'] = track['length']
    ob['取景说明 / Notes'] = track['note']



def _original(scene):
    item = scene.get(LINK)
    return item if isinstance(item, bpy.types.Scene) else scene


# Stock camera response from the same Blender project (src/optics.py).
def group_static_optics(scene):
    """Put two fixed image operations in linked compositor node groups.

    Apply once to a newly constructed, unedited Wudaokou lens graph. In
    4.5.17, copying the scene-owned nodes after a file load could damage
    their saved settings. A linked scene copy can safely reuse whole groups.
    Keep all animated controls and the resolution-dependent blur in place.
    No data is read from disk and the caller decides whether to save.
    """
    tree = scene.node_tree
    for kind in ('ColorBalance', 'EllipseMask'):
        op_id = 'CompositorNode' + kind
        effect, = [n for n in tree.nodes if n.bl_idname == op_id]
        color = kind == 'ColorBalance'
        targets = [e.to_socket for e in effect.outputs[0].links]
        assert len(targets) == 1 and not effect.mute
        incoming = [e.from_socket for i in effect.inputs for e in i.links]
        assert len(incoming) == int(color)
        if color:
            assert effect.inputs['Image'].is_linked and effect.correction_method == 'LIFT_GAMMA_GAIN'
        group = bpy.data.node_groups.new(effect.label, 'CompositorNodeTree')
        if color:
            group.interface.new_socket(name='Image', in_out='INPUT', socket_type='NodeSocketColor')
        group.interface.new_socket(name='Image' if color else 'Mask', in_out='OUTPUT',
                                   socket_type='NodeSocketColor' if color else 'NodeSocketFloat')
        output = group.nodes.new('NodeGroupOutput')
        output.location = (230, 160)
        inner = group.nodes.new(op_id)
        inner.label, inner.width, inner.location = effect.label, effect.width, (-64, 160)
        if color:
            inner.correction_method = effect.correction_method
            inner.lift = effect.lift
            inner.gamma = effect.gamma
            inner.gain = effect.gain
            port = group.nodes.new('NodeGroupInput')
            port.location = (-308, 160)
            group.links.new(port.outputs[0], inner.inputs['Image'])
        else:
            inner.mask_type = effect.mask_type
        for src, dest in zip(effect.inputs, inner.inputs, strict=True):
            assert src.identifier == dest.identifier
            if not src.is_linked and hasattr(src, 'default_value'):
                dest.default_value = src.default_value
        group.links.new(inner.outputs[0], output.inputs[0])
        group.nodes.active = inner
        for item in group.nodes:
            item.select = item == inner
        host = tree.nodes.new('CompositorNodeGroup')
        host.node_tree = group
        host.label, host.width, host.location = effect.label, effect.width, effect.location
        host.select = effect.select
        if tree.nodes.active == effect:
            tree.nodes.active = host
        saved_name = effect.name
        tree.nodes.remove(effect)
        host.name = saved_name
        if color:
            tree.links.new(incoming[0], host.inputs[0])
        tree.links.new(host.outputs[0], targets[0])
    tree.update_tag()


def _stock_optics(s):
    s.use_nodes=True
    t=s.node_tree;t.nodes.clear()
    def n(type,label,x,y):
        v=t.nodes.new('CompositorNode'+type);v.label=label;v.location=(x,y);v.width=208
        return v
    source=n('RLayers','城市  /  Cycles',-1220,400)
    balance=n('ColorBalance','感光曲线  /  Shadow rolloff',-942,400)
    balance.lift=(1.0002,1.00065,1.0015)
    balance.gamma=(1.038,1.043,1.046)
    balance.gain=(1.031,1.009,.997)
    t.links.new(source.outputs['Image'],balance.inputs['Image'])
    color=n('HueSat','色彩  /  Chroma',-653,400)
    color.inputs['Saturation'].default_value=1.085
    t.links.new(balance.outputs[0],color.inputs[0])
    g=n('Glare','高光晕光  /  Halation',-396,400)
    g.glare_type='FOG_GLOW';g.quality='HIGH'
    g.inputs['Smoothness'].default_value=.376;g.inputs['Size'].default_value=.347
    g.inputs['Clamp'].default_value=True;g.inputs['Maximum'].default_value=48.
    g.inputs['Tint'].default_value=(1.,.948,.939,1.)
    t.links.new(color.outputs[0],g.inputs[0])
    h=n('Glare','光学扩散  /  Diffusion',-120,400)
    h.glare_type='FOG_GLOW';h.quality='MEDIUM'
    h.inputs['Smoothness'].default_value=.28;h.inputs['Size'].default_value=.666
    h.inputs['Clamp'].default_value=True;h.inputs['Maximum'].default_value=20.
    t.links.new(g.outputs[0],h.inputs[0])
    for f,th,amp in ((1,1.69,.188),(700,1.28,.212),(965,1.0,.245),(1160,.79,.32),(1300,.648,.407),(1440,.608,.431)):
        amp*=1.+.286*max(0.,min(1.,(f-920)/450))
        for node,k,m in ((g,1.,1.),(h,.9,.29)):
            for key,val in [('Threshold',th*k),('Strength',amp*m)]:
                socket=node.inputs[key];socket.default_value=val;socket.keyframe_insert('default_value',frame=f)
    link=h.outputs[0]
    # A soft edge response, independent of the position of the subject.
    vign=n('EllipseMask','像场  /  Image circle',-536,-364)
    vign.inputs['Size'].default_value=(1.073,.682)
    blur=n('Blur','边缘  /  Edge falloff',-234,-365);blur.filter_type='FAST_GAUSS'
    blur.use_relative=False;blur.inputs['Size'].default_value=(938.,864.)
    t.links.new(vign.outputs[0],blur.inputs[0])
    mix=n('MixRGB','边角亮度  /  Peripheral transmittance',170,400)
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.219
    t.links.new(link,mix.inputs[1]);t.links.new(blur.outputs[0],mix.inputs[2])
    comp=n('Composite','输出  /  Master',476,400)
    t.links.new(mix.outputs[0],comp.inputs[0])


def _configured_scene(city):
    """Construct a clean scene. Share objects. Rebuild the native lens nodes.

    The accessor Scene.copy() in the tested Blender 4.5 Mac build could leave
    an unsavable duplicate of the embedded compositor. A fresh scene also
    keeps the new shot free of the film markers and linked audio strips.
    """
    stage = bpy.data.scenes.new('五道口   /   自由拍摄')
    try:
        for c in city.collection.children:
            stage.collection.children.link(c)
        for o in city.collection.objects:
            stage.collection.objects.link(o)
        stage[LINK] = city
        stage.world = city.world
        for key in ('地理原点 • WGS84', '米制坐标 • ENU', '坐标换算 • Local plane',
                    '数据 • Map', '制作说明 • Scope'):
            if key in city:
                value = city[key]
                stage[key] = value.to_list() if hasattr(value, 'to_list') else value
        def transfer(src, dst, keys):
            for key in keys.split():
                setattr(dst, key, getattr(src, key))
        transfer(city, stage, 'frame_start frame_end frame_step')
        transfer(city.unit_settings, stage.unit_settings, 'system length_unit scale_length')
        transfer(city.render, stage.render, """
          engine fps fps_base resolution_x resolution_y resolution_percentage
          pixel_aspect_x pixel_aspect_y film_transparent use_motion_blur
          motion_blur_shutter use_persistent_data threads_mode threads
          use_compositing
        """)
        stage.render.use_sequencer = False
        transfer(city.render.image_settings, stage.render.image_settings,
                 'file_format color_mode color_depth compression')
        transfer(city.view_settings, stage.view_settings, 'view_transform look gamma exposure')
        transfer(city.cycles, stage.cycles, """
          device samples preview_samples use_denoising denoiser denoising_input_passes
          denoising_prefilter denoising_use_gpu max_bounces diffuse_bounces glossy_bounces
          volume_bounces transmission_bounces transparent_max_bounces sample_clamp_indirect
          sample_clamp_direct blur_glossy use_adaptive_sampling adaptive_threshold adaptive_min_samples
          use_light_tree use_animated_seed caustics_reflective caustics_refractive use_auto_tile
          seed
        """)
        if city.animation_data and city.animation_data.action:
            a = stage.animation_data_create()
            a.action = city.animation_data.action.copy()
            if city.animation_data.action_slot:
                matched = next((v for v in a.action.slots
                                if v.identifier == city.animation_data.action_slot.identifier), None)
                if matched:
                    a.action_slot = matched
        _stock_optics(stage)
        group_static_optics(stage)
        for node in stage.node_tree.nodes:
            if node.type == 'R_LAYERS':
                node.scene = stage
        stage.frame_set(city.frame_current)
        return stage
    except Exception:
        bpy.data.scenes.remove(stage)
        raise


def _stage(source, create=False):
    """Find the associated shooting scene. Creation is always explicit."""
    city = _original(source)
    stage = next((s for s in bpy.data.scenes if s.get(LINK) == city), None)
    if stage is None and create:
        stage = _configured_scene(city)
    return stage



def _snapshot(context, label, source):
    """Clone a single evaluated pose or create a camera at the free view."""
    sp, rv = context.space_data, context.space_data.region_3d
    cam = sp.camera if sp.use_local_camera else context.scene.camera
    width, height = source.render.resolution_x, source.render.resolution_y
    blur = source.render.use_motion_blur
    shutter = source.render.motion_blur_shutter
    if rv.view_perspective == 'CAMERA' and cam and cam.type == 'CAMERA':
        handle = cam.evaluated_get(context.evaluated_depsgraph_get())
        pos = handle.matrix_world.to_translation()
        rot = handle.matrix_world.to_quaternion()
        # Copy the original lens data, never an evaluated ID. Snapshot
        # keyed intrinsics at the playhead before stripping the animation.
        data = cam.data.copy()
        data.animation_data_clear()
        data.name = label
        for k in ('lens', 'shift_x', 'shift_y', 'ortho_scale'):
            setattr(data, k, getattr(handle.data, k))
        data.dof.focus_distance = handle.data.dof.focus_distance
        shutter = cam.get('建议快门帧数 / Optional shutter (frames)', shutter)
        if cam.get(TAKE):
            width, height = cam['wdk_size']
            blur = cam['wdk_blur']
            shutter = cam['wdk_shutter']
        title = cam.name.split('  ·  ')[0][:26]
    else:
        rot = rv.view_rotation.copy()
        pos = rv.view_location + rot @ Vector((0., 0., rv.view_distance))
        title = '自由取景'
        data = bpy.data.cameras.new(label)
        data.sensor_fit = 'HORIZONTAL'
        data.sensor_width = 36.
        data.clip_start = max(.01, min(.12, sp.clip_start))
        data.clip_end = max(38000., sp.clip_end)
        # Blender draws a free perspective with a 2x view-plane scale.
        # Preserve horizontal FOV for a wide film, cropping the vertical
        # edges to the native movie aspect ratio if needed.
        region = next((r for r in context.area.regions if r.type == 'WINDOW'), None)
        factor = max(1., region.height / max(1., region.width)) if region else 1.
        if rv.view_perspective == 'ORTHO':
            data.type = 'ORTHO'
            data.ortho_scale = 2. / max(.00001, abs(rv.window_matrix[0][0]))
            pos = rv.view_location + rot @ Vector((0., 0., max(16000., rv.view_distance)))
        else:
            data.lens = max(1., min(4999., sp.lens * .5 * factor))
    return data, pos, rot, context.scene.frame_current, (width, height), blur, shutter, title


def _map_probe(text):
    """Read metres, clockwise degrees from north, pitch, lens and timeline frame.

    Parse and validate the whole camera specification before touching Blender.
    This describes a point in 3D. Enclosed or obstructed points are permitted.
    """
    from math import sin, cos, radians
    import re
    values = text.strip().split()
    if (len(text) > 160 or len(values) != 8 or values[0] != 'WDK1'
            or any(not re.fullmatch(r'-?[0-9]{1,4}(?:[.][0-9]{1,5})?', n) for n in values[1:])):
        raise ValueError('请输入格式为 "WDK1 东 北 标高 方位 俯仰 焦距 帧号" 的整行参数')
    x, y, z, yaw, pitch, lens, frame = map(float, values[1:])
    if not (-1000 <= x <= 620 and -680 <= y <= 790 and .1 <= z <= 300):
        raise ValueError('相机坐标超出了取景地图的范围')
    if not (0 <= yaw <= 360 and -89 <= pitch <= 89 and 12 <= lens <= 180 and
            1 <= frame <= 1440 and frame.is_integer()):
        raise ValueError('请检查镜头方向、焦距和帧号')
    a, b = radians(yaw), radians(pitch)
    return dict(eye=[x, y, z], to=[x + 120 * sin(a) * cos(b), y + 120 * cos(a) * cos(b),
                                 z + 120 * sin(b)], lens=lens, f=int(frame), shift=0.,
                ratio=[16, 9], name='MAP', title='自选机位')


def _probe(row, label, source):
    """A new 3D perspective camera, following only the numeric observations."""
    data = bpy.data.cameras.new(label)
    data.clip_start = .06
    data.clip_end = 56000.
    data.sensor_width = 36.
    data.lens = row['lens']
    data.shift_y = row['shift']
    pos = Vector(row['eye'])
    rot = (Vector(row['to']) - pos).to_track_quat('-Z', 'Y')
    width = source.render.resolution_x
    w, h = row['ratio']
    return (data, pos, rot, row['f'], (width, round(width*h/w)),
            False, source.render.motion_blur_shutter, row['name'].upper() + ' ' + row['title'])


def _shoot(context, stage, ob, use_frame):
    if any(m.camera for m in stage.timeline_markers):
        raise ValueError('自由拍摄场景已有用户绑定的剪辑点，请先解除该场景的相机绑定')
    frame = ob['wdk_frame'] if use_frame else context.scene.frame_current
    sp = context.space_data
    sp.lock_camera = False
    sp.use_local_camera = False
    if context.window.scene != stage:
        context.window.scene = stage
        context.evaluated_depsgraph_get()
    stage.camera = ob
    stage.frame_set(frame)
    stage.render.filepath = '//frames/' + ob[TAKE] + '_'
    stage.render.resolution_x, stage.render.resolution_y = ob['wdk_size']
    stage.render.use_motion_blur = ob['wdk_blur']
    stage.render.motion_blur_shutter = ob['wdk_shutter']
    _falloff(stage)
    sp.camera = ob
    sp.region_3d.view_camera_offset = (0., 0.)
    sp.region_3d.view_camera_zoom = 9.
    sp.region_3d.view_perspective = 'CAMERA'
    context.view_layer.update()
    context.area.tag_redraw()


class WDK_OT_save_take(bpy.types.Operator):
    """复制当前的相机或自由视角。创建独立拍摄场景并切换到新相机，城市几何与动画共享"""
    bl_idname = 'wdk.take'
    bl_label = '新建拍摄机位'
    bl_options = {'UNDO'}
    probe: StringProperty(default='', name='实景对照编号', options={'SKIP_SAVE'})
    path_key: StringProperty(default='', name='步行镜头', options={'SKIP_SAVE'})
    from_map: BoolProperty(default=False, name='从地图参数建立', options={'SKIP_SAVE'})
    @classmethod
    def poll(cls, context):
        return _viewport(context) and context.window and not context.screen.is_animation_playing
    def execute(self, context):
        origin = _original(context.scene)
        if self.path_key:
            track = _track(self.path_key)
            if not track or self.from_map or self.probe:
                self.report({'WARNING'}, '请选择一条有效的步行镜头')
                return {'CANCELLED'}
            pose = None
        elif self.from_map:
            try:
                pose = _map_probe(context.window_manager.wdk_pose_text)
            except ValueError as e:
                self.report({'WARNING'}, str(e))
                return {'CANCELLED'}
        elif self.probe and self.probe not in PROBES:
            self.report({'WARNING'}, '未找到对照机位的参数文件')
            return {'CANCELLED'}
        else:
            pose = PROBES.get(self.probe)
        stage = _stage(origin, create=True)
        if any(m.camera for m in stage.timeline_markers):
            self.report({'WARNING'}, '拍摄场景已有用户剪辑点，已保留现有绑定')
            return {'CANCELLED'}
        idx = max([int(o[TAKE][1:]) for o in stage.objects if str(o.get(TAKE, ''))[1:].isdigit()] + [0]) + 1
        code = f'D{idx:02d}'
        if self.path_key:
            info = _walk_camera(code, self.path_key, origin, track)
        else:
            info = _probe(pose, code, origin) if pose else _snapshot(context, code, origin)
        lens, eye, rot, frame, size, blur, shutter, title = info
        ob = bpy.data.objects.new(code + '    ' + title, lens)
        stage.collection.objects.link(ob)
        ob.location = eye
        ob.rotation_euler = rot.to_euler()
        ob[TAKE] = code
        if self.path_key:
            _animate_walk(ob, self.path_key, track)
        if self.from_map:
            ob['地图初始机位 / Initial map pose'] = context.window_manager.wdk_pose_text.strip()
        ob['wdk_frame'] = frame
        ob['wdk_size'] = list(size)
        ob['wdk_blur'] = bool(blur)
        ob['wdk_shutter'] = float(shutter)
        _shoot(context, stage, ob, True)
        if self.path_key:
            self.report({'INFO'}, f'{code} 已建立步行镜头。按空格预览，另存工程可保留动画')
        else:
            self.report({'INFO'}, f'{code} 已就位。按 F12 渲染，另存工程可保留机位')
        return {'FINISHED'}


class WDK_OT_recall(bpy.types.Operator):
    """回到已建立的独立拍摄机位和记录帧"""
    bl_idname = 'wdk.recall'
    bl_label = '取回自定机位'
    code: StringProperty(name='编号')
    @classmethod
    def poll(cls, context):
        return _viewport(context) and context.window and not context.screen.is_animation_playing
    def execute(self, context):
        stage = _stage(context.scene)
        if stage is None:
            return {'CANCELLED'}
        ob = next((o for o in stage.objects if o.type == 'CAMERA' and o.get(TAKE) == self.code), None)
        if not ob:
            return {'CANCELLED'}
        try:
            _shoot(context, stage, ob, context.window_manager.wdk_set_frame)
        except ValueError as exc:
            self.report({'WARNING'}, str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


def _falloff(stage):
    """Scale the edge response for the selected output size in the shot scene."""
    r = stage.render
    for node in stage.node_tree.nodes if stage.node_tree else ():
        if node.type == 'BLUR' and 'Edge falloff' in node.label:
            node.inputs['Size'].default_value = (
                938. * r.resolution_x * r.resolution_percentage / 384000.,
                864. * r.resolution_y * r.resolution_percentage / 216000.)


class WDK_OT_quality(bpy.types.Operator):
    """仅设置自由拍摄场景的输出百分比与采样。原片始终保留原来的设置"""
    bl_idname = 'wdk.resolution'
    bl_label = '设置试拍精度'
    bl_options = {'UNDO'}
    level: IntProperty(name='输出百分比', default=100)
    @classmethod
    def poll(cls, context):
        return _viewport(context) and bool(context.scene.get(LINK))
    def execute(self, context):
        stage = context.scene
        base = _original(stage)
        if stage == base:
            return {'CANCELLED'}
        # Match the production render when the slider returns to 100%.
        choices = {25: (14, 4, .026), 50: (128, 28, .011),
                   100: (base.cycles.samples, base.cycles.adaptive_min_samples, base.cycles.adaptive_threshold)}
        if self.level not in choices:
            return {'CANCELLED'}
        stage.render.resolution_percentage = self.level
        stage.cycles.samples, stage.cycles.adaptive_min_samples, stage.cycles.adaptive_threshold = choices[self.level]
        _falloff(stage)
        return {'FINISHED'}



class WDK_PT_takes(bpy.types.Panel):
    """Exposure and composition tools for custom stills."""
    bl_label = '自由拍摄   /   Camera'
    bl_idname = 'WDK_PT_takes'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = '五道口'
    bl_order = 1
    @classmethod
    def poll(cls, context):
        return _viewport(context) and '地理原点 • WGS84' in context.scene
    def draw(self, context):
        lay, scene, sp = self.layout, context.scene, context.space_data
        layer = _stage(scene)
        cam = scene.camera
        if layer == scene and cam and cam.get(TAKE):
            lay.label(text='F12    ' + cam.name, icon='CAMERA_DATA')
            r = scene.render
            size_x = r.resolution_x * r.resolution_percentage // 100
            size_y = r.resolution_y * r.resolution_percentage // 100
            lay.label(text=f'{size_x} × {size_y}    ·    {scene.cycles.samples} 采样上限')
            buttons = lay.row(align=True)
            for k, label in [(25, '试拍'), (50, '预览'), (100, '全幅')]:
                buttons.operator('wdk.resolution', text=label, depress=r.resolution_percentage == k).level = k
            if not sp.use_local_camera:
                lay.prop(sp, 'lock_camera', text='锁定相机到视图')
                if cam.data.type == 'PERSP':
                    lay.prop(cam.data, 'lens', text='焦距')
                    lay.prop(cam.data, 'shift_y', text='竖直移轴')
        lay.operator('wdk.take', text='将当前视角存为机位', icon='ADD').probe = ''
        if WALK_OPTIONS:
            row = lay.row(align=True)
            row.prop(context.window_manager, 'wdk_walk_path', text='步行')
            row.operator('wdk.take', text='建立').path_key = context.window_manager.wdk_walk_path
            track = WALKS.get(context.window_manager.wdk_walk_path)
            if track:
                lay.label(text=f"{track['length']:.1f} m   ·   60 秒   ·   空格预览", icon='PLAY')
        if STREET:
            wm = context.window_manager
            m = wm.wdk_street_m
            box = lay.box()
            box.label(text='站东 → 东南门   /   992 m')
            box.prop(wm, 'wdk_street_m', text='区间起点 (m)', slider=True)
            box.label(text=f'{m} – {m+80} m   ·   60 秒   ·   建立镜头')
            row = box.row(align=True)
            row.operator('wdk.take', text='向校门').path_key = f's{m:03d}f'
            row.operator('wdk.take', text='向车站').path_key = f's{m:03d}r'
        if OPTIONS:
            row = lay.row(align=True)
            row.prop(context.window_manager, 'wdk_observation', text='')
            row.operator('wdk.take', text='建立').probe = context.window_manager.wdk_observation
        row = lay.row(align=True)
        row.prop(context.window_manager, 'wdk_pose_text', text='地图')
        row.operator('wdk.take', text='建立').from_map = True
        if layer:
            col = lay.column(align=True)
            for ob in sorted((o for o in layer.objects if o.type == 'CAMERA' and o.get(TAKE)), key=lambda o: o.name):
                col.operator('wdk.recall', text=ob.name, depress=layer == scene and ob == cam and not sp.use_local_camera).code = ob[TAKE]
        lay.separator()
        lay.label(text='新机位共享城市，独立取景')
        lay.label(text='请另存工程以保留改动')



class WDK_PT_scout(bpy.types.Panel):
    """Read the native camera collection dynamically. Names remain editable."""
    bl_label = '城市取景   /   Scout'
    bl_idname = 'WDK_PT_scout'
    bl_order = 2
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = '五道口'
    @classmethod
    def poll(cls, context):
        return _viewport(context) and '地理原点 • WGS84' in context.scene
    def draw(self, context):
        lay = self.layout
        wm = context.window_manager
        scene = context.scene
        sp = context.space_data
        current = sp.camera if sp.use_local_camera else scene.camera
        if current:
            lay.label(text=current.name.split('  ·  ')[0], icon='CAMERA_DATA')
        lay.label(text=f'F {scene.frame_current:04d}    /    1440')
        row = lay.row(align=True)
        row.operator('wdk.explore', text='自由查看', icon='VIEW_PERSPECTIVE').walk = False
        row.operator('wdk.explore', text='漫游', icon='ORIENTATION_VIEW').walk = True
        lay.operator('wdk.film', text='回到原片' if scene.get(LINK) else '跟随影片相机',
                     icon='RENDER_ANIMATION').frame = 0
        if any(o.get('route_id') == 'r01' for o in scene.objects if o.type == 'CAMERA'):
            active = bool(current and current.get('route_id') == 'r01')
            lay.operator('wdk.camera', text='R01    优盛至清华东门', icon='TRACKING', depress=active).code = 'r01'
        lay.separator()
        lay.prop(wm, 'wdk_area', expand=True)
        if wm.wdk_area == 'film':
            col = lay.column(align=True)
            col.scale_y = 1.18
            for mark in sorted(_original(scene).timeline_markers, key=lambda m: m.frame):
                if not mark.camera:
                    continue
                label = f'{mark.frame:04d}    {mark.name[2:].strip()}'
                col.operator('wdk.film', text=label, depress=mark.camera == current).frame = mark.frame
        else:
            lay.prop(wm, 'wdk_set_frame')
            col = lay.column(align=True)
            col.scale_y = 1.12
            cams = (o for o in scene.objects if o.type == 'CAMERA' and o.get('view_id', '').startswith(wm.wdk_area))
            for ob in sorted(cams, key=lambda o: o['view_id']):
                label = ob.name.split('  ·  ')[0]
                col.operator('wdk.camera', text=label, depress=ob == current).code = ob['view_id']
        lay.separator()
        lay.label(text='本地取景只改变视口')
        lay.label(text='F12 渲染自定机位' if scene.get(LINK) else 'F12 仍按时间线渲染')
        lay.label(text='按 N 收起或打开侧栏')


CLASSES = (WDK_OT_view, WDK_OT_release, WDK_OT_film, WDK_OT_save_take, WDK_OT_recall, WDK_OT_quality, WDK_PT_takes, WDK_PT_scout)


def register():
    """Register per-session controls. Does not save startup or preferences."""
    key = '_wdk_session_cleanup'
    previous = bpy.app.driver_namespace.get(key)
    if callable(previous):
        previous()
    bpy.types.WindowManager.wdk_pose_text = StringProperty(
        name='地图', description='输入 "WDK1 东 北 标高 方位 俯仰 焦距 帧号" 纯数字参数，再点右侧的建立',
        default='', maxlen=161, options={'SKIP_SAVE'})
    bpy.types.WindowManager.wdk_area = EnumProperty(name='区域', items=SECTIONS, default='a', options={'SKIP_SAVE'})
    bpy.types.WindowManager.wdk_set_frame = BoolProperty(name='切至建议帧', default=True, options={'SKIP_SAVE'})
    if STREET:
        bpy.types.WindowManager.wdk_street_m = IntProperty(
            name='区间起点', min=0, max=STREET['span']-80, default=100, options={'SKIP_SAVE'},
            description='沿步行线路的米数。向校门从小里程出发，向车站从大里程出发')
    if WALK_OPTIONS:
        bpy.types.WindowManager.wdk_walk_path = EnumProperty(name='步行镜头', items=WALK_OPTIONS,
                                                           default=WALK_OPTIONS[0][0], options={'SKIP_SAVE'})
    if OPTIONS:
        bpy.types.WindowManager.wdk_observation = EnumProperty(name='实景对照', items=OPTIONS, default='p01', options={'SKIP_SAVE'})
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.app.driver_namespace[key] = unregister


def unregister():
    """Remove this panel without resetting the timeline or any camera."""
    for cls in reversed(CLASSES):
        if cls.is_registered:
            bpy.utils.unregister_class(cls)
    for name in ('wdk_area', 'wdk_set_frame', 'wdk_observation', 'wdk_pose_text', 'wdk_walk_path', 'wdk_street_m'):
        if hasattr(bpy.types.WindowManager, name):
            delattr(bpy.types.WindowManager, name)
    bpy.app.driver_namespace.pop('_wdk_session_cleanup', None)


if __name__ == '__main__':
    register()

