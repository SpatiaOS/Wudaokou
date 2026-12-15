"""Road, cycleway and pavement geometry. Heights in metres above road surface."""
from siteplan import *
from types import SimpleNamespace
def materials(s):
    def m(n,c,k='plain',rough=.7,metal=.0):return s.mat('市政 · '+n,c,rough=rough,metal=metal,kind=k)
    return SimpleNamespace(
        tarmac=m('沥青 / Aggregate','#525357','asphalt',.67),secondary=m('修补 / Asphalt patch','#4a4b4f','oldroad',.65),
        path=m('巷道 / Pavers','#8a8881','cobble'),super=m('道路 / Far','#505257'),curb=m('花岗岩路缘石','#adaba3','cast'),
        sidewalk=m('水泥砖 / Footpath','#ada8a0','sidewalk'),tactile=m('盲道 / Tactile','#c6a76b','stone'),
        driveway=m('人行出入口','#948f88','paver'),ground=m('院落 / Weathered','#9d998e','court'),
        soil=m('土壤','#766b51','soil'),grass=m('绿地','#7f8749','grass'),green=m('街心绿化基座','#386e60','paint',.55,.1),
        field=m('塑胶球场','#688061','sports'),track=m('红色跑道','#9f5645','sports'),fence=m('球网','#28534a','metal',.45,.42),
        water=m('水','#496061','lacquer',.16,.33),white=m('白色热熔标线','#e4e0ce','stripe',.5),
        yellow=m('黄色热熔标线','#efbc43','stripe',.52),cycle=m('自行车道','#964740','asphalt',.7),
        steel=m('铸铁','#4c4a47','metal',.63,.62),drain=m('铸铁阴影','#242529','metal',.74,.46),
        crack=m('补缝 / Tar','#252427','plain',.58),seam=m('伸缩缝','#625e56'),
        trail=m('轮辙 / Runoff','#494b4e','asphalt',.58),moss=m('缝隙','#57583b','soil'),
        treepit=m('树池','#593e30','soil'),decor=m('护栏连接','#89918d','metal',.54,.38),
        sand=m('旧砂石','#97886d','cast'))
def strip(b,p1,p2,w,z,mat,offset=0):
    x,y=p1[:2];u,v=p2[:2];r=hypot(x-u,y-v)
    if r<.005:return
    a=(y-v)/r;c=(u-x)/r
    e=offset-w*.5;f=offset+w*.5
    b.face([(x+a*e,y+c*e,z),(u+a*e,v+c*e,z),(u+a*f,v+c*f,z),(x+a*f,y+c*f,z)],mat)
def line(b,axis,start,end,lat0,lat1,width,mat,z=.006):
    a=axis.at(start,lat0);c=axis.at(end,lat1)
    strip(b,a,c,width,z,mat)
def band(b,ax,start,end,fac,mat,z,step=8.):
    n=ceil((end-start)/step)
    if n<1:return
    vs=[];fs=[]
    for i in range(n+1):
        t=start+(end-start)*i/n;d,e=fac(t)
        vs.extend((ax.at(t,d,z),ax.at(t,e,z)))
        if i:fs.append((i*2-2,i*2,i*2+1,i*2-1))
    b.mesh(vs,fs,mat)
def dash(b,ax,s0,s1,lat,width,mat,period=8.,length=3.35,z=.006):
    for s in np.arange(s0,s1-.15,period):
        a=min(s+length,s1);line(b,ax,s,a,lat(s),lat(a),width,mat,z)
def flat(b,pts,z,m):
    b.face([(x,y,z) for x,y in outline(pts)],m)
def outline(pts):
    return pts if sum(x*v-y*u for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))>0 else pts[::-1]
def arrow(b,typ,m,sz=1,z=.008):
    def draw(pts):
        flat(b,[(x*sz,y*sz) for x,y in pts],z,m)
    x1=-2.8
    if 'S' in typ:
        draw([(x1,-.092),(1.27,-.092),(.57,-.49),(2.85,0),(.57,.49),(1.27,.092),(x1,.092)])
    for d,l in ((1,'L'),(-1,'R')):
        if l in typ:
            h=.45 if 'S' in typ else 1.53
            draw([(x,d*y) for x,y in [(x1,-.10),(h-.24,-.10),(h+.10,.14),(h+.10,.58),(h+.75,.58),(h-.08,1.37),(h-1.25,.58),(h-.35,.58),(h-.35,.35),(h-.51,.10),(x1,.10)]])
