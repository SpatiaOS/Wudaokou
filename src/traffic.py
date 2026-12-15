"""Road vehicles, electric bus fittings and directional illumination.

The public-domain glTF meshes are unpacked by vehicles.import_meshes().
This module constructs additional vehicle-specific geometry in local metres.
"""
from math import pi,cos,sin,sqrt,hypot
from types import SimpleNamespace
import numpy as np
from vehicles import CARS,raw
TAU=2*pi
AXLE=[(-1.34,1.45,.327,.899),(-1.27,1.16,.307,.841),(-1.31,1.44,.336,.915),
    (-1.35,1.30,.353,.895),(-1.56,1.54,.328,.994),(-1.46,1.425,.333,1.025),
    (-1.40,1.58,.347,.929),(-1.342,1.48,.323,.916),(-1.35,1.24,.345,.904),
    (-1.30,1.45,.313,.892),(-1.29,1.37,.359,.926)]
# Height of rear plate, front optical centre, rear optical centre.
LIGHT=[(.623,.667,.786),(.50,.657,.814),(.634,.631,.782),(.662,.777,.964),(.511,.765,1.112),(.653,.673,.816),(.627,.654,.804),(.611,.643,.827),(.654,.765,.881),(.647,.655,.841),(.693,.935,1.028)]
def palette(s):
    def m(n,c,k='metal',r=.35,f=.38,e=0.):return s.mat('车队 · '+n,c,r,f,e,k)
    return SimpleNamespace(
        rubber=m('橡胶','#181a1c','weathered',.74,.03),tyre=m('侧壁','#1d2020','plain',.71,.02),
        rim=m('铝合金','#a4a6a5','metal',.25,.77),chrome=m('镀铬','#c0c6c6','metal',.21,.93),
        dark=m('深灰','#202020','metal',.45,.54),disc=m('刹车盘','#424344','weathered',.53,.68),
        rotor=m('暗色铝合金','#6d7072','metal',.32,.7),
        yellow=m('有客','#ffc735','paint',.28,.11,.32),bill=m('空车','#85dbb2','light',.24,.13,1.7),
        led=m('电显','#ff8414','signal',.29,.03,2.9),red=m('尾灯','#a9130b','lacquer',.16,.17,.23),
        strip=m('刹车灯','#ff2912','light',.19,.08,5.42),lamp=m('行车灯','#fbf7eb','light',.23,.1,6.77),head=m('大灯','#fff3db','light',.09,.2,29.72),
        back=m('反光灯','#e1e4e4','lacquer',.21,.13),wh=m('白色油漆','#e6e6de','paint',.4,.19),
        plate=m('车牌蓝','#10509a','lacquer',.33,.16,.083),ev=m('新能源牌','#81cd91','paint',.375,.19,.1),
        black=m('车框','#111519','paint',.45,.13),green=m('出租车','#257552','lacquer',.27,.14),
        transparent=m('安全玻璃','#5f8495','clear',.19,.32),tint=m('遮光玻璃','#1d303b','lacquer',.135,.29),
        paint=m('公交蓝','#1688b1','lacquer',.312,.25),seal=m('车门密封','#1d2325','plain',.61,.09),
        orange=m('扶手','#f0ab31','paint',.4,.21),seat=m('蓝色座椅','#335b70','plain',.64,.04),
        cyan=m('彩条','#35bcca','lacquer',.29,.22),navy=m('门边蓝','#1d4e79','paint',.45,.16),
        fleet=m('车队编号','#184564','paint',.45,.12))
def plate(b,m,name,electric=False):
    # Local -Y faces out.
    wid=.482 if electric else .444
    ink=m.black if electric else m.wh
    b.box((0,.012,0),(wid+.019,.036,.163),m.black)
    b.box((0,-.009,0),(wid,.014,.139),m.ev if electric else m.plate)
    for d in (-1,1):
        b.box((0,-.0166,.061*d),(wid-.015,.002,.0031),ink)
        b.box(((wid*.5-.008)*d,-.0166,0),(.0031,.002,.123),ink)
        for t in (-1,1):
            x=(wid*.5-.076)*d
            b.cyl((x,-.021,t*.059),(x,-.016,t*.059),.0067,m.rotor,8)
    if name:
        b.text(name,(0,-.0179,0),.083,ink,width=wid-.050,depth=.0016)
    else:
        # The common characters stay with the mount. The variable characters
        # for stationary cars are instanced separately at each end.
        b.text('京',(-wid/2+.055,-.0179,0),.079,ink,width=.055,depth=.0016)
        b.cyl((-wid/2+.152,-.016,0),(-wid/2+.152,-.0188,0),.0075,ink,12)
