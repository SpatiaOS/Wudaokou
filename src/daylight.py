"""Animated Beijing sky and balanced exterior exposure in Cycles.
The sun, the sky and the streetlights are independent keyframed Blender data.
"""
import bpy,math,os
from mathutils import Vector
from shaders import col,N
from math import sin,cos,radians
def point(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()
def transition(f,scale,start,end):
    return 1.+max(0.,min(1.,(f-start)/(end-start)))*(scale-1.)
def light_curve(l,power,shift=0,baseline=0.):
    for f,factor in [(1,0.),(680,0.),(850,.08),(980,.8),(1200,1.),(1440,1.)]:
        gain=1.
        if l.name.startswith('路灯'):gain=transition(f+shift,2.134,770,1190)
        elif l.name.startswith('近光'):gain=transition(f+shift,2.46,785,1190)
        l.energy=power*(baseline+factor*(1.-baseline))*gain
        l.keyframe_insert('energy',frame=f+shift)
def sky(scene,collection):
    world=bpy.data.worlds.new('海淀上空    /    Beijing twilight')
    scene.world=world
    world.use_nodes=True
    g=N(world.node_tree)
    tex=g.new('TexSky','Physical daylight · long falloff',sky_type='NISHITA')
    tex.sun_disc=True;tex.sun_intensity=.019
    tex.sun_size=radians(.665)
    tex.air_density=1.12;tex.dust_density=.85;tex.ozone_density=1.66
    tex.altitude=52
    base=g.new('Background','Sky illumination')
    cool=g.new('Background','Evening · ambient')
    # Subtle blue-hour fill retained below the computed horizon.
    # The diffuse blue component is brightest near the horizon. The physical
    # Nishita lighting and cloud extinction remain active at sunset.
    ray=g.new('TexCoord').outputs['Normal']
    angle=g.math('ABSOLUTE',g.set(g.new('SeparateXYZ'),ray).outputs[2])
    depth=g.ramp(angle,.013,.204)
    cool_tint=g.mix(depth,col('#b4d1ff'),col('#395ba8'))
    g.set(cool,cool_tint,.20)
    g.set(base,g.mix(1.,tex.outputs[0],(.79,.92,1.,1.),'MULTIPLY'),.22)
    bg=g.new('AddShader')
    g.set(bg,base.outputs[0],cool.outputs[0])
    output=g.new('OutputWorld')
    g.set(output,bg.outputs[0])
    world.cycles.sampling_method='MANUAL'
    world.cycles.sample_map_resolution=512
    light=bpy.data.lights.new('秋阳    /    Late sun','SUN')
    sun=bpy.data.objects.new('秋阳   ·   Southwest',light)
    collection.objects.link(sun)
    light.angle=radians(.757)
    sun.location=(-100,-80,210)
    # Frame, compass displacement from north CCW, elevation, sun strength,
    # solar colour, Nishita illuminance, cool floor, camera compensation.
    keys=[(1,123.,30.0,6.54,'#ffebd2',.328,.069,-.51),
          (400,116.,23.3,6.06,'#ffe8cc',.337,.079,-.478),
          (676,111.,16.8,5.68,'#ffdbad',.32,.103,-.35),
          (820,107.,11.3,4.4,'#ffc78d',.306,.13,-.16),
          (965,104.5,6.4,3.26,'#ffac71',.275,.164,.17),
          (1090,102.,2.1,1.57,'#ff935d',.287,.205,.61),
          (1200,100.,.05,.261,'#ff835e',.299,.235,.997),
          (1350,98.5,-2.1,.0,'#ff835e',.256,.201,1.422),
          (1440,97.,-3.8,.0,'#ff835e',.21,.174,1.676)]
    sel=scene.view_settings
    for f,az,el,strength,tint,skyw,ambient,ev in keys:
        a,e=radians(az),radians(el)
        d=Vector((-sin(a)*cos(e),cos(a)*cos(e),sin(e)))
        sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sun.keyframe_insert('rotation_euler',frame=f)
        light.color=col(tint)[:3];light.energy=strength*1.34
        light.keyframe_insert('color',frame=f);light.keyframe_insert('energy',frame=f)
        tex.sun_elevation=e;tex.sun_rotation=-a
        tex.keyframe_insert('sun_elevation',frame=f);tex.keyframe_insert('sun_rotation',frame=f)
        base.inputs[1].default_value=skyw*transition(f,.725,1046,1340)*(1.138 if f<820 else 1.075 if f<1090 else 1.);base.inputs[1].keyframe_insert('default_value',frame=f)
        cool.inputs[1].default_value=ambient*transition(f,.798,880,1310)*(1.57 if f<820 else 1.27 if f<1020 else 1.);cool.inputs[1].keyframe_insert('default_value',frame=f)
        sel.exposure=ev;sel.keyframe_insert('exposure',frame=f)
    g.layout()
    if os.getenv('CLOUD','1')=='1':clouds(scene,collection)
def config(s,quality=48):
    s.render.engine='CYCLES'
    s.unit_settings.system='METRIC'
    s.unit_settings.length_unit='METERS'
    s.render.fps=24;s.render.fps_base=1
    s.frame_start=1;s.frame_end=1440
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16';s.render.image_settings.compression=27
    s.render.film_transparent=False
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.46
    s.render.use_persistent_data=True
    s.render.filepath='//frames/Chengfu_'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.cycles.samples=quality;s.cycles.preview_samples=10
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.cycles.denoising_prefilter='ACCURATE'
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
    s.cycles.volume_bounces=1;s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=14
    s.cycles.sample_clamp_indirect=4.;s.cycles.sample_clamp_direct=30.
    s.cycles.blur_glossy=.75
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.018;s.cycles.adaptive_min_samples=8
    s.cycles.use_light_tree=True
    s.cycles.use_animated_seed=False
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.cycles.use_auto_tile=False

def atmosphere(s,collection,density=.00037):
    """Areal homogeneous medium around the city. True world-space volume."""
    mat=bpy.data.materials.new('北京   /   Suspended haze')
    mat.use_nodes=True
    mat.cycles.homogeneous_volume=True
    g=N(mat.node_tree)
    scatter=g.new('VolumeScatter')
    g.set(scatter,(.815,.885,1.,1.),density,.413)
    for t,d in ((1,1.03),(540,1.09),(942,1.224),(1142,1.77),(1300,2.691),(1440,4.015)):
        scatter.inputs[1].default_value=density*d*transition(t,.946,1070,1375)
        scatter.inputs[1].keyframe_insert('default_value',frame=t)
    # The reflected city glow in the low aerosol layer is independent of
    # the cloud deck. Integrating a dim volume source along the actual ray
    # softens the horizon without superimposing an image on nearby objects.
    haze=g.set(g.new('Emission','散射天光  /  Skyglow'),col('#a5c2e9'),.0)
    for f,power in ((1,0.),(724,0.),(911,.12),(1046,.33),(1165,.68),(1294,.86),(1440,1.)):
        haze.inputs[1].default_value=power*.000024*transition(f,.811,1070,1375)
        haze.inputs[1].keyframe_insert('default_value',frame=f)
    vol=g.set(g.new('AddShader'),scatter.outputs[0],haze.outputs[0])
    g.set(g.new('OutputMaterial'),None,vol.outputs[0])
    g.layout()
    h=24500
    vs=[(-h,-h,-160),(h,-h,-160),(h,h,-160),(-h,h,-160),(-h,-h,335),(h,-h,335),(h,h,335),(-h,h,335)]
    faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    me=bpy.data.meshes.new('Atmosphere extent')
    me.from_pydata(vs,[],faces)
    obj=bpy.data.objects.new('大气  ·  Atmospheric scattering',me)
    obj.display_type='WIRE';obj.hide_select=True
    me.materials.append(mat)
    collection.objects.link(obj)

def clouds(s,collection):
    # Heterogeneous cloud volume over the plain. Soft, broken bands, positioned
    # above the highest relief. All rays including shadows sample the same layer.
    mat=bpy.data.materials.new('高空卷积云  /  High cloud field')
    mat.use_nodes=True
    mat.cycles.volume_step_rate=float(os.getenv('CLOUDSTEP','15'))
    mat.cycles.volume_sampling='DISTANCE'
    g=N(mat.node_tree)
    pos=g.new('NewGeometry').outputs['Position']
    z=g.set(g.new('SeparateXYZ'),pos).outputs[2]
    profile=g.mul(g.ramp(z,2470.,2640.),g.ramp(z,2920.,2710.))
    v=g.set(g.new('VectorMath',operation='MULTIPLY'),pos,(.000223,.000461,.00071)).outputs[0]
    large=g.noise(v,.592,5.,.60)
    detail=g.noise(v,4.6,4.5,.625)
    fac=g.add(g.mul(large,.732),g.mul(detail,.268))
    mask=g.ramp(fac,.526,.692,0.,float(os.getenv('CLOUDWEIGHT','.0063')))
    scatter=g.new('VolumeScatter')
    g.set(scatter,(.994,.995,1.,1.),g.mul(mask,profile),.566)
    g.set(g.new('OutputMaterial'),None,scatter.outputs[0]);g.layout()
    cube=bpy.data.meshes.new('云层体积边界')
    h=28400
    pts=[(x*h,y*h,z) for z in (2465,2935) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    cube.from_pydata(pts,[],faces)
    o=bpy.data.objects.new('云层  ·  Cirrocumulus',cube)
    o.display_type='WIRE';o.hide_select=True;cube.materials.append(mat)
    collection.objects.link(o)