def bound(axis,j,sign):
    # Mitres shared with Axis.polygon, identical on either side of each join.
    x,y,w,edge=axis.pts[j]
    a=axis.angles[max(0,j-1)];c=axis.angles[min(len(axis.angles)-1,j)]
    d=sign*w/max(.5,cos(.5*(a-c)))
    return x-sin(.5*(a+c))*d,y+cos(.5*(a+c))*d
def highways(s,p,m):
    """Separate the six major ribbons from the union, with exclusive ownership
    at intersections. Interpolated signed offset, traffic limit and chainage
    drive tyre burnish & edge deposits independently of all cameras.
    """
    drawn=Polygon()
    for ax in AXES:
        b=s.batch(ax.name+' · 车辙沥青  /  Rolled surface')
        guide=[]
        for j,(a,z) in enumerate(zip(ax.s,ax.s[1:])):
            cell=poly([bound(ax,j,-1),bound(ax,j+1,-1),bound(ax,j+1,1),bound(ax,j,1)])
            cell=cell.difference(drawn)
            if cell.is_empty:continue
            # Short sectors prevent long interpolation of the wheel bands on bends.
            A=ax.angles[j];x,y=ax.pts[j][:2];c=cos(A);sn=sin(A)
            first=len(b.d.v)
            paint(b,cell,0.,m.tarmac,tint=.57)
            vs=np.array(b.d.v[first:],dtype='f8').reshape(-1,3)
            u=(vs[:,0]-x)*c+(vs[:,1]-y)*sn+a
            d=-(vs[:,0]-x)*sn+(vs[:,1]-y)*c
            edge=np.interp(u,ax.s,[q[3] for q in ax.pts])
            guide.extend(np.column_stack((d,edge,u)).ravel().tolist())
        b.d.flags['road_profile']=guide
        drawn=drawn.union(ax.polygon())
    side=p.drive.difference(drawn)
    s.stats['main_road_area_m2']=round(drawn.area,3)
    s.stats['shared_area_m2']=round(side.intersection(drawn).area,6)
    return side
def plan_surf(s,p,m):
    s.group='05  城市地表  •  Public realm/01  路网与铺装  •  Ground'
    b=s.batch('街区基面  /  Level datum')
    b.face([(-8300,-7700,-.037),(8500,-7700,-.037),(8500,8250,-.037),(-8300,8250,-.037)],m.ground)
    b.face([(-3770,-2780,-.020),(3010,-2780,-.020),(3010,3180,-.020),(-3770,3180,-.020)],m.ground)
    residual=highways(s,p,m)
    for name,geo,mat,z in [
        ('绿地 / Allotments',p.planted,-1,-.014),('水面 / Channels',p.water,m.water,-.011),
        ('车行 / Pavement',residual,m.tarmac,0),('步道 / Paths',p.paths,m.path,-.007)]:
        b=s.batch(name)
        for q in tiles(geo):
            if q.area<.12:continue
            use=(m.grass if q.area>10 else m.soil) if mat==-1 else mat
            if mat==m.tarmac and not MID.intersects(q):use=m.super
            paint(b,q,z,use)
    b=s.batch('人行道 / Pavement slabs')
    for q in tiles(p.sidewalk,275):paint(b,q,.145,m.sidewalk)
    b=s.batch('路缘石 / Continuous kerbs')
    curb=p.sidewalk.boundary.intersection(p.drive.boundary.buffer(.045,quad_segs=1))
    # Rebuild curved curbs as strips: inside is +0.145, street side is 0.
    for q in parts(p.sidewalk):
        if q.area<.27:continue
        for ring in [q.exterior,*q.interiors]:
            coords=list(ring.coords)
            for (x,y),(u,v) in zip(coords,coords[1:]):
                if hypot(x-u,y-v)<.012:continue
                b.face([(x,y,.145),(u,v,.145),(u,v,-.025),(x,y,-.025)],m.curb)
    for q in parts(p.sidewalk.intersection(p.drive.buffer(.212,quad_segs=3))):
        if q.area>.055:paint(b,q,.151,m.curb)
    b=s.batch('停车坪 / Parking surfaces')
    for w,q in p.parkings:
        if q.area<21:continue
        cut=q.difference(p.drive).difference(p.footprint)
        paint(b,cut,-.003,m.secondary)
    b=s.batch('校园与运动场 / Athletics')
    for w,q in p.pitches:
        if w["id"]==1559143084:continue
        if q.is_empty or q.area<60:continue
        t=w['tags']
        if t.get('leisure')=='sports_centre':continue
        track=t.get('leisure') in ['track','stadium'] or t.get('sport') in ('running','athletics')
        if track and q.area<1000:continue
        paint(b,q,-.010 if track else -.005,m.track if track else m.field)
        if track:
            for i in range(6):
                a=q.buffer(-.5-1.15*i,quad_segs=4)
                if a.area>90:paint(b,a.difference(a.buffer(-.065,quad_segs=4)),-.0062,m.white)
            paint(b,q.buffer(-8.5,quad_segs=5),-.0077,m.field)
        elif q.geom_type=='Polygon':
            pts=list(q.minimum_rotated_rectangle.exterior.coords)
            a,bb,c=pts[:3];d,l=dist(a,bb),dist(bb,c)
            if d<l:d,l=l,d;a,bb=bb,c
            v=b.local((q.centroid.x,q.centroid.y,-.002),atan2(bb[1]-a[1],bb[0]-a[0]))
            if t.get('sport')=='futsal' and -230<q.centroid.x<-60 and -330<q.centroid.y<-90:
                small_pitch(v,m,d,l)
                continue
            v.box((0,0,0),(.075,l*.94,.0022),m.white)
            for j in (-1,1):
                v.box((d*.47*j,0,0),(.075,l*.94,.002),m.white)
                v.box((0,l*.47*j,0),(d*.94,.075,.002),m.white)
                if d>18:
                    for k in (-1,1):v.box((d*.40*j,k*l*.23,0),(d*.14,.069,.002),m.white)
                    v.box((d*.33*j,0,0),(.069,l*.46,.002),m.white)
            r=min(l*.18,d*.097)
            for i in range(28):
                a=i*2*pi/28;c=(i+1)*2*pi/28
                strip(v,(cos(a)*r,sin(a)*r),(cos(c)*r,sin(c)*r),.066,.002,m.white)
