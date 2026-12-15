"""Wudaokou Jiayuan, the three light towers south of U-Center.

Plan control comes from OSM 300888543–545. North and east façade studies
inform the tiering, open concrete roof frames, bases and window rhythm.
The western elevations and roof plant are reconstructed.
"""
from siteplan import WAY,poly
from math import pi,sin,cos,atan2,dist,sqrt
from types import SimpleNamespace
import random

def palette(s):
    def mat(n,h,k='plaster',r=.69,f=.038,e=0.):return s.mat('五道口嘉园 • '+n,h,r,f,e,k)
    return SimpleNamespace(
        gray=mat('浅灰墙面','#afa99f','stucco'),warm=mat('象牙涂料','#ded7c7'),
        buff=mat('米黄','#d1c7b2'),shadow=mat('凹槽','#6f6b67','concrete'),
        base=mat('底层栗红','#83473e','tile'),step=mat('勒脚','#585858','cast'),
        roof=mat('平屋面','#74746d','roof'),edge=mat('挑板','#c6c1b4','cast'),
        top=mat('白色屋架','#cfc8bb','concrete'),podium=mat('裙房石材','#64605e','stone'),
        frame=mat('窗框','#c9c9c4','metal',.41,.26),steel=mat('深色金属','#504d48','metal',.44,.41),
        post=mat('雨水管','#9f9d93','weathered',.42,.37),blue=mat('自行车棚','#418298','paint'),
        pale=mat('棚顶耐力板','#86aeb7','lacquer',.41,.18),glow=mat('楼道灯','#ffe3ab','light',.4,.1,1.96),
        glass=[mat('玻璃 '+str(i),h,'glass',.143,.28) for i,h in enumerate(('#3d464c','#475668','#5b6569','#3b464a','#4c585d'))])

def pane(v,m,r,x,y,z,w,h,stiles=2,bar=True):
    # One opening, single set of blinds across the whole sash.
    v.box((x,y-.038,z),(w+.091,.092,h+.102),m.frame)
    v.face([(x-w/2,y-.09,z-h/2),(x+w/2,y-.09,z-h/2),(x+w/2,y-.09,z+h/2),(x-w/2,y-.09,z+h/2)],r.choice(m.glass),r.random())
    for i in range(1,stiles):v.box((x-w/2+i*w/stiles,y-.103,z),(.054,.037,h),m.frame)
    if bar:v.box((x,y-.105,z+.225*h),(w,.03,.045),m.frame)
    v.box((x,y-.087,z-h*.5-.091),(w+.234,.252,.079),m.edge)

def crown(v,m,x,y,w,z,depth=4.16):
    for y0 in (y,y+depth):
        v.box((x,y0,z+2.86),(w+.33,.47,.566),m.top)
        v.box((x,y0,z+.375),(w+.23,.32,.75),m.gray)
        for i in (-1,0,1):
            xx=x+w*.5*i
            v.box((xx,y0,z+1.45),(.394,.467,2.93),m.top)
            if y0==y:v.box((xx,y+depth*.5,z+2.846),(.394,depth,.54),m.top)

def plant(s,v,m,h):
    v.box((0,0,h+1.75),(6.3,9.8,3.52),m.gray)
    v.box((0,0,h+3.537),(6.56,10.21,.264),m.edge)
    for sign in (-1,1):
        v.box((sign*3.18,.29,h+2.21),(.143,4.27,.791),m.steel)
        for k in range(5):v.box((sign*3.27,.29,h+1.91+k*.144),(.142,4.29,.045),m.post)
        for j in (-1,0,1):s.instance('roof_vent',v.xyz((sign*4.99,j*2.21,h+.065)),v.a)
        v.box((sign*5.824,0,h+.317),(.418,6.56,.348),m.post)
        v.cyl((sign*2.95,sign*4.891,h+3.597),(sign*2.95,sign*4.891,h+7.921),.041,m.steel,6)

