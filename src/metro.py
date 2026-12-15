"""Wudaokou on Line 13: the wave hall, railway and two six-car ZBM15 trains.

build(scene) populates independent editable meshes and motion curves using the
city mesh API. Coordinates are metres in the shared east/north frame. train_pose
uses the exact same functions as the animation. No image, driver or live GIS
dependency. Geometry references and the limits of the reconstruction are
described in research/metro/notes.md.
"""
from math import pi, sin, cos, atan, atan2, hypot, ceil
from bisect import bisect_right
from types import SimpleNamespace

ORIGIN = (55.90, -47.60)             # centre of roof from aerial imagery
ROT = atan(.032)
C, S = cos(ROT), sin(ROT)
ROAD = 3.10                          # Chengfu Rd axis, in station-local metres
RAIL = 6.24                          # railhead, shared vertical datum
PLAT = RAIL + 1.10
AXLE = 2.05                          # lateral offset of each running line
RIM = AXLE + 1.475
END = 69.60
CAR = 19.68
CAR_Y = tuple((2.5 - i) * CAR for i in range(6))
DOORS = (-6.63, -2.21, 2.21, 6.63)
MOTION = ((706, 1105, -1), (505, 961, 1))    # arrive, leave, compass sign
# Midway between the two OSM running lines, adjusted within the station to
# match aerial imagery. Keep the straight platform tangent; blend arcs using
# cubic Hermite interpolation on approach to Zhichun Lu and Dashiqiao.
_CONTROL = [
    (-1800.,235.7),(-1716.,224.8),(-1639.,212.7),(-1559.,198.0),
    (-1474.,183.6),(-1344.,170.9),(-903.,110.2),(-827.,100.2),
    (-729.,87.8),(-680.,82.),(-596.,74.6),
    (-440.,ORIGIN[0]-( -440.-ORIGIN[1])*.032),
    (365.,ORIGIN[0]-(365.-ORIGIN[1])*.032),
    (669.,35.3),(1006.,25.8),(1148.,18.8),(1236.,14.85),(1330.,11.65),
    (1442.,7.36),(1501.,3.66),(1547.,-.28),(1599.,-9.),(1648.,-22.6),
    (1693.,-37.7),(1731.,-53.8),(1780.,-77.8),(1825.,-104.),
    (1860.,-126.2)
]
_Y = [p[0] for p in _CONTROL]
def _slope(i):
    a,x = _CONTROL[max(0,i-1)]
    b,y = _CONTROL[min(len(_Y)-1,i+1)]
    return -.032 if _Y[i] in (-440.,365.) else (y-x)/(b-a)
_D = [_slope(i) for i in range(len(_Y))]


def _axis(y):
    """World x and direction of the alignment at world northing y."""
    i = max(0,min(len(_Y)-2,bisect_right(_Y,y)-1))
    y0,x0 = _CONTROL[i]
    y1,x1 = _CONTROL[i+1]
    d = y1-y0
    t = (y-y0)/d
    v0,v1 = _D[i],_D[i+1]
    a = v0+v1-2*(x1-x0)/d
    b = (x1-x0)/d - v0 - a
    x = x0 + d*t*(v0+t*(b+t*a))
    return x, -atan(v0+t*(2*b+t*3*a))


def _world(x,y,z=0.):
    return (ORIGIN[0]+x*C-y*S, ORIGIN[1]+x*S+y*C, z)


def _speed_integral(t):
    """Distance from the stopping point at t seconds, with a cruise plateau."""
    t = max(0.,t)
    a,v = .82,17.0
    return .5*a*t*t if t < v/a else v*(t-.5*v/a)


def train_pose(frame, train=0, car=0):
    """Return ((east, north, rail_z), yaw) of the car centre at 24 fps.

    train 0 is southbound, train 1 northbound. Cars numbered 0..5 from
    the leading cab. Yaw rotates local +Y forward. The cab face is 9.5 m
    ahead of car 0's centre. Frame numbers start at 1 and may be floats.
    """
    arrive,leave,d = MOTION[train]
    station_offset = (_speed_integral((frame-leave)/24)
                      -_speed_integral((arrive-frame)/24))
    y = ORIGIN[1] + d*(station_offset+CAR_Y[car])*C
    x,r = _axis(y)
    return ((x+AXLE*d*cos(r), y+AXLE*d*sin(r), RAIL), r+(pi if d<0 else 0.))


def _door_open(f,train):
    start,stop,_ = MOTION[train]
    u = max(0., min(1.,(f-start-16)/36,(stop-f-36)/36))
    return u*u*(3-2*u)


def _car_keys(train,car,door=0):
    """The platform side of each B-type car is always local +X."""
    arr,dep,_ = MOTION[train]
    frames = {1,1440,arr,dep}
    frames.update(range(1,arr,6))
    frames.update(range(dep,1441,6))
    if door:
        frames.update(range(arr+16,arr+53,3))
        frames.update(range(dep-72,dep-35,3))
    for f in sorted(frames):
        (x,y,z),r = train_pose(f,train,car)
        amount=_door_open(f,train)
        off=.667*door*max(0.,(amount*14.-1.)/13.)
        inward=.086*bool(door)*min(1.,amount*14.)
        yield (f,(x-off*sin(r)-inward*cos(r), y+off*cos(r)-inward*sin(r),z),r)


def _materials(s):
    def add(name,col,rough=.52,metal=0,emit=0,kind='plain'):
        return s.mat('13 · '+name,col,rough=rough,metal=metal,emit=emit,kind=kind)
    def lamp(name,col,pow):
        return add(name,col,.32,.0,pow,'signal' if name in ('点阵红','信号绿') else 'light')
    return SimpleNamespace(
        wet=add('深色幕墙胶条','#273136',.54),
        basalt=add('花岗岩勒脚','#656969',.44,kind='stone'),
        ivory=add('站房罩面','#c5c2bb',.55,.11,kind='metal'),
        gold=add('端厅钛板','#858271',.41,.32,kind='metal'),
        fascia=add('银铝幕墙','#aeb1b3',.38,.52,kind='metal'),
        silver=add('磨砂不锈钢','#aeb5b7',.29,.75,kind='metal'),
        joint=add('分格','#5b5f62',.65,.22),
        dark=add('焦炭','#15191e',.45,.16),
        roof=add('白铝板屋面','#d3d2c9',.48,.46,kind='metal'),
        fin=add('立边咬合','#9c9e9d',.5,.5),
        roofglass=add('采光天窗','#7c929b',.23,.42,kind='clear'),
        post=add('立柱烤漆','#e4dfc9',.32,.34,kind='paint'),
        concrete=add('站桥混凝土','#b8b7b2',.73,kind='concrete'),
        cast=add('高架清水混凝土','#85847d',.79,kind='concrete'),
        tie=add('轨枕','#736d60',.8,kind='concrete'),
        ballast=add('道床','#453f39',.85,kind='stone'),
        rust=add('轨腰氧化层','#9f6439',.69,.34,kind='weathered'),
        worn=add('轨顶抛光面','#aeb5b7',.22,.79),
        shield=add('吸声板','#94a9b4',.43,.54,kind='metal'),
        acoustic=add('冷弯镀锌板','#8ba5af',.48,.43,kind='weathered'),
        rib=add('隔声罩边梁','#9aadb5',.39,.61,kind='metal'),
        rod=add('红棕拉杆','#754239',.42,.58,kind='weathered'),
        cyan=add('防护栏基座','#365d85',.48,.31,kind='paint'),
        clear=add('站台通透夹胶玻璃','#83abb4',.1,.08,kind='clear'),
        wall=add('窗洞','#28373c',.14,.4,kind='glass'),
        door=add('门扇安全玻璃','#74908e',.13,.1,kind='clear'),
        blue=add('珐琅蓝底','#16366b',.38,.29,kind='paint'),
        ink=add('墨黑丝印','#111920',.41,.10),
        white=add('搪瓷白','#e1dfd8',.36,.22,kind='paint'),
        paper=add('站台指示灯箱','#f5f4ea',.34,.0,.14,'light'),
        green=add('指路标牌','#00614c',.36,.15),
        orange=add('站台警示橙','#f08022',.47,.23),
        magenta=add('闸机挡板','#9c2336',.35,.15),
        ceramic=add('水磨石','#b9b4aa',.34,kind='stone'),
        granite=add('地面色带','#96958c',.40,kind='stone'),
        rubber=add('防滑条','#303437',.63),
        yellow=add('盲道','#d9ae47',.5,kind='paint'),
        yellow13=add('地铁十三号线黄','#ebbc29',.41,.16,kind='paint'),
        black=add('消光黑','#0c1013',.59),
        lamp=lamp('站厅白炽灯','#ffecd2',4.2),
        tube=lamp('站台日光灯','#fff9ed',4.7),
        led=lamp('点阵红','#ff3b14',6.25),
        go=lamp('信号绿','#31ed90',3.9),
        tail=lamp('尾灯','#e9230c',3.1),
        redlight=lamp('红色灯条','#ff2810',8.4),
        head=lamp('投射灯内芯','#deebff',6.3),
        marker=add('示廓条','#c72c23',.225,.075,.22,'signal'),
        console=add('驾驶台','#d6dfe9',.38,.14,.28,'signal'),
        bulkhead=add('驾驶室隔板','#91a4b8',.43,.12,.29,'signal'),
        saloon=lamp('客室日光灯','#e8f6ff',9.15),
        carglass=add('司机室夹胶玻璃','#54789d',.092,.12,kind='cabglass'),
        lens=add('烟灰灯罩','#161d28',.11,.28,kind='lacquer'),
        gear=add('车端铸件','#73655a',.56,.62,kind='weathered'),
        brown=add('车底锁扣','#b77e3e',.71,.45,kind='weathered'),
        trackbed=add('道床修补','#857b6e',.79,.08,kind='weathered'),
        trackcover=add('白色防护罩','#e8dac7',.57,.11,kind='weathered'),
        fastener=add('锈蚀扣件','#92542a',.61,.43,kind='weathered'),
        steelplate=add('检修盖板','#817c71',.51,.41,kind='weathered'),
        body=add('列车珠光白','#f9fafc',.205,.19,kind='lacquer'),
        train=add('列车亮铬黄','#ffdc0d',.225,.075,kind='lacquer'),
        trainlogo=add('北京字标','#da3921',.36,.17),
        windshield=add('驾驶室玻璃','#26374c',.105,.43,kind='lacquer'),
        cab=add('前脸石墨黑','#11161e',.133,.33,kind='lacquer'),
        glass=add('客室玻璃','#496976',.081,.12,kind='clear'),
        band=add('门窗色带','#22262a',.20,.37,kind='paint'),
        seat=add('蓝色客室座椅','#8fc5f4',.208,.097,.112,'lacquer'),
        priority=add('黄色优先座','#ffcb0a',.225,.078,.104,'lacquer'),
        handle=add('蓝色拉环','#84bcec',.259,.055,.097,'lacquer'),
        interior=add('白色客室衬板','#e0e5ec',.295,.085,.24,'signal'),
        floor=add('客室地胶','#73797f',.24,.118,.073,'paint'),
        axle=add('轮轴及悬架','#4e5157',.57,.48,kind='weathered'),
        case=add('箱盖','#697278',.46,.48,kind='metal'),
        grid=add('压花钢板','#5f6664',.64,.37,kind='metal'),
        red=add('标志红','#ca2419',.41,.14),
        span=add('跨街梁浅色饰板','#edeae5',.539,.08,kind='plaster'),
        flange=add('隔声罩内翼缘','#b3c2c1',.48,.328,kind='metal'),
    )


def _strip(b,points,shape,materials,ends=False,closed=False):
    """Extrude an (x,z) cross-section on the bend, reusing cross-section vertices.

    points contains (axis x, axis y, sin yaw, cos yaw) samples in travel order.
    Counterclockwise x,z section gives outward-facing closed surfaces.
    """
    n, count = len(shape),len(points)
    verts = [(x+dx*c,y+dx*s,z+(offset[0] if offset else 0.))
             for x,y,s,c,*offset in points for dx,z in shape]
    edges = range(n if closed else n-1)
    faces=[]; mats=[]
    many = isinstance(materials,(list,tuple))
    for j in range(count-1):
        u = j*n
        for k in edges:
            a,f = u+k,u+(k+1)%n
            faces.append((a,a+n,f+n,f))
            if many: mats.append(materials[k])
    if ends:
        faces.extend((tuple(range(n)),tuple(range(n*count-1,n*(count-1)-1,-1))))
        if many: mats.extend([materials[0]]*2)
    b.mesh(verts,faces,mats if many else materials)


def _loft(b,shape,y0,y1,materials,ends=True,closed=True):
    _strip(b,[(0,y0,0,1),(0,y1,0,1)],shape,materials,ends,closed)


def _samples(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def _panel(b,x,y,z,w,h,m):
    """Flat front facing -Y in a batch local frame."""
    b.face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),
            (x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],m)


def _lightbox(b,p,m,width,height,depth=.08):
    x,y,z=p
    b.box((x,y,z),(width,depth,height),m.silver)
    _panel(b,x,y-depth/2-.004,z,width-.04,height-.04,m.paper)


def _logo(b,x,y,z,r,m):
    """Raised Beijing subway roundel, facing -Y."""
    def p(x1,z1): return (x+x1*r,y,z+z1*r)
    for a,c in ((.17*pi,1.90*pi),):
        t=_samples(a,c,28)
        for lo,hi in zip(t,t[1:]):
            b.face([p(cos(lo),sin(lo)),p(cos(hi),sin(hi)),
                    p(.79*cos(hi),.79*sin(hi)),p(.79*cos(lo),.79*sin(lo))],m)
    for x1,z1,w,h in [(-.43,0,.17,1.07),(-.105,.46,.79,.17),
                      (-.105,-.46,.79,.17),(.25,0,.19,1.07),
                      (.57,-.09,.83,.18)]:
        _panel(b,x+x1*r,y-.004,z+z1*r,w*r,h*r,m)


def _station_sign(b,x,y,z,m):
    b.box((x,y,z),(4.47,.20,1.02),m.ink)
    b.box((x,y-.011,z),(4.39,.21,.964),m.blue)
    b.cyl((x-1.57,y-.112,z),(x-1.57,y-.144,z),.71,m.blue,40)
    _logo(b,x-1.57,y-.154,z,.665,m.paper)
    b.text('地铁五道口站',(x+.39,y-.150,z+.117),.297,m.paper,width=2.18)
    b.text('WUDAOKOU  Station',(x+.39,y-.150,z-.185),.117,m.paper,width=2.00,bold=False)
    _panel(b,x+1.976,y-.127,z,.435,.902,m.yellow13)
    b.text('13',(x+1.976,y-.15,z+.054),.336,m.ink,width=.331)
    for p in (-1.7,0.,1.7):
        b.beam((x+p,y+.044,z+.42),(x+p,y-.29,z+.66),.043,.041,m.joint)
        b.box((x+p,y-.29,z+.658),(.133,.096,.091),m.silver)
        b.box((x+p,y-.29,z+.609),(.095,.067,.016),m.lamp)


def _railings(b,x0,x1,y,z,m):
    """Interlocking U-profile city guardrail with base shoes."""
    spans = ceil((x1-x0)/2.65)
    for i,x in enumerate(_samples(x0,x1,spans)):
        b.box((x,y,z+.51),(.072,.07,1.02),m.white)
        b.box((x,y,z+.05),(.19,.29,.10),m.basalt)
        if i==spans: continue
        gap = (x1-x0)/spans
        for h in (.14,.66):
            b.box((x+gap/2,y,z+h),(gap,.032,.032),m.white)
        for j in range(9):
            px = x+gap*(j+.5)/9
            t = gap/9*.40
            b.box((px-t,y,z+.49),(.023,.023,.78),m.white)
            b.box((px+t,y,z+.49),(.023,.023,.78),m.white)
            for k in (-1,1):
                b.beam((px+t*k,y,z+.88),(px+.55*t*k,y,z+.944),.026,.025,m.white)
            b.box((px,y,z+.944),(1.1*t,.025,.025),m.white)


# ---- Elevated alignment --------------------------------------------------

def _grade(y):
    # Open ballasted northern continuation descends beyond the viaduct.
    k = max(0.,min(1.,(y-1282.)/312.))
    return -5.26*k*k*(3-2*k)


def _point(y):
    x,r = _axis(y)
    return x,y,sin(r),cos(r),_grade(y)


def _local_rail(b,y):
    x,r = _axis(y)
    return b.local((x,y,_grade(y)),r)


def _spine(a,b):
    # Exactly straight between -440 and 365; 5 m chords in distant curves.
    edges = sorted({a,b,*(y for y in _Y if a<y<b)})
    pts=[]
    for u,v in zip(edges,edges[1:]):
        step=48 if -440 <= u < 365 else 6. if u>1350 or u < -580 else 18.
        pts.extend(_samples(u,v,max(1,ceil((v-u)/step)))[:-1])
    return [_point(y) for y in pts+[b]]


def _pier_pair(s,b,m):
    """The public garden extends right through the paired pier legs."""
    for d in (-1,1):
        x=d*1.765
        b.box((x,0,.19),(1.364,1.81,.76),m.cast)
        b.box((x,0,2.084),(1.27,1.73,4.336),m.concrete)
        b.box((x,0,4.246),(1.386,1.816,.36),m.cast)
        b.box((x,0,4.49),(1.29,1.514,.17),m.rubber)
        b.cyl((2.472*d,.484,.042),(2.472*d,.484,4.413),.071,m.fascia,8)
        b.cyl((2.472*d,.484,4.413),(2.982*d,.484,4.80),.071,m.fascia,8)
        for z in (.54,2.64,4.12):
            b.cyl((2.472*d,.484,z),(2.472*d,.484,z+.043),.081,m.joint,8)
        s.block([b.xyz((x+u,v,0))[:2] for u,v in
                 ((-.735,-.94),(.735,-.94),(.735,.94),(-.735,.94))],.082)
    b.box((0,0,3.654),(2.29,1.693,1.002),m.concrete)


def _deck(s,m):
    b = s.batch('13.01 · 简支箱梁 / Viaduct')
    pts = _spine(-1800.,1330.)
    _strip(b,pts,[(-3.11,4.56),(3.11,4.56),(3.64,5.17),(5.08,5.32),
                  (5.08,5.63),(-5.08,5.63),(-5.08,5.32),(-3.64,5.17)],
           m.cast,True,True)
    for d in (-1,1):
        x = d*4.97
        _strip(b,pts,[(x-.14,5.35),(x+.14,5.35),(x+.14,5.78),(x-.14,5.78)],
               m.concrete,True,True)
    # Tail on an embankment. A variable base intersects the actual ground
    # across the entire width rather than hanging as a beam with no piers.
    pts = _spine(1330.,1860.)
    verts=[];faces=[]
    for j,(x,y,sn,cs,z) in enumerate(pts):
        for dx,dz in ((-6.15,-.17),(-5.11,5.63+z),(5.11,5.63+z),(6.15,-.17)):
            verts.append((x+dx*cs,y+dx*sn,dz))
        if j:
            i=4*j
            for k in range(3):
                t=i+k
                faces.append((t-4,t-3,t+1,t))
    faces.extend(((3,2,1,0),tuple(range(len(verts)-4,len(verts)))))
    b.mesh(verts,faces,m.cast)
    # Structural spans chosen between the surface road and greenway envelopes.
    median = -784.45
    pier_ranges = [(-1789,-1280),(-1239,-844),(-821,-821),(median,median),
                   (-723,-605),(-558,-324),(-267,-127),(32,223),(270,275),
                   (321,491),(537,610),(663,761),(828,1127),(1185,1328)]
    for start,stop in pier_ranges:
        stations=[start] if stop-start<8 else _samples(start,stop,ceil((stop-start)/29.5))
        for y in stations:
            local = _local_rail(b,y)
            if 31.<y<611. or -270.<y<-122.:
                _pier_pair(s,local,m)
                for side in (-1,1):
                    local.box((side*4.971,0,5.51),(.32,.055,.50),m.joint)
                continue
            # Narrow skew pier in the 1.65 m Fourth Ring median. Both
            # stem and footing are kept clear of the full road polygons.
            center = y == median
            base_y,stem_y = (1.12,.86) if center else (2.43,1.85)
            stem = b.local((_axis(y)[0],y,_grade(y)),atan(.06052)) if center else local
            stem.box((0,0,.19),(3.24,base_y,.84),m.cast)
            stem.box((0,0,1.96),(2.42,stem_y,4.03),m.cast)
            for side in (-1,1):
                stem.box((1.22*side,0,1.99),(.10,.79*stem_y,3.89),m.concrete)
                local.box((1.69*side,0,4.49),(1.31,1.54,.17),m.rubber)
                stem.cyl((1.19*side,.48*stem_y,.23),(1.19*side,.48*stem_y,4.28),.083,m.fascia,7)
            _loft(local,[(-1.21,3.15),(1.21,3.15),(3.08,4.04),
                         (3.08,4.42),(-3.08,4.42),(-3.08,4.04)],-1.06,1.06,m.cast)
            half = .5*base_y+.025
            s.block([stem.xyz((u,v,0))[:2] for u,v in
                     ((-1.65,-half),(1.65,-half),(1.65,half),(-1.65,half))],.2)
            # Expansion joints and underside rib on each side of the deck.
            for side in (-1,1):
                local.box((side*4.971,0,5.51),(.32,.055,.50),m.joint)
    # Longer spans over Fourth Ring, Shuangqing and Qinghua East roads.
    for y0,y1 in ((-821,median),(median,-723.),(610,663),(761,828)):
        pts=_spine(y0,y1)
        for d in (-1,1):
            x=d*4.52
            _strip(b,pts,[(x-.15,4.96),(x+.15,4.96),(x+.15,5.35),(x-.15,5.35)],m.joint,True,True)
            for y in _samples(y0,y1,ceil((y1-y0)/4.)):
                local=_local_rail(b,y)
                local.box((x,0,5.11),(.35,.14,.45),m.silver)


def _track(s,m):
    b = s.batch('13.02 · 道床、钢轨与第三轨 / Rails')
    pts = _spine(-1800.,1860.)
    _strip(b,pts,[(-3.56,5.61),(3.56,5.61),(3.42,5.84),(-3.42,5.84)],
           m.ballast,True,True)
    for d in (-1,1):
        for t in (-1,1):
            x = d*AXLE + t*.7175
            # Twin concrete runners continue through the station; those
            # under the acoustic canopy follow the grade and curved alignment.
            _strip(b,pts,[(x-.224,5.813),(x+.224,5.813),(x+.191,6.006),
                          (x+.178,6.021),(x-.178,6.021),(x-.191,6.006)],
                   m.trackbed,True,True)
            shape=[(x-.07,6.056),(x+.07,6.056),(x+.047,6.082),
                   (x+.018,6.099),(x+.018,6.173),(x+.035,6.19),
                   (x+.036,6.22),(x+.031,6.233),(x+.022,RAIL),
                   (x-.022,RAIL),(x-.031,6.233),(x-.036,6.22),
                   (x-.035,6.19),(x-.018,6.173),(x-.018,6.099),(x-.047,6.082)]
            _strip(b,pts,shape,[m.rust]*6+[m.gear]+[m.worn]*3+[m.gear]+[m.rust]*5,True,True)
        # The channel between plinths is a shallow concrete drainage trough.
        x=d*AXLE
        _strip(b,pts,[(x-.541,5.835),(x+.541,5.835),(x+.535,5.894),
                      (x+.465,5.894),(x+.426,5.87),(x-.426,5.87),
                      (x-.465,5.894),(x-.535,5.894)],m.tie,True,True)
        x=d*.91
        arch=[(x+.149*cos(t),6.182+.147*sin(t)) for t in _samples(0,pi,8)]
        _strip(b,pts,[(x-.149,6.005),(x+.149,6.005)]+arch,
               [m.gear,m.trackcover]+[m.trackcover]*8+[m.trackcover],True,True)
    # Sleepers use full 3D edges on the camera approaches, simpler visible
    # upper faces in the outer acoustic galleries.
    for y0,y1,step in [(-1799,-400,1.30),(-400,370,.655),(370,1859,1.30)]:
        b = s.batch(f'13.03 · 轨枕 / Sleepers {y0:+d}')
        for j,y in enumerate(_samples(y0,y1,ceil((y1-y0)/step))[:-1]):
            a = _local_rail(b,y)
            if -400 <= y < 370:
                for d in (-1,1):
                    if -188.<y<-106. or 10.<y<113.:
                        for t in (-1,1):
                            a.box((d*AXLE+t*.7175,0,5.938),(.424,.328,.202),m.trackbed)
                    else:a.box((d*AXLE,0,5.94),(2.61,.215,.235),m.tie)
                    if j%4==0:
                        a.box((d*.91,.23,6.216),(.229,.039,.22),m.fin)
                if j%2==0:a.box((0,0,5.991),(1.61,.038,.055),m.rust)
            else:
                a.box((0,0,5.94),(6.69,.235,.235),m.tie)