def small_pitch(v,m,d,l):
    """Pair of tubular goals with tensioned netting in Huaqing’s play court."""
    x=d*.5-1.57;y=l*.5-.67
    def quarter(u,xx,yy,r,start,stop,n):
        for i in range(n):
            a=start+(stop-start)*i/n;b=start+(stop-start)*(i+1)/n
            strip(u,(xx+cos(a)*r,yy+sin(a)*r),(xx+cos(b)*r,yy+sin(b)*r),.073,.0017,m.white)
    quarter(v,0,0,3,0,2*pi,48)
    v.box((0,0,0),(.076,2*y,.002),m.white)
    v.cyl((0,0,.0002),(0,0,.0022),.112,m.white,16)
    for side in (-1,1):
        u=v.local((x*side,0,0),pi if side<0 else 0)
        u.box((0,0,0),(.075,2*y,.002),m.white)
        u.box((-x,y,0),(2*x+.076,.075,.002),m.white)
        for yy in (-1.5,1.5):
            quarter(u,0,yy,5.78,pi/2,pi,17) if yy>0 else quarter(u,0,yy,5.78,pi,1.5*pi,17)
        u.box((-5.78,0,0),(.074,3,.002),m.white)
        for distp in (6.,10.):u.cyl((-distp,0,.0001),(-distp,0,.0022),.104,m.white,12)
        for sign in [-1,1]:
            q=1.541*sign
            u.cyl((0,q,-.006),(0,q,2.073),.042,m.white,12)
            u.cyl((0,q,.042),(1.054,q,.042),.031,m.decor,9)
            u.cyl((0,q,2.021),(.722,q,2.021),.031,m.decor,9)
            u.cyl((.722,q,2.021),(1.054,q,.042),.027,m.decor,8)
            for k in range(1,9):
                t=k/9
                u.cyl((.722*t,q,2.01),(1.054*t,q,.046),.005,m.fence,4)
        for off,z,r in [(1.054,.042,.032),(.722,2.021,.029),(0,2.04,.041)]:
            u.cyl((off,-1.541,z),(off,1.541,z),r,m.white if off==0 else m.decor,12)
        for k in range(1,29):
            q=1.54*(k/14.5-1)
            u.cyl((.722,q,2.021),(1.054,q,.042),.005,m.fence,4)
            u.cyl((.722,q,2.021),(0,q,2.021),.005,m.fence,4)
        for k in range(1,19):
            t=k/19;z=2.021-1.979*t;off=.722+.332*t
            for a in (-1.54,1.54):u.cyl((0,a,z),(off,a,z),.005,m.fence,4)
            u.cyl((off,-1.54,z),(off,1.54,z),.005,m.fence,4)
        # Green ball-stop screens at the end walls. The sides are open.
        for i in range(-3,4):
            p=2.67*i
            u.cyl((1.352,p,-.021),(1.352,p,3.062),.044,m.fence,9)
            u.cyl((1.352,p,-.025),(1.352,p,.16),.085,m.fence,9)
        for i in range(30):
            z=.075+i*.102
            u.cyl((1.352,-8.025,z),(1.352,8.025,z),.024 if i in (0,14,29) else .0039,m.fence,5)
        for i in range(-80,81):
            u.cyl((1.352,.1*i,.076),(1.352,.1*i,3.031),.0039,m.fence,4)