def tower(s,m,wid,n):
    q=poly(WAY[wid]['xy']);pts=list(q.exterior.coords)
    x,y=q.centroid.coords[0];angle=atan2(pts[1][1]-pts[0][1],pts[1][0]-pts[0][0])
    w=dist(*pts[:2]);d=dist(*pts[1:3]);s.skip(wid);s.block(pts,.35)
    b=s.batch(WAY[wid]['tags']['name']+'  /  '+str(wid)).local((x,y,0),angle)
    tier=2.957;h=n*tier+.42;r=random.Random(wid)
    # A recessed cross-shaped core with four paired bays on the daylight walls.
    b.box((0,0,h*.5-.075),(w-6.24,d-6.24,h+.15),m.shadow)
    b.box((0,0,h+.005),(w-6.24,d-6.24,.121),m.roof)
    for side in range(4):
        width,depth=(w,d) if side%2==0 else (d,w)
        v=b.local((0,0,0),side*pi*.5).local((0,-depth*.5,0))
        span=width*.5-1.91
        for sign in (-1,1):
            x0=sign*(.98+span*.5)
            f=v.local((x0,0,0))
            f.box((0,2.77,h*.5-.025),(span,4.64,h+.093),m.gray)
            f.box((0,2.76,4.45),(span+.025,4.684,9.108),m.base)
            f.box((0,2.71,h+.094),(span,4.71,.076),m.roof)
            f.box((0,.426,h+.365),(span+.079,.342,.672),m.edge)
            crown(v,m,x0-sign*span*.052,.415,.741*span,h+.139,3.57)
            xp=-sign*.207*span
            f.box((xp,.327,h*.5+.04),(span*.249,.958,h+.244),m.warm)
            # The alternating returns are recessed on the north/south elevations.
            ax=.176*sign*span
            f.box((ax,.37,h*.5),(1.972,.39,h),m.shadow)
            for k in range(n):
                z=.21+tier*k
                pane(f,m,r,xp,-.155,z+1.589,span*.228,1.986,3,k%5!=0)
                pane(f,m,r,-sign*.411*span,.45,z+1.57,1.159,1.39,2,False)
                if side%2 or sign>0:
                    front=-.279 if side%2 else .151
                    f.box((sign*.327*span,(front+.463)*.5,z+1.46),(2.24,.463-front,tier+.01),m.buff)
                    pane(f,m,r,sign*.327*span,front,z+1.644,1.92,1.901,3)
                    f.box((sign*.327*span,front-.057,z+.464),(2.54,.45,.117),m.edge)
                else:
                    if k%4==1:pane(f,m,r,sign*.328*span,.45,z+1.67,.946,1.312,2,False)
                f.box((ax,.162,z+.672),(1.474,.815,.105),m.edge)
                if r.random()<.72:s.instance('cond',f.xyz((ax,.151,z+1.046)),v.a)
                if k%3==0:
                    f.box((0,.4,z+.028),(span+.029,.253,.089),m.edge)
            f.cyl((sign*.076*span,.146,.15),(sign*.076*span,.146,h),.073,m.post,7)
            # Align the corner returns without making a paper-thin roof edge.
            f.box((sign*(span*.5-.066),2.79,h+.394),(.217,4.84,.629),m.top)
        for k in range(n):
            if k==0:
                v.box((0,2.96,1.676),(1.958,.43,3.352),m.steel)
                pane(v,m,r,0,2.73,1.813,1.644,1.91,2)
                v.box((0,1.661,3.41),(2.972,3.29,.209),m.podium)
                v.box((0,.617,3.271),(1.971,.084,.052),m.glow)
            else:pane(v,m,r,0,3.12,k*tier+1.82,1.325,1.542,2,False)
        v.box((0,1.671,h+.362),(3.54,3.557,.63),m.shadow)
    plant(s,b,m,h)

