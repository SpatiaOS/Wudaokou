"""Shuangqing Road skyline and the north-south lattice line near Wangzhuang Road.

The five parcels have independent footprints from the map. The silhouette of
the two primary towers and inset facade bays follows the local reference set.
"""
from siteplan import *
from types import SimpleNamespace
from math import sqrt
def palette(s):
    def m(n,c,k='plain',r=.47,f=.13,e=0):return s.mat('同方 · '+n,c,r,f,e,k)
    return SimpleNamespace(
        zinc=m('铝格栅','#9b9e9d','metal',.37,.62),frit=m('玻璃压线','#475867','metal',.28,.58),
        wh=m('银灰','#b6b7af','metal',.32,.28),concrete=m('混凝土','#8f8e82','cast',.63,.05),
        rail=m('电力角钢','#646767','weathered',.53,.52),black=m('深灰金属','#31363d','weathered',.59,.49),
        wire=m('钢芯线','#404447','metal',.65,.53),ins=m('瓷瓶','#46644f','lacquer',.26,.11),
        warm=m('大厅','#ffe4b3','light',.37,.12,.54),sign=m('字体','#eef0ef','light',.31,.15,2.73),
        red=m('标识红','#ac302a','signal',.32,.43,1.37),blue=m('标识蓝','#2857a2','light',.24,.18,1.32),
        glass=[m('蓝灰镀膜'+str(k),c,'smoke',.098,.53) for k,c in enumerate(('#294866','#253f52','#345578','#22405e'))],
        spandrel=m('背漆玻璃','#1d3141','metal',.166,.51),lift=m('柱帽','#79838a','metal',.45,.22))