def _acoustic_frame(local,arc,amount,m):
    """Rolled arch rib with a broad inner flange and recessed web.

    The arc follows the existing gallery skin. The two inclined web faces
    carry a shadow line without fine, high-contrast strips in the distance.
    """
    verts=[]; faces=[]; mats=[]; inner=[]
    reach=.088+.091*amount
    half=.063+.058*amount
    # (projection towards the tracks, longitudinal offset, surface beyond)
    profile=((reach,-half,m.flange),(reach,half,m.rib),
             (reach-.031,half,m.shield),(reach-.031,.038,m.rib),
             (-.047,.038,m.rib),(-.047,-.038,m.rib),
             (reach-.031,-.038,m.shield),(reach-.031,-half,m.rib))
    n=len(profile)
    for i,(x,z) in enumerate(arc):
        # The lower posts meet the existing concrete kerb at its full height.
        u=x/5.02**2
        v=max(z-9.12,0.)/2.82**2
        length=hypot(u,v)
        u/=length;v/=length
        inner.append((x-reach*u,z-reach*v))
        for j,(r,w,material) in enumerate(profile):
            verts.append((x-r*u,w,z-r*v))
            if i:
                a=(i-1)*n+j; b=(i-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
                mats.append(material)
    local.mesh(verts,faces,mats)
    return inner,half


def _sound(s,m):
    b = s.batch('13.04 · 桥侧步道与声屏 / Service walk')
    for y0,y1 in ((-1800.,ORIGIN[1]-C*END),(ORIGIN[1]+C*END,1330.)):
        pts=_spine(y0,y1)
        for side in (-1,1):
            x=side*4.33
            _strip(b,pts,[(x-.69,5.64),(x+.69,5.64),(x+.69,6.18),(x-.69,6.18)],
                   [m.joint,m.case,m.grid,m.case],True,True)
            x=side*5.04
            _strip(b,pts,[(x-.085,5.48),(x+.085,5.48),(x+.085,6.83),(x-.085,6.83)],
                   [m.joint,m.shield,m.ivory,m.shield],True,True)
            x=side*5.14
            _strip(b,pts,[(x-.025,6.12),(x+.025,6.12),(x+.025,6.38),(x-.025,6.38)],
                   m.cyan,True,True)
    # Clear windows immediately outside each end, taller opaque sound screen
    # on one side of the southern approach. Leave the alignment open above.
    for y0,y1 in ((-164.,ORIGIN[1]-C*END),(ORIGIN[1]+C*END,74.0)):
        for d in (-1,1):
            x=d*5.04
            top=9.29 if d<0 and y1<0 else 8.05
            pts=_spine(y0,y1)
            _strip(b,pts,[(x,6.82),(x,top)],m.clear)
            # Slatted galvanized parapet returns behind the service walkway.
            for z in (6.31,6.47,6.63,6.785):
                t=d*4.942
                _strip(b,pts,[(t-.014,z-.014),(t+.014,z-.014),
                             (t+.014,z+.014),(t-.014,z+.014)],m.rib,True,True)
            t=d*4.947
            _strip(b,pts,[(t-.014,6.204),(t+.014,6.204),
                          (t+.014,6.294),(t-.014,6.294)],m.cyan,True,True)
            for y in _samples(y0,y1,ceil((y1-y0)/2.0)):
                a=_local_rail(b,y)
                a.box((x,0,6.12+(top-6.12)/2),(.088,.079,top-6.12),m.silver)
                if top>9:
                    a.beam((x,0,top),(x-d*.47,0,top+.33),.077,.075,m.silver)
            for z in (6.84,top):
                _strip(b,pts,[(x-.035,z-.035),(x+.035,z-.035),(x+.035,z+.035),
                              (x-.035,z+.035)],m.silver,True,True)
            if top>9:
                _strip(b,pts,[(x,8.96),(x,top),(x-d*.47,top+.33)],m.shield)
            for y in ([y1-4.,y0+5.] if y1<0 else [y1-2.8] if d>0 else [y1-.67]):
                a=_local_rail(b,y)
                x1=4.02*d
                a.cyl((x1,0,6.17),(x1,0,10.34),.048,m.post,9)
                a.beam((x1,0,10.34),(x1-d*.73,0,10.51),.079,.083,m.post)
                a.box((x1-d*.69,0,10.49),(.49,.20,.09),m.silver)
                a.box((x1-d*.69,0,10.44),(.39,.17,.017),m.tube)
    # Blue-grey galleries. The foreground mouth is fully sectioned;
    # progressively wider rib spacing keeps the distant spans lightweight.
    for y0,y1 in ((-1737.,-1191.),(-704.,-164.),(74.,1236.)):
        b=s.batch(f'13.05 · 弧形隔声罩 / Acoustic arc {int(y0):+d}')
        pts=_spine(y0,y1)
        arc = [(-5.02,6.82),(-5.02,9.12)]+[
            (5.02*sin(t),9.12+2.82*cos(t)) for t in _samples(-pi/2,pi/2,16)[1:]
        ]+[(5.02,6.82)]
        _strip(b,pts,arc,[m.shield,m.shield]+[m.acoustic]*4+
               [m.roofglass]*6+[m.acoustic]*4+[m.shield,m.shield])
        for d in (-1,1):
            for z in (7.37,8.89):
                x=d*5.05
                _strip(b,pts,[(x-.04,z-.04),(x+.04,z-.04),
                              (x+.04,z+.04),(x-.04,z+.04)],m.fascia,True,True)
        for edge in (y0,y1):
            local=_local_rail(b,edge)
            inner=[(x*.964,9.12+(z-9.12)*.934) for x,z in arc]
            _loft(local,(arc+inner[::-1])[::-1],-.13,.13,m.rib)
            if edge in (74.,-164.):
                # Segmented outer flashing and an aluminium lip on the broad
                # flanged edge seen from each exposed section of track.
                d=-1 if edge>0 else 1
                for j,((x,z),(v,h)) in enumerate(zip(arc,inner)):
                    local.beam((x,.157*d,z),(v,.157*d,h),.021,.024,m.gear)
                    for k in (.166,.833):
                        u,w=x+(v-x)*k,z+(h-z)*k
                        local.cyl((u,.152*d,w),(u,.175*d,w),.012,m.silver,6)
                    if j:
                        x0,z0=arc[j-1]
                        v0,h0=inner[j-1]
                        local.beam((x0,.133*d,z0),(x,.133*d,z),.045,.036,m.rib)
                        local.beam((v0,.133*d,h0),(v,.133*d,h),.036,.042,m.ink)
                        xm,zm=(x0+x)*.5,(z0+z)*.5
                        local.cyl((xm,.055*d,zm),(xm,.055*d,zm+.093),.017,m.fascia,6)
        for t in (-.97,-.47,0,.47,.97):
            x,z=5.02*sin(t),9.12+2.82*cos(t)
            _strip(b,pts,[(x-.04,z-.06),(x+.04,z-.06),
                          (x+.04,z+.06),(x-.04,z+.06)],m.fascia,True,True)
        # Structural ribs, with three actual bearing surfaces per segment.
        y=y0
        while y < y1-1.:
            y += 2.14 if abs(y+45)<270. else 4.26
            if y>=y1-.24:break
            local=_local_rail(b,y)
            # Only the two approaches have foreground flanges. Taper them
            # into the distant, continuous arch without changing rib spacing.
            distance=min(abs(y-74.),abs(y+164.))
            if distance<114.:
                amount=min(1.,(114.-distance)/57.)
                inner,half=_acoustic_frame(local,arc,amount,m)
                if distance<60.:
                    d=-1 if y>0 else 1
                    for j in (2,5,8,11,14,16):
                        x,z=inner[j]
                        u,h=inner[j+1]
                        mid=(.75*x+.25*u,.75*z+.25*h)
                        local.beam((x,d*half,z),(.56*x+.44*u,d*half,.56*z+.44*h),
                                   .039,.041,m.rib)
                        local.cyl((mid[0],d*(half+.017),mid[1]),
                                  (mid[0],d*(half+.037),mid[1]),.018,m.gear,6)
                    for d in (-1,1):
                        local.box((d*4.864,0,8.937),(.191,.174,.312),m.acoustic)
                        local.box((d*4.818,0,8.079),(.117,.122,1.544),m.rib)
                continue
            inner=[(x*.984,9.12+(z-9.12)*.968) for x,z in arc]
            outer=[(x*1.011,9.12+(z-9.12)*1.018) for x,z in arc]
            verts=[(x,dy,z) for (x0,z0),(x1,z1) in zip(inner,outer)
                   for x,dy,z in [(x0,-.045,z0),(x0,.045,z0),(x1,.045,z1),(x1,-.045,z1)]]
            faces=[]
            for i in range(len(arc)-1):
                for j in ((0,1,2,3) if abs(y+45)<270. else (2,3)):
                    p=4*i+j
                    q=4*i+(j+1)%4
                    faces.append((p,p+4,q+4,q))
            local.mesh(verts,faces,m.rib)
    for y0,y1 in ((-1800,-1737),(-1191,-704),(1236,1330)):
        pts=_spine(y0,y1)
        for d in (-1,1):
            x=d*5.04
            _strip(b,pts,[(x,6.83),(x,7.65)],m.clear)
            _strip(b,pts,[(x-.04,7.61),(x+.04,7.61),(x+.04,7.69),
                          (x-.04,7.69)],m.silver,True,True)
            for y in _samples(y0,y1,ceil((y1-y0)/3.5)):
                _local_rail(b,y).box((x,0,7.24),(.095,.06,.87),m.fascia)


# ---- The three undulations of the station hall --------------------------

def _here(s,title):
    return s.batch(title).local((*ORIGIN,0),ROT)


def _reserve(s,x0,x1,y0,y1,pad=.1):
    s.block([_world(x,y)[:2] for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],pad)


def _wave(y):
    v=abs(y)
    k=v/22.2 if v<22.2 else 1+(v-22.2)/30.2
    return 12.51+1.295*cos(pi*k)


def _canopy(s,m):
    b=_here(s,'13.06 · 三波铝板雨棚 / Wave roof')
    skin=_here(s,'13.07 · 点支玻璃与侧厅幕墙 / Clip glazing')
    frame=_here(s,'13.08 · 空间桁架 / Roof frame')
    segments=[(-END,-19.,9.94,18),(-19.,19.,8.08,14),(19.,END,9.94,18)]
    for y0,y1,w,bays in segments:
        ys=_samples(y0,y1,bays*3)
        points=[(0.,y,0.,1.,_wave(y)) for y in ys]
        # Continuous skylight, standing-seam side roof and shadow reveal.
        _strip(b,points,[(-3.04,.09),(3.04,.09)],m.roofglass)
        for x in (-2.43,-1.21,0.,1.21,2.43):
            _strip(b,points,[(x-.029,.018),(x+.029,.018),(x+.029,.12),(x-.029,.12)],
                   m.fin,True,True)
        for d in (-1,1):
            u,v=sorted((d*3.04,d*w))
            section=[(u,-.46),(v,-.46),(v,0),(u,0)]
            _strip(b,points,section,[m.ivory,m.joint,m.roof,m.joint],True,True)
            for x in _samples(u+.13,v-.13,ceil((v-u)/.50)):
                _strip(b,points,[(x-.012,0.),(x-.012,.042),(x+.012,.042),(x+.012,0.)],m.fin)
            x=d*3.06
            _strip(b,points,[(x-.076,-.57),(x+.076,-.57),
                             (x+.076,.16),(x-.076,.16)],m.fascia,True,True)
            x=d*w
            for z in (-.66,.007):
                _strip(b,points,[(x-.052,z-.028),(x+.052,z-.028),
                                 (x+.052,z+.028),(x-.052,z+.028)],m.joint,True,True)
            # Localised dark backing between naturally spaced vertical joints.
            _strip(b,points,[(x,-.66),(x,0)],m.joint)
            for i,(a,c) in enumerate(zip(ys,ys[1:])):
                u,v = _wave(a),_wave(c)
                x1=x+.016*d
                poly=[(x1,a+.013,u-.65),(x1,c-.013,v-.65),
                      (x1,c-.013,v-.01),(x1,a+.013,u-.01)]
                b.face(poly if d>0 else poly[::-1],m.fascia)
                if i%2==0:
                    frame.beam((d*3.31,a,u-.47),(d*(w-.18),a,u-.47),.043,.065,m.fin)
            # Opaque equipment rooms terminate the lateral curtain walls,
            # leaving a complete two-track opening at each end of the station.
            xg=d*(w-.29)
            for i in range(bays):
                a,c=ys[i*3],ys[(i+1)*3]
                opaque=abs((a+c)/2)>55.5
                if y0>0 and i>=bays-(3 if d<0 else 1):continue
                for j in range(i*3,(i+1)*3):
                    f,g=ys[j],ys[j+1]
                    poly=[(xg,f,PLAT),(xg,g,PLAT),(xg,g,_wave(g)-.43),(xg,f,_wave(f)-.43)]
                    skin.face(poly if d>0 else poly[::-1],m.fascia if opaque else m.clear)
                mid=(a+c)*.5
                if opaque:
                    for h in (8.22,9.68,11.12):
                        if h<min(_wave(a),_wave(c))-.45:
                            skin.box((xg+.006*d,mid,h),(.014,c-a,.022),m.joint)
                    if (a<0 and i%2) or (a>0 and d>0 and i in (14,16)):
                        skin.box((xg+.038*d,mid,9.03),(.076,1.23,1.08),m.joint)
                        skin.box((xg+.082*d,mid,9.03),(.018,1.11,.94),m.wall)
                        skin.box((xg+.10*d,mid,9.03),(.036,.062,.94),m.white)
                else:
                    for h in (PLAT+.42,PLAT+2.84):
                        if h < _wave(mid)-.5:
                            skin.cyl((xg-.09*d,mid,h),(xg+.04*d,mid,h),.039,m.silver,7)
                    skin.box((xg,mid,(_wave(mid)+PLAT-.42)/2),(.028,.022,_wave(mid)-PLAT-.42),m.silver)
                if i%2==0:
                    z=_wave(mid)-.501
                    frame.box((d*(w-2.35),mid,z),(1.32,.40,.08),m.silver)
                    frame.box((d*(w-2.35),mid,z-.046),(1.20,.37,.023),m.tube)
                    frame.box((d*(w-.55),mid,z),(.135,.135,.045),m.lamp)
            for y in ys[::3]:
                z=_wave(y)
                if y0>0 and y>END-(3 if d<0 else 1)*(END-19.)/18.+.01:continue
                if abs(y)>55.5:
                    skin.box((xg,y,(z+PLAT-.42)/2),(.063,.020,z-.42-PLAT),m.joint)
                else:
                    skin.box((xg,y,(z+PLAT-.42)/2),(.14,.11,z-.42-PLAT),m.fascia)
                    x=d*(w-.47)
                    frame.cyl((x,y,PLAT),(x,y,z-.44),.127,m.post,12)
                    frame.cyl((x,y,PLAT),(x,y,PLAT+.28),.156,m.silver,10)
                    frame.box((x,y,z-.54),(.38,.37,.19),m.fascia)
            # Platform slab fascia: four aluminium rows on the wings, a slim
            # grey threshold line above the white bridge over Chengfu Road.
            bot=6.79 if w<9. else 5.02
            h=PLAT+.065-bot
            skin.box((xg,(y0+y1)*.5,bot+h/2),(.18,y1-y0,h),m.joint)
            count=ceil((y1-y0)/1.41)
            for i in range(count):
                pitch=(y1-y0)/count
                for row in range(1 if w<9. else 4):
                    dz=h/(1 if w<9. else 4)
                    skin.box((xg+.114*d,y0+(i+.5)*pitch,bot+(row+.5)*dz),
                             (.059,pitch-.023,dz-.022),m.fascia)
        # Cross beams of the translucent central ridge.
        for i,y in enumerate(ys[::3]):
            z=_wave(y)
            frame.box((0,y,z-.006),(6.14,.081,.21),m.post)
            if i%2==0 and z>11.5:
                frame.box((0,y,z-.51),(6.16,.075,.084),m.joint)
                for k in range(8):
                    frame.beam((-3.06+.765*k,y,z-(.45 if k%2 else .09)),
                               (-3.06+.765*(k+1),y,z-(.09 if k%2 else .45)),
                               .037,.057,m.fin)
            for d in (-1,1):
                frame.box((d*(w+3.05)*.5,y,z-.51),(w-3.05,.15,.17),m.fascia)
    for t in (-1,1):
        z=_wave(t*19)
        for d in (-1,1):
            x,y=d*8.93,t*19.
            b.box((x,y,z-.325),(1.91,.115,.65),m.fascia)
            skin.box((x,y+t*.135,(PLAT+z-.50)*.5),(1.92,.028,z-.50-PLAT),m.clear)
            for u in (7.93,8.86,9.74):
                skin.box((d*u,y,(PLAT+z-.50)*.5),(.093,.114,z-.50-PLAT),m.post)
            skin.box((x,y,6.22),(1.85,.16,2.34),m.fascia)
            for u in (5.59,6.18,6.77):
                skin.box((x,y-.081*t,u),(1.85,.014,.024),m.joint)
            x,y=9.60*d,18.78*t
            skin.cyl((x,y,.21),(x,y,10.57),.075,m.post,9)
            for h in (1.03,4.43,6.04,8.62,10.28):
                skin.cyl((x,y,h),(x,y,h+.064),.088,m.silver,8)
        z=_wave(t*END)
        frame.box((0,t*END,z-.244),(19.87,.194,.51),m.fascia)
        frame.box((0,t*END,z+.025),(6.15,.22,.17),m.fin)
        for d in (-1,1):
            y=END if t<0 else END-(3 if d<0 else 1)*(END-19.)/18.
            zh=_wave(y)
            frame.box((d*7.08,t*(y-.21),(PLAT+zh-.31)/2),
                      (5.12,.26,zh-.31-PLAT),m.fascia)
            frame.box((d*6.27,t*(y-.055),8.56),(2.53,.08,1.74),m.wall)
            for x in (5.19,5.97,6.72,7.49):
                frame.box((d*x,t*(y+.003),8.56),(.056,.048,1.82),m.silver)
            frame.box((d*7.00,t*(END-.31),6.22),(5.37,.55,2.20),m.ivory)
            frame.box((d*4.50,t*END,8.80),(.29,.42,3.39),m.joint)
            frame.box((d*4.50,t*END,9.23),(.38,.53,.91),m.dark)
            frame.cyl((d*4.50,t*(END-.28),9.34),(d*4.50,t*(END-.31),9.34),.111,m.go if t==d else m.tail,13)


def _abutment_details(s,m):
    """Return panels and drainage shared by the exposed approach spans."""
    b=s.batch('13.26 · 高架收边和箱梁检修 / Bridge returns')
    for y0,y1 in ((-164.,ORIGIN[1]-C*END),(ORIGIN[1]+C*END,74.)):
        positions=_samples(y0,y1,ceil((y1-y0)/2.0))
        for i,(v0,v1) in enumerate(zip(positions,positions[1:])):
            a=_local_rail(b,(v0+v1)*.5)
            w=(v1-v0)/C
            for d in (-1,1):
                # Shallow folded aluminium rainscreen with a blue course.
                a.box((d*5.143,0,6.063),(.049,w-.042,1.379),m.joint)
                for h in range(5):
                    a.box((d*5.174,0,5.478+.189*h),(.034,w-.061,.172),
                          m.shield if (h+i)%9 else m.rib)
                a.box((d*5.18,0,6.445),(.04,w-.047,.213),m.cyan)
                a.box((d*5.176,0,6.669),(.042,w-.05,.205),m.fascia)
                a.box((d*5.188,-w*.5,6.092),(.046,.043,1.483),m.fin)
                a.box((d*5.142,0.,5.343),(.142,w-.036,.062),m.gear)
                a.box((d*5.146,0.,6.818),(.173,w-.036,.066),m.fascia)
                for z in (5.452,6.713):
                    a.cyl((d*5.207,-w*.5,z),(d*5.226,-w*.5,z),.016,m.rib,6)
                # Cable ladder, a drip edge and the tubes behind the parapet.
                a.box((d*4.354,-w*.5,4.934),(1.08,.047,.049),m.fin)
                for x in (3.848,4.843):
                    a.box((d*x,-w*.5,5.182),(.039,.043,.514),m.grid)
                a.box((d*3.979,0,5.038),(.227,w,.141),m.gear)
                if i%3==0:
                    a.box((d*4.744,0,5.118),(.124,.144,.259),m.case)
        for u,z,r,mat in ((4.322,5.03,.064,m.fascia),(4.563,5.042,.081,m.case),
                          (4.791,5.041,.021,m.gear)):
            for d in (-1,1):
                x,z0=d*u,z
                ring=[(x+r*cos(a*pi/4),z0+r*sin(a*pi/4)) for a in range(8)]
                _strip(b,_spine(y0,y1),ring,mat,True,True)
    # Close-range bridge joints, cable risers and outlets only outside streets.
    for y in [-155.,-127.]+_samples(32.,223.,7)[:4]:
        a=_local_rail(b,y)
        for d in (-1,1):
            a.box((d*5.223,0.,6.064),(.064,.121,1.514),m.gear)
            a.box((d*5.262,0.,6.443),(.031,.108,.233),m.cyan)
            a.box((d*4.364,.048,5.229),(1.496,.118,.112),m.ivory)
            for z in (5.412,5.685,6.257,6.616):
                a.cyl((d*5.251,0.,z),(d*5.273,0.,z),.029,m.silver,6)
            _hose(a,[(d*2.466,.484,4.122),(d*2.693,.484,4.282),
                     (d*3.211,.484,4.381),(d*3.636,.484,4.858),
                     (d*4.321,.484,4.958),(d*4.321,.484,5.069)],.064,m.fin)
            a.box((d*2.564,.486,3.954),(.202,.225,.414),m.gear)
            # Pier noses, chamfered footing and rain line brackets.
            for v in (1.073,2.662,3.844):
                a.box((d*2.452,.483,v),(.194,.221,.047),m.fascia)
            for z in (.585,4.084):
                a.box((d*1.768,0.,z),(1.307,1.764,.049),m.fin)
        a.box((0.,0,4.521),(5.71,.137,.081),m.rubber)
        for side in (-1,1):
            for x in (.387,2.73):
                a.box((side*x,.194,4.508),(.119,.33,.09),m.steelplate)
    # A true line of warm pools underneath the deck, kept away from columns.
    fixtures=[(-167.,1),(-145.,-1),(-131.,1),(-121.,-1),(26.9,1),
              (38.87,-1),(49.372,1),(64.08,-1),(77.85,1),(92.55,-1),
              (105.19,1),(118.505,-1)]
    for y,d in fixtures:
        a=_local_rail(b,y)
        for t in (-1,1):
            u=t*1.825
            a.box((u,0,4.476),(.378,1.268,.171),m.axle)
            a.box((u,0,4.367),(.257,1.096,.071),m.tube)
            for h in (-.338,.338):
                a.box((u,h,4.354),(.305,.029,.088),m.case)
        x=d*1.827
        s.light('桥下步道灯',a.xyz((x,0,4.273)),'#ffedca',45.,
                1.284,'AREA',a.xyz((x-.41*d-.651,.054,.13)))
    # Trackside heads project a little light onto repair lids and rail steel.
    for y,d in ((71.2,1),(73.33,-1),(-159.,-1),(-159.,1)):
        a=_local_rail(b,y)
        x=3.337*d
        s.light('桥面检修灯',a.xyz((x,0,10.355)),'#ebf3ff',28.,
                .409,'AREA',a.xyz((x+.567*d,0.,6.22)))


def _equipment(b,m,x,y,z,w):
    """Outdoor condensers on a pair of unpainted bearers, grille facing +Y."""
    for u in (-1,1):
        b.box((x+u*w*.333,y,z+.077),(.097,.92,.155),m.gear)
    b.box((x,y,z+.847),(w,.759,1.41),m.ivory)
    b.box((x,y,z+1.56),(w+.054,.791,.054),m.fascia)
    for d in (-1,1):
        u=x+d*(w*.5-.037)
        b.box((u,y+.399,z+.839),(.074,.063,1.373),m.fin)
        b.box((u+.041*d,y,z+.825),(.013,.494,.997),m.case)
        for i in range(12):
            b.box((u+.053*d,y,z+.37+.083*i),(.023,.50,.019),m.steelplate)
    b.box((x,y+.384,z+.814),(w-.16,.051,1.307),m.joint)
    for i in range(2):
        h=z+.509+i*.63
        b.cyl((x,y+.394,h),(x,y+.451,h),.299,m.grid,16)
        b.cyl((x,y+.448,h),(x,y+.456,h),.259,m.dark,16)
        b.cyl((x,y+.456,h),(x,y+.484,h),.056,m.case,9)
        for a in (0.,pi*.5,pi,1.5*pi):
            b.beam((x+.05*cos(a),y+.456,h+.05*sin(a)),
                   (x+.218*cos(a+.368),y+.456,h+.218*sin(a+.368)),.013,.079,m.axle)
        for u in range(-5,6):
            dz=.047*u
            r=(.272**2-dz**2)**.5
            b.box((x,y+.484,h+dz),(2*r,.016,.012),m.fascia)
        b.box((x,y+.494,h),(.012,.016,.539),m.fascia)
    b.box((x,y+.421,z+1.487),(w-.24,.024,.036),m.blue)
    for side in (-1,1):
        _hose(b,[(x+side*w*.32,y-.38,z+.409),(x+side*w*.32,y-.508,z+.365),
                 (x+side*w*.32,y-.565,z+.211),(x+side*w*.32,y-.632,z+.119)],
              .025,m.rubber if side<0 else m.fascia)


def _guard(b,m,length):
    """End-of-platform handrail. Local +X follows the rail, Z starts at deck."""
    for i,u in enumerate(_samples(0.,length,ceil(length/1.342))):
        b.box((u,0,.039),(.128,.146,.079),m.gear)
        b.cyl((u,0,.08),(u,0,1.12),.024,m.silver,8)
        if i:
            for h in (.178,.675):
                b.cyl((prev,0,h),(u,0,h),.015,m.silver,6)
            b.beam((prev,0,.18),(u,0,.666),.014,.014,m.grid)
        prev=u
    b.cyl((0,0,1.122),(length,0,1.122),.038,m.silver,8)


def _end_terrace(s,m):
    """Recessed equipment terrace and roof returns on the north abutment.

    The Heqing Road panoramas show the open west side, metal louvres,
    condensers and twin rain leaders. The eastern return is deliberately
    shorter to preserve the two openings visible in east elevation.
    """
    b=_here(s,'13.25 · 北端设备露台 / North service terrace')
    for d in (-1,1):
        y=END-(3 if d<0 else 1)*(END-19.)/18.
        top=_wave(y)
        # Continuous edge rails without encroaching on either track.
        _guard(b.local((d*9.472,y+.067,PLAT),pi/2),m,END-y-.263)
        _guard(b.local((d*4.759,END-.196,PLAT),pi if d<0 else 0),m,4.714)
        b.box((7.06*d,END-.023,7.345),(5.151,.15,.135),m.cast)
        b.box((7.06*d,END+.065,7.437),(5.174,.094,.054),m.silver)
        # Ribbed wall returns behind the louvres with shallow rain flashings.
        for j in range(5):
            x=d*(4.54+j*1.273)
            b.box((x,y-.054,(top+PLAT-.4)*.5),(.034,.093,top-.4-PLAT),m.joint)
        for h in (8.21,9.677,11.119):
            if h<top-.439:b.box((d*7.073,y-.035,h),(5.101,.096,.026),m.joint)
        for x in (5.02,7.543):
            b.box((d*x,y+.035,8.56),(.071,.078,1.822),m.fascia)
        for z in (7.696,9.431):
            b.box((d*6.273,y+.044,z),(2.63,.073,.068),m.silver)
        b.box((d*6.273,y+.146,7.666),(2.704,.382,.055),m.fin)
        b.box((d*6.273,y+.169,9.485),(2.699,.445,.082),m.fascia)
        for u in (-1,1):
            b.beam((d*6.273+1.115*u,y+.103,9.715),
                   (d*6.273+1.115*u,y+.363,9.517),.036,.034,m.grid)
        # Two freestanding cabinets and visible refrigeration coils.
        for j in range(2):
            x=d*(7.797+j*1.13)
            _equipment(b,m,x,y+(.987 if d<0 else 1.039),PLAT,.927)
        b.box((d*8.30,y+.241,PLAT+.115),(2.49,.213,.225),m.steelplate)
        if d<0:
            for i in range(2):
                q=b.local((-6.86-1.294*i,y+5.65,PLAT),pi)
                q.box((0,0,.573),(1.183,.657,1.15),m.steelplate)
                q.box((0,-.354,.58),(1.096,.054,1.082),m.fascia)
                q.box((.397,-.383,.766),(.038,.031,.171),m.grid)
                for j in range(6):
                    q.box((-.197,-.389,.69+.057*j),(.484,.025,.019),m.joint)
            for v in (1.05,4.51,7.98):
                b.cyl((-5.02,y+v,7.337),(-5.02,y+v,_wave(y+v)-.46),.067,m.fascia,8)
        # Short roof access ladder within the terrace, including the curved
        # grab rails. All metalwork is outside the pedestrian and train paths.
        u=d*5.918
        v=END+.415
        rim=_wave(END)
        b.box((u,END-.159,(rim+PLAT-.42)*.5),(.135,.162,rim-.42-PLAT),m.fascia)
        b.box((u,END-.159,PLAT+.085),(.24,.277,.17),m.grid)
        for side in (-1,1):
            x=u+side*.247
            b.cyl((x,v,7.603),(x,v,rim+.347),.024,m.rib,8)
            for z in (7.889,9.154,10.549):
                b.cyl((x,v,z),(x,END-.153,z),.021,m.fascia,7)
            _hose(b,[(x,v,rim+.34),(x,v-.082,rim+.461),
                     (x,v-.208,rim+.467),(x,v-.393,rim+.355),
                     (x,v-.393,rim-.039)],.025,m.silver)
        for z in _samples(7.754,rim-.067,ceil((rim-7.821)/.303)):
            b.cyl((u-.241,v,z),(u+.241,v,z),.017,m.silver,8)
        for z in _samples(9.586,rim-.246,3):
            _hose(b,[(u+.391*cos(t),v+.486*sin(t),z)
                    for t in _samples(-.182,pi+.182,8)],.015,m.steelplate)
        for dx,dy in ((-.266,.356),(0.,.486),(.266,.356)):
            b.cyl((u+dx,v+dy,9.58),(u+dx,v+dy,rim-.229),.012,m.fin,6)
        # Additional straps, brackets and louvred slits in the narrow side bays.
        for v in _samples(55.545,y,round((y-55.545)/1.407)):
            z=_wave(v)
            b.box((d*9.672,v,(7.419+z-.52)*.5),(.049,.016,z-.52-7.419),m.joint)
        if d>0:
            for i in (14,16):
                v=19.+(i+.5)*(END-19.)/18.
                b.box((9.78,v,8.48),(.264,1.374,.048),m.ivory)
                b.box((9.777,v,9.593),(.193,1.388,.065),m.fin)
                b.box((9.775,v,9.203),(.044,1.191,.027),m.fascia)
                for u in (-1,1):
                    b.box((9.726,v+.583*u,9.033),(.054,.054,1.077),m.rib)
        for j in (0,1):
            x=d*(9.90+j*.172)
            v=y-.26
            for u0,u1 in ((.147,4.92),(4.954,7.238),(7.24,top-.341)):
                b.cyl((x,v,u0),(x,v,u1),.064,m.fascia,9)
            for z in (.462,1.857,3.692,4.906,5.863,7.267,8.536,10.074,top-.47):
                b.cyl((x,v,z),(x,v,z+.071),.078,m.silver,8)
                b.box((d*9.81,v+.018,z+.042),(.492,.102,.037),m.grid)
            _hose(b,[(x,v,top-.374),(x,v,top-.19),
                     (9.84*d,v,top-.132),(9.602*d,v,top-.121)],.071,m.rib)
            b.box((x,v,.308),(.204,.265,.353),m.cast)
        for h in (5.073,7.40):
            b.box((d*9.754,61.806,h),(.219,15.57,.081),m.joint)
        # Cassette returns on the north abutment.
        for j in range(4):
            z=5.302+j*.594
            b.box((d*7.349,END+.042,z),(4.899,.08,.022),m.joint)
        for x in (5.12,6.249,7.38,8.51,9.599):
            b.box((d*x,END+.047,6.31),(.026,.086,2.009),m.joint)
        for z in (5.954,6.047):
            _hose(b,[(d*9.65,END+.119,z),(d*7.509,END+.119,z-.021),
                     (d*6.716,END+.109,z),(d*6.148,END+.119,z),
                     (d*5.653,END+.139,z-.104),(d*5.109,END+.141,z-.118)],.029,m.case)
        for x in (5.37,6.48,7.62,8.93):
            b.box((d*x,END+.14,5.99),(.059,.09,.252),m.steelplate)
        # Apparatus at the edge of the bridge and the first service bay.
        a=b.local((d*4.419,END+.173,7.433),pi)
        a.box((0,0,.167),(.353,.279,.33),m.rubber)
        a.box((0,-.031,1.36),(.251,.205,1.666),m.grid)
        for i in range(2):
            h=1.527+.346*i
            a.cyl((0,-.146,h),(0,-.201,h),.137,m.black,14)
            a.cyl((0,-.201,h),(0,-.218,h),.103,
                  m.redlight if i==1 and d<0 else m.go if i==0 and d>0 else m.wet,12)
            a.box((0,-.254,h+.123),(.278,.266,.037),m.axle)
        a.box((0,-.178,.985),(.265,.069,.237),m.white)
        a.text('13',(0,-.219,.985),.112,m.ink,width=.165,depth=.005)
        # Warm practicals on the access platform and wall-mounted lights.
        b.box((d*7.317,y+.395,top-.756),(1.131,.191,.109),m.grid)
        b.box((d*7.317,y+.395,top-.813),(.975,.116,.035),m.tube)
        s.light('北端平台灯',_world(d*7.317,y+.453,top-.903),'#f7f8fb',
                56.,1.23,'AREA',_world(d*7.318,y+1.544,PLAT+.258))
        for v in (35.2,52.,68.4):
            s.light('站侧壁灯',_world(d*9.982,v,5.912),'#ffe2b6',
                    11.8,.293,'AREA',_world(d*10.445,v,1.112))
        # Drain grates and the sheet-metal roll-up service door.
        b.box((d*8.631,END+.068,2.013),(1.376,.118,1.029),m.joint)
        for j in range(10):
            b.box((d*8.631,END+.138,1.593+j*.093),(1.33,.087,.051),m.rib)
        b.box((d*5.111,END+.101,2.686),(1.311,.169,1.829),m.joint)
        b.box((d*5.111,END+.179,2.686),(1.247,.031,1.766),m.wall)
        for z in (1.79,2.932,3.581):
            b.box((d*5.111,END+.193,z),(1.298,.064,.058),m.silver)
        b.box((d*5.121,END+.191,2.696),(.051,.064,1.815),m.fascia)
        for x in (1.229,2.822,4.402):
            b.box((d*x,END+.045,.38),(.026,.109,.444),m.basalt)
        b.box((d*6.879,END+.144,3.229),(.679,.341,.165),m.axle)
        b.box((d*6.879,END+.167,3.13),(.57,.289,.051),m.lamp)
        s.light('检修口壁灯',_world(d*6.876,END+.283,3.055),'#ffe7c1',
                19.,.467,'AREA',_world(d*6.922,END+.938,.119))
    for d in (-1,1):
        x=d*3.226
        b.box((x,END+.206,1.184),(.769,.287,1.056),m.case)
        b.box((x,END+.357,1.188),(.703,.034,1.011),m.fascia)
        b.box((x+.228,END+.382,1.154),(.031,.028,.139),m.grid)
        b.box((x,END+.383,1.429),(.347,.019,.173),m.yellow13)
        for j in range(4):
            b.box((x,END+.38,.787+j*.047),(.485,.017,.022),m.grid)
        for side in (-1,1):
            u=x+.163*side
            _hose(b,[(u,END+.224,1.645),(u,END+.22,2.31),
                     (u+d*.144,END+.197,2.477),(u+d*.463,END+.179,2.666),
                     (u+d*.507,END+.168,2.766),(u+d*.507,END+.168,4.318)],.024,m.rib)
    for h in (4.309,4.445):
        b.cyl((-4.71,END+.168,h),(4.71,END+.168,h),.041,m.fascia,8)
    for x in _samples(-4.32,4.32,7):
        b.box((x,END+.138,4.377),(.064,.184,.234),m.grid)
    b.box((0,END+.063,.273),(19.21,.118,.417),m.basalt)
    b.box((6.884,END+.285,2.687),(2.144,.636,.143),m.steelplate)
    b.box((6.894,END+.137,1.098),(.521,.035,.057),m.grid)
    for x in (5.993,7.767):
        b.box((x,END+.085,1.398),(.059,.089,2.539),m.silver)
        b.beam((x,END+.039,2.506),(x,END+.531,2.703),.052,.042,m.case)
    # Roof outline, split metal flashings and the gutter hidden under the eave.
    for j in range(17):
        x=-9.86+(j+.5)*19.72/17.
        b.box((x,END+.128,_wave(END)-.252),(19.72/17.-.014,.069,.462),m.rib if j%7==0 else m.fascia)
    b.box((0,END+.165,_wave(END)-.48),(19.832,.082,.067),m.fin)
    b.box((0,END-.32,_wave(END)-.536),(19.49,.186,.084),m.grid)


def _stairs(a,x,m):
    """A real opening from each concourse to the side platform."""
    bottom=.185
    run=14.4
    h=PLAT-bottom
    count=42
    # One staircase and a parallel escalator, including lower and upper landings.
    for slope,(offset,width) in enumerate(((-.793,1.83),(.96,1.38))):
        u=x+offset
        a.beam((u,35.8,bottom-.15),(u,50.2,PLAT-.15),width,.34,m.concrete)
        for j in range(count):
            depth=run/count
            z=bottom+h*(j+1)/count
            a.box((u,35.8+depth*(j+.5),z-.097),(width,depth+.002,.194),m.grid if slope else m.granite)
            a.box((u,35.8+depth*j+.022,z+.002),(width,.043,.007),m.yellow if slope else m.silver)
    for dx in (-1.76,.17,1.73):
        u=x+dx
        a.beam((u,35.8,bottom+.48),(u,50.2,PLAT+.48),.056,.965,m.door if dx>0 else m.ivory)
        a.beam((u,35.8,bottom+1.),(u,50.2,PLAT+1.),.075,.071,m.rubber if dx>0 else m.silver)
        a.box((u,35.34,bottom+.98),(.062,.94,.07),m.silver)
        a.box((u,50.60,PLAT+1.),(.062,.82,.07),m.silver)
        if dx!=.17:
            # High-level guard rails prevent an open drop behind the flight.
            a.box((u,43.,PLAT+.53),(.037,14.4,1.06),m.clear)
            a.box((u,43.,PLAT+1.06),(.067,14.4,.06),m.silver)
            for j in range(9):
                a.box((u,35.8+j*1.80,PLAT+.53),(.064,.064,1.06),m.silver)
    a.box((x,35.83,PLAT+.55),(3.55,.073,1.10),m.ivory)
    a.box((x,35.83,PLAT+1.12),(3.57,.077,.06),m.silver)


def _bridge(s,m):
    b=_here(s,'13.09 · 成府路跨街梁 / Chengfu Road span')
    b.box((0,0,5.48),(15.41,38.,.44),m.concrete)
    for j in range(16):
        x=(j-7.5)*.98
        b.box((x,0,4.94),(.335,38.,.93),m.concrete)
        b.box((x,0,4.55),(.391,38.,.14),m.concrete)
    for d in (-1,1):
        # Two rows of supports flanking 14.8 m of carriageway, then the
        # cycle route, then the solid concourse ends.
        for x in (-7.26,-2.44,2.44,7.26):
            y=ROAD+d*7.94
            b.box((x,y,2.28),(.94,1.08,4.62),m.concrete)
            b.box((x,y,.28),(.97,1.11,.57),m.basalt)
            b.box((x,y,4.41),(1.17,1.12,.36),m.concrete)
            _reserve(s,x-.50,x+.50,y-.57,y+.57,.12)
        b.box((0,ROAD+d*7.94,4.56),(15.38,1.15,.39),m.concrete)
        b.box((d*7.62,0,5.658),(.41,38.,2.255),m.concrete)
        b.box((d*7.74,0,6.71),(.205,38.,.12),m.ivory)
        # Cream fascia boards below the glazing on both long elevations.
        # A recessed joint reveals the existing darker girder between boards.
        for i in range(16):
            b.box((d*7.83,(i-7.5)*2.375,5.594),(.024,2.357,2.085),m.span,
                  tint=.774+.059*cos(3.31*i+.72*d))
        b.box((d*7.82,0,4.549),(.082,37.989,.033),m.fin)
        b.box((d*5.58,0,6.25),(4.10,38.,1.15),m.cast)
        for u in (-1,1):
            b.box((d*7.63,u*16.73,4.88),(.36,4.54,.32),m.fascia)
            b.box((d*5.03,u*13.04,5.184),(3.68,.23,.19),m.joint)
            b.box((d*5.03,u*13.04,5.08),(3.32,.13,.04),m.lamp)
    # Painted channel letters on the west side, revised navy-and-yellow VI.
    a=b.local((-7.84,0.,0.),-pi/2)
    for x in (-13.81,13.81):_station_sign(a,x,0.,5.72,m)
    for d in (-1,1):
        # Entry from the road is set back behind an opening under the wing.
        w=9.56
        tx=d*18.89
        b.box((0,tx,2.34),(15.59,.21,4.69),m.ivory)
        for z in (.55,1.35,2.15,2.95,3.75,4.55):
            b.box((0,tx-d*.113,z),(15.57,.014,.017),m.joint)
        for x in _samples(-7.5,7.5,10):
            b.box((x,tx-d*.114,2.34),(.019,.015,4.65),m.joint)
        b.box((0,tx-d*.11,.265),(15.56,.11,.56),m.basalt)
        for x in (-5.32,-1.64,1.64,5.32):
            b.box((x,tx-d*.126,2.52),(1.61,.066,2.23),m.joint)
            b.box((x,tx-d*.167,2.52),(1.51,.023,2.15),m.paper)
            b.box((x,tx-d*.181,3.45),(1.50,.019,.25),m.blue if x<0 else m.green)
            for j in range(14):
                b.box((x,tx-d*.191,3.11-.096*j),(1.18 if j%4 else .84,.009,.019),m.joint)
        _reserve(s,-7.82,7.82,tx-.20,tx+.20)
    # Guard rails sit behind the edge of the non-motorised lanes.
    for d in (-1,1):
        y=ROAD+d*13.04
        _railings(b,-15.1,12.55,y,.146,m)
    _height_gate(b,-16.45,m)
    _height_gate(b,40.85,m)


def _height_gate(b,x,m):
    """Rectangular height bar above the through lanes, with rear braces."""
    a=b.local((x,ROAD,0),pi/2 if x>0 else -pi/2)
    for side in (-1,1):
        u=side*7.62
        a.box((u,0,.16),(.62,.71,.37),m.basalt)
        a.box((u,1.58,.15),(.55,.71,.34),m.basalt)
        for i in range(10):
            lo=.28+i*.44
            hi=lo+.44
            color=m.yellow13 if i%2 else m.dark
            a.box((u,0,(lo+hi)*.5),(.43,.40,.44),color)
            a.beam((u,1.69*(1.-lo/4.53),lo),(u,1.69*(1.-hi/4.53),hi),
                   .318,.296,color)
        for z in (.5,4.1):
            a.box((u,0,z),(.454,.433,.068),m.joint)
    for i in range(39):
        a.box(((i-19)*.4,0,4.304),(.40,.39,.536),m.dark if i%2 else m.yellow13)
    for z in (4.028,4.582):
        a.box((0,0,z),(15.51,.402,.028),m.joint)
    a.box((0,0,4.73),(.075,.075,.45),m.silver)
    # The sign's rear face is galvanised, with two bar clamps.
    a.cyl((0,-.078,5.009),(0,-.211,5.009),.379,m.red,32)
    a.cyl((0,-.08,5.009),(0,-.036,5.009),.377,m.fascia,32)
    for z in (4.837,5.169):
        a.box((0,-.014,z),(.568,.041,.045),m.grid)
    a.box((0,.003,5.003),(.062,.071,.495),m.silver)
    a.cyl((0,-.212,5.009),(0,-.223,5.009),.303,m.white,32)
    a.text('4m',(0,-.238,5.009),.186,m.ink,width=.342,depth=.009)
    for d in (-1,1):
        a.face([(-.081,-.233,5.01+.303*d),(.081,-.233,5.01+.303*d),
                (0,-.233,5.01+.148*d)][::d],m.ink)
    a.box((7.62,-.23,2.78),(.695,.081,1.506),m.white)
    a.box((7.62,-.278,2.78),(.66,.035,1.460),m.blue)
    for u,text in ((7.477,'车辆限高'),(7.78,'注意安全')):
        for i,c in enumerate(text):a.text(c,(u,-.316,3.248-i*.310),.229,m.white,depth=.009)


def _gateway(b,northern,m):
    """Line 13 A or B entrance. Its own frame always faces the road."""
    name = 'A' if northern else 'B'
    compass = '北口' if northern else '南口'
    q = 1 if northern else -1
    # Open colonnade between west sidewalk, door bank and east apron.
    b.box((0,21.15,4.415),(19.28,4.40,.33),m.ivory)
    b.box((0,21.15,.101),(19.50,4.30,.168),m.ceramic)
    b.box((0,21.20,.189),(19.60,.31,.012),m.yellow)
    for i in (-1,1):
        b.box((i*9.34,19.30,2.27),(.46,.65,4.50),m.fascia)
        b.box((i*9.34,19.30,.23),(.50,.69,.46),m.basalt)
        b.box((i*9.34,19.30,4.83),(.53,.71,.66),m.ivory)
        b.box((i*5.77,23.2,2.21),(7.61,.20,4.42),m.gold)
        b.box((i*5.77,23.06,1.59),(7.61,.12,1.86),m.fascia)
        for x in _samples(2.2,9.35,6):
            b.box((x*i,23.088,2.16),(.023,.027,4.15),m.joint)
        b.box((i*1.95,23.10,1.52),(.092,.23,2.77),m.silver)
        b.box((i*4.12,22.95,1.73),(1.25,.093,1.03),m.paper)
        b.box((i*4.12,22.893,2.12),(1.21,.04,.16),m.blue if i<0 else m.red)
        for j in range(6):
            b.box((i*4.12,22.889,1.98-.107*j),(.96,.021,.027),m.joint)
    for i in range(15):
        b.box(((i-7)*1.26,21.21,4.21),(.057,3.97,.10),m.fin)
        if i%3==1:
            b.box(((i-7)*1.26,21.21,4.15),(1.20,.21,.10),m.tube)
    b.box((0,23.2,3.68),(4.03,.20,1.42),m.gold)
    b.box((0,23.13,2.80),(3.86,.047,.32),m.clear)
    b.box((0,23.13,2.59),(3.88,.15,.109),m.silver)
    for i in (-1,1):
        # One leaf held open towards the colonnade.
        c=b.local((i*1.905,23.11,.183),1.37*i)
        c.box((-i*.71,0,1.155),(1.42,.028,2.31),m.clear)
        c.box((-i*1.41,0,1.155),(.063,.079,2.31),m.silver)
        for z in (.055,1.08,2.28):
            c.box((-i*.71,0,z),(1.42,.061,.064),m.silver)
        c.box((-i*.71,0,.85),(1.42,.037,.08),m.blue)
        c.cyl((-i*1.275,-.068,.87),(-i*1.275,-.068,1.38),.019,m.silver,8)
        b.box((i*1.202,23.043,3.29),(1.03,.113,.53),m.blue)
        b.text('进站' if i<0 else '出站',(i*1.202,22.973,3.371),.201,m.white,width=.68)
    b.box((2.51,22.93,2.27),(.68,.097,.94),m.white)
    b.box((2.51,22.87,2.59),(.68,.031,.25),m.blue)
    b.text('五道口站',(2.51,22.84,2.59),.108,m.white,width=.52,depth=.006)
    b.text(name,(2.416,22.837,2.167),.381,m.ink,width=.256)
    # Light canopy on the west and black freestanding totem.
    a=b.local((-q*9.53,21.24,.145),-q*pi/2)
    a.box((0,-4.08,3.77),(5.26,8.31,.129),m.roofglass)
    for side in (-1,1):
        a.box((2.59*side,-4.08,3.68),(.124,8.31,.35),m.ivory)
        a.box((2.24*side,-7.16,1.83),(.34,.36,3.66),m.fascia)
        a.box((2.24*side,-7.16,.16),(.38,.40,.32),m.basalt)
        for j in range(3):
            a.beam((2.22*side,-7.16,3.09),(1.11*side,-7.82+1.28*j,3.63),
                   .058,.061,m.silver)
    a.box((0,-8.23,3.67),(5.33,.178,.43),m.ivory)
    for y in _samples(-7.9,-.25,7):
        a.box((0,y,3.655),(5.05,.068,.092),m.fascia)
    for y in (-6.88,-3.18):
        a.box((0,y,3.54),(1.75,.22,.06),m.lamp)
    a.box((0,-4.0,-.071),(5.32,8.32,.175),m.granite)
    a.box((0,-4.04,.024),(.34,8.16,.013),m.yellow)
    if northern:
        # The operator identifies Exit A as the location of the AED.
        b.box((-2.62,22.879,1.551),(.475,.172,.576),m.white)
        _panel(b,-2.62,22.784,1.634,.434,.318,m.green)
        b.text('AED',(-2.62,22.767,1.657),.124,m.paper,width=.332,depth=.006)
        b.box((-2.62,22.771,1.392),(.413,.024,.119),m.red)
    # Physical network diagram: inset route lines in an enamel cabinet.
    wall=b.local((-q*13.84,18.455,.145),0)
    wall.box((0,0,1.17),(4.69,.39,2.34),m.grid)
    wall.box((0,-.202,2.246),(4.82,.089,.486),m.ink)
    _logo(wall,-2.09,-.257,2.242,.176,m.paper)
    wall.text('地铁五道口站',(-.945,-.272,2.289),.162,m.paper,width=1.75)
    wall.text('WUDAOKOU  Station',(-.945,-.272,2.134),.054,m.paper,width=1.64)
    wall.text(name+'    '+compass,(1.06,-.272,2.25),.216,m.paper,width=1.25)
    _panel(wall,0,-.209,1.06,4.39,1.68,m.ivory)
    _diagram(wall,m)
    for side in (-1,1):
        a=wall.local((side*2.48,.11,0),0.)
        a.box((0,0,1.43),(.50,.33,2.86),m.ink)
        _logo(a,0,-.177,2.54,.177,m.paper)
        a.text(name,(0,-.188,2.12),.272,m.paper)
        a.box((0,0,.175),(.54,.38,.35),m.basalt)
    # East approach has its own slim wayfinding marker.
    a=b.local((10.365*q,19.62,.145),q*pi/2)
    a.box((0,0,1.32),(.48,.27,2.64),m.ink)
    _logo(a,0,-.147,2.32,.167,m.paper)
    a.text(name,(0,-.165,1.85),.266,m.paper)


def _lift(a,x,m):
    """Two accessible landings set back from each open stair."""
    shaft=a.local((x,52.79,.185),0.)
    shaft.box((0,1.36,4.97),(2.25,2.72,9.94),m.fascia)
    for d in (-1,1):
        shaft.box((d*1.124,1.36,4.99),(.025,2.69,9.92),m.joint)
        for j in range(3):
            shaft.box((d*1.142,.46+.9*j,4.99),(.021,.884,9.89),m.ivory)
        shaft.box((.98*d,-.034,4.99),(.092,.073,9.98),m.silver)
    for i,h in enumerate((0.,PLAT-.185)):
        b=shaft.local((0,0,h),0.)
        b.box((0,-.029,1.134),(1.486,.074,2.288),m.grid)
        b.box((0,-.060,1.088),(1.263,.035,2.183),m.rubber)
        for d in (-1,1):
            b.box((.309*d,-.077,1.083),(.603,.04,2.133),m.silver)
            b.box((.311*d,-.102,1.456),(.334,.035,.529),m.wall)
            b.box((.311*d,-.119,.912),(.569,.015,.041),m.yellow13)
        b.box((0,-.051,2.395),(.593,.093,.191),m.ink)
        b.text(str(i+1)+' F',(0,-.110,2.394),.119,m.led,width=.342,depth=.007)
        b.box((.831,-.029,1.003),(.133,.089,.291),m.grid)
        b.cyl((.831,-.079,1.034),(.831,-.091,1.034),.031,m.tube,10)
        b.box((0,-.134,.018),(1.262,.208,.035),m.grid)
        for j in (-1,0,1):
            b.box((j*.282,-.461,.011),(.266,.274,.022),m.yellow)


def _arrow_sign(a,x,y,z,d,size,mat):
    """Horizontal wayfinding arrow. d is the viewer's left or right."""
    a.face([(x+u*d*size,y,z+h*size) for u,h in [
            (-.56,-.093),(.116,-.093),(-.073,-.284),(.088,-.431),
            (.532,0),(.088,.431),(-.073,.284),(.116,.093),(-.56,.093)]][::d],mat)


def _entrance_cladding(a,t,m):
    # Bilingual enamel signs and the perforated metal returns at the doors.
    a.box((0,23.017,3.382),(1.119,.148,.741),m.ink)
    a.text('安全检查',(0,22.924,3.559),.166,m.paper,width=.865,depth=.011)
    a.text('Security Check',(0,22.924,3.392),.071,m.paper,width=.838,bold=False,depth=.010)
    a.face([(u,22.928,z) for u,z in [(-.067,3.289),(-.067,3.208),(-.138,3.208),
            (0,3.075),(.138,3.208),(.067,3.208),(.067,3.289)]],m.paper)
    for d in (-1,1):
        a.text('ENTRANCE' if d<0 else 'EXIT',(1.202*d,22.973,3.151),
               .071,m.white,width=.745 if d<0 else .387,bold=False,depth=.01)
        for i in range(46):
            x=d*(2.034+.163*i)
            for j in range(11):
                z=.802+.162*j
                if d>0 and 2.149<x<2.89 and z>1.746:continue
                if 3.47<abs(x)<4.803 and 1.181<z<2.306:continue
                a.face([(x+.026*cos(k*pi/4),22.997,z+.026*sin(k*pi/4))
                        for k in range(8)],m.joint)
    a.box((2.51,22.849,2.452),(.677,.012,.028),m.yellow13)
    a.box((2.51,22.849,1.866),(.678,.014,.136),m.blue)
    a.text('13 号线  LINE 13',(2.51,22.829,1.867),.055,m.paper,width=.488,depth=.008)
    a.text('北口' if t>0 else '南口',(2.735,22.837,2.015),.067,m.ink,width=.145,depth=.007)
    # Door frame, transom and threshold.
    a.box((0,23.117,.187),(3.841,.138,.023),m.silver)
    for d in (-1,1):
        a.box((d*1.896,23.099,2.781),(.049,.083,.397),m.silver)
    a.box((0,23.101,2.781),(.045,.081,.351),m.silver)
    a.box((0,23.105,2.967),(3.859,.098,.045),m.silver)


def _concourse_fitout(a,t,m):
    """Gate readers, green exit blades, tactile paths and suspended ceiling."""
    side='A' if t>0 else 'B'
    for d in (-1,1):
        # Directions at the columns are mirrored so both point to the gates.
        for y,angle in [(27.59,0.),(35.409,pi)]:
            c=a.local((d*3.68,y,1.759),angle)
            c.box((0,0,0),(.611,.058,1.237),m.white)
            c.box((0,-.038,.199),(.614,.036,.213),m.green)
            _arrow_sign(c,0,-.037,.457,d if angle else -d,.278,m.ink)
            c.text('出',(0,-.064,.218),.099,m.paper,depth=.007)
            c.text('EXIT',(0,-.064,.136),.045,m.paper,bold=False,depth=.007)
            c.text(side,(0,-.047,-.267),.437,m.ink,width=.29,depth=.013)
            c.box((0,-.004,-1.059),(.516,.046,.247),m.green)
            _arrow_sign(c,0,-.037,-1.06,d if angle else -d,.224,m.paper)
        # Existing gate-end columns continue through the slatted ceiling.
        a.box((d*3.659,39.522,3.964),(.197,32.4,.212),m.ivory)
        a.box((d*3.662,39.48,3.856),(.223,32.348,.036),m.silver)
        for y in (28.,35.,41.,48.,54.):
            a.box((d*3.681,y-.386,2.131),(.142,.037,3.46),m.silver)
        # Ticket bays under the side lights.
        p=a.local((d*6.31,28.57,2.651))
        p.box((0,0,0),(3.719,.137,.424),m.ink)
        p.text('自动售票',(0,-.094,.057),.163,m.paper,width=1.039,depth=.009)
        p.text('Ticket Vending Machines',(0,-.091,-.113),.069,m.paper,width=1.315,
               bold=False,depth=.008)
        for j in (-1,1):p.box((1.502*j,0,.912),(.043,.045,1.425),m.grid)
        _ticket_bay(a,d,m)
    for i in range(8):
        x=(i-3.5)*.835
        # Shrouded display, contactless target surface and indicator lens.
        a.box((x,31.225,1.275),(.218,.135,.145),m.dark)
        a.box((x,31.152,1.284),(.183,.016,.106),m.console)
        a.box((x,31.139,1.27),(.115,.007,.016),m.blue)
        a.cyl((x,30.961,1.221),(x,30.961,1.228),.059,m.ink,12)
        a.cyl((x,30.961,1.228),(x,30.961,1.233),.049,m.paper,12)
        a.box((x,30.661,.841),(.119,.011,.108),m.dark)
        a.box((x,30.674,.261),(.243,.025,.139),m.grid)
        a.box((x,30.667,1.098),(.164,.036,.052),m.dark)
        a.box((x,30.645,1.098),(.119,.015,.018),m.go if i<4 else m.tail)
        for r in (-1,1):
            if i<4:a.beam((x+.046*r,30.648,.869),(x,30.648,.815),.009,.018,m.go)
            else:a.beam((x+.041*r,30.648,.878),(x-.041*r,30.648,.807),.009,.016,m.tail)
    # Long perforated ceiling strips and casing. Lights are built into the bays.
    for j in range(177):
        y=23.539+j*.181
        a.box((0,y,4.123),(10.313,.037,.049),m.fascia)
    for j in range(20):
        y=24.07+j*1.58
        a.box((0,y,.188),(6.617,.009,.004),m.joint)
    for x in (-2.85,-1.9,-.95,0.,.95,1.9,2.85):
        a.box((x,39.456,.188),( .007,32.183,.003),m.joint)
    # Align the tactile path with a clear lane, including its warning tiles.
    lane=-.835
    a.box((0,27.581,.19),(6.633,.292,.005),m.granite)
    a.box((lane,38.15,.192),(.33,34.10,.009),m.yellow)
    for j in range(106):
        y=21.31+.32*j
        if j in (27,36):
            for i in range(4):
                for k in range(4):
                    x=lane+(i-1.5)*.075
                    v=y+(k-1.5)*.075
                    a.cyl((x,v,.196),(x,v,.204),.015,m.yellow13,6,.012)
        else:
            for i in range(4):
                a.box((lane+(i-1.5)*.075,y,.2),(.019,.287,.008),m.yellow13)
    for y in (30.336,32.67):
        a.box((0,y,.191),(6.432,.033,.003),m.yellow13)
    q=a.local((0,24.637,2.851),pi)
    q.box((0,0,0),(2.634,.136,.529),m.ink)
    q.box((-1.036,-.073,0),(.535,.061,.534),m.green)
    q.text('出',(-1.042,-.122,.081),.211,m.paper,depth=.013)
    q.text('EXIT',(-1.041,-.122,-.122),.088,m.paper,width=.317,depth=.013)
    q.text(side,(-.455,-.087,.0),.338,m.paper,width=.289,depth=.012)
    q.text('成府路',(.46,-.087,.094),.174,m.paper,width=1.062,depth=.011)
    q.text('CHENGFU LU',(.46,-.087,-.122),.081,m.paper,width=1.062,bold=False,depth=.011)
    for x in (-.877,.877):q.box((x,0,.738),(.032,.032,.972),m.grid)


def _hall_rear(a,m):
    """Route cabinet on the partition, service doors and stainless skirting."""
    b=a.local((0,55.617,0))
    b.box((0,0,.277),(18.67,.18,.182),m.basalt)
    for x in (-4.287,4.287):
        b.box((x,.04,1.307),(1.129,.122,2.314),m.joint)
        b.box((x,-.03,1.287),(.995,.062,2.197),m.ivory)
        b.box((x,-.065,1.943),(.473,.038,.126),m.blue)
        b.box((x+.293,-.113,1.14),(.171,.056,.046),m.silver)
    b.box((0,-.046,1.728),(3.87,.193,1.816),m.grid)
    _panel(b,0,-.149,1.579,3.736,1.391,m.paper)
    _panel(b,0,-.151,2.443,3.739,.297,m.blue)
    b.text('北京市轨道交通线路图',(0,-.172,2.441),.152,m.paper,width=2.127,
           bold=False,depth=.013)
    _diagram(b,m,.863,-.159,1.584)
    for d in (-1,1):
        b.box((2.487*d,-.033,1.709),(.956,.119,1.702),m.fascia)
        _panel(b,2.487*d,-.099,1.705,.867,1.61,m.paper)
        _panel(b,2.487*d,-.105,2.4,.862,.205,m.blue)
        for i in range(15):
            _panel(b,2.487*d,-.11,1.07+.077*i,.778,.018,m.joint)


def _ticket_bay(a,d,m):
    """Stainless ticket dispensers and the wall map beside the entrance."""
    # Return panels on the inside of the entrance wall and along the TVM bay.
    for wall,w,n in ((a.local((5.66*d,23.32,0),pi),7.303,5),
                     (a.local((9.315*d,29.571,0),-d*pi/2),12.51,8)):
        wall.box((0,0,2.257),(w,.044,4.14),m.ivory)
        wall.box((0,-.022,.267),(w,.038,.163),m.silver)
        for j in range(1,n):
            wall.box(((j/n-.5)*w,-.023,2.349),(.011,.006,3.99),m.joint)
        for z in (1.156,2.331,3.529):
            wall.box((0,-.023,z),(w,.006,.009),m.joint)
    q=a.local((9.262*d,26.539,1.717),-d*pi/2)
    q.box((0,0,0),(2.425,.093,1.456),m.silver)
    _panel(q,0,-.052,-.092,2.359,1.197,m.paper)
    _panel(q,0,-.052,.599,2.363,.194,m.blue)
    _logo(q,-.48,-.059,.604,.076,m.paper)
    q.text('北京地铁',(.035,-.067,.603),.113,m.paper,width=.744,depth=.008)
    _diagram(q,m,.529,-.057,-.1)
    # Each TVM has a lower change tray and a separate slot beside the screen.
    for j in range(3):
        v=a.local((d*(5.18+1.12*j),28.836,0))
        v.box((0,.444,1.269),(.99,.89,2.115),m.fascia)
        v.box((0,.435,.277),(.963,.841,.179),m.grid)
        for z in (.37,.742,1.021):
            _panel(v,0,-.004,z,.976,.009,m.joint)
        v.box((0,-.014,1.48),(.888,.043,.881),m.ink)
        v.box((0,-.027,2.119),(.791,.064,.154),m.ink)
        v.text('IN SERVICE' if j==1 else '服 务 中',(0,-.067,2.118),
               .064,m.go,width=.465 if j==1 else .336,depth=.006)
        for k in (-1,1):
            v.box((k*.463,-.018,1.487),(.041,.072,.954),m.silver)
        v.box((-.127,-.06,1.464),(.552,.076,.416),m.silver)
        _panel(v,-.127,-.102,1.464,.505,.357,m.console)
        _panel(v,-.127,-.105,1.609,.505,.068,m.blue)
        for i,c in enumerate((m.yellow13,m.red,m.cyan,m.green)):
            _panel(v,-.304+i*.119,-.108,1.61,.097,.042,c)
        _diagram(v.local((-.127,0,0)),m,.113,-.105,1.427)
        v.box((.286,-.058,1.431),(.203,.053,.259),m.fascia)
        for z in (1.376,1.501):
            v.box((.286,-.092,z),(.158,.029,.032),m.ink)
        v.cyl((.287,-.031,1.719),(.287,-.088,1.719),.066,m.silver,12)
        _panel(v,.287,-.092,1.719,.013,.072,m.ink)
        v.box((-.097,-.021,.885),(.477,.067,.148),m.silver)
        _panel(v,-.097,-.059,.885,.428,.093,m.ink)
        _panel(v,.266,-.009,.889,.144,.164,m.ink)
        _panel(v,.266,-.013,.901,.089,.012,m.go)


def _concourse_lighting(s,m):
    """Continuous illumination at fare gates, TVMs and the stair approaches."""
    for t in (-1,1):
        a=_here(s,'13.27 · '+('北' if t>0 else '南')+'站厅日光灯 / Concourse lights')
        a=a.local((0,0,0),0 if t>0 else pi)
        s.light('站厅入口顶灯',a.xyz((0.,21.098,3.875)),'#ffefdb',
                77.,1.534,'AREA',a.xyz((0,23.22,2.14)))
        for x,y,power,radius,tx,ty in (
            (0.,53.544,108.,2.389,0.,55.443),
            (-1.892,29.48,179.,2.72,-1.63,31.399),
            ( 1.892,29.48,179.,2.72, 1.63,31.399),
            (0.,24.528,88.,2.58,0.,23.218),
            (0.,34.421,219.,3.56,0.,34.092),
            (0.,41.593,163.,3.665,0.,41.715),
            (0.,49.341,152.,3.45,0.,50.981)):
            s.light('站厅顶灯',a.xyz((x,y,3.873)),'#f8f7ef',power,radius,
                    'AREA',a.xyz((tx,ty,.787)))
        for d in (-1,1):
            for y in (25.2,27.31,31.91,34.07):
                a.box((d*6.453,y,4.259),(1.74,.31,.143),m.silver)
                a.box((d*6.453,y,4.172),(1.567,.249,.046),m.tube)
            s.light('站厅售票区',a.xyz((d*6.454,26.617,4.013)),'#f3f6ff',
                    122.,2.39,'AREA',a.xyz((d*6.186,28.884,1.45)))
            s.light('站厅楼梯前',a.xyz((d*6.457,33.154,4.038)),'#f3f6ff',
                    103.,2.591,'AREA',a.xyz((d*6.878,36.335,.49)))


def _halls(s,m):
    for t,code in ((1,'A · 北'),(-1,'B · 南')):
        b=_here(s,'13.10 · '+code+'端厅 / Concourse')
        a=b.local((0,0,0),0 if t>0 else pi)
        _reserve(s,-9.80,9.80,t*19.15,t*END)
        _reserve(s,-18.10,-9.73,t*18.13,t*24.25)
        _reserve(s,10.02,10.62,t*19.3,t*19.94)
        _gateway(a,t>0,m)
        _entrance_cladding(a,t,m)
        _concourse_fitout(a,t,m)
        _hall_rear(a,m)
        a.box((0,46.424,.09),(19.38,46.246,.19),m.ceramic)
        for x in (-3.53,3.53):
            a.box((x,41.82,.187),(.47,37.24,.008),m.basalt)
        # Ticket gates, stainless stanchions and luminous wayfinding.
        for i in range(8):
            x=(i-3.5)*.835
            a.box((x,31.5,.67),(.25,1.64,.965),m.silver)
            a.box((x,31.5,1.174),(.248,1.56,.048),m.grid)
            a.box((x,30.98,1.209),(.156,.22,.025),m.cyan)
            a.box((x,30.673,.843),(.16,.013,.179),m.dark)
            if i:
                for d in (-1,1):
                    _loft(a,[(x-.4175+d*u,z) for u,z in ((.012,.599),(.127,.515),
                          (.307,.515),(.307,1.028),(.226,1.028),(.012,.87))][::d],
                          31.37,31.43,m.magenta)
        a.box((0,31.33,2.7),(6.81,.225,.414),m.grid)
        for i in range(7):
            x=(i-3)*.835
            col = m.go if i<4 else m.tail
            a.box((x,31.214,2.7),(.325,.09,.33),m.ink)
            for r in (-1,1):
                if i<4:
                    a.beam((x+.116*r,31.159,2.72),(x,31.159,2.59),.022,.041,col)
                    a.box((x,31.16,2.755),(.04,.021,.135),col)
                else:
                    a.beam((x+.096*r,31.159,2.79),(x-.096*r,31.159,2.61),.022,.041,col)
        for d in (-1,1):
            a.box((d*3.10,31.3,3.4),(.055,.055,1.43),m.silver)
            for y in (28.,35.,41.,48.,54.):
                a.box((d*3.68,y,2.35),(.72,.74,4.52),m.fascia)
                a.box((d*3.68,y,.31),(.78,.79,.24),m.basalt)
                a.box((d*3.68,y,2.01),(.74,.76,.12),m.green)
            # Large aluminium cassettes with rows of top-hung windows.
            a.box((d*9.46,46.28,2.64),(.26,46.37,5.23),m.gold)
            a.box((d*9.60,46.28,.37),(.11,46.39,.74),m.basalt)
            for y in _samples(23.17,69.35,25):
                a.box((d*9.598,y,2.91),(.018,.029,4.31),m.joint)
            for z in (1.68,2.93,4.12):
                a.box((d*9.60,46.27,z),(.026,46.35,.024),m.joint)
            for j in range(7):
                y=28.20+6.32*j
                a.box((d*9.62,y,2.69),(.15,3.055,1.73),m.basalt)
                a.box((d*9.70,y,2.69),(.052,2.94,1.64),m.wall)
                for u in (-1.46,-.49,.49,1.46):
                    a.box((d*9.741,y+u,2.69),(.075,.074,1.64),m.silver)
                a.box((d*9.734,y,2.97),(.079,2.93,.064),m.fascia)
                a.box((d*9.728,y,1.82),(.368,3.105,.089),m.ivory)
            _stairs(a,d*7.28,m)
            _lift(a,d*7.34,m)
        # Service zone and actual ceiling, clear of the four open stair wells.
        a.box((0,62.64,2.59),(19.1,13.91,5.18),m.gold)
        a.box((0,39.56,4.25),(10.42,32.63,.194),m.joint)
        for z in (1.68,2.93,4.12):
            a.box((0,69.607,z),(19.14,.029,.026),m.joint)
        for x in _samples(-8.87,8.87,10):
            a.box((x,69.608,2.52),(.024,.026,4.94),m.joint)
        for i in range(15):
            y=24.17+2.14*i
            a.box((0,y,4.12),(10.47,.063,.077),m.fascia)
            for x in (-3.41,0,3.41):
                a.box((x,y,4.041),(1.67,.174,.08),m.lamp)
        for d in (-1,1):
            for y0,y1 in ((23.20,35.8),(50.2,52.79)):
                a.box((d*7.31,(y0+y1)/2,4.39),(4.19,y1-y0,.13),m.ivory)
            for x,w in ((5.71,1.),(9.04,1.14)):
                a.box((d*x,54.221,4.39),(w,2.861,.13),m.ivory)


def _platform_returns(a,t,m):
    """Passenger-side signs on the backs of the two lifts and the end walls."""
    for d in (-1,1):
        code='A' if d*t>0 else 'B'
        wall=a.local((9.594,58.73*d,PLAT),-pi/2)
        # Platform wall at the end of the line-colour ribbon. Viewed from
        # the train, wall +X points opposite the running direction.
        _lightbox(wall,(0,0,2.325),m,3.801,.548,.092)
        wall.text('五道口',(0,-.067,2.408),.201,m.ink,width=.861,depth=.011)
        wall.text('WUDAOKOU',(0,-.067,2.214),.075,m.ink,width=.774,bold=False,depth=.01)
        wall.box((0,-.057,2.104),(2.139,.011,.049),m.yellow13)
        wall.box((d*1.185,-.055,2.314),(.335,.014,.339),m.green)
        wall.text('出',(d*1.185,-.074,2.362),.117,m.paper,depth=.008)
        wall.text('EXIT',(d*1.185,-.074,2.232),.057,m.paper,width=.221,depth=.008)
        wall.text(code,(d*1.487,-.075,2.317),.228,m.ink,width=.169,depth=.009)
        _arrow_sign(wall,1.703*d,-.066,2.326,d,.169,m.ink)
        wall.box((-1.587*d,-.057,2.327),(.318,.018,.331),m.yellow13)
        wall.text('13',(-1.587*d,-.079,2.339),.17,m.ink,width=.217,depth=.009)
        for k in (-1,1):
            wall.box((k*1.569,.043,2.329),(.078,.097,.421),m.silver)
        # Window on the outside of the end wall is opaque on the room side.
        # A narrower strip and panel return give it a proper reveal here.
        wall.box((0,.023,1.532),(2.593,.042,.908),m.grid)
        wall.box((0,-.008,1.531),(2.519,.027,.821),m.white)
        wall.box((0,-.035,1.799),(2.467,.035,.184),m.blue)
        wall.text('五道口站',(0,-.065,1.801),.096,m.paper,width=.628,bold=False,depth=.01)
        _panel(wall,0,-.039,1.423,2.413,.529,m.paper)
        _diagram(wall,m,.358,-.043,1.426)
        for k in (-1,1):
            _panel(wall,.993*k,-.041,1.581,.344,.049,m.blue)
            for i,c in enumerate((m.green,m.yellow13,m.orange,m.cyan,m.magenta)):
                _panel(wall,.991*k,-.042,1.251+i*.061,.338,.014,m.joint)
                _panel(wall,.991*k-.144,-.045,1.251+i*.061,.05,.03,c)
        # Elevator shaft is entered from the stair side. Direction arrows
        # on its blank rear wall point round the shaft towards that entrance.
        lift=a.local((7.34,55.518*d,PLAT),pi if d>0 else 0.)
        for z in (.117,.804,1.434,2.28):
            lift.box((0,0,z),(2.247,.023,.015),m.joint)
        for x in (-1.059,1.059):lift.box((x,-.009,1.35),(.055,.059,2.656),m.silver)
        lift.box((0,-.008,.093),(2.198,.082,.185),m.basalt)
        lift.box((0,-.054,1.629),(1.113,.114,.623),m.fascia)
        lift.box((0,-.125,1.629),(1.037,.043,.556),m.ink)
        lift.text('电梯',(.012,-.162,1.715),.181,m.paper,width=.439,depth=.012)
        lift.text('LIFT',(.012,-.162,1.516),.093,m.paper,width=.352,depth=.011)
        _arrow_sign(lift,.355*d,-.154,1.614,d,.216,m.paper)
        lift.box((-.374*d,-.159,1.624),(.217,.036,.343),m.blue)
        for k in (-1,1):
            lift.box((-.374*d+.083*k,-.186,1.612),(.014,.017,.141),m.paper)
            lift.box((-.374*d,-.186,1.613+.073*k),(.183,.017,.015),m.paper)
        lift.box((-.374*d,-.187,1.614),(.011,.018,.16),m.paper)
        # Small safety markings by the inward lift jamb.
        for j in range(6):
            u=.882*d
            z=.294+j*.116
            lift.face([(u-.068,-.031,z+.032),(u+.068,-.031,z-.017),
                       (u+.068,-.031,z+.079),(u-.068,-.031,z+.128)],
                       m.yellow13 if j%2 else m.ink)
        for u in (-1,1):
            lift.box((.882*d+.071*u,-.013,.619),(.011,.032,.77),m.joint)
    # Low illuminated arrows at the glass balustrade flank the stair approaches.
    for y in (-29.244,-19.996,-7.335,7.335,19.996,29.244):
        x=7.181 if abs(y)<19. else 9.097
        q=a.local((x,y,PLAT+.378),-pi/2)
        q.box((0,0,0),(.436,.047,.219),m.green)
        _arrow_sign(q,0,-.031,0,-1 if y>0 else 1,.241,m.paper)
        for j in (-1,1):q.box((.165*j,.019,0),(.018,.082,.218),m.silver)


def _boarding_markers(a,m):
    """Tactile studs and alighting arrows, mounted on stationary parts only."""
    for car in CAR_Y:
        for offset in DOORS:
            y=car+offset
            for i in range(4):
                for j in range(5):
                    x=4.704+(i-1.5)*.072
                    v=y+(j-2)*.073
                    a.cyl((x,v,PLAT+.026),(x,v,PLAT+.036),.015,m.yellow13,6,.012)
            for side in (-1,1):
                # Outward-pointing arrows on the central lane at each opening.
                a.face([(4.20+u, y+.411*side+v, PLAT+.0016)
                        for u,v in ((-.116,-.022),(.018,-.022),(.018,-.063),
                        (.132,0),(.018,.063),(.018,.022),(-.116,.022))],m.yellow)
                # Enamel warning triangles on the adjacent fixed glass sections.
                q=a.local((3.743,y+1.173*side,PLAT+.991),pi/2)
                q.face([(-.087,0,-.081),(.087,0,-.081),(0,0,.087)],m.ink)
                q.face([(-.068,-.003,-.065),(.068,-.003,-.065),(0,-.003,.067)],m.yellow13)
                _panel(q,0,-.006,.002,.013,.054,m.ink)
                _panel(q,0,-.006,-.044,.013,.012,m.ink)
                _panel(q,0,-.0155,-.124,.237,.052,m.red)
                for k in (-1,1):
                    _arrow_sign(q,.059*k,-.017,-.124,k,.046,m.white)


def _platform(s,m):
    """Side platforms with two openings each, not a sealed slab."""
    for t in (-1,1):
        b=_here(s,'13.11 · '+('北行站台 / Northbound' if t>0 else '南行站台 / Southbound'))
        a=b.local((0,0,0),0 if t==1 else pi)
        _platform_returns(a,t,m)
        _boarding_markers(a,m)
        def floor(x0,x1,lo,hi):
            a.box(((x0+x1)/2,(lo+hi)/2,6.985),(x1-x0,hi-lo,.61),m.concrete)
            a.box(((x0+x1)/2,(lo+hi)/2,7.314),(x1-x0,hi-lo,.052),m.ceramic)
        floor(RIM,5.45,-END,END)
        floor(5.45,7.78,-19.,19.)
        for d in (-1,1):
            floor(5.45,9.63,d*19.,d*35.8)
            floor(5.45,9.63,d*50.2,d*52.79)
            floor(5.45,6.22,d*52.79,d*55.51)
            floor(8.46,9.63,d*52.79,d*55.51)
            floor(5.45,9.63,d*55.51,d*END)
            floor(9.08,9.63,d*35.8,d*50.2)
            a.box((4.53,d*44.30,5.89),(1.84,50.6,1.585),m.concrete)
            for x,w in ((5.836,.772),(9.045,1.17)):
                a.box((x,d*54.15,5.89),(w,2.72,1.585),m.cast)
            for p,q in ((19.,35.8),(50.2,52.79),(55.51,END)):
                a.box((7.54,d*(p+q)/2,5.89),(4.18,q-p,1.585),m.cast)
            a.box((9.34,d*43.,5.89),(.52,14.40,1.585),m.cast)
        a.box((RIM+.115,0,PLAT+.009),(.23,139.15,.024),m.granite)
        a.box((4.71,0,PLAT+.006),(.284,139.15,.015),m.yellow)
        for x in (4.603,4.67,4.743,4.810):
            a.box((x,0,PLAT+.017),(.018,139.1,.009),m.yellow13)
        a.box((3.68,0,PLAT+.024),(.043,139.10,.005),m.rubber)
        # Modular glazed platform screen with animated halves.
        train=(1 if t>0 else 0)
        moving=[]
        for half in (-1,1):
            panel=s.batch(f'13.12 · 半高屏蔽门 {train+1} / PSD {half:+d}')
            arr,dep,d=MOTION[train]
            for f in sorted({1,1440,*range(arr+16,arr+53,3),*range(dep-72,dep-35,3)}):
                amount=_door_open(f,train)
                panel.key(f,_world(-.058*min(1.,amount*9.)*d,.874*half*amount*d,0.),ROT+(pi if d<0 else 0.))
            moving.append(panel)
        centers=sorted(y+q for y in CAR_Y for q in DOORS)
        def gate(b,y,w,dynamic=False,alt=False):
            x=3.661 if dynamic else 3.73
            b.box((x,y,PLAT+.759),(.023,w,1.405),m.door)
            for z in (.098,1.44):
                b.box((x,y,PLAT+z),(.095,w,.135 if z<1 else .061),m.silver)
            for edge in (-1,1):
                b.box((x,y+edge*(w/2-.019),PLAT+.762),(.061,.051,1.399),m.wet)
            b.box((x+.019,y,PLAT+.85),(.016,w,.062),m.orange if alt else m.blue)
            if not dynamic:
                b.box((x,y+w/2,PLAT+.742),(.156,.123,1.485),m.fascia)
                b.box((x,y+w/2,PLAT+1.495),(.165,.126,.097),m.orange)
        prev=-END+.36
        for i,y in enumerate(centers):
            for k,half in enumerate((-1,1)):
                gate(moving[k],y+half*.427,.846,True,i%2==0)
                a.box((4.22,y+half*.931,PLAT+.014),(.787,.047,.008),m.yellow)
            a.box((4.704,y,PLAT+.021),(.319,.415,.016),m.yellow13)
            gap=y-.866-prev
            n=ceil(gap/1.61)
            for j in range(n):gate(a,prev+gap*(j+.5)/n,gap/n-.016)
            prev=y+.866
        gap=END-.36-prev
        for j in range(3):gate(a,prev+gap*(j+.5)/3,gap/3-.016)
        for d in (-1,1):
            # End maintenance gate and the curve-following handrail.
            a.box((4.175,d*(END-.35),8.38),(.95,.11,2.09),m.door)
            a.box((4.175,d*(END-.35),9.41),(.95,.14,.096),m.silver)
            for x in (3.76,4.60):
                a.box((x,d*(END-.35),8.373),(.09,.13,2.15),m.fascia)
            for y0,y1,x in ((0,18.93,7.25),(19.6,55.,9.17)):
                # Visual marker strip on the passenger side of the curtain wall.
                a.box((x,d*(y0+y1)/2,PLAT+2.067),(.12,y1-y0,.513),m.ivory)
                a.box((x-.055,d*(y0+y1)/2,PLAT+2.067),(.034,y1-y0,.388),m.yellow13)
                a.box((x,d*(y0+y1)/2,PLAT+.975),(.059,y1-y0,.065),m.silver)
                for y in _samples(y0,y1,ceil((y1-y0)/2.3)):
                    a.box((x,d*y,PLAT+.479),(.057,.056,.967),m.silver)
            # Built benches at the entrances, with slim stainless backs.
            for y in (11.51,26.3,58.68):
                x=6.76 if y<18 else 8.55
                for i in range(4):
                    u=d*y+(i-1.5)*.527
                    a.box((x,u,PLAT+.46),(.43,.499,.061),m.silver)
                    a.box((x+.203,u,PLAT+.69),(.051,.495,.423),m.fascia)
                for j in (-1,1):
                    a.box((x,d*y+j*.75,PLAT+.244),(.097,.069,.43),m.grid)
            x=5.799
            y=d*10.24
            z=_wave(y)-.57
            a.box((x,y,PLAT+2.48),(1.23,.161,.398),m.dark)
            for j in (-1,1):
                a.box((x+.441*j,y,(PLAT+2.52+z)/2),(.036,.036,z-PLAT-2.52),m.grid)
            # Route rather than a frozen clock on the red information LEDs.
            for j in (-1,1):
                v=a.local((x,y+.088*j,PLAT+2.48),0 if j<0 else pi)
                v.text('开往'+('东直门' if t>0 else '西直门'),
                       (0,-.018,0),.181,m.led,width=1.046,depth=.007)
        # Inter-car fixed screen panels carry the next-stop plates.
        for i in range(-2,3):
            q=a.local((3.768,CAR*i,PLAT),pi/2)
            _lightbox(q,(0,-.012,1.201),m,1.202,.317,.053)
            q.text('知春路' if t<0 else '上地',(-.244,-.053,1.242),
                   .149,m.blue,width=.421,depth=.005)
            q.text('ZHICHUNLU' if t<0 else 'SHANGDI',(-.244,-.053,1.122),
                   .052,m.blue,width=.442,depth=.005)
            q.text('下一站',(.198,-.053,1.208),.075,m.blue,width=.243,depth=.005)
            q.box((.446,-.051,1.195),(.17,.012,.025),m.blue)
            for d in (-1,1):
                q.beam((.521,-.053,1.195),(.456,-.053,1.195+d*.075),.013,.022,m.blue)
            q.box((0,-.05,1.06),(1.19,.013,.044),m.yellow13)
            # Recognisable platform timetable layouts without static train times.
            for dx in (-.415,.415):
                q.box((dx,-.012,.61),(.466,.019,.775),m.paper)
                q.box((dx,-.025,.94),(.446,.011,.084),m.yellow13)
                for j in range(16):
                    q.box((dx,-.029,.868-.039*j),(.43,.011,.011),m.blue if j%2 else m.red)
        # Two physical map cabinets and destination boards on each platform.
        for y,x in ((-26.0,9.0),(0.,7.13),(26.,9.0)):
            q=a.local((x,y,PLAT),-pi/2)
            _lightbox(q,(0,0,2.062),m,3.90,.562)
            q.text('五道口',(0,-.066,2.145),.228,m.ink,width=.979)
            q.text('WUDAOKOU',(0,-.066,1.938),.082,m.ink,width=.796)
            q.text('B' if t<0 else 'A',(-1.47,-.069,2.052),.279,m.ink)
            q.text('A' if t<0 else 'B',(1.47,-.069,2.052),.279,m.ink)
            for d in (-1,1):
                q.box((1.738*d,-.056,2.064),(.201,.016,.035),m.ink)
                for k in (-1,1):
                    q.beam((1.823*d,-.058,2.065),(1.748*d,-.058,2.065+.087*k),.014,.034,m.ink)
            q.box((0,-.046,1.834),(2.10,.013,.057),m.yellow13)
            if y:
                q.box((0,.16,.71),(2.93,.094,1.33),m.silver)
                _panel(q,0,.104,.73,2.78,1.25,m.paper)
                _diagram(q,m,scale=.597,y=.092,z=.718)
            for d in (-1,1):
                q.box((d*1.564,.115,1.04),(.071,.056,2.08),m.fascia)


def _tower(s,m):
    """Slender lattice communications tower on the Heqing Road side."""
    b=s.batch('13.13 · 站西通信塔 / Lattice tower').local((34.,8.,0),ROT)
    s.block([b.xyz((x,y,0))[:2] for x,y in [(-3,-3),(3,-3),(3,3),(-3,3)]],.34)
    b.box((0,0,.16),(5.58,5.58,.55),m.cast)
    def tower_w(z):return max(.535,2.33-.0438*z)
    for k in range(4):
        p=b.local((0,0,0),k*pi/2.)
        p.cyl((2.33,2.33,.12),(.535,.535,41.),.097,m.joint,8,.059)
        p.box((2.33,2.33,.69),(.522,.522,.57),m.cast)
        for i in range(15):
            z0=.65+i*2.69;z1=z0+2.69
            w0,w1=tower_w(z0),tower_w(z1)
            p.beam((-w0,w0,z0),(w0,w0,z0),.066,.068,m.joint)
            p.beam((-w0,w0,z0),(w1,w1,z1),.047,.056,m.joint)
            p.beam((w0,w0,z0),(-w1,w1,z1),.045,.051,m.joint)
        for h in (28.8,36.8,40.5):
            x=tower_w(h)
            y=x+.49
            p.box((0,y,h),(2*y,.108,.13),m.joint)
            p.box((0,y,h+.76),(2*y,.039,.039),m.fascia)
            for i in (-1,0,1):
                p.box((i*y,y,h+.38),(.041,.041,.81),m.joint)
            p.beam((x,x,h-1.19),(y,y,h),.077,.071,m.joint)
            p.beam((0,x,h+.62),(0,y+.42,h+.62),.089,.075,m.joint)
            p.box((0,y+.40,h+.685),(.289,.163,1.73),m.ivory)
    b.cyl((0,0,38.4),(0,0,45.07),.109,m.fascia,8,.055)
    b.cyl((0,0,45.05),(0,0,45.21),.108,m.tail,7)
    for ux in (-.215,.215):
        b.box((ux,0,20.5),(.05,.05,41.),m.joint)
    for i in range(95):
        b.box((0,0,i*.42+.53),(.47,.036,.036),m.joint)


# ---- ZBM15 rolling stock ------------------------------------------------

def _round_rect(x,z,w,h,r,n=3):
    """Counterclockwise corners in a front-facing x,z section."""
    corners=[]
    for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for a in _samples(pi*i/2,pi*(i+1)/2,n):
            corners.append((x+u*(w/2-r)+r*cos(a),z+v*(h/2-r)+r*sin(a)))
    return corners


def _window(q,w,h,z,m,x=0.,r=.075,y=0.):
    """Physical, illuminated passenger compartment behind an open window."""
    outer=_round_rect(x,z,w,h,r)
    inner=_round_rect(x,z,w-.074,h-.073,r-.027)
    v=[(u,y-.020,t) for u,t in outer]+[(u,y-.016,t) for u,t in inner]
    n=len(outer)
    q.mesh(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m.rubber)
    q.face([(u,y-.011,t) for u,t in inner],m.glass)
    # Dark radiused corner insets cover the small triangular glass returns.
    for i,(u,t) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        pts=[(a,y-.018,c) for a,c in outer[4*i:4*i+4]]
        q.face(pts[::-1]+[(x+w*u/2,y-.018,z+h*t/2)],m.band)


def _side(q,w,m):
    """One white passenger bay excluding the neighbouring sliding doors."""
    # Here the outside of the car faces -Y. The curved belt line is a section
    # in world width; the opening stops at a large rubber gasket.
    if w<=.018:return
    a=q.local((0.,0.,0.),pi/2)
    profile=[(-.096,1.067),(-.071,1.067),(-.019,1.44),
             (.0,1.78),(.0,1.933),(.0,2.031),(-.025,2.031),
             (-.025,1.78),(-.044,1.44)]
    # Keep a cavity between the outer skin and the lining for pocket doors.
    _loft(a,[(-x,z) for x,z in profile[::-1]],-w*.5,w*.5,
          [m.body,m.body,m.body,m.train,m.train,m.body,m.body,m.body,m.grid])
    _loft(a,[(.244,1.091),(.207,1.449),(.171,1.832),(.171,2.033),
             (.194,2.033),(.194,1.844),(.226,1.449),(.263,1.091)][::-1],
          -w*.5,w*.5,m.interior)
    if w<.63:
        q.box((0,.03,2.503),(w,.068,.947),m.band)
        return
    frame=min(.722,max(.68,.245*w))
    width=w-2*frame
    for d in (-1,1):
        x=d*(w-frame)/2
        q.box((x,.022,2.50),(frame,.055,.947),m.band)
        q.box((x,.18,2.50),(frame,.022,.947),m.interior)
        q.box((d*(width+.032)/2,.101,2.509),(.032,.144,.901),m.rubber)
    q.box((0,.072,2.084),(width,.152,.106),m.band)
    q.box((0,.072,2.925),(width,.148,.108),m.band)
    _window(q,width,.752,2.504,m)
    q.box((0,-.012,2.644),(width-.06,.018,.013),m.rubber)
    q.box((0,-.013,2.825),(width-.082,.015,.019),m.silver)
    q.box((0,.096,2.124),(width+.029,.151,.013),m.fascia)


def _door_leaf(b,side,half,m):
    """Each leaf has a dark gasket and real see-through window."""
    for j,y in enumerate(DOORS):
        q=b.local((side*1.343,y+half*.334,0),side*pi/2)
        # The pocket doors sit behind the bright bodywork.
        profile=[(.052,1.103),(.002,1.435),(-.014,1.781),(-.014,1.954),
                 (.021,1.954),(.021,1.782),(.038,1.435),(.089,1.104)]
        _loft(q.local((0,0,0),pi/2),profile[::-1],-.331,.331,m.body)
        q.box((0,.003,1.978),(.658,.043,.108),m.train)
        q.box((0,.011,2.072),(.665,.047,.095),m.band)
        q.box((0,.011,2.903),(.665,.047,.089),m.band)
        for d in (-1,1):
            q.box((d*.283,.013,2.49),(.092,.051,.765),m.band)
            q.box((d*.325,-.013,2.351),(.012,.023,1.19),m.wet)
            for (a,h),(c,l) in zip(profile[:2],profile[1:3]):
                q.beam((d*.325,a,h),(d*.325,c,l),.012,.014,m.wet)
        _window(q,.478,.766,2.492,m,r=.061,y=-.003)
        q.box((0,.029,1.177),(.655,.018,.067),m.fascia)
        q.box((0,-.028,2.126),(.34,.013,.023),m.orange)
        # The lining around a closed leaf is white on the cabin side.
        q.box((0,.041,2.03),(.656,.009,.163),m.interior)
        for d in (-1,1):
            q.box((d*.282,.041,2.488),(.083,.009,.757),m.interior)
        q.box((0,.039,2.905),(.657,.006,.076),m.interior)
        q.box((-half*.292,.051,2.788),(.041,.008,.118),m.red)


def _wheelsets(b,m):
    """Bogie frames, steel wheelsets, brake cases and cabinet louvres."""
    for d in (-1,1):
        p=b.local((0.,d*6.3,0.),0.)
        p.box((0,0,.713),(1.62,3.23,.33),m.axle)
        for t in (-1,1):
            _brake_detail(p,m,t)
            p.box((t*.971,0,.563),(.21,3.32,.28),m.axle)
            p.box((t*1.096,0,.543),(.082,1.14,.328),m.case)
            p.box((t*1.14,0,.57),(.041,.78,.185),m.axle)
            for k in (-1,1):
                y=k*1.10
                x=t*.7175
                p.cyl((x-t*.093,y,.42),(x+t*.069,y,.42),.419,m.worn,20)
                p.cyl((x-t*.108,y,.42),(x-t*.080,y,.42),.452,m.axle,20)
                p.cyl((x+t*.072,y,.42),(x+t*.138,y,.42),.339,m.grid,16)
                p.cyl((x+t*.135,y,.42),(t*1.11,y,.42),.157,m.axle,12)
                p.cyl((t*1.113,y,.42),(t*1.173,y,.42),.122,m.case,12)
                p.cyl((t*1.175,y,.42),(t*1.189,y,.42),.073,m.silver,10)
                p.box((t*1.074,y,.638),(.208,.60,.17),m.case)
                p.box((t*1.039,y-.26,.56),(.116,.155,.41),m.axle)
                p.beam((t*1.201,y,.25),(t*1.20,y*.58,.47),.05,.059,m.fascia)
                p.cyl((t*.921,k*.56,.585),(t*.921,k*.56,.882),.169,m.rubber,10)
                if t>0:p.cyl((-.91,y,.42),(.91,y,.42),.091,m.axle,9)
    for y,w,h in ((-8.71,.937,.42),(-3.09,1.84,.55),(-1.18,1.53,.635),
                  (.305,1.13,.547),(2.015,1.682,.651),(3.655,1.135,.507),(8.62,.86,.48)):
        b.box((0,y,.891-h/2),(2.154,w,h),m.grid)
        for t in (-1,1):
            b.box((t*1.11,y,.89-h/2),(.075,w-.06,h-.038),m.case)
            if h>.56:
                for k in range(5):
                    b.box((t*1.161,y,.421+k*.059),(.027,w-.218,.031),m.grid)
            else:
                b.box((t*1.153,y,.53),(.029,w-.198,.056),m.axle)
            for edge in (-1,1):
                u=y+edge*(w/2-.078)
                b.box((t*1.16,u,.78),(.036,.103,.092),m.silver)
                b.box((t*1.183,u,.786),(.017,.057,.021),m.rubber)
                b.box((t*1.164,u,.936-h),(.037,.071,.052),m.gear)
            if w>1.2:
                u=y+w*.232
                b.box((t*1.157,u,.389),(.017,.144,.113),m.axle)
                b.face([(t*1.168,u-t*.035,.368),(t*1.168,u+t*.035,.368),
                        (t*1.168,u,.428)],m.yellow13)
    for t in (-1,1):
        b.cyl((t*1.204,-8.98,.811),(t*1.204,8.98,.811),.04,m.axle,9)
        for k in range(18):
            y=k-8.5
            b.box((t*1.209,y,.82),(.118,.061,.09),m.case)


def _ventilation(b,m):
    for d in (-1,1):
        y=d*5.63
        b.box((0,y,3.63),(1.68,3.16,.178),m.fascia)
        b.box((0,y,3.725),(1.49,2.99,.024),m.ivory)
        for k in (-1,1):
            w=y+.708*k
            b.cyl((0,w,3.729),(0,w,3.761),.593,m.grid,24)
            b.cyl((0,w,3.759),(0,w,3.776),.175,m.fascia,12)
            for i in range(12):
                a=i*pi/12
                b.beam((-.575*cos(a),w-.575*sin(a),3.78),(.575*cos(a),w+.575*sin(a),3.78),.019,.012,m.case)
            for i in range(9):
                b.box((k*.85,y-1.31+.32*i,3.648),(.022,.216,.055),m.grid)
        b.box((d*.48,0,3.65),(.17,8.32,.05),m.grid)
        for k in range(10):
            b.box((d*.48,-3.75+k*.81,3.677),(.196,.047,.033),m.silver)
        b.box((0,d*8.26,3.627),(1.35,.35,.094),m.train)
        for k in (-1,1):
            b.box((k*.867,d*8.19,3.598),(.175,.4,.092),m.ivory)


def _seatbank(b,d,y,m):
    """Shell-moulded six-person bench with blue and yellow seat modules."""
    outline=[(.653,1.503),(.664,1.467),(.712,1.457),(.875,1.455),
             (.995,1.452),(1.059,1.469),(1.086,1.523),(1.155,1.898),
             (1.142,1.921),(1.116,1.921),(1.092,1.899),(1.055,1.696),
             (1.026,1.609),(.996,1.566),(.947,1.538),(.851,1.529),
             (.736,1.531),(.684,1.533),(.662,1.524)]
    profile=[(d*x,z) for x,z in outline][::d]
    b.box((d*1.011,y,1.302),(.226,2.622,.329),m.case)
    b.box((d*.859,y,1.435),(.453,2.717,.065),m.silver)
    for j in range(6):
        u=y+(j-2.5)*.452
        mat=m.priority if j in (0,5) else m.seat
        _loft(b,profile,u-.225,u+.225,mat)
        if mat==m.priority:
            # Inset reserved-seat label on the sloping back.
            b.face([(d*x,u+k*d,z) for x,k,z in
                    ((1.066,-.131,1.798),(1.066,.131,1.798),
                     (1.082,.131,1.877),(1.082,-.131,1.877))][::-1],m.magenta)
            heart=[(0,.013),(.011,.022),(.021,.019),(.025,.008),
                   (.018,-.004),(0,-.023),(-.018,-.004),(-.025,.008),
                   (-.021,.019),(-.011,.022)]
            b.face([(d*(1.071+.202*h),u+d*(.088+w),1.837+h) for w,h in heart],m.interior)
    for k in (-1,1):
        u=y+k*1.396
        _hose(b,[(d*.993,u,1.446),(d*.706,u,1.446),(d*.651,u,1.479),
                 (d*.641,u,1.541),(d*.641,u,2.366),(d*.675,u,2.534),
                 (d*.807,u,2.759),(d*.829,u,2.885)],.019,m.silver)
        # Angled white armrest with an inset frosted panel.
        shell=[(.666,1.49),(.708,1.458),(1.126,1.458),(1.142,1.524),
               (1.144,1.916),(1.09,1.93),(.719,1.772),(.676,1.729)]
        inner=[(.717,1.556),(1.082,1.556),(1.103,1.583),
               (1.103,1.852),(.745,1.701),(.712,1.663)]
        _loft(b,[(d*x,z) for x,z in shell][::d],u-.023,u+.023,m.interior)
        _loft(b,[(d*x,z) for x,z in inner][::d],u-.026,u+.026,m.ivory)
        b.box((d*1.184,u-.209*k,2.056),(.019,.211,.087),m.magenta)
        b.box((d*1.182,u-.268*k,2.829),(.016,.148,.198),m.red)
    _hose(b,[(d*.985,y,1.441),(d*.704,y,1.446),(d*.665,y,1.502),
             (d*.665,y,2.399),(d*.707,y,2.531),(d*.806,y,2.763),
             (d*.829,y,2.896)],.018,m.silver)


def _handgrip(b,m):
    """Moulded triangular grip swept around a rounded, closed centreline."""
    b.cyl((0,-.024,2.887),(0,.024,2.887),.027,m.case,8)
    b.box((0,0,2.811),(.013,.033,.126),m.wet)
    b.cyl((-.011,0,2.783),(.011,0,2.783),.009,m.silver,8)
    b.cyl((0,0,2.729),(0,0,2.759),.022,m.handle,8,.017)
    right=[(0.,2.738),(.024,2.734),(.045,2.722),(.062,2.703),
           (.07,2.684),(.068,2.668),(.056,2.655),(.036,2.649),(0.,2.651)]
    ring=right+[(-u,h) for u,h in right[-2:0:-1]]
    verts=[]; faces=[]
    n=6
    for i,(u,h) in enumerate(ring):
        a,c=ring[i-1];x,z=ring[(i+1)%len(ring)]
        dy,dz=x-a,z-c
        length=hypot(dy,dz)
        r=.0115 if h<2.658 else .0096
        for j in range(n):
            t=j*2*pi/n
            verts.append((r*cos(t),u-dz/length*r*sin(t),h+dy/length*r*sin(t)))
            lo=i*n; hi=((i+1)%len(ring))*n
            k=(j+1)%n
            faces.append((lo+j,hi+j,hi+k,lo+k))
    b.mesh(verts,faces,m.handle,smooth=True)


def _saloon_signs(b,d,y,m):
    """Recessed monitors, window markings and printed network diagrams."""
    # The casing stops before the retracted door leaves. Only the central
    # window in each car side carries a green ventilation label.
    b.box((d*1.193,y,3.081),(.215,1.632,.224),m.interior)
    b.box((d*1.206,y,2.925),(.083,1.606,.095),m.interior)
    q=b.local((d*1.083,y,3.077),-d*pi/2)
    q.box((0,0,0),(.402,.032,.185),m.rubber)
    _panel(q,0,-.019,0,.369,.157,m.lens)
    if y==0.:
        w=b.local((d*1.163,y,2.925),-d*pi/2)
        _panel(w,0,0,0,.72,.064,m.green)
        w.text('紧急通风窗',(0,-.004,.001),.039,m.console,width=.351,depth=.003)
        for k in (-1,1):
            x=.308*k
            w.face([(x+u,-.002,z) for u,z in [(-.003,.019),(-.003,0),
                    (-.013,0),(0,-.018),(.013,0),(.003,0),(.003,.019)]],m.console)
    if (d>0)==(y==0.):
        # Fixed to the inside reveal rather than the moving train window.
        w=b.local((d*1.184,y+d*1.163,2.409),-d*pi/2)
        w.box((0,0,0),(.455,.006,.456),m.console)
        _panel(w,0,-.004,.199,.453,.056,m.blue)
        _logo(w,-.159,-.006,.2,.019,m.interior)
        w.text('北京地铁',(-.018,-.009,.201),.031,m.console,width=.197,depth=.003)
        _diagram(w,m,.104,-.006,.039,relief=.129)
        for r in range(2):
            for i,colour in enumerate((m.blue,m.cyan,m.red,m.green,m.yellow13,m.magenta)):
                _panel(w,.062*(i-2.5),-.006,-.096-r*.054,.042,.017,colour)
    else:
        # Group of prohibition pictograms on the overhead white panel.
        for i in range(3):
            x=.556+.068*i
            for z,r,mat in ((-.006,.023,m.red),(-.008,.017,m.interior)):
                q.face([(x+r*cos(j*pi/6),z,r*sin(j*pi/6)) for j in range(12)],mat)
            q.beam((x-.015,-.011,.015),(x+.015,-.011,-.015),.004,.005,m.red)


def _saloon(b,m,cab):
    """Unoccupied car interior, transverse lighting and longitudinal seats."""
    y0,y1=-9.47,7.58 if cab else 9.47
    b.box((0,(y0+y1)/2,3.237),(2.52,y1-y0,.084),m.interior)
    b.box((0,(y0+y1)/2,1.109),(2.287,y1-y0,.009),m.floor)
    b.cyl((0,y0,2.898),(0,y1,2.898),.022,m.silver,8)
    for y in DOORS:
        b.torus((0,y,2.898),(0,0,1),.392,.019,m.silver,20,6)
        for d in (-1,1):
            b.cyl((.392*d,y,2.898),(.392*d,y,3.209),.019,m.silver,7)
    for d in (-1,1):
        # Wheelchair bays with parallel handrails at each open gangway.
        for y in ([-8.38] if cab else [-8.38,8.38]):
            for z in (1.797,2.027):
                b.cyl((d*1.19,y-.793,z),(d*1.19,y+.793,z),.017,m.silver,8)
                for n in (-1,1):
                    b.cyl((d*1.19,y+n*.758,z),(d*1.31,y+n*.758,z),.018,m.silver,8)
            b.box((d*1.243,y,1.533),(.079,.713,.289),m.cyan)
            b.box((d*1.185,y,1.653),(.104,.291,.074),m.rubber)
            b.box((d*1.121,y,1.646),(.036,.092,.066),m.orange)
        for y in (-4.42,0.,4.42):
            _seatbank(b,d,y,m)
            _saloon_signs(b,d,y,m)
        for y in DOORS:
            b.box((d*.88,y,1.116),(.516,1.422,.006),m.priority)
            b.box((d*.70,y,3.164),(.245,4.318,.047),m.saloon)
            b.box((d*1.181,y,3.069),(.163,1.338,.186),m.interior)
            b.box((d*1.096,y,3.049),(.023,.872,.153),m.ink)
            b.box((d*1.081,y,3.049),(.011,.783,.124),m.console)
            b.box((d*1.074,y,3.061),(.007,.711,.017),m.yellow13)
            for j in range(7):
                u=y+(j-3)*.093
                b.cyl((d*1.07,u,3.06),(d*1.065,u,3.06),.014,
                      m.go if j==2 else m.blue,7)
            for t in (-1,1):
                u=y+t*.839
                b.cyl((d*.832,u,2.886),(d*.832,u,3.21),.016,m.silver,7)
        for t in (.338,.366,.395,1.013,1.048):
            b.box((d*t,(y1+y0)*.5,3.193),(.013,y1-y0,.013),m.grid)
        b.cyl((d*.832,y0,2.887),(d*.832,y1,2.887),.023,m.silver,8)
        for j in range(24):
            y=-7.58+j*.65
            if j==7:y+=.159  # Miss the adjacent curved stanchion.
            _handgrip(b.local((d*.832,y,0),.081*sin(j*1.27+2.68*d)),m)
    if cab:
        # A shallow bulkhead and central door, visible through the two
        # differently sized windscreens. The compartment is unoccupied.
        b.box((0,7.554,2.16),(2.65,.122,2.113),m.bulkhead)
        b.box((0,7.636,2.042),(.779,.059,1.998),m.fascia)
        b.box((0,7.683,2.051),(.725,.033,1.941),m.bulkhead)
        b.box((0,7.711,2.439),(.583,.026,.793),m.grid)
        b.box((0,7.731,2.439),(.536,.023,.741),m.carglass)
        b.box((.267,7.755,1.827),(.117,.063,.034),m.silver)
        for d in (-1,1):
            b.box((d*.835,7.646,2.275),(.692,.076,1.209),m.silver)
            b.box((d*.835,7.703,2.279),(.639,.041,1.148),m.bulkhead)
            for z in (1.851,2.473,2.71):
                b.box((d*.835,7.732,z),(.598,.025,.018),m.case)
            for i in range(3):
                b.cyl((d*.835+i*.094-.103,7.733,2.343),
                      (d*.835+i*.094-.103,7.768,2.343),.019,m.orange if i==1 else m.grid,8)
            b.box((d*1.098,7.755,2.113),(.031,.046,.176),m.grid)
        b.box((0,8.849,1.073),(2.35,1.52,.07),m.grid)
        b.box((.466,8.269,1.348),(.39,.428,.435),m.grid)
        b.box((.469,8.264,1.612),(.479,.482,.12),m.cab)
        b.box((.469,8.033,1.992),(.501,.114,.79),m.band)
        b.box((.469,8.033,2.424),(.371,.126,.159),m.band)
        for d in (-1,1):
            b.box((.466+.286*d,8.326,1.847),(.073,.394,.065),m.rubber)
            b.box((.466+.286*d,8.234,1.771),(.041,.054,.21),m.grid)
        b.box((.476,9.083,1.549),(1.186,.46,.802),m.case)
        b.box((.479,9.101,2.015),(1.161,.62,.16),m.console)
        b.box((.479,9.311,2.093),(1.12,.308,.137),m.console)
        b.box((.476,9.465,2.071),(1.054,.023,.14),m.interior)
        b.box((.906,9.482,2.047),(.113,.016,.071),m.yellow13)
        b.box((.407,9.476,2.09),(.491,.047,.125),m.wet)
        for t in (-1,1):
            x=.407+.087*t
            b.cyl((x,9.476,2.091),(x,9.511,2.091),.047,m.silver,13)
            b.cyl((x,9.512,2.091),(x,9.521,2.091),.038,m.dark,13)
        b.box((.482,8.98,2.157),(.752,.155,.187),m.dark)
        b.box((.482,8.881,2.165),(.539,.075,.13),m.blue)
        b.box((.913,9.251,2.167),(.126,.139,.043),m.white)
        b.box((.145,9.389,2.133),(.129,.107,.072),m.yellow13)
        for d in (-1,1):
            b.box((d*.629,9.128,3.078),(1.184,.299,.318),m.cab)
            b.box((d*.558,9.115,2.977),(.913,.163,.079),m.black)
        b.box((.482,9.335,2.891),(1.111,.034,.063),m.fascia)
        b.box((.482,9.345,2.854),(1.119,.068,.027),m.console)
        b.box((.482,9.351,2.823),(1.119,.034,.015),m.silver)
        b.box((0,8.624,3.245),(1.302,.346,.041),m.tube)
        # Interior handle and emergency door threshold behind the narrow pane.
        b.box((-.589,9.224,1.783),(.696,.105,.493),m.cab)
        b.cyl((-.281,9.33,1.911),(-.281,9.33,2.201),.014,m.silver,8)
        b.cyl((-.281,9.33,2.201),(-.215,9.312,2.201),.014,m.silver,8)
        b.box((-.618,9.347,2.033),(.262,.058,.043),m.yellow13)


def _cab_side(q,w,m):
    """The service door beside the cab has a narrower, functional side light."""
    _loft(q.local((0,0,0),pi/2),
          [(.144,1.067),(.081,2.031),(.0,2.031),(.0,1.78),(.019,1.44),
           (.071,1.067)],-w*.5,w*.5,m.body)
    for d in (-1,1):
        q.box((d*(w+.362)/4,.041,2.50),((w-.362)/2,.082,.949),m.body)
        q.box((d*.358,-.007,2.367),(.011,.012,1.102),m.axle)
        q.beam((d*.358,-.007,1.816),(d*.358,.015,1.441),.011,.011,m.axle)
        q.beam((d*.358,.015,1.441),(d*.358,.066,1.095),.011,.011,m.axle)
        q.box((d*.301,-.014,2.016),(.016,.041,.231),m.fascia)
    q.box((0,.038,2.087),(.362,.076,.114),m.body)
    q.box((0,.038,2.921),(.362,.076,.115),m.body)
    _window(q,.362,.72,2.504,m,r=.049)
    q.box((0,-.008,2.919),(.73,.014,.012),m.grid)
    q.cyl((.251,-.039,1.617),(.251,-.039,2.094),.011,m.silver,8)
    for z in (1.625,2.088):q.cyl((.251,-.039,z),(.251,.03,z),.013,m.silver,8)
    q.box((0,.052,1.171),(.471,.016,.073),m.axle)
    q.box((0,-.005,2.943),(.617,.009,.012),m.grid)


def _car_number(b,m,label):
    """Ink on the curved waist below both outer passenger bays.

    Use the front faces of the same font outlines as the station signs. Each
    glyph follows the slight inward slope of the body rather than floating on
    a signboard. The last digit numbers cars from the Xizhimen end.
    """
    from typekit import glyph
    verts=[];faces=[];advance=0.
    for ch in label:
        width,v,f=glyph(ch,False)
        indices={}
        for j,(u,d,h) in enumerate(v):
            if d:continue
            indices[j]=len(verts)
            verts.append((u+advance,h))
        for face in f:
            if all(k in indices for k in face):
                faces.append(tuple(indices[k] for k in face))
        advance+=width+35
    x,z=zip(*verts)
    cx,cz=(min(x)+max(x))*.5,(min(z)+max(z))*.5
    sx=.428/(max(x)-min(x))
    sz=.091/(max(z)-min(z))
    for side in (-1,1):
        for y in (-4.42,4.42):
            points=[]
            for u,h in verts:
                v=1.569+(h-cz)*sz
                points.append((side*(1.3596+.019/.34*(v-1.44)),y+side*(u-cx)*sx,v))
            b.mesh(points,faces,m.band)


def _brake_detail(p,m,t):
    """Curved brake lines and jointed castings, repeated with the bogie."""
    p.box((t*1.164,0,.549),(.031,.387,.239),m.grid)
    p.box((t*1.187,0,.541),(.024,.282,.197),m.gear)
    for k in (-1,1):
        y=k*1.10
        p.cyl((t*1.144,.086*k,.569),(t*1.212,.086*k,.569),.052,m.ivory,9)
        p.cyl((t*1.211,.086*k,.569),(t*1.232,.086*k,.569),.034,m.ink,8)
        _hose(p,[(t*1.227,.086*k,.565),(t*1.251,.137*k,.491),
                 (t*1.258,.141*k,.348),(t*1.244,.232*k,.253),
                 (t*1.226,.424*k,.238),(t*1.213,.604*k,.277),
                 (t*1.202,.681*k,.397),(t*1.192,.701*k,.54)],.018,m.black)
        _hose(p,[(t*1.191,1.592*k,.798),(t*1.219,1.458*k,.681),
                 (t*1.221,1.446*k,.443),(t*1.213,1.405*k,.337),
                 (t*1.192,1.282*k,.314),(t*1.181,1.192*k,.395)],.012,m.gear)
        p.cyl((t*1.187,k*.706,.471),(t*1.187,k*.706,.744),.038,m.silver,9)
        for z in (.51,.572,.631,.689,.741):
            p.cyl((t*1.187,k*.706,z),(t*1.187,k*.706,z+.019),.056,m.axle,8)
        p.box((t*1.183,1.415*k,.548),(.083,.086,.189),m.case)
        p.box((t*1.233,1.415*k,.611),(.018,.058,.027),m.red)
        p.box((t*1.23,k*.212,.66),(.037,.104,.036),m.silver)
        for u in (-1,1):
            p.cyl((t*1.187,y+.063*u,.418),(t*1.201,y+.063*u,.418),
                  .014,m.brown,6)
    _hose(p,[(t*1.184,-.98,.742),(t*1.189,-.528,.742),
             (t*1.186,-.376,.704),(t*1.186,.505,.704),
             (t*1.186,.617,.742),(t*1.186,.978,.742)],.011,m.brown)


def _gangway(b,y,m,direction):
    """Half of a through gangway. Opposing halves meet at the car joint."""
    def arch(u,v,h,H,w,r=.117):
        return [(-u,1.106),(-u,h-r),(-u+r,h),(u-r,h),
                (u,h-r),(u,1.106),(v,1.106),(v,H-w),
                (v-w,H),(-v+w,H),(-v,H-w),(-v,1.106)]
    # A clear central passage with a folded rubber bellows and a steel plate.
    _loft(b,arch(.793,1.255,3.045,3.237,.151),y-.071,y+.071,m.ivory)
    mid=y+.1375*direction
    _loft(b,arch(.794,1.116,3.051,3.24,.148),mid-.1375,mid+.1375,m.rubber)
    b.box((0,mid,1.047),(2.235,.275,.118),m.grid)
    b.box((0,mid,1.109),(1.566,.259,.012),m.case)
    for k in (-1,1):
        v=y-.091*direction
        b.cyl((k*.836,v,1.243),(k*.836,v,2.818),.018,m.silver,7)
        b.box((k*1.034,v,2.243),(.247,.042,.683),m.fascia)
        b.box((k*1.034,v-.023*direction,2.44),(.195,.015,.057),m.yellow13)
        for h in (1.337,2.715):
            b.cyl((k*.836,v,h),(k*.836,y,h),.017,m.silver,7)
    for i in range(3):
        v=y+direction*(.039+i*.091)
        _loft(b,arch(.779,1.191,3.031,3.274,.154),v-.02,v+.02,m.grid)
        b.box((0,v,1.116),(1.543,.009,.007),m.rubber)
    b.box((0,y-.167*direction,3.101),(1.061,.117,.058),m.saloon)
    b.box((0,y+direction*.122,.67),(.482,.267,.193),m.axle)


def _body(b,m,role):
    """Body at the axle datum; rear cars reverse the cab on the same bogies."""
    # Rotate the shell for the trailing car, retaining the correct side for
    # boarding. Doors share one unrotated animated mesh on the outer side.
    cab=role!='mid'
    reverse=role=='back'
    q=b.local((0,0,0),pi if reverse else 0.)
    lo,hi=-9.565,8.458 if cab else 9.565
    _wheelsets(q,m)
    _ventilation(q,m)
    _saloon(q,m,cab)
    _gangway(q,lo,m,-1)
    if not cab:_gangway(q,hi,m,1)
    _loft(q,[(-1.227,.842),(1.227,.842),(1.326,.952),(1.35,1.106),
             (-1.35,1.106),(-1.326,.952)],lo,hi,
          [m.grid,m.train,m.train,m.granite,m.train,m.train])
    # Smooth rolled shoulder above the windows. The B-section has a convex
    # waistline and a narrower crown, with only a fine yellow pinstripe.
    shape=[(-1.374,2.968),(1.374,2.968),(1.357,3.095),(1.327,3.195),
           (1.279,3.318),(1.198,3.443),(1.083,3.515),(.913,3.566),
           (.612,3.603),(0.,3.619),(-.612,3.603),(-.913,3.566),
           (-1.083,3.515),(-1.198,3.443),(-1.279,3.318),(-1.327,3.195),(-1.357,3.095)]
    # Leave a full-height saloon rather than filling it with a roof beam.
    crown=shape[1:]+[shape[0]]
    shell=crown+[(x*.938,z-.026 if z<3.05 else z-.065) for x,z in reversed(crown)]
    mm=[m.body,m.body,m.train,m.train,m.train,m.train,m.train,m.train,
        m.train,m.train,m.train,m.train,m.train,m.train,m.body,m.body]
    _loft(q,shell,lo,hi,mm+[m.body]+[m.ivory]*16+[m.body])
    # Actual sliding door openings down both sides.
    for side in (-1,1):
        edge=lo
        for y in DOORS:
            w=y-.677-edge
            _side(q.local((side*1.377,edge+w/2,0),side*pi/2),w,m)
            for c in (-1,1):
                t=y+c*.696
                q.box((1.352*side,t,2.397),(.043,.027,1.247),m.rubber)
                q.beam((1.292*side,t,1.121),(1.344*side,t,1.441),.029,.019,m.rubber)
                q.beam((1.344*side,t,1.441),(1.364*side,t,1.781),.029,.019,m.rubber)
            q.box((1.343*side,y,1.097),(.093,1.316,.016),m.silver)
            q.box((1.362*side,y,2.964),(.023,1.356,.037),m.band)
            q.box((1.347*side,y,3.103),(.081,1.384,.061),m.fascia)
            q.box((1.342*side,y,3.178),(.038,.081,.045),m.red)
            edge=y+.677
        end_bay=q.local((side*1.377,(hi+edge)*.5,0),side*pi/2)
        if cab:_cab_side(end_bay,hi-edge,m)
        else:_side(end_bay,hi-edge,m)
        if side==(1 if reverse else -1):
            for h in (-1,1):_door_leaf(q,side,h,m)
        # Stainless sill, two inspection lamps and panel latches.
        q.box((side*1.349,(lo+hi)/2,1.022),(.057,hi-lo,.142),m.train)
        for z in (2.921,3.032):
            q.cyl((side*1.358,.832,z),(side*1.392,.832,z),.036,m.silver,9)
            q.cyl((side*1.394,.832,z),(side*1.409,.832,z),.023,m.red,8)
        for u in (-5.57,-1.37,1.37,5.57):
            q.box((side*1.378,u,1.016),(.015,.027,.079),m.gear)
        q.box((side*1.341,-8.641,3.106),(.034,.357,.068),m.ivory)
        q.box((side*1.361,-8.698,3.111),(.017,.153,.036),m.cyan)


def _fillet(path,r,n=3):
    """Quadratic fillets on a closed 2D outline with short-edge clamping."""
    pts=[]
    for i,(x,y) in enumerate(path):
        def toward(j):
            u,v=path[j%len(path)]
            t=min(.474,r/max(1.e-5,hypot(u-x,v-y)))
            return x+t*(u-x),y+t*(v-y)
        a,b=toward(i-1),toward(i+1)
        for t in _samples(0.,1.,n):
            pts.append(tuple(p*(1.-t)**2+q*2.*t*(1.-t)+u*t*t for p,q,u in zip(a,(x,y),b)))
    return pts


def _hose(b,points,r,m):
    for p,q in zip(points,points[1:]):
        b.cyl(p,q,r,m,6)


def _nose(b,m,train,tail):
    """Chamfered cab, glazed emergency exit, daylight strips and coupler."""
    a=b.local((0,0,0),0. if tail else pi)
    # The front coordinate frame looks at an approaching cab, so its X is
    # screen-right and forward is -Y. The face is genuinely raked backwards.
    def p(u,v,e=0.):
        return u,-9.615+.101*(v-1.66)-e,v
    def plate(path,mat,e=.0):
        ar=sum(u*z-v*x for (u,v),(x,z) in zip(path,path[1:]+path[:1]))
        a.face([p(u,v,e) for u,v in (path if ar>0 else path[::-1])],mat)
    def rect(x,z,w,h,mat,e=0.):
        plate([(x-w/2,z-h/2),(x+w/2,z-h/2),
               (x+w/2,z+h/2),(x-w/2,z+h/2)],mat,e)
    def gasket(x,z,w,h,r):
        outer=_round_rect(x,z,w,h,r,5)
        inner=_round_rect(x,z,w-.064,h-.063,r-.021,5)
        n=len(inner)
        a.mesh([p(u,v,.021) for u,v in outer]+[p(u,v,.030) for u,v in inner],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m.rubber)
        # Seat the glass behind the inner stop, sealing the exposed return
        # between the raked rubber surround and the laminated pane.
        a.mesh([p(u,v,e) for e in (.030,.010) for u,v in inner],
               [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m.cab)
        plate(inner,m.carglass,.010)
        for k,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            pts=outer[k*6:(k+1)*6]+[(x+u*w/2,z+v*h/2)]
            plate(pts,m.cab,.018)
    # Smooth fibreglass shell, rolling from the standard car profile through
    # the sloped bulwarks to the planar windshield.
    outer=[(.0,.98),(.405,.98),(.465,.929),(.52,.718),(.61,.649),
           (.965,.64),(1.15,.693),(1.225,.824),(1.259,1.04),
           (1.276,1.339),(1.271,1.68),(1.239,2.099),(1.205,2.721),
           (1.166,3.187),(1.099,3.361),(1.015,3.45),(.91,3.504),
           (.75,3.55),(.50,3.576),(.0,3.59)]
    back=[(.0,.89),(.405,.89),(.482,.89),(.57,.89),(.71,.89),
          (1.03,.89),(1.214,.89),(1.297,.95),(1.35,1.04),
          (1.374,1.339),(1.377,1.68),(1.377,2.10),(1.377,2.72),
          (1.332,3.187),(1.259,3.361),(1.191,3.45),(1.098,3.511),
          (.915,3.565),(.61,3.603),(.0,3.619)]
    rings=((0.,0.),(.57,.024),(.79,.14),(.916,.362),(.98,.699),(1.,1.))
    for d in (-1,1):
        verts=[];faces=[];materials=[]
        for k,(t,f) in enumerate(rings):
            for i,((u,v),(x,z)) in enumerate(zip(outer,back)):
                y=p(u,v)[1]
                verts.append((d*(f*u+(1.-f)*x),-8.453+t*(y+8.453),v*f+(1.-f)*z))
                if i and k:
                    j=len(verts)-1;n=len(outer)
                    quad=(j-n-1,j-1,j,j-n)
                    faces.append(quad if d>0 else quad[::-1])
                    if (k>=3 and i>=15) or (k>=4 and i>=14):
                        materials.append(m.cab)
                    elif k==1 and 7<i<14:
                        materials.append(m.body)
                    else:
                        materials.append(m.train)
        a.mesh(verts,faces,materials,smooth=True)
        # Keep the unpainted edges at the exact return of the shell.
        # A single yellow infill avoids a bright crease through the visor.
        plate([(d*x,z) for x,z in outer[:14]+[(1.101,3.187),
              (1.036,2.202),(1.036,1.927),(0.,1.927)]],m.train)
        plate([(d*x,z) for x,z in outer[13:]+[(0.,3.325),
              (1.057,3.325),(1.068,3.187)]],m.cab,.002)
    # Centre: a real aperture for each laminated pane. Black seam between the
    # driving cab window and the narrow forward evacuation door.
    chin=[(.53,.696),(.478,.815),(.442,.91),(.396,1.16),(.391,1.201),
          (.392,1.232),(.398,1.258),(.413,1.285),(.442,1.316),
          (.993,1.856),(1.021,1.893),(1.036,1.925),(1.043,1.964)]
    plate([(-x,z) for x,z in chin]+chin[::-1]+[(.463,.696),(.431,.796),
           (.412,.843),(.394,.866),(.367,.874),(-.367,.874),
           (-.394,.866),(-.412,.843),(-.431,.796),(-.463,.696)],m.cab,.013)
    plate([(-1.037,1.952),(-1.037,3.313),(.072,3.313),(.072,1.952),
           (.235,1.952),(.235,3.013),(.934,3.013),(.934,1.952),
           (1.044,1.952),(1.131,2.399),(1.14,3.201),(1.11,3.348),
           (1.015,3.45),(.91,3.504),(.75,3.55),(.50,3.576),
           (.0,3.590),(-.50,3.576),(-.75,3.55),(-.91,3.504),
           (-1.015,3.45),(-1.11,3.348),(-1.14,3.201),(-1.131,2.399),
           (-1.044,1.952)],m.cab,.013)
    # Gentle bulge at the top of the black mask yields a continuous moving
    # reflection between the visor and the roof, also from high angles.
    curve=[(3.314,1.086,.014),(3.352,1.066,.016),(3.392,1.032,.017),
           (3.437,1.001,.018),(3.486,.899,.018),(3.523,.79,.017),
           (3.558,.598,.016),(3.579,.367,.015),(3.588,.062,.014)]
    cols=13
    v=[p(t*u,z,.014+(e-.014)*(1.-t*t)) for z,u,e in curve
       for t in _samples(-1.,1.,cols-1)]
    a.mesh(v,[(j,j+1,j+1+cols,j+cols) for i in range(len(curve)-1)
              for j in range(i*cols,(i+1)*cols-1)],m.cab,smooth=True)
    for d in (-1,1):
        plate([(d*x,z) for x,z in [(1.014,1.923),(1.103,2.215),(1.147,2.559),
               (1.173,3.095),(1.166,3.187),(1.099,3.361),(1.015,3.45),(1.074,3.204),
               (1.059,2.398)]],m.cab,.019)
    gasket(-.4825,2.6325,1.109,1.361,.103)
    gasket(.5845,2.4825,.699,1.061,.091)
    # Door cut line in the black end mask.
    for (x1,z1),(x2,z2) in zip(((.205,1.017),(.205,3.304),(1.037,3.304)),
                                ((.205,3.304),(1.037,3.304),(1.037,1.91))):
        a.beam(p(x1,z1,.024),p(x2,z2,.024),.014,.014,m.black)
    a.beam(p(.156,1.019,.029),p(1.035,1.019,.029),.007,.009,m.black)
    a.beam(p(1.035,1.019,.029),p(1.035,1.414,.029),.008,.009,m.black)
    rect(-.487,3.121,.886,.239,m.black,.032)
    rect(-.487,3.127,.786,.152,m.windshield,.037)
    # Text lies on separate shallow plates. The small edge offset clears
    # the raked surface throughout the full glyph height.
    dest='西直门' if train==0 else '东直门'
    a.text('开往  '+dest,p(-.478,3.118,.053),.081,m.led,width=.671,depth=.005)
    for i in (-1,0,1):
        rect(-.483,3.118+.029*i,.689,.003,m.cab,.059)
    rect(-.012,3.125,.096,.069,m.case,.043)
    # Slightly inclined red lettering cast onto the curved dark end mask.
    from typekit import glyph
    for ch,x in (('北',-.169),('京',.071)):
        _,v,f=glyph(ch,True)
        u,_,z=zip(*v)
        xm,zm=(min(u)+max(u))*.5,(min(z)+max(z))*.5
        sx=.158/(max(u)-min(u))
        sz=.177/(max(z)-min(z))
        coords=[]
        for u,y,z in v:
            w=(u-xm)*sx; h=(z-zm)*sz
            coords.append(p(x+w+.276*h,1.415+h+.069*w,.039-.006*y))
        a.mesh(coords,f,m.trainlogo)
    a.text('13  00'+('1' if train==0 else '6'),p(-.063,1.114,.041),.109,m.trainlogo,width=.465,depth=.007,bold=False)
    # Wiper arm and exposed linkage.
    hatch=[(-.515,1.894),(.133,1.884),(.124,1.603),(-.262,1.594)]
    plate(_fillet(hatch,.058,5),m.black,.042)
    plate(_fillet([(-.485,1.881),(.12,1.872),(.112,1.615),
                   (-.255,1.607)],.053,5),m.band,.048)
    a.beam(p(-.116,1.734,.068),p(-.026,1.823,.074),.022,.020,m.black)
    a.beam(p(-.026,1.823,.074),p(.044,2.651,.074),.019,.026,m.black)
    a.beam(p(.038,2.056,.083),p(.07,2.939,.082),.028,.032,m.rubber)
    for x,z in ((-.117,1.724),(-.032,1.824),(.042,2.482)):
        a.cyl(p(x,z,.064),p(x,z,.094),.018,m.silver,10)
    for x,z in ((-.421,1.844),(-.221,1.649),(.071,1.84),(.062,1.657)):
        a.cyl(p(x,z,.045),p(x,z,.057),.012,m.silver,9)
    for z in (1.877,3.297):
        a.box(p(.208,z,.026),(.028,.023,.059),m.grid)
    for d in (-1,1):
        # Filleted graphite bezels, anodised rims, two small projector
        # reflectors and a recessed red marker strip behind the glazing.
        shape=_fillet([(.607,1.31),(.633,1.413),(1.13,1.938),
                       (1.199,1.987),(1.219,1.914),(.897,.996),
                       (.828,.963),(.774,1.013)],.083,5)
        layers=[]
        for f,e in ((1.,.017),(.942,.033),(.827,.037),(.791,.024)):
            layers.append([(d*(.892+(u-.892)*f),1.396+(z-1.396)*f) for u,z in shape])
        for k,(edge,inner) in enumerate(zip(layers,layers[1:])):
            hi=(.021,.035,.039,.027)
            pts=[p(u,z,hi[k]) for u,z in edge]+[p(u,z,hi[k+1]) for u,z in inner]
            n=len(edge)
            a.mesh(pts,[(j,(j+1)%n,(j+1)%n+n,n+j) for j in range(n)],
                   (m.band,m.cab,m.rubber)[k])
        plate(layers[-1],m.lens,.023)
        a.beam(p(d*.853,1.088,.038),p(d*1.082,1.743,.038),.013,.024,m.dark)
        a.beam(p(d*.853,1.111,.053),p(d*1.078,1.744,.053),
               .016,.014,m.redlight if tail else m.marker)
        for u,z,r in ((.825,1.313,.052),(.908,1.482,.033)):
            a.cyl(p(d*u,z,.024),p(d*u,z,.048),r+.012,m.black,16)
            a.cyl(p(d*u,z,.049),p(d*u,z,.057),r,m.grid,16)
            a.cyl(p(d*u,z,.058),p(d*u,z,.062),r*.782,m.lens,16)
            a.cyl(p(d*u,z,.062),p(d*u,z,.065),r*(.387 if tail else .632),m.case if tail else m.head,12)
            for e in (-1,1):
                a.cyl(p(d*u+.015*e,z+.013,.066),p(d*u+.015*e,z+.013,.069),.006,m.silver,7)
        for u,z in ((.776,1.362),(.857,1.041),(1.063,1.702)):
            a.cyl(p(d*u,z,.037),p(d*u,z,.041),.007,m.silver,7)
        plate(layers[2],m.carglass,.074)
        rect(d*.893,.875,.246,.228,m.black,.019)
        for i in range(4):
            z=.789+i*.058
            a.box(p(d*.891,z,.036),(.251,.057,.031),m.rubber)
            a.box(p(d*.891,z+.011,.062),(.254,.013,.009),m.grid)
        a.beam(p(d*1.025,.798,.017),p(d*1.167,.814,.014),.009,.008,m.axle)
        a.box((d*.863,-8.819,3.557),(.189,.404,.088),m.body)
        a.box((d*.865,-8.815,3.519),(.221,.427,.036),m.rubber)
        a.box((d*.865,-8.835,3.58),(.132,.349,.051),m.ivory)
    # A positive-depth shroud and hoses underneath the yellow nose.
    a.box((0,-9.026,.701),(1.26,.694,.34),m.dark)
    a.box((0,-9.272,.531),(1.303,.342,.139),m.axle)
    a.box((.367,-9.383,.416),(.364,.155,.086),m.brown)
    for d in (-1,1):
        a.cyl((d*.324,-9.281,.563),(d*.324,-9.513,.563),.089,m.grid,12)
        a.cyl((d*.324,-9.513,.563),(d*.324,-9.545,.563),.065,m.dark,12)
        a.box((d*.264,-9.417,.794),(.083,.114,.151),m.grid)
        _hose(a,[(d*.297,-9.482,.773),(d*.328,-9.594,.659),
                 (d*.365,-9.616,.453),(d*.352,-9.612,.358),
                 (d*.286,-9.609,.346),(d*.198,-9.651,.391),
                 (d*.143,-9.728,.518)],.015,m.black)
        _hose(a,[(d*.277,-9.424,.68),(d*.241,-9.498,.465),
                 (d*.181,-9.558,.433),(d*.123,-9.69,.549)],.011,
              m.yellow13 if d<0 else m.brown)
        for x,z in ((.302,.753),(.382,.648),(.334,.456)):
            a.cyl((d*x,-9.48,z),(d*x,-9.563,z),.019,m.case,8)
        a.cyl((d*.244,-9.508,.553),(d*.244,-9.525,.633),.025,m.silver,8)
    a.cyl((0,-9.021,.66),(0,-9.737,.66),.121,m.gear,14)
    outline=_round_rect(.012,.656,.359,.306,.047,4)
    _loft(a,outline,-9.768,-9.602,m.gear)
    a.cyl((.054,-9.765,.656),(.054,-9.787,.656),.109,m.grid,20)
    a.cyl((.054,-9.786,.656),(.054,-9.796,.656),.096,m.black,20)
    a.cyl((-.071,-9.772,.641),(-.071,-9.816,.641),.074,m.case,16)
    a.cyl((-.071,-9.815,.641),(-.071,-9.845,.641),.074,m.gear,16,r2=.043)
    for x,z,r in ((.024,.76,.035),(-.086,.554,.033),(.128,.555,.018),(-.112,.761,.014)):
        a.cyl((x,-9.763,z),(x,-9.791,z),r,m.silver,10)
        a.cyl((x,-9.791,z),(x,-9.798,z),r*.696,m.dark,10)
    a.beam((-.119,-9.714,.527),(-.232,-9.664,.466),.054,.032,m.gear)
    a.box((.107,-9.621,.835),(.023,.042,.053),m.red)


def _stock(s,m):
    """Build three linked body meshes, four custom ends, and the door leaves."""
    for role,label in [('mid','动车'),('front','先头拖车'),('back','尾部拖车')]:
        b=s.batch('ZBM15 / '+label,proto='L13 ZBM15 '+role)
        _body(b,m,role)
    for half in (-1,1):
        b=s.batch('ZBM15 · 客室门',proto=f'L13 Leaf {half}')
        _door_leaf(b,1,half,m)
    for train in (0,1):
        label='13 001' if train==0 else '13 006'
        for car in range(6):
            loc,angle=train_pose(1,train,car)
            role='mid' if car not in (0,5) else 'front' if car==0 else 'back'
            keys=list(_car_keys(train,car))
            s.instance('L13 ZBM15 '+role,loc,angle,name=f'{label} · {car+1:02d} 车体',keys=keys)
            for half in (-1,1):
                s.instance(f'L13 Leaf {half}',loc,angle,name=f'{label} · {car+1:02d} 客门 {half:+}',
                           keys=list(_car_keys(train,car,half)))
            if role!='mid':
                b=s.batch(label+' · '+('前端' if role=='front' else '后端')+' / Cab')
                _nose(b,m,train,role=='back')
            else:
                b=s.batch(label+f' · {car+1:02d} 车号 / Number')
            _car_number(b,m,label+str(car+1 if train==0 else 6-car))
            for f,p,r in keys:b.key(f,p,r)


def _diagram(b,m,scale=1.,y=-.223,z=1.04,relief=1.):
    """Small engraved schematic on a sign stand, with two ring lines."""
    lines=[
        (m.blue,[(-.44,.168),(-.36,.244),(.36,.244),(.445,.15),(.445,-.147),(.34,-.205),(-.36,-.205),(-.44,-.13),(-.44,.168)]),
        (m.cyan,[(-.94,.341),(-.82,.431),(.79,.431),(.92,.35),(.92,-.33),(.77,-.432),(-.74,-.432),(-.94,-.317),(-.94,.341)]),
        (m.green,[(-1.46,.669),(-1.18,.471),(-1.18,.244),(-.22,.244),(-.22,-.643)]),
        (m.red,[(-2.02,.0),(1.41,.0),(1.79,-.186),(1.97,-.186)]),
        (m.magenta,[(.20,-.53),(.20,.674)]),
        (m.orange,[(-1.96,.235),(-1.61,.131),(-.241,.131),(-.165,.091),(.54,.091),(.69,.175),(1.94,.175)]),
        (m.green,[(-.061,-.53),(-.061,.316),(.036,.362),(.036,.533),(-.13,.674),(-.413,.674)]),
        (m.yellow13,[(-.44,.168),(-.60,.326),(-.60,.618),(-.52,.707),(.608,.707),(.714,.624),(.714,.42),(.445,.183)]),
        (m.cyan,[(-.604,.519),(.74,.519),(.949,.641),(1.623,.641)]),
        (m.ink,[(-1.43,-.56),(-1.04,-.328),(-.73,-.328),(-.73,.262),(-1.02,.402),(-1.02,.664)]),
        (m.orange,[(-1.29,-.154),(.733,-.154),(1.03,-.335),(1.787,-.335)]),
        (m.cyan,[(.70,-.45),(.931,-.45),(1.28,-.676),(1.53,-.676)]),
        (m.green,[(-1.73,-.375),(-1.10,-.375),(-1.1,-.308),(.85,-.308),(1.06,-.194),(1.06,.367),(.922,.501)]),
        (m.magenta,[(.45,.168),(.702,.321),(1.23,.321),(1.66,.544)])]
    def node(x,h,size,mat):
        b.face([(x+size*scale*cos(i*pi/4),y-.026*relief,z+h+size*scale*sin(i*pi/4)) for i in range(8)],mat)
    for i,(color,path) in enumerate(lines):
        depth=y-i*.0012*relief
        for (x1,z1),(x2,z2) in zip(path,path[1:]):
            length=hypot(x2-x1,z2-z1)
            a=(z2-z1)/length*.009*scale
            c=(x1-x2)/length*.009*scale
            x0,z0=scale*x1,scale*z1
            dx,dz=(x2-x1)*scale,(z2-z1)*scale
            b.face([(x0+a,depth,z+z0+c),(x0+a+dx,depth,z+z0+c+dz),
                    (x0-a+dx,depth,z+z0-c+dz),(x0-a,depth,z+z0-c)],color)
            n=max(1,round(length/.129))
            for j in range(n):
                t=(j+.5)/n
                node(x0+dx*t,z0+dz*t,.0085,m.paper)
    for x,h in ((-.44,.168),(-.44,0.),(.445,.183),(.445,0.),(-.60,.431),
                (.035,.431),(.20,.431),(.71,.43),(.92,.0),(-.94,0.),(-.224,0.),(.2,.0)):
        node(x*scale,h*scale,.022,m.ink)
    node(-.60*scale,.519*scale,.037,m.red)
    if scale>.90:
        b.box((-1.729,y-.012,.465),(.678,.016,.229),m.blue)
        b.text('五道口',(-1.729,y-.035,.465),.120,m.paper,width=.519,depth=.007)
        for i,color in enumerate((m.red,m.blue,m.green,m.cyan,m.yellow13)):
            _panel(b,1.684+i*.078,y-.028,.48,.047,.159,color)


def _platform_lighting(s,m):
    """Downlight banks in the same dusk rig as the city."""
    for d in (-1,1):
        for y in (-55.,-36.,-23.,-10.,2.,14.,30.,48.,61.):
            x=d*(5.76 if abs(y)<19. else 6.54)
            z=_wave(y)-.87
            s.light('站台灯槽',_world(x,y,z),'#f1f7ff',72.,3.2,'AREA',_world(x-.22*d,y,PLAT))
        s.light('端厅检票口',_world(0,d*28.7,3.815),'#fffce9',108.,2.997,'AREA',_world(0,d*26.,.5))
        s.light('西侧入口顶棚',_world(-13.,d*21.17,3.48),'#fff5e4',51.,2.40,'AREA',_world(-13.85,d*21.17,.21))
        s.light('站房东侧',_world(7.8,d*21.71,4.02),'#fff3e2',61.,2.54,'AREA',_world(9.82,d*21.71,.2))
        s.light('慢行道桥底',_world(-2.68,ROAD+10.80*d,4.06),'#ffdec0',43.,2.23,'AREA',_world(-2.86,ROAD+11.75*d,.02))
        s.light('五道口站徽',_world(-8.345,d*13.81,6.53),'#fff1d6',4.5,1.14,'AREA',_world(-8.02,d*13.81,5.3))
        s.light('桥梁下照明',_world(3.50*d,ROAD+.23,4.20),'#ffe7c6',36.,1.95,'AREA',_world(5.*d,ROAD,.1))


def _footings(s,m):
    """Short-range fastening shoes and the stainless utility pipes."""
    b=_here(s,'13.14 · 桥下管道与灯具 / Soffit')
    for d in (-1,1):
        for x in (5.24,6.125):
            b.cyl((x*d,-18.66,4.71),(x*d,18.66,4.71),.059,m.grid,9)
            for y in range(-17,18,5):
                b.cyl((x*d,y-.046,4.71),(x*d,y+.046,4.71),.078,m.fascia,8)
        for x in (-4.62,4.62):
            for y in (ROAD+d*3.6,ROAD+d*10.85):
                b.box((x,y,4.476),(.325,1.47,.13),m.joint)
                b.box((x,y,4.392),(.211,1.34,.061),m.lamp)
                s.light('成府路跨街梁 • 桥底照明',b.xyz((x,y,4.342)),'#ffe8c8',106.,1.057,'AREA',b.xyz((x,y,.21)))
        # Drainpipe coupling and wall-mounted fire infrastructure.
        for y in (-17.57,17.57):
            b.cyl((d*7.741,y,.09),(d*7.741,y,4.60),.087,m.grid,8)
            b.cyl((d*7.741,y,.08),(d*7.741,y,.484),.115,m.cast,8)
        b.box((d*7.987,18.58,2.550),(.226,.089,.497),m.blue)
        b.box((d*7.989,18.525,2.610),(.122,.057,.171),m.paper)


def _chair(b,m):
    """Individual rail seat with paired clips and hexagonal bolt heads."""
    b.box((0.,0.,.008),(.398,.259,.066),m.trackbed)
    b.box((0.,0.,.044),(.338,.204,.025),m.gear)
    for d in (-1,1):
        x=d*.129
        b.box((x,0,.067),(.088,.158,.028),m.fastener)
        b.cyl((x,0,.073),(x,0,.109),.032,m.gear,6)
        b.cyl((x,0,.109),(x,0,.117),.018,m.rust,7)
        # Doubled spring loop lies around the mounting stud.
        loop=[(.047,-.036,.078),(.076,-.066,.118),(.134,-.067,.114),
              (.169,-.041,.094),(.169,.043,.094),(.136,.067,.112),
              (.075,.066,.112),(.047,.037,.079)]
        _hose(b,[(u*d,v,z) for u,v,z in loop],.011,m.fastener)


def _rail_details(s,m):
    """Visible rail approaches use the same physical fittings on both tracks."""
    _chair(s.batch('钢轨扣件 / Rail seat',proto='L13 Cast clip'),m)
    _service_panel=s.batch('步道检修盖 / Cable cover',proto='L13 Pit cover')
    _service_panel.box((0,0,.013),(1.13,1.194,.035),m.steelplate)
    for d in (-1,1):
        _service_panel.box((d*.498,0,.041),(.056,1.185,.029),m.gear)
        _service_panel.box((d*.32,0,.034),(.019,1.162,.009),m.grid)
        for v in (-.447,.447):
            _service_panel.cyl((d*.503,v,.051),(d*.503,v,.068),.022,m.axle,7)
    for y in (-.551,.551):
        _service_panel.box((0,y,.041),(1.024,.039,.026),m.gear)
        _service_panel.box((0,y,.065),(.189,.021,.018),m.grid)
    b=s.batch('13.15 · 扣件、线槽和接缝 / Rail fittings')
    for i,y in enumerate(_samples(-400.,370.,ceil(770/.655))):
        if not (-188.<y<-106. or 10.<y<113.):continue
        x,r=_axis(y)
        q=_local_rail(b,y)
        for d in (-1,1):
            for t in (-1,1):
                u=d*AXLE+t*.7175
                s.instance('L13 Cast clip',q.xyz((u,0,6.006)),r)
            q.box((d*.91,.196,6.01),(.186,.10,.237),m.gear)
            q.box((d*.91,.196,6.082),(.312,.064,.066),m.fastener)
            if i%5==0:
                # Slender track bars and thicker lap-joints on alternating
                # repair slabs. Keep the open drain visible in both directions.
                u=d*AXLE
                q.cyl((u-.674,.022,6.118),(u+.674,.022,6.118),.014,m.rod,7)
                q.cyl((u-.157,.022,6.118),(u+.157,.022,6.118),.021,m.rod,7)
            if i%3==0:
                q.box((d*AXLE,.086,5.916),(1.208,.184,.121),m.trackbed)
                q.box((d*AXLE,.046,5.98),(1.12,.027,.011),m.tie)
            elif i%7==0:
                q.box((d*AXLE,.101,5.874),(.83,.81,.013),m.trackbed)
            if i%5==0:
                q.box((d*3.482,0,5.976),(.278,.059,.027),m.gear)
                q.box((d*3.569,0,5.831),(.047,.079,.31),m.gear)
            if i%3==1:q.box((d*.626,-.102,5.938),(.242,.104,.119),m.trackbed)
    for y0,y1 in ((-178.,-117.236),(22.018,96.)):
        pts=_spine(y0,y1)
        for d in (-1,1):
            for u,z,rad,mat in ((3.505,5.90,.046,m.rubber),(3.535,6.004,.018,m.case),
                                 (3.58,6.025,.019,m.dark),(.628,5.871,.039,m.grid),
                                 (.563,5.908,.025,m.gear)):
                shape=[(d*u+rad*cos(j*pi/4.),z+rad*sin(j*pi/4.)) for j in range(8)]
                _strip(b,pts,shape,mat,True,True)
            for u,z in ((3.607,5.884),(.688,5.972)):
                x=d*u
                _strip(b,pts,[(x-.037,z-.047),(x+.037,z-.047),(x+.037,z+.047),(x-.037,z+.047)],
                       m.gear,True,True)
        # Separate access lids, seams around the protection bars and drains.
        for i,y in enumerate(_samples(y0+.605,y1-.605,round((y1-y0-1.21)/1.23))):
            a=_local_rail(b,y)
            for d in (-1,1):
                s.instance('L13 Pit cover',a.xyz((d*4.313,0,6.179)),_axis(y)[1])
                a.box((d*5.015,0,6.542),(.198,.057,.48),m.silver)
                if i%3==0:
                    a.box((d*5.021,0,6.273),(.187,.088,.093),m.grid)
                    for x in (d*4.846,d*4.923):
                        a.box((x,.146,6.24),(.022,.059,.161),m.fastener)
            if i%3==0:
                a.box((0,0,5.967),(1.38,.055,.057),m.case)
        for i,y in enumerate(_samples(y0,y1,ceil((y1-y0)/1.95))):
            a=_local_rail(b,y)
            for d in (-1,1):
                x=d*.91
                section=[(x+.153*cos(t),6.182+.152*sin(t)) for t in _samples(0,pi,8)]
                _loft(a,[(x-.153,6.013),(x+.153,6.013)]+section,-.008,.008,m.fascia)
                for t in (-1,1):
                    px=x+t*.154
                    for z in (6.078,6.144):
                        a.box((px,.007,z),(.016,.028,.027),m.gear)
                if i%2==1:
                    a.box((x,.003,6.331),(.042,.037,.01),m.gear)
        # Hinged inspection boxes and cable bundles under the handrail.
        for y in _samples(y0+3.,y1-2.,5):
            a=_local_rail(b,y)
            for d in (-1,1):
                a.box((d*3.634,0,5.935),(.083,.76,.371),m.gear)
                for k in (-.24,0.,.24):
                    a.cyl((d*3.606,k,6.024),(d*3.543,k,6.024),.048,m.axle,8)
                    _hose(a,[(d*3.571,k,6.02),(d*3.467,k,5.939),
                             (d*3.455,k+.188,5.866),(d*3.445,k+.72,5.871)],
                          .023,m.black)
    for y in (-123.,24.1):
        a=_local_rail(b,y)
        for d in (-1,1):
            a.box((4.833*d,0.,6.629),(.365,1.46,.86),m.case)
            a.box((4.638*d,0.,6.629),(.035,1.364,.772),m.fascia)
            a.box((4.619*d,0.,6.735),(.019,.062,.227),m.grid)
            a.box((4.622*d,.376,6.783),(.019,.199,.086),m.yellow13)
            # A guarded stair rail at the open end.
            for v in (-.718,.718):
                a.cyl((d*4.05,v,6.189),(d*4.05,v,7.209),.028,m.gear,8)
            for z in (6.78,7.21):
                a.cyl((d*4.05,-.741,z),(d*4.05,.741,z),.029,m.gear,8)


def _plant(s,m):
    """Slatted spandrels, cooling units and the southeast service stair."""
    b=_here(s,'13.16 · 站房机电和室外梯 / External services')
    for d in (-1,1):
        for u in (-1,1):
            # Window head and silver corrugated spandrels between openings.
            for j in range(6):
                y=d*(31.36+j*6.32)
                b.box((u*9.621,y,2.669),(.027,3.23,1.65),m.fin)
                for k in range(9):
                    b.box((u*9.65,y,1.957+k*.178),(.049,3.23,.036),m.fascia)
            for y in (d*34.8,d*47.2,d*67.8):
                b.cyl((u*9.803,y,.082),(u*9.803,y,6.99),.056,m.fascia,8)
                for k in range(4):
                    b.box((u*9.767,y,.62+k*1.69),(.171,.106,.051),m.joint)
            for y in (d*31.33,d*50.36):
                q=b.local((u*9.73,y,2.512),u*pi/2)
                q.box((0,-.21,0),(1.058,.387,.624),m.ivory)
                q.cyl((-.13,-.402,0),(-.13,-.439,0),.256,m.grid,16)
                q.cyl((-.13,-.441,0),(-.13,-.453,0),.066,m.case,10)
                for j in range(10):
                    t=pi*j/10
                    q.beam((-.13+.254*cos(t),-.457,.254*sin(t)),
                           (-.13-.254*cos(t),-.457,-.254*sin(t)),.008,.009,m.fascia)
                for j in range(5):q.box((.316,-.423,-.106+.049*j),(.185,.031,.019),m.case)
                for j in (-1,1):q.box((.371*j,-.159,-.339),(.064,.523,.065),m.joint)
                q.cyl((.474,-.080,-.326),(.474,-.08,-1.98),.026,m.ivory,6)
            for t in (26.79,35.2,43.6,52.,60.4,68.4):
                b.box((u*9.839,d*t,5.93),(.115,.316,.488),m.grid)
                b.box((u*9.903,d*t,5.93),(.029,.223,.429),m.lamp)
        # A narrow roll-up utility door at the back face.
        b.box((d*6.89,d*69.628,1.38),(1.814,.04,2.451),m.joint)
        for k in range(14):
            b.box((d*6.89,d*69.672,.289+.165*k),(1.671,.052,.152),m.fascia)
    # East emergency flight, sheltered by the projecting spandrel.
    a=b.local((9.635,-63.03,0),pi/2.)
    _reserve(s,9.6,12.43,-64.13,-61.91)
    a.box((0,-.443,.79),(1.906,.923,1.62),m.cast)
    a.box((0,-.093,2.74),(1.62,.079,2.338),m.joint)
    a.box((0,-.147,2.665),(1.466,.061,2.101),m.fascia)
    a.box((0,-.188,2.675),(.026,.029,2.071),m.wet)
    for i in range(8):
        a.box((0,-.89-.242*i,.17+.0895*(7-i)),(1.903,.258,.32+.179*(7-i)),m.cast)
    for d in (-1,1):
        a.beam((.908*d,-2.72,1.22),(.908*d,-.84,2.52),.053,.056,m.silver)
        a.box((.908*d,-.542,2.52),(.053,.638,.056),m.silver)
        for q in range(6):
            a.box((d*.908,-2.71+.373*q,.735+.261*q),(.043,.043,.986),m.silver)


# ---- The Jingzhang Railway Heritage Park --------------------------------

def _garden_materials(s):
    def mat(label,c,k='plain',r=.68,m=0.,e=0.):
        return s.mat('京张 · '+label,c,kind=k,rough=r,metal=m,emit=e)
    return SimpleNamespace(
        paving=mat('透水石材','#aaaaa5','stone'),
        court=mat('广场灰砖','#8a8a86','yard'),
        edge=mat('侧石','#d0cbb8','concrete'),
        accent=mat('铜嵌条','#ad8e64','metal',.44,.39),
        bronze=mat('纪念字','#835134','metal',.37,.57),
        patina=mat('氧化耐候钢','#833d29','metal',.61,.43),
        wood=mat('防腐木','#aa623c','wood',.58),
        bamboo=mat('黄竹','#be8f50','wood',.56),
        cane=mat('竹节','#775238','wood',.61),
        red=mat('跑道','#ad6b59','court'),
        grass=mat('草坪','#648246','grass'),
        moss=mat('鸢尾','#507431','plain',.78),
        blade=mat('芒草','#8a9c4f','plain',.80),
        blade2=mat('青苔','#4c622b','plain',.83),
        reed=mat('芦花','#c6b27f','plain',.77),
        lilac=mat('鼠尾草','#8f7897','plain',.74),
        mural=mat('廊柱底漆','#dbd8cb','paint',.77),
        chalk=mat('彩绘墨线','#37404a','paint',.69),
        rust=mat('遗址铁轨','#69432f','metal',.68,.56),
        ash=mat('枕木','#807769','concrete',.85),
        glow=mat('灯箱暖光','#ffd58f','light',.26,0.,5.1))


def _park_bench(b,g,m):
    for x in (-.76,.76):
        b.box((x,0,.199),(.101,.477,.404),m.grid)
        b.box((x,0,.055),(.17,.505,.061),m.axle)
    for j in range(4):
        b.box((0,(j-1.5)*.123,.425),(2.31,.115,.099),g.wood)
    for x in (-1.12,1.12):
        b.box((x,0,.364),(.062,.482,.096),g.patina)


def _park_lamp(b,g,m):
    # Bent, rectangular weathering steel section used along the heritage path.
    b.box((0,0,.24),(.241,.212,.476),g.patina)
    b.box((0,0,1.773),(.151,.138,3.37),g.patina)
    b.beam((0,0,3.38),(.131,0,3.81),.139,.15,g.patina)
    b.beam((.117,0,3.78),(.919,0,4.625),.147,.143,g.patina)
    b.beam((.368,0,3.943),(.911,0,4.511),.106,.036,g.glow)
    b.box((0,-.078,.79),(.068,.029,.223),m.grid)


def _grass_patch(b,g,kind,rng):
    """A linked clump of curved blades and tapered seed heads at human scale."""
    for i in range(34):
        a=rng.random()*2*pi
        c,u=cos(a),sin(a)
        d=rng.uniform(.02,.42)
        x,y=c*d,u*d
        spread=rng.uniform(.14,.395)
        h=rng.uniform(.24,.55)*(1.-.50*d)
        w=rng.uniform(.012,.037)
        verts=[]
        for dx,z,a0 in ((0.,0.,.63),(.17,.69,1.),(.63,1.,.52)):
            for k in (-1.,1.):
                verts.append((x+c*dx*spread+k*a0*w*u,
                              y+u*dx*spread-k*a0*w*c,z*h))
        verts.append((x+c*spread,y+u*spread,h*.88))
        b.mesh(verts,[(0,1,3,2),(2,3,5,4),(4,5,6)],rng.choice((g.blade,g.blade2,g.moss)))
    if kind:
        for j in range(11):
            x,y=rng.uniform(-.28,.28),rng.uniform(-.28,.28)
            h=rng.uniform(.45,.67)
            tilt=rng.uniform(.02,.155)
            b.beam((x,y,.06),(x+tilt,y,h),.008,.009,g.moss)
            b.cyl((x+tilt*.92,y,h-.014),(x+tilt*1.38,y+.057,h+.18),
                  .026,g.reed if kind==1 else g.lilac,4,r2=.007)


def _park_graphic(b,g,m,i):
    """Original enamel line drawing on a physical pier, no image texture."""
    for x in (-1.765,1.765):
        b.box((x,-.881,2.117),(1.268,.038,3.855),g.mural)
        for corner in (-1,1):
            b.box((x+corner*.641,0,2.117),(.021,1.741,3.855),g.mural)
    b.box((0,-.857,3.654),(2.256,.042,.991),g.mural)
    stations=('广安门','西直门','清华园','清河','沙河','昌平','南口',
              '东园','居庸关','三堡','青龙桥','八达岭')
    for d,label in ((-1,stations[i]),(1,stations[i+1])):
        b.text(label,(d*.767,-.891,3.761),.19,g.chalk,width=.561,depth=.009)
        b.text('车站',(d*.764,-.891,3.523),.178,g.chalk,width=.401,depth=.009)
    _panel(b,0,-.896,3.574,.693,.022,g.chalk)
    b.face([(.32,-.899,3.518),(.417,-.899,3.574),(.32,-.899,3.626)],g.chalk)
    # Suzhou-style rail numerals, drawn as simple raised strokes.
    for x in [-.064*(i%3),0,.064*(i%3)]:
        if x==0 and i%3==1:continue
        _panel(b,x,-.903,3.738,.026,.135,g.patina)
        if i%3==0:break
    for k in range(12):
        h=1.485+.127*k
        u=1.74+.163*sin(k*.65)
        if k:
            b.beam((u,-.911,h),(1.74+.163*sin((k-1)*.65),-.911,h-.127),
                   .008,.014,g.chalk)
        b.cyl((u,-.916,h),(u,-.926,h),.027 if k!=i else .044,
              g.chalk if k!=i else m.red,7)
        _panel(b,u+(.172 if k%2 else -.172),-.912,h,.21,.014,g.chalk)
    for k in range(14):
        width=.691 if k%4 else .811
        _panel(b,-1.765+(width-.811)/2,-.908,1.61+.063*k,width,
               .015 if k%4 else .022,g.chalk)
    for x in (-1.765,1.765):
        # Stylised steam silhouette and a narrowing pair of tracks.
        q=b.local((x,-.907,0),0 if x<0 else 0.)
        for d in (-1,1):
            q.beam((.394*d,-.005,.207),(.091*d,-.005,1.071),.013,.023,g.chalk)
        for k in range(7):
            t=k/7.
            _panel(q,0,-.004,.277+.742*t,.97-.56*t,.022,g.chalk)
        z=3.219 if x>0 else 2.817
        _panel(q,0,-.016,z-.031,.79,.067,g.chalk)
        _panel(q,.115,-.016,z+.104,.519,.183,g.chalk)
        _panel(q,-.231,-.016,z+.163,.251,.327,g.chalk)
        _panel(q,-.229,-.016,z+.341,.339,.034,g.chalk)
        _panel(q,.231,-.016,z+.257,.107,.125,g.chalk)
        _panel(q,.231,-.016,z+.323,.157,.036,g.chalk)
        _panel(q,-.232,-.02,z+.232,.148,.136,g.mural)
        for k in (-.26,-.069,.136,.302):
            q.cyl((k,-.018,z-.107),(k,-.026,z-.107),.073,g.chalk,10)
            q.cyl((k,-.026,z-.107),(k,-.029,z-.107),.046,g.mural,9)
        for k in range(5):
            q.cyl((.277-.076*k,-.02,z+.414+.044*k),(.277-.076*k,-.024,z+.414+.044*k),
                  .044+.009*k,g.patina if x<0 else g.chalk,7)


def _heritage_rail(b,m,g,nodes):
    """The former rails end in planted beds, away from the active viaduct."""
    for p,q in zip(nodes,nodes[1:]):
        dx,dy=q[0]-p[0],q[1]-p[1]
        length=hypot(dx,dy)
        a=b.local((*p,.106),-atan2(dx,dy))
        for d in (-1,1):
            x=.718*d
            _loft(a,[(x-.08,.092),(x+.08,.092),(x+.028,.127),
                     (x+.022,.193),(x+.039,.209),(x+.039,.243),
                     (x-.039,.243),(x-.039,.209),(x-.022,.193),(x-.028,.127)],
                  0.,length,g.rust)
        n=ceil(length/.726)
        for j in range(n):
            y=(j+.5)*length/n
            a.box((0,y,.045),(2.398,.232,.106),g.ash)
            if -250<p[1]<125:
                for u in (-.718,.718):a.box((u,y,.112),(.311,.187,.065),m.grid)


def _pavement_mark(b,text,width,h,m):
    """Inset lettering on a real horizontal sleeper, local +Y is its top."""
    from typekit import glyph
    vs=[];fs=[];cursor=0.
    for ch in text:
        advance,v,f=glyph(ch,False)
        offset=len(vs)
        vs.extend((x+cursor,-z,y) for x,y,z in v)
        fs.extend(tuple(a+offset for a in p) for p in f)
        cursor+=advance+42
    if not vs:return
    x,y,_=zip(*vs)
    w,l=max(x)-min(x),max(y)-min(y)
    xm,ym=.5*(min(x)+max(x)),.5*(min(y)+max(y))
    b.mesh([((x-xm)*width/w,-(y-ym)*h/l,-z*.003) for x,y,z in vs],fs,m)


def _bamboo_gate(s,m,g):
    """The bronze dates, curved bamboo entrance and timber exhibit walk."""
    b=s.batch('13.22 · 五道口启动区 / Railway memory square')
    for x,label in ((75.55,'1909'),(81.641,'京張'),(85.671,'2019')):
        a=b.local((x,-65.39+.031*(x-80),.146),pi+.032)
        for i,ch in enumerate(label):
            gap=1.478 if x==81.641 else .897
            u=gap*(i-(len(label)-1)*.5)
            h=1.17 if x==81.641 else 1.089
            a.box((u,0,.026),(.777,.322,.046),g.bronze)
            a.text(ch,(u,-.11,h*.5+.035),h,g.bronze,
                   width=1.291 if x==81.641 else .67 if ch!='1' else .459,depth=.213)
    # Arched bundles are real swept poles, each rib tied across its depth.
    b=s.batch('13.23 · 时光隧道 / Bamboo entrance').local((79.319,-71.472,.145),pi+.031)
    for j in range(9):
        q=b.local((0,j*1.219,0),0.)
        for sgn in (-1,1):
            for k in (-1,0,1):
                def point(t):
                    x=sgn*(2.485-.075*t-2.635*t*t)+.064*k
                    z=(4.199+.14*cos(j*.713))*(t+.253*t*(1.-t))
                    return (x,.049*sgn,z)
                for i in range(10):
                    p,q1=point(i*.1),point((i+1)*.1)
                    q.cyl(p,q1,.033 if k else .04,g.bamboo,6)
                    if not k:
                        r=point((i+.117)*.1)
                        q.cyl(p,r,.067,g.cane,6)
                        if j<8 and i%2==0:
                            q.cyl(p,(p[0],p[1]+1.22,p[2]),.029,g.bamboo,6)
            q.box((sgn*2.473,0,.122),(.304,.247,.244),g.cane)
    for x in (-2.098,2.098):
        for j in range(3):_park_bench(b.local((x,1.447+3.22*j,0),pi/2),g,m)
    # Exhibit arcade follows the southern rail trail for approximately 40 m.
    b=s.batch('13.24 · 历史长廊 / Timeline walk').local((81.421,-146.1,.145),.031)
    for x in (-1.818,1.818):
        for i in range(18):
            y=i*40./17-20.
            b.cyl((x,y,0.),(x,y,3.027),.083,g.bamboo,8)
            b.box((x,y,.154),(.214,.214,.31),g.patina)
            if x>0:b.cyl((-x,y,3.015),(x,y,3.015),.079,g.bamboo,8)
            if 0<i<17 and i%2==0:
                b.box((x,y,1.547),(.119,3.937,1.471),g.mural)
                b.box((x,y,2.22),(.133,3.947,.137),g.patina)
                for j in range(5):
                    b.box((x,y-.974,1.783-j*.128),(.126,1.63,.048),g.chalk)
        for i in range(3):
            b.cyl((x,-20.,2.77+.138*i),(x,20.,2.77+.138*i),.052,g.bamboo,7)
    for i in range(150):
        y=40.*(i+.5)/150.-20.
        b.box((0,y,3.142),(3.981,.085,.089),g.bamboo)
    for i,(txt,eng) in enumerate((('張家口車站','KALGAN'),('沙城車站','SHACHENG'),('下花園車站','HSIAHUAYUAN'))):
        y=-83.71-4.67*i
        a=b.local((.048,146.172+y,0),pi)
        a.box((0,0,.003),(3.23,.55,.009),g.accent)
        _pavement_mark(a.local((0,.119,.011),0),txt,1.33,.187,m.ink)
        _pavement_mark(a.local((0,-.119,.011),0),eng,1.168,.144,m.ink)


def _garden(s,m):
    """Build a street-connected park from surveyed paths and current imagery.

    The landscape is clipped before adding its sites to the city's shared
    clearance map. This keeps paving clear of the street contractor's work,
    existing buildings, station concourses and all viaduct foundations.
    """
    import random
    import shapely as sh
    from siteplan import Plan, paint, parts, Polygon, LineString, Point, union
    rng=random.Random(1304)
    g=_garden_materials(s)
    p=Plan(s.blocks,s.skip_ids)
    south=Polygon([(65.53,-61.26),(106.,-59.96),(109.09,-221.14),
                   (109.8,-275.),(71.15,-275.),(67.68,-122.),
                   (66.57,-113.),(65.63,-71.)])
    north=Polygon([(64.71,-27.45),(95.89,-26.43),(91.51,122.38),
                   (76.,142.),(70.,327.),(68.3,397.),(87.1,437.4),
                   (83.03,524.),(57.65,556.4),(50.17,627.8),
                   (29.55,627.8),(31.4,474.),(37.,267.),
                   (46.8,22.62),(63.41,22.62)])
    def axis(a,b,x=0):
        return LineString([(_axis(y)[0]+x,y) for y in _samples(a,b,ceil((b-a)/12))])
    south_run=axis(-267.,-117.68).buffer(5.491,cap_style=2)
    area=union([north,south,south_run])
    trim=area.buffer(2.)
    buildings=p.footprint.intersection(trim)
    # Preserve the complete passage of the mapped street under both decks.
    forbidden=union([buildings,p.drive.intersection(trim).buffer(.052,quad_segs=2),
                     p.sidewalk.intersection(trim),p.water.intersection(trim)])
    core=area.difference(forbidden)
    def ribbon(path,r):
        return LineString(path).buffer(r,quad_segs=3,cap_style=2,join_style=1)
    def record(poly):
        for piece in parts(poly):
            if piece.area<.5:continue
            if piece.interiors:
                # Do not sacrifice a full planted island inside a looping walk.
                for z in sh.get_parts(sh.constrained_delaunay_triangles(piece)):
                    if z.area>.04:s.block(list(z.exterior.coords)[:-1],.015)
            else:
                s.block(list(piece.simplify(.045).exterior.coords)[:-1],.015)
    plazas=union([
        Polygon([(64.,-31.1),(96.,-30.1),(95.44,-8.88),(83.,-8.88),
                 (76.7,-3.3),(64.,-3.78)]),
        Polygon([(65.,-55.),(104.1,-54.),(102.5,-73.8),
                 (87.11,-74.3),(82.9,-80.66),(72.,-81.04),(65.87,-73.1)]),
        Polygon([(66.1,34.4),(93.17,34.4),(92.74,43.0),
                 (83.42,43.0),(77.29,53.),(65.5,49.3)]),
        ribbon([(64.04,-28.04),(62.68,22.4)],3.71),
        ribbon([(48.78,23.53),(56.16,23.77),(63.74,23.94)],1.268),
        Polygon([(48.69,23.84),(55.73,23.84),(55.27,29.143),(48.37,29.443)]),
        ribbon([(66.71,-66.12),(68.15,-117.3)],3.33)])
    promenades=[
        ribbon([(78.88,-65.04),(81.53,-146.87),(85.21,-275.)],2.76),
        ribbon([(74.76,-26.5),(73.56,-5.),(77.85,-4.83),(74.35,100.46),
                (69.09,132.6),(70.51,180.53),(64.77,198.48),
                (56.89,430.09),(76.94,451.14),(74.36,568.)],1.89),
        ribbon([(64.88,-5.2),(64.31,15.64),(59.52,24.72),
                (53.13,28.86),(49.79,31.)],1.31),
        ribbon([(80.5,-114.21),(72.35,-115.),(68.12,-118.92)],1.25),
        ribbon([(48.27,28.33),(53.73,28.49),(73.08,33.21),(77.12,39.8)],1.57),
        ribbon([(49.69,22.91),(49.59,28.55)],.932),
        ribbon([(53.55,22.97),(53.43,28.55)],.962),
        ribbon([(90.91,85.),(77.54,84.97),(66.37,91.87),(53.56,93.28),
                (44.71,90.2)],1.23),
        ribbon([(50.34,188.12),(67.61,177.2),(72.86,177.23)],1.15),
        ribbon([(30.2,411.0),(45.22,410.6),(58.17,416.75)],1.25),
        ribbon([(48.45,550.08),(40.12,547.05),(30.34,551.15)],1.37)]
    for way,path,r in p.pathways:
        if not path.intersects(area):continue
        if way['id'] in (1478721480,1478721482):continue
        promenades.append(path.intersection(trim).buffer(r,quad_segs=3,cap_style=2))
    for y in (-120.45,-133.,-159.,-186.,-218.,-265.):
        x=_axis(y)[0]
        promenades.append(ribbon([(x-3.72,y),(x+6.,y)],.95))
    running=union([axis(y,z,x).buffer(.87,cap_style=2,quad_segs=2)
                   for y,z in ((28.32,627.8),(-267.,-118.03)) for x in (-3.56,0.)])
    if not core.is_valid:core=core.buffer(0)
    run=running.intersection(core)
    outer=run.buffer(.136,quad_segs=3).intersection(core)
    plaza=plazas.intersection(core).difference(outer)
    walks=union(promenades).intersection(core).difference(outer).difference(plaza)
    hard=union([plaza,walks,outer]).intersection(core)
    edges=hard.buffer(.12,quad_segs=3).intersection(core).difference(hard)
    green=core.difference(hard.buffer(.119,quad_segs=3))
    b=s.batch('13.17 · 京张铁路记忆广场、园路 / Garden paths')
    for geom,z,mat in [(green,.107,g.grass),(edges,.148,g.edge),
                       (walks,.145,g.paving),(plaza,.145,g.court),
                       (outer.difference(run),.146,m.white),(run,.145,g.red)]:
        paint(b,geom,z,mat,base=-.032)
    # Separate fixed path sections preserve the tree islands at ring centres.
    for geom in (walks,plaza,outer):record(geom)
    # Narrow raised stripes across the old grade crossing and flower-bed curb.
    for y,x in ((-24.969,79.27),(-63.487,84.24)):
        for off in (-.124,0,.124):
            b.box((x,y+off,.151),(22.67,.033,.011),m.yellow,.031)
    for y in (-78.7,-84.,-92.,-112.,-118.4,-122.,-171.4,-198.,-220.):
        x=78.88-.031*(y+65.04)
        b.box((x,y,.151),(5.421,.047,.011),g.accent,.031)
    # Former main line preserved in short stretches, with flush crossings
    # wherever a public path would otherwise run across an exposed sleeper.
    b=s.batch('13.18 · 京张遗存钢轨 / Preserved railway')
    track_sites=[[(83.5,-207.2),(84.,-226.)],
                 [(89.12,-137.2),(90.55,-186.4)],
                 [(63.37,100.),(60.91,175.),(59.06,231.)],
                 [(58.37,242.),(54.46,385.2)],
                 [(55.11,438.21),(52.51,525.)]]
    safe=green.buffer(-1.31,quad_segs=3)
    for line in track_sites:
        for seg in sh.get_parts(LineString(line).intersection(safe)):
            if seg.geom_type!='LineString' or seg.length<5.5:continue
            nodes=list(seg.coords)
            _heritage_rail(b,m,g,nodes)
            record(ribbon(nodes,1.27))
    # Eleven dual piers in the public gallery. Their actual station-name
    # order follows the old route north from Guang'anmen up to Badaling.
    b=s.batch('13.19 · 廊柱彩绘 / Railway gallery')
    stops=_samples(321.,491.,6)+_samples(537.,610.,3)
    for i,y in enumerate(stops):
        pier=_local_rail(b,y)
        _park_graphic(pier,g,m,i)
        q=pier.local((0,0,0),pi)
        # Each reverse face carries the graphic route in the other direction.
        for x in (-1.765,1.765):
            q.box((x,-.882,2.117),(1.268,.038,3.855),g.mural)
            for n in range(14):
                _panel(q,x,-.907,.73+.105*n,.838 if n%3 else .693,.016,g.chalk)
            _panel(q,x,-.905,2.58,1.046,.102,g.patina)
    _bamboo_gate(s,m,g)
    # Real geometry clumps are shared, so the same stems appear in every view.
    for which in range(3):
        _grass_patch(s.batch('近景花境 / Grass clump '+str(which),
                             proto='京张芒草'+str(which)),g,which,rng)
    _park_bench(s.batch('花园坐凳 / Ipe seat',proto='京张座凳'),g,m)
    _park_lamp(s.batch('耐候钢庭院灯 / Corten lamp',proto='京张庭灯'),g,m)
    b=s.batch('13.20 · 京张花池与铭牌 / Garden furnishings')
    # Chengfu Road bicycle bays are paved by the shared city layer at z=.153.
    # Keep this landscape's trees, seating and beds out of their footprints.
    parking=union([sh.box(*rect) for rect in ((69.47,-112.2,77.07,-85.8),
           (69.47,-145.2,77.07,-123.8),(67.75,-24.28,71.2,-6.77),
           (81.73,3.76,89.58,30.23))])
    planted=green.difference(parking)
    clear=planted.buffer(-.366,quad_segs=3)
    occupied=[]
    # Flank the marathon lanes with bent poles and slatted timber benches.
    for i,y in enumerate(_samples(35.,593.,26)):
        x=_axis(y)[0]+(-5.21 if i%2 else 3.91)
        if clear.contains(Point(x,y)):
            s.instance('京张庭灯',(x,y,.107),pi-.03 if i%2==0 else .03)
            if y<125.:
                dx=-1 if i%2==0 else 1
                s.light('耐候钢庭灯',(x+.652*dx,y,4.26),'#ffdcac',38.,.426,
                        'AREA',(x+1.167*dx,y,.151))
            occupied.append(Point(x,y).buffer(.52,quad_segs=2))
        u=_axis(y)[0]+(2.32 if i%2 else -1.77)
        spot=ribbon([(u,y+2.06),(u,y+4.48)],.34)
        if planted.contains(spot):
            s.instance('京张座凳',(u,y+3.27,.107),pi/2+.029)
            occupied.append(spot)
    for i,y in enumerate(_samples(-251.,-88.5,9)+_samples(-3.,182.,12)):
        cx=78.87-.031*(y+65.04) if y<0. else 77.88-.035*(y+4.84)
        for d in (-1,1):
            u=cx+(3.69 if y<0 else 3.12)*d
            if clear.contains(Point(u,y)) and ((i%2==0)==(d==1)):
                s.instance('京张庭灯',(u,y,.107),pi+.03 if d==1 else .03)
                if -163.<y<112.:
                    s.light('园路灯',(u-.646*d,y,4.257),'#ffdfaf',37.5,.437,
                            'AREA',(u-1.251*d,y,.145))
                occupied.append(Point(u,y).buffer(.42,quad_segs=2))
            if i%2==0:
                u=cx+(3.42 if y<0 else 2.5)*d
                spot=ribbon([(u,y+2.06),(u,y+4.48)],.387)
                if planted.contains(spot):
                    s.instance('京张座凳',(u,y+3.27,.107),pi/2+.031)
                    occupied.append(spot)
    if occupied:
        seats=union(occupied)
        record(seats)
        clear=clear.difference(seats.buffer(.397,quad_segs=1))
    # Low plants follow irregular planted borders rather than filling paving.
    sh.prepare(clear)
    for side in (-1,1):
        boundaries=[(y0,y1,x) for y0,y1,x in (
            (26.,224.,4.61),(-262.,-121.,4.36),(225.,592.,4.61))]
        for y0,y1,dx in boundaries:
            for j,y in enumerate(_samples(y0,y1,ceil((y1-y0)/2.87))):
                y+=rng.uniform(-.31,.31)
                x=_axis(y)[0]+side*(dx+rng.uniform(-.413,.335))
                if sh.contains_xy(clear,x,y):
                    size=rng.uniform(.723,1.334)
                    s.instance('京张芒草'+str((j//18)%3),(x,y,.107),rng.uniform(0,2*pi),size)
        for j in range(435):
            y=rng.uniform(-247.,175.)
            if -78.<y<-4.:continue
            u=78.87-.031*(y+65.04) if y<0. else 77.88-.035*(y+4.84)
            x=u+side*((3.46 if y<0 else 2.461)+rng.uniform(-.19,2.336))
            if sh.contains_xy(clear,x,y):
                size=rng.uniform(.743,1.359)
                s.instance('京张芒草'+str((int(y*.09)+side)%3),(x,y,.106),rng.uniform(0,2*pi),size)
    # Continuous low borders in the shade of the first few bridge spans.
    # Keep full width on the running lanes and side paths, including benches.
    seed=random.Random(213158)
    for d in (-1,1):
        for i in range(165):
            y=24.76+i*.415+seed.uniform(-.116,.116)
            x=_axis(y)[0]+d*(4.924 if d<0 else 2.163)+seed.uniform(-.62,.723)
            if sh.contains_xy(clear,x,y):
                u=(i//15+d)%3
                s.instance('京张芒草'+str(u),(x,y,.101),seed.uniform(0,2*pi),
                           seed.uniform(.731,1.179))
    for i in range(169):
        u,v=seed.choice(((69.13,16.33),(56.17,26.),(62.36,28.931),
                         (49.66,25.571),(59.694,45.351),(61.672,62.418),
                         (68.851,8.05),(73.72,14.69)))
        x,y=u+seed.uniform(-3.559,3.559),v+seed.uniform(-1.237,1.237)
        if sh.contains_xy(clear,x,y):
            s.instance('京张芒草'+str(int(v)%3),(x,y,.107),seed.uniform(0,2*pi),
                       seed.uniform(.757,1.293))
    # A small finite row of park trees with shared city species and scale.
    for i,y in enumerate(_samples(-252.,-86.,13)+_samples(-1.,207.,16)):
        u=78.87-.031*(y+65.04) if y<0 else 77.88-.035*(y+4.84)
        for side in (-1,1):
            x=u+side*rng.uniform(5.38,8.3)
            v=y+rng.uniform(-1.721,1.721)
            pad=Point(x,v).buffer(1.18,quad_segs=3)
            if abs(x-_axis(v)[0])<8.9 or not clear.contains(pad):continue
            s.tree((x,v,.101),rng.uniform(5.67,9.27),'pine' if i%4==0 else 'deciduous')
            record(pad)
    # Raised memorial plaque beside the date sculpture, facing the public way.
    p=b.local((91.407,-66.193,.146),pi+.031)
    p.box((0,0,.386),(3.651,.592,.781),g.patina)
    p.box((0,0,.795),(3.698,.61,.045),g.accent)
    p.text('京张铁路遗址公园',(0,-.322,.48),.312,g.mural,width=3.01,depth=.011)
    p.text('JINGZHANG  RAILWAY  HERITAGE  PARK',(0,-.322,.194),.085,g.mural,width=2.948,depth=.011)
    for d in (-1,1):
        for j in range(4):
            p.box((d*(2.226+j*.897),0,.253),(.104,.498,.512),g.patina)


def build(s):
    """Add fixed public infrastructure followed by the animated rolling stock."""
    s.skip(72591068)
    m=_materials(s)
    for fn in (_deck,_track,_sound,_canopy,_bridge,_halls,_platform,_tower,_stock,
               _platform_lighting,_footings,_rail_details,_plant,_end_terrace,_abutment_details,
               _garden,_concourse_lighting):
        fn(s,m)