def slab(s,m):
    wid=300888545;q=poly(WAY[wid]['xy']);pts=list(q.exterior.coords)
    x,y=q.centroid.coords[0];a=atan2(pts[1][1]-pts[0][1],pts[1][0]-pts[0][0])
    s.skip(wid);s.block(pts,.9)
    b=s.batch('五道口嘉园3号楼  /  '+str(wid)).local((x,y,0),a)
    w,d=dist(*pts[:2]),dist(*pts[1:3])
    tier=3.03;h=18*tier+.66;r=random.Random(wid)
    b.box((0,0,h*.5-.13),(w-8.44,d-.18,h+.26),m.gray)
    b.box((0,0,h+.054),(w-8.47,d-.19,.11),m.roof)
    for side in (-1,1):
        v=b.local((0,0,0),side*pi*.5).local((0,-w*.5,0))
        v.box((0,6.92,3.752),(d,13.793,7.62),m.podium)
        v.box((0,6.927,7.62),(d+.3,13.8,.29),m.step)
        for j in range(24):
            cx=(j-11.5)*d/24.
            pane(v,m,r,cx,.025,5.11,3.186,1.921,4,False)
            pane(v,m,r,cx,.025,1.844,3.216,2.842,4,False)
            if j%6==3:v.box((cx,-.718,3.47),(5.66,1.571,.177),m.steel)
        for j in range(4):
            cx=(j-1.5)*d/4.036
            ww=d/4.033*.702
            u=v.local((cx,.129,0))
            u.box((0,2.428,(h+7.49)*.5),(ww,4.85,h-7.49),m.gray)
            u.box((0,2.426,h+.037),(ww+.043,4.87,.117),m.roof)
            u.box((0,.22,(h+7.49)*.5),(5.726,.846,h-7.46),m.shadow)
            crown(u,m,0,.15,ww-.434,h+.057,4.021)
            for k in range(16):
                z=7.83+(h-7.83)/16*k
                pane(u,m,r,0,-.204,z+1.637,4.395,2.271,5)
                for side2 in (-1,1):
                    for step in range(2):
                        pane(u,m,r,side2*(4.572+step*3.036),0,z+1.65,1.443 if not step else 1.175,1.453,2,False)
                    if k%3==1:u.box((side2*ww*.327,-.027,z+.161),(ww*.34,.196,.092),m.edge)
                    if r.random()<.537:s.instance('cond',u.xyz((side2*2.505,-.225,z+1.206)),u.a)
                if j!=3:
                    for l in range(2):pane(u,m,r,ww*.5+2.15+3.8*l,4.093,z+1.757,2.007,1.862,3)
            if j!=3:u.box((.5*d/4.036,4.183,h+1.149),(d/4.036-ww+.27,.391,.584),m.top)
        v.box((0,4.337,h+.521),(d,.469,.887),m.top)
        t=b.local((0,0,0),0 if side==1 else pi).local((0,-d*.5+.09,0))
        for k in range(18):
            for l in range(3):pane(t,m,r,(l-1)*4.52,0,k*tier+1.96,1.467,1.589,2,False)
        plant(s,b.local((0,side*d*.267,0)),m,h)

def bike_roof(s,m):
    # Eastern access from Zhanchunyuan West, visible alongside the first tower.
    v=s.batch('五道口嘉园 • 停车棚').local((257.19,-347.6,0),pi/2+.031)
    for k in range(8):
        x=(k-3.5)*2.86
        for y in (-3.066,3.066):v.box((x,y,1.241),(.11,.11,2.538),m.steel)
        for i in range(11):
            a=pi*i/11;b=pi*(i+1)/11
            u=(x,3.23*cos(a),2.487+.943*sin(a));w=(x,3.23*cos(b),2.487+.943*sin(b))
            if k<7:v.face([u,(x+2.86,*u[1:]),(x+2.86,*w[1:]),w],m.pale)
            v.beam(u,w,.082,.073,m.edge)
        if k<7:v.box((x+1.43,-3.079,1.483),(2.858,.094,1.994),m.blue)
    s.block([v.xyz((x,y,0))[:2] for x,y in ((-10.4,-3.45),(10.4,-3.45),(10.4,3.45),(-10.4,3.45))])

def build(s):
    m=palette(s)
    tower(s,m,300888543,27)
    tower(s,m,300888544,28)
    slab(s,m);bike_roof(s,m)
    s.stats['storeys']=[27,28,18]