def panel(b,x0,x1,z0,z1,y,mat,tint=None):
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],mat,tint)
def tower(s,m,wid,w,d,h,n,tag,face,logo=False):
    q=poly(WAY[wid]['xy']);x,y=q.centroid.coords[0]
    corners=list(q.exterior.coords)
    p,v=min([(u,v) for u,v in zip(corners,corners[1:]) if abs(u[1]-v[1])<3],key=lambda row:row[0][1])
    a=atan2(v[1]-p[1],v[0]-p[0])%pi
    s.skip(wid)
    s.block(corners,.63)
    b=s.batch('清华同方科技广场  /  '+tag).local((x,y,0),a)
    rng=random.Random(wid)
    b.box((0,0,2.819),(w-2.45,d-2.4,5.79),m.frit)
    b.box((0,0,(h+1.2)*.5),(w-.83,d-.83,h-9.7),m.spandrel)
    b.box((0,0,h-2.78),(w,d,5.56),m.frit)
    b.box((0,0,h+.628),(w*.542,d*.584,1.31),m.concrete)
    b.box((-.231*w,d*.281,h+.764),(w*.311,d*.179,1.962),m.lift)
    for j in range(6):
        for k in (-1,1):
            b.cyl(((j-2.5)*w*.072,k*d*.167,h+1.19),((j-2.5)*w*.072,k*d*.167,h+1.65),1.091,m.zinc,12)
            b.cyl(((j-2.5)*w*.072,k*d*.167,h+1.64),((j-2.5)*w*.072,k*d*.167,h+1.681),.831,m.black,14)
    for j in range(4):
        ww=w if not j%2 else d
        dd=d if not j%2 else w
        v=b.local((0,0,0),j*pi/2).local((0,-dd*.5,0))
        # Lobby columns and basalt sill.
        v.box((0,-.154,.108),(ww+1.03,1.98,.244),m.concrete)
        for k in range(10):
            x0=(k/9.-.5)*(ww-1.356)
            v.cyl((x0,.58,.13),(x0,.58,5.39),.394,m.wh,12)
            if k<9:
                px=x0+(ww-1.356)/18
                panel(v,px-(ww-1.356)/18+.113,px+(ww-1.356)/18-.113,.34,5.31,.883,m.glass[1])
                v.box((px,.838,5.099),((ww-1.356)/9-.47,.074,.117),m.warm)
        v.box((0,.14,5.65),(ww+.276,1.061,.812),m.wh)
        e=(h-11.8)/n
        bays=round(ww/1.72);pitch=(ww-.29)/bays
        keyface=logo and j==face
        # Mullions and glass facets. A square window recess interrupts the grid.
        for floor in range(n):
            z=6.096+floor*e
            v.box((0,.111,z+.08),(ww,.34,.144),m.zinc if floor%4==0 else m.frit)
            for k in range(bays):
                dx=(k+.5-bays*.5)*pitch
                inside=keyface and n-8<=floor<n-4 and abs(dx)<pitch*4.02
                y0=-.021 if inside else -.211
                if inside:
                    color=m.glass[2]
                else:color=rng.choice([m.glass[0],m.glass[0],m.glass[1],m.glass[0],m.glass[3]])
                panel(v,dx-.5*pitch+.027,dx+.5*pitch-.027,z+.255,z+e-.136,y0,color,rng.random()*.905)
                panel(v,dx-.5*pitch+.027,dx+.5*pitch-.027,z+.029,z+.251,y0,m.spandrel)
                v.box((dx-.5*pitch,y0+.031,z+e/2),(.056,.106,e),m.zinc if k%5==0 else m.frit)
            if not inside:v.box((0,-.25,z+.19),(ww,.135,.087),m.zinc)
        if keyface:
            z=6.096+(n-6)*e
            for k in (-1,1):
                v.box((k*4.*pitch,-.197,z),(.732,.917,4.165*e),m.wh)
                v.box((0,-.199,z+k*2*e),(8.215*pitch,.953,.625),m.wh)
            v.box((0,-.366,z-(n-8)*e*.5-2.*e),(.273,.457,(n-8)*e),m.wh)
        # Ventilated metal corners run uninterrupted to the roof sign.
        for k in (-1,1):
            v.box((k*(ww*.5-.56),-.27,h*.499+2.82),(1.119,.609,h-5.75),m.lift)
            for ss in range(4):
                v.box((k*(ww*.5-.184-ss*.246),-.621,h*.499+2.82),(.059,.126,h-5.75),m.zinc)
            for zz in np.arange(6.34,h,.579):
                v.box((k*(ww*.5-.56),-.66,zz),(1.261,.14,.061),m.wh)
        for zz in np.arange(h-5.54,h,.326):v.box((0,-.165,zz),(ww,.198,.128),m.zinc)
        for xx in np.arange(-ww*.5,ww*.5,1.182):v.box((xx,-.204,h-2.74),(.042,.137,5.51),m.zinc)
        if logo and j in (face,(face+2)%4):
            word='清华同方' if tag=='A座' else 'THTF'
            v.text(word,(2.,-.451,h-2.764),2.828,m.sign,width=min(ww*.594,19.72),depth=.245)
            lx=-min(ww*.30,9.861)-.371
            v.torus((lx,-.524,h-2.88),(0,1,0),1.434,.346,m.blue,22,5)
            v.box((lx+.248,-.58,h-2.633),(1.217,.39,1.314),m.red)
        for j1 in range(2):
            v.cyl(((j1-.5)*(ww-.68),0,h),((j1-.5)*(ww-.68),0,h+1.31),.069,m.wh,6)
            v.cyl(((j1-.5)*(ww-.68),0,h+1.29),((j1-.5)*(ww-.68),0,h+1.51),.123,m.red,7)
    # Shared mullioned transit atrium at the lower edge.
    if not logo and tag.startswith('D'):
        v=b.local((w*.5+5.98,-.7,0))
        v.box((0,0,5.39),(12.8,38.,10.9),m.glass[0])
        for i in range(20):
            a0=pi*i/20;a1=pi*(i+1)/20
            x=6.15*cos(a0);z=10.73+6.34*sin(a0)
            u=6.15*cos(a1);w0=10.73+6.34*sin(a1)
            v.face([(x,-19,z),(x,19,z),(u,19,w0),(u,-19,w0)],m.glass[1])
            v.beam((x,-19,z),(u,-19,w0),.321,.475,m.zinc)
            v.face([(x,-19,z),(u,-19,w0),(0,-19,10.64)],m.glass[0])
        for k in (-1,1):
            v.box((6.15*k,-19.11,5.371),(.42,.53,10.86),m.wh)
def convention(s,m):
    wid=625700201
    q=WAY[wid]['xy']
    s.skip(wid);s.block(q)
    b=s.batch('同方 · 会展中心').local((139.67,724.6,0),.0271)
    for j in range(5):
        b.cyl((0,0,j*3.76-.038),(0,0,j*3.76+.327),16.89,m.wh,48)
        b.cyl((0,0,j*3.76+.325),(0,0,(j+1)*3.76-.017),16.45,m.glass[0],48)
    b.cyl((0,0,18.69),(0,0,20.12),16.88,m.lift,48)
    for n in range(48):
        a=2*pi*n/48;x=16.454*cos(a);y=16.454*sin(a)
        b.cyl((x,y,.02),(x,y,18.9),.115,m.zinc,6)
    for j in range(13):b.box(((j-6)*1.273,0,20.184),(.125,26.,.194),m.zinc)
    b.box((0,-22,5.36),(11.3,15.,7.71),m.glass[1])