def wheel(b,m,x,y,z,radius,side,bus=False,parked=True):
    c=b.local((x,y,z))
    d=side
    def hub(f,t,r0,r1,mat,n=36):
        c.cyl((0,d*f,0),(0,d*t,0),r0*radius,mat,n,r1*radius)
    if bus:
        hub(-.267,-.032,.94,.94,m.rubber,36)
        c.torus((0,-d*.135,0),(0,1,0),radius*.805,radius*.2,m.rubber,46,8)
    hub(-.026,.002,.83,.81,m.tyre)
    c.torus((0,-d*.021,0),(0,1,0),radius*.795,radius*.116,m.rubber,40,8)
    c.torus((0,d*.004,0),(0,1,0),radius*.753,.0043,m.dark,34,4)
    c.torus((0,d*.013,0),(0,1,0),radius*.643,.0104,m.rim,36,5)
    hub(-.002,.006,.64,.60,m.disc)
    hub(.005,.012,.57,.493,m.rotor)
    hub(.012,.015,.46,.45,m.dark)
    if bus or not parked:
        hub(.015,.031,.61,.45,m.rotor if bus else m.rim)
        for a in range(4):
            c.torus((0,d*(.029-a*.002),0),(0,1,0),(.32+.055*a)*radius,.0056,m.dark,44,4)
    if parked:
        for j in range(5 if not bus else 10):
            t=TAU*j/(5 if not bus else 10)
            for a in ([-.128,.128] if not bus else [0]):
                c.beam((.12*radius*cos(t),.023*d,.12*radius*sin(t)),(.643*radius*cos(t+a),.019*d,.643*radius*sin(t+a)),.025,.026 if not bus else .037,m.rim)
            c.cyl((.153*radius*cos(t),.024*d,.153*radius*sin(t)),(.153*radius*cos(t),.033*d,.153*radius*sin(t)),.008,m.dark,5)
    hub(.016,.029,.214,.196,m.rim,16)
    hub(.027,.033,.112,.092,m.seal,16)
def body_profile(vs,ix):
    # Intersect a line parallel to X with triangles in the car body. Front and
    # rear fittings can then be attached to the bumper, even on rounded cars.
    p=vs[ix].reshape(-1,3,3).astype(float)
    a,b,c=p[:,0],p[:,1],p[:,2];e=b-a;f=c-a
    det=e[:,1]*f[:,2]-e[:,2]*f[:,1]
    inv=np.zeros_like(det);ok=abs(det)>1.e-10;inv[ok]=1./det[ok]
    def surface(sign,y,z):
        ay=y-a[:,1];az=z-a[:,2]
        u=(ay*f[:,2]-az*f[:,1])*inv
        v=(az*e[:,1]-ay*e[:,2])*inv
        accept=ok&(u>=-.002)&(v>=-.002)&((u+v)<1.002)
        x=(a[:,0]+u*e[:,0]+v*f[:,0])[accept]
        if len(x)==0:
            dist=(vs[:,1]-y)**2+(vs[:,2]-z)**2
            mask=(dist<.0025)&(vs[:,0]*sign>1.)
            x=vs[mask,0]
            if len(x)==0:return None
        val=float((x*sign).max())
        if val<.93:return None
        return val*sign
    return surface
