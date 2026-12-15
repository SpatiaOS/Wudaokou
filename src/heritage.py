"""Original Chinghuayuan, 1910. The three surviving bays and park after 2023.

build(s) adds editable solids using the shared World API in metres. Local +X
is along the platform towards Zhangjiakou, local +Y leads into the courtyard.
The track datum is PAV, the platform datum is PAD. All lettering and displays
are relief geometry. No survey photo, camera or file I/O enters the model.
"""
from math import sin,cos,pi,sqrt,asin,atan2,ceil,dist
from types import SimpleNamespace
import random
import numpy as np
import mapbox_earcut as ear
import shapely as sh
from shapely.geometry import Polygon, LineString, box, Point
from shapely import affinity
from siteplan import WAY, paint, parts

CX,CY=-460.0325,-197.7645
ROT=atan2(13.180,-6.508)
PAV=.129
PAD=PAV+.450
FRONT=-5.315
BACK=5.315
R=1.527
SPRING=2.549
ARCH_X=(-.103,4.465)


def _world(x,y,z=0):
    return CX+cos(ROT)*x-sin(ROT)*y,CY+sin(ROT)*x+cos(ROT)*y,z


def _local(poly):
    return affinity.rotate(affinity.translate(poly,-CX,-CY),-ROT,origin=(0,0),use_radians=True)


def _batch(s,name,z=PAD):
    return s.batch(name).local((CX,CY,z),ROT)


def _reserve(s,q):
    """Reserve only designed ground. Preserve existing building plots and paths."""
    for a in parts(q):
        s.block([_world(x,y)[:2] for x,y in a.exterior.coords[:-1]])


def _palette(s):
    def m(n,c,k='plain',r=.67,f=.0,e=0.):return s.mat('清華園  /  '+n,c,r,f,e,k)
    return SimpleNamespace(
        grey=[m('老青砖 '+str(i+1),c,'plaster',.79) for i,c in enumerate(
              ['#837c75','#8c847f','#948b82','#9c948b','#7b736d','#908276','#b3aca3'])],
        lime=m('白灰勾缝','#cfc7b8','plaster',.78),
        dark=m('灰砖背立面','#746d66','brick',.78),
        core=m('旧灰浆','#8e847b','plaster',.81),
        white=m('木架白灰面','#e7ddd0','plaster',.76),
        stone=m('条石台基','#c4b4a4','cast',.79),
        lintel=m('题额石材','#d6c29e','plaster',.72),
        letter=m('金石字口','#94775b','weathered',.72),
        course=m('青砖线脚','#8f7767','weathered',.71),
        timber=m('山墙木构','#47362e','weathered',.58),
        panel=m('红棕木扇','#692f20','paint',.49),
        slat=m('木百叶','#81351f','weathered',.53),
        iron=m('铁皮瓦','#a14f46','weathered',.48,.31),
        flashing=m('深红包边','#74362c','metal',.44,.31),
        black=m('铁艺','#3c3834','weathered',.45,.53),
        copper=m('铜浮雕','#9b6742','weathered',.46,.49),
        patina=m('青铜暗部','#614535','weathered',.51,.38),
        brass=m('黄铜','#c9a872','metal',.36,.66),
        rail=m('钢轨顶面','#8f8374','metal',.33,.71),
        rust=m('锈轨','#93563b','weathered',.62,.46),
        ties=m('木枕','#58483b','weathered',.74),
        ballast=m('道砟','#867e73','cast',.77),
        glass=m('展柜玻璃','#83918e','clear',.09),
        warm=m('玻璃吊灯','#ffdfaf','light',.29,.05,4.83),
        red=m('红漆标识','#ab1d23','paint',.38,.18),
        paper=m('绢纸','#f2e2c4','plain',.78),
        cream=m('暖白字','#f9eed6','paint',.48),
        yellow=m('盲道砖','#ccad7a','stone',.82),
        slab=m('月台花岗岩','#c4bdb0','stone',.77),
        mortar=m('拼缝','#8c8274','concrete',.8),
        paving=m('砖院','#968d80','cobble',.83),
        path=m('横铺花岗岩','#c3b9a7','yard',.7),
        ochre=m('赭红透水地面','#b88364','plaster',.77),
        grass=m('草坪','#738346','grass',.82),
        soil=m('花境土壤','#65513c','soil',.83),
        hedge=m('冬青','#4d672d','shrub',.77),
        green=m('地被','#799240','leaf',.78),
        amber=m('黄花','#d48431','leaf',.64),
        ivory=m('白花','#e7ddbc','plain',.74))


def _extrude(b,profile,y0,y1,m):
    """Solid x-z profile. Conforming triangles retain arched reveals and holes."""
    if not profile.is_valid:profile=sh.make_valid(profile)
    if profile.geom_type!='Polygon':
        if hasattr(profile,'geoms'):
            for p in profile.geoms:_extrude(b,p,y0,y1,m)
        return
    if profile.area<.000012:return
    p=sh.orient_polygons(profile)
    coords=[];ends=[];sides=[]
    for ring in [p.exterior,*p.interiors]:
        start=len(coords)
        coords.extend(list(ring.coords)[:-1])
        end=len(coords)
        ends.append(end)
        for i in range(start,end):sides.append((i,i+1 if i+1<end else start))
    cap=ear.triangulate_float64(np.array(coords,'f8'),np.array(ends,'u4')).reshape(-1,3).tolist()
    n=len(coords)
    faces=cap+[(k+n,j+n,i+n) for i,j,k in cap]+[(i,i+n,j+n,j) for i,j in sides]
    b.mesh([(x,y,z) for y in (y0,y1) for x,z in coords],faces,m)


