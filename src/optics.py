"""Editable lens response and display preparation, in the Blender compositor.

Optical diffusion is applied to the linear render before the AgX view transform.
All foreground and background scene pixels originate in the one render layer.
"""
import bpy,os
def setup(s):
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