def ironwork(s,m):
    b=s.batch('圆井盖 / Drain lid',proto='lid')
    b.cyl((0,0,-.02),(0,0,.002),.395,m.steel,32)
    b.cyl((0,0,.002),(0,0,.004),.344,m.drain,32)
    b.cyl((0,0,.004),(0,0,.006),.327,m.steel,32)
    for r in [.239,.294]:b.torus((0,0,.006),(0,0,1),r,.006,m.drain,30,4)
    for i in range(16):
        v=b.local((0,0,.007),i*2*pi/16)
        v.box((.198,0,.001),(.063,.012,.004),m.drain,pi*.18)
        v.box((.37,0,.000),(.023,.025,.004),m.drain)
        if i%4==0:v.box((.264,0,0),(.019,.044,.003),m.drain)
    for i in range(-2,3):
        for j in range(-2,3):
            if i*i+j*j<6:b.box((i*.05,j*.05,.008),(.028,.012,.004),m.drain,pi*.27)
    b=s.batch('雨箅子 / Storm grate',proto='grate')
    b.box((0,0,.001),(.78,.36,.006),m.steel)
    b.box((0,0,.005),(.72,.302,.004),m.drain)
    for i in range(13):b.box((i*.055-.33,0,.01),(.021,.299,.008),m.steel)
    b.box((0,0,.009),(.735,.025,.009),m.steel)
    # Common tactile guide tile, individual ribs plus base and recessed joints.
    b=s.batch('盲道导向砖 / Ribbed slab',proto='ribbed')
    for i in range(4):
        b.box((.15+i*.3,0,.0015),(.293,.298,.006),m.tactile)
        for j in (-.086,-.029,.029,.086):b.box((.15+i*.3,j,.006),(.246,.022,.008),m.tactile)
