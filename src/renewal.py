"""Chengfu Road 20 compound.

Model the residential renewal as a work in progress. The public engineering
notice identifies the plot and programme. The phase, crane locations, work
roads, elevations reached and temporary yards are estimates.
"""
from siteplan import *
from types import SimpleNamespace

def frame(v,m,d,wd,dp,n,r,label):
    start=max(0,n-6)
    # External tied scaffolding follows both returns and the ground passage.
    for side in range(4):
        w,l=(wd,dp) if side%2==0 else (dp,wd)
        c=v.local((0,0,0),side*pi/2).local((0,-l*.5-.31,0))
        step=w/max(1,round(w/1.61))
        for j in range(round(w/step)+1):
            x=j*step-w*.5
            c.box((x,-.137,1.555*n+.384),(.054,.065,3.11*n+.93),m.zinc)
            if j%3==0:
                for k in range(start,n,2):
                    if x+step*3>w*.5+.07:continue
                    z=k*3.11
                    c.beam((x,-.193,z+.31),(x+step*3,-.193,z+5.96),.059,.059,m.rail)
                    c.beam((x,-.192,z+5.96),(x+step*3,-.192,z+.31),.059,.059,m.rail)
        for f in range(n):
            for z in (.36,1.872):c.box((0,-.127,f*3.11+z),(w+.08,.071,.077),m.zinc)
            if f%3==0:
                c.box((0,-.204,f*3.11+.482),(w+.18,.094,.29),d.yellow)
                for j in np.arange(-w*.5+.436,w*.5-.144,.789):
                    c.beam((j-.198,-.257,f*3.11+.347),(j,-.257,f*3.11+.617),.153,.06,d.dark)
        if side==2 or side==3:
            c.box((-w*.274,-.247,3.11*(n-1)+.611),(3.81,.095,2.423),d.board)
            c.text(label,(-w*.274,-.314,3.11*(n-1)+.611),1.55,d.ink,width=3.11,depth=.05)
        if side==0:
            # Hoist mast and loading platforms.
            for sign in (-1,1):
                c.box((sign*.632,-1.398,n*1.565),(.126,.152,n*3.17),d.yellow)
                for f in range(n):
                    c.box((sign*1.543,-.786,f*3.11+.377),(1.75,1.816,.176),d.board)
                    for h in (.95,1.5):
                        c.box((sign*1.543,-1.57,f*3.11+h),(1.766,.084,.092),d.yellow)
            for k in np.arange(.21,n*3.11-1.43,1.25):
                c.beam((-.633,-1.4,k),(.633,-1.4,k+1.25),.066,.064,d.yellow)
            for sign in (-1,1):
                h0=3.11*r.randrange(n-1)+.412
                c.box((sign*1.673,-2.421,h0+1.31),(2.15,1.87,2.62),d.red)
                c.box((sign*1.673,-3.392,h0+1.65),(1.81,.049,1.018),d.dark)
                for j in range(7):c.box((sign*1.673+.262*(j-3),-3.433,h0+1.65),(.041,.033,1.016),d.ink)
    for x in np.linspace(-wd*.5+1.,wd*.5-1.,9):
        for y in (-dp*.395,dp*.396):
            z=n*3.11+.213
            v.box((x,y,z+.362),(.571,.746,.742),m.crt)
            for j in range(5):
                v.box((x-.211+.107*j,y-.246,z+.477),(.034,.035,1.92+.53*r.random()),d.rust)
    v.box((0,0,3.11*n+.62),(wd*.254,dp*.26,.907),m.crt)
    v.box((0,0,3.11*n+1.119),(wd*.229,dp*.221,.095),d.dark)

def site(s,p,m):
    def material(n,c,k='weathered',rough=.58,f=.12,e=0.):
        return s.mat('地大西区 · '+n,c,rough,f,e,k)
    d=SimpleNamespace(white=material('活动房白板','#d9d7cb','metal'),
        yellow=material('栏杆黄','#e8b850','paint'),red=material('安全红','#aa3a28','paint'),
        blue=material('蓝钢瓦','#3a6f91','metal'),board=material('标示板','#e0e0d5','paint'),
        ink=material('标示蓝','#315379','paint'),dark=material('黑钢','#322e2a'),
        path=material('碾压路','#b1a296','oldroad'),sand=material('砂石','#967a53','soil'),
        rust=material('钢筋','#714a35','metal'),timber=material('垫木','#9e7f59','wood'),
        green=material('防尘网','#3a724e','plaster'),lift=material('探照灯','#fff4df','light',.42,.12,13.7))
    return d