def car_detail(s,m,i):
    j=i if i<11 else 7
    vertices,ix=raw(CARS[j])[:2];surface=body_profile(vertices,ix)
    b=s.batch('轮毂与号牌  /  '+str(i),proto='car.'+str(i))
    # Animated vehicles carry a separate hub on each moving axle. The
    # pre-existing glTF is used as the tyre carcass under the detailed rim.
    wheels=s.batch('车轮  /  paired discs '+str(i),proto='wheel.'+str(i))
    tx,fx,h,u=AXLE[j];rz,fz,tz=LIGHT[j];L=CARS[j][1]
    for d in (-1,1):
        wheel(wheels,m,0,u*d,0,h,d)
        for x in (tx,fx):
            wheel(b,m,x,u*d,h,h,d)
    # Record the two fixing points so moving vehicles can use different
    # registrations without duplicating the lamp and wheel assemblies.
    register=[]
    trim=s.batch('车身饰件 / Bezel '+str(i),proto='trim.'+str(i))
    for d in (-1,1):
        z=rz if d<0 else .46
        samples=[surface(d,y,z+dz) for y in (-.19,0,.19) for dz in (-.055,.021,.052)]
        x=max((a*d for a in samples if a is not None),default=L/2.)
        register.append((d*(x+.005),z,d*pi*.5))
        plate(b.local((d*(x+.005),0,z),d*pi*.5),m,None,j in (1,4,5))
        if d<0:
            b0=surface(d,0,z+.102)
            if b0 is not None:trim.box((b0,0,z+.099),(.024,.354,.017),m.chrome)
        if d==1:
            t=surface(d,0,.277)
            if t is not None and t>1.72:
                for k in range(3):trim.box((t-.005,0,.274+k*.022),(.018,.293,.007),m.dark)
    # Contoured lamp segments. Running lamps are separate from parked cars.
    caps=[]
    for d,z,side in [(1,fz,-1),(1,fz,1)]:
        first=None
        for l in range(12):
            fac=.436+.363*l/11;u0=side*u*fac*1.135
            v0=z+.061*l/11
            x0=surface(d,u0,v0)
            if x0 is None or abs(x0)<L*.332:continue
            cur=(x0+d*.009,u0,v0)
            if first and abs(cur[0]-first[0])<.187:
                trim.beam(first,cur,.029,.047 if d>0 else .083,m.black if d>0 else m.red)
                trim.beam((first[0]+d*.016,*first[1:]),(cur[0]+d*.016,*cur[1:]),.012,.019 if d>0 else .025,m.back if d>0 else m.red)
                caps.append((d,(first[0]+d*.025,*first[1:]),(cur[0]+d*.025,*cur[1:])))
            first=cur
        yy=.619 if j!=10 else .693
        zz=.394 if j not in (3,8,10) else .529
        x1=surface(-1,side*yy,zz)
        if x1 is not None:trim.box((x1-.005,side*yy,zz),(.026,.108,.022),m.red,-side*.271)
    from coachwork import detail
    if i>=11:
        # Roof light on Beijing's characteristic yellow-waisted cabs.
        trim.box((.033,0,1.466),(.27,.535,.041),m.black)
        trim.prism([(-.089,-.237),(-.051,-.261),(.138,-.261),(.159,-.238),(.159,.238),(.138,.261),(-.052,.261),(-.089,.237)],1.482,1.588,m.wh)
        for d in (-1,1):
            name=trim.local((.033+d*.13,0,1.543),d*pi/2)
            name.box((0,.001,0),(.427,.014,.103),m.green)
            name.text('TAXI',(0,-.01,.003),.075,m.bill,width=.236,depth=.003)
        trim.box((.682,-.425,1.026),(.135,.318,.11),m.green)
    glow=s.batch('前照与示廓  /  '+str(i),proto='running.'+str(i))
    detail(trim,glow,m,j,vertices,ix,L,rz,tz,i>=11)
    for d,p,q in caps:glow.beam(p,q,.0142,.025 if d>0 else .045,m.lamp if d>0 else m.strip)
    for side in (-1,1):
        pos=surface(1,side*.586,fz)
        if pos is not None:
            glow.cyl((pos+.015,side*.586,fz),(pos+.028,side*.586,fz),.043,m.head,14)
    return register
