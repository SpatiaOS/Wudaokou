"""West side of Heqing Road between Chengfu and the older housing rows.

The lane system, hotel footprint & return wings follow map and aerial traces.
The blue corner, curved openings, large service balcony, two-storey billboard,
supermarket and east stairs are from street observations. Upper floor and
service yard details are inferred. All facade work is exterior geometry.
"""
from types import SimpleNamespace
from math import pi,atan2,hypot,sin,cos,dist,ceil
from siteplan import HQ,WAY,poly,paint,Polygon,LineString
from model import outline
import random

def palette(s):
    def m(name,c,k='plain',r=.55,a=0.,e=0.):
        return s.mat('荷清路 · '+name,c,r,a,e,k)
    return SimpleNamespace(
        white=m('老面砖','#cac8be','stucco'),sand=m('筒子楼面砖','#bdb9b0','tile'),red=m('红墙','#974942','brick'),
        pink=m('背阴红砖','#a95c53','plaster'),az=m('浅蓝瓷砖','#6f9eb6','tile'),lintel=m('窗楣','#dcdcd3','stone'),
        stripe=m('灰缝','#7e786e','weathered'),base=m('石裙','#898279','cast'),cap=m('压顶','#aaa9a3','cast'),
        black=m('黑钢','#303336','paint',.39,.33),frame=m('白钢窗','#d6d4ca','paint',.36,.4),
        old=m('暗钢窗','#8e9898','weathered',.47,.52),metal=m('管线','#a8a39d','metal',.42,.53),
        iron=m('旧楼梯','#783e37','weathered',.61,.35),coal=m('沥青防水','#505056','roof'),felt=m('屋面','#8c8a81','roof'),
        eave=m('波纹钢板','#62727c','metal',.5,.54),glass=[m(f'窗扇{i}',c,'glass',.137,.36) for i,c in enumerate(('#435366','#324353','#54737e','#696d68','#414c54','#6e6f64'))],
        clear=m('商铺玻璃','#91b3bd','clear',.09),reflect=m('中庭蓝玻璃','#2d4054','smoke',.107,.556),
        sign=m('烟蓝牌匾','#25344a','paint',.412,.21),wine=m('酒红牌匾','#862732','paint',.38,.28),
        signwhite=m('吸塑字','#f5efdf','light',.37,.08,1.28),gold=m('旧铜字','#c6aa61','metal',.43,.62,.15),
        led=m('顶灯','#ffdfad','light',.34,.0,3.80),mint=m('灯带','#a7cfc0','light',.23,0,1.84),
        court=m('院落','#8c8881','court'),side=m('门前方砖','#a7a295','paver'),gate=m('护栏','#4b5860','metal',.51,.35),
        door=m('铁门','#5a605c','shutter'),yellow=m('路障黄','#dfa52d','paint'),stop=m('道闸红','#cb422c','paint'),
        stock=[m('包装'+str(i),c,'paint',.47) for i,c in enumerate(('#faf1d5','#c47850','#896743','#4d7d82','#714147','#423329','#ae8e63'))])

def edges(b,q):
    pts=outline(q)
    for i,(p,v) in enumerate(zip(pts,pts[1:]+pts[:1])):
        w=dist(p,v)
        if w>.01:yield i,b.local((*p,0),atan2(v[1]-p[1],v[0]-p[0])),w

def line(b,m,x,y,z,w,h,d=.035):
    b.box((x,y,z),(w,d,h),m)

def window(b,m,r,x,z,w=1.54,h=1.685,arch=False,n=2,dark=False,guard=False):
    """A recessed sash with a projecting sill. Some upper lights are arches."""
    pane=r.choice(m.glass)
    trim=m.old if dark or r.random()<.20 else m.frame
    rect_h=h-(w*.5 if arch else 0.)
    x0=x-w*.5
    z1=z+rect_h
    seed=r.random()
    b.face([(x0,-.046,z),(x0+w,-.046,z),(x0+w,-.046,z1),(x0,-.046,z1)],pane,tint=seed)
    if arch:
        prev=None;pts=[]
        for j in range(15):
            a=pi*j/14.;pt=(x+w*.5*cos(a),-.046,z1+w*.5*sin(a))
            pts.append(pt)
            top=(pt[0],-.084,pt[2])
            if prev:b.beam(prev,top,.084,.076,trim)
            prev=top
        b.face(pts,pane,tint=seed)
        b.box((x,-.078,z1+w*.239),(.042,.061,w*.466),trim)
    for i in range(n+1):
        b.box((x0+i*w/n,-.082,z+rect_h*.5),(.051,.072,rect_h+.023),trim)
    for h0 in ((z,z1) if arch or rect_h<1.21 else (z,z1-.38,z1)):
        line(b,trim,x,-.079,h0,w+.046,.052,.076)
    line(b,m.cap,x,-.103,z-.068,w+.19,.103,.224)
    if guard:
        for k in range(1,10):b.box((x0+k*.1*w,-.179,z+.49),(.018,.021,.96),m.gate)
        for dz in (.09,.48,.97):line(b,m.gate,x,-.179,z+dz,w+.064,.038,.04)
    if r.random()<.43:
        line(b,m.old,x,-.157,z1+.113,w+.146,.032,.335)
        line(b,m.iron,x,-.297,z1+.085,w+.146,.063)
