"""Native, camera-independent viewport option for the large instance sets.

Canonical source meshes are never decimated, edited or deleted. A second
three-dimensional prototype is derived for work in the viewport. All final
renders always reference the full meshes, including independent cameras.
"""
import bpy,math
from collections import Counter
import numpy as np
from model import World
from assemble import allocate,material_slots

def xyz(me):
    a=np.empty(len(me.vertices)*3,'f4')
    me.vertices.foreach_get('co',a)
    return a.reshape(-1,3)

def dominant(me):
    a=np.empty(len(me.polygons),'i4')
    me.polygons.foreach_get('material_index',a)
    return int(np.argmax(np.bincount(a)))

def shell(b,p,material,samples):
    """Convex support hull from a deterministic set of directions."""
    import bmesh
    if len(p)<4:return
    t=np.arange(samples,dtype='f4')+.5
    z=2.*t/samples-1.
    r=np.sqrt(1.-z*z)
    dirs=np.array([np.cos(t*2.39996)*r,np.sin(t*2.39996)*r,z],'f4')
    bounds=np.maximum(np.ptp(p,axis=0),.0001)
    ex=np.vstack([np.argmax((chunk/bounds)@dirs,axis=0)[None,:]+k for k in range(0,len(p),6000) for chunk in (p[k:k+6000],)])
    pick=np.unique(ex)
    corners=p[pick]
    ids=np.unique(np.argmax((corners/bounds)@dirs,axis=0))
    if len(ids)<4:return
    bm=bmesh.new()
    for v in corners[ids]:
        bm.verts.new(v)
    bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
    bm.verts.index_update()
    bm.normal_update()
    b.mesh([tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],material,smooth=True)
    bm.free()

def viewport_glyph(b,verts,mat,ch):
    """Low-cost single-sided segment lettering at the original scale.

    These letters are a solid-view aid. The render always uses the original
    profile and thickness of all the raised registration numbers.
    """
    strokes={
      '0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc',
      '5':'afgcd','6':'afgecd','7':'abc','8':'abcdefg','9':'abcdfg',
      'A':'abcefg','B':'ailbgcd','C':'adef','D':'ailbcd','E':'adefg',
      'F':'aefg','G':'acdefn','H':'bcefg','I':'aild','J':'bcde',
      'K':'fejm','L':'def','M':'bcefhj','N':'bcefhm','O':'abcdef',
      'P':'abefg','Q':'abcdefm','R':'abefgm','S':'afgcd','T':'ail',
      'U':'bcdef','V':'efjk','W':'bcefkm','X':'hjkm','Y':'hjl','Z':'ajkd'}
    ends=[(-1,1,1,1),(1,1,1,0),(1,0,1,-1),(1,-1,-1,-1),(-1,-1,-1,0),(-1,0,-1,1),
          (-1,0,1,0),(-1,1,0,0),(0,1,0,0),(1,1,0,0),(-1,-1,0,0),(0,-1,0,0),
          (1,-1,0,0),(0,0,1,0)]
    lo,hi=verts.min(0),verts.max(0)
    x,y,z=(lo+hi)*.5
    dx,dz=(hi[0]-lo[0])*.426,(hi[2]-lo[2])*.453
    for k in strokes[ch]:
        x1,z1,x2,z2=ends[ord(k)-97]
        a=x+dx*x1;c=x+dx*x2
        d=z+dz*z1;e=z+dz*z2
        r=.0032/max(.001,math.hypot(e-d,c-a))
        u,v=r*(e-d),r*(a-c)
        b.face([(a+u,lo[1],d+v),(c+u,lo[1],e+v),
                (c-u,lo[1],e-v),(a-u,lo[1],d-v)],mat)