def registration(idx,sequence):
    # Fictional plate sequences. Models near the camera can be freely edited.
    electric=idx in (1,4,5)
    code=(sequence*7393+11429)%100000
    letters='ABCDEFGHJKLMNPQRSTUVWXYZ'
    if electric:ident='京A·'+('D' if idx!=5 else 'F')+'%05d'%code
    else:
        digits='%04d'%(code%10000)
        k=(sequence*7+idx*5)%5
        mark=letters[(sequence*11+code//1000)%len(letters)]
        suffix=digits[:k]+mark+digits[k:]
        ident='京'+('B' if idx>=11 else 'ACEFHJKLNPQY'[(sequence+idx*3)%12])+'·'+suffix
    return ident,electric
def register(s,m,positions,idx,sequence):
    ident,electric=registration(idx,sequence)
    proto='tag.'+str(sequence)
    b=s.batch('京牌  /  '+ident,proto=proto)
    for x,z,a in positions:plate(b.local((x,0,z),a),m,ident,electric)
    return proto
def registration_bank(s,m,positions,parked):
    """Group repeated aluminium letters, keeping each registration unique."""
    s.group='08  出行  •  Mobility/09  牌照  •  Stationary vehicle registrations'
    catalog=set()
    for seq,(x,y,z,a,idx,sz) in enumerate(parked):
        ident,electric=registration(idx,seq+2000)
        width=.482 if electric else .444
        letters=ident[1]+ident[3:]
        dx=.04925 if electric else .05235
        offsets=[.111]+[.186+i*dx for i in range(len(letters)-1)]
        for u,dz,r in positions[idx]:
            tx=x+sz*cos(a)*u;ty=y+sz*sin(a)*u
            for k,(ch,xx) in enumerate(zip(letters,offsets)):
                code='glyph.'+('E.' if electric else 'S.')+ch
                if code not in catalog:
                    q=s.batch(('绿牌' if electric else '蓝牌')+'  ·  '+ch,proto=code)
                    q.text(ch,(0,0,0),.075,m.black if electric else m.wh,width=.035 if electric else .0376,depth=.0016)
                    catalog.add(code)
                xx-=width*.5
                s.instance(code,(tx+sz*(cos(a+r)*xx+sin(a+r)*.01795),
                                 ty+sz*(sin(a+r)*xx-cos(a+r)*.01795),z+sz*dz),a+r,sz)
    return len(catalog)
def bus(s,m,num,destination):
    b=s.batch('低地板公交  /  '+num,proto='bus.'+num)
    # Fitted 12 metre low-floor electric bus. Bay stations are measured along X.
    # Six sides of the cabin are visible. Passengers are deliberately absent.
    rubber=m.rubber;paint=m.paint;glass=m.transparent
    length=11.86
    b.box((0,0,.414),(11.82,1.794,.263),m.black)
    b.box((0,0,.56),(11.76,1.79,.081),m.disc)
    b.box((0,0,2.958),(11.52,2.402,.181),m.wh)
    b.box((0,0,2.78),(11.74,2.45,.19),m.black)
    for x in (-5.72,5.71):
        b.box((x,0,1.985),(.095,2.46,1.957),m.black if x<0 else glass)
        for side in (-1,1):
            b.cyl((x,side*1.18,.387),(x,1.18*side,2.889),.119,m.black,10)
    # Roof air-conditioning, battery fairing, fans and cables.
    b.box((.12,0,3.08),(10.37,2.063,.148),m.wh)
    b.box((-2.42,0,3.225),(4.75,1.835,.219),m.wh)
    b.box((3.8,0,3.192),(2.66,1.698,.194),m.rim)
    for x in (-3.986,-3.108,-2.23):
        for y in (-.421,.421):
            b.cyl((x,y,3.3),(x,y,3.371),.36,m.rotor,22)
            b.cyl((x,y,3.37),(x,y,3.376),.318,m.black,22)
            for j in range(8):
                c=b.local((x,y,3.38),TAU*j/8)
                c.box((.157,0,.0),(.273,.026,.017),m.rim)
            for rr in (.125,.217,.264):b.torus((x,y,3.39),(0,0,1),rr,.008,m.rotor,20,4)
    for d in (-1,1):
        for x in (-3.154,2.79):
            wheel(b,m,x,d*1.181,.474,.474,d,True)
            b.box((x-.557,1.099*d,.324),(.045,.273,.512),rubber)
        f=b if d<0 else b.local((0,0,0),pi)
        f.box((0,-1.219,2.94),(11.514,.076,.153),m.wh)
        f.box((0,-1.202,2.803),(11.683,.063,.153),m.black)
        f.box((0,-1.219,2.707),(11.58,.064,.041),paint)
        f.box((-2.59*d,-1.185,3.109),(4.752,.163,.216),m.wh)
        f.box((2.75*d,-1.175,3.106),(3.37,.174,.209),m.wh)
        for i in range(6):
            x=-4.68+i*1.861
            f.box((x,-1.26,2.942),(.132,.017,.036),m.led)
        # Window, transom and service hatches. Leave apertures for the doors.
        segments=[-5.791,-4.39,-2.81,-1.19,.195,1.571,2.939,4.011,5.58,5.79] if d<0 else [-5.79,-4.348,-2.82,-1.32,.09,1.619,3.102,4.429,5.79]
        for j,(l,h) in enumerate(zip(segments,segments[1:])):
            w=h-l;x=(h+l)/2
            door=(d<0 and j in (3,7))
            if door:
                f.box((x,-1.193,1.538),(w,.089,2.352),m.black)
                for side in (-1,1):
                    xx=x+side*w*.249
                    f.box((xx,-1.244,1.56),(w*.471,.039,2.198),m.seal)
                    f.box((xx,-1.269,1.58),(w*.401,.024,1.763),m.tint)
                    f.box((xx,-1.282,1.697),(w*.395,.012,.042),m.dark)
                    f.box((xx,-1.272,.51),(w*.428,.033,.125),paint)
                    f.box((xx,-1.281,2.38),(.147,.012,.144),m.wh)
                f.box((x,-1.196,.32),(w,.174,.077),m.tyre)
                f.box((x,-1.228,.361),(w-.046,.067,.021),m.orange)
            else:
                f.box((x,-1.203,1.973),(w-.032,.026,1.446),glass)
                f.box((x,-1.235,2.362),(w,.036,.039),m.black)
                f.box((x,-1.225,1.247),(w,.052,.073),m.black)
                f.box((x,-1.202,1.121),(w,.084,.201),m.wh)
                f.box((x,-1.2445,1.025),(w,.012,.052),m.cyan)
                f.box((x,-1.215,.954),(w,.061,.113),paint)
                for wx in (3.154*d,-2.79*d):
                    if l-.68<wx<h+.68:
                        for k in range(18):
                            u=pi*k/18;v=pi*(k+1)/18
                            f.beam((wx+.552*cos(u),-1.215,.474+.552*sin(u)),(wx+.552*cos(v),-1.215,.474+.552*sin(v)),.073,.037,m.black)
                for k in range(max(1,int(w/.048))):
                    xx=l+(k+.5)*w/max(1,int(w/.048))
                    gap=min(abs(xx-3.154*d),abs(xx+2.79*d))
                    z=.474+sqrt(max(0.,.542**2-gap**2)) if gap<.542 else .32
                    z=min(z,.999)
                    f.box((xx,-1.194,(z+1.015)*.5),(w/max(1,int(w/.048))+.00012,.077,1.015-z),paint)
                if min(abs(x-3.154*d),abs(x+2.79*d))>.56+w*.5:
                    f.box((x,-1.234,.63),(w-.055,.02,.47),m.navy)
                    f.box((x,-1.245,.63),(w-.074,.015,.45),paint)
                    f.box((x,-1.257,.794),(.183,.018,.042),m.rim)
                    f.box((l+.15,-1.258,.407),(.132,.014,.065),m.led)
                if w>1.:
                    f.box((x,-1.236,2.488),(.317,.033,.073),m.black)
                    f.text('安全出口',(x,-1.262,2.49),.039,m.wh,width=.247,depth=.003)
            f.box((l,-1.222,1.973),(.079,.059,1.53),m.black)
            if not door and j%3==1:f.box((x,-1.217,2.53),(.037,.038,.319),m.seal)
        f.text('北京公交',(-.214 if d>0 else 1.464,-1.251,1.138),.148,m.fleet,width=.885,depth=.006)
        for j in range(7):
            x=4.913-1.582*j
            c=f.local((x,-.962,0))
            c.cyl((0,0,.559),(0,0,2.724),.025,m.orange,8)
            c.cyl((0,0,2.571),(0,.38,2.571),.019,m.rim,8)
            c.cyl((0,0,1.146),(0,.37,1.146),.021,m.rim,8)
        f.cyl((-5.52,-.607,2.518),(5.44,-.607,2.518),.018,m.orange,10)
        for j in range(18):
            x=-4.531+.477*j
            f.cyl((x,-.606,2.50),(x,-.606,2.329),.013,m.rim,6)
            f.torus((x,-.606,2.264),(0,1,0),.074,.013,m.orange,11,4)
        for y in (-.731,-.304):
            for j in range(10):
                x=-4.66+j*.886
                if abs(x)<1 and d<0:continue
                f.box((x,y,1.035),(.442,.377,.073),m.seat)
                f.box((x+.214*d,y,1.302),(.066,.382,.587),m.seat)
                f.cyl((x,y,.556),(x,y,.99),.034,m.rim,7)
        for x in (-4.01,-1.23,1.51,4.25):
            f.box((x,-.696,2.681),(2.24,.084,.047),m.lamp)
    # Front and back. Slightly sloped panoramic windscreen, fitted dashboard.
    f=b.local((5.795,0,0),pi*.5)
    f.box((0,-.017,.646),(2.44,.17,.572),m.wh)
    f.box((0,-.033,.402),(2.41,.196,.221),paint)
    f.box((0,-.007,1.128),(2.389,.102,.417),m.black)
    f.box((0,-.006,.868),(2.256,.135,.239),m.paint)
    f.face([(-1.134,-.093,1.02),(1.134,-.093,1.02),(1.124,.027,2.568),(-1.124,.027,2.568)],glass)
    f.box((0,.205,1.206),(2.18,.707,.328),m.seal)
    f.box((0,-.014,2.696),(2.325,.109,.415),m.black)
    f.text(num+'   '+destination,(0,-.082,2.696),.218,m.led,width=1.865,depth=.009)
    f.box((0,.01,2.956),(2.244,.174,.128),m.wh)
    for d in (-1,1):
        f.box((d*.959,-.121,.679),(.316,.074,.268),m.black)
        f.box((d*.963,-.167,.743),(.251,.031,.039),m.lamp)
        for i in (-1,1):
            f.cyl((d*.963+i*.058,-.189,.643),(d*.963+i*.058,-.15,.643),.047,m.head,12)
        f.beam((d*.27,-.103,1.08),(d*.695,-.117,1.502),.022,.019,m.black)
        f.beam((d*.42,-.132,1.209),(d*.916,-.132,1.737),.022,.019,m.black)
        f.beam((1.096*d,0,2.528),(1.485*d,-.263,2.522),.057,.063,m.black)
        f.beam((1.485*d,-.263,2.522),(1.485*d,-.316,2.238),.052,.058,m.black)
        f.box((1.486*d,-.321,2.123),(.212,.102,.345),m.dark)
        f.box((1.486*d,-.271,2.119),(.182,.026,.296),m.rim)
    f.torus((0,-.109,.829),(0,1,0),.075,.012,m.chrome,22,6)
    plate(f.local((0,-.147,.512)),m,'京A·06'+num+'D',True)
    c=b.local((-5.808,0,0),-pi*.5)
    c.box((0,0,1.628),(2.438,.132,2.625),m.wh)
    c.box((0,-.067,2.08),(2.275,.05,1.516),m.tint)
    c.box((0,-.105,2.622),(.899,.023,.314),m.black)
    c.text(num,(0,-.121,2.622),.227,m.led,width=.437,depth=.008)
    c.box((0,-.086,.652),(2.43,.116,.697),paint)
    c.box((0,-.068,1.036),(2.406,.078,.072),m.cyan)
    c.text('北京公交',(0,-.094,1.201),.117,m.fleet,width=.701,depth=.007)
    for j in range(11):c.box((0,-.147,.612+j*.029),(1.673,.027,.015),m.black)
    for j in (-1,1):
        c.box((j*1.035,-.119,1.01),(.228,.115,.885),m.red)
        for i in (-1,0,1):c.box((j*1.035,-.184,1.126+i*.187),(.169,.038,.072),m.strip if i else m.led)
    plate(c.local((0,-.174,.496)),m,'京A·06'+num+'D',True)
    b.box((3.313,-1.175,2.409),(1.26,.142,.398),m.black)
    b.text(num+'  '+destination,(3.313,-1.269,2.422),.142,m.led,width=1.13,depth=.005)
def create(s):
    m=palette(s)
    coords=[car_detail(s,m,j) for j in range(13)]
    bus(s,m,'307','回龙观公交场站')
    bus(s,m,'331','西苑北站')
    return m,coords