def avenue(s,p,ax,m,rng):
    s.group='05  城市地表  •  Public realm/02  '+ax.name+'  •  Markings'
    b=s.batch(ax.name+'   /   主车道')
    for sign in (-1,1):
        for a,z in ax.spans(2.6):
            def edge(i):return sign*ax.edge(i)
            def center(i):return sign*.262
            if ax is SQ and a<110. and z>226.:
                dash(b,ax,a,110.85,center,.106,m.yellow,6.,6.)
                dash(b,ax,224.,z,center,.106,m.yellow,6.,6.)
                dash(b,ax,a,113.11,edge,.135,m.white,5.,5.)
                dash(b,ax,223.,z,edge,.135,m.white,5.,5.)
            else:
                dash(b,ax,a,z,center,.106,m.yellow,6.,6.)
                dash(b,ax,a,z,edge,.135,m.white,5.,5.)
            # Dashes placed relative to actual road sections, no lines through junctions.
            for t in np.arange(a,z-.45,8.85):
                if ax is SQ and 107.<t<216.:continue
                n=ax.counts(t,sign)
                for lane in range(1,n):
                    start=t;end=min(t+(8.85 if min(t-a,z-t)<19 else 3.85),z)
                    line(b,ax,start,end,edge(start)*lane/n,edge(end)*lane/n,.15,m.white)
            for t in np.arange(a+3.1,z-4.,41.3):
                if ax is CH and 21<ax.at(t)[0]<103:continue
                c=ax.at(t,sign*(ax.w(t)-.35),.001)
                if nearer(*c[:2])<490:s.instance('grate',c,ax.angle(t))
            for t in np.arange(a+rng.uniform(5,25),z-7.,rng.uniform(58.,73.)):
                u=ax.at(t,sign*rng.choice([1.7,5.32]),.002)
                if nearer(*u[:2])<670:s.instance('lid',u,rng.uniform(0,pi))
            for t in np.arange(a+2.3,z-4.,rng.uniform(8.,14.)):
                x,y,_=ax.at(t)
                if nearer(x,y)>435:continue
                off=sign*rng.uniform(1.,ax.w(t)-.45)
                if rng.random()>.65:
                    length=rng.uniform(1.,7.)
                    width=rng.uniform(.28,1.62)
                    q=b.local(ax.at(t,off,.0018+rng.random()*.001),ax.angle(t))
                    flat(q,[(0,0),(.01,-width*.77),(length, -width*.71),(length+.06,width*.28),(-.18,width*.32)],0,m.secondary)
                px=(t,off)
                for j in range(rng.randint(3,12)):
                    pp=(px[0]+rng.uniform(.06,.7),px[1]+rng.uniform(-.27,.27))
                    strip(b,ax.at(*px),ax.at(*pp),rng.uniform(.009,.029),.004,m.crack)
                    px=pp
            for t in np.arange(a+.85,z-1.5,1.2):
                pos=ax.at(t,sign*(ax.w(t)+1.87),.146)
                x,y=pos[:2]
                if nearer(x,y)>340 or not sh.contains_xy(p.sidewalk,x,y):continue
                if not sh.contains_xy(p.sidewalk,*ax.at(t+1.22,sign*(ax.w(t+1.22)+1.87))[:2]):continue
                s.instance('ribbed',pos,ax.angle(t))
            # Vertical control-joints and gully behind curb.
            for t in np.arange(a,z-.8,1.1):
                po=ax.at(t,sign*(ax.w(t)+.115),.1525)
                if nearer(*po[:2])<315 and sh.contains_xy(p.sidewalk,po[0],po[1]):
                    b.box(po,(.012,.183,.0025),m.seam,ax.angle(t))
    for t,r in ax.junctions:
        for sign in (-1,1):
            q=t+sign*(r+1.)
            if q<3 or q>ax.L-3 or (ax is ZH and ax.at(q)[1]>219.):continue
            v=b.local(ax.at(q,0,.007),ax.angle(q)+(pi if sign<0 else 0))
            w=ax.w(q)
            for j in np.arange(-w+.7,w-.48,.9):
                v.face([(-2.36,j,0),(2.36,j,0),(2.36,j+.457,0),(-2.36,j+.457,0)],m.white)
            for j in (-1,1):
                # Mirroring a crossing also reverses the polygon winding. Keep
                # both painted strips face up for the object-space normal map.
                flat(v,[(-1.85,j*(w-2.8)),(1.85,j*(w-2.8)),(1.85,j*w),(-1.85,j*w)],-.001,m.cycle)
            stop=q+sign*3.55
            edge=ax.edge(stop)
            # Local +X points away from crossing, +Y is approaching lane.
            v.box((3.55,edge*.5,.002),(.34,edge,.002),m.white)
            n=ax.counts(q+sign*11)
            for j in range(n):
                typ=('SL' if n==2 else 'L') if j==0 else ('SR' if j==n-1 else 'S')
                if ax is CH and q>1750 and q<1825:typ='SL' if j==0 else 'SR'
                k=q+sign*10.5
                v2=b.local(ax.at(k,sign*(j+.5)*ax.edge(k)/n,0),ax.angle(k)+(pi if sign>0 else 0))
                arrow(v2,typ,m.white)
            # Thin curb paint and signal drain boards.
            for j in [-1,1]:
                for off in range(8):
                    v.box((off*.45-1.8,j*(w-.055),.004),(.42,.14,.015),m.yellow if off%2 else m.steel)
def build(s,p):
    m=materials(s)
    rng=random.Random(130805)
    plan_surf(s,p,m);ironwork(s,m)
    for ax in AXES:avenue(s,p,ax,m,rng)
    s.group='05  城市地表  •  Public realm/03  背街小巷  •  Access'
    b=s.batch('次干路标线 / Secondary markings')
    for w,path,width in p.track:
        t=w['tags'];hw=t.get('highway')
        if path.length<14 or width<3.6 or hw in ('service','residential','unclassified') or not MID.intersects(path):continue
        sign=1 if t.get('oneway')=='yes' else -1
        for a,u in zip(path.coords,list(path.coords)[1:]):
            if dist(a,u)<3.:continue
            if sh.contains_xy(p.trunk,*a) and sh.contains_xy(p.trunk,*u):continue
            if sign<0:strip(b,a,u,.132,.004,m.yellow)
            else:
                d=dist(a,u)
                for j in np.arange(.3,d-.8,9.):
                    pt=lambda s:(a[0]+(u[0]-a[0])*s/d,a[1]+(u[1]-a[1])*s/d)
                    strip(b,pt(j),pt(min(d,j+3.8)),.162,.004,m.white)
    s.stats.update(road_segments=len(p.track),paths=len(p.pathways),intersections=len(INTERSECTIONS),pitches=len(p.pitches))