def outlet(s,b,m,x,z):
    s.instance('cond',b.xyz((x,-.044,z)),b.a)
    b.cyl((x+.52,-.109,z-.077),(x+.67,-.094,z-.24),.025,m.white,5)
    b.cyl((x+.67,-.094,z-.24),(x+.67,-.096,z-.627),.026,m.white,5)
def roof(s,b,m,q,h,r,num=4):
    """Shared utility risers, coping, growth joints and fans."""
    path=poly(q)
    paint(b,path,h+.021,m.felt)
    for _,v,w in edges(b,q):
        v.box((w*.5,.067,h+.231),(w+.051,.208,.486),m.sand)
        v.box((w*.5,.061,h+.493),(w+.141,.284,.079),m.cap)
        v.box((w*.5,-.073,h-.236),(w+.117,.326,.182),m.lintel)
    a,c,d,e=path.bounds
    clear=path.buffer(-2.)
    used=[]
    for j in range(130):
        x=r.uniform(a,d);y=r.uniform(c,e)
        if not clear.contains(poly([(x-.218,y-.218),(x+.218,y-.218),(x+.218,y+.218),(x-.218,y+.218)])):continue
        if any(hypot(x-x0,y-y0)<2.99 for x0,y0 in used):continue
        if j%3:
            s.instance('roof_vent',b.xyz((x,y,h+.029)),b.a,r.uniform(.6,1.16))
        else:
            v=b.local((x,y,h+.028))
            v.box((0,0,.41),(.69,.891,.821),m.base)
            v.box((0,0,.857),(.817,1.026,.096),m.coal)
            v.cyl((0,0,.859),(0,0,1.19),.214,m.metal,12)
            v.cyl((0,0,1.16),(0,0,1.34),.301,m.old,12,.06)
        used.append((x,y))
        if len(used)>=num:break
