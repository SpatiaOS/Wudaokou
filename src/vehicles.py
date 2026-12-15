"""Load the CC0 glTF car scans into single editable UV meshes.

The source is the local asset pack. Index winding is preserved by the cyclic
axis permutation (z, x, y). Each car uses a separate packed image triplet.
"""
from pathlib import Path
import struct,json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
# stem, design dimensions including mirrors, front (+Z or -Z in glTF)
CARS=[
 ('black-sedan-car',4.77,2.010,1.49,1),
 ('blue-electric-hatchback',3.82,1.905,1.46,1),
 ('blue-sedan-car',4.66,2.013,1.45,1),
 ('compact-suv',4.37,2.046,1.74,1),
 ('electric-minivan',4.56,2.08,1.925,1),
 ('electric-station-wagon',4.72,2.056,1.507,1),
 ('navy-blue-luxury-sedan',4.97,2.064,1.486,1),
 ('realistic-modern-car',4.62,2.057,1.47,1),
 ('red-crossover-suv',4.25,2.071,1.689,1),
 ('silver-sedan-car',4.58,2.015,1.464,1),
 ('white-suv',4.43,2.072,1.763,1)]
def raw(rec):
    stem,L,W,H,d=rec
    b=(ROOT/'art'/'vehicles'/(stem+'.glb')).read_bytes()
    assert b[:4]==b'glTF'
    n,=struct.unpack_from('<I',b,12)
    j=json.loads(b[20:20+n])
    raw=memoryview(b)[28+n:]
    p=j['meshes'][0]['primitives'][0]
    def array(i):
        a=j['accessors'][i]
        view=j['bufferViews'][a['bufferView']]
        offset=view.get('byteOffset',0)+a.get('byteOffset',0)
        typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        c={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
        assert 'byteStride' not in view
        return np.frombuffer(raw,dtype=typ,count=a['count']*c,offset=offset).reshape(-1,c)
    pos,normal,uv=[array(p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    ix=array(p['indices']).reshape(-1).astype('i4')
    vs=pos[:,[2,0,1]].copy()
    vs-=vs.min(axis=0)
    a=np.array([L*d,W*d,H],dtype=np.float32)/vs.max(axis=0)
    vs*=a;vs-=(L*d*.5,W*d*.5,0.)
    ns=normal[:,[2,0,1]]/a
    ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),.0001)
    coords=uv[ix].copy()
    coords[:,1]=1.-coords[:,1]
    def image(index):
        meta=j['images'][j['textures'][index]['source']]
        assert meta['mimeType']=='image/jpeg'
        t=j['bufferViews'][meta['bufferView']]
        offset=t.get('byteOffset',0)
        return raw[offset:offset+t['byteLength']]
    return vs,ix,ns,coords,[image(i) for i in range(3)]
def smooth_paint(v,ix,n):
    # Dampen high-frequency scan noise under the clear coat. Weld only
    # coincident positions for this calculation; UVs and edges are retained.
    p,ids=np.unique(v,axis=0,return_inverse=True)
    ids=ids.ravel()
    def norm(rows):return rows/np.maximum(1.e-10,np.linalg.norm(rows,axis=1,keepdims=True))
    def accum(ids,x):return np.column_stack([np.bincount(ids,a,minlength=len(p)) for a in x.T])
    base=norm(accum(ids,n))
    source=ids[ix.reshape((-1,3))].ravel()
    target=ids[ix.reshape((-1,3))[:,[1,2,0]]].ravel()
    dot=(base[source]*base[target]).sum(1)
    w=np.clip((dot-.875)*8,0,1)**.76
    w*=np.clip(1.3-np.linalg.norm(p[source]-p[target],axis=1)*3,.052,1)
    w*=np.clip(3.*(p[source,2]-.263),.42,1.)
    w=w[:,None]
    orig=base
    for _ in range(4):
        base=norm(accum(source,base[target]*w)+1.34*base+.43*orig)
    valid=np.clip(((n*base[ids]).sum(1)-.81)*7.,0,1.)[:,None]
    return norm(n*(1.-valid)+base[ids]*valid)
def import_meshes(city):
    import bpy
    from assemble import allocate
    from shaders import N
    work=ROOT/'work/car_pbr'
    work.mkdir(parents=True,exist_ok=True)
    for j,rec in enumerate([*CARS,CARS[7],CARS[7]]):
        stem=rec[0]
        name=f'{j+1:02d}  ·  '+(stem.replace('-',' ').title() if j<11 else '出租车 / Beijing Taxi')
        vs,ix,ns,uv,images=raw(rec)
        me=allocate(name,vs.ravel(),ix,np.arange(0,len(ix),3,dtype='i4'))
        lay=me.uv_layers.new(name='UVMap')
        lay.data.foreach_set('uv',uv.ravel())
        me.polygons.foreach_set('use_smooth',np.ones(len(ix)//3,dtype=bool))
        me.update(calc_edges=True)
        me.normals_split_custom_set_from_vertices(smooth_paint(vs,ix,ns).tolist())
        material=bpy.data.materials.new('车身 · '+name)
        material.use_nodes=True
        material.cycles.emission_sampling='NONE'
        material.diffuse_color=(*[(.04,.045,.05),(.15,.3,.45),(.032,.06,.14),(.31,.32,.28),(.48,.51,.54),(.3,.32,.35),(.02,.033,.055),(.48,.48,.48),(.22,.04,.023),(.33,.36,.39),(.67,.66,.64),(.12,.37,.24),(.15,.32,.44)][j],1.)
        g=N(material.node_tree)
        def txt(k):
            path=work/f"{stem}_{('albedo','occlusionRoughnessMetallic','normal')[k]}.jpg"
            path.write_bytes(images[k])
            im=bpy.data.images.load(str(path),check_existing=True)
            if k:im.colorspace_settings.name='Non-Color'
            return g.new('TexImage',image=im).outputs[0]
        rgb,orm,nrm=[txt(k) for k in range(3)]
        n=g.set(g.new('NormalMap'),.224,nrm).outputs[0]
        separate=g.set(g.new('SeparateColor'),orm).outputs
        base=g.mix(1.,rgb,g.ramp(separate[0],0.,1.,.6,1.),'MULTIPLY')
        local=g.new('TexCoord').outputs['Object']
        x,y,z=g.set(g.new('SeparateXYZ'),local).outputs
        rough=g.ramp(separate[1],.0,.93,.125,.64)
        flake=separate[2]
        if j>=11:
            # Two-tone livery on the body paint. Preserve trim, tyres and glass.
            from shaders import col
            bright=g.set(g.new('RGBToBW'),rgb).outputs[0]
            w=g.ramp(bright,.221,.414,0.,1.)
            band=g.mul(g.ramp(z,.501,.507),g.ramp(z,.848,.856,1.,0.))
            livery=g.mix(band,col('#125437' if j==11 else '#205988'),col('#edac2e'))
            base=g.mix(w,base,livery,'MULTIPLY')
        elif j in (5,7,9,10):
            # The object colour distinguishes otherwise identical vehicles.
            # Its mix mask is computed from the light parts of the body paint.
            high=g.ramp(g.set(g.new('RGBToBW'),rgb).outputs[0],.219,.421)
            base=g.mix(high,base,g.new('ObjectInfo').outputs['Color'],'MULTIPLY')
        if j in (7,11,12):
            # Rear paint interrupted by the plate and lamp meshes. Blend out
            # the noisy baked-in tail lamp highlights on this one model.
            base_z=g.mul(g.ramp(z,.378,.49),g.ramp(z,1.127,1.153,1.,0.))
            deck=g.mul(base_z,g.ramp(x,-2.,-1.80,1.,0.))
            paint=g.mix(1.,g.new('ObjectInfo').outputs['Color'],(.785,.8,.837,1.),'MULTIPLY') if j==7 else livery
            base=g.mix(g.mul(deck,.951),base,paint)
            rough=g.mix(deck,rough,.261)
            flake=g.mix(deck,flake,.214 if j==7 else .24)
            for h in g.t.nodes:
                if h.type=='NORMAL_MAP':h.inputs[0].default_value=.11
        dirt=g.mul(g.ramp(z,.17,.625,.38,0.),g.ramp(g.noise(local,4.7,4.),.13,.68,0.,1.))
        base=g.mix(dirt,base,(.32,.264,.211,1.),'MULTIPLY')
        b=g.new('BsdfPrincipled')
        g.set(b,Base_Color=base,Roughness=rough,Metallic=flake,Coat_Weight=.53,Coat_Roughness=.129,Normal=n)
        g.result(b.outputs[0])
        me.materials.append(material)
        me['attribution']='CC0  •  https://mint.gg/free-3d-models/'+stem
        city.counts['unique_faces']+=len(me.polygons)
        city.protos[f'car.{j}'].append(me)
    print('Embedded fleet',len(CARS),flush=True)