def yard(s,b,m,d,valid,occupied,r):
    # Keep traffic lanes clear along the pad and beneath the cranes.
    free=valid.difference(union(occupied).buffer(2.08))
    ways=[[(290,-67),(481,-61),(505,-81),(506,-225),(308,-230),(302,-173),(302,-67)],
          [(302,-135),(327,-133),(415,-131),(445,-131),(474,-128),(507,-129)],
          [(367,-224),(372,-119),(371,-63)],[(414,-226),(418,-69)],
          [(303,-177),(505,-174)]]
    paths=union([LineString(x).buffer(3.484,join_style=1,quad_segs=4) for x in ways]).intersection(free)
    paint(b,paths,.023,d.path,side=m.crt,base=-.019)
    for x,y in [(303,-114),(365,-74),(502,-99),(422,-170),(412,-192),(335,-139),(501,-217)]:
        if not free.contains(Point(x,y).buffer(.94)):continue
        v=b.local((x,y,0),.047)
        v.box((0,0,3.86),(.139,.143,7.846),m.rail)
        v.box((0,0,7.85),(1.394,.105,.128),m.zinc)
        for sign in (-1,1):
            v.box((.49*sign,0,7.991),(.703,.411,.448),m.grille)
            v.box((.49*sign,-.213,7.937),(.632,.033,.312),d.lift)
        s.light('临建 • 场地',v.xyz((0,-.282,7.682)),'#ffddaa',624,1.62,'SPOT',v.xyz((0,-6.,0)),1.985)
    clear=free.difference(paths.buffer(1.0))
    reserved=[];cabins=0;stock=0
    for x,y,a,units in [(325,-152,.032,7),(449,-233,.032,7),(467,-113,.032,6),(351,-79,.041,6),(339,-118,.041,6),(496,-146,-pi/2+.031,6),(314,-216,.039,6)]:
        width=units*3.282;depth=6.14
        v=b.local((x,y,0),a)
        test=Polygon([v.xyz((u*width/2,h*depth/2,0))[:2] for u,h in ((-1,-1),(1,-1),(1,1),(-1,1))])
        if not clear.contains(test):continue
        reserved.append(test.buffer(1.33));cabins+=1
        for j in range(units):
            xx=(j+.5-units/2)*3.282
            for k in range(1 if y<-216 else 2):
                z=2.875*k
                v.box((xx,0,z+1.391),(3.254,6.08,2.861),d.white)
                for sign in (-1,1):
                    v.box((xx+sign*1.579,0,z+1.429),(.092,6.139,2.9),d.blue)
                    v.box((xx+.528,sign*3.061,z+1.682),(1.425,.066,1.073),m.grey)
                    v.box((xx+.528,sign*3.103,z+1.682),(.059,.031,1.075),m.ac)
                v.box((xx-.884,-3.063,z+1.134),(.915,.11,2.253),m.door)
                v.box((xx,0,z+2.831),(3.319,6.245,.139),d.blue)
        if y>=-216:
            v.box((0,-3.771,2.806),(width,1.396,.134),d.blue)
            for j in range(units+1):v.box(((j-.5*units)*3.282,-4.39,1.947),(.073,.07,3.9),d.white)
            for k in range(2):v.box((0,-4.407,3.477+.375*k),(width,.068,.059),d.white)
            for j in range(16):v.box((-width*.5+(j+.5)*.249,-3.774,j*.176+.096),(.275,1.191,.188),m.zinc)
    clear=clear.difference(union(reserved))
    # Local grids keep pallets parallel within the same staging area. Dust
    # tarpaulins are triangulated ridges, raised on the loaded materials.
    for i in range(410):
        x,y=r.uniform(302,507),r.uniform(-237,-60)
        w=r.uniform(3.42,10.86);ht=r.uniform(2.11,5.36)
        hit=box(x-w*.57-.25,y-ht*.63-.35,x+w*.57+.25,y+ht*.63+.35)
        if not clear.contains(hit) or any(a.intersects(hit) for a in reserved):continue
        reserved.append(hit);stock+=1
        v=b.local((x,y,0),r.uniform(.009,.068))
        t=r.randrange(5);height=r.uniform(.94,1.936)
        if t in (0,1):
            pts=[];faces=[]
            for row in range(9):
                for c in range(15):
                    dx,dy=c/7-1,row/4-1
                    z=height*min(1,2.69*(1-max(abs(dx),abs(dy))))*(.813+.115*sin(dx*5.31+dy)+r.random()*.126)
                    pts.append((.5*dx*w,.5*dy*ht,z-.023))
                    if row<8 and c<14:
                        q=row*15+c
                        faces.extend([(q,q+1,q+15),(q+1,q+16,q+15)])
            v.mesh(pts,faces,d.green if t==1 or i%3 else d.sand,True)
        elif t==2:
            for q in (-.38,.38):v.box((q*w,0,.108),(.174,ht,.224),d.timber)
            for q in np.arange(-ht*.42,ht*.42,.238):
                v.cyl((-w/2,q,.372),(w/2,q,.372),.126,d.rust,8)
                v.cyl((-w/2+.125,q+.065,.539),(w/2-.056,q+.065,.539),.078,m.rail,6)
        else:
            n=max(1,int(w/1.36));k=round(height/.21)
            for j in range(n):
                xx=(j-(n-1)*.5)*w/n
                for l in range(k):
                    v.box((xx,0,.094+.204*l),(w/n-.104,ht-.291,.183),d.timber if t==4 else m.crt)
                for sign in (-1,1):v.box((xx+.383*sign,0,height*.506),(.062,ht-.212,height),d.dark)
    s.stats['site_cabins']=cabins;s.stats['site_material_bays']=stock