def proxy(city,source,proto):
    """Create an editable second shape for very dense repeating objects."""
    family=proto.split('.')[0]
    me=source.data
    if family not in {'glyph','arbor','woodland','conifer','grass','shrub','car','trim','cycle','moped','bar','cond','trough0','trough1','trough2','trough3'}:
        return source
    if family!='glyph' and len(me.polygons)<90:return source
    v=xyz(me);mat=dominant(me)
    stock=World()
    b=stock.batch('· '+me.name)
    if family=='glyph':
        viewport_glyph(b,v,mat,proto[-1])
    elif family in {'arbor','woodland','conifer'}:
        h=10.
        bark=next((i for i,t in enumerate(me.materials) if '皮' in t.name or '根' in t.name),0)
        if family=='woodland':
            shell(b,v[v[:,2]>h*.31],mat,10)
            b.cyl((0,0,0),(0,0,h*.546),.145,bark,4,.078)
        else:
            b.cyl((0,0,0),(0,0,h*.658),.162,bark,6,.074)
            tt=v[v[:,2]>h*(.23 if family=='conifer' else .354)]
            if family=='conifer':
                shell(b,tt,mat,28 if len(v)>20000 else 14)
            else:
                # Preserve the negative spaces at the outer forks.
                q=np.degrees(np.arctan2(tt[:,1],tt[:,0]))
                for d in (-180,-90,0,90):
                    pts=tt[(q>=d)&(q<d+90)]
                    if len(pts)<24:continue
                    shell(b,pts,mat,15)
                    b.cyl((0,0,h*.307),tuple(pts.mean(0)),.086,bark,4,.022)
    elif family in {'shrub','grass'}:
        shell(b,v,mat,18 if family=='shrub' else 9)
    elif family=='car':
        if me.get('attribution'):
            shell(b,v,mat,53)
        else:
            # Wheel, rim and number plate assembly of a parked vehicle.
            from traffic import AXLE
            index=int(proto.split('.')[-1])
            rear,front,r,off=AXLE[index if index<11 else 7]
            black=next((i for i,t in enumerate(me.materials) if any(key in t.name for key in ('橡胶','胎','黑'))),mat)
            for x in (rear,front):
                for y in (off,-off):
                    b.cyl((x,y-.103,r),(x,y+.103,r),r,black,9)
    elif family=='trim':
        for at in (v[:,0].min(),v[:,0].max()):
            pad=v[np.abs(v[:,0]-at)<.219]
            if len(pad)>10:shell(b,pad,mat,12)
    elif family in {'cycle','moped'}:
        low=v.min(0);high=v.max(0)
        L=high[0]-low[0];R=(.152 if family=='moped' else .194)*L
        dark=next((i for i,t in enumerate(me.materials) if any(k in t.name for k in ('橡胶','胎','黑'))),mat)
        for x in (low[0]+R,high[0]-R):
            b.cyl((x,-.042,R),(x,.042,R),R,dark,9)
        shell(b,v[v[:,2]>R*.88],mat,26)
    elif family=='bar':
        low=v.min(0);high=v.max(0)
        for z in (.16,high[2]-.03):
            b.box((.5*(low[0]+high[0]),0,z),(high[0]-low[0],.054,.041),mat)
        for i in range(9):
            b.box((low[0]+(high[0]-low[0])*i/9,0,.5*high[2]),(.024,.035,high[2]),mat)
    elif family=='cond':
        low=v.min(0);high=v.max(0)
        b.box(.5*(low+high),high-low,mat)
    else:shell(b,v,mat,24)
    raw=b.d
    if not len(raw.s):return source
    name='草图  /  '+me.name
    work=allocate(name,np.array(raw.v,'f4'),np.array(raw.i,'i4'),np.array(raw.s,'i4'))
    material_slots(work,me.materials,np.array(raw.m,'i4'))
    work.polygons.foreach_set('use_smooth',np.array(raw.smooth,dtype='?'))
    work.update(calc_edges=True)
    ob=city.object('91   视口简模  •  Viewport only',work,name,(0,0,0))
    ob.hide_render=True;ob.hide_set(True)
    return ob