def lattice(s,m):
    s.group='06  街坊与天际线  •  Urban fabric/06  王庄路  •  Utility corridor'
    p=WAY[122347708]['xy']
    b=s.batch('王庄路 · 钢架塔  /  Truss',proto='utility.pylon')
    spans=[(.1,3.94),(3.,3.48),(6.487,2.983),(10.83,2.49),(14.3,2.126),(17.9,1.653),(21.36,1.185),(24.182,.897),(27.521,.846),(32.25,.787),(36.78,.625),(40.519,.504)]
    for d in (-1,1):
        for e in (-1,1):
            b.box((d*3.927,e*3.927,.372),(.984,.985,.826),m.concrete)
            for (z1,r1),(z2,r2) in zip(spans,spans[1:]):
                thick=.119 if z1<19 else .077
                b.beam((d*r1,e*r1,z1),(d*r2,e*r2,z2),thick,thick,m.rail)
        for k in (0,1):
            c=b.local((0,0,0),k*pi*.5)
            for (z1,r1),(z2,r2) in zip(spans,spans[1:]):
                c.beam((-r2,d*r2,z2),(r2,d*r2,z2),.079,.079,m.rail)
                for e in (-1,1):
                    c.beam((e*r1,d*r1,z1),(-e*r2,d*r2,z2),.056,.053,m.rail)
                    if z1<20:
                        c.beam((e*r1,d*r1,z1),(0,d*r1,z1),.066,.066,m.rail)
                        c.beam((e*r1*.46,d*r1,z1),(0,d*(r1+r2)*.5,(z1+z2)*.5),.046,.046,m.rail)
                        c.beam((e*r2*.46,d*r2,z2),(0,d*(r1+r2)*.5,(z1+z2)*.5),.046,.046,m.rail)
    taps=[]
    for d in (-1,1):
        for h,r in [(27.52,5.98),(32.25,6.678),(36.78,5.268),(40.519,5.512)]:
            for e in (-1,1):
                b.beam((0,e*.701,h),(d*r,e*.391,h),.075,.083,m.rail)
                b.beam((0,e*.704,h-2.433),(d*r,e*.391,h),.086,.095,m.rail)
                for j in range(5):
                    t=j/5;f=(j+1)/5
                    b.beam((d*r*t,e*(.701-.31*t),h-2.433*(1-t)),(d*r*f,e*(.701-.31*f),h),.044,.044,m.rail)
                    b.beam((d*r*t,e*(.701-.31*t),h),(d*r*t,e*(.701-.31*t),h-2.433*(1-t)),.044,.044,m.rail)
            b.box((d*r,0,h),(.171,.85,.145),m.black)
            if h<40:
                b.cyl((d*r,0,h),(d*r,0,h-1.8),.038,m.wire,6)
                for i in range(11):
                    b.cyl((d*r,0,h-.144*i-.172),(d*r,0,h-.144*i-.088),.18,m.ins,9,.086)
            taps.append((r*d,0.,h-1.814 if h<40 else h))
    b=s.batch('王庄路 · 架空线  /  Spans')
    prev=None
    for j in range(2,22):
        x,y=p[j];d=p[j+1][0]-p[j-1][0];dy=p[j+1][1]-p[j-1][1]
        a=atan2(dy,d)-pi*.5
        s.instance('utility.pylon',(x,y,.013),a)
        for i in (-1.,1.):
            for k in (-1.,1.):
                u=x+3.92*i*cos(a)-3.92*k*sin(a);v=y+3.92*i*sin(a)+3.92*k*cos(a)
                s.block([(u-.56,v-.56),(u+.56,v-.56),(u+.56,v+.56),(u-.56,v+.56)])
        c=b.local((x,y,.013),a);cur=[c.xyz(q) for q in taps]
        if prev:
            for n,(v,u) in enumerate(zip(prev,cur)):
                length=dist(v,u);last=v
                for l in range(1,26):
                    t=l/25.;q=tuple((1.-t)*i+t*k for i,k in zip(v,u))
                    q=(*q[:2],q[2]-4.*t*(1.-t)*length*(.037 if n%4<3 else .029))
                    b.cyl(last,q,.023 if n%4<3 else .016,m.wire,4)
                    last=q
        prev=cur
def build(s):
    m=palette(s)
    s.group='06  街坊与天际线  •  Urban fabric/05  同方科技广场  •  Tongfang'
    for rec in [(136728288,35.86,41.22,109.,26,'B座',1,True),(136728289,42.33,35.19,109.,26,'A座',0,True),
                (239267084,57.90,43.44,84.2,19,'D座西楼',0,False),(1354626427,14.18,45.14,84.2,19,'D座东楼',0,False)]:
        tower(s,m,*rec)
    convention(s,m);lattice(s,m)
