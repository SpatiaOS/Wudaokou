"""Cycles materials for the Beijing exterior scene.

Colours supplied to build_material are display RGB. The shaders operate in
linear light. All image maps are physical surface samples, never site views.
Shared groups keep the day/evening control and surface parameters editable.
"""
import bpy, math, json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
resources=json.loads((ROOT/'art/license.json').read_text())
def lin(x):
    x=float(x)
    return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def col(c):
    if isinstance(c,str):c=[int(c.strip('#')[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(lin(x) for x in c[:3])+(1.,)
def assign(tree,socket,x):
    if isinstance(x,bpy.types.NodeSocket):tree.links.new(x,socket)
    elif x is not None:socket.default_value=(x,x,x,1.) if socket.type=="RGBA" and isinstance(x,(int,float)) else x
class N:
    """Minimal node factory for explicit, inspectable Blender node graphs."""
    def __init__(self,tree,clear=True):
        self.t=tree
        if clear:tree.nodes.clear()
    def new(self,what,label='',**kw):
        n=self.t.nodes.new('ShaderNode'+what)
        if label:n.label=label
        for k,v in kw.items():setattr(n,k,v)
        return n
    def set(self,n,*args,**params):
        for i,x in enumerate(args):assign(self.t,n.inputs[i],x)
        for i,x in params.items():assign(self.t,n.inputs[i.replace('_',' ')],x)
        return n
    def math(self,op,a,b=None,c=None):
        n=self.new('Math',operation=op)
        return self.set(n,a,b,c).outputs[0]
    def add(self,a,b):return self.math('ADD',a,b)
    def mul(self,a,b):return self.math('MULTIPLY',a,b)
    def scale(self,v,fac):
        n=self.new('VectorMath',operation='SCALE')
        return self.set(n,v,Scale=fac).outputs[0]
    def ramp(self,x,l,h,lo=0.,hi=1.):
        return self.set(self.new('MapRange'),x,l,h,lo,hi).outputs[0]
    def mix(self,f,a,b,op='MIX'):
        return self.set(self.new('MixRGB',blend_type=op),f,a,b).outputs[0]
    def noise(self,v,scale,detail=3.,rough=.55):
        return self.set(self.new('TexNoise'),v,Scale=scale,Detail=detail,Roughness=rough).outputs[0]
    def socket(self,name):
        return self.new('Attribute',name,attribute_name=name).outputs['Fac']
    def bump(self,h,strength,distance,normal=None):
        return self.set(self.new('Bump'),Strength=strength,Distance=distance,Height=h,Normal=normal).outputs[0]
    def result(self,out):
        self.set(self.new('OutputMaterial'),out)
        self.layout()
    def layout(self):
        # Update positions in linear time in the graph size.
        nodes=list(self.t.nodes);depth={n:0 for n in nodes}
        links=list(self.t.links)
        for _ in range(35):
            change=False
            for e in links:
                a=e.from_node;b=e.to_node
                if depth[a]<=depth[b]:
                    depth[a]=depth[b]+1;change=True
            if not change:break
        y={}
        for n in nodes:
            x=depth[n]
            n.location=(500-252*x,y.get(x,360))
            y[x]=n.location.y-({'BSDF_PRINCIPLED':510,'TEX_IMAGE':340,'TEX_NOISE':355,'MAPPING':340,'TEX_SKY':380,'VECTOR_MATH':250,'GROUP':260}.get(n.type,218))
def light_control():
    name='00  ·  灯光渐起    /    Dusk control'
    if name in bpy.data.node_groups:return bpy.data.node_groups[name]
    t=bpy.data.node_groups.new(name,'ShaderNodeTree')
    g=N(t)
    for label in ('Night','Power'):
        t.interface.new_socket(name=label,in_out='OUTPUT',socket_type='NodeSocketFloat')
    out=t.nodes.new('NodeGroupOutput')
    for j,(label,keys) in enumerate((('Street & window transition',[(1,.0),(510,.02),(760,.12),(880,.29),(1020,.64),(1190,.90),(1320,1.),(1440,1.)]),('Lamp output / cd',[(1,.22),(570,.24),(860,.40),(1050,.82),(1250,.95),(1440,1.)]))):
        val=g.new('Value',label)
        for time,x in keys:
            val.outputs[0].default_value=x
            val.outputs[0].keyframe_insert('default_value',frame=time)
        g.set(out,**{('Night','Power')[j]:val.outputs[0]})
    g.layout();return t
def dusk(g):return g.new('Group',node_tree=light_control()).outputs
def tex(g,key,part,v):
    f=resources[key]['maps'][part]['file']
    img=bpy.data.images.get(f)
    if img is None:
        img=bpy.data.images.load(str(ROOT/'art'/f),check_existing=True)
        if part!='Diffuse':img.colorspace_settings.name='Non-Color'
    n=g.new('TexImage',key+'  •  '+part,image=img,projection='BOX',projection_blend=.025,interpolation='Linear')
    return g.set(n,v).outputs[0]
SURF={
'stone':('granite_tile_03',1.8,1.45,.19,.008),
'concrete':('concrete_wall_004',3.,1.55,.28,.025),
'cast':('concrete_floor_02',3.,1.6,.35,.015),
'tile':('concrete_tile_facade',2.,4.7,.32,.012),
'brick':('brick_wall_003',3.85,1.93,.84,.023),
'shutter':('painted_metal_shutter',2.,1.9,.62,.03),
'plaster':('grey_plaster',2.8,1.55,.36,.008),
'stucco':('white_bricks',1.85,1.6,.46,.012),
'asphalt':('asphalt_04',4.68,1.90,.96,.024),
'oldroad':('asphalt_02',5.31,3.02,.991,.021),
'sidewalk':('concrete_pavement',2.15,1.96,.98,.024),
'paver':('concrete_pavers_03',2.12,1.94,.91,.026),
'cobble':('brick_pavement_02',2.,2.48,.83,.024),
'court':('concrete_floor_worn_02',4.2,1.95,.71,.009),
'roof':('concrete_floor_02',6.,1.85,.47,.012),
'grass':('leafy_grass',3.75,1.94,.86,.043),
'soil':('sparse_grass',2.6,2.75,.83,.04),
'bark':('bark_platanus',1.4,2.71,.88,.045),
'wood':('chinese_hackberry_bark',2.3,2.5,.48,.018),
'panel':('concrete_panels',8.,1.47,.46,.012),
'yard':('pavement_02',2.12,1.35,.85,.024)
}
def lane_polish(g,coord,base,roughness,grit):
    """Tyres selectively polish the aggregate. Crossfall has a different
    roughness on both shoulders. The geometric road profile is per vertex.
    Both effects vanish on materials without the survey attribute.
    """
    attr=g.new('Attribute','Lateral offset · kerb · length',attribute_name='road_profile').outputs['Vector']
    v,w,t=g.set(g.new('SeparateXYZ'),attr).outputs
    valid=g.ramp(w,1.,4.)
    mag=g.math('ABSOLUTE',v)
    ang=g.set(g.new('CombineXYZ'),v,g.mul(t,.059),0.).outputs[0]
    drift=g.ramp(g.noise(ang,.515,2.52),.25,.74,-.193,.193)
    q=g.add(mag,drift)
    # The two wheel bands of a family car are about 1.6 m apart.
    width=g.ramp(w,6.5,10.35,3.335,3.509)
    offset=g.math('ABSOLUTE',g.add(g.math('FRACT',g.math('DIVIDE',q,width)),-.5))
    tyre=g.ramp(g.math('ABSOLUTE',g.add(offset,-.227)),.0,.156,1.,0.)
    apron=g.math('SUBTRACT',mag,w)
    lane=g.mul(valid,g.ramp(apron,-.218,.562,1.,0.))
    wear=g.mul(g.mul(lane,tyre),g.ramp(g.noise(ang,1.13,4.54),.27,.72,.13,.997))
    scuff=g.mul(g.ramp(g.noise(ang,6.44,4.4,.73),.28,.73,.53,1.11),wear)
    # Silt and dust build up in the perimeter of the motor lanes.
    shoulder=g.mul(valid,g.ramp(g.math('ABSOLUTE',apron),.0,.72,1.,0.))
    base=g.mix(shoulder,base,(1.22,1.178,1.088,1.),'MULTIPLY')
    base=g.mix(scuff,base,(.633,.651,.66,1.),'MULTIPLY')
    smooth=g.mul(roughness,g.ramp(scuff,.02,.92,1.,.64))
    return base,g.math('MAXIMUM',smooth,.23)
def surfaces(g,kind,bs,color,rough,props):
    key,size,gain,fac,relief=SURF[kind]
    # Object local metres at full geometric scale; box projection across all sides.
    coord=g.new('TexCoord').outputs['Object']
    v=g.scale(coord,1/props.get('period',size))
    texcol=tex(g,key,'Diffuse',v)
    lum=g.set(g.new('RGBToBW'),texcol).outputs[0]
    dark=g.mul(lum,gain**2)
    base=g.mix(fac,color,dark,'MULTIPLY')
    if kind in ('bark','grass','soil','wood','brick','court','cobble','yard'):
        base=g.mix(.24,base,texcol,'MULTIPLY')
    if kind in ('asphalt','sidewalk','grass','soil','oldroad','paver','court','yard','cobble','roof'):
        normalmap=tex(g,key,'nor_gl',v)
        geomnorm=g.new('NewGeometry').outputs['Normal']
        nz=g.set(g.new('SeparateXYZ'),geomnorm).outputs[2]
        norm=g.set(g.new('NormalMap',space='OBJECT'),g.ramp(nz,.73,.99,0.,1.31 if kind in ('asphalt','oldroad') else .884),normalmap).outputs[0]
    else:norm=None
    if kind=='asphalt':
        # Worn aggregate, cracks, patched tar, damp mineral specular.
        m=g.noise(coord,.21,5.,.62)
        amt=g.ramp(m,.32,.57,.95,0.)
        cracks=tex(g,'asphalt_02','Diffuse',g.scale(coord,.163))
        base=g.mix(amt,base,g.scale(cracks,6.2),'MULTIPLY')
        rrough=g.ramp(m,.27,.75,rough-.19,rough+.19)
        rrough=g.mix(.25,rrough,tex(g,key,'Rough',v))
        h=tex(g,key,'Displacement',v)
        normal=g.bump(h,.71,relief,norm)
        fine=g.noise(coord,97.,2)
        normal=g.bump(fine,.71,.0044,normal)
        grit=g.ramp(fine,.25,.706,.577,1.48)
        base=g.mix(1.,base,grit,'MULTIPLY')
        # Weathered aggregate and patched asphalt have different gloss.
        rrough=g.mul(rrough,g.ramp(dark,.36,1.15,.61,1.013))
        base,rrough=lane_polish(g,coord,base,rrough,grit)
    else:
        rrough=g.mix(.35,rough,tex(g,key,'Rough',v))
        normal=g.bump(tex(g,key,'Displacement',v),.65,relief,norm)
    # Broader grime and colour variation avoids repeating pencil-clean walls.
    aging=g.noise(coord,.115 if kind not in ('grass','soil') else .25,5.,.69)
    weather=g.ramp(aging,.24,.71,.424,1.236)
    mod=g.ramp(g.socket('panel_seed'),0.,1.,.85,1.09)
    base=g.mix(1,base,g.mul(mod,weather),'MULTIPLY')
    if kind in ('stone','concrete','tile','brick','stucco','panel','plaster','cast'):
        stretch=g.new('VectorMath',operation='MULTIPLY')
        lateral=g.set(stretch,coord,(1.3,1.3,.14)).outputs[0]
        stain=g.ramp(g.noise(lateral,1.45,3.6),.37,.75,1.065,.74)
        base=g.mix(1.,base,stain,'MULTIPLY')
    if kind in ('sidewalk','court','oldroad','paver','concrete','stone','cast'):
        mottling=g.noise(coord,3.83,5.31,.673)
        base=g.mix(1.,base,g.ramp(mottling,.29,.71,.588,1.18),'MULTIPLY')
        stains=g.ramp(g.noise(coord,.552,6.,.734),.311,.445,.481,1.)
        base=g.mix(1.,base,stains,'MULTIPLY')
        if kind in ('sidewalk','court','paver'):
            # Narrow mineral stains and chips. Reflectance, normals and
            # diffuse response share the same scale and coordinate field.
            speck=g.noise(coord,17.24,3.933,.59)
            grit=g.ramp(speck,.232,.344,.18,1.)
            wet=g.ramp(mottling,.167,.51,.47,1.125)
            base=g.mix(1.,base,grit,'MULTIPLY')
            rrough=g.mul(rrough,wet)
            normal=g.bump(speck,.29,.0051,normal)
    g.set(bs,Base_Color=base,Normal=normal,Roughness=rrough)
def coated_glass(g,bs,color,rough,metal,emit,kind):
    # Coated panes over opaque spandrels. View-dependent colour is integrated
    # by Cycles from the exterior. Shops with visible interiors use clear.
    seed=g.socket('panel_seed')
    coord=g.new('TexCoord').outputs['Object']
    x,y,z=g.set(g.new('SeparateXYZ'),coord).outputs
    opaque=kind=='smoke'
    shade=g.ramp(seed,.032,.914,.285,1.032)
    # Closed, half-open and open curtains. The pattern is varied per glazing
    # panel and stays fixed to the actual surface, even on an oblique view.
    qs=g.math('FRACT',g.mul(seed,7.986))
    across=g.add(g.mul(x,1.19),g.mul(y,.91))
    cloth=g.ramp(g.math('SINE',g.add(g.mul(across,28.8),g.mul(seed,207.))),-1.,1.,.668,1.08)
    slats=g.ramp(g.math('SINE',g.add(g.mul(z,50.2),g.mul(seed,22.))),-.96,.017,.718,1.036)
    folds=g.mix(g.ramp(qs,.48,.741),slats,cloth)
    rolling=g.mix(g.ramp(qs,.038,.5),1.,folds)
    # A few darker closed panels and a slightly off-white diffuse coat add
    # optical density independently of the interior lights.
    tint=g.mix(g.ramp(qs,.72,.997),color,(.169,.156,.134,1.))
    day=g.mix(1.,tint,g.mul(shade,rolling),'MULTIPLY')
    # Interior groups transition at different times. Most stay unlit. The
    # brightest local areas are at lamp height and fade toward the floor.
    lever=dusk(g)
    warm=g.ramp(g.math('FRACT',g.mul(seed,37.7)),.28,.482)
    temp=g.mix(warm,col('#c4ebff'),col('#ffcf93'))
    start=g.ramp(g.math('FRACT',g.mul(seed,14.37)),0.,1.,.04,.69)
    phase=g.ramp(g.math('SUBTRACT',lever['Night'],start),-.01,.318,0.,1.)
    on=g.ramp(seed,.788 if opaque else .71,.99,0.,1.)
    cloud=g.noise(coord,.63,2.797)
    shade2=g.ramp(cloud,.26,.698,.339,1.174)
    lamp=g.mul(g.mul(g.mul(on,rolling),phase),g.mul(shade2,.080 if opaque else .287))
    # Roller-wave, frame pressure and small differences in panel orientation.
    shape=g.noise(coord,.347,2.1)
    bias=g.add(g.mul(g.add(seed,-.51),.21),.003)
    incline=g.add(g.mul(across,bias),g.mul(z,g.add(g.mul(qs,.163),-.081)))
    normal=g.bump(g.add(shape,incline),.29,.041)
    g.set(bs,Base_Color=day,Metallic=max(.264,metal),IOR=1.496,Coat_Weight=.665,Coat_Roughness=.062,
          Roughness=g.ramp(qs,0,1,max(.046,rough*.6),max(.104,rough*1.244)),Normal=normal,Coat_Normal=normal,
          Emission_Color=temp,Emission_Strength=g.add(lamp,g.mul(lever['Power'],emit)) if emit else lamp)
def district(g,bs,c,props,far):
    """Low relief window layout on 3D massing in the wider district."""
    geom=g.new('NewGeometry')
    pos=geom.outputs['Position']
    n=geom.outputs['Normal']
    v=g.set(g.new('VectorMath',operation='CROSS_PRODUCT'),(0.,0.,1.),n).outputs[0]
    x=g.set(g.new('VectorMath',operation='DOT_PRODUCT'),pos,v).outputs['Value']
    z=g.set(g.new('SeparateXYZ'),pos).outputs[2]
    sides=g.math('LESS_THAN',g.math('ABSOLUTE',g.set(g.new('SeparateXYZ'),n).outputs[2]),.53)
    u=g.mul(x,1./props['pitch']);v=g.mul(z,1./props['floors'])
    uu=g.math('ABSOLUTE',g.add(g.math('FRACT',u),-.5))
    vv=g.math('ABSOLUTE',g.add(g.math('FRACT',v),-.52))
    edge=g.math('MAXIMUM',uu,g.mul(vv,1.04))
    mask=g.mul(sides,g.ramp(edge,.263,.283,1.,0.))
    seed=g.add(g.mul(g.math('FLOOR',u),.18562),g.mul(g.math('FLOOR',v),4.98291))
    val=g.set(g.new('TexWhiteNoise',noise_dimensions='1D'),W=seed).outputs[0]
    gl=g.mix(val,col('#243036'),col('#56616a'))
    color=g.mix(mask,c,gl)
    rough=g.ramp(mask,0.,1.,.81,.27)
    night=dusk(g)['Night']
    state=g.ramp(val,.757 if far else .728,.983,0.,.146 if far else .242)
    tint=g.ramp(g.math('FRACT',g.mul(val,103.07)),.3,.713)
    temperature=g.mix(tint,col('#acc7dd'),col('#ffcf99'))
    light=g.mul(night,g.mul(mask,state))
    if not far:
        stripe=g.mul(mask,g.ramp(uu,.0135,.02,1.,0.))
        color=g.mix(stripe,color,col('#9a9790'))
        color=g.mix(1.,color,g.ramp(g.noise(pos,.17,2.),.27,.68,.69,1.),'MULTIPLY')
        g.set(bs,Normal=g.bump(g.mul(mask,-1.),.48,.085))
    g.set(bs,Base_Color=color,Roughness=rough,Metallic=g.mul(mask,.36),Emission_Color=temperature,Emission_Strength=light)
def construct(g,kind,color,rough,metal,emit,props):
    bs=g.new('BsdfPrincipled')
    g.set(bs,Base_Color=color,Roughness=rough,Metallic=metal)
    if kind in SURF:surfaces(g,kind,bs,color,rough,props)
    if kind in ('urban','city'):district(g,bs,color,props,kind=='city')
    if kind in ('glass','smoke'):
        coated_glass(g,bs,color,rough,metal,emit,kind)
    elif kind=='genesis_led':
        import tech
        return tech.led_material(g,bs,color)
    elif kind=='weathered':
        coord=g.new('TexCoord').outputs['Object']
        scale=g.noise(coord,2.1,4.4,.68)
        dust=g.noise(coord,23.,3.3,.62)
        grime=g.mul(scale,g.ramp(dust,.22,.74,.51,1.31))
        mod=g.ramp(grime,.21,.70,.34,1.15)
        corroded=g.ramp(grime,.22,.65,1.,0.)
        base=g.mix(1.,color,mod,'MULTIPLY')
        base=g.mix(g.mul(.24,corroded),base,col('#a97546'),'MULTIPLY')
        g.set(bs,Base_Color=base,Normal=g.bump(dust,.44,.00254),Roughness=g.ramp(corroded,0.,1.,max(.05,rough-.068),min(1.,rough+.13)))
    elif kind in ('clear','cabglass'):
        # Infinitely thin coated glass approximation. No backdrop/image nodes.
        t=g.new('BsdfTransparent')
        cab=kind=='cabglass'
        if cab:
            # Thin tinted laminate with a dark instrument panel behind.
            g.set(t,(.516,.586,.651,1.))
        else:g.set(t,tuple(.64+.34*min(1,c**.5) for c in color[:3])+(1,))
        coord=g.new('TexCoord').outputs['Object']
        wave=g.bump(g.noise(coord,.62,1.87),.044,.039)
        fres=g.set(g.new('Fresnel'),1.543,wave).outputs[0]
        gleam=g.new('BsdfGlossy')
        gleam_color=(.43,.48,.509,1.) if cab else (.89,.93,.98,1.)
        g.set(gleam,gleam_color,min(.089,rough*.558),Normal=wave)
        return g.set(g.new('MixShader'),g.ramp(fres,0.,1.,.008 if cab else .043,1.),t.outputs[0],gleam.outputs[0]).outputs[0]
    elif kind in ('leaf','canopy','shrub'):
        s=g.socket('panel_seed')
        ochre=g.mix(.51,color,(1.,.56,.114,1),'MULTIPLY')
        leaf=g.mix(g.ramp(s,.80,.99),color,ochre)
        leaf=g.mix(1.,leaf,g.ramp(s,.03,.91,.57,1.42),'MULTIPLY')
        g.set(bs,Base_Color=leaf,Specular_IOR_Level=.27)
        tr=g.set(g.new('BsdfTranslucent'),leaf)
        return g.set(g.new('MixShader'),.34,bs.outputs[0],tr.outputs[0]).outputs[0]
    elif kind=='sports':
        uv=g.new('TexCoord').outputs['Object']
        chips=g.noise(uv,168.,1.53,.73)
        wear=g.noise(uv,.349,6.,.743)
        d=g.ramp(wear,.25,.71,.68,1.22)
        grit=g.mul(d,g.ramp(chips,.247,.724,.658,1.18))
        rubber=g.mix(1.,color,grit,'MULTIPLY')
        g.set(bs,Base_Color=rubber,Roughness=g.ramp(wear,.278,.68,.533,.874),
              Normal=g.bump(chips,.704,.0032,g.bump(wear,.534,.017)))
    elif kind in ('metal','paint','stripe','lacquer'):
        g.set(bs,Coat_Weight=.31 if kind in ('paint','metal') else .12,Coat_Roughness=.19)
        if kind=='stripe':
            v=g.new('TexCoord').outputs['Object']
            f=g.noise(v,16.72,4.,.69)
            erode=g.ramp(g.add(g.mul(g.noise(v,.576,5.,.62),.353),f),.474,.593,.105,1.)
            flakes=g.mul(erode,g.ramp(f,.244,.63,.19,1.033))
            g.set(bs,Base_Color=g.mix(1.,color,flakes,'MULTIPLY'),
                  Normal=g.bump(f,.657,.0051),Roughness=g.ramp(f,.24,.79,.38,.665))
        if kind=='lacquer':
            g.set(bs,Coat_Weight=.87,Coat_Roughness=.09)
    if emit>0 and kind not in ('glass','smoke'):
        lc=dusk(g)
        out=g.mul(lc['Power'],emit)
        if kind=='light':out=g.mul(out,g.ramp(lc['Night'],0,1,.5,1.))
        if kind=='streetlamp':out=g.mul(emit,g.ramp(lc['Night'],.209,.599,0.,1.))
        if kind=='signal':out=g.mul(g.ramp(lc['Night'],0,1,1.,.42),emit)
        g.set(bs,Emission_Color=color,Emission_Strength=out)
    return bs.outputs[0]
cache={}
def build_material(spec):
    name,c,rough,metal,emit,kind,props=spec
    key=str(spec)
    if key in cache:return cache[key]
    material=bpy.data.materials.new(name)
    m=material
    m.diffuse_color=color=col(c)
    m.use_nodes=True
    m.cycles.emission_sampling='NONE'
    m['surface_family']=kind
    g=N(m.node_tree)
    out=construct(g,kind,color,rough,metal,emit,props)
    g.result(out)
    cache[key]=m
    return m