def _arc(x,z,r,phi=pi/2,n=36):
    return [(x+r*sin(t),z+r*cos(t)) for t in (-phi+2*phi*i/n for i in range(n+1))]


def _hole(x,z,r,bottom=-.1,phi=pi/2,n=36):
    w=r*sin(phi)
    return Polygon([(x-w,bottom),(x+w,bottom)]+_arc(x,z,r,phi,n)[::-1])


def _band(b,x,z,r,a,start,end,y0,y1,m):
    def point(R,t):return x+R*sin(t),z+R*cos(t)
    A=point(r,start);B=point(r,end);C=point(a,end);D=point(a,start)
    b.mesh([(u,y,v) for y in (y0,y1) for u,v in (A,B,C,D)],
           [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)


def _ring(b,m,rng,x,z,r,outer,n=57,phi=pi/2):
    for j in range(n):
        a=-phi+2*phi*j/n
        c=a+2*phi/n
        d=.003/r
        tone=rng.choice(m.grey[:6])
        _band(b,x,z,r-.004,outer,a+d,c-d,-.025-rng.uniform(.003,.012),.009,tone)
        if phi==pi/2:
            for v in range(2):
                _band(b,x,z,r-.006,r+.017,a+d,c-d,.007+v*.216,.22+v*.216,rng.choice(m.grey[:6]))


def _bond(b,m,rng,p,joint=.006,h=.083,w=.266,fresh=False,depth=.018):
    """Running bond with cut bricks around the masonry openings."""
    x0,z0,x1,z1=p.bounds
    sh.prepare(p)
    for j in range(ceil((z1-z0)/h)):
        z=z0+j*h+joint*.5
        dz=min(h-joint,z1-z)
        if dz<.013:continue
        x=x0-.5*w*(j%2)
        while x<x1-.016:
            a=max(x0,x+joint*.5);bnd=min(x1,x+w-joint*.5)
            x+=w
            if bnd-a<.009:continue
            cut=box(a,z,bnd,z+dz)
            if not p.intersects(cut):continue
            shade=rng.choices(m.grey,[12,16,12,8,8,7,1] if not fresh else [20,28,14,5,4,3,0])[0]
            d=depth*rng.uniform(.83,1.22)
            if p.contains(cut):
                b.box(((a+bnd)*.5,-d*.5+.0008,z+dz*.5),(bnd-a,d+.0016,dz),shade)
            else:_extrude(b,p.intersection(cut),-d,.002,shade)


def _frame(b,x,y,z,w,h,t,d,m):
    for u in (-1,1):
        b.box((x+u*(w-t)*.5,y,z),(t,d,h),m)
        b.box((x,y,z+u*(h-t)*.5),(w-2*t,d,t),m)


def _sash(b,m,x,z,w,h,y=.064,cols=3,rows=4):
    """Opening with a real clear pane and muntins on both sides."""
    _frame(b,x,y,z,w,h,.075,.112,m.panel)
    b.face([(x+u*w*.493,y,z+v*h*.494) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],m.glass)
    for j in range(1,cols):
        b.box((x+w*(j/cols-.5),y,z),(.028,.067,h-.11),m.panel)
    for j in range(1,rows):
        b.box((x,y,z+h*(j/rows-.5)),(w-.11,.086,.031 if j!=rows/2 else .093),m.panel)
    b.box((x,y-.071,z-h*.5-.075),(w+.294,.313,.151),m.stone)


def _door(b,m,x,w=1.29,h=2.55,y=.04):
    for j in (-1,1):
        b.box((x+j*(w-.075)*.5,y,h*.5),(.075,.198,h),m.panel)
    b.box((x,y,h-.054),(w-.126,.198,.108),m.panel)
    b.box((x,y,.028),(w,.21,.056),m.stone)
    for j in (-1,1):
        arm=b.local((x+j*(w-.14)*.5,y-.016,.04),-j*(pi*.5-.152))
        u=-j*w*.227
        arm.box((u,0,(h-.17)*.5),(w*.449,.052,h-.17),m.panel)
        for v,ht in [(.505,.73),(1.596,1.25)]:
            arm.box((u,-.035,v),(w*.321,.023,ht),m.slat)
            _frame(arm,u,-.048,v,w*.36,ht+.04,.037,.025,m.panel)
        arm.cyl((u*1.73,-.08,.92),(u*1.73,-.08,1.18),.016,m.brass,8)
        for v in (.925,1.175):arm.cyl((u*1.73,-.035,v),(u*1.73,-.08,v),.017,m.brass,8)


def _facade(s,m,rng):
    b=_batch(s,'01  圆券、雉堞与詹天佑站名匾').local((0,FRONT,0))
    # Three surviving bays. The northernmost is the former central arch.
    shape=box(-7.35,0,7.35,5.65).union(box(1.431,5.63,7.35,7.775))
    for x in ARCH_X:
        shape=shape.difference(_hole(x,SPRING,R,n=57))
        _ring(b,m,rng,x,SPRING,R,R+.326)
    wx=-5.039
    shape=shape.difference(_hole(wx,2.084,1.69,1.46,.404,19))
    _extrude(b,shape,.0,.438,m.core)
    _ring(b,m,rng,wx,2.084,1.69,1.956,19,.404)
    veneer=shape.intersection(box(-7.36,.396,7.36,8.44))
    for x in ARCH_X:veneer=veneer.difference(_hole(x,SPRING,R+.326,SPRING-.003,n=57))
    veneer=veneer.difference(_hole(wx,2.084,1.956,3.655,.404,19))
    piers=[(-6.919,.85),(-2.704,.824),(1.895,.915),(6.888,.912)]
    for x,w in piers:
        veneer=veneer.difference(box(x-w*.49,0,x+w*.49,8.5))
    _bond(b,m,rng,veneer)
    for x in ARCH_X:
        for sign in (-1,1):
            for j in range(31):
                for i in range(2):
                    b.box((x+sign*(R+.006),.109+i*.216,(j+.5)*SPRING/31),
                          (.022,.209,SPRING/31-.005),rng.choice(m.grey[:6]))
    # Raised stone base and angle pilasters. Their setbacks carry through each drip course.
    for u,v in [(-7.35,ARCH_X[0]-R),(ARCH_X[0]+R,ARCH_X[1]-R),(ARCH_X[1]+R,7.35)]:
        n=ceil((v-u)/1.37)
        for j in range(n):
            b.box((u+(j+.5)*(v-u)/n,-.007,.211),((v-u)/n-.005,.516,.423),m.stone)
        b.box(((u+v)*.5,-.054,.416),(v-u,.292,.048),m.stone)
    for x,w in piers:
        top=5.65 if x<0 else 7.777
        b.box((x,-.07,top*.5),(w,.143,top),m.core)
        _bond(b.local((x,-.142,0)),m,rng,box(-w*.5,.44,w*.5,top))
        b.box((x,-.119,.217),(w+.086,.368,.438),m.stone)
        for j in range(4):
            b.box((x,-.108,.432+.022*j),(w+.11-j*.019,.368-.021*j,.024),m.stone)
    for a,c,h in [(-7.35,7.35,5.688),(1.431,7.35,7.79)]:
        for e,(z,t,j) in enumerate([(-.548,.066,.083),(-.424,.135,.118),(-.292,.068,.148),(-.095,.082,.133),(.001,.117,.179)]):
            if h>7 and e<3:continue
            b.box(((a+c)*.5,.145,h+z),(c-a+.075,.345+2*j,t),m.course if e!=1 else m.grey[5])
            for x,w in piers:
                if a<x<c:b.box((x,-.092,h+z-.003),(w+.043+e*.011,.152+j*1.42,t+.014),m.course)
        # Crenellations stand proud of the roof on a stone coping.
        high=h>7
        count=9 if high else 14
        stop=c if high else 1.37
        for j in range(count):
            x=a+.208+j*(stop-a-.416)/(count-1)
            z=h+.061
            for k in range(5):
                b.box((x,.151,z+.082*(k+.5)),(.33,.503,.079),rng.choice(m.grey[:6]))
            b.box((x,.148,z+.451),(.413,.574,.087),m.course)
            b.box((x,.147,z+.518),(.392,.562,.051),m.stone)
    b.box((wx,.078,1.394),(1.813,.592,.197),m.stone)
    b.box((wx,.108,2.536),(1.334,.086,2.195),m.timber)
    b.box((wx,.071,3.686),(1.191,.053,.175),m.panel)
    for sign in (-1,1):
        x=wx+sign*.33
        _frame(b,x,.031,2.56,.657,2.165,.053,.121,m.panel)
        for j in range(33):
            z=1.563+j*.062
            b.beam((x-.273,-.013,z),(x+.273,-.013,z),.059,.044,m.slat)
    # Stone plaque, double recessed border. The Chinese is read right-to-left.
    x=4.36
    b.box((x,-.06,6.727),(3.544,.143,1.453),m.lintel)
    for j,(width,ht,t) in enumerate([(3.582,1.5,.068),(3.436,1.35,.055),(3.259,1.18,.022)]):
        _frame(b,x,-.146-.024*(2-j),6.727,width,ht,t,.056,m.lintel if j!=2 else m.course)
    for i,a in enumerate('站車園華清'):
        b.text(a,(x+(i-2)*.563,-.154,6.911),.418,m.letter,width=.354,bold=False,depth=.019)
    b.text('CHINGHUAYUAN',(x,-.156,6.421),.249,m.letter,width=2.577,bold=True,depth=.018)
    for x in (2.043,6.848):
        b.beam((x,.437,7.541),(x,3.512,6.231),.102,.103,m.flashing)
        b.box((x,.453,7.531),(.213,.049,.229),m.flashing)
        for dx in (-.066,.066):
            b.cyl((x+dx,.478,7.538),(x+dx,.488,7.538),.021,m.black,8)
    # Surviving fragments of the torn northern return are visible behind the pier.
    for j in range(54):
        h=.55+j*.083
        for k in range(rng.randint(0,3)):
            b.box((7.34+rng.uniform(.003,.044),.087+k*.135,h),
                  (.163,.128,.078),rng.choice(m.grey[:6]),rng.uniform(-.055,.055))


def _sheet(b,m,w,dep,eaves,peak,pitch=.104):
    """Ribbed, folded metal. Actual ridges, closures and eaves in section."""
    rise=peak-eaves
    n=ceil(w/pitch)
    for d in (-1,1):
        pts=[];faces=[]
        for i in range(n*4+1):
            u=(i/(n*4)-.5)*w
            a=.0135*sin(i*pi*.5)
            pts.extend([(u,0,peak+a),(u,d*dep,eaves+a)])
            if i:
                p=i*2
                f=(p-2,p,p+1,p-1)
                faces.append(f if d==1 else f[::-1])
        b.mesh(pts,faces,m.iron,smooth=True)
        b.beam((0,0,peak-.056),(0,d*dep,eaves-.056),w-.043,.066,m.flashing)
        for sign in (-1,1):
            u=sign*(w*.5-.022)
            b.beam((u,0,peak-.069),(u,d*dep,eaves-.069),.071,.203,m.flashing)
            b.beam((u,0,peak+.024),(u,d*dep,eaves+.024),.081,.038,m.iron)
        b.box((0,d*dep,eaves-.057),(w,.066,.17),m.flashing)
    b.box((0,0,peak+.028),(w+.049,.217,.083),m.iron)
    b.cyl((-w*.5-.033,0,peak+.074),(w*.5+.033,0,peak+.074),.051,m.flashing,10)


def _roof(s,m,rng):
    b=_batch(s,'02  红铁皮瓦、屋脊通风口与木桁架')
    peak=7.137
    eave=4.971
    for x in [-7.279,-4.657,-2.731,-.241,2.075,4.582,7.279]:
        end=abs(x)>7
        a=b.local((x,.218,0),pi/2 if x>0 else -pi/2)
        if end:
            q=Polygon([(-5.102,4.961),(5.102,4.961),(0,7.069)])
            _extrude(a,q,.059,.165,m.white)
        a.box((0,-.013,4.904),(10.34,.196,.227),m.timber)
        a.box((0,-.027,5.939),(.188,.176,2.089),m.timber)
        for d in (-1,1):
            a.beam((0,-.014,6.946),(d*5.218,-.014,4.932),.147,.209,m.timber)
            a.beam((0,-.015,5.091),(d*2.639,-.015,5.946),.13,.137,m.timber)
            if end:
                for k in range(3):
                    x0=d*(1.398+1.268*k)
                    a.box((x0,-.01,5.092),(.034,.079,max(.11,3.63-.828*abs(x0))),m.timber)
                    a.cyl((x0,-.125,4.94),(x0,-.097,4.94),.023,m.black,7)
                for z in [5.121,6.791]:
                    a.box((0,-.138,z),(.154,.053,.326),m.black)
                    for i in (-1,1):a.cyl((0,-.165,z+i*.105),(0,-.184,z+i*.105),.024,m.rail,8)
    for d in (-1,1):
        for k in range(7):
            y=.332+k*.78
            b.box((0,.218+d*y,peak-.231-(peak-eave)*y/5.326),(15.36,.132,.165),m.timber)
    _sheet(b.local((0,.218,0)),m,15.617,5.326,eave,peak)
    for x in (-5.529,-.327,5.611):
        b.box((x,.381,peak+.072),(.529,.737,.547),m.stone)
        b.box((x,.381,peak+.335),(.622,.812,.084),m.lintel)
        for d in (-1,1):
            a=b.local((x,.381+d*.167,peak+.359),pi/2)
            _extrude(a,_hole(0,.168,.147,0,n=14),-.242,.242,m.grey[2])
            for k in (-1,1):
                _extrude(a,_hole(0,.153,.104,.033,n=14),k*.249-.006,k*.249+.006,m.black)
    for d in (-1,1):
        x=d*6.784
        b.cyl((x,5.666,4.791),(x,5.416,4.395),.064,m.flashing)
        b.cyl((x,5.416,4.395),(x,5.416,.318),.064,m.flashing)
        b.cyl((x,5.416,.318),(x,5.567,.144),.064,m.flashing)
        for z in (.48,1.81,3.55,4.367):
            b.cyl((x,5.416,z),(x,5.416,z+.063),.075,m.black)
    b.cyl((-7.687,5.548,4.819),(7.687,5.548,4.819),.087,m.flashing,12)


def _shell(s,m,rng):
    b=_batch(s,'03  山墙、候车廊和后门')
    # End walls, recent rebuilt north gable and the opposite surviving wall.
    for d in (-1,1):
        a=b.local((7.348*d,.218,0),d*pi/2)
        end=box(-5.097,0,5.097,4.873)
        if d==1:
            _extrude(a,end,0,.337,m.lime)
            _bond(a,m,rng,box(-5.097,.375,5.097,4.828),fresh=True,w=.273,h=.085,depth=.009)
        else:
            _extrude(a,end,0,.337,m.dark)
        a.box((0,-.016,.181),(10.16,.131,.367),m.stone)
        a.box((0,.362,2.384),(10.186,.077,4.71),m.white)
    # The back door allows a continuous view from the railway into the court.
    a=b.local((0,BACK,0),pi)
    rear=box(-7.307,0,7.307,4.874)
    for x in (-3.825,-.405,2.264):
        if x< -3:rear=rear.difference(box(x-.743,-.15,x+.743,2.718))
        else:
            rear=rear.difference(box(x-.669,1.063,x+.669,2.92))
            _sash(a,m,x,1.992,1.338,1.858,.135)
    _extrude(a,rear,0,.289,m.dark)
    _extrude(a,rear,.29,.313,m.white)
    _door(a,m,-3.825,1.486,2.718,.149)
    # The left waiting room, the ticket window and the rear exhibition space.
    a=b.local((-2.56,-2.081,0),pi/2)
    q=box(-2.819,0,2.981,4.445).difference(box(-.819,-.04,.475,2.513))
    _extrude(a,q,0,.223,m.white)
    _door(a,m,-.172,1.294,2.513,.105)
    def counter(a,x):
        _sash(a,m,x,1.765,2.414,1.546,.141,4,3)
        a.box((x,-.097,.939),(2.844,.566,.109),m.timber)
        a.box((x,-.123,2.617),(2.774,.389,.109),m.panel)
        a.box((x,-.026,3.07),(1.231,.065,.364),m.timber)
        a.text('售  票  处',(x,-.076,3.079),.169,m.brass,width=.885,bold=False,depth=.014)
    a=b.local((0,.908,0))
    wall=box(-7.01,0,7.01,4.471).difference(box(4.757,-.03,6.361,2.924))
    wall=wall.difference(box(.36,.989,2.774,2.539)).difference(box(-5.046,-.09,-3.711,2.642))
    _extrude(a,wall,0,.231,m.white)
    counter(a,1.567)
    _door(a,m,5.559,1.604,2.913,.122)
    _door(a,m,-4.378,1.335,2.642,.122)
    b.box((0,.067,4.492),(14.133,10.137,.097),m.white)
    b.box((0,0,-.062),(14.697,10.621,.115),m.mortar)
    b.box((0,0,.009),(14.552,10.607,.025),m.paving)
    for x in (-.1,4.464):
        b.box((x,FRONT+.134,.032),(2*R,.616,.067),m.stone)
    # Suspended opal luminaires and ceiling tracks are present even in daylight.
    for x,y in [(-.722,-1.275),(3.774,-1.275),(-4.917,-2.826),(-2.967,3.195),(3.937,3.207)]:
        a=b.local((x,y,3.643))
        a.cyl((0,0,.041),(0,0,.811),.011,m.black,7)
        a.cyl((0,0,.811),(0,0,.765),.096,m.black,10)
        a.cyl((0,0,.116),(0,0,.04),.031,m.timber,12,.214)
        a.cyl((0,0,.033),(0,0,-.032),.067,m.warm,12,.059)
        s.light('旧站站厅乳白吊灯',a.xyz((0,0,-.07)),'#ffdda2',57.,.242)
    for x in (-1.927,3.272,6.322):
        b.box((x,-1.989,4.417),(.04,4.618,.048),m.white)
        for i in range(5):
            y=-3.808+.867*i
            b.cyl((x,y,4.418),(x+.043,y,4.281),.055,m.white)
            b.cyl((x+.043,y,4.273),(x+.048,y,4.26),.045,m.warm)


def _wings(s,m,rng):
    b=_batch(s,'04  南北厢房与西墙遗存')
    for d in (-1,1):
        # Two east-west side rooms. Original domestic parcels behind are separate.
        north=d>0
        xa,xb,y0=(7.374,11.047,4.012) if north else (-7.336,-3.453,BACK)
        y1=14.724
        width=xb-xa
        L=y1-y0
        X=(xa+xb)*.5
        Y=(y1+y0)*.5
        b.box((X,Y,.012),(width,L,.029),m.paving)
        b.box((X,Y,3.456),(width,L,.087),m.white)
        _sheet(b.local((X,Y,0),pi/2),m,L+.645,width*.5+.31,3.493,4.218,.094)
        for k in (-1,1):
            a=b.local((X,Y+k*L*.5,0),0 if k<0 else pi)
            q=Polygon([(-width*.5,0),(width*.5,0),(width*.5,3.531),(0,4.136),(-width*.5,3.531)])
            if north and k==-1:
                for x in (-.813,.813):
                    q=q.difference(box(x-.57,.818,x+.57,2.535))
                    _sash(a,m,x,1.676,1.14,1.718,.136,2)
                    _ring(a,m,rng,x,1.131,1.548,1.792,17,.407)
            _extrude(a,q,0,.258,m.dark)
            if north and k==-1:
                _bond(a,m,rng,q.intersection(box(-width*.5,.356,width*.5,3.906)))
            a.box((0,0,.176),(width,.207,.352),m.stone)
        # Exterior flanks and the matching inner walls visible from the court.
        outer=xb if north else xa
        b.box((outer-d*.119,Y,1.77),(.233,L,3.54),m.dark)
        b.box((outer-d*.264,Y,1.75),(.067,L,3.44),m.white)
        inner=xa if north else xb
        a=b.local((inner,Y,0),-d*pi/2)
        q=box(-L*.5+.203,.0,L*.5-.203,3.531)
        for x in [-2.962,2.966]:
            if north and x>0:x=2.325
            q=q.difference(box(x-.663,.96,x+.663,2.802))
            _sash(a,m,x,1.881,1.325,1.844,.135)
            _ring(a,m,rng,x,1.193,1.734,1.956,19,.407)
        q=q.difference(box(-.628,-.06,.628,2.512))
        _extrude(a,q,.0,.233,m.core)
        _bond(a,m,rng,q.intersection(box(-L*.5,.352,L*.5,3.554)))
        _extrude(a,q,.229,.272,m.white)
        _door(a,m,0,1.256,2.512,.125)
        _ring(a,m,rng,0,1.011,1.607,1.83,19,.423)
        for side in (-1,1):
            a.box((side*(L*.25+.193),-.02,.179),(L*.5-.928,.254,.358),m.stone)
        a.box((1.133,-.07,1.805),(.466,.068,.802),m.patina)
        label='影音体验区' if north else '图书阅览区'
        for j,t in enumerate(label):a.text(t,(1.133,-.12,2.045-.123*j),.092,m.cream,bold=False,depth=.013)
        for z in (.429,1.522,2.894):
            a.box((-3.958,-.116,z),(.12,.121,.052),m.course)
        a.cyl((-3.958,-.121,.302),(-3.958,-.121,3.434),.046,m.flashing,9)
        for x in (-2.73,2.54):
            a.box((x,1.778,3.367),(1.664,.211,.05),m.warm)
            a.box((x,2.869,.411),(1.787,.51,.661),m.panel)
            a.box((x,2.866,.788),(1.847,.543,.099),m.timber)
            for j in range(5):
                a.box((x+(j-2)*.26,2.846,.859),(.217,.371,.047),rng.choice([m.cream,m.patina,m.lintel]))
        s.light('站厅厢房灯',a.xyz((0,1.7,3.276)),'#ffe1b3',56.,1.303,'AREA',a.xyz((0,1.696,.1)))
    b.box((1.859,14.824,1.593),(10.849,.353,3.183),m.dark)
    b.box((1.864,14.812,3.216),(11.136,.447,.137),m.course)
    for x in [-3.396,1.897,7.262]:b.box((x,14.822,1.598),(.423,.547,3.237),m.dark)
    b.box((1.938,9.964,.013),(10.837,9.298,.033),m.paving)


def _historic_relief(b,m,size=1.,miniature=False):
    """Hand-built model of the lost five-bay elevation. Suitable at two scales."""
    unit=size
    stone=m.stone if miniature else m.lintel
    shade=m.course if miniature else m.copper
    dark=m.timber if miniature else m.patina
    def block(x,y,z,w,d,h,mat):
        b.box((x*unit,y*unit,z*unit),(w*unit,d*unit,h*unit),mat)
    block(0,.002,0,4.112,.169,.063,dark)
    block(0,.021,.431,3.878,.138,.847,shade)
    block(0,-.057,.94,.949,.093,.413,shade)
    for z in (.816,.855):block(0,-.082,z,3.954,.126,.033,stone)
    block(0,-.077,1.153,1.003,.111,.042,stone)
    for i in range(32):
        x=(i-15.5)*.121
        block(x,-.059,.911 if abs(x)>.504 else 1.209,.064,.116,.094,stone)
    for x in (-1.878,-1.221,-.461,.461,1.221,1.878):block(x,-.077,.434,.121,.11,.799,stone)
    block(0,-.112,1.016,.667,.062,.217,stone)
    for i in range(5):block((i-2)*.099,-.152,1.043,.07,.028,.057,dark)
    block(0,-.152,.967,.432,.028,.021,dark)
    for i,x in enumerate([-1.552,-.791,.0,.791,1.552]):
        if i in (0,4):
            block(x,-.078,.453,.243,.112,.342,dark)
            block(x,-.147,.453,.011,.034,.332,shade)
            for z in (.331,.44,.554):block(x,-.144,z,.238,.024,.015,shade)
            block(x,-.133,.281,.304,.063,.043,stone)
        else:
            _extrude(b,_hole(x*unit,.429*unit,.251*unit,.042*unit,n=18),-.109*unit,-.059*unit,dark)
            for j in range(18):
                _band(b,x*unit,.429*unit,.251*unit,.295*unit,-pi*.5+pi*j/18,-pi*.5+pi*(j+1)/18,
                      -.118*unit,-.056*unit,stone)
    if miniature:
        block(0,.778,.388,3.834,1.403,.772,m.dark)
        for d in (-1,1):
            b.beam((0,.79*unit,1.099*unit),(0,(.79+d*.802)*unit,.754*unit),3.924*unit,.065*unit,m.iron)
        for x in (-1.279,1.279):block(x,.801,1.119,.1,.122,.157,m.stone)


def _bronze(b,m):
    """West-court bronze: ridgeline, old station and the driving rods in relief."""
    a=b.local((1.893,14.532,0))
    a.box((0,.0,1.536),(10.039,.212,2.955),m.patina)
    _frame(a,0,-.097,1.537,10.097,3.,.121,.169,m.copper)
    a.box((0,-.102,1.536),(9.874,.083,2.701),m.copper)
    for k in range(4):
        u=-4.927
        z=1.91-k*.383
        pts=[(-4.927,.222),(4.923,.222)]
        for i in range(25):
            x=4.923-i*9.85/24
            pts.append((x,z+.396*sin(x*3.152+k)+.214*cos(x*5.18)+.39*sin(x*1.96-k)))
        y=-.153-.015*k
        _extrude(a,Polygon(pts),y,y+.014,m.patina if k%2 else m.copper)
    _historic_relief(a.local((2.399,-.249,1.327)),m,1.112)
    # Raised circular drivers, spokes, rods, fire box, piston and funnel.
    a.box((.095,-.313,.47),(8.97,.101,.102),m.patina)
    a.box((1.39,-.362,1.072),(4.431,.111,.142),m.patina)
    a.box((-.327,-.367,1.461),(.998,.158,.756),m.copper)
    for x in [-.539,-.127]:a.box((x,-.457,1.62),(.312,.099,.304),m.patina)
    a.box((-.33,-.446,1.898),(1.194,.14,.094),m.patina)
    a.box((1.858,-.39,1.378),(3.438,.092,.521),m.copper)
    for x in (.172,.925,1.873,2.821,3.497):a.box((x,-.448,1.399),(.04,.096,.542),m.patina)
    for x in (.773,1.927,3.002):
        a.box((x,-.408,1.731),(.298,.123,.277 if x<2.5 else .513),m.copper)
        a.box((x,-.432,1.861 if x<2.5 else 1.99),(.404,.134,.082),m.patina)
    for j,x in enumerate([-.563,.153,.899,1.644,2.396,2.99,3.418]):
        r=.286 if j<5 else .163
        z=.492+r
        a.cyl((x,-.34,z),(x,-.403,z),r,m.patina,20)
        a.torus((x,-.474,z),(0,1,0),r,.031,m.copper,20,5)
        for k in range(6):
            t=k*pi/6
            a.beam((x-r*cos(t),-.467,z-r*sin(t)),(x+r*cos(t),-.467,z+r*sin(t)),.045,.024,m.copper)
        a.cyl((x,-.403,z),(x,-.499,z),r*.17,m.copper,10)
    a.beam((.135,-.537,.67),(2.485,-.537,.67),.05,.074,m.copper)
    a.beam((1.584,-.536,.714),(2.95,-.536,.954),.065,.11,m.copper)
    a.beam((3.614,-.412,.994),(4.072,-.412,.502),.117,.124,m.copper)
    for i in range(2):
        x=-1.949-i*1.755
        a.box((x,-.355,1.002),(1.535,.153,.423),m.copper)
        a.box((x-.442,-.357,1.294),(.59,.142,.326),m.copper)
        for d in (-1,1):a.cyl((x+d*.52,-.402,.691),(x+d*.52,-.447,.691),.188,m.patina,16)


def _gallery(s,m,rng):
    b=_batch(s,'05  五开间模型与西院铜浮雕')
    _bronze(b,m)
    for x in (-1.08,1.92,4.96):
        a=b.local((x,14.368,2.953))
        a.beam((0,.276,0),(0,-.448,.079),.045,.047,m.patina)
        a.box((0,-.443,.077),(.328,.166,.096),m.copper)
        a.box((0,-.443,.019),(.273,.143,.025),m.warm)
        s.light('西院橱窗浮雕壁灯',a.xyz((0,-.538,-.111)),'#ffdeae',41.,.587,'AREA',a.xyz((0,-.185,-1.71)))
    for x in (-.231,4.415):
        a=b.local((x,-4.353,4.326))
        a.box((0,0,.041),(.41,.186,.117),m.white)
        a.box((0,0,-.046),(.376,.138,.069),m.warm)
        s.light('旧站站厅顶灯',a.xyz((0,.128,-.195)),'#ffefcf',128.,1.08,'AREA',a.xyz((0,3.635,-3.154)))
    # Exhibit case at the arcade, just beyond the central dividing pier.
    a=b.local((2.057,-2.539,.012))
    for x in (-.673,.673):
        a.box((x,0,.392),(.179,.52,.765),m.panel)
        a.box((x,0,.047),(.359,.627,.077),m.timber)
    a.box((0,0,.773),(2.513,1.073,.149),m.timber)
    a.box((0,0,.847),(2.482,1.059,.024),m.stone)
    _historic_relief(a.local((0,-.367,.863)),m,.522,True)
    a.box((0,0,1.231),(2.503,1.062,.768),m.glass)
    for x in (-1.247,1.247):
        for y in (-.526,.526):a.box((x,y,1.236),(.016,.016,.777),m.rail)
    for i in range(3):
        a=b.local(((-1.367,1.58,-5.373)[i],4.925,.0),pi)
        a.box((0,0,1.78),(2.738,.125,1.861),m.patina)
        a.box((0,-.082,1.703),(2.528,.058,1.448),m.lintel)
        a.text(('京张铁路','清华园车站','进京赶考之路')[i],(0,-.093,2.547),.131,m.cream,bold=False,depth=.011)
        for j in range(11):
            a.box((-.042,-.122,2.248-j*.072),(2.048+sin(j+1)*.105,.011,.015),m.letter)
        a.box((0,-.358,.462),(2.631,.639,.81),m.timber)
        a.box((0,-.352,.879),(2.621,.642,.043),m.stone)
        for k in range(7):
            a.box(((k-3)*.351,-.362,.914),(.287,.403,.038),rng.choice([m.paper,m.lintel,m.patina]),rng.uniform(-.073,.073))
        a.box((0,-.36,.985),(2.623,.643,.207),m.glass)
    a=b.local((-2.483,-.238,1.879),pi/2)
    a.box((0,0,0),(1.917,.09,1.275),m.patina)
    a.text('清华园车站旧址',(0,-.064,.401),.146,m.brass,width=1.424,bold=False,depth=.016)
    for j in range(8):a.box((0,-.051,.172-j*.069),(1.518-.038*(j%3),.012,.013),m.brass)
    # North gable five-bay illustration is rebuilt in relief, never a photo.
    a=b.local((7.394,-.713,2.395),pi/2)
    a.box((0,-.074,0),(5.83,.152,2.011),m.paper)
    _frame(a,0,-.164,0,5.966,2.127,.056,.091,m.copper)
    _frame(a,0,-.171,0,5.786,1.947,.022,.037,m.lintel)
    _historic_relief(a.local((0,-.171,-.622)),m,.988)


def _platform(s,m,rng):
    b=_batch(s,'06  石月台与坡道',0)
    terrace=Polygon([(-8.27,-13.47),(14.06,-13.47),(14.06,-7.98),(10.855,-7.98),(10.855,-4.205),(9.066,-2.681),(9.771,-.873),(11.21,3.81),(11.21,15.09),(-7.64,15.09),(-7.64,-5.019),(-8.27,-5.019)])
    paint(b,terrace,PAD-.021,m.mortar,base=-.021)
    _reserve(s,terrace)
    apron=terrace.difference(box(-7.35,-5.315,7.35,5.318)).difference(box(-7.54,5.314,11.18,14.87))
    for i in range(31):
        x=-8.27+i*.75
        for j in range(40):
            y=-13.47+j*.75
            p=box(x+.004,y+.004,x+.746,y+.746).intersection(apron)
            if not p.is_empty:paint(b,p,PAD,m.slab,base=PAD-.023)
    for j in range(3):
        b.box((2.886,-13.62-.311*j,PAV+.075*(3-j)),(22.31,.313,.15*(3-j)),m.stone)
    for i in range(2):
        y=-13.47+5.49*i
        b.face([(14.06,y,PAD),(20.02,y,PAV),(20.02,y,.006),(14.06,y,.006)],m.stone)
    b.face([(14.06,-13.47,PAD),(20.02,-13.47,PAV),(20.02,-7.98,PAV),(14.06,-7.98,PAD)],m.slab)
    _reserve(s,box(14.06,-13.47,20.02,-7.98))
    # Short section of four sleepers and an old railway kilometre marker.
    b=_batch(s,'07  四根枕木、里程碑与门牌')
    plot=[(7.385,-4.2),(8.941,-4.2),(8.946,-2.623),(9.755,-.572),(10.461,1.876),(7.385,1.876)]
    b.prism(plot,.004,.161,m.ballast)
    for (x,y),(u,v) in zip(plot,plot[1:]):
        b.beam((x,y,.138),(u,v,.138),.106,.269,m.stone)
    for i in range(4):
        y=-1.38+i*.713
        b.box((8.463,y,.214),(2.042,.228,.157),m.ties)
        for x in (7.722,9.206):
            b.box((x,y,.31),(.24,.246,.038),m.rust)
            for d in (-1,1):b.cyl((x+.091*d,y,.319),(x+.091*d,y,.345),.019,m.rail,6)
    for x in (7.722,9.206):
        for z,w,h in [(.34,.143,.025),(.397,.028,.092),(.459,.069,.04)]:
            b.box((x,-.313,z),(w,2.639,h),m.rust if w!=.069 else m.rail)
    for i in range(837):
        x=rng.uniform(7.471,10.155);y=rng.uniform(-4.11,1.736)
        if x>8.828+max(0,y+2.644)*.287:continue
        r=rng.uniform(.016,.052)
        b.cyl((x,y,.154),(x+.005,y,.17+r*.414),r,rng.choice(m.grey),5,r*.428,False)
    a=b.local((9.556,1.361,0),pi/2)
    _extrude(a,_hole(0,1.021,.336,.086),-.092,.124,m.stone)
    a.text('10',(0,-.103,.996),.211,m.cream,width=.332,bold=False,depth=.009)
    a=b.local((8.056,-5.557,0))
    a.box((0,0,1.15),(.844,.235,2.307),m.red)
    a.box((.159,-.145,1.146),(.662,.153,1.602),m.paper)
    a.box((-.147,-.18,1.146),(.22,.133,1.603),m.copper)
    for j,t in enumerate('清华园车站旧址'):a.text(t,(-.147,-.267,1.741-j*.174),.144,m.cream,depth=.016)
    a.text('1910',(.166,-.236,1.833),.069,m.letter,width=.246,depth=.009)
    for k in range(17):
        a.box((.21,-.227,1.704-k*.039),(.421-(.158 if k%8==7 else .019*sin(k)),.007,.009),m.letter)
    a.box((.208,-.23,.809),(.368,.013,.326),m.lintel)
    for i in range(4):
        a.beam((.058+i*.064,-.244,.714),(.19+i*.045,-.244,.908),.014,.011,m.letter)
    a.text('清华园车站',(.21,-.249,.587),.054,m.letter,width=.321,bold=False,depth=.009)
    a.text('CHINGHUAYUAN',(.21,-.25,.515),.031,m.letter,width=.328,bold=False,depth=.009)
    a.text('旧址',(.005,-.151,2.134),.113,m.brass,width=.317,bold=False,depth=.025)
    for i in range(2):
        b.box((8.943,-4.953,.129+i*.854),(3.185,.086,.079),m.red)
    for i in range(22):
        b.box((7.407+i*.146,-4.953,.55),(.039,.048,.93),m.red)
    for x,y in [(-1.511,-6.557),(.758,-6.557),(3.071,-6.557),(5.379,-6.557),(6.661,-6.557)]:
        b.cyl((x,y,0),(x,y,.053),.154,m.black,16)
        b.cyl((x,y,.053),(x,y,.952),.027,m.rail)
        b.cyl((x,y,.932),(x,y,1.017),.041,m.black)
    for x,u in [(-1.511,.758),(.758,3.071),(3.071,5.379),(5.379,6.661)]:
        for j in range(6):
            def p(i):return (x+(u-x)*i/6,-6.557,.935-.079*sin(i*pi/6))
            b.beam(p(j),p(j+1),.016,.046,m.red)


def _park(s,m,rng):
    b=_batch(s,'08  京张旧线与车站公园',0)
    site=_local(Polygon(WAY[1172131942]['xy'])).intersection(box(-75,-42.3,106,-8.07))
    for id in [916931904,122100013,122100011,1428176194,207890262]:
        site=site.difference(_local(Polygon(WAY[id]['xy'])).buffer(.438))
    _reserve(s,site)
    paint(b,site,PAV-.076,m.grass,base=-.025)
    for id in [1190721374,1190721375]:
        line=_local(LineString(WAY[id]['xy']))
        p=line.buffer(1.56,cap_style=2).intersection(site)
        paint(b,p,PAV+.004*(id%2),m.path,base=PAV-.078)
        for letter in [-1,1]:
            x,y=line.coords[0];u,v=line.coords[1]
            d=letter*.751
            if id==1190721374:u,v=line.coords[-1]
            y=y+(v-y)*(x-105.881)/(x-u)
            x=105.881
            b.beam((x,y+d,PAV+.003),(u,v+d,PAV+.003),.069,.023,m.rail)
        if id==1190721374:
            paint(b,LineString([(x,y+2.489),(u,v+2.489)]).buffer(.937,cap_style=2).intersection(site),
                  PAV-.005,m.ochre,base=PAV-.077)
    for j in range(20):
        x=-48+7.26*j
        for k in (0,1):
            y=-28.731-k*8.774+rng.uniform(-2,2)
            if site.contains(Point(x,y).buffer(1.5)):
                s.tree(_world(x,y,PAV-.076),rng.uniform(6.16,11.425),'deciduous')


def build(s):
    """Add the restored station and reserve its parcel before generic streets."""
    s.skip(122100032)
    rng=random.Random(122100032)
    m=_palette(s)
    _facade(s,m,rng)
    _roof(s,m,rng)
    _shell(s,m,rng)
    _wings(s,m,rng)
    _gallery(s,m,rng)
    _platform(s,m,rng)
    _park(s,m,rng)
    s.stats['qinghuayuan_1910']=dict(osm=122100032,bays=3,platform_height_m=round(PAD-PAV,3))