def kiosk(s,v,m,r,w,h,title,sign,letter,counter=False):
    # Bodies stop behind the counters. Front windows transmit into real shelves.
    v.box((w*.5,.548,.135),(w-.048,2.2,.353),m.cap)
    v.box((w*.5,.43,h-.245),(w-.013,2.4,.498),m.white)
    for x in (.065,w-.065):v.box((x,.524,h*.48),(.128,2.08,h*.96),m.sand)
    for z in (.324,h-.545):line(v,m.black,w*.5,-.51,z,w,.124,.121)
    num=max(4,round(w/1.248))
    for i in range(num):
        p=(w-.22)/num
        x=.11+(i+.5)*p
        if not counter and i>=num-2:
            line(v,m.door,x,-.568,h*.49,p-.021,h-.851,.046)
        else:
            v.face([(x-.5*p,-.556,.326),(x+.5*p,-.556,.326),(x+.5*p,-.556,h-.59),(x-.5*p,-.556,h-.59)],m.clear)
        line(v,m.black,x-.5*p,-.561,h*.486,.058,h-.544,.134)
        if i in (num//2,num//2-1):
            line(v,m.metal,x,-.648,1.41,.044,.79,.042)
            v.box((x,-.571,2.665),(p,.096,.066),m.black)
            v.box((x,-.572,1.68),(p,.047,.094),m.mint)
        else:
            for j in range(5):
                z=.743+j*.331
                v.box((x,.74,z),(.94*p,.441,.051),m.sand)
                for k in range(7):
                    hh=r.uniform(.127,.254)
                    v.box((x+(k-3)*p*.123,.628,z+hh*.5+.041),(p*.101,.184,hh),r.choice(m.stock))
        v.box((x,.341,h-.52),(.761,.205,.024),m.led)
    line(v,sign,w*.5,-.632,h-.245,w-.041,1.219,.341)
    line(v,m.metal,w*.5,-.636,h+.411,w-.021,.074,.359)
    if title:v.text(title,(w*.5,-.873,h-.247),.716 if counter else .464,letter,width=min(w*.86,len(title)*(.97 if counter else .554)),depth=.103)
    s.light('荷清路 · 橱窗',v.xyz((w*.5,.115,h-.691)),'#ffe0b7',79,1.24,'AREA',v.xyz((w*.5,-.189,.13)))
def hotel(s,m,r):
    s.skip(1004693611);s.skip(1004693610)
    # The east elevation of the L on the survey is one six-storey wing,
    # a shorter annex and a set-back roof. The west bar is long and low.
    b=s.batch('荷清路  01  /  兰亭汇酒店 · 蓝角楼')
    base=(-11.128,50.177,0)
    a=pi*.5+.01245
    main=b.local(base,a)
    def wing(v,w,d,h,floors,mode):
        q=[(0,0),(w,0),(w,d),(0,d)]
        s.block([v.xyz((*p,0))[:2] for p in q],.25)
        v.box((w*.5,(d+1.29)*.5,2.),(w,d-1.29,4.16),m.base)
        v.box((w*.5,d*.5,(h+4.02)*.5),(w,d,h-4.02),m.white if mode else m.sand)
        roof(s,v,m,q,h,r,8 if mode else 5)
        for j,u,length in edges(v,q):
            if (mode and j==1) or (not mode and j==3):continue
            n=max(2,round(length/2.99))
            for f in range(floors):
                z=4.56+f*3.11
                line(u,m.stripe,length*.5,-.018,z+2.184,length,.055,.038)
                if j==0 and mode:
                    line(u,m.az,1.585,-.032,z+1.,3.144,3.102,.079)
                for k in range(n):
                    if j==0 and k==0 and mode:
                        window(u.local((0,-.039,0)),m,r,1.587,z,2.798,1.737,n=4)
                        continue
                    x=length*(k+.5)/n
                    isarch=mode and f==3 and k>0 or not mode and j==0 and k<2 and f==2
                    if not mode and j==0 and k==n-1 and f==2:continue
                    window(u,m,r,x,z,1.278 if mode else 1.456,1.767,isarch)
                    if f>0 and (j!=0 or not mode) and r.random()<.34:outlet(s,u,m,x+.419,z-.44)
            if j==0:
                if mode:
                    kiosk(s,u,m,r,4.57,4.124,'苹果客户服务中心',m.black,m.gold)
                    kiosk(s,u.local((4.57,0,0)),m,r,w-4.57,4.124,'',m.sign,m.signwhite,True)
                else:
                    kiosk(s,u,m,r,w,4.124,'',m.sign,m.signwhite,True)
                    for j0 in range(20):
                        t0=j0*pi*.5/20;t1=(j0+1)*pi*.5/20.
                        arc=lambda t:(w*.683+w*.276*cos(t),-.149,6.236+6.53*sin(t))
                        u.beam(arc(t0),arc(t1),.162,.222,m.base)
            else:
                for k in range(n):
                    x=length*(k+.5)/n
                    window(u,m,r,x,1.06,1.683,1.92,False,3,False,True)
            u.cyl((.237,-.115,.24),(.237,-.115,h-.156),.05,m.metal,8)
            if mode and j in (0,3):
                for x in (.096,length-.093):u.box((x,-.081,h*.5),(.122,.161,h+.026),m.cap)
                for z in (4.18,13.28,19.71):
                    line(u,m.cap,length*.5,-.076,z,length+.079,.119,.193)
    wing(main,11.74,22.307,19.991,5,True)
    small=main.local((11.811,0,0))
    wing(small,12.172,22.288,13.994,3,False)
    main.text('今 时 联 超 市',(15.841,-.897,3.892),.779,m.signwhite,width=8.138,depth=.121)
    main.box((10.763,-.836,3.886),(1.466,.067,.732),m.az)
    main.text('JSL',(10.76,-.918,3.886),.317,m.frame,width=1.148,depth=.074)
    small.box((6.06,9.93,15.347),(9.04,11.19,2.69),m.sand)
    small.box((6.062,9.93,16.76),(9.364,11.486,.17),m.coal)
    for x in (2.65,5.82,8.85):window(small.local((0,4.311,0)),m,r,x,14.81,1.416,1.263)
    # Glazed lift lobby with three angled faces, protruding from the south bar.
    c=main.local((0.,15.636,.0),-pi*.5)
    # Coordinates of the south wall in local space, +X is east.
    plan=[(-3.317,.34),(-3.317,-1.416),(-2.245,-2.314),(2.198,-2.314),(3.224,-1.311),(3.224,.34)]
    c.prism(plan,.024,18.846,m.black)
    s.block([c.xyz((*p,0))[:2] for p in plan])
    for i,u,l in edges(c,plan):
        if i==5:continue
        for f in range(7):
            z=.212+f*2.635
            line(u,m.reflect,l*.5,-.073,z+1.313,l-.032,2.564,.107)
            line(u,m.old,l*.5,-.161,z+.01,l,.047,.083)
            for k in range(max(1,round(l/1.18))):u.box((l*k/max(1,round(l/1.18)),-.143,z+1.315),(.058,.064,2.64),m.black)
        line(u,m.wine,l*.5,-.286,4.621,l,1.615,.253)
        line(u,m.sand,l*.5,-.051,18.918,l+.187,.241,.405)
        if l>3.5:
            u.text('LH  兰亭汇酒店',(l*.5,-.491,4.63),.496,m.signwhite,width=l*.868,depth=.089)
            for x in (l*.37,l*.636):line(u,m.gold,x,-.205,1.347,.036,.946,.071)
    wingbar=s.batch('荷清路  02  /  后院和横楼')
    for x,y,w,d,h,levels in [(-67.96,44.67,34.274,11.91,13.61,4),(-67.554,19.791,36.204,21.646,6.94,2)]:
        v=wingbar.local((x,y,0.),.021)
        q=[(0,0),(w,0),(w,d),(0,d)]
        s.block([v.xyz((*pt,0))[:2] for pt in q],.223)
        v.box((.5*w,.5*d,.5*h-.022),(w,d,h+.044),m.sand if levels==4 else m.pink)
        roof(s,v,m,q,h,r,6)
        for j,f,l in edges(v,q):
            n=max(3,round(l/3.03))
            for k in range(n):
                for level in range(levels):
                    if j==1 and levels==4:continue
                    window(f,m,r,(k+.5)*l/n,level*h/levels+.944,1.559,1.72,level==levels-1 and levels==4,2,False,not level)
                    if level and r.random()<.31:outlet(s,f,m,(k+.5)*l/n+.472,level*h/levels+.456)
        if levels==2:
            for sign in (-1,1):
                for i in range(9):
                    v.box((w*.5,d*.5+sign*(.48+i*.941),h+.264),(w-.28,.965,.35),m.eave)
            v.box((w*.5,d*.5,h+.486),(w-.362,.316,.162),m.metal)
    # Forward court and information boards. The walking lane is left open.
    walk=[(-30.94,17.38),(-10.23,17.87),(-5.52,40.81),(-3.994,48.51),(-11.05,48.04),(-11.57,45.03),(-30.94,45.03)]
    paint(wingbar,poly(walk),.122,m.side,side=m.cap,base=-.029)
    paint(wingbar,poly([(-11.126,49.73),(-5.83,49.73),(-.38,73.97),(-11.48,74.6)]),.117,m.court,side=m.cap,base=-.024)
    board=wingbar.local((-15.96,16.836,.129),pi*.5-.219)
    board.box((8.005,0,1.417),(16.01,.232,2.87),m.sand)
    board.box((8.005,0,2.585),(16.134,.407,.764),m.wine)
    board.text('富强   民主   文明   和谐   自由   平等   公正   法治   爱国   敬业   诚信   友善',(8.005,-.244,2.57),.263,m.signwhite,width=15.272,depth=.032)
    for j in range(13):
        x=(j+.5)*16.01/13
        board.box((x,-.131,1.298),(1.123,.066,1.64),m.base)
        board.box((x,-.169,1.301),(1.081,.015,1.592),m.frame)
        for h in range(9):board.box((x,-.182,1.88-.136*h),(.793-.21*(h%3==0),.016,.02),m.old)

def court(s,m,r):
    """Red 1980s housing, projecting sunrooms and a gated side road."""
    s.skip(239267027);s.skip(239267026)
    b=s.batch('荷清路  03  /  红楼和外廊')
    # Use the entire mapped footprint to preserve the two back courts.
    q=WAY[239267027]['xy'][:-1]
    s.block(q,.45)
    h=15.578
    b.prism(q,-.053,h,m.pink)
    roof(s,b,m,q,h,r,23)
    for i,v,l in edges(b,q):
        x,y,_=v.xyz((l*.5,0,0))
        project=v.s>.88 and x>-23.6 and y>93.
        back=v.s<-.923
        v.box((l*.5,-.092,.341),(l+.027,.197,.736),m.base)
        for d in (.323,l-.261) if l>5. else (.316,):
            v.cyl((d,-.097,.239),(d,-.097,h),.055,m.stripe,8)
            for z in range(1,15,2):v.cyl((d,-.097,z),(d,-.097,z+.061),.067,m.old,9)
        if l<2.48:continue
        if project and l>8.43:
            n=max(1,round(l/5.5))
            for k in range(n):
                pitch=l/n;mid=(k+.5)*pitch;w=pitch-.966
                # The extended, enclosed balconies have independently
                # replaced frames, iron rails and added air-conditioning.
                u=v.local((mid,-1.161,0))
                u.box((0,.587,h*.494),(w,1.186,h*.988),m.white if k%2==0 else m.red)
                u.box((0,.487,h+.101),(w+.42,1.741,.222),m.eave)
                for f in range(5):
                    z=.925+f*3.06
                    dark=r.random()<.473
                    window(u,m,r,0,z,w-.171,1.861 if f%2 else 1.976,n=6 if w>4 else 4,dark=dark,guard=f<1 or f==2 and k==0)
                    u.box((0,-.041,z-.123),(w+.08,.172,.123),m.cap if not dark else m.old)
                    for dx in (-1,1):
                        side=u.local((dx*w*.5,.544,0),pi*.5*dx)
                        window(side,m,r,0,z,.802,1.793,n=1,dark=dark)
                    if r.random()<.571 and f>0:
                        outlet(s,u,m,r.choice([-1,1])*(w*.5-.691),z-.476)
            continue
        n=max(1,round(l/2.78))
        if v.s>.8 and x< -21:n=max(1,round(l/5.21))
        for k in range(n):
            x0=(k+.5)*l/n
            for f in range(5):
                z=.873+f*3.066
                if not f and k%6==2:
                    line(v,m.door,x0,-.057,1.329,1.86,2.487,.095)
                    line(v,m.eave,x0,-.606,2.734,2.524,.13,1.26)
                    v.box((x0,-.612,.102),(2.254,1.302,.186),m.cap)
                else:
                    window(v,m,r,x0,z,min(1.997,.675*l/n),1.696,n=2+(k%3==1),dark=r.random()<.6,guard=f==0)
                    if f and r.random()<(.31 if back else .42):outlet(s,v,m,x0+.312,z-.49)
            if k%8==1 and l>17.:
                v.cyl((x0+.995,-.202,.371),(x0+.995,-.202,h+.433),.073,m.old,10)
                for f in range(5):v.cyl((x0+.996,-.211,2.8+3.07*f),(x0+1.284,-.094,2.8+3.07*f),.036,m.iron,6)
    # North apartment block and red external stair, facing the road.
    b=s.batch('荷清路  04  /  红墙楼和东端外楼梯')
    o=(-55.348,142.502,.0)
    b=b.local(o,.0101)
    n=4;H=12.497
    q=[(0,0),(48.42,0),(48.42,11.223),(0,11.223)]
    s.block([b.xyz((*v,0.))[:2] for v in q],.527)
    b.prism(q,-.041,H,m.red)
    roof(s,b,m,q,H,r,11)
    for i,v,l in edges(b,q):
        v.box((l*.5,-.028,H-.431),(l+.02,.087,.748),m.lintel)
        if i==1:
            for f in range(2):
                alt=f%2
                # Steel stair flights and landings use equal riser heights.
                for section in (0,1):
                    u=f*2+section
                    z0=.123+u*1.563
                    a=(2.65 if section==0 else 5.263);sg=1 if not section else -1
                    y=-.761 if not section else -1.986
                    v.box((a-.513*sg,-1.352,z0-.028),(1.163,2.69,.118),m.coal)
                    for j in range(9):
                        x=a+sg*(j+.5)*.29;z=z0+(j+1)*1.563/9
                        v.box((x,y,z),(.306,1.066,.046),m.iron)
                        v.box((x,y-.487,z+.481),(.033,.033,.926),m.iron)
                    for sign in (-1,1):v.beam((a,y+sign*.524,z0-.016),(a+2.61*sg,y+sign*.524,z0+1.49),.09,.134,m.iron)
                    v.beam((a,y-.47,z0+1.026),(a+2.61*sg,y-.47,z0+2.591),.042,.054,m.metal)
            for f in (0,1,2):
                line(v,m.black,2.18,-.041,1.309+f*3.126,1.42,2.271,.054)
                v.box((2.187,-1.34,f*3.126+.085),(1.067,2.655,.113),m.iron)
            v.box((2.187,-1.281,8.84),(1.85,2.846,.096),m.eave)
            for dis in (1.6,5.83):
                v.cyl((dis,-2.52,0),(dis,-2.52,6.34),.055,m.iron,6)
            for x in (8.1,10.21):outlet(s,v,m,x,3.18)
        else:
            n=max(2,round(l/3.23))
            for k in range(n):
                x=(k+.5)*l/n
                for f in range(4):
                    window(v,m,r,x,.818+f*3.07,1.843,1.673,n=3,dark=f%2==0,guard=f==0)
                    if f and r.random()<.34:outlet(s,v,m,x+.51,.336+f*3.07)
    # Low brick wall, ornamental ironwork and steel boom across the gate.
    u=s.batch('荷清路  05  /  院墙与门房')
    wall=[(-7.381,90.74),(3.943,91.122),(8.24,116.15),(8.81,125.671),(-3.61,125.31)]
    s.block([(-3.,90.64),(3.91,91.14),(8.74,125.37),(-5.23,125.412),(-9.634,100.)])
    g=poly([(-5.672,90.366),(3.96,90.479),(9.313,125.681),(-4.81,125.325),(-8.883,113.8),(-8.525,100.15)])
    paint(u,g,.104,m.side,m.cap,base=-.04)
    for a,d in zip(wall,wall[1:]):
        v=u.local((*a,0),atan2(d[1]-a[1],d[0]-a[0]));l=dist(a,d)
        v.box((l*.5,0,.336),(l,.25,.706),m.base)
        for k in range(ceil(l/.15)):
            v.box((k*l/ceil(l/.15),0,1.261),(.024,.055,1.182),m.gate)
        for z in (.742,1.633):v.box((l*.5,0,z),(l,.078,.05),m.gate)
        for k in range(ceil(l/3.11)):
            v.box((k*l/ceil(l/3.11),0,.946),(.101,.111,1.916),m.black)
        if l>12:
            v.box((l*.5,-.134,.997),(l-.284,.051,.862),m.wine)
            v.text('文明养犬   垃圾分类   美好家园   共同维护',(l*.5,-.184,.997),.443,m.signwhite,width=16.36,depth=.026)
    for x,y in [(-4.6,95.311),(-3.21,101.11),(1.73,112.08),(2.3,121.84)]:s.tree((x,y,.105),8.7+r.uniform(-.853,1.15),'plane')
    for x,y,angle in [(7.242,128.314,pi*.5),(-7.905,76.804,pi*.5)]:
        v=u.local((x,y,0),angle)
        v.box((0,0,1.619),(3.133,3.531,3.364),m.sand)
        v.box((0,0,3.364),(3.633,3.943,.194),m.coal)
        s.block([v.xyz((a,d,0))[:2] for a,d in [(-1.7,-1.85),(1.7,-1.85),(1.7,1.85),(-1.7,1.85)]])
        window(v.local((0,-1.781,0)),m,r,-.491,1.13,1.705,1.432)
        line(v,m.black,.961,-1.797,1.285,.865,2.443,.084)
        line(v,m.reflect,.961,-1.843,1.794,.713,1.143,.052)
        v.box((1.966,-1.156,.601),(.367,.414,1.237),m.yellow)
        v.box((4.292,-1.156,1.108),(4.501,.078,.113),m.frame)
        for j in range(9):v.box((2.32+j*.474,-1.156,1.108),(.182,.084,.117),m.stop)
    # The north-facing service lane remains passable through the boom.
    for x,y,z in [(-4.58,65.32,.119),(-6.34,55.353,.118),(-16.17,36.21,.122)]:
        s.tree((x,y,z),r.uniform(7.8,10.55),'sophora')

def build(s):
    m=palette(s);r=random.Random(79119)
    hotel(s,m,r)
    court(s,m,r)
