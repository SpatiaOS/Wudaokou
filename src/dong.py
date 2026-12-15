"""Wudaokou retail spine, U-Center, and Huaqing Garden.

build(world) appends local-metre editable architectural parts. Footprints are
surveyed against OSM, satellite views and street photographs. No photographs
are placed on meshes. Inputs and uncertainty are documented in research/dong.
"""
import math
from math import pi, sin, cos, atan2, hypot, sqrt
from random import Random


def _outward(b, p, q):
    """Return a local facade frame and length for a CCW exterior edge."""
    x, y = p
    dx, dy = q[0] - x, q[1] - y
    return b.local((x, y, 0), atan2(dy, dx)), hypot(dx, dy)


def _edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def _block(s, b, polygon, pad=.0):
    points = [b.xyz((x, y, 0))[:2] for x, y in polygon]
    s.block(points, pad)
    return points


def _rect(x, y, w, h):
    return [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]


def _front(b, x, y, z, w, h, mat, tint=None):
    l, r, a, t = x-w*.5, x+w*.5, z-h*.5, z+h*.5
    b.face([(l,y,a), (r,y,a), (r,y,t), (l,y,t)], mat, tint=tint)


def _plaque(b, x, y, z, w, h, mat, thickness=.12):
    # Centre of front surface, not of volume.
    b.box((x, y+thickness/2, z), (w, thickness, h), mat)


def _sphere(b, centre, radii, mat, longitude=22, latitude=14, shear=0):
    """Ellipsoids in the plaza sculpture, glass light bulbs and shrubs."""
    cx, cy, cz = centre
    a, d, h = radii
    pts, quads = [], []
    for j in range(latitude+1):
        ang = pi*(j/latitude-.5)
        for i in range(longitude):
            t = 2*pi*i/longitude
            pts.append((cx+a*cos(ang)*cos(t)+shear*sin(ang),
                        cy+d*cos(ang)*sin(t), cz+h*sin(ang)))
            if j == 0:
                continue
            k = j*longitude+i
            kn = j*longitude+(i+1)%longitude
            quads.append((k-longitude,kn-longitude,kn,k) if 1<j<latitude
                         else (k-longitude,kn,k) if j == 1
                         else (k-longitude,kn-longitude,k))
    b.mesh(pts, quads, mat, smooth=True)


class Finishes:
    """PBR finish IDs belong to one World instance."""
    def __init__(self, s):
        self.s = s
        self.rng = Random(100083)
        self.lit = Random(100084)
        self.rooms = Random(100085)
        self.fitted = Random(100086)
        def m(name, color, kind='stone', rough=.65, metal=0, emit=0):
            return s.mat('成府 · '+name, color, rough=rough, metal=metal,
                         emit=emit, kind=kind)
        self.wall = m('砂灰石材', '#a7a39a')
        self.white = m('象牙白', '#e0dcd3')
        self.char = m('黑色搪瓷', '#282832', 'metal', .41, .32)
        self.jet = m('烤漆黑', '#161b21', 'paint', .37, .22)
        self.satin = m('拉丝铝', '#9b9e9f', 'metal', .32, .66)
        self.chrome = m('镜面钢', '#d8d8d7', 'metal', .16, .93)
        self.steel = m('铝合金', '#aeafb0', 'metal', .43, .35)
        self.bronze = m('氧化铜', '#5d4941', 'metal', .53, .43)
        self.dark = m('深灰铝板', '#45454a', 'metal', .36, .29)
        self.cool = m('浅钛金', '#bfb4a0', 'metal', .33, .66)
        self.gold = m('黄铜', '#c89b4b', 'metal', .28, .68)
        self.oxide = m('空调旧漆', '#c9bead', 'paint', .54)
        self.whitepvc = m('空调白漆', '#dfdfdb', 'paint', .49)
        self.linen = m('淡色帘布', '#c5b79d', 'plain', .96)
        self.indigo = m('靛蓝布面', '#43607c', 'plain', .93)
        self.brick = m('深咖色砖', '#795349', 'brick')
        self.terra = m('红砖', '#a95140', 'brick')
        self.ivory = m('浅灰龙骨', '#cfcec9', 'paint', .43, .11)
        self.rubber = m('深缝', '#16181a', 'plain')
        self.verdigris = m('金属绿', '#296c63', 'paint')
        self.strongblue = m('商场宝蓝', '#305581', 'glass', .11, .31)
        self.blue = m('色玻蓝', '#506e88', 'glass', .12, .31)
        self.mirror = m('天青反光玻璃', '#4b7783', 'glass', .095, .39)
        self.grey = m('灰绿幕墙', '#4c6062', 'glass', .17, .30)
        self.eclipse = m('黑茶幕墙', '#2d3744', 'glass', .13, .27)
        self.clear = m('超白夹胶玻璃', '#d5ecea', 'clear', .055)
        self.window = m('居室窗', '#637784', 'glass', .22, .22)
        self.blind = m('半合纱帘', '#848078', 'glass', .29, .19)
        self.shut = m('合帘', '#69665c', 'glass', .32, .16)
        self.windows = [self.window]*7 + [self.blind]*2 + [self.shut] + [self.grey]*3 + [self.eclipse]*2 + [self.blue]
        self.soffit = m('檐口', '#aaa8a0', 'concrete')
        self.sill = m('白线脚', '#dfd8c6', 'paint', .65)
        self.cream = m('住宅沉灰', '#b5a794', 'plaster', .79)
        self.rose = m('华清老粉', '#bc786e', 'plaster', .8)
        self.rose2 = m('华清砖粉', '#b56b63', 'plaster', .8)
        self.rose3 = m('华清灰粉', '#c7877d', 'plaster', .8)
        self.recess = m('深槽', '#733f39', 'paint', .82)
        self.brown = m('基座勒脚', '#796960', 'tile', .76)
        self.scoria = m('褐灰面石', '#6d635d')
        self.rust = m('粉橘涂层', '#bd6352', 'paint')
        self.mortar = m('混凝土', '#77736c', 'concrete')
        self.granite = m('地铺灰花岗石', '#928f89', 'tile')
        self.slate = m('蓝灰地铺石', '#686865', 'tile')
        self.polished = m('水磨石', '#484546', 'stone', .34)
        self.coping = m('压顶石', '#a5a49e', 'stone', .5)
        self.hedge = m('冬青', '#425231', 'shrub', .86)
        self.wood = m('木层板', '#9b663c', 'wood', .57)
        self.door = m('木装饰', '#673e2c', 'wood', .44)
        self.sand = m('店内墙', '#cab79c', 'paint', .65)
        self.silk = m('奶白灯布', '#ffe8c9', 'light', .44, 0, .69)
        self.whiteled = m('白字灯', '#fff7e7', 'light', .32, 0, 2.7)
        self.warmled = m('暖黄灯', '#ffcf89', 'light', .38, 0, 2.2)
        self.goldled = m('灯带', '#ffd378', 'light', .4, .1, 1.45)
        self.ice = m('冰蓝灯', '#8ac3ff', 'light', .4, 0, 1.8)
        self.redled = m('朱红灯', '#ed4938', 'light', .39, 0, 1.1)
        self.greenled = m('荧光绿灯', '#95d442', 'light', .4, .1, 1.4)
        self.red = m('朱红漆', '#bc2c27', 'paint', .46, .08)
        self.coral = m('胭脂红漆', '#8f2322', 'paint', .47)
        self.bsky = m('蓝招牌', '#285f9a', 'paint', .46)
        self.prussian = m('藏蓝招牌', '#143351', 'paint', .41)
        self.teal = m('碧青招牌', '#1c7074', 'paint', .48)
        self.green = m('绿色招牌', '#256044', 'paint', .53)
        self.yellow = m('赭金招牌', '#db9e26', 'paint', .43)
        self.orange = m('橙色烤漆', '#d9772e', 'paint', .52)
        self.poster = m('发光海报', '#e4d7c7', 'light', .65, 0, .54)
        self.boxes = [self.red,self.sand,self.gold,self.green,self.ivory,self.satin,self.orange,self.bsky,self.sill]
        # Backlit & unlit sign families: fascia, dimensional letters.
        self.signs = [(self.jet,self.whiteled), (self.red,self.whiteled),
                      (self.white,self.coral), (self.dark,self.goldled),
                      (self.bsky,self.whiteled), (self.white,self.prussian),
                      (self.green,self.whiteled), (self.wood,self.whiteled),
                      (self.char,self.silk), (self.orange,self.whiteled),
                      (self.yellow,self.bsky), (self.teal,self.whiteled),
                      (self.satin,self.jet), (self.white,self.teal),
                      (self.coral,self.warmled), (self.jet,self.redled)]


def _shop(b, a, name, width, colors=0, height=4.5, accent=None, glazed=True, promenade=False, floor_ends=(0,0)):
    """Street bay, outward -Y, shell occupies X 0..width, Y 0..2.8 m."""
    w, h = width, height
    r = a.rng
    fascia, letters = a.signs[colors]
    sill = r.choice([a.scoria,a.slate,a.char])
    frame = a.jet if colors not in (2,5,11,13) else a.satin
    back = r.choice([a.wood,a.sand,a.sand,a.door,a.scoria])
    top = h - (1.45 if h>4.2 else 1.10)
    door = w*.30 if r.random()<.52 else w*.69
    dw = min(1.84, w*.35)
    fitting=door
    # The telecom display is east of its door, with an independent stair
    # entrance on the west. Preserve the existing shell, party walls and lamps.
    unicom=promenade and name=='中国联通'
    if unicom:
        door,dw=.632*w,1.616
    span=w-1.247 if unicom else w
    # All four elevations of the mall meet on a single floor plate.
    if not b.d.name.startswith('优盛 · '):
        left,right=floor_ends
        if left or right:
            # At the two re-entrant corners the inside floor returns meet
            # under the party wall on the same bisector as the front steps.
            y0,y1=-.05,2.95
            b.prism([(left*y0,y0),(w-right*y0,y0),(w-right*y1,y1),(left*y1,y1)],0,.2,sill)
        else:
            b.box((w*.5,1.45,.1), (w,3,.2), sill)
    b.box((w*.5,1.43,top+.05), (w,2.91,.1), a.sand)
    b.box((w*.5,2.76,top/2), (w,.12,top), back)
    for x in (.084, w-.084):
        b.box((x,1.45,top/2), (.156,2.9,top), frame)
        b.box((x,-.033,top/2), (.175,.09,top), sill)
    atrium=not glazed and name in ('麦当劳','潮玩集市','牛角村','扶梯入口','6F 屋顶花园',
                                    'MANNER COFFEE','兰熊鲜奶','U-CENTER','wagas')
    # True clear storefront, interrupted by door mullions, with counters behind.
    for start,end in ((.13,door-dw*.5),(door+dw*.5,span-.13)):
        n = max(1,round((end-start)/1.5))
        unit = (end-start)/n
        if unit<.05:
            continue
        for j in range(n):
            b.box((start+unit*j,.05,top/2),(.052,.09,top),frame)
            _front(b,start+unit*(j+.5),.08,.12+top/2,unit-.03,top-.24,a.clear if glazed or atrium else a.grey)
        b.box(((start+end)/2,.05,.295),(end-start,.16,.19),sill)
    for x in (door-dw/2,door,door+dw/2):
        b.box((x,.087,top/2),(.065,.1,top),frame)
    for i in (-1,1):
        _front(b, door+i*dw*.25,.11,1.33,dw*.5-.058,2.3,a.clear)
        x = door+.133*i
        b.cyl((x,-.035,.91),(x,-.035,1.77),.018,a.chrome,7)
        for z in (.96,1.72):
            b.box((x,.03,z),(.025,.14,.025),a.satin)
    _front(b,door,.107,(top+2.49)/2,dw,top-2.49,a.clear)
    b.box((span*.5,.037,2.49),(span,.122,.084),frame)
    # Counter, shelf backing, stacked merchandising, backlit menu and ceiling strips.
    if glazed:
        cx = w*.72 if door<w*.5 else w*.28
        cw = w*.42
        b.box((cx,1.03,.6),(cw,.64,.81),r.choice([a.wood,fascia,a.char]))
        b.box((cx,1.03,1.024),(cw+.07,.72,.066),a.sill)
        b.box((cx,1.03,1.32),(cw-.15,.46,.5),a.clear)
        b.box((cx,1.03,1.586),(cw,.52,.048),a.satin)
        b.box((cx,1.06,1.20),(cw*.73,.28,.28),r.choice(a.boxes))
        for l in range(2):
            shelf = 1.12+l*.53
            b.box((span*.5,2.3,shelf),(span-.44,.49,.058),a.wood)
            n = min(13,max(3,round(w/.55)))
            for i in range(n):
                bh = r.uniform(.16,.42)
                u = (span-.52)/n
                mat=r.choice(a.boxes)
                if promenade or name in ('星巴克咖啡','STARBUCKS','PARIS BAGUETTE','wagas',''):
                    _retail_stock(b,a,name,.26+(i+.5)*u,u,shelf+.03,bh,mat,i,l)
                else:
                    b.box((.26+(i+.5)*u,2.25,shelf+.03+.5*bh),(.76*u,.26,bh),mat)
            if promenade:
                b.box((span*.5,2.038,shelf-.031),(span-.682,.033,.019),a.silk)
        _plaque(b,door,2.028,top-.6,dw+.27,.88,a.poster)
        accent_widths=[r.uniform(.42,.82) for _ in range(3)]
        _front(b,door,2.019,top-.537,dw+.192,.668,fascia)
        for k,radius in enumerate((.157,.112,.181)):
            xx=door+dw*(k-1)*.278
            b.face([(xx+radius*cos(i*pi/4),2.006,top-.54+radius*sin(i*pi/4))
                    for i in range(8)],(a.sand,a.silk,a.coral)[k])
            _front(b,xx,1.977,top-.803,accent_widths[k]*.29,.032,a.silk)
        for j in range(max(2,round(w/2.6))):
            b.box((w*(j+.5)/max(2,round(w/2.6)),1.47,top-.037),
                  (.17,1.35,.061),r.choice([a.warmled,a.whiteled]))
    if atrium:
        arcade=name in ('U-CENTER','扶梯入口','6F 屋顶花园')
        for k in range(3):
            x=w*(k+.5)/3
            b.box((x,1.42,top-.084),(.163,2.218,.085),a.silk if arcade else a.whiteled)
            b.box((x,2.531,1.708),(w*.312,.21,2.836),a.satin if arcade else a.wood)
            if arcade:
                _grid(b.local((x-.942,2.309,.329)),a,1.89,2.614,2,1,a.eclipse,a.satin,.061)
                _front(b,x,2.241,2.61,.268,.096,a.redled)
            else:
                _plaque(b,x,2.332,2.204,w*.267,.703,a.poster,.116)
                _front(b,x,2.313,2.413,w*.241,.207,fascia)
                b.box((x,2.29,1.166),(w*.296,.627,.109),a.sand)
                for j in range(5):
                    b.box((x+.317*(j-2),2.182,1.427),(.237,.251,.396),a.boxes[(k*2+j)%9])
        if not arcade:
            cx=w*(.72 if door<w*.5 else .28)
            b.box((cx,.987,.685),(w*.402,.681,.935),a.wood)
            b.box((cx,.996,1.2),(w*.413,.752,.083),a.sand)
            b.box((cx,.613,1.008),(w*.394,.047,.057),a.warmled)
            b.box((cx,1.105,1.43),(.36,.178,.371),a.char)
            for x in (cx-.79,cx+.761):
                b.cyl((x,1.026,1.257),(x,1.026,1.525),.083,a.ivory,8,.117)
            for j in range(2):
                b.box((cx+(j-.5)*w*.22,.793,top-.378),(.046,.039,.717),a.dark)
                b.cyl((cx+(j-.5)*w*.22,.793,top-.867),
                      (cx+(j-.5)*w*.22,.793,top-.714),.204,a.gold,9,.087)
        b.box((door,-.603,.203),(dw+.217,1.234,.091),a.polished)
        for side in (-1,1):
            _front(b,door+side*dw*.25,.098,1.489,.481*dw,.113,a.ivory)
        a.s.light('优盛东街 · 橱窗',b.xyz((w*.51,1.505,2.847)),'#ffe2b7',98,.822)
    # A projecting light box and physically separate dimensional letters.
    sign_h = h-top-.08
    z = h-.5*(h-top)
    fitted = promenade and name in ('茶百道','中国联通','天视明眼镜','粉色卷帘','美容会所','金色杯标','百味鸡')
    if not fitted:
        _plaque(b,w*.5,-.274,z,w-.05,sign_h,fascia,.57)
    b.box((w*.5,-.03,h-.025),(w,.74,.052),a.satin)
    b.box((w*.5,-.203,top+.018),(w-.26,.066,.04),a.silk)
    if fitted:
        _north_windows(b,a,name,w,top,h,door,dw)
    elif name:
        glyphs = sum(.59 if ord(c)<128 else 1 for c in name)
        aw = min(w*.78, glyphs*sign_h*.61)
        if promenade:
            if name in ('FLOWING','EYESFASHION'):
                aw=min(3.904,w*.507)
            elif name=='服饰精品折扣':
                aw=w*.813
        ah = min(sign_h*(.44 if accent else .61), aw/max(1,glyphs)*1.23)
        b.text(name,(w*.5,-.347,z+(.135 if accent else .013)),ah,letters,width=aw,depth=.076)
        if accent:
            b.text(accent,(w*.5,-.313,z-sign_h*.246),min(.205,sign_h*.16),letters,
                   width=min(w*.71,.145*len(accent)),bold=False,depth=.041)
    if glazed and w>3.2:
        _shop_detail(b,a,name,w,top,frame,fascia,door,dw)
    if w>4 and glazed and r.random()<.69:
        x=.55 if door>w*.5 else w-.55
        mat=r.choice([a.red,a.orange,fascia])
        stripes=[r.uniform(.19,.4) for _ in range(4)]
        if not fitted:
            _plaque(b,x,-.041,1.70,.56,.95,a.poster,.056)
            _front(b,x,-.05,2.035,.53,.22,mat)
            _front(b,x,-.052,1.681,.457,.379,frame)
            for j,u in enumerate(stripes):
                xj=x+(j%2-.5)*.212
                zj=1.6+j//2*.166
                _front(b,xj,-.056,zj,u*.468,.134,a.boxes[(j+colors)%len(a.boxes)])
            _front(b,x,-.055,1.36,.428,.059,mat)
        b.box((door,-.24,.214),(dw+.2,.5,.024),a.coral if colors%2 else a.rubber)
    if promenade:
        _huaqing_display(b,a,name,w,top,door,dw,fascia,fitting)


def _north_windows(b,a,name,w,top,h,door,dw):
    """Surveyed 2023 north-facing shop group. Local X runs east to west."""
    white=a.s.mat('华清 · 灯箱面板','#eef0f1',.39,.08,.18,'paint')
    red=a.s.mat('华清 · 红色亚克力','#ce142a',.31,.12,.25,'paint')
    blue=a.s.mat('华清 · 蓝色亚克力','#182e93',.29,.1,.21,'paint')
    pink=a.s.mat('华清 · 褪色粉漆','#ca7e73',.54,.06,0,'paint')
    z=(h+top)*.5
    cx=w*(.72 if door<w*.5 else .28)
    # Return lips are visible from the east end of the walk.
    for x in (.022,w-.022):
        b.box((x,-.032,z),(.033,.587,h-top-.06),a.dark)
    if name=='茶百道':
        # Two levels on the same white fascia and an offset circular seal.
        _plaque(b,.5*w,-.291,z-.078,w-.078,h-top+.073,white,.566)
        b.box((w*.5,-.257,top-.141),(w-.12,.178,.051),a.char)
        b.text('茶百道',(w*.363,-.355,z-.341),.473,a.jet,width=w*.454,depth=.069)
        b.text('CHA BAI DAO',(w*.259,-.319,z+.231),.159,a.char,width=w*.29,depth=.032)
        b.text('2F',(w*.81,-.336,z+.24),.256,a.satin,width=.581,depth=.052)
        for j in range(3):
            b.box((w*.579,-.305,z+.13+.081*j),(w*(.174-.018*j),.034,.021),a.satin)
        b.cyl((w*.81,-.286,z-.33),(w*.81,-.381,z-.33),.389,a.char,36)
        b.torus((w*.81,-.383,z-.33),(0,-1,0),.356,.012,a.bronze,32,5)
        b.text('茶',(w*.81,-.413,z-.33),.448,a.goldled,width=.427,depth=.035)
        # Red menu band, a row of stacked takeaway cups and a ticket printer.
        _plaque(b,cx,.388,2.303,w*.397,.32,a.coral,.177)
        for j in range(5):
            x=cx+(j-2)*.505
            _front(b,x,.381,2.312,.441,.221,a.poster)
            b.cyl((x-.111,.373,2.312),(x-.111,.379,2.312),.073,a.boxes[j],12)
            for k in range(3):
                _front(b,x+.084,.376,2.274+.041*k,.139-.014*k,.011,a.coral)
        for i in range(3):
            x=cx+.574+.188*i
            hh=.269+.043*(i%2)
            b.cyl((x,.937,1.604),(x,.937,1.604+hh),.047,a.ivory,10,.072)
            for k in range(5):
                t=1.604+hh-.016*k
                b.cyl((x,.937,t),(x,.937,t+.007),.074,a.silk,12)
        b.box((cx-.721,.942,1.71),(.31,.276,.215),a.jet)
        b.box((cx-.72,.854,1.828),(.205,.062,.039),a.whitepvc)
        return
    if name=='中国联通':
        # The 5G panel sits over a separate dark louvred strip. Its upper and
        # lower red borders are continuous with the slanted central field.
        _plaque(b,.5*w,-.306,z+.171,w-.073,1.015,white,.602)
        _plaque(b,.5*w,-.226,top+.189,w-.09,.328,a.dark,.479)
        for j in range(6):
            b.box((w*.5,-.244,top+.067+j*.049),(w-.126,.052,.016),a.satin)
        for zz in (z+.623,z-.281):
            b.box((.5*w,-.311,zz),(w-.078,.026,.111),red)
        corners=[(.297*w,z-.23),(.656*w,z-.23),(.741*w,z+.572),(.382*w,z+.572)]
        b.mesh([(x,y,t) for y in (-.322,-.303) for x,t in corners],
               [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],red)
        b.text('5G',(.492*w,-.389,z+.165),.554,a.whiteled,width=1.144,depth=.072)
        b.text('n',(.618*w,-.377,z+.381),.212,a.whiteled,width=.217,depth=.061)
        b.text('智慧生活馆',(.834*w,-.353,z+.097),.204,a.char,width=w*.239,depth=.052)
        # Four loops and a raised diamond at the centre of the enamel emblem.
        xx,zz=.173*w,z+.365
        for i in range(4):
            u=i*pi*.5
            b.torus((xx+.144*cos(u),-.322,zz+.132*sin(u)),(0,-1,0),.086,.021,red,18,5)
            b.cyl((xx+.217*cos(u),-.323,zz+.191*sin(u)),
                  (xx+.217*cos(u+pi*.5),-.323,zz+.191*sin(u+pi*.5)),.013,red,6)
        b.text('中国联通',(xx,-.349,z+.009),.168,a.jet,width=1.058,depth=.046)
        b.text('China Unicom',(xx,-.333,z-.151),.077,a.char,width=.933,bold=False,depth=.03)
        # Window display: a suspended service strip and two bar lights with
        # actual endcaps. Floor-standing phones are fitted in _shop_detail.
        for j in range(2):
            x=cx+(j-.5)*1.177
            b.box((x,.391,2.693),(1.061,.167,.067),a.satin)
            b.box((x,.385,2.666),(1.012,.173,.027),a.whiteled)
            for dx in (-.432,.432):
                b.cyl((x+dx,.394,2.72),(x+dx,.394,top),.008,a.dark,5)
        _front(b,cx,.035,.613,w*.412,.309,red)
        b.text('中国联通',(cx-.481,.018,.609),.143,a.silk,width=.838,depth=.019)
        b.text('5G',(cx+.738,.017,.613),.182,a.silk,width=.399,depth=.019)
        for x in (door-.461,door+.461):
            _front(b,x,.079,1.211,.892,.049,red)
        # Recessed entrance under the three narrow signs. The stair rises
        # into the dark return; no picture or projected shadows are used.
        left=w-1.247
        b.box((left-.059,1.329,1.708),(.163,2.666,3.041),a.scoria)
        b.box((left-.057,-.049,1.706),(.196,.143,3.039),a.dark)
        b.box((w-.61,2.643,1.692),(1.132,.067,3.01),a.jet)
        b.box((w-.652,1.349,3.156),(1.226,2.691,.134),a.dark)
        for i in range(9):
            yy=.389+i*.253
            z0=.365+i*.167
            b.box((w-.692,yy,(z0+.2)*.5),(1.076,.253,z0-.2),a.scoria)
            b.box((w-.692,yy-.118,z0+.003),(1.071,.026,.015),a.satin)
        for x in (left+.106,w-.244):
            b.cyl((x,.29,1.251),(x,2.407,2.649),.023,a.satin,8)
            for i in (0,4,8):
                b.cyl((x,.344+i*.253,.36+i*.167),(x,.344+i*.253,1.291+i*.167),.014,a.dark,7)
        return
    if name=='天视明眼镜':
        # Three narrow wayfinding boxes interrupt the horizontal white sign.
        margin=1.439
        span=w-margin-.041
        _plaque(b,margin+span*.5,-.323,z,span,1.356,white,.611)
        for j in range(1,45):
            x=margin+span*j/45
            b.box((x,-.324,z),(.009,.012,1.332),a.ivory)
        b.text(name+'城',(margin+span*.5,-.429,z-.013),.707,blue,width=span*.908,depth=.113)
        b.box((margin+span*.5,-.197,top+.028),(span,.427,.086),a.dark)
        # The stair entry is shared by separate upper-floor tenants.
        for j in range(3):
            x=.256+.468*j
            _plaque(b,x,-.428,z-.096,.453,1.581,a.char,.661)
            _plaque(b,x,-.442,z-.096,.385,1.516,white,.021)
            if j!=1:
                line='KBS美发' if j==2 else '晨光文具'
                for k,ch in enumerate(line):
                    b.text(ch,(x,-.471,z+.436-1.048*k/(len(line)-1)),.148,a.dark,
                           width=.138 if ch.isascii() else .179,bold=False,depth=.032)
            else:
                for k in range(5):
                    # Small type is unreadable in the survey. Keep its layout.
                    u=z+.43-k*.268
                    for q in range(3):
                        _front(b,x,-.446,u+.04*q,.115+.037*((k+j+q)%3),.021,a.dark)
                for sign in (-1,1):
                    b.beam((x+.093*sign,-.45,z-.706),(x,-.45,z-.626),.017,.019,a.prussian)
        # The red glazed kiosk at the western edge of the shared stair is
        # visible in two survey periods. It stays inside the optician's pier.
        g=b.local((.548,-.112,.186))
        g.box((0,0,1.109),(.931,.207,2.218),a.coral)
        g.box((0,-.166,1.079),(.819,.176,2.019),a.dark)
        g.box((0,-.265,1.115),(.738,.042,1.637),a.clear)
        for sign in (-1,1):
            g.box((sign*.426,-.25,1.146),(.078,.202,2.231),red)
            g.box((sign*.133,-.288,1.094),(.027,.04,1.624),a.coral)
        for j in range(9):
            g.box((0,-.292,.271+.203*j),(.805,.04,.027),a.coral)
        g.box((0,-.281,.145),(.84,.103,.259),a.coral)
        g.box((0,-.234,2.058),(.871,.198,.245),red)
        g.box((0,-.343,2.061),(.607,.033,.119),a.silk)
        g.box((0,-.151,2.231),(.97,.483,.127),a.coral)
        g.box((0,-.151,2.315),(.926,.412,.058),red)
        g.cyl((.318,-.347,.949),(.318,-.347,1.167),.017,a.gold,8)
        # Back shelves of black and bronze cases behind the lens cabinet.
        for j in range(4):
            x=cx+.392*(j-1.5)
            b.box((x,1.063,1.722),(.333,.201,.212),a.char if j%2 else a.bronze)
            _front(b,x,.961,1.757,.209,.029,a.gold)
        return
    if name=='粉色卷帘':
        # Muted pink storefront with capsule-shaped recess and a pale roll-up
        # shutter. Keep the entrance and the narrow lit window at either side.
        _plaque(b,.5*w,-.326,z,w-.072,1.369,pink,.623)
        x=.519*w
        _plaque(b,x,-.348,z-.281,w*.629,.307,a.recess,.036)
        _plaque(b,x,-.359,z-.281,w*.616,.238,a.ivory,.025)
        for side in (-1,1):
            xx=x+side*w*.308
            b.cyl((xx,-.324,z-.281),(xx,-.352,z-.281),.151,a.recess,18)
            b.cyl((xx,-.329,z-.281),(xx,-.361,z-.281),.119,a.ivory,18)
        for j in range(6):
            u=x+.149*j-.395
            b.box((u,-.369,z-.279),(.047,.025,.112-.021*(j%2)),a.cool)
        lo,hi=door-dw*.5-.28,w-.229
        xx=(lo+hi)*.5
        # Frames are at the exterior face of the glass and in front of the pull.
        b.box((xx,-.159,1.569),(hi-lo,.048,2.72),a.ivory)
        for j in range(36):
            b.box((xx,-.187,.252+j*.075),(hi-lo,.027,.016),a.steel)
        for u in (lo-.068,hi+.068):
            b.box((u,-.164,1.674),(.155,.267,2.962),pink)
            b.box((u,-.302,1.597),(.038,.028,2.743),a.satin)
        b.box((xx,-.182,.247),(hi-lo,.092,.072),a.dark)
        b.box((xx,-.212,2.999),(hi-lo+.237,.323,.264),pink)
        b.box((xx,-.247,.457),(.187,.12,.036),a.char)
        # Pink pier and a frosted lower panel on the display window.
        b.box((.156,-.173,1.689),(.257,.263,2.981),pink)
        _front(b,(.233+lo)*.5,.029,.612,lo-.346,.712,pink)
        for j in range(7):
            b.box((.446+.139*j,.392,1.657),(.053,.296,2.768),a.door)
        return
    if name=='金色杯标':
        _plaque(b,w*.5,-.283,z,w-.074,1.341,a.yellow,.569)
        c=b.local((w*.5,-.324,z+.224))
        c.cyl((0,.056,0),(0,-.041,0),.315,a.bronze,24)
        c.torus((.16,-.052,.028),(0,-1,0),.091,.018,a.silk,16,5)
        c.box((0,-.061,0),(.292,.047,.204),a.silk)
        c.box((0,-.061,-.131),(.192,.041,.066),a.silk)
        c.box((0,-.063,.105),(.336,.055,.039),a.goldled)
        b.text('热饮',(w*.5,-.36,z-.247),.261,a.silk,width=.881,depth=.081)
        return
    if name=='百味鸡':
        _plaque(b,w*.5,-.302,z,w-.074,1.357,white,.614)
        b.cyl((.215*w,-.297,z+.205),(.215*w,-.369,z+.205),.282,a.char,24)
        b.torus((.215*w,-.372,z+.205),(0,-1,0),.227,.031,a.orange,20,4)
        b.text('百味鸡',(.228*w,-.381,z-.279),.364,a.prussian,width=w*.367,depth=.083)
        b.text('茶',(.727*w,-.384,z+.044),.621,a.coral,width=.603,depth=.087)
        for j in range(4):
            b.box((.843*w,-.328,z-.09+j*.057),(.396-.041*j,.063,.026),a.coral)
        return
    # White shop sign with a green wordmark at left and red service line
    # at right. Only the legible use is spelled out on the reconstruction.
    _plaque(b,.5*w,-.301,z,w-.076,1.359,white,.594)
    green=a.s.mat('华清 · 青绿字','#11995d',.35,.16,.23,'paint')
    b.text('LINLEE',(.205*w,-.387,z+.127),.404,green,width=.351*w,depth=.09)
    b.text('美容会所',(.68*w,-.377,z+.112),.431,a.coral,width=.526*w,depth=.082)
    b.text('reduce weight   skin care',(.68*w,-.331,z-.308),.159,a.coral,width=.524*w,bold=False,depth=.034)
    b.text('手打柠檬茶',(.205*w,-.354,z-.285),.162,green,width=.269*w,bold=False,depth=.058)
    b.box((door,-.164,2.925),(dw+.101,.361,.303),a.green)
    b.text('LINLEE',(door,-.379,2.913),.127,a.silk,width=.884,depth=.039)
    b.box((.482,.568,.702),(.506,.766,.993),a.ivory)
    for i in range(3):
        x=.34+i*.14
        b.cyl((x,.418,1.199),(x,.418,1.417),.045,a.ivory,9,.061)
        b.cyl((x,.418,1.417),(x,.418,1.432),.066,green,9)
        _front(b,x,.362,1.333,.062,.038,green)
    # Small cosmetics bottles along the inside of the window.
    for i in range(9):
        x=cx+.169*(i-4)
        t=1.759+.054*(i%3)
        b.cyl((x,.878,1.608),(x,.878,t),.052,a.ivory if i%3 else a.verdigris,10)
        b.cyl((x,.878,t),(x,.878,t+.046),.037,a.gold,9)
        _front(b,x,.824,t-.091,.055,.029,a.gold)


def _shop_detail(b,a,name,w,top,frame,fascia,door,dw):
    """Door decals, displays and freestanding fixtures behind real shop glass."""
    r=a.rooms
    for sign in (-1,1):
        x=door+.251*dw*sign
        _front(b,x,.096,1.21,.48*dw,.074,fascia)
        _front(b,x,.094,1.245,.475*dw,.012,a.silk)
        _front(b,x,.091,.286,.478*dw,.122,a.satin)
        _front(b,door+.18*dw*sign,.075,1.72,.093,.151,a.silk)
        _front(b,door+.18*dw*sign,.069,1.72,.062,.077,fascia)
    if r.random()<.48 and name!='粉色卷帘':
        _plaque(b,w-.35,-.312,top-.18,.29,.242,a.bsky,.08)
        for i in range(3):
            _front(b,w-.421+i*.073,-.318,top-.18,.041,.117,a.white)
    if r.random()<.49 and top>2.8 and name!='粉色卷帘':
        b.box((door,-.148,2.72),(dw+.15,.34,.131),a.dark)
        _front(b,door,-.326,2.719,.36,.045,a.greenled)
    cx=w*(.72 if door<w*.5 else .28)
    near=min(2.47,top-.33)
    if name in ('KFC','肯德基','汉堡王','麦当劳','STEPS','星巴克咖啡','STARBUCKS',
                '鲍师傅糕点','兰熊鲜奶','鲜芋仙','PARIS BAGUETTE','7-ELEVEN','瑞幸咖啡'):
        warm=name not in ('7-ELEVEN','瑞幸咖啡')
        count=max(2,round(w*.43))
        stride=(w-.52)/count
        for j in range(count):
            x=.26+stride*(.5+j)
            _plaque(b,x,1.665,near,stride-.021,.716,a.char,.201)
            _front(b,x,1.655,near,stride-.083,.644,a.poster)
            _front(b,x,1.643,near+.237,stride-.083,.14,fascia)
            for side in (-1,1):
                x0=x+side*.194*stride
                b.cyl((x0,1.656,near-.046),(x0,1.638,near-.046),.139,
                      r.choice((a.orange,a.yellow,a.coral) if warm else (a.teal,a.bsky,a.wood)),10)
                _front(b,x0,1.631,near-.235,.224*stride,.053,a.char)
        # Paper cups, register, illuminated price strip.
        b.box((cx-.105*w,1.034,1.76),(.375,.179,.296),a.char)
        _front(b,cx-.105*w,.931,1.77,.292,.169,a.poster)
        for k in range(5):
            x=cx+.13+.173*k
            h=r.uniform(.149,.253)
            b.cyl((x,.966,1.598),(x,.966,1.598+h),.054,a.ivory,7,.072)
            b.cyl((x,.966,1.598+h),(x,.966,1.615+h),.075,a.jet,7)
            _front(b,x,.898,1.61+h*.5,.072,.076,fascia)
    elif name in ('我爱我家','麦田','中国银行','招商银行','便利超市'):
        for row in range(3):
            for j in range(5):
                x=cx+(.054*w)*(j-2)
                z=1.20+.329*row
                _front(b,x,.046,z,.048*w,.286,a.poster)
                _front(b,x,.029,z+.121,.048*w,.051,fascia)
                for k in range(3):
                    _front(b,x,.027,z+.037-.063*k,.034*w,.019,a.jet)
    elif name in ('华为','中国移动 5G','中国联通'):
        # Illuminated service sign, mobile device displays and stands.
        material=a.coral if name!='中国移动 5G' else a.bsky
        x0=cx-.09*w
        _plaque(b,x0,.216,1.749,.91,1.31,a.satin,.061)
        _front(b,x0,.203,1.749,.861,1.243,a.poster)
        _front(b,x0,.194,2.134,.861,.482,material)
        b.text('5G' if name!='华为' else 'HUAWEI',(x0,.176,2.144),
               .219 if name!='华为' else .119,a.silk,width=.654,depth=.012)
        for i,col in enumerate((a.dark,a.satin,a.blue)):
            x=x0+(i-1)*.166
            z=1.507+.051*(i%2)
            _plaque(b,x,.171,z,.247,.453,col,.013)
            _front(b,x-.071,.163,z+.177,.051,.041,a.jet)
        for i in range(5):
            x=cx+.38*(i-2)
            b.box((x,.479,1.024),(.317,.31,.053),a.white)
            b.beam((x,.551,1.05),(x,.612,1.233),.093,.05,a.satin)
            b.box((x,.538,1.205),(.132,.043,.249),a.jet)
            _front(b,x,.51,1.204,.119,.201,a.ice if i%2 else a.silk)
            b.box((x,.417,1.083),(.185,.044,.097),a.sand)
        b.box((cx,.504,.619),(2.193,.46,.813),a.ivory)
        b.box((cx,.239,.941),(2.238,.131,.105),a.silk)
    elif name in ('服饰精品折扣','波司登','FLOWING','芯姿芬','EYESFASHION','ANTA'):
        x0=cx-.055*w
        item={'服饰精品折扣':'5','波司登':'SALE','FLOWING':'NEW',
              '芯姿芬':'NEW','EYESFASHION':'50%','ANTA':'SALE'}[name]
        mat=fascia if name in ('ANTA','芯姿芬') else a.char if name=='波司登' else a.coral
        _plaque(b,x0,.047,1.77,.73,1.18,mat,.061)
        b.text(item,(x0,-.015,1.879),.53 if len(item)==1 else .199,
               a.whiteled if mat!=a.white else a.red,width=.58 if len(item)>1 else .335,depth=.065)
        sublabel='折' if item=='5' else 'OFF' if item=='50%' else 'COLLECTION'
        b.text(sublabel,(x0,-.017,1.464),.198 if len(item)==1 else .063,a.silk,
               width=.188 if len(item)==1 else .603,depth=.068)
        bx=cx+.097*w
        # A rail of coloured merchandise hanging inside the display window.
        b.box((bx,.563,2.262),(w*.175,.086,.073),a.satin)
        for j in range(7):
            xj=bx+.021*w*(j-3)
            b.box((xj,.555,2.163),(.026,.043,.162),a.satin)
            b.box((xj,.537,1.803),(.018*w,.417,.641-.021*(j%3)),a.boxes[(j+len(name))%9],.038*j)
            _front(b,xj,.283,2.014,.058,.084,a.ivory)
    # Both halves of each projecting sign can be seen along the street.
    if name in ('星巴克咖啡','兰熊鲜奶','一口茶','庆丰包子铺','瑞幸咖啡','KFC',
                '武圣羊汤','M Stand','7-ELEVEN','海伦司','便利超市','书报亭'):
        x=.479
        b.box((x,-.663,top+.749),(.068,1.18,.094),a.bronze)
        b.box((x,-.515,top+.115),(.073,.899,.074),a.bronze)
        z=top+.32
        b.cyl((x-.112,-1.036,z),(x+.112,-1.036,z),.397,fascia,20)
        for side in (-1,1):
            g=b.local((x+.112*side,-1.036,z),side*pi/2)
            g.torus((0,-.006,0),(0,-1,0),.357,.019,a.silk,16,4)
            g.text(name[0],(0,-.047,0),.376,a.whiteled if fascia!=a.white else a.red,
                   width=.327,depth=.038)
    if name in ('全时便利','华清口腔','吴裕泰','庆丰包子铺','兰熊鲜奶','中国银行',
                '7-ELEVEN','PARIS BAGUETTE','CoCo都可','多乐之日','汉堡王','星巴克咖啡'):
        # A-board with a hinged rear support and graphic menu.
        x=w-.871 if door<w*.5 else .865
        for side in (-1,1):
            b.beam((x+.32*side,-.89,.149),(x+.32*side,-.57,1.324),.053,.053,a.dark)
            b.beam((x+.32*side,-.286,.149),(x+.32*side,-.57,1.324),.053,.053,a.dark)
        b.box((x,-.57,1.314),(.732,.089,.091),a.wood)
        _plaque(b,x,-.899,.843,.594,.847,a.jet,.075)
        _front(b,x,-.906,.853,.537,.792,a.poster)
        _front(b,x,-.916,1.126,.53,.205,fascia)
        # A distinct graphic for each shop type, rather than a text placeholder.
        if name in ('中国银行','华清口腔','全时便利','7-ELEVEN'):
            for j in range(4):
                _front(b,x+(j%2-.5)*.201,-.916,.626+.245*(j//2),
                       .171,.217,(a.coral,a.yellow,a.teal,a.bsky)[j])
        else:
            b.cyl((x,-.914,.799),(x,-.925,.799),.206,a.coral,16)
            b.cyl((x,-.933,.799),(x,-.941,.799),.161,a.yellow,15)
            _front(b,x,-.952,.806,.263,.079,a.silk)
        _front(b,x,-.918,.519,.374,.043,a.char)


def _row(b, a, length, units, height=4.7, glazed=True, promenade=False, floor_ends=(0,0)):
    """Build weighted storefronts. Optional fourth argument is bilingual subline."""
    scale = length/sum(u[0] for u in units)
    start = 0
    for i,u in enumerate(units):
        width = u[0]*scale
        ends=(floor_ends[0] if i==0 else 0,floor_ends[1] if i==len(units)-1 else 0)
        _shop(b.local((start,0,0)), a, u[1], width, u[2], height,
              u[3] if len(u)>3 else None,glazed,promenade,ends)
        start += width


def _grid(b, a, width, height, nx, nz, glass, frame=None, mullion=.084, fixed=False):
    """Glazed wall from local lower-left origin with projecting mullions."""
    frame = a.dark if frame is None else frame
    u, v = width/nx, height/nz
    for j in range(nz):
        for i in range(nx):
            if i%4==0:
                seed=a.lit.uniform(.3,.68) if a.lit.random()<.89 else a.lit.uniform(.715,.788)
            t=seed+a.lit.uniform(-.032,.032) if seed<.68 else seed
            _front(b,u*(i+.5),-.022,v*(j+.5),u-.013,v-.013,glass,.459 if fixed else t)
    for i in range(nx+1):
        b.box((u*i,-.053,height/2),(mullion,.14,height),frame)
    for i in range(nz+1):
        b.box((width/2,-.053,v*i),(width,.145,mullion),frame)


def _plant(b, a, x, y, length, width=1.25, cap=.51):
    b.box((x,y,cap/2),(length,width,cap),a.polished)
    b.box((x,y,cap),(length+.09,width+.09,.105),a.coping)
    b.box((x,y,cap+.064),(length-.119,width-.128,.061),a.door)
    for sign in (-1,1):
        b.box((x,y+sign*(width*.5-.041),cap+.093),(length,.112,.09),a.coping)
    n=max(1,round(length/.77))
    tops=[a.rng.uniform(.496,.649) for i in range(n)]
    r=Random(str((x,y,length,width)))
    for i,ht in enumerate(tops):
        xx=x+(length-.285)*((i+.5)/n-.5)
        for k in range(2 if width>1.196 else 1):
            yy=y+(k-.5)*(width-.72) if width>1.196 else y
            xx1=xx+(.194 if k else -.194) if width>1.196 else xx
            a.s.tree(b.xyz((xx1,yy+r.uniform(-.041,.052),cap+.085)),
                     ht+r.uniform(.303,.399),'bush')


def _service_roof(s, b, a, x, y, w, d, crowded=True):
    """An exposed duct run with supports at the corners and intake hoods."""
    v=b.local((x,y,0))
    for xx in (-.317,.321):
        q=xx*w
        v.cyl((q,-d*.455,.39),(q,d*.441,.39),.161,a.steel,9)
        for j in range(1+int(d/3.23)):
            u=-d*.45+j*2.862
            v.box((q,u,.132),(.562,.173,.283),a.mortar)
            v.cyl((q,u-.051,.39),(q,u+.055,.39),.199,a.char,10)
        for t in (-1,1):
            v.box((q,.446*d*t,.653),(.458,.431,1.311),a.steel)
            v.box((q,.446*d*t,1.033),(.487,.49,.165),a.jet)
            v.box((q,.446*d*t,1.319),(.531,.501,.121),a.sill)
    v.box((0,-.21*d,.276),(w*.81,.424,.345),a.satin)
    v.box((0,-.21*d,.104),(w*.81,.343,.212),a.mortar)
    if crowded:
        for side in (-1,1):
            for j in range(3):
                s.instance('roof_vent',v.xyz((side*1.129,j*1.5684,.034)),v.a,.927)
        for xx in (-1.93,1.93):
            for y0 in (0,1.78,3.639):v.box((xx,y0,.286),(.156,.169,.58),a.char)
            v.box((xx,1.847,.607),(.16,3.92,.143),a.steel)
    for xx in (-.141,.141):
        v.box((xx*w,.272*d,.225),(w*.172,d*.209,.465),a.mortar)
        v.box((xx*w,.272*d,.495),(w*.182,d*.22,.087),a.satin)
        v.box((xx*w,.272*d,.542),(w*.16,d*.20,.041),a.grey)
        for j in range(4):
            v.box((xx*w,(.207+.044*j)*d,.563),(w*.169,.068,.053),a.steel)

def _roofplant(b, a, x, y, w=5., d=3., h=2.):
    """Mechanical plant with cap flashing, ventilation and fan guards."""
    b.box((x,y,h*.47),(w,d,h*.94),a.mortar)
    b.box((x,y,h-.035),(w+.18,d+.18,.12),a.satin)
    for i in range(max(1,round(w/2.2))):
        fx=x+w*((i+.5)/max(1,round(w/2.2))-.5)
        r=min(.71,d*.34,w*.26)
        b.cyl((fx,y,h),(fx,y,h+.21),r,a.dark,12)
        b.cyl((fx,y,h+.21),(fx,y,h+.22),r*.84,a.jet,12)
        for j in range(6):
            dx=r*(j/5-.5)*1.45
            b.box((fx+dx,y,h+.23),(.055,2*sqrt((r*.94)**2-dx*dx),.045),a.steel)
    for i in range(5):
        b.box((x,y-d/2-.05,h*(.19+i*.13)),(w*.83,.18,.081),a.dark)


# U-Center. Ground plan in a local frame with positive Y north.
# OSM maps the tall bar on the east. Photographs from Zhanchunyuan West
# Road and the visible roof line show the opposite, with a low inner roof.
_U_ANGLE = .0283
_U_NW = (153.55,-92.0,0.)
_U_OFFICE = [(0,-126),(59,-126),(59,-100),(25,-100),(25,-26),
             (59,-26),(59,0),(8,0),(0,-8)]
_U_BASE = [(0,-126),(59,-126),(59,0),(8,0),(0,-8)]


def _uc(s, name):
    return s.batch('优盛 · '+name).local(_U_NW,_U_ANGLE)


def _wdk(b, x, y, z, h, mat):
    """Reduced interleaved strokes of the shopping centre entry wordmark."""
    f = b.local((x,y,z))
    for stroke in [
        [(-1.01,.38),(-.78,-.24),(-.72,.22),(-.44,-.22),(-.55,.64)],
        [(-.44,-.18),(-.28,.53),(.07,.43),(.34,.19),(.16,-.06),(-.34,-.18)],
        [(.42,.85),(.36,.18),(.39,-.65)],
        [(.87,.36),(.35,.01),(1.08,.09)],
        [(-1.22,-.53),(.48,.01)],
    ]:
        for p, q in zip(stroke,stroke[1:]):
            f.cyl((p[0]*h,0,p[1]*h),(q[0]*h,0,q[1]*h),max(.021,h*.027),mat,8)


def _reveal(f,a,x,y,z,width,warm,variant):
    """Shallow but physical bay with roller blind, desk and lights behind glass."""
    g=f.local((x,y,z))
    for sign in (-1,1):
        g.box((sign*width*.5,.402,0),(.049,.876,2.54),a.bronze)
        g.box((0,.395,sign*1.227),(width,.878,.065),a.dark)
    _front(g,0,.852,0,width-.034,2.48,a.poster if warm else a.wall)
    g.box((0,.439,1.139),(width*.751,.217,.089),a.warmled if warm else a.whiteled)
    g.box((0,.208,-.795),(width*.853,.386,.092),a.cool)
    g.box((0,.278,-.927),(width*.751,.187,.242),a.dark)
    if variant in (0,1):
        g.box((0,.233,-.516),(.059,.069,.349),a.dark)
        g.box((0,.237,-.41),(.581,.084,.368),a.jet)
        if variant==1:g.box((-.427,.311,-.622),(.122,.196,.24),a.grey)
    else:
        for i,col in enumerate((a.prussian,a.cream,a.scoria)):
            g.box(((i-1)*.142,.177,-.565),(.103,.202,.377),col)
    if variant in (1,3):
        length=.483 if variant==1 else 1.281
        g.box((0,.058,1.27-length*.5),(width-.071,.062,length),a.linen)
        g.box((0,.057,1.27-length),(width-.056,.079,.062),a.chrome)


def _upper_window(f,a,w,h,nx,nz,style,light=True):
    """Glazed display wall along U-Center's ground-floor canopy.

    Shallow merchandising units and the pendant lamps are inside the frame.
    The main shell returns behind the opaque backing of each case.
    """
    m=(a.green,a.coral,a.yellow,a.teal,a.bsky)[style%5]
    y=-.894
    unit=w/nx
    for j in range(nx):
        x=unit*(j+.5)
        for k in range(nz):
            _front(f,x,y,h*(k+.5)/nz,unit-.053,h/nz-.043,a.clear)
        _front(f,x,-.177,h*.5,unit-.009,h,a.wood if (j//4+style)%2 else a.scoria)
        # Repeated metal shadow box behind the glass, with an open centre.
        f.box((x,-.542,h-.079),(unit,.774,.194),a.satin)
        f.box((x,-.529,.285),(unit,.743,.569),a.bronze)
        f.box((x,-.537,.589),(unit,.758,.082),a.satin)
        if j%3!=1:
            # Square fabric lighting shades. Color temperature is grouped.
            f.cyl((x,-.487,h-.104),(x,-.487,h-.927),.018,a.jet,6)
            f.cyl((x,-.487,h-1.281),(x,-.487,h-.926),.305,a.silk if light else a.cream,10,.223)
            f.cyl((x,-.487,h-1.317),(x,-.487,h-1.277),.302,a.warmled if light else a.sand,10)
        if j%4==0 and style!=0:
            # Fixed illuminated menu, header artwork and price cells.
            _plaque(f,x,-.443,2.173,unit*.719,2.607,a.char,.213)
            _front(f,x,-.452,2.193,unit*.681,2.488,a.poster)
            _front(f,x,-.462,2.811,unit*.637,1.159,m)
            f.cyl((x,-.468,2.811),(x,-.489,2.811),.328,a.silk,16)
            f.box((x,-.499,2.801),(.399,.034,.093),m)
            for k in range(5):
                _front(f,x-.04,-.469,1.172+k*.192,unit*(.416 if k%2 else .553),.066,a.char)
        elif j%3==2:
            # Wooden baffles echo the metal cladding and partly shade the glass.
            for k in range(6):
                xx=x+unit*(k/6-.4167)
                f.box((xx,-.315,h*.51),(.061,.164,h*.892),a.wood,-.257)
        else:
            # A counter and chairs can be seen end-on and from above.
            f.box((x,-.526,1.357),(unit*.849,.454,.126),a.wood)
            for side in (-1,1):
                f.box((x+side*.368,-.523,.98),(.066,.098,.709),a.satin)
                f.box((x+side*.416,-.283,1.363),(.291,.085,.734),a.bronze)
            f.cyl((x,-.589,1.415),(x,-.589,1.882),.109,a.verdigris,10,.071)
            for side in (-1,1):
                f.cyl((x,-.589,1.828),(x+side*.138,-.582,2.149),.087,a.hedge,6,.026)
        if light and (j%3==0 or j==nx-2):
            a.s.light('商场 · 餐厅橱窗',f.xyz((x,-.589,h*.598)),'#ffdbab' if style%3 else '#ffba74',49,.273)
    for i in range(nx+1):
        x=i*unit
        f.box((x,y-.061,h*.5),(.081,.128,h),a.jet)
        if i in (0,nx) or i%3==1:
            f.box((x,-.576,h*.5),(.135,.866,h+.054),a.dark)
    for i in range(nz+1):
        f.box((w*.5,y-.064,h*i/nz),(w,.132,.071),a.jet)
    # Bronze hand rail with thin safety glazing on the interior return.
    for z in (.671,1.703):
        f.box((w*.5,-.793,z),(w,.061,.041),a.bronze)
    if light:
        f.box((w*.5,-.728,h-.213),(w,.067,.028),a.goldled)
    for i in range(2):
        f.box((w*.5,-.6,h*i),(w,.851,.079),a.char)


def _retail_stock(b,a,name,x,w,z,h,mat,index,row):
    """Small-scale physical display stock for the bays close to a walking eye."""
    food=name in ('茶百道','瑞幸咖啡','兰熊鲜奶','鲜果茶','星巴克咖啡','STARBUCKS',
                  '杏仁茶','迷你站奶茶','wagas','LELECHA','鲜芋仙','茶颜铺','')
    fabric=name in ('EYESFASHION','FLOWING','服饰精品折扣','RELX')
    if food:
        if index%3==2:
            for j in range(2):
                u=x+(j-.5)*.148
                b.cyl((u,2.25,z),(u,2.25,z+h),.064,a.ivory if j else mat,7,.082)
                b.cyl((u,2.25,z+h),(u,2.25,z+h+.027),.081,a.bronze,7)
                _front(b,u,2.166,z+.55*h,.093,.083,a.poster if j else a.bsky)
        else:
            # Smoky glass jar with a ribbon label and a brass lid.
            b.cyl((x,2.253,z),(x,2.253,z+h),.112,a.bronze if row else mat,9)
            b.cyl((x,2.253,z+h),(x,2.253,z+h+.032),.113,a.gold,9)
            _front(b,x,2.137,z+.51*h,.136,.096,a.poster)
            _front(b,x,2.134,z+.54*h,.086,.019,a.scoria)
    elif fabric:
        # Distinct folded textiles with a narrow ticket at the shelf edge.
        n=3+(row+index)%3
        for j in range(n):
            col=(mat,a.linen,a.indigo,a.whitepvc,a.door)[j]
            b.box((x,2.236,z+.031+j*.053),(.728*w,.319,.048),col,.014*(index%5-2))
        _front(b,x,2.078,z-.027,.123,.051,a.silk)
    else:
        # Cartons and contrasting display bands at the counter.
        p=2 if w>.423 else 1
        for j in range(p):
            x0=x+(j-(p-1)*.5)*.362*w
            col=mat if j else a.cream
            b.box((x0,2.246,z+h*.5),(.657*w/p,.232,h),col)
            _front(b,x0,2.124,z+h*.753,.637*w/p,.047,a.prussian if row else a.coral)
            _front(b,x0,2.126,z+h*.351,.459*w/p,.038,a.silk)


def _mall_cafe(s,a):
    """The shaded forecourt in front of the north and oblique façades."""
    g=_uc(s,'购物中心 · 北街橱窗与咖啡外摆')
    q=g.local((59,0,0),pi)
    for x,label,price,accent in ((2.09,'早餐','28',a.green),(17.65,'手作面包','16',a.bronze),
                                 (43.8,'鲜果茶','12',a.teal)):
        _chalkboard(q.local((x,0,-.018)),a,0,-1.172,label,price,accent)
    for x in (4.46,6.71,13.63,15.872):
        _cafeset(q.local((x,-1.233,-.018)),a,0,True)
    # Narrow railing with forecourt planters. Opening to the north lobby is
    # kept free. All tables have actual surfaces, stands and supporting feet.
    for x,w in ((5.52,4.173),(14.59,4.991)):
        q.box((x,-3.546,.409),(w,.504,.486),a.scoria)
        q.box((x,-3.546,.65),(w-.119,.391,.046),a.door)
        for d in (-1,1):
            q.box((x,-3.546+.225*d,.665),(w,.061,.086),a.bronze)
        n=round(w/.447)
        for j in range(n):
            s.tree(q.xyz((x+w*((j+.5)/n-.5),-3.54,.663)),.543+.018*(j%3),'bush')
    diag,wd=_outward(g,(8,0),(0,-8))
    # Portable menu and empty round tables against the diagonal.
    _chalkboard(diag.local((0,0,-.018)),a,1.821,-1.799,'拿铁','32',a.green)
    for x in (3.733,5.854,10.086):
        _cafeset(diag.local((x,-.67,-.018)),a,0,True)
    for x in (1.29,5.37,9.89):
        pos=diag.xyz((x,-.842,3.396))
        s.light('商场 · 雨棚咖啡灯',pos,'#ffd191',69,.328,'SPOT',
                target=diag.xyz((x,-1.977,.619)),cone=1.437)
        diag.beam((x,-.263,3.616),(x,-.691,3.517),.072,.061,a.satin)
        diag.cyl((x,-.691,3.457),(x,-.691,3.596),.112,a.char,10)
        diag.cyl((x,-.691,3.449),(x,-.691,3.457),.102,a.warmled,10)
    # Ceiling spill near the arcade entrances and small brass inlaid runners.
    for x in (4.15,12.188,30.284,36.131,44.278,49.29):
        s.light('优盛 · 入口橱窗',q.xyz((x,.723,2.905)),'#ffe0b6',137,.602)
        for i in (-1,1):
            q.box((x+i*.881,-1.815,.179),( .029,2.991,.004),a.bronze)
    for j in range(5):
        x=29.772+j*1.846
        q.cyl((x,-3.759,.167),(x,-3.759,.841),.091,a.satin,10)
        q.cyl((x,-3.759,.768),(x,-3.759,.799),.101,a.silk,10)
        q.cyl((x,-3.759,.843),(x,-3.759,.869),.102,a.bronze,10)
    for j in range(2):
        x=29.128+8.611*j
        q.box((x,-2.293,.179),(.411,2.201,.017),a.polished)


def _office_wall(b, a, p, q, n, bays, marked):
    f, length = _outward(b,p,q)
    u = length/n
    foot, v = 15.2, 6.54
    top = foot+6*v
    splice=a.s.mat('优盛 · 钴蓝釉面背板','#294970',rough=.291,metal=.273,kind='metal')
    seal=a.s.mat('优盛 · 中空玻璃胶缝','#262b31',rough=.54,kind='paint')
    rr=Random(str((p,q,n)))
    for i in range(n):
        recess = i in bays
        x = (i+.5)*u
        y = -.098 if recess else -1.23
        occupied=marked is not None and not recess
        if not recess:
            _plaque(f,x,-.241 if occupied else -1.15,(foot+top)/2,u-.41,
                    top-foot-.13,a.dark,.267 if occupied else 1.17)
        for j in range(6):
            z = foot+(j+.5)*v
            if occupied:
                # The reveal leaves just under a metre between the window
                # panes and structural backing. Spandrels close the edges.
                _front(f,x,-.252,z,u-.86,v-.51,a.strongblue,.54)
                f.box((x,y+.452,z),(u-.701,.961,.733),splice)
                _front(f,x,y-.064,z,u-1.156,.817,splice)
                _front(f,x,y-.067,z,(u-1.29)/5-.052,v-.464,splice)
                for h0 in (-.409,.409):
                    f.box((x,y-.086,z+h0),(u-1.149,.051,.049),seal)
                for sign in (-1,1):
                    f.box((x+sign*(u-.981)*.5,y+.453,z),(.452,.972,v-.214),a.bronze)
                    f.box((x,y+.449,z+sign*(v-.482)*.5),(u-.74,.953,.453),a.dark)
            else:
                _front(f,x,y,z,u-.86,v-.51,a.strongblue,.54)
            # Two 3.27 m levels per bronze stone structural module.
            pane = (u-1.29)/5
            rooms = [a.lit.uniform(.26,.68) if a.lit.random()<.825 else a.lit.uniform(.71,.877)
                     for k in range(4)]
            for side in range(5):
                c = x+pane*(side-2)
                m = a.strongblue if side==2 else a.rng.choice([a.blue,a.blue,a.strongblue])
                for dz in (-1.59,1.59):
                    t=rooms[(dz>0)+2*(side>2)] if side!=2 else .32
                    seed=t+a.lit.uniform(-.05,.045) if t<.68 else t
                    lit=occupied and t>.72 and side!=2
                    if lit:
                        _reveal(f,a,c,y,z+dz,pane,t<.845,(j*3+side+i)%4)
                    elif occupied and side!=2 and rr.random()<.197:
                        # Interior linen roller blinds and aluminium bottom bars.
                        blind_drop=rr.choice((.39,.711,1.316,1.804))
                        _front(f,c,y-.053,z+dz+1.241-blind_drop*.5,pane-.104,blind_drop,
                               a.blind if rr.random()<.562 else a.window,.546)
                        f.box((c,y-.073,z+dz+1.247-blind_drop),(pane-.114,.073,.029),a.satin)
                    _front(f,c,y-.039,z+dz,pane-.052,2.55,a.clear if lit else m,seed)
                    if side != 2 and not recess and a.rng.random()<.155 and not lit:
                        _front(f,c,y-.055,z+dz+.73,pane-.093,.21,a.windows[9])
            for side in range(6):
                f.box((x+(side-2.5)*pane,y-.086,z),(.055,.095,v-.34),a.jet)
            for dz in (-2.1,-.54,.54,2.1):
                f.box((x,y-.095,z+dz),(u-.66,.085,.064),a.jet)
            if recess:
                for qx in (-.37,.0,.37):
                    f.box((x+qx*u,-1.287,z+1.697),(.061,.081,.913),a.bronze)
                f.box((x,-1.306,z+2.098),(u-.468,.092,.092),a.satin)
                f.box((x,-.67,z+1.24),(u-.57,1.38,.22),a.dark)
                f.box((x,-1.24,z+1.64),(u-.44,.064,.76),a.grey,tint=.332)
            if not recess:
                f.box((x+.5*u-.709,-1.37,z),(.916,.107,v-.231),a.bronze)
                if occupied:
                    for k in range(9):
                        f.box((x+.5*u-.627+k*.057,-1.453,z),(.026,.067,v-.431),a.dark)
                for k in range(3):
                    f.box((x+.5*u-.76+k*.131,-1.447,z),(.051,.088,v-.29),a.dark)
    for i in range(n+1):
        x = u*i
        f.box((x,-.715,(foot+top)/2),(.57,1.51,top-foot+.37),a.scoria)
        _plaque(f,x,-1.48,(foot+top)/2,.49,top-foot+.32,a.bronze,.158)
        if marked is not None:
            for j in range(42):
                z=foot+(j+.5)*v/7
                _front(f,x,-1.495,z,.549,.023,seal)
            for row in range(1,7):
                z=foot+v*row
                f.cyl((x,-1.483,z),(x,-1.557,z),.132,a.cool,8)
                f.cyl((x,-1.55,z),(x,-1.568,z),.084,a.ivory,8)
    for row in range(7):
        z = foot+row*v
        f.box((length/2,-.665,z),(length+.39,1.49,.382),a.scoria)
        _plaque(f,length/2,-1.51,z,length+.49,.185,a.bronze,.11)
    f.box((length/2,-.28,top+.30),(length+.31,2.01,.245),a.steel)
    if marked is not None:
        x = length-u if marked=='right' else u
        _plaque(f,x,-1.365,top+1.89,u*2,3.77,a.dark,1.07)
        f.box((x,-1.41,top+3.81),(u*2+.27,.73,.24),a.scoria)
        for xx in (x-u,x+u):
            f.box((xx,-.72,top+1.92),(.56,1.42,3.95),a.scoria)
        f.text('U-CENTER',(x,-1.535,top+1.88),2.08,a.whiteled,width=u*1.72,depth=.161)


def _uc_ad(b, a):
    """North-west chamfer with clock, two tiers of LED panels and brand mark."""
    f, w = _outward(b,(8,0),(0,-8))
    z = 15.25
    _plaque(f,w/2,-1.22,z+21.5,w+.47,43.1,a.dark,1.39)
    for x in (-.04,w+.04):
        f.box((x,-.79,z+21.5),(.59,1.56,43.26),a.scoria)
    for level in (0,14.5,21.3,37.68,42.96):
        f.box((w/2,-1.18,z+level),(w+.28,.67,.24),a.scoria)
    for i, mat in enumerate([a.coral, a.prussian, a.teal]):
        x = w/2 + (i-1)*3.26
        _plaque(f,x,-1.34,22.55,3.09,13.77,mat,.15)
        _front(f,x,-1.353,27.65,2.91,2.5,a.poster)
        f.text(('5F','6F','3F')[i],(x,-1.398,27.60),1.14,mat,width=1.99,depth=.047)
        for j,c in enumerate(('潮流空间','屋顶花园','城市生活')[i]):
            f.text(c,(x,-1.401,25.06-j*2.07),1.41,a.silk,width=1.47,depth=.064)
        for j in range(6):
            _front(f,x,-1.366,16.51+j*.161,2.38,.035,a.silk)
    _wdk(f,w*.32,-1.38,32.85,2.48,a.whiteled)
    f.text('购物',(w*.72,-1.416,33.91),1.61,a.whiteled,width=3.51,depth=.199)
    f.text('中心',(w*.72,-1.416,31.68),1.61,a.whiteled,width=3.51,depth=.199)
    _plaque(f,w/2,-1.296,44.75,w-.84,15.88,a.poster,.08)
    f.text('海 淀',(w/2,-1.418,49.28),1.29,a.coral,width=6.81,depth=.124)
    f.text('ZHONGGUANCUN',(w/2,-1.387,47.88),.55,a.prussian,width=7.23,depth=.079)
    # Abstract ribbons on the illuminated billboard are geometry, not a bitmap.
    for j in range(3):
        mat = [a.coral,a.strongblue,a.orange][j]
        for k in range(15):
            def pt(t):
                return (1.2+8.9*t,-1.369-j*.037,42.6+1.27*sin((t+.07*j)*pi*1.71)-.7*j)
            f.beam(pt(k/15),pt((k+1)/15),.041,.29,mat)
    f.text('北京',(w/2,-1.43,38.50),.69,a.prussian,width=2.72,depth=.136)
    for i in range(12):
        if i%3==0:continue
        t = 2*pi*i/12
        f.cyl((w/2+4.12*sin(t),-1.34,55.56+1.91*cos(t)),
              (w/2+3.79*sin(t),-1.34,55.56+1.54*cos(t)),.06,a.ivory,7)
    for label,xx,zz in [('12',0,1.73),('3',4.04,0),('6',0,-1.72),('9',-4.024,0)]:
        f.text(label,(w*.5+xx,-1.471,55.56+zz),.628,a.ivory,width=.615 if label!='12' else 1.05,depth=.261)
    f.cyl((w/2,-1.22,55.56),(w/2,-1.533,55.56),.23,a.satin,16)
    for tx,tz in ((2.82,.41),(-1.7,.94)):
        f.beam((w/2,-1.436,55.56),(w/2+tx,-1.436,55.56+tz),.15,.13,a.whiteled)


def _services(f,a,points,diameter=.15,z=.397):
    """Hydronic pair and insulated return bends on concrete supports."""
    for p,q in zip(points,points[1:]):
        g,w=_outward(f,p,q)
        n=max(1,round(w/4.239))
        for d in (-1,1):
            y=d*diameter*.99
            g.cyl((-.105,y,z),(w+.105,y,z),diameter*.5,a.steel,7)
            g.cyl((.153,y,z),(.247,y,z),diameter*.589,a.bronze,7)
            g.cyl((w-.298,y,z),(w-.222,y,z),diameter*.592,a.bronze,7)
        for i in range(n):
            x=(i+.5)*w/n
            g.box((x,0,.097),(.31,diameter*4.011,.194),a.mortar)
            g.box((x,0,(z+.142-diameter*.5)*.5),(.122,diameter*3.411,z-.142-diameter*.5),a.dark)
            g.box((x,0,z-diameter*.5),(.176,diameter*3.64,.073),a.satin)
    for x,y in points[1:-1]:
        f.box((x,y,z),(.581,.594,diameter*1.422),a.satin)


def _hood(f,a,x,y,w,d,h):
    """Box vent with weather hood, shadow gap and aluminium louvres."""
    f.box((x,y,.112),(w+.11,d+.1,.194),a.mortar)
    f.box((x,y,h*.473),(w,d,h*.915),a.steel)
    f.box((x,y,h-.211),(w+.042,d+.039,.301),a.jet)
    f.box((x,y,h+.011),(w+.127,d+.127,.117),a.oxide)
    for k in range(3):
        f.box((x,y,h-.089-.092*k),(w+.087,d+.078,.028),a.satin)


def _parapet(f,a,outline,h=.712,rail=False):
    for p,q in _edges(outline):
        g,length=_outward(f,p,q)
        g.box((length*.5,.135,h*.5),(length+.063,.274,h),a.scoria)
        g.box((length*.5,.135,h),(length+.093,.33,.079),a.satin)
        g.box((length*.5,.284,.162),(length,.147,.297),a.dark)
        if rail:
            n=max(1,round(length/3.77))
            g.cyl((0,.121,h+.341),(length,.121,h+.341),.036,a.ivory,6)
            for i in range(n):
                xx=length*(i+.33)/n
                g.box((xx,.121,h+.171),(.057,.061,.356),a.steel)


def _top_deck(r,a):
    """Upper office service routes and long rectangular mechanical plinths."""
    g=r.local((0,0,54.697))
    _parapet(g,a,_U_OFFICE,.648,True)
    _services(g,a,[(17.1,-19.23),(22.91,-19.23),(22.91,-111.1),(16.21,-111.1)],.199,.487)
    _services(g,a,[(21.,-23.03),(56.4,-23.03),(56.4,-14.5),(48.05,-14.5)],.182,.437)
    _services(g,a,[(22.652,-102.07),(56.448,-102.07),(56.448,-113.24),(51.765,-113.24)],.182,.437)
    _services(g,a,[(4.962,-23.458),(4.962,-31.264),(11.278,-31.264),(11.278,-48.12)],.137,.327)
    _services(g,a,[(16.465,-69.375),(21.179,-69.375),(21.179,-99.25),(14.6,-99.25)],.154,.373)
    # Paired stacks and the service corridor along the west roof.
    for i,y in enumerate((-36.8,-44.3,-52.7,-62.05,-68.93,-77.45,-84.97,-92.74)):
        _hood(g,a,2.1,y,1.271,2.947,1.187 if i%2 else 1.563)
        g.box((3.79,y,.507),(2.28,.616,.441),a.satin)
    for i in range(26):
        g.box((19.036,-28.312-2.633*i,.052),(1.552,2.592,.102),a.coping)
    for i in range(8):
        g.box((7.065+i*1.285,-11.135,.045),(1.246,16.743,.108),a.wall)
    # The long low hoods and groups of cooling fans are visible even from
    # the rail-side crossing. Pads carry the machines clear of the membrane.
    for y in (-7.92,-16.682,-118.67):
        for x in (29.576,34.672,39.768,44.864,49.96):
            _hood(g,a,x,y,3.717,1.327,1.012 if y<-100 else .77)
    for i in range(4):
        _roofplant(g.local((0,0,2.866)),a,12.093,-49.136-6.355*i,4.561,3.625,1.41)
    for x,y,z in [(13.91,-102.09,3.619),(14.39,-17.463,3.714),(37.58,-113.94,2.704),
                  (43.37,-12.1,2.474)]:
        k=g.local((x,y,z))
        _hood(k,a,0,0,1.511,1.39,1.237)
        for shift in (-1,1):
            k.cyl((2.61*shift,.068,0),(2.61*shift,.068,1.625),.114,a.satin,8)
            k.cyl((2.61*shift,.068,1.594),(2.61*shift,.068,1.668),.177,a.bronze,8)
    for x,y,angle in [(6.929,-20.127,-pi/2),(20.51,-106.98,pi/2),(7.397,-56.78,-pi/2)]:
        h=g.local((x,y,0),angle)
        _plaque(h,0,-.076,1.186,1.297,2.287,a.bronze,.157)
        _front(h,0,-.081,1.181,1.111,2.133,a.satin)
        h.box((.342,-.118,1.21),(.063,.088,.366),a.dark)
        h.box((0,-.478,2.396),(1.782,1.22,.136),a.steel)
        for dx in (-.623,.623):
            h.beam((dx,-.082,1.962),(dx,-.861,2.384),.041,.046,a.dark)
    # Long joints on the waterproof surfacing and flashing at return corners.
    for y in (-113.5,-12.92):
        for i in range(10):g.box((1.12+i*5.736,y,.009),(.029,22.731,.014),a.scoria)
    for i in range(14):
        g.box((12.25,-27.42-5.128*i,.009),(22.836,.029,.014),a.scoria)


def _housing_roof(b,a,z,variation):
    """Lightweight open parapet frames and the inset central lift room."""
    g=b.local((0,0,z+.367))
    def frame(edge):
        f,d=_outward(g,*edge)
        f.box((d*.5,.286,1.755),(d+.603,.886,.193),a.sill)
        f.box((d*.5,.286,1.601),(d+.531,.72,.125),a.cream)
        n=max(1,round(d/5.33))
        for i in range(n):
            f.box((i*d/n+.312,.241,.924),(.36,.441,1.714),a.cream)
        for i in range(round(d/.417)):
            x=(i+.5)*d/max(1,round(d/.417))
            f.box((x,.278,1.867),(.112,1.257,.083),a.coping)
    frame(((.118,11.316),(.118,0)))
    frame(((.118,0),(10.317,0)))
    frame(((17.142,0),(34.021,0)))
    frame(((34.021,0),(34.021,11.388)))
    # Broad central return splits at the head of the service shaft.
    for edge in [((6.437,11.833),(6.437,21.51)),((30.73,15.21),(30.73,23.104))]:
        frame(edge)
    # Recessed platforms continue around the aft bay.
    for x,y,w,d in ((3.615,10.407,5.641,1.454),(28.051,8.243,9.854,1.986),
                     (9.286,19.6,4.613,5.836),(27.983,19.6,4.051,5.736)):
        g.box((x,y,.14),(w,d,.279),a.scoria)
        for i in range(round(w/.54)):
            g.box((x-w*.5+.28+i*.54,y,.333),(.194,d-.156,.117),a.satin)
    g.box((18.21,17.886,2.072),(8.716,9.147,4.103),a.scoria)
    g.box((18.21,17.886,4.161),(9.344,9.814,.229),a.sill)
    g.box((18.21,17.886,4.298),(8.855,9.303,.075),a.mortar)
    # Aft enclosure and a bank of louvres.
    g.box((18.21,23.538,1.382),(11.538,4.366,2.741),a.brown)
    g.box((18.21,23.538,2.786),(11.911,4.538,.21),a.slate)
    for i in range(5):
        g.box((17.36,25.789,1.128+.171*i),(7.771,.167,.077),a.satin)
    for side in (-1,1):
        f=g.local((18.21+4.384*side,16.031,0),side*pi/2)
        _plaque(f,0,-.108,1.103,1.267,2.117,a.char,.128)
        _front(f,0,-.116,1.107,1.082,1.953,a.steel)
        f.box((.39,-.152,1.162),(.06,.069,.272),a.dark)
    g.box((18.21,12.924,1.274),(6.658,3.118,2.424),a.cream)
    g.box((18.21,12.924,2.511),(6.936,3.567,.242),a.slate)
    for x in (16.71,19.73):
        _plaque(g,x,11.284,1.371,1.638,1.501,a.sill,.203)
        _front(g,x,11.268,1.377,1.496,1.291,a.grey,.387)
        g.box((x,11.256,1.381),(.057,.046,1.302),a.ivory)
    for xx in (14.512,21.659):
        g.cyl((xx,13.124,.068),(xx,13.124,4.537),.067,a.steel,7)
    roof=g.local((0,0,4.334))
    for k in range(2):
        _hood(roof,a,15.848+k*4.691,20.378,1.156,1.459,.745)
    g.box((18.271,30.834,.184),(13.973,5.481,.348),a.brown)
    # Apartment blocks show a mix of ductwork and roof hatches.
    _roofplant(g.local((0,0,.351)),a,17.876,30.81,5.848,3.56,1.313)
    for i in range(3):
        x=21.957+i*.788
        g.box((x,30.617,.619),(.695,3.39,.571),a.mortar)
        for j in range(6):
            g.box((x,29.266+j*.537,.93),(.641,.177,.076),a.satin)
    for xx,yy in ((9.416,13.712),(26.764,13.146),(4.797,6.071),(29.452,6.661),
                  (8.198,26.633),(27.923,27.948),(22.366,5.174)):
        _hood(g,a,xx,yy,.84+variation*.157,.889,1.013+variation*.174)
    _services(g,a,[(4.815,5.953),(9.613,5.953),(9.613,13.71),(13.917,13.71)],.112,.295)
    _services(g,a,[(28.811,6.005),(26.764,6.005),(26.764,13.146),(22.567,13.146)],.121,.336)
    _services(g,a,[(27.923,27.924),(19.438,27.924),(19.438,25.44)],.108,.298)
    # Plastered upstand and dark insulated edge inside the parapet.
    for i,(p,q) in enumerate(_edges(_HOUSE_PLATE)):
        f,width=_outward(g,p,q)
        f.box((width*.5,.285,.136),(width,.237,.263),a.scoria)
        if i not in (0,1,2,3,4,5,13):
            f.box((width*.5,.081,.581),(width+.123,.319,.047),a.steel)
        if width>10 and i%2==0:
            f.cyl((width*.281,-.31,-.021),(width*.281,-.31,1.832),.034,a.satin,6)
            f.cyl((width*.281,-.31,1.505),(width*.281,.187,1.505),.029,a.satin,6)
    if variation!=2:
        for xx in (9.41,26.411):
            for i in range(4):
                x=xx+(i-1.5)*.386
                g.box((x,32.19,.137),(.338,3.157,.265),a.scoria)
                g.beam((x,30.663,.821),(x,33.63,.32),.326,.074,a.mirror)
                g.box((x,30.68,.514),(.084,.106,.717),a.ivory)


def _terrace_garden(e,a):
    """U-Center, low-level garden roof with a diagonal planted courtyard."""
    s=a.s
    g=e.local((0,0,28.24))
    roof=s.mat('成府 · 屋顶地砖','#928d82',.764,kind='yard')
    meadow=s.mat('成府 · 屋顶草坪','#506030',.92,kind='grass')
    g.box((42.032,-63.,.04),(33.876,73.627,.093),roof)
    g.prism([(31.629,-31.651),(43.072,-31.651),(52.841,-75.983),
             (51.271,-91.287),(40.338,-91.254),(31.629,-44.427)],.079,.209,meadow)
    for i in range(2):
        x=31.668+11.208*i
        g.beam((x,-32.129,.176),(x+9.023,-91.203,.176),.981,.148,a.coping)
    # Alternating long and short tree banks along the east parapet.
    for j,y in enumerate((-34.827,-46.571,-59.062,-72.374,-86.342)):
        x=54.426 if j%2==0 else 55.871
        f=g.local((x,y,0),pi/2)
        f.box((0,0,.32),(9.133,3.489,.484),a.dark)
        f.box((0,0,.57),(9.241,3.563,.1),a.coping)
        f.box((0,0,.637),(8.749,3.001,.096),meadow)
        for t in range(17):
            v=1.18 if t%2==0 else -1.17
            k=a.rng.uniform(.458,.873)
            s.tree(f.xyz(((t-8)*.479,v,.664)),k,'bush')
        for d in (-1,1):
            s.tree(f.xyz((d*2.176,.062,.676)),a.rng.uniform(3.6,5.87))
        for u in (-2.47,2.47):
            for k in range(5):
                f.box((u,1.921+.117*k,.605),(3.787,.091,.073),a.wood)
            for sign in (-1,1):
                f.box((u+sign*1.47,2.147,.337),(.152,.644,.51),a.dark)
    for x in (30.173,31.271):
        g.beam((x,-31.429,.187),(x+10.021,-91.774,.187),.046,.014,a.satin)
    # Long shallow reflecting run and dark tiled rim.
    wet=s.mat('成府 · 平静水面','#253f43',.081,.622,kind='lacquer')
    g.prism([(31.003,-57.816),(34.408,-61.383),(38.84,-86.319),(35.317,-86.319)],.081,.329,a.scoria)
    g.prism([(31.34,-58.72),(34.245,-61.733),(38.479,-86.10),(35.593,-86.10)],.324,.352,wet)
    # Deck, small pergola and benches at the north end.
    g.box((42.896,-32.29,.243),(12.715,6.671,.37),a.scoria)
    for i in range(40):
        g.box((42.896,-35.48+i*.166,.446),(12.673,.14,.037),a.wood)
    for x in (37.617,42.982,48.354):
        for y in (-34.731,-29.417):
            g.box((x,y,1.831),(.182,.196,3.019),a.bronze)
            g.box((x,y,3.382),(.771,.624,.16),a.satin)
        g.box((x,-32.07,3.452),(.263,6.934,.21),a.wood)
    for j in range(17):
        g.box((42.939,-35.274+j*.414,3.628),(12.657,.117,.281),a.wood)
    for x in (39.673,45.924):
        _cafeset(g.local((x,-30.237,.279)),a,0,True)
    for j in range(6):
        x=32.985+j*3.983
        g.box((x,-95.728,.285),(3.462,3.158,.44),a.dark)
        for k in range(3):
            g.box((x-.992+k*.996,-95.728,.54),(.946,2.985,.081),a.mirror,tint=.226)
    for y in (-39.685,-52.846,-68.332,-82.357):
        g.box((28.31,y,.917),(.079,.142,1.664),a.bronze)
        g.box((28.31,y,1.813),(.365,.329,.328),a.silk)
    # Guardrail along the public edge of the roof.
    g.box((58.817,-63,.538),(.299,74.146,1.074),a.ivory)
    for j in range(28):
        g.box((58.607,-27.549-j*2.616,1.287),(.057,.057,.816),a.satin)
    g.cyl((58.605,-27.569,1.668),(58.605,-98.229,1.668),.041,a.satin,8)


def _uc_tower(s, a):
    b = _uc(s,'U-CENTER 办公塔楼')
    _block(s,b,_U_BASE,1.29)
    s.skip(33457828)
    s.skip(868296025)
    b.prism(_U_OFFICE,14.8,54.58,a.eclipse)
    for i,(p,q) in enumerate(_edges(_U_OFFICE)):
        if i==7:
            continue
        nx = [7,3,4,9,4,3,6,0,14][i]
        recess = {0:(3,),3:(2,6),6:(3,),8:(2,11)}.get(i,())
        tag = {6:'right',8:'left'}.get(i)
        _office_wall(b,a,p,q,nx,recess,tag)
    _uc_ad(_uc(s,'西北角灯箱与时钟'),a)
    r = _uc(s,'顶层花架与设备')
    membrane=s.mat('成府 · 屋面防水','#928f87',.756,kind='roof')
    r.prism(_U_OFFICE,54.56,54.70,membrane)
    _top_deck(r,a)
    for x,y,w,d,h in [(14,-19,14,11,3.6),(14,-104,13,13,3.5),(12,-59,9,27,2.75),
                      (40,-12,18,4,2.36),(43,-114,18,6,2.59)]:
        r.box((x,y,54.70+h*.5),(w,d,h),a.scoria)
        r.box((x,y,54.74+h),(w+.32,d+.32,.15),a.steel)
        for j in range(3):
            r.box((x,y+d/2+.05,55.6+j*.31),(w*.78,.23,.13),a.dark)
    for x,y in [(6,-34),(6,-42),(17,-81),(17,-88),(34,-21),(44,-21),
                (53,-21),(32,-105),(42,-105),(52,-105)]:
        _roofplant(r.local((0,0,54.69)),a,x,y,4.7,3.,1.71)
    for x,y in [(17,-17),(16,-103)]:
        r.cyl((x,y,57.9),(x,y,63.2),.108,a.satin,10,.074)
        for j in range(3):
            r.box((x+.57*cos(j*2*pi/3),y+.57*sin(j*2*pi/3),61.92),(.36,.17,1.77),a.white,j*2*pi/3)
        r.cyl((x,y,63.2),(x,y,63.58),.098,a.redled,10)
    for j in range(9):
        r.box((-.59,-33.3-8.44*j,56.22),(.59,.58,3.35),a.scoria)
    for z in (54.87,57.86):
        r.box((-.59,-67.1,z),(.68,68.08,.68),a.scoria)
    for i in (0,1,6,7):
        for j in range(22):
            r.box((-.6,-33.63-8.44*i-.365*j,56.48),(.16,.097,2.91),a.satin)


def _upper_atrium(f,a,w):
    """North entrance mezzanine. Steps, rails and pendants behind clear glass."""
    height=6.76
    f.box((w*.5,-.102,height*.5),(w,.211,height),a.scoria)
    for i in range(10):
        f.box(((i+.5)*w/10,-.228,height*.5),(.068,.056,height),a.wood)
    for i in range(8):
        x=w*i/7
        f.box((x,-1.154,height*.5),(.095,.191,height),a.dark)
        if i<7:
            _front(f,x+w/14,-1.109,height*.5,w/7-.055,height,a.clear)
        if i in (0,7):
            f.box((x,-.662,height*.5),(.213,1.171,height),a.char)
    for z in (.016,2.214,4.76,height):
        f.box((w*.5,-1.18,z),(w,.132,.068),a.jet)
    for z in (.035,height):
        f.box((w*.5,-.627,z),(w+.173,1.327,.138),a.dark)
        f.box((w*.5,-1.282,z),(w+.254,.168,.079),a.bronze)
    # Connecting stair rises to the western side of the lobby.
    def stair(t):return (1.281+6.641*t,.214+3.841*t)
    for t,depth in ((0.,1.261),(1.,w-7.928)):
        x,z=stair(t)
        x=x+depth*(t-.5)
        f.box((x,-.673,z-.153),(depth,.741,.308),a.satin)
        f.box((x,-.976,z+.95),(depth,.055,.061),a.bronze)
        _front(f,x,-.969,z+.466,depth,.921,a.clear)
        f.box((x,-.976,z+.031),(depth,.087,.063),a.satin)
    for j in range(22):
        x,z=stair((j+.5)/22)
        f.box((x,-.626,z-.096),(.31,.636,.215),a.dark)
        f.box((x-.118,-.626,z+.021),(.087,.627,.019),a.steel)
    for y in (-.292,-.955):
        for z,height,mat in ((-.23,.451,a.satin),(-.28,.051,a.silk),(0.,.137,a.bronze),(.96,.078,a.jet)):
            x1,z1=stair(0)
            x2,z2=stair(1)
            f.beam((x1-.023,y,z1+z),(x2+.032,y,z2+z),.073,height,mat)
        f.face([(x1,y,z1),(x2,y,z2),(x2,y,z2+.941),(x1,y,z1+.941)],a.clear)
        for t in (0.,.243,.51,.779,1.):
            x,z=stair(t)
            f.box((x,y,z+.45),(.037,.045,.953),a.satin)
    for i in range(4):
        x=1.38+1.546*i
        z=3.117+i*.529
        f.cyl((x,-.541,z+.25),(x,-.541,6.733),.018,a.jet,5)
        f.cyl((x,-.541,z),(x,-.541,z+.337),.237,a.silk,12,.167)
        f.cyl((x,-.541,z+.337),(x,-.541,z+.471),.046,a.gold,7)
        if i%2==0:
            a.s.light('商场 · 入口吊灯',f.xyz((x,-.676,z-.217)),'#ffd3a1',63,.279)
    _plaque(f,9.532,-.344,2.404,2.135,2.361,a.bronze,.117)
    _front(f,9.532,-.353,2.454,2.026,2.131,a.scoria)
    f.text('2F',(9.532,-.408,2.668),.814,a.silk,width=1.16,depth=.051)
    for j in range(3):
        _front(f,9.532,-.361,1.741+j*.124,1.172,.028,a.silk)


def _uc_lobby(f,a,w):
    # Two-storey glazed centre, revolving doors and lit directory.
    for x in (.11,w-.11):
        f.box((x,1.54,2.43),(.22,3.26,4.86),a.char)
    f.box((w*.5,1.42,4.52),(w,3.47,.28),a.ivory)
    f.box((w*.5,2.74,2.13),(w-.14,.12,4.26),a.sand)
    for i in range(6):
        x=(i+.5)*w/6
        _plaque(f,x,2.45,1.96,1.42,2.83,a.poster if i%2 else a.wood,.29)
        bcolors=(a.red,a.jet,a.orange,a.gold,a.coral,a.teal)
        for j in range(5):
            _front(f,x,2.44,1.13+j*.38,1.04,.197,bcolors[(i+j)%6])
        f.box((x,1.51,4.32),(.122,2.44,.096),a.whiteled)
    _plaque(f,w*.5,-.79,4.81,w+.1,1.06,a.char,1.21)
    for x in (.125,w-.125):
        f.box((x,-.3,2.39),(.26,.92,4.61),a.dark)
    _wdk(f,w*.32,-.863,4.77,.70,a.whiteled)
    f.text('购物中心',(w*.62,-.881,4.76),.568,a.whiteled,width=2.56,depth=.08)
    _grid(f.local((.22,.047,.21)),a,w-.44,4.16,8,1,a.clear,a.dark,.074)
    for x in (w*.28,w*.72):
        f.cyl((x,-.18,3.06),(x,-.18,3.34),1.28,a.dark,24)
        f.cyl((x,-.18,.19),(x,-.18,3.09),.099,a.satin,12)
        for j in range(4):
            g=f.local((x,-.18,0),j*pi/2+.53)
            _front(g,.57,0,1.65,1.15,2.83,a.clear)
            g.box((1.15,0,1.62),(.052,.079,2.89),a.satin)
            g.box((.57,-.034,1.08),(1.15,.06,.07),a.satin)
    _upper_atrium(f.local((.08,0,5.32)),a,w-.16)
    f.box((w*.5,-.3,13.62),(w+.21,.88,.29),a.dark)


def _uc_podium(s,a):
    b = _uc(s,'北门 · 首层店铺')
    b.prism(_U_BASE,-.001,.2,a.slate)
    inset=[(2.84,-123.2),(56.24,-123.2),(56.24,-2.8),(9.07,-2.8),(2.84,-9.18)]
    b.prism(inset,-.035,5.04,a.sand)
    b.prism(_U_BASE,4.94,15.22,a.dark)
    # Street corner on Chengfu Rd. Facade X is reversed, from east to west.
    f=b.local((59,0,0),pi)
    _row(f,a,19.26,[(8.3,'wagas',8),(10.96,'PARIS BAGUETTE',0,'巴黎贝甜')],5.05)
    _upper_window(f.local((0,0,5.08)),a,19.27,6.67,12,3,1)
    f.box((9.6,-.34,11.92),(19.55,.74,.44),a.satin)
    f.box((9.6,-.39,1.84),(.24,.27,3.26),a.satin)
    # Glass elevator shaft projects beyond the structural grid.
    f.box((23.53,-.72,12.13),(8.46,1.51,24.26),a.dark)
    _grid(f.local((19.54,-1.52,.36)),a,7.92,23.63,4,6,a.eclipse,a.dark,.116,True)
    for x in (21.63,25.55):
        for z in (8.2,18.2,21.2):
            _front(f,x,-1.59,z,1.27,2.03,a.grey,.45)
            for sgn in (-1,1):
                f.box((x+.656*sgn,-1.627,z),(.051,.064,2.141),a.satin)
            f.box((x,-1.621,z+.97),(1.386,.088,.071),a.satin)
            f.box((x,-1.622,z-.921),(1.304,.086,.164),a.cool)
    for x in (20.132,22.823,24.357,27.104):
        f.box((x,-1.582,12.137),(.048,.067,21.013),a.dark)
    # A stainless surround and louvers at the base of the elevator.
    for j in range(2):
        x=21.706+j*3.707
        _plaque(f,x,-1.693,1.774,2.562,3.166,a.dark,.262)
        for side in (-1,1):
            _front(f,x+side*.533,-1.702,1.73,1.041,2.78,a.satin)
        f.box((x,-1.756,3.053),(2.21,.087,.166),a.jet)
        _front(f,x,-1.809,3.041,.32,.052,a.redled)
        for k in range(2):
            f.box((x,-1.827,1.098+k*.15),(1.571,.032,.066),a.silk)
    _uc_lobby(f.local((27.76,0,0)),a,11.37)
    _row(f.local((39.13,0,0)),a,11.87,[(11.87,'',8)],5.05)
    _upper_window(f.local((39.23,0,5.03)),a,11.69,6.91,7,3,2)
    for z in (5.06,9.19):
        f.box((45.07,-.49,z),(11.83,1.07,1.16),a.char)
        for j in range(33):
            f.box((39.45+j*.35,-1.04,z),(.091,.21,.998),a.bronze)
    f.text('LELECHA 乐乐茶',(45.11,-1.24,5.1),.58,a.whiteled,width=7.21,depth=.217)
    f.text('TEA',(45.11,-1.24,9.19),.6,a.whiteled,width=1.51,depth=.217)
    c, w = _outward(b,(8,0),(0,-8))
    _shop(c,a,'星巴克咖啡',w,0,5.1,'STARBUCKS COFFEE')
    _upper_window(c.local((.02,0,5.11)),a,w-.04,5.03,7,2,0)
    _plaque(c,w/2,-.42,11.62,w+.34,3.06,a.soffit,.61)
    for z in (10.149,10.887,12.387,13.119):
        c.box((w/2,-.448,z),(w+.36,.066,.029),a.satin)
    for x in (.167,w-.167):
        c.box((x,-.942,8.107),(.255,.247,5.93),a.steel)
    c.text('海 淀',(w/2,-.58,11.62),.86,a.dark,width=3.81,depth=.164)
    c.cyl((w-1.28,-.754,7.95),(w-1.28,-1.273,7.95),1.25,a.green,32)
    c.torus((w-1.28,-1.298,7.95),(0,-1,0),1.08,.07,a.whiteled,24,6)
    c.text('S',(w-1.28,-1.395,7.94),1.32,a.whiteled,width=1.12,depth=.125)
    d = _uc(s,'西楼 · 首层店铺和写字楼入口')
    west = d.local((0,-8,0),-pi/2)
    _row(west,a,118,[(9,'STARBUCKS',0),(7,'A',3),(11,'7-ELEVEN',6),
                       (9,'煮叶',13,'TEASURE'),(11,'中国银行',2),(15,'优盛大厦',0,'U-CENTER'),
                       (12,'万圣书园',3),(11,'招商银行',2),(8,'B',3),(12,'M Stand',0),
                       (13,'态度生活',5)],5.05)
    for k in range(12):
        x=.3+(k+.5)*9.78
        _plaque(west,x,-.12,8.69,9.73,7.49,a.scoria,.24)
        if k in (0,2,3,9):
            _upper_window(west.local((x-4.57,0,5.34)),a,9.14,5.26,6,2,k)
        elif k not in (1,8):
            _grid(west.local((x-4.57,-.14,5.34)),a,9.14,5.26,6,2,a.grey)
        else:
            _plaque(west,x,-.41,8.82,9.72,7.3,a.orange,.44)
            west.text('A' if k==1 else 'B',(x+2.38,-.58,10.46),2.54,a.silk,width=2.33,depth=.173)
    for q, length in ((f,51),(west,118),(c,w)):
        for j in range(5):
            q.box((length/2,-.504,12.62+j*.55),(length+.51,1.27,.417),a.dark)
    # Eastern atrium roof carrying the sixth-floor garden.
    e = _uc(s,'东侧购物中心与屋顶花园')
    e.box((42,-63,21.65),(34,74,13.04),a.white)
    e.box((42,-63,28.18),(33.93,73.92,.12),a.slate)
    _terrace_garden(e,a)
    east = e.local((59,-126,0),pi/2)
    _row(east,a,126,[(12,'停车缴费',5),(15,'麦当劳',0),(12,'B1 停车场',4),
                       (11,'潮玩集市',9),(14,'牛角村',8),
                       (10,'扶梯入口',3),(13,'6F 屋顶花园',0),(11,'MANNER COFFEE',0),
                       (10,'兰熊鲜奶',5),(10,'U-CENTER',3),(8,'wagas',8)],5.05,False)
    for x in (0,100):
        _grid(east.local((x,-.17,5.06)),a,26,6.57,16,3,a.grey,a.dark)
        for i in range(5):
            east.box((x+13,-.39,12.1+i*.664),(26,.86,.485),a.dark)
    _plaque(east,63,-.09,16.54,74,22.99,a.white,.27)
    for x in (32,58):
        _grid(east.local((x,-.21,5.16)),a,22.,6.42,13,3,a.grey,a.satin)
    # Cladding joints and trim follow the eastern return seen from Wangzhuang.
    for j in range(36):
        xx=26.23+j*2.091
        _front(east,xx,-.109,16.788,.026,22.64,a.steel)
    for k in range(16):
        _front(east,63,-.117,5.342+1.471*k,73.94,.026,a.steel)
    for x, label, w, z, c,back in ((54,'U  SPACE    城市艺术空间',31,24,a.silk,a.coral),
                                   (84.62,'给你一方天地',14.68,14,a.red,a.poster),
                                   (45,'fudi   精选超市',14,8.1,a.silk,a.green),
                                   (95.84,'6F',4.691,13.056,a.jet,a.silk),
                                   (37,'咖啡  ·  甜点',13,17.42,a.silk,a.door)):
        _plaque(east,x,-.503,z,w+.3,4.93,a.steel,.53)
        _plaque(east,x,-.563,z,w,4.65,back,.141)
        east.text(label,(x,-.694,z+.106),min(2.66,w*.81/max(len(label),1)),c,width=w*.83,depth=.121)
        for sign in (-1,1):
            east.box((x+sign*w*.498,-.609,z),(.068,.231,4.691),a.dark)
            east.box((x,-.613,z+sign*2.313),(w,.147,.093),a.steel)
        for j in range(3):
            u=x+w*(j-1)*.392
            east.beam((u,-.191,z+2.606),(u,-1.288,z+2.791),.046,.043,a.satin)
            east.box((u,-1.262,z+2.708),(.668,.193,.157),a.dark)
            _front(east,u,-1.159,z+2.678,.61,.09,a.silk)
    _grid(east.local((61.18,-.34,11.698)),a,6.17,6.581,4,3,a.grey,a.char,.09)
    # Lift lobby, free-standing directory and raised wayfinding letters.
    at=80.69
    east.box((at,-.623,5.308),(12.687,1.685,1.208),a.char)
    east.text('观光电梯直达六层',(at,-1.614,5.387),.506,a.silk,width=6.542,depth=.151)
    for side in (-1,1):
        east.box((at+side*5.611,-.774,2.623),(.279,1.587,4.935),a.satin)
    east.box((at,-1.087,4.651),(11.64,.261,.067),a.silk)
    _plaque(east,86.335,-1.611,2.583,2.312,4.601,a.satin,.537)
    east.text('6F',(86.318,-1.739,4.229),.676,a.silk,width=1.179,depth=.121)
    for row in range(4):
        for col in range(3):
            xx=85.618+col*.712
            z=.812+row*.817
            _front(east,xx,-1.63,z,.673,.779,a.boxes[(row*2+col)%9])
            east.cyl((xx,-1.628,z),(xx,-1.649,z),.148,a.silk,8)
    for i,mat in enumerate((a.coral,a.yellow,a.teal,a.char,a.orange)):
        xx=90.21+2.144*i
        _plaque(east,xx,-.516,8.429,2.054,3.713,mat,.566)
        _front(east,xx,-.535,7.708,1.988,.951,a.poster)
        east.cyl((xx,-.537,9.047),(xx,-.567,9.047),.557,a.silk,16)
    # Rain canopy in front of the café terrace.
    east.box((103.621,-.67,4.876),(28.84,1.701,.213),a.satin)
    for k in range(6):
        x=90.281+k*4.861
        east.beam((x,-1.429,4.941),(x,-.251,5.976),.064,.076,a.dark)
    rear = e.local((0,-126,0))
    _row(rear,a,59,[(12,'货运入口',5),(14,'U-CENTER',3),(11,'西门',0),
                    (9,'便利店',6),(13,'员工入口',8)],5.05,False)
    _grid(rear.local((.24,0,5.28)),a,58.54,5.57,33,2,a.eclipse,a.dark)
    for j in range(7):
        rear.box((29.5,-.19,11.06+j*.61),(59.1,.72,.433),a.dark)


def _ribbon(b,a):
    """The north forecourt's walk-through swept steel lattice."""
    outline = []
    n,m = 24,8
    for i in range(n+1):
        u = i/n
        x = 15.96*u-7.98
        z = .28+5.13*sin(u*pi)**1.27*(.17+1.51*u**1.8)
        width = 2.39*(1-.32*sin(u*pi*1.3))
        ring = []
        for j in range(m+1):
            v = 2*j/m-1
            ring.append((x+.46*v*v-.48*v*sin(u*pi),width*v+1.02*cos(u*pi),
                         z+(1-v*v)*(.43+1.68*sin(u*pi))))
        outline.append(ring)
    for i, row in enumerate(outline):
        for j, p in enumerate(row):
            if i:
                rail = a.ice if j in (0,m,4) else a.satin
                b.cyl(outline[i-1][j],p,.066 if j in (0,m) else .041,rail,6)
            if j:
                b.cyl(row[j-1],p,.038,a.satin,6)
                if i:
                    if (i+j)%2:
                        b.cyl(outline[i-1][j-1],p,.035,a.satin,6)
                    else:
                        b.cyl(outline[i-1][j],row[j-1],.034,a.satin,6)
    for i in (0,n):
        b.box((outline[i][m//2][0],outline[i][m//2][1],.168),(.91,5,.252),a.polished)


def _plaza_luminaire(q,a,x,y,h):
    q.box((x,y,.246),(.346,.283,.162),a.satin)
    q.box((x,y,h*.5+.132),(.139,.177,h-.12),a.char)
    g=q.local((x,y,h),-.71)
    g.box((.211,0,-.029),(.608,.251,.192),a.char)
    g.box((.279,0,-.137),(.417,.191,.043),a.whiteled)
    g.box((0,0,-.599),(.04,.211,.973),a.silk)
    if y>-49.:
        a.s.light('优盛 · 休憩花台',g.xyz((.334,0,-.237)),'#ffe4b2',85,.176,'SPOT',
                  target=g.xyz((.634,.088,-h+.141)),cone=1.521)


def _treebench(q,a,x,y,length=3.889):
    """Planter and timber seat on the shopping centre's fountain alignment."""
    g=q.local((x,y,0),pi/2)
    g.box((0,0,.326),(length,2.184,.338),a.polished)
    g.box((0,0,.489),(length+.063,2.242,.102),a.coping)
    g.box((0,0,.541),(length-.437,1.816,.034),a.door)
    for i in range(5):
        g.box((.13,-1.471+.141*i,.551),(length+.741,.127,.121),a.door)
    for u in (-1,1):
        g.box((u*(length*.5-.19),-.977,.365),(.157,.968,.411),a.dark)
    # Low clipped shrub row with a single-stem upright specimen.
    a.s.tree(g.xyz((.122,.193,.557)),5.08 if y>0 else 5.83)
    for i in range(6):
        for d in (-1,1):
            a.s.tree(g.xyz(((i-2.5)*.51,.069+d*.531,.559)),.438+.041*(i%3),'bush')


def _clock_square(s,a):
    """Flush 17 m turning platform parked at the fountain phase.

    East court is orthogonal to the U-Center's local axes. Widths and
    bench heights are estimated from photographs of the 2016 built scheme.
    """
    b=_uc(s,'优盛广场 · 水景转盘与木座台')
    graphite=s.mat('成府 · 广场浅炭花岗岩','#817d7b',.692,kind='stone')
    grey=s.mat('成府 · 广场中灰铺地','#aaa79e',.696,kind='cast')
    pale=s.mat('成府 · 广场石英白线带','#d5d3c8',.673,kind='stone')
    dark=s.mat('成府 · 防腐木座席','#704633',.674,kind='wood')
    # Parallel inlaid bands. The higher circular edging is flush to within
    # a few millimetres of the deck but casts a real joint shadow.
    for j in range(15):
        x=60.33+1.367*j
        top=20.836-max(0,x-73.575)*1.194
        bottom=-64.377
        width=.424 if j!=10 else .613
        b.box((x,(top+bottom)*.5,.169),(width,top-bottom,.011),pale)
        length=top-bottom
        for k in range(13):
            d=length/13
            if (k+j)%5==0:
                b.box((x+.703,bottom+(k+.5)*d,.17),(.907,d-.027,.011),graphite)
    for j in range(43):
        b.box((69.974,-64.049+1.896*j,.175),(18.801,.013,.004),a.scoria)
    disk=b.local((69.8,.522,0))
    disk.cyl((0,0,.169),(0,0,.184),8.5,graphite,112)
    disk.torus((0,0,.184),(0,0,1),8.492,.047,a.char,112,5)
    disk.torus((0,0,.192),(0,0,1),8.366,.026,a.satin,112,5)
    for i in range(-5,6):
        x=i*1.423-.221
        extent=sqrt(8.351**2-(abs(x)+.212)**2)
        disk.box((x,0,.187),(.415,2*extent,.009),pale)
    for j in range(-5,6):
        y=j*1.446
        extent=sqrt(8.295**2-y*y)
        disk.box((0,y,.192),(2*extent,.014,.003),a.scoria)
    # Two rings meet the jets at their parked position.
    for j in range(20):
        t=j*pi/10
        x,y=8.278*cos(t),8.278*sin(t)
        disk.cyl((x,y,.19),(x,y,.204),.032,a.oxide,7)
    for y in (.63,-14.774,-30.336,-45.322):
        _treebench(b,a,64.148,y)
    # Timber edge platforms, hardscape, stepped stone benches and seat walls.
    for tier in range(3):
        x=73.577+tier*1.813
        z=.318+.218*tier
        for j in range(10):
            y=-11.183-5.217*j
            stone=(j+2*tier)%5==0
            x0=x+.134*(j%3)
            b.box((x0,y,(.163+z)*.5),(2.15,5.206,z-.163),a.slate if stone else a.door)
            if stone:
                b.box((x0,y,z+.035),(2.169,5.194,.068),a.coping)
            else:
                for k in range(12):
                    b.box((x0-.956+k*.177,y,z+.046),(.163,5.184,.088),
                          a.door if k%4 else dark)
            b.box((x0-1.089,y,z-.084),(.019,5.198,.055),a.char)
    # Narrow rear boundary of the former bicycle enclosure and its grey cap.
    b.box((79.046,-34.482,1.516),(.369,55.815,2.721),a.dark)
    b.box((79.061,-34.482,2.891),(.774,56.156,.136),a.white)
    wall=b.local((78.779,-6.768,0),-pi/2)
    for j in range(24):
        wall.box((j*2.347,-.116,1.679),(.035,.124,2.172),a.scoria)
    for j,word in enumerate(('MUSIC','TIME','U-CENTER','BOOKS','WDK')):
        x=6.088+10.822*j
        _plaque(wall,x,-.036,2.127,3.54,.547,a.char,.128)
        wall.text(word,(x,-.074,2.142),.303,a.ivory,width=min(3.017,len(word)*.327),depth=.041)
        for k in range(12):
            h=.075+.41*(.5+.5*sin(k*.944+j))**2
            wall.box((x-1.143+k*.221,-.009,1.647),(.143,.213,h),a.satin if k%2 else a.coping)
    # Eight stepped tree seats. Their staggered edges leave the fountain open.
    for j,y in enumerate((-11.171,-24.431,-29.564,-34.814,-40.031,-45.221,-50.431,-55.661)):
        x=75.461 if j%2==0 else 77.188
        z=.728 if j%2==0 else .898
        q=b.local((x,y,z),pi/2)
        q.box((0,0,-.043),(3.735,1.271,.279),a.scoria)
        q.box((0,0,.127),(3.872,1.319,.193),a.coping)
        q.box((0,0,.232),(2.947,1.147,.038),a.door)
        h0=0.
        for k in range(9):
            h=a.rng.uniform(.31,.582)
            if k%2==0:
                s.tree(q.xyz(((k-4)*.288,-.331,.245)),h,'bush')
            h0+=h/9
        s.tree(q.xyz((.169,.007,.245)),a.rng.uniform(6.519,9.117))
        for sign in (-1,1):
            q.beam((sign*1.038,.019,.296),(.14,.02,1.59+h0),.068,.068,a.wood)
        q.cyl((.169,.019,1.687),(.169,.019,1.764),.193,a.satin,8)
    for x,y,z in [(64.665,4.782,4.811),(65.318,13.815,5.052),(74.53,12.614,5.041),
                  (73.08,-11.466,4.77),(73.181,-26.44,4.818),(73.33,-39.25,4.911),
                  (73.216,-56.610,4.837)]:
        _plaza_luminaire(b,a,x,y,z)
    for j,y in enumerate((-8.326,-24.126,-39.037)):
        board=b.local((64.251,y,0),-.093 if j%2 else .171)
        board.box((0,0,.281),(1.786,.709,.226),a.polished)
        board.box((0,0,1.92),(1.638,.209,3.151),a.char)
        for k in (0,1):
            f=board.local((0,0,0),k*pi)
            _front(f,0,-.109,1.927,1.495,2.937,a.prussian if j!=1 else a.coral)
            _wdk(f,0,-.183,2.974,.419,a.silk)
            f.text(('优盛广场','屋顶花园','咖啡街')[j],(0,-.158,2.283),.246,a.ivory,width=1.147,depth=.044)
            f.text(('1F','6F','1F')[j],(0,-.152,1.626),.507,a.whiteled,width=.813,depth=.038)
            for k in range(4):
                _front(f,0,-.121,.714+.097*k,.966-k*.057,.039,a.silk)


def _square_paving(s,a):
    """Large north and west slabs, tactile edges, drains and stone bollards."""
    b=_uc(s,'北广场 · 地砖与石墩')
    # Narrow drainage runs stop short of the stone sign and seating.
    for x,y,d,angle in [(-9.97,-13.761,43.616,-pi/2),(2.693,14.439,53.242,0),
                        (11.98,5.976,44.972,0),(-12.938,-43.961,27.174,pi/2)]:
        q=b.local((x,y,0),angle)
        q.box((d*.5,0,.179),(d,.143,.016),a.dark)
        for i in (-1,1):
            q.box((d*.5,.073*i,.187),(d,.024,.016),a.satin)
        n=max(1,round(d/.207))
        for j in range(n):
            q.box(((j+.5)*d/n,0,.189),(.046,.13,.017),a.steel)
    for j in range(34):
        x=1.362+j*1.647
        bottom=-6.882 if x<8 else .107
        b.box((x,(bottom+21.)*.5,.167),(.013,21.-bottom,.003),a.scoria)
    for j in range(15):
        b.box((27.599,1.017+1.374*j,.167),(62.567,.014,.003),a.scoria)
    for j in range(42):
        b.box((-8.93,-10.433-j*1.126,.167),(16.592,.015,.003),a.scoria)
    for j in range(14):
        b.box((-16.872+j*1.189,-32.871,.167),(.017,51.439,.003),a.scoria)
    # A removable set of stainless posts frames the opening by PAGEONE.
    for x,y in [(-16.224,7.943),(-13.912,8.489),(-11.583,9.016),(-9.241,9.523),
                (-6.89,10.089),(-4.537,10.575)]:
        b.cyl((x,y,.169),(x,y,.279),.172,a.scoria,10)
        b.cyl((x,y,.246),(x,y,.924),.092,a.satin,12)
        for z in (.732,.813):
            b.cyl((x,y,z),(x,y,z+.041),.102,a.yellow,10)
        b.cyl((x,y,.92),(x,y,.938),.105,a.steel,10)
    # Rounded low granite bollards along the forecourt.
    for x in (11.857,14.268,16.678,18.994,44.235,46.645,49.055,51.465,53.875,56.285):
        y=19.183
        b.cyl((x,y,.167),(x,y,.316),.191,a.scoria,10)
        _sphere(b,(x,y,.449),(.263,.263,.269),a.coping,12,8)
        b.torus((x,y,.466),(0,0,1),.259,.012,a.satin,12,4)
    for x,y,angle,title,label in [(-8.011,-17.29,-pi/2,'地铁站','13'),
                                  (17.397,11.316,pi,'购物中心','WDK')]:
        q=b.local((x,y,0),angle)
        q.box((0,0,.262),(.714,.362,.192),a.scoria)
        q.box((0,0,1.776),(.147,.164,3.066),a.char)
        for i,(text,style) in enumerate(((title,a.dark),(label,a.teal))):
            z=2.899-i*.429
            q.box((.359,0,z),(1.831,.16,.391),style)
            for side in (-1,1):
                f=q.local((.359,0,z),pi if side<0 else 0)
                f.text(text,(.044,-.111,0),.173,a.silk,width=min(1.091,len(text)*.21),depth=.026)
                u=-.57*side
                for d in (-1,1):
                    f.beam((u,-.091,.081*d),(u-.139*side,-.091,0),.011,.033,a.silk)


def _enamel_heart(b,mat,centre,radii,scale,rise=0,shear=0):
    """Shallow enamel inset following an ellipsoid, including ear rake."""
    cx,cy,cz=centre
    rx,ry,rz=radii
    def point(t,r,proud):
        x=r*scale*sin(t)**3
        z=rise+r*scale*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+2)/16
        y=cy-ry*sqrt(1.-(x/rx)**2-(z/rz)**2)
        return cx+x+shear*z/rz,y-proud,cz+z
    n=40
    vertices=[point(0,0,.036)]
    faces=[]
    for j,(rho,offset) in enumerate(((.31,.034),(.637,.027),(.948,.022),(1.,.012),(1.,-.059))):
        for i in range(n):
            vertices.append(point(-2*pi*i/n,rho,offset))
            k=1+j*n+i
            u=1+j*n+(i+1)%n
            faces.append((k,u,0) if j==0 else (k,u,u-n,k-n))
    b.mesh(vertices,faces,mat,smooth=True)


def _uc_plaza(s,a):
    b = _uc(s,'东广场 · 地铺及灯光')
    # The public lane on the station side and its turning apron remain free.
    plan = [(-19.2,-61),(-10,-70),(-4,-70),(-4,-103),(66.97,-103),
            (66.97,-76),(80,-69),(80,14),(74,22),(-5.5,21.4),(-18.5,12.4)]
    b.prism(plan,-.07,.166,a.granite)
    a.plaza_edge=_block(s,b,plan)
    for i in range(81):
        x = -13.4 + i*1.07
        y = 1.54 if x>8.1 else 1.54-(8.1-x)*.51
        for k in range(2):
            shift = a.rng.uniform(1,6)
            length = a.rng.uniform(2.3,4.6)
            b.box((x,y+shift+k*8.2,.173),(.48,length,.01),
                  a.rng.choice([a.slate,a.slate,a.coping,a.polished]))
    for k in range(33):
        y = -15.9 - 1.47*k
        b.box((-10.27+a.rng.uniform(-2.81,2.91),y,.175),
              (a.rng.uniform(1,4),.53,.014),a.slate)
    # Plaza signage near the station.
    for x, y, rz, title, subtitle, length in [
        (8.1,18.3,pi,'五道口购物中心','W D K   S H O P P I N G   C E N T E R',9.6),
        (2.92,15.29,pi*1.5,'优 盛 大 厦','U - C E N T E R',6.06)]:
        c=b.local((x,y,0),rz)
        c.box((0,0,.99),(length,.56,1.73),a.polished)
        c.box((0,-.014,.32),(length+.19,.66,.29),a.scoria)
        c.text(title,(0,-.41,1.22),.744,a.cool,width=length*.81,depth=.125)
        c.text(subtitle,(0,-.38,.65),.176,a.silk,width=length*.724,bold=False,depth=.103)
        for x0 in (-length*.337,0,length*.337):
            c.box((x0,-1.006,.182),(.252,.172,.028),a.dark)
            c.box((x0,-1.006,.197),(.196,.131,.012),a.poster)
            s.light('优盛 · 题字投光',c.xyz((x0,-.974,.235)),'#ffeaca',14,.159,'SPOT',
                    target=c.xyz((x0,-.371,1.265)),cone=1.864)
    for x in (13.7,54.67):
        c=b.local((x,12.81,0),pi)
        c.box((0,0,3.85),(1.74,.99,7.53),a.char)
        c.box((0,0,.77),(1.83,1.05,1.29),a.polished)
        for i in range(4):
            _plaque(c,0,-.526,2.197+i*1.46,1.46,1.384,
                    [a.silk,a.bsky,a.coral,a.orange][i],.075)
            c.text(str(i+2)+'F',(0,-.61,2.40+i*1.46),.39,a.ivory if i else a.prussian,width=.855,depth=.07)
            for k in range(3):
                _front(c,0,-.56,1.73+i*1.46+k*.097,1.13,.035,a.chrome)
        for side in (-1,1):
            c.box((side*.826,-.561,4.135),(.048,.159,6.443),a.satin)
            c.box((side*.799,-.65,4.151),(.026,.029,6.353),a.silk)
        c.box((0,-.117,7.621),(1.796,1.249,.097),a.satin)
        c.box((0,-.636,7.536),(1.66,.111,.038),a.whiteled)
        c.text('WDK',(0,-.618,.869),.247,a.cool,width=1.124,depth=.097)
        a.s.light('商场 · 导视灯',c.xyz((0,-1.247,4.61)),'#fff2cd',39,.367,'SPOT',
                  target=c.xyz((0,-.518,4.412)),cone=2.448)
    for x,y,w in ((30.5,19.76,22),(63.,18.36,9.2),(-11.51,-54.8,9)):
        _plant(b,a,x,y,w,1.66)
        for dx in (-w*.34,w*.34):
            s.tree(b.xyz((x+dx,y,.67)),a.rng.uniform(6.3,9.42))
    _clock_square(s,a)
    _square_paving(s,a)
    # Red pop-up kiosk fronts the terrace. Separate fascia and window reveals.
    kiosk=b.local((73.684,-14.481,.091),-pi/2)
    kiosk.box((4.111,2.373,1.99),(8.141,4.079,2.86),a.red)
    kiosk.box((4.119,2.3,3.447),(8.613,4.613,.223),a.coral)
    for j in range(16):
        x=.211+j*.511
        kiosk.box((x,.231,2.069),(.068,.179,2.661),a.coral)
    _grid(kiosk.local((.516,.093,.818)),a,7.155,2.19,7,1,a.eclipse,a.satin,.071)
    for j in (0,1):
        face=kiosk.local((8.202*j,4.355*(1-j),0),pi*(j-.5))
        _grid(face.local((.392,-.075,.85)),a,3.271,2.273,4,1,a.eclipse,a.jet,.067)
        _plaque(face,1.976,-.198,2.916,3.612,.529,a.coral,.172)
        face.text('友 唱  KTV',(1.97,-.277,2.923),.284,a.silk,width=2.21,depth=.072)
        for k in range(3):
            _front(face,.971+k*1.024,-.16,1.677,.864,1.027,(a.red,a.yellow,a.orange)[k])
            face.cyl((.971+k*1.024,-.169,1.677),(.971+k*1.024,-.198,1.677),.247,a.silk,12)
    for i,txt in enumerate(('友','唱','K','T','V')):
        kiosk.text(txt,(1.128+1.408*i,-.063,2.14),.677,
                   a.warmled if i<2 else a.silk,width=.68,depth=.136)
    # Ground jets set into a long shallow black stone runnel on the east.
    c = b.local((69.8,-22.7,0),pi/2)
    wet=s.mat('成府 · 喷泉湿石','#323d43',kind='lacquer',rough=.113,metal=.38)
    c.box((0,0,.195),(57.826,2.482,.061),wet)
    c.box((0,0,.224),(57.799,.408,.011),a.coping)
    for k in range(32):
        c.box((k*1.829-28.351,0,.228),(.019,2.484,.006),a.scoria)
    foam=s.mat('成府 · 水沫','#dcebeb',kind='plain',rough=.235,metal=.162,emit=.31)
    spray=Random(311115)
    for dy in (-1.241,1.241):
        c.box((0,dy,.214),(57.799,.089,.027),a.satin)
        c.box((0,dy*1.054,.182),(57.799,.083,.012),a.dark)
    for i in range(24):
        x = i*2.35-27.025
        for y in (-.71,.71):
            c.cyl((x,y,.225),(x,y,.236),.167,a.satin,12)
            c.cyl((x,y,.236),(x,y,.244),.08,a.ice,10)
            c.torus((x,y,.247),(0,0,1),.115,.015,a.chrome,12,4)
            if i in (0,4,8,12,16,20,23):
                s.light('优盛 · 喷泉地灯',c.xyz((x,y,.288)),
                        '#8bb3ff' if i%8 else '#ffd2e6',2.4,.09)
            if (i//4)%2:
                h = .6+1.22*sin(pi*(i%4+.5)/4)
                # The water rises under gravity and bends slightly toward the
                # wind. Short disconnected sprays break up the outer parabola.
                h+=spray.uniform(-.181,.192)
                vs,faces=[],[]
                for j in range(9):
                    u=j/8
                    xx=x-.097*u
                    zz=.239+(h-.239)*(2*u-u*u)
                    for k in range(6):
                        t=k*pi/3
                        rad=.034+.031*u*u+spray.uniform(-.007,.012)
                        vs.append((xx+cos(t)*rad,y+sin(t)*rad,zz))
                        if j:
                            m=(j-1)*6+k
                            n=(j-1)*6+(k+1)%6
                            faces.append((m,n,n+6,m+6))
                c.mesh(vs,faces,a.clear,smooth=True)
                c.cyl((x,y,.24),(x-.062,y,h-.131),.017,foam,5,.012)
                for _ in range(3):
                    dx=a.rng.uniform(-.239,.147)
                    dy=a.rng.uniform(-.244,.236)
                    # Ballistic droplets are volumetric diamonds rather than
                    # billboards. They remain visible from above and behind.
                    for k in range(6):
                        u=(k+spray.uniform(.08,.99))/6
                        xx=x-.081+dx*u
                        yy=y+dy*u
                        zz=h+.067-1.017*u*u*(h-.273)
                        r=spray.uniform(.011,.026)
                        length=r*(.61+2.7*u*u)
                        vv=[(xx+r,yy,zz),(xx-r*.5,yy-r,zz),(xx-r*.5,yy+r,zz),
                            (xx,yy,zz-length),(xx,yy,zz+length)]
                        c.mesh(vv,[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)],
                               foam if k<4 else a.clear,smooth=True)
    # Geometric landmark sculptures are freestanding and readable all around.
    e = _uc(s,'北广场 · 波形灯雕')
    _ribbon(e.local((42.47,8.01,.17),pi),a)
    c = e.local((6.55,7.55,.17),pi+.53)
    c.cyl((0,0,0),(0,0,.37),2.78,a.dark,32)
    c.cyl((0,0,.37),(0,0,.46),2.65,a.redled,32)
    _sphere(c,(0,0,1.83),(1.65,1.38,1.68),a.chrome)
    _sphere(c,(0,0,4.05),(1.72,1.36,1.43),a.chrome)
    for side in (-1,1):
        _sphere(c,(.56*side,.03,6.46),(.54,.49,1.64),a.chrome,15,11,.33*side)
        _sphere(c,(1.37*side,-.19,2.09),(.52,.72,.78),a.chrome,12,8,-.21*side)
        _sphere(c,(.84*side,-.71,.98),(.78,.86,.55),a.chrome,12,8)
    c.torus((0,0,3.07),(0,0,1),1.12,.123,a.cool,22,7)
    candy=s.mat('优盛 · 玫红珐琅','#ed3098',.245,.23,.071,'paint')
    _enamel_heart(c,candy,(0,0,1.83),(1.65,1.38,1.68),.601,.121)
    _enamel_heart(c,candy,(-.56,.03,6.46),(.54,.49,1.64),.248,.667,-.33)
    _plaque(c,0,-2.839,.194,2.132,.345,a.dark,.38)
    c.text('五 道 口',(0,-2.882,.194),.239,a.whiteled,width=1.781,depth=.046)
    # Service yard parked cars, set back from the east fountain and drive.
    for i in range(8):
        x,y,z=b.xyz((63.81,-68-i*3.92,0))
        s.car((x,y,.166),pi+.042+a.rng.uniform(-.041,.039))
        b.box((63.81,-69.91-i*3.92,.171),(5.53,.086,.009),a.ivory)


def _books(b, a, width, rows, cafe=False):
    r = a.rng
    b.box((width/2,.172,rows*.432/2+.17),(width,.144,rows*.432+.16),a.wood)
    for j in range(rows):
        z = j*.432+.19
        b.box((width/2,-.085,z),(width,.48,.051),a.sand)
        b.box((width/2,-.299,z+.044),(width,.041,.031),a.warmled)
        n = round(width/.345)
        for i in range(n):
            x = width*(i+.5)/n
            if cafe and 1.2<x-width*.5+2.21<3.39 and j<5:
                continue
            w = r.uniform(.17,.30)
            h = r.uniform(.223,.385)
            mat=r.choice(a.boxes)
            if (i+j*3)%6==0:
                # A bundle of separately bound book spines.
                for k in range(5):
                    xx=x+(k-2)*.053
                    height=h*(1-.067*((i+j+k)%3))
                    b.box((xx,-.05,z+height*.5+.029),(.05,.241,height),
                          a.boxes[(i+j*2+k)%len(a.boxes)])
                    _front(b,xx,-.176,z+height*.721,.03,.046,a.sill)
            else:
                b.box((x,-.047,z+h*.5+.029),(w,.199,h),mat)
                _front(b,x-.433*w,-.152,z+h*.5+.028,.011,h-.016,a.cool)
                if j%2==0:_front(b,x,-.154,z+h*.69,w*.78,.047,a.sill)
                if (i+j)%3==1:
                    _front(b,x+.041*w,-.153,z+h*.329,w*.647,h*.214,a.char)
    for i in range(round(width/1.74)+1):
        x = width*i/round(width/1.74)
        b.box((x,-.089,rows*.216+.19),(.043,.48,rows*.432),a.sand)
    if cafe:
        x=width*.5
        b.box((x,-.21,1.17),(2.19,.34,2.01),a.dark)
        _plaque(b,x,-.403,1.39,1.86,1.09,a.wood)
        b.box((x,-.41,.93),(2.27,.92,.094),a.satin)
        _plaque(b,x,-.422,2.11,1.799,.291,a.bronze,.127)
        b.text('COFFEE TO GO',(x,-.484,2.11),.16,a.whiteled,width=1.58,depth=.067)


def _page_sign(b,a,x):
    # The individual letters hang below the canopy on two steel rails
    # and are mechanically retained by a transparent rear panel.
    b.box((x,.198,3.734),(5.043,.061,.705),a.clear)
    for z in (3.569,3.898):
        b.box((x,.237,z),(5.078,.042,.034),a.bronze)
    for j in range(4):
        b.box((x-2.187+j*1.459,.249,3.883),(.045,.048,.669),a.satin)
    b.text('PAGE',(x-1.14,-.095,3.73),.68,a.whiteled,width=2.56,depth=.28)
    b.cyl((x+.64,.191,3.73),(x+.64,-.093,3.73),.361,a.greenled,24)
    b.text('NE',(x+1.77,-.095,3.73),.68,a.whiteled,width=1.37,depth=.27)


def _page(s,a):
    s.skip(760704762)
    at = (119.63,-92.23,.014)
    ang = pi+.028
    b = s.batch('PAGEONE · 首层书店和咖啡吧').local(at,ang)
    footprint = [(-6.9,.56),(7.15,-.68),(7.95,11.4),(8.21,35.27),
                 (7.78,42.52),(5.31,45.26),(-7.18,44.07),
                 (-9.56,41.68),(-9.48,33.47),(-6.9,20.53)]
    _block(s,b,footprint,.32)
    b.prism(footprint,-.04,.213,a.soffit)
    b.prism(footprint,4.13,4.55,a.satin)
    for i,(p,q) in enumerate(_edges(footprint)):
        f,d = _outward(b,p,q)
        if i==0:
            _grid(f.local((0,.02,.21)),a,d*.445,3.96,4,1,a.clear,a.satin,.041)
            _grid(f.local((d*.605,.02,.21)),a,d*.395,3.96,3,1,a.clear,a.satin,.041)
            _grid(f.local((d*.445,.02,3.079)),a,d*.16,1.09,2,1,a.clear,a.satin,.044)
        elif i in (7,8,9,1):
            _grid(f.local((0,.02,.21)),a,d,3.96,max(1,round(d/1.74)),1,a.clear,a.satin,.041)
        else:
            f.box((d/2,.13,2.16),(d+.05,.28,4.07),a.satin)
        if i==0:
            _page_sign(f.local((0,-1.61,0)),a,d*.61)
            f.box((d*.384,-1.23,4.165),(d+4.81,2.75,.117),a.chrome)
            for x in (d*.445,d*.605):
                f.box((x,-.29,1.63),(.089,.72,2.92),a.steel)
                f.box((x,-.55,1.24),(.04,.164,1.15),a.satin)
            f.box((d*.525,-.292,3.11),(d*.16,.72,.105),a.steel)
            # Pair of full-height glass entrance leaves. Bronze handles,
            # kickplates, store decals and an illuminated directory.
            cx=d*.525
            for side in (-1,1):
                x=cx+d*.04*side
                _front(f,x,-.579,1.637,d*.08-.03,2.779,a.clear)
                f.box((cx+.021*side,-.58,1.637),(.035,.081,2.806),a.satin)
                for z in (.291,3.016):
                    f.box((x,-.583,z),(d*.08-.016,.091,.105),a.satin)
                xh=cx+.173*side
                for y in (-.72,-.454):
                    f.cyl((xh,y,.943),(xh,y,1.998),.025,a.chrome,9)
                for z in (1.07,1.871):
                    f.cyl((xh,-.721,z),(xh,-.45,z),.023,a.satin,8)
                _front(f,x,-.595,1.248,d*.077,.119,a.satin)
                f.cyl((x,-.597,1.248),(x,-.609,1.248),.094,a.greenled,18)
                _front(f,xh,-.737,1.567,.093,.15,a.jet)
            f.box((cx,-.551,3.255),(d*.164,.399,.168),a.satin)
            f.box((cx,-.759,3.25),(.229,.034,.102),a.jet)
            _front(f,cx,-.778,3.244,.044,.029,a.greenled)
            f.box((cx,-1.064,.19),(d*.191,1.216,.049),a.jet)
            _plaque(f,cx+1.84,-.099,1.562,.962,.708,a.char,.112)
            f.text('PAGEONE',(cx+1.84,-.114,1.791),.152,a.ivory,width=.847,depth=.02)
            f.text('10:00  -  22:00',(cx+1.84,-.115,1.563),.091,a.ivory,width=.79,bold=False,depth=.02)
            _front(f,cx+1.84,-.117,1.45,.708,.012,a.ivory)
            f.text('BOOKS    COFFEE',(cx+1.84,-.119,1.352),.053,a.ivory,
                   width=.716,bold=False,depth=.022)
            x=cx+2.897
            f.box((x,-.521,.201),(.715,.552,.064),a.char)
            f.box((x,-.522,.958),(.05,.074,1.55),a.chrome)
            _plaque(f,x,-.592,1.447,.841,1.29,a.jet,.091)
            _front(f,x,-.603,1.447,.801,1.247,a.poster)
            _front(f,x,-.611,1.807,.801,.482,a.door)
            f.text('新书推荐',(x,-.646,1.822),.117,a.whiteled,width=.569,depth=.031)
            # Book jackets on the freestanding noticeboard.
            _front(f,x,-.613,1.248,.751,.553,a.sand)
            for i,mat in enumerate((a.indigo,a.coral,a.verdigris)):
                xj=x+.226*(i-1)
                zj=1.222+(.08 if i==1 else 0)
                _plaque(f,xj,-.626,zj,.187,.291,mat,.015)
                _front(f,xj-.077,-.63,zj,.015,.282,a.cool)
                _front(f,xj,-.632,zj+.072,.125,.043,a.ivory)
                f.cyl((xj,-.632,zj-.053),(xj,-.638,zj-.053),.051,a.gold,12)
            f.text('PAGEONE',(x,-.651,.891),.083,a.jet,width=.473,depth=.051)
            f.text('1F',(x-.14,-.654,1.666),.087,a.silk,width=.113,depth=.029)
            f.text('BOOKS',(x+.106,-.653,1.666),.072,a.silk,width=.263,depth=.029)
            for x in (cx-2.89,cx+2.91):
                f.box((x,1.974,3.729),(.291,.336,.779),a.bronze)
                f.cyl((x,1.974,3.075),(x,1.974,3.462),.205,a.gold,16,.152)
                f.cyl((x,1.974,3.068),(x,1.974,3.108),.186,a.whiteled,16)
        if i==9:
            _page_sign(f.local((0,-1.14,0)),a,9.24)
            f.box((d/2,-1.08,4.152),(d,2.46,.142),a.chrome)
            _books(f.local((3.82,1.0,0)),a,11.34,8,True)
            f.text('拾 雪',(2.22,-.25,3.74),.51,a.silk,width=1.45,depth=.251)
    for x in (-5.42,1.54,6.04):
        for y in (2.31,11.22,20.4,31.44,41.23):
            b.cyl((x,y,.2),(x,y,4.17),.295,a.wood,10)
    for y in (3.83,9.7,15.7,23.7,28.78,34.86,38.82):
        b.box((.22,y,4.028),(12,.147,.149),a.dark)
        for i in range(6):
            x=-4.89+1.96*i
            b.cyl((x,y,3.86),(x,y,4.04),.111,a.dark,8)
            b.cyl((x,y,3.84),(x,y,3.866),.103,a.warmled,8)
    b.box((6.62,20.22,2.14),(.97,35.,3.95),a.sand)
    for y in (4.8,14.5,27.65):
        _books(b.local((5.92,y+7.91,0),-pi/2),a,7.9,7)
    for i in range(5):
        x,y=-4.72+i*.94,1.74
        b.cyl((x,y,.2),(x,y,.86),.054,a.char,9)
        b.cyl((x,y,.85),(x,y,.947),.245,a.wood,11)
        b.cyl((x,y,.2),(x,y,.24),.255,a.dark,9)
    b.box((-3.18,.769,1.11),(5.57,.87,.122),a.wood)
    b.box((1.54,6.5,.61),(4.35,2.07,.791),a.sand)
    for i in range(9):
        b.box((-.25+i*.435,6.32,1.055),(.28,.61,.127),a.rng.choice(a.boxes))
    # The entry island carries books at eye level, not a flat black void.
    for i in range(3):
        x=-.252+1.473*i
        b.box((x,7.01,1.46),(1.376,.445,.962),a.wood)
        for j in range(4):
            sx=x+.309*(j-1.5)
            b.box((sx,6.721,1.643),(.252,.163,.471),a.rooms.choice(a.boxes))
            _front(b,sx,6.628,1.716,.173,.058,a.silk)
            _front(b,sx-.108,6.624,1.639,.015,.468,a.bronze)
            _front(b,sx+.017,6.623,1.502,.187,.11,a.boxes[(i+j*2)%9])
        b.box((x,6.78,1.407),(1.443,.25,.081),a.sand)
        b.box((x,6.716,1.919),(1.388,.135,.038),a.silk)
    _books(b.local((-4.52,11.93,0)),a,8.16,7)
    b.box((.61,33.3,2.96),(3.4,10.5,5.62),a.door)
    # Folded upper shell. Each segment has two lower and two upper control
    # points, plus sloped glazing and independently changing sill and head.
    shell = s.batch('PAGEONE · 折面金属与高窗').local(at,ang)
    # x, y, roof elevation, sill, glazing head.
    base = [(-7.68,.02,9.66,5.23,8.27),(-4.37,-.45,10.02,5.23,8.48),
            (3.43,-.8,10.78,5.29,5.30),(8.12,-.91,10.87,5.51,5.52),
            (8.99,11.36,10.2,5.52,5.53),(8.2,21.34,10.6,5.1,7.49),
            (8.74,34.44,10.03,5.1,7.36),(8.42,42.59,9.74,5.33,5.34),
            (-7.75,44.64,9.89,5.64,5.65),(-10.54,41.14,9.74,6.31,6.32),
            (-10.21,33.53,10.28,5.26,8.62),(-8.74,27.41,9.65,5.27,8.13),
            (-7.82,22.1,9.17,5.39,5.40),(-7.61,12.16,10.26,5.4,5.41),
            (-7.91,9.47,10.13,5.22,8.05)]
    lower=[(x,y,4.33) for x,y,_,_,_ in base]
    top=[]
    for i,(x,y,z,_,_) in enumerate(base):
        dx=-.42 if x<0 else .54
        dy=-1.55 if i<4 else .51
        top.append((x+dx,y+dy,z))
    shell.prism([p[:2] for p in lower],4.217,4.35,a.steel)
    roof_centre=(.11,21.91,10.65)
    for i in range(len(base)):
        j = (i+1)%len(base)
        p,q = lower[i],lower[j]
        t,v = top[i],top[j]
        def pt(u, z):
            def _inter(a0, b0, alpha):
                return tuple(aa*(1-alpha)+bb*alpha for aa,bb in zip(a0,b0))
            left = _inter(p,t,(z-p[2])/(t[2]-p[2]))
            right = _inter(q,v,(z-q[2])/(v[2]-q[2]))
            return _inter(left,right,u)
        def span(u,k):
            return (1-u)*base[i][k]+u*base[j][k]
        n=max(2,round(math.dist(p,q)/1.44))
        for k in range(n):
            u,w=k/n,(k+1)/n
            lo1,lo2 = pt(u,span(u,3)),pt(w,span(w,3))
            hi1,hi2 = pt(u,span(u,4)),pt(w,span(w,4))
            e1,e2 = pt(u,span(u,2)),pt(w,span(w,2))
            metal = a.cool if i in (2,5,11) else a.satin
            shell.face([pt(u,4.33),pt(w,4.33),lo2,lo1],metal)
            shell.face([lo1,lo2,hi2,hi1],a.clear if math.dist(lo1,hi1)>.05 else a.satin)
            shell.face([hi1,hi2,e2,e1],metal)
            shell.beam(pt(u,4.33),e1,.021,.021,a.dark)
            if math.dist(lo1,hi1)>.08:
                for r,s2 in [(lo1,hi1),(lo1,lo2),(hi1,hi2)]:
                    shell.beam(r,s2,.061,.061,a.jet)
                if i<3 or i==14:
                    shell.beam(pt(u,(span(u,3)+span(u,4))*.5),
                               pt(w,(span(w,3)+span(w,4))*.5),.053,.053,a.jet)
            # Recessed dark marks follow the folded metal face; modelled with
            # small individual quads to avoid any image-based facade texture.
            if i in (0,1,2,10,11,13,14):
                dx,dy = q[0]-p[0], q[1]-p[1]
                l=hypot(dx,dy)
                for ii in range(7):
                    u0=u+(ii+.5)*(w-u)/7
                    for level in range(7):
                        zz=span(u0,4)+.18+level*.182
                        if zz>span(u0,2)-.14:continue
                        r=.034 if 1<level<5 else .021
                        pts=[]
                        for du,dz in [(-r,-r),(r,-r),(r,r),(-r,r)]:
                            x,y,z=pt(u0+du/l,zz+dz)
                            pts.append((x+.012*dy/l,y-.012*dx/l,z))
                        shell.face(pts,a.dark)
        shell.face([t,v,roof_centre],a.satin if i%3 else a.steel)
    shell.box((3.97,18.,6.76),(1.5,26.,4.65),a.wood)
    shell.box((.1,15.,8.87),(14.1,30.4,.14),a.sand)
    for y in (3.11,8.24,12.63,20.45,26.71,33.27,38.33):
        shell.box((.0,y,8.74),(11.0,.18,.065),a.warmled)
        for x in (-5.37,-2.23,1.14):
            shell.cyl((x,y,4.3),(x,y,5.31),.068,a.dark,8)
            shell.cyl((x,y,5.25),(x,y,5.36),.71,a.sand,12)
    for y in (7.6,14.33,27.93):
        _books(shell.local((3.16,y,4.34),pi/2),a,5.45,6)
    # Roof garden side path and plaza.
    c=s.batch('PAGEONE · 西街前庭').local(at,ang)
    slab=[(-21.8,-18),(4.88,-18),(8.36,-12),(8.9,42.9),
          (6.3,48.0),(-12.1,45.),(-15.54,5.9)]
    # The raised apron joins the service lane and mall in _passages.
    a.page_edge=_block(s,c,slab)
    for i in range(47):
        x = -12.59+i*.41
        for j in range(3):
            y = -13.2+j*4.21+a.rng.uniform(-.16,.26)
            c.box((x,y,.146),(.255,a.rng.uniform(1.81,4.02),.013),
                  a.rng.choice([a.granite,a.polished,a.coping]))


def _screened_condensers(f,a,base,level,variation,has_unit):
    """Huaqing's paired fan rails with crossed steel inserts and service hose."""
    z=base+.139
    # Two paired condensers share the same continuous shelf at mid-building.
    f.box((24.94,-.315,z),(6.711,.838,.106),a.sill)
    for xx in (21.671,28.217):
        f.box((xx,-.321,z+.279),(.101,.823,.621),a.sill)
    for i in range(5):
        x=21.665+1.636*i
        f.box((x,-.742,z+.348),(.044,.077,.707),a.bronze)
        if i==4:break
        for s in (-1,1):
            f.beam((x+.022,-.773,z+.357+s*.273),
                   (x+1.605,-.773,z+.357-s*.273),.037,.044,a.bronze)
    for h in (.064,.66):
        f.box((24.94,-.735,z+h),(6.673,.076,.067),a.bronze)
    # The bright riser and its elbows are in the service strip between rooms.
    for x in (24.681,25.082):
        f.box((x,-.095,base+1.419),(.061,.121,2.854),a.oxide)
        f.box((x,-.137,base+1.98),(.119,.106,.051),a.bronze)
    if (level+variation)%3:
        for s in (-1,1):
            x=24.881+.201*s
            f.beam((x,-.199,base+1.04),(x+.796*s,-.285,base+.736),.054,.052,a.oxide)
            f.beam((x+.79*s,-.285,base+.736),(x+1.816*s,-.273,base+.684),.054,.052,a.oxide)
    # Fine caps and curled conduit return at the single-window stack.
    f.box((8.04,-.343,base+.831),(2.947,.866,.073),a.sill)
    f.box((8.04,-.763,base+.306),(2.784,.034,.043),a.coping)
    if has_unit:
        f.beam((11.936,-.151,base+1.028),(11.936,-.348,base+.521),.077,.083,a.oxide)
        f.beam((11.955,-.331,base+.496),(11.452,-.311,base+.453),.064,.053,a.oxide)
    for x in (5.73,10.64,16.36,22.68,27.18,29.6):
        w=1.551 if x!=16.36 else 1.115
        f.box((x,-.084,base+2.315),(w,.257,.072),a.sill)
        if x==16.36:
            f.box((x,-.153,base+1.138),(w-.156,.089,.065),a.ivory)
    if level in (0,1) or (level+2*variation)%7==4:
        x=(5.73,27.18,10.64,22.68)[(level+variation)%4]
        for k in range(9):
            f.box((x+(k-4)*.169,-.279,base+1.519),(.026,.029,1.561),a.steel)
        for dz in (.77,1.264,2.251):
            f.box((x,-.284,base+dz),(1.386,.041,.035),a.steel)
        for s in (-1,1):
            f.box((x+.68*s,-.131,base+1.519),(.032,.318,1.588),a.steel)


def _apartment_bay(b,a,x,z,w,h,depth,tint,variants):
    """Glazed balcony behind a white frame. Some panes are open or curtained."""
    r=a.fitted
    g=b.local((x,-depth-.028,z))
    # Corners, insulated head and base, brackets and projecting edge.
    u=(w-.145)/3
    for k in range(4):
        g.box(((k-1.5)*u,-.009,0),(.073,.085,h-.012),a.ivory)
    for sign in (-1,1):
        g.box((0,.015,sign*(h*.5-.038)),(w,.111,.084),a.ivory)
        g.box((sign*(w*.5-.041),depth*.5,0),(.081,depth,h-.023),a.ivory)
        side=g.local((sign*(w*.5+.024),depth*.5,0),sign*pi/2)
        _front(side,0,-.019,.028,depth-.156,h-.292,variants[0][0],variants[0][1])
        side.box((0,-.041,-.446),(depth-.093,.044,.054),a.ivory)
    g.box((0,depth*.39,-h*.5-.021),(w+.185,depth+.398,.162),a.sill)
    g.box((0,-.067,-.45),(w,.071,.066),a.ivory)
    g.box((0,.037,h*.5-.121),(w-.011,.205,.101),a.oxide)
    # The bottom panes have a white spandrel or transparent guard.
    backed=r.random()<.46
    curtain=r.random()<.28
    open_id=r.choice((0,2)) if r.random()<.184 else -1
    for k,(mat,seed) in enumerate(variants):
        xx=(k-1)*u
        _front(g,xx,.012,-.845,u-.031,.763,mat if not backed else a.coping,seed)
        if k==open_id:
            # Inward-sliding sash sits just behind its fixed neighbour.
            span=(xx*.563, .072, .362)
            _front(g,xx,.516,.368,u-.028,1.619,a.eclipse,.26)
            _front(g,*span,u-.035,1.668,a.clear)
            for s in (-1,1):g.box((span[0]+s*u*.475,.039,.368),(.049,.084,1.668),a.ivory)
            for s in (-1,1):g.box((span[0],.039,.369+s*.823),(u-.041,.084,.063),a.ivory)
            g.box((span[0]+(-.491 if k else .491)*u,-.021,.039),(.037,.109,.193),a.bronze)
        elif curtain:
            _front(g,xx,.007,.378,u-.038,1.664,a.clear)
            _front(g,xx,.555,.378,u-.023,1.681,mat,seed)
        else:
            _front(g,xx,.007,.378,u-.025,1.667,mat,seed)
    if curtain:
        col=r.choice((a.linen,a.sand,a.sill,a.wall,a.indigo,a.oxide))
        for sign in (-1,1):
            length=r.uniform(.134,.571)*w
            if open_id>=0:length*=.66
            xx=sign*(w*.5-.108)
            pts=[]
            for j in range(11):
                c=j/10
                y=.223+.043*cos(j*2.887)
                pts.extend([(xx-sign*length*c,y,-.352+.027*sin(11*c)),
                            (xx-sign*length*c*.88,y+.009,1.152)])
            g.mesh(pts,[(j,j+1,j+3,j+2) for j in range(0,20,2)],col)
        g.cyl((-w*.48,.223,1.136),(w*.48,.223,1.136),.019,a.steel,6)
        if r.random()<.59:
            for k in range(4):
                sz=r.uniform(.108,.316)
                g.box((.212*(k-1.5),.149,-.399+sz*.5),(.185,.129,sz),
                      r.choice((a.oxide,a.cream,a.prussian,a.indigo,a.wood)))
    if r.random()<.38:
        g.box((0,-.058,.934),(w,.052,.055),a.ivory)
    # The side blade hides the edge of the existing masonry return.
    g.box((w*.5-.078,-.058,.091),(.044,.053,.193),a.satin)


def _ac(b,a,x,z,radius=.8,close=True):
    """A projecting condenser with cast frame, fan hub and drain."""
    t = radius
    t *= a.rooms.uniform(.955,1.081)
    case=a.rooms.choice([a.whitepvc,a.whitepvc,a.ivory,a.oxide])
    b.box((x,-.311,z),(t,.453,.641*t),case)
    cx=x+.141*t
    _front(b,cx,-.543,z,.543*t,.537*t,a.satin)
    _front(b,x-.314*t,-.546,z+.157*t,.18*t,.079*t,a.rooms.choice((a.bsky,a.verdigris,a.coral)))
    # The dark fan opening must read even on the higher storeys.
    for r,y,m,n in [(.242,-.55,a.jet,12),(.072,-.563,a.steel,7)]:
        b.face([(cx+r*t*cos(j*2*pi/n),y,z+r*t*sin(j*2*pi/n)) for j in range(n)],m)
    for j in range(5):
        yy=(j-2)*.084*t
        _front(b,cx,-.571,z+yy,1.91*sqrt((.241*t)**2-yy**2),.012,a.ivory)
    b.box((x,-.303,z-.346*t),(t+.126,.587,.053),a.satin)
    side=-1 if a.rooms.random()<.42 else 1
    b.beam((x+side*t*.43,-.37,z),(x+side*t*.637,-.027,z-.248),.055,.061,a.oxide)
    if close:
        b.torus((cx,-.558,z),(0,-1,0),.26*t,.014,case,12,4)
        for k in (-1,1):
            b.beam((x+k*t*.33,-.531,z-.35*t),(x+k*t*.33,-.009,z-.59*t),.042,.046,a.bronze)


def _window(b,a,x,z,w,h=1.59,n=2,depth=.105,balcony=False,grill=False):
    """Masonry opening with a projecting sill and independently lit panes."""
    y = -depth
    d=(w-.15)/n
    tint=a.lit.uniform(.112,.661) if a.lit.random()<.81 else a.lit.uniform(.721,.926)
    variants=[(a.rng.choice(a.windows),tint+a.lit.uniform(-.028,.028) if tint<.68 else tint)
              for j in range(n)]
    if balcony:
        _apartment_bay(b,a,x,z,w,h,depth,tint,variants)
    else:
        if depth>.19:
            _plaque(b,x,y,z,w,h,a.ivory,depth+.08)
        else:
            _front(b,x,y,z,w,h,a.ivory)
        for j,(mat,t) in enumerate(variants):
            _front(b,x+(j+.5-.5*n)*d,y-.028,z,d-.061,h-.167,mat,t)
    if grill:
        b.box((x,y-.22,z-h*.5+.12),(w+.18,.51,.16),a.scoria)
        b.box((x,y-.416,z-h*.5+.86),(w+.14,.075,.072),a.satin)
        for i in range(10):
            _front(b,x+(i/9-.5)*w,y-.419,z-h*.5+.47,.042,.754,a.satin)


def _bay(b,a,x,w,floor,height,levels,depth=.79,rail=False):
    b.box((x,-.048,floor+height*levels*.5),(w,.167,height*levels),a.ivory)
    for i in range(levels):
        z=floor+(i+.5)*height
        _window(b,a,x,z+.044,w-.08,height-.24,3,depth+.055,True,rail and i%3!=1)
        if a.rng.random()<.31:
            _front(b,x,-depth-.137,z-height*.284,w-.18,height*.218,a.rng.choice([a.coping,a.sand,a.blind]))
        # Common balcony details, varied per unit. The privacy shades are
        # fitted in front of the frame, with the sill left clear below.
        pick=a.rooms.random()
        side=a.rooms.choice((-1.,1.))
        if pick<.27 and i>1:
            sz=a.rooms.uniform(.34,.75)
            _front(b,x+side*w*.28,-depth-.144,z+.248,w*.23,sz*1.69,
                   a.rooms.choice([a.blind,a.shut,a.linen,a.grey]))
            b.box((x+side*w*.28,-depth-.162,z+.25-.848*sz),(w*.25,.051,.044),a.satin)
        elif pick<.34 and 1<i<10:
            yy=-depth-.38
            for edge in (-1,1):
                b.box((x+edge*w*.37,yy+.118,z+.085),(.041,.39,.069),a.satin)
            b.box((x,yy,z+.097),(w*.77,.049,.052),a.ivory)
            for k in range(a.rooms.choice((2,3))):
                sx=x+w*(k-1)*.215
                wid=a.rooms.uniform(.154,.2)*w
                h=a.rooms.uniform(.486,.877)
                _front(b,sx,yy-.033,z+.104-h*.5,wid,h,
                       a.rooms.choice([a.linen,a.indigo,a.sill,a.oxide,a.dark]))
                b.box((sx,yy-.049,z+.117),(wid,.081,.056),a.oxide)
        if a.rooms.random()<.098 and i<9:
            y=-depth-.27
            b.box((x,y,z-1.01),(w*.57,.211,.232),a.rooms.choice((a.terra,a.cream,a.scoria)))
            for k in range(3):
                h=a.rooms.uniform(.17,.43)
                xx=x+.17*(k-1)*w
                for l in range(5):
                    t=l*1.257+k
                    dx,dy=cos(t),sin(t)
                    root=(xx,y,z-.92)
                    tip=(xx+.244*dx,y+.14*dy,z-.913+h*(.54+.19*(l%3)))
                    b.face([root,(xx+.118*dx-.047*dy,y+.063*dy+.054*dx,z-.911+.54*h),
                            tip,(xx+.118*dx+.047*dy,y+.063*dy-.054*dx,z-.911+.54*h)],a.hedge)


# Cross-shaped towers have a deep split on the north side and a broad bank of
# enclosed sunrooms on the south. Most share a common developer's floor plate.
_HOUSE_PLATE=[
    (0,0),(12.75,0),(12.75,5.9),(15.18,5.9),(15.18,0),
    (34.14,0),(34.14,11.49),(28.37,11.49),(28.37,14.64),
    (30.77,14.64),(30.77,35.31),(6.47,35.31),(6.47,11.72),(0,11.72)]


def _housing_shell(b,a,levels,rose,variation=0):
    """Rise from a 4.7 m street level, then follow 2.84 m floor intervals."""
    h, first = 2.84, 4.68
    z = first+(levels-1)*h
    floorline = first+2*h
    crown = z-3*h
    footprint = _HOUSE_PLATE
    b.prism(footprint,4.55,floorline,a.brown)
    b.prism(footprint,floorline,crown,rose)
    b.prism(footprint,crown,z,a.cream)
    for i in range(levels):
        elev = first+i*h
        for k,(p,q) in enumerate(_edges(footprint)):
            f,l = _outward(b,p,q)
            big = i in (2,levels-4,levels-1)
            f.box((l*.5,-.09 if big else -.017,elev),
                  (l+(.42 if big else .118),.37 if big else .148,.229 if big else .173),a.sill)
    for i in range(2):
        for p,q in _edges(footprint):
            f,l=_outward(b,p,q)
            f.box((l/2,-.12,z+.53+i*.29),(l+.56,.84,.164 if i else .239),
                  a.cream if not i else a.sill)
    # Roof parapets, projecting cap and two small raised mechanical rooms.
    membrane=a.s.mat('成府 · 住宅屋面防水','#817e75',.795,kind='roof')
    b.prism(footprint,z,z+.37,membrane)
    for p,q in _edges(footprint):
        f,l=_outward(b,p,q)
        f.box((l/2,.098,z+.61),(l+.07,.24,.61),a.cream)
    _housing_roof(b,a,z,variation)
    # Full-height glazed balconies and corner oriels in all directions.
    _bay(b,a,1.27,2.51,first,h,levels-1,.82)
    _bay(b,a,19.85,3.16,first,h,levels-1,1.01)
    _bay(b,a,32.70,2.76,first,h,levels-1,.79,True)
    f,g = _outward(b,(6.47,35.31),(6.47,11.72))
    west,l = _outward(b,(30.77,14.64),(30.77,35.31))
    s,length = _outward(b,(30.77,35.31),(6.47,35.31))
    for d,lon in [(f,3.19),(f,14.32),(west,8.76),(west,17.39)]:
        _bay(d,a,lon,3.55,first,h,levels-1,.81)
    for k,x in enumerate((2.34,6.92,17.04,21.77)):
        _bay(s,a,x,4.32,first,h,levels-1,1.01 if k in (0,3) else .73)
    east_end,_ = _outward(b,(0,11.72),(0,0))
    west_end,_ = _outward(b,(34.14,0),(34.14,11.49))
    slit,_ = _outward(b,(12.75,5.9),(15.18,5.9))
    slit.box((1.217,.014,(z+first)*.5),(2.49,.22,z-first-.28),a.recess)
    for level in range(levels-1):
        base = first+level*h
        mid = base+.53*h
        _window(slit,a,1.22,mid,1.71,1.73,2,.123)
        _window(b,a,8.04,mid,2.46,1.71,3,.522)
        b.box((8.04,-.31,base+.426),(2.83,.86,.757),a.cream)
        for x in (5.73,10.64,16.36,22.68,27.18,29.6):
            _window(b,a,x,mid,1.41 if x!=16.36 else .98,1.56,2,.094)
        for x in (22.62,27.27):
            if (variation+level)%3:
                b.box((x,-.31,base+.27),(2.12,.81,.277),a.brown)
                if a.rng.random()<.79:
                    _ac(b,a,x,base+.71,.885,level<3)
            else:
                b.box((x,-.271,base+.454),(1.791,.541,.552),a.scoria)
        has_unit=a.rng.random()<.57
        if has_unit:
            _ac(b,a,11.91,base+.61,.79,level<3)
        if a.rng.random()<.25:
            _ac(b,a,4.91,base+.51,.874,False)
        for d in (east_end, west_end):
            _window(d,a,2.09,mid,2.81,2.19,3,.42)
            _window(d,a,5.15,mid,.884,.69,1,.073)
            if variation%2:
                _window(d,a,7.82,mid,1.41,1.62,2,.088)
            if a.rooms.random()<.61:
                _ac(d,a,4.49 if d is east_end else 5.81,base+.62,.93,level<3)
        for d in (f,west):
            for x in ((10.95,18.71,21.25) if d is f else (1.62,4.12,13.18)):
                _window(d,a,x,mid,1.67,1.65,2,.12)
            if level%2:
                _ac(d,a,12.04 if d is f else 5.71,base+.71,.76,False)
        for x in (10.81,13.54):
            _window(s,a,x,mid,2.22,1.79,3,.12)
            if a.rooms.random()<.54:
                _ac(s,a,x,base+.44,.842,False)
        if a.rooms.random()<.73:
            _ac(f,a,5.69,mid-.67,.978,level<3)
        for d,pos in [(b,2.98),(b,11.96),(b,28.31)]:
            if level%2==0:d.box((pos,-.201,mid),(.237,.289,.073),a.bronze)
        _screened_condensers(b,a,base,level,variation,has_unit)
    for at in (2.98,11.96,28.31):
        b.cyl((at,-.223,4.9),(at,-.223,z-.15),.072,a.sill,7)
    for d, coord in [(f,9.42),(west,14.53)]:
        d.cyl((coord,-.17,4.7),(coord,-.17,z-.14),.061,a.steel,7)
    for x in (5.71,19.83):
        b.box((x,1.63,z+.61),(3.84,1.07,.53),a.sill)


def _doorway(f,a,length,height):
    x=length/2
    _plaque(f,x,-.105,1.69,3.11,3.09,a.dark)
    _plaque(f,x,-.197,1.63,2.59,2.81,a.eclipse)
    for i in (-1,1):
        f.box((x+i*.16,-.306,1.54),(.048,.083,.96),a.chrome)
        f.box((x+i*.61,-.26,.692),(1.09,.075,.52),a.steel)
    f.box((x,-.238,2.66),(2.29,.08,.068),a.steel)
    _plaque(f,x+1.81,-.222,1.47,.326,.489,a.dark,.27)
    _front(f,x+1.81,-.227,1.541,.23,.204,a.ice)
    _plaque(f,x,-.265,3.27,1.21,.371,a.bsky,.305)
    _front(f,x,-.271,3.29,.726,.105,a.white)
    f.box((x,-1.29,height-.943),(1.79,.215,.064),a.silk)
    for xx in (x-1.16,x,x+1.16):
        f.box((xx,-.223,1.62),(.05,.11,2.81),a.steel)
    f.box((x,-1.12,height-.78),(5.42,2.43,.24),a.scoria)
    f.box((x,-2.33,height-1.01),(5.46,.13,.22),a.sill)
    for xx in (x-2.26,x+2.26):
        f.box((xx,-1.71,(height-.77)/2),(.34,.33,height-.77),a.cream)
    for i in range(2):
        f.box((x,-.62-.36*i,.15+i*.069),(3.84,1.95-.36*i,.26),a.mortar)


def _housing_base(b,a,closed):
    plate=_HOUSE_PLATE
    b.prism(plate,-.055,4.59,a.brown)
    for i,(p,q) in enumerate(_edges(plate)):
        if i<5 and not closed:
            continue
        f,d=_outward(b,p,q)
        if d<3:continue
        n=max(1,round(d/4.71))
        for j in range(n):
            if i==10 and abs((j+.5)/n-.5)<.164:
                continue
            _window(f,a,d*(j+.5)/n,2.49,min(d/n-.42,2.52),2.02,3,.14,False,True)
        if i==10:
            _doorway(f,a,d,4.34)
        if i==0 and closed:
            _doorway(f,a,d,4.41)


def _huaqing_link(b,a,w,levels):
    """Lower interlocking residential wings distinguish the street elevation."""
    h, first = 2.84,4.68
    z = first+(levels-1)*h
    b.box((w*.5,5.55,5.06),(w,11.11,10.21),a.brown)
    b.box((w*.5,5.55,10.14+(z-18.66)*.5),(w,11.11,z-18.66),a.rose3)
    b.box((w*.5,5.55,z-4.26),(w,11.11,8.52),a.cream)
    for i in range(levels):
        b.box((w*.5,5.55,first+i*h),(w+.08,11.43,.197),a.sill)
    b.box((w*.5,5.55,z+.25),(w+.53,11.73,.53),a.sill)
    b.box((w*.5,5.55,z+2.01),(5.4,8.,3.89),a.cream)
    b.box((w*.5,5.55,z+4.04),(5.77,8.33,.29),a.sill)
    _window(b.local((0,1.53,0)),a,w*.5,z+2.23,1.3,1.86,2,.12)
    g=b.local((0,0,z+.505))
    for k in (-1,1):
        cx=w*.5+k*(w*.5-3.119)
        g.box((cx,5.631,.076),(4.03,8.739,.187),a.mortar)
        for j in (2.541,6.437):
            _hood(g,a,cx,j,1.076,1.231,1.083)
        _services(g,a,[(cx,2.54),(cx,6.32),(w*.5+k*1.963,6.32)],.11,.301)
        g.cyl((cx,8.943,.081),(cx,8.943,1.9),.121,a.steel,7)
        g.cyl((cx,8.943,1.81),(cx,8.943,1.935),.241,a.satin,7)
    for y in (.378,10.82):
        g.box((w*.5,y,.274),(w,.18,.551),a.cream)
        g.box((w*.5,y,.558),(w+.11,.23,.073),a.satin)
    # The east cheek is visible above the staggered restaurant roof.
    for f in (b.local((0,11.11,0),-pi/2),b.local((w,0,0),pi/2)):
        for i in range(levels-1):
            mid=first+h*(i+.54)
            _window(f,a,2.13,mid,2.83,1.93,3,.328)
            _window(f,a,4.729,mid,.838,.79,1,.088)
            if i%3!=1:
                _ac(f,a,5.63,mid-.915,.81,False)
        f.cyl((1.03,-.35,5.01),(1.03,-.35,z-.371),.048,a.ivory,7)
    for f in (b,b.local((w,11.11,0),pi)):
        for x in (.232*w,.768*w):
            _bay(f,a,x,3.88,first,h,levels-1,.83)
        b.box((w*.5,.0,z*.49),(1.94,.08,z*.973),a.recess)
        for i in range(levels-1):
            mid=first+h*(i+.5)
            for x in (.09,.411,.585,.91):
                _window(f,a,x*w,mid,1.41,1.64,2,.096)
            _window(f,a,w*.5,mid,1.58,1.56,2,.145)
            for p in (.411,.91):
                if a.rooms.random()<.75:
                    _ac(f,a,p*w,mid-.939,.848,False)
        for j in range(4):
            _window(f,a,w*(.125+.25*j),2.4,2.3,2.,3,.143)


def _forecourt(f,a,width,index,left,right):
    """North shops, from the door threshold to the former service lane.

    The lane and route markers are modelled by the street generator. All
    paving, planters and ramps here stay within 4.10 m of the shop line.
    """
    s=a.s
    base=.186
    r=Random(138+index)
    n=round(width/1.26)
    pitch=width/n
    # Adjacent runs share their angle bisector at both faces of the slab.
    y0,y1=-3.245,.145
    deck=[(left*y0,y0),(width-right*y0,y0),(width-right*y1,y1),(left*y1,y1)]
    a.shop_edge.append(f.xyz((*deck[0],0))[:2])
    if not right:a.shop_edge.append(f.xyz((*deck[1],0))[:2])
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(2,3,7,6)]
    if not left:faces.append((3,0,4,7))
    if not right:faces.append((1,2,6,5))
    f.mesh([(x,y,z) for z in (-.058,.186) for x,y in deck],faces,a.granite)
    # Paving joints stop precisely at the edging. The lower edge has heels
    # and grilles, and two kerb cuts centred between the raised beds.
    for j in range(1,n):
        f.box((pitch*j,-1.571,.1864),(.008,2.994,.002),a.scoria)
    for j in range(1,5):
        y=-.611*j
        lo,hi=left*y,width-right*y
        f.box(((lo+hi)*.5,y,.1866),(hi-lo-.006,.008,.002),a.scoria)
    ramps=(.065,.51,.941)
    for j in range(n):
        xx=pitch*(j+.5)
        clear=min(abs(xx-width*p) for p in ramps)<.76*pitch
        lo=pitch*j if j else left*y0
        hi=pitch*(j+1) if j<n-1 else width-right*y0
        mid=.5*(lo+hi)
        f.box((mid,-3.132,.105),(hi-lo-.012,.216,.188),a.coping)
        if not clear:
            f.box((mid,-3.217,.174),(hi-lo-.015,.067,.042),a.slate)
            f.box((mid,-3.251,.051),(hi-lo-.017,.103,.069),a.scoria)
            continue
        def strip(y):
            z=.194-(y-3.211)*.22
            return [(xx+pitch*dx,-y,max(.026,z)) for dx in (-.496,.496)]
        f.mesh(strip(3.211)+strip(3.98)+[(xx-pitch*.496,-3.211,.016),(xx+pitch*.496,-3.211,.016)],
               [(1,0,2,3),(2,0,4),(1,3,5),(3,2,4,5)],a.slate)
        for k in range(6):
            f.box((xx,-3.293-k*.108,.179-.02376*k),(pitch*.962,.019,.009),a.steel)
    for m in (.318,.702,.905):
        x=width*m
        f.box((x,-2.628,.188),(.915,.192,.005),a.dark)
        for j in range(23):
            f.box((x-.432+j*.0394,-2.626,.191),(.016,.194,.004),a.satin)
    for j,center in enumerate((.267,.757)):
        length=width*(.305 if (index+j)%2 else .332)
        g=f.local((width*center,-3.241,0))
        g.box((0,0,.117),(length-.119,.663,.235),a.scoria)
        g.box((0,0,.271),(length-.063,.618,.279),a.door)
        # Gaps between the precast sections also line up on the back.
        count=round(length/1.32)
        q=length/count
        for sign in (-1,1):
            g.box((sign*(length/2-.063),0,.34),(.126,.76,.362),a.sill)
            g.box((sign*(length/2-.067),0,.515),(.143,.78,.045),a.white)
            for k in range(count):
                x=(k+.5-count/2)*q
                g.box((x,sign*.339,.325),(q-.009,.096,.337),a.sill)
                g.box((x,sign*.334,.509),(q-.008,.119,.047),a.white)
                g.box((x,sign*.393,.234),(q-.05,.012,.014),a.wall)
        # Photographs show an unbroken hedge, trimmed well below eye level.
        cnt=max(2,round(length/.479))
        for k in range(cnt):
            x=(length-.33)*((k+.5)/cnt-.5)
            s.tree(g.xyz((x,r.uniform(-.041,.039),.389)),r.uniform(.556,.692),'bush')
        for side in (-1,1):
            g.box((side*(length/2-.083),-.389,.354),(.114,.012,.089),a.yellow)
        if index in (1,2):
            # Under-glazing strips of polished timber interrupt the stone.
            x=length*.339*(1 if j else -1)
            for u in (-.52,.52):
                g.box((x+u,.5,.333),(.106,.29,.333),a.jet)
            for u in range(3):
                g.box((x,.429+.101*u,.527),(1.682,.086,.061),a.wood)
    # Flush pull-boxes along the lane edge of the raised frontage.
    for x in (width*.186,width*.582):
        f.box((x,-2.155,.188),(.609,.442,.005),a.dark)
        f.box((x,-2.155,.191),(.551,.386,.004),a.scoria)
        for side in (-1,1):
            f.box((x+side*.196,-2.155,.194),(.043,.132,.003),a.jet)
    if index==2:
        # A few curled leaves caught along the raised beds. The centre fold
        # touches the actual deck. Keep access boxes and stone joints clear.
        leaf=Random(45867)
        brass=s.mat('华清 · 枯叶','#957035',.88,kind='plain')
        ochre=s.mat('华清 · 旧叶','#716631',.86,kind='plain')
        for frac in (.102,.158,.421,.575,.641,.882):
            for _ in range(11):
                x=width*frac+leaf.uniform(-1.062,1.147)
                y=leaf.uniform(-2.527,-1.76)
                if min(abs(x-width*u) for u in (.186,.582))<.427:continue
                if min(abs(x-pitch*round(x/pitch)),abs(y-.611*round(y/.611)))<.079:continue
                g=f.local((x,y,base),leaf.uniform(-pi,pi))
                l=leaf.uniform(.033,.066)
                q=leaf.uniform(.017,.031)
                z=leaf.uniform(.004,.017)
                m=leaf.choice((brass,ochre,ochre))
                g.mesh([(-l,0,z*.4),(-l*.37,-q,z),(.43*l,-.76*q,z*.41),
                        (l,0,z*.21),(.51*l,.63*q,z*.69),(-.298*l,.81*q,z),(0,0,0)],
                       [(6,j,(j+1)%6) for j in range(6)],m)


def _chalkboard(b,a,x,y,label,price,accent,mode=0):
    """Steel A-board with a shallow sign box, ticket card and back supports."""
    g=b.local((x,y,.186),-.47 if mode%2==0 else -.69)
    for side in (-1,1):
        for d in (-1,1):
            g.beam((side*.343,.241*d,0),(side*.343,.029*d,1.293),.049,.038,
                   a.char if mode>=1 else a.wood)
            g.box((side*.343,.241*d,.017),(.054,.055,.033),a.rubber)
        g.box((side*.343,0,.391),(.032,.342,.026),a.gold)
    g.cyl((-.39,0,1.296),(.39,0,1.296),.038,a.chrome,8)
    g.box((0,.121,.32),(.719,.05,.058),a.wood)
    g.box((0,-.183,.766),(.668,.119,1.023),a.char if mode else a.door)
    for u in (-1.,1.):
        g.box((u*.328,-.19,1.029),(.043,.246,.056),a.gold)
        g.box((u*.328,-.193,.475),(.043,.124,.059),a.gold)
    _front(g,0,-.244,.766,.609,.95,a.jet if mode==0 else a.poster)
    _front(g,0,-.248,1.093,.611,.264,accent)
    g.text(label,(0,-.262,1.098),.118,a.silk,width=min(.503,.136*len(label)),depth=.012)
    if mode==1:
        # Printed graphic of a pair of spectacles with brass bridge.
        for u in (-1.,1.):
            g.torus((u*.119,-.256,.835),(0,-1,0),.089,.013,a.char,14,4)
        g.box((0,-.257,.861),(.083,.012,.018),a.char)
    elif mode==0:
        g.cyl((.005,-.251,.835),(.005,-.255,.835),.108,a.warmled,14)
        _front(g,.005,-.258,.831,.273,.086,accent)
        for k in (-1.,1.):
            _front(g,.201*k,-.255,.832,.083,.012,a.silk)
    else:
        for i,col in enumerate((a.teal,a.bsky,accent)):
            _front(g,(i-1)*.142,-.259,.84,.127,.21,col)
            _front(g,(i-1)*.142,-.261,.869,.084,.013,a.silk)
    fixed=b.d.name.endswith(('成府路商铺 2','成府路商铺 3')) and label in ('鲜果茶','智慧生活','验光配镜','手作热饮')
    g.text(price,(0,-.265,.571),.172,a.warmled if not mode else accent,
           width=min(.506,len(price)*.113),bold=False,depth=.024 if fixed else .009)
    for j in range(3):
        _front(g,0,-.248,.327+j*.031,.437-j*.043,.009,a.silk if mode==0 else a.char)


def _cafeset(f,a,center,bright=False):
    """Compact bistro set. Two empty loop-back chairs face the round table."""
    g=f.local((center,-1.154,.186),.081 if bright else -.097)
    paint=a.green if bright else a.char
    g.cyl((0,0,.004),(0,0,.052),.219,paint,14,.179)
    g.cyl((0,0,.049),(0,0,.713),.039,paint,8)
    g.cyl((0,0,.699),(0,0,.74),.349,a.satin,24)
    g.cyl((0,0,.74),(0,0,.754),.344,a.sand if bright else a.wood,24)
    # Small folded table card.
    g.box((-.056,.168,.771),(.107,.081,.034),a.wood)
    g.box((-.056,.168,.836),(.089,.012,.104),a.poster)
    _front(g,-.056,.158,.851,.088,.036,paint)
    for side in (-1,1):
        c=g.local((side*.632,0,0),-side*pi/2+.116)
        for x in (-.132,.132):
            for y in (-.124,.124):
                c.cyl((x*1.29,y*1.29,.013),(x,y,.434),.014,paint,6)
                c.cyl((x*1.29,y*1.29,0),(x*1.29,y*1.29,.031),.018,a.rubber,6)
            c.cyl((x,.119,.334),(x*1.196,.197,.765),.014,paint,6)
        c.cyl((0,0,.423),(0,0,.448),.206,paint,14)
        c.cyl((0,0,.447),(0,0,.462),.191,a.wood,14)
        c.cyl((-.158,.199,.763),(.158,.199,.763),.022,paint,7)
        for u in range(-2,3):
            c.cyl((u*.058,.14,.443),(u*.062,.195,.76),.008,paint,5)


def _rainhood(f,a,center,width,color):
    """Bolt-on fabric awning on the shop lintel, pitched toward the street."""
    g=f.local((center,0,0))
    u=width*.5
    for side in (-1,1):
        g.beam((side*(u-.083),-.084,2.394),(side*(u-.083),-1.189,2.863),.042,.042,a.satin)
        g.beam((side*u,-.087,3.167),(side*u,-1.234,2.873),.056,.042,a.satin)
        g.face([(side*u,-.071,3.166),(side*u,-1.248,2.874),(side*u,-.071,2.874)],color)
    g.box((0,-1.259,2.824),(width,.064,.186),color)
    g.box((0,-1.295,2.778),(width,.026,.014),a.silk)
    g.box((0,-.067,3.169),(width+.21,.174,.075),a.satin)
    n=max(5,round(width/.264))
    for j in range(n):
        x0=width*(j/n-.5)
        x1=x0+width/n
        g.face([(x0,-1.261,2.891),(x1,-1.261,2.891),(x1,-.068,3.197),(x0,-.068,3.197)],
               color if j%3 or color==a.char else a.sand)
    for j in range(3):
        g.box(((j-1)*.351,-1.211,2.726),(.278,.093,.027),a.warmled)


def _eye_display(g,a,cx,w):
    """Pairs of wire frames on a three-level acrylic display."""
    q=g.local((cx,.401,.186))
    q.box((0,0,.586),(w,.401,1.153),a.scoria)
    q.box((0,-.202,1.128),(w,.036,.058),a.warmled)
    for side in (-1,1):
        q.box((side*(w*.5-.028),0,1.449),(.049,.353,.579),a.bronze)
    for row in range(3):
        z=1.168+.217*row
        q.box((0,0,z),(w,.394,.021),a.white)
        n=6
        for i in range(n):
            x=(i+.5-n*.5)*(w-.21)/n
            col=(a.gold,a.jet,a.bronze,a.char)[(i+row*2)%4]
            for side in (-1,1):
                q.torus((x+side*.043,-.114,z+.059),(0,-1,0),.031,.0039,col,9,3)
                q.beam((x+side*.076,-.111,z+.065),(x+side*.076,.033,z+.014),.006,.006,col)
            q.box((x,-.114,z+.061),(.035,.005,.006),col)
            _front(q,x,-.207,z,.105,.017,a.poster)
    q.box((0,.024,1.801),(w,.231,.063),a.bronze)
    q.box((0,-.066,1.765),(w-.057,.059,.009),a.silk)


def _convenience_cart(g,a,cx):
    f=g.local((cx,-.643,.186),-.073)
    for side in (-1,1):
        for d in (-1,1):
            x,y=side*.479,d*.232
            f.cyl((x-.023,y,.067),(x+.023,y,.067),.067,a.rubber,9)
            f.box((x,y,.595),(.041,.041,1.016),a.chrome)
        f.box((side*.479,0,1.078),(.032,.484,.033),a.chrome)
    r=Random(552)
    for j in range(2):
        z=.156+j*.453
        f.box((0,0,z),(1.071,.558,.043),a.dark)
        for k in range(3):
            x=(k-1)*.322
            f.box((x,0,z+.086),(.293,.42,.137),a.green if j else a.bsky)
            for l in range(6):
                xx=x+(l%2-.5)*.136
                yy=(l//2-1)*.119
                f.cyl((xx,yy,z+.142),(xx,yy,z+.29),.048,a.ivory if j else a.teal,7,.053)
                f.cyl((xx,yy,z+.286),(xx,yy,z+.309),.048,r.choice(a.boxes),7)
            _front(f,x,-.212,z+.092,.153,.079,a.poster)
    f.box((0,0,1.14),(.942,.078,.186),a.red)
    f.text('今日特惠',(0,-.059,1.161),.114,a.silk,width=.657,depth=.018)


def _huaqing_display(b,a,name,w,top,door,dw,fascia,fitting):
    """Details keyed to individual photographed shops on the north frontage."""
    s=a.s
    fashion=name in ('服饰精品折扣','FLOWING','EYESFASHION','RELX')
    food=name in ('鲍师傅糕点','鲜芋仙','兰熊鲜奶','瑞幸咖啡','茶百道','金色杯标','迷你站奶茶',
                  '阿甘锅盔','陈香百年卤','茶颜铺','龙井坊','沪上阿姨','鲜果茶')
    optician=name in ('精品眼镜','镜片折扣','天视明眼镜','FORMOSA OPTICAL')
    phone=name in ('华为','中国移动 5G','中国联通','5G')
    pharmacy='口腔' in name
    cx=w*(.72 if door<w*.5 else .28)
    r=Random(str(round(b.origin[0],1))+'/'+name)
    # Light centres are measured in each shop's own frame. With the earlier
    # 2-bay pitch, lamps landed inside the partition walls.
    # Keep each bay's original light fittings when a tenant changes.
    warm = (food and name!='茶百道') or name=='粉色卷帘'
    col='#ffe3ba' if fashion else '#fff2db' if pharmacy or phone or name=='美容会所' else '#ffcf90' if warm else '#ffdda6'
    p=146 if fashion or (phone and name!='中国联通') or name=='美容会所' else 131 if warm else 122
    sx=w*(.72 if fitting<w*.5 else .28)
    s.light('街铺 · 橱窗',b.xyz((sx,1.34,2.822)),col,p,.619)
    if w>5.7 or warm:
        s.light('街铺 · 橱窗泛光',b.xyz((fitting,1.576,2.826)),'#ffecce' if not warm else '#ffcf93',87,.52)
    if name=='粉色卷帘':
        # Closed shutter covers the door hardware. Retain the lamp above it.
        s.light('商业檐口 · 花池照明',b.xyz((w*.5,-.437,3.093)),'#ffd7a4',39,.251,'SPOT',
                target=b.xyz((w*.511,-1.728,.134)),cone=1.483)
        return
    # Dark steel lintel, louvred door closer, number, lintel spotlights.
    b.box((door,-.187,2.548),(dw+.082,.197,.082),a.satin)
    b.box((door+.29,-.104,2.457),(.262,.107,.079),a.char)
    b.beam((door+.21,-.169,2.455),(door-.089,-.087,2.411),.029,.025,a.chrome)
    b.box((door,-.307,2.565),(dw-.16,.053,.019),a.silk)
    b.box((door,-.182,.194),(dw+.302,.62,.018),a.slate)
    b.box((door,-.477,.199),(dw+.357,.048,.024),a.satin)
    if name in ('麦田','全时便利','茶百道','兰熊鲜奶','FLOWING','恒瑞口腔','镜片折扣','瑞幸咖啡','天视明眼镜'):
        carpet=a.coral if name in ('麦田','恒瑞口腔','天视明眼镜','全时便利') else a.char
        b.box((door,-.874,.192),(dw+.246,.744,.012),carpet)
        for side in (-1,1):
            b.box((door+side*(dw*.5+.053),-.875,.199),(.016,.68,.003),a.linen)
            b.box((door,-.874+side*.334,.199),(dw+.116,.017,.003),a.linen)
    for k in range(3):
        x=w*(k+.5)/3
        b.cyl((x,-.144,top-.038),(x,-.144,top+.018),.071,a.char,9)
        b.cyl((x,-.144,top-.041),(x,-.144,top-.038),.058,a.whiteled,9)
    # Graphic hours card and brushed push plates. Door and merchandise
    # never occupy the same plane. Glazing remains visible around the decals.
    x=door-.25*dw
    _front(b,x,.057,1.692,.263,.193,a.char if food else a.poster)
    _front(b,x,.051,1.745,.231,.049,a.silk if food else fascia)
    for j in range(3):
        _front(b,x,.047,1.685-j*.029,.199-j*.016,.008,a.silk if food else a.dark)
    if r.random()<.58:
        _front(b,door+.31*dw,.066,1.596,.187,.241,a.silk)
        for j in range(3):
            _front(b,door+.31*dw,.06,1.52+j*.071,.145,.041,(a.teal,a.bsky,fascia)[j])
    if name in ('中国移动 5G','麦田','服饰精品折扣','恒瑞口腔','FLOWING','EYESFASHION','天视明眼镜','茶百道','中国联通'):
        x=w-.243 if door<w*.5 else .248
        b.box((x,-.042,2.721),(.332,.132,.231),a.prussian)
        _front(b,x,-.116,2.739,.301,.014,a.silk)
        _front(b,x,-.116,2.703,.201,.011,a.silk)
        _front(b,x,-.116,2.669,.176,.011,a.silk)
        # Angled stainless brackets tie the light-box fascia to the awning.
        for u in (.12,w-.123):
            b.beam((u,-.039,top-.289),(u,-.251,top-.009),.043,.038,a.satin)
    if optician:
        _eye_display(b,a,cx,min(2.237,w*.367))
        for side in (-1,1):
            b.torus((cx+side*.311,-.094,2.147),(0,-1,0),.237,.025,a.goldled,16,5)
        b.box((cx,-.093,2.179),(.218,.03,.044),a.goldled)
    if name in ('服饰精品折扣','恒瑞口腔'):
        if name=='服饰精品折扣':
            # Arched white motif visible behind the street trees.
            for xc in (cx,door):
                rad=.971
                for j in range(12):
                    t0=pi*j/12
                    t1=t0+pi/12
                    b.beam((xc+rad*cos(t0),-.117,2.201+rad*sin(t0)),
                           (xc+rad*cos(t1),-.117,2.201+rad*sin(t1)),.065,.047,a.ivory)
                for side in (-1,1):
                    b.box((xc+side*rad,-.118,1.238),(.062,.063,1.984),a.ivory)
                for j in (2,4,6,8,10):
                    t=pi*j/12
                    b.beam((xc,-.117,2.238),(xc+rad*cos(t),-.117,2.199+rad*sin(t)),.027,.023,a.ivory)
        else:
            _plaque(b,w*.5,-.227,2.909,w-.262,.633,a.teal,.226)
            b.text('种植正畸  美学修复',(w*.5,-.262,2.923),.321,a.whiteled,width=4.687,depth=.032)
            b.box((cx,-.12,1.765),(.417,.072,.157),a.ice)
            b.box((cx,-.134,1.765),(.157,.071,.417),a.ice)
    if name in ('FLOWING','EYESFASHION','麦田'):
        # The white storefronts have deep, contrasting returns and downlights.
        for side in (.136,w-.13):
            b.box((side,-.143,1.686),(.205,.277,3.019),a.sill if fashion else a.wood)
        if fashion:
            b.box((w*.5,-.152,3.142),(w-.07,.451,.183),a.whitepvc)
            for k in range(4):
                x=w*(.166+.221*k)
                b.box((x,-.244,3.04),(.417,.063,.029),a.whiteled)
        else:
            for j in range(6):
                b.box((w*.5,-.278,3.356+j*.216),(w-.051,.011,.021),a.bronze)
            # Narrow slot above the illuminated letting cards.
            b.box((cx,-.017,2.156),(w*.326,.14,.067),a.satin)
            b.box((cx,-.032,2.111),(w*.32,.067,.039),a.warmled)
            _plaque(b,cx,-.049,2.289,1.693,.323,a.wood,.133)
            b.text('房屋租售',(cx,-.099,2.301),.182,a.whiteled,width=1.293,depth=.053)
    # Merchandise changes by use. Avoid putting a sign in each door.
    boards={
        '服饰精品折扣':('特惠','5 折',a.teal,2),'恒瑞口腔':('口腔护理','OPEN',a.teal,2),
        'FLOWING':('新品上市','NEW',a.coral,2),'镜片折扣':('验光配镜','50%',a.char,1),
        '天视明眼镜':('验光配镜','镜架',a.prussian,1),
        '中国联通':('智慧生活','5G',a.coral,2),'瑞幸咖啡':('生椰拿铁','9.9',a.bsky,0),
        '金色杯标':('手作热饮','12',a.red,0),'茶百道':('鲜果茶','15',a.teal,0),
        '鲜芋仙':('招牌芋圆','16',a.coral,0),'阿甘锅盔':('鲜肉锅盔','8',a.coral,0),
        'FORMOSA OPTICAL':('镜片','30%',a.char,1),'茶颜铺':('热奶茶','12',a.coral,0)}
    if name in boards:
        x=w-1.024 if door<w*.5 else .971
        farther=name in ('镜片折扣','FLOWING','恒瑞口腔','茶百道')
        _chalkboard(b,a,x,-1.47 if farther else -.843,*boards[name])
    if name in ('茶百道','瑞幸咖啡','鲜芋仙','茶颜铺'):
        # One table and two chairs clear of passage, behind the planting.
        if w>=5.96:
            seat=w-2.412 if door<w*.5 else 2.416
            _cafeset(b,a,seat,name=='茶百道')
    if name in ('鲜果茶','全时便利','阿甘锅盔','陈香百年卤','迷你站奶茶'):
        _rainhood(b,a,cx,w*.426,a.green if food and name!='阿甘锅盔' else a.coral)
    if name in ('全时便利','鲜果茶','百味鸡'):
        _convenience_cart(b,a,cx+.39)
    if food:
        for i in range(3):
            x=cx+.33*(i-1)
            b.cyl((x,.524,2.656),(x,.524,top),.008,a.jet,5)
            b.cyl((x,.524,2.521),(x,.524,2.696),.134,a.bronze,12,.043)
            b.cyl((x,.524,2.511),(x,.524,2.527),.127,a.whiteled,11)
        # Behind-glass dispenser, paper cups and the little LED price panel.
        if name in ('鲜果茶','金色杯标','迷你站奶茶','茶百道','茶颜铺','沪上阿姨'):
            b.box((cx,.592,1.961),(.801,.31,.423),a.char)
            _front(b,cx,.432,1.959,.719,.331,a.silk)
            for j in range(3):
                x=cx+(j-1)*.233
                _front(b,x,.424,1.961,.183,.239,(a.coral,a.yellow,a.teal)[j])
                b.cyl((x,1.0,1.603),(x,1.0,1.901),.063,a.ivory,8,.087)
                _front(b,x,.919,1.721,.086,.084,a.coral)
            for xx in (cx-.328,cx+.328):
                b.box((xx,.597,1.404),(.036,.054,.754),a.satin)
    if name in ('华为','中国移动 5G','麦田','EYESFASHION','中国联通','天视明眼镜','迷你站奶茶','沪上阿姨'):
        x=w-.471 if fitting<w*.5 else .443
        g=b.local((x,-.523,.186))
        g.cyl((0,0,.001),(0,0,.452),.179,a.scoria,12,.227)
        g.cyl((0,0,.436),(0,0,.481),.237,a.bronze,12)
        g.cyl((0,0,.478),(0,0,.485),.214,a.door,10)
        height=.5663578323224651 if name=='中国联通' else r.uniform(.531,.723)
        s.tree(g.xyz((0,0,.478)),height,'bush')
    if name in ('中国移动 5G','EYESFASHION','中国联通','麦田'):
        # A compact downlight throws warm spill onto the actual paving.
        sp=b.xyz((w*.5,-.437,3.093))
        s.light('商业檐口 · 花池照明',sp,'#ffd7a4',39,.251,'SPOT',
                target=b.xyz((w*.511,-1.728,.134)),cone=1.483)


def _huaqing(s,a):
    # Structures with equal floor plans are linked instances, individually
    # editable in Blender via Make Single User. Ground-floor shops are unique.
    for j,(levels,rose) in enumerate(((18,a.rose),(18,a.rose2),(17,a.rose3))):
        b=s.batch('华清嘉园 · 塔楼标准层 '+str(j+1),proto='wdk_hq_'+str(j))
        _housing_shell(b,a,levels,rose,j)
    for closed in (True,False):
        _housing_base(s.batch('华清嘉园 · 塔楼基座',proto='wdk_hq_base'+str(int(closed))),a,closed)
    # origin is north-east top corner of the mapped building.
    poses=[
        (1046110184,-26.27,-94.34,.049,0),
        (1046110185,-76.41,-85.13,.044,1),
        (1046110186,-136.48,-89.94,.043,0),
        (1046110187,-194.15,-91.31,.043,1),
        (1046110181,-76.35,-180.42,.045,2),
        (1046110182,-10.62,-184.92,.041,0),
        (1046110183,-.31,-278.79,.05,1),
        (1011154323,-177.34,-226.65,.041,0),
        (1011154324,-125.59,-234.42,.037,2),
        (1011154325,-58.11,-286.12,.05,1),
    ]
    for j,(way,x,y,t,k) in enumerate(poses):
        s.skip(way)
        s.instance('wdk_hq_'+str(k),(x,y,0),pi+t,name='华清嘉园 · '+str(way)+' 高层')
        s.instance('wdk_hq_base'+str(int(j>3)),(x,y,0),pi+t,name='华清嘉园 · '+str(way)+' 基座')
        s.block([(x-cos(t)*u+sin(t)*v,y-sin(t)*u-cos(t)*v) for u,v in _HOUSE_PLATE],.9)
    signs = s.batch('华清嘉园 · 竖向标识与单元牌')
    for j in (0,5):
        _,x,y,t,_=poses[j]
        f=signs.local((x,y,0),pi+t).local((6.47,35.31,0),-pi/2)
        _plaque(f,7.596,-.316,37.64,2.469,11.893,a.rose2,.366)
        for i,ch in enumerate('华清嘉园'):
            f.text(ch,(7.596,-.508,42.2-i*3.04),2.23,a.ivory,width=2.22,depth=.2)
    # Two lower wings and the black-clad interstitial podium near the gym.
    for j,(x,y,w,h,t) in enumerate([(-58.7,-86.23,18.16,14,.05),(-170.02,-91.03,24.66,14,.037)]):
        b=s.batch('华清嘉园 · 临街错层 '+str(j+1)).local((x,y,0),pi+t)
        _huaqing_link(b,a,w,h)
        _block(s,b,_rect(0,0,w,11.11))
    # Built-up end of first apartment podium lies in front of the offset tower.
    c=s.batch('华清嘉园 · 眼镜城与二层裙房')
    shell=[(-26.78,-94.59),(-25.79,-89.07),(-29.63,-82.1),(-60.0,-83.68),(-59.11,-95.05)]
    c.prism(shell,4.57,8.67,a.brown)
    _block(s,c,shell)
    _grid(c.local((-29.63,-82.1,5.16),pi+.052),a,29.91,2.33,20,1,a.eclipse)
    c.box((-44.51,-88.06,8.66),(29.67,11.94,.316),a.dark,.05)
    badge=c.local((-29.63,-82.1,0),pi+.052)
    _plaque(badge,16.923,-.202,6.49,9.613,1.541,a.char,.271)
    badge.text('宝岛眼镜',(16.923,-.362,6.49),1.012,a.gold,width=8.09,depth=.164)
    # The podium turns into Caijing East Road rather than ending at the last
    # north-facing bay. Glazing follows the two oblique roof edges.
    for p,q in _edges(shell)[:2]:
        g,w=_outward(c,p,q)
        _grid(g.local((.143,-.094,5.137)),a,w-.286,2.56,max(3,round(w/1.26)),1,a.grey,a.bronze)
        g.box((w/2,-.067,8.589),(w+.308,.641,.226),a.dark)
        g.box((w/2,-.099,5.014),(w+.215,.438,.191),a.cool)
    side=[(-26.79,-94.89),(-25.73,-89.04),(-28.13,-79.13)]
    skirt=side[:2]+[(-27.51,-81.36)]
    c.prism(skirt+[(-28.13,-82.36),(-35.42,-82.95),(-35.61,-95.99)],-.041,4.585,a.scoria)
    for j,(p,q) in enumerate(_edges(skirt)[:2]):
        g,w=_outward(c,p,q)
        _grid(g.local((.073,-.122,.473)),a,w-.159,2.687,max(3,round(w/1.117)),2,a.eclipse,a.satin,.073)
        if j==0:
            _plaque(g,w/2,-.228,3.789,w+.196,1.109,a.cream,.452)
            g.text('眼镜验配',(w/2,-.338,3.837),.557,a.char,width=3.547,depth=.097)
            for x in (w*.19,w*.81):
                g.box((x,-.184,2.24),(.238,.213,4.29),a.satin)
        else:
            _plaque(g,w/2,-.316,3.817,w+.146,1.297,a.prussian,.511)
            g.text('LUSH',(w/2,-.462,3.824),.618,a.whiteled,width=3.13,depth=.149)
            for x in (w*.316,w*.622):
                g.box((x,-.29,1.731),(.087,.071,2.846),a.satin)
            for x in (w*.44,w*.49):
                g.box((x,-.349,1.499),(.049,.084,.813),a.chrome)
            g.box((w*.477,-.733,.171),(3.611,1.451,.343),a.granite)
            g.box((w*.477,-1.321,.082),(4.161,1.152,.221),a.scoria)
            g.box((w*.477,-.674,3.114),(3.331,1.587,.133),a.steel)
            _plaque(g,w*.77,-.286,1.857,1.108,1.511,a.poster,.187)
            _front(g,w*.77,-.293,2.19,1.048,.668,a.orange)
            for l in range(4):_front(g,w*.77,-.297,1.21+.171*l,.753,.068,a.char)
        g.box((w/2,-.251,4.482),(w+.248,.743,.187),a.dark)
    # Side face of the bakery, where the oblique wall meets the main street.
    end,w=_outward(c,(-27.929,-83.762),(-28.13,-79.13))
    _grid(end.local((.166,-.063,.341)),a,w-.332,2.796,3,2,a.grey,a.satin)
    end.box((w*.5,-.168,3.995),(w+.169,.441,1.35),a.dark)
    for x in (.141,w-.134):
        end.box((x,-.093,1.649),(.231,.304,3.197),a.steel)
    end.cyl((w*.766,-.393,4.029),(w*.766,-.455,4.029),.437,a.goldled,16)
    end.cyl((w*.766,-.458,4.029),(w*.766,-.471,4.029),.343,a.coral,16)
    end.text('鲍',(w*.766,-.539,4.036),.421,a.whiteled,width=.408,depth=.067)
    b=c.local((-109.55,-86.22,0),pi+.049)
    b.box((13.73,6.23,5.79),(27.41,12.44,11.55),a.scoria)
    _block(s,b,_rect(0,0,27.41,12.43))
    _grid(b.local((.27,0,5.02)),a,26.95,5.97,15,2,a.eclipse,a.char,.16)
    for i in range(78):
        length=5.978 if i<32 else 3.17
        b.box((.18+.351*i,-.214,11.535-length*.5),(.121,.31,length),a.char)
    for x in (4.11,8.48,12.76,16.9,21.21,25.24):
        b.box((x,-.393,8.371),(.103,.109,5.977),a.satin)
    for z in (5.437,8.573,11.532):
        b.box((13.74,-.419,z),(27.445,.164,.125),a.bronze)
    _plaque(b,6.136,-.431,10.03,9.144,1.348,a.char,.365)
    b.text('华清健身俱乐部',(6.136,-.55,10.03),.683,a.silk,width=8.324,depth=.133)
    for i,(label,mat) in enumerate((('健 身',a.prussian),('瑜 伽',a.red),('羽 毛 球',a.teal),
                                     ('动 感',a.indigo),('舞 蹈',a.coral))):
        x=13.209+2.945*i
        _plaque(b,x,-.621,10.01,2.486,2.125,a.ivory,.297)
        _front(b,x,-.642,10.003,2.219,1.941,a.poster if i!=1 else mat)
        b.cyl((x,-.662,10.289),(x,-.712,10.289),.426,mat if i!=1 else a.silk,12)
        b.box((x,-.722,10.286),(.556,.031,.113),a.silk if i!=1 else a.char,.19)
        b.text(label,(x,-.702,9.467),.251,mat if i!=1 else a.silk,width=1.414,depth=.063)
    # The shop alignment follows the road, independently of the upper setbacks.
    # Each opening has a three-dimensional interior, a canopy and projecting text.
    runs=[
        (-28.13,-79.13,-74.86,-81.03,[
            (7.2,'鲍师傅糕点',3),(5.9,'鲜芋仙',2),(5.6,'兰熊鲜奶',5),
            (7.7,'FORMOSA OPTICAL',3),(6.7,'精品眼镜',0),(5.2,'瑞幸咖啡',4),
            (5.6,'鲜果茶',7),(4.7,'华清口腔',5)]),
        (-74.86,-81.03,-130.34,-83.67,[
            (7.8,'华为',2,'HUAWEI'),(6.6,'中国移动 5G',4),(6.2,'麦田',7,'M A I T I A N'),
            (6.5,'服饰精品折扣',11,'L A D Y   L U C K'),(6.8,'恒瑞口腔',11),(6.5,'FLOWING',5,'服 饰  ·  设 计'),
            (6.2,'EYESFASHION',5,'爱 诗 风 尚'),(6.7,'茶百道',0)]),
        (-130.34,-83.67,-172.63,-85.75,[
            (6.0,'中国联通',1),(6.8,'天视明眼镜',5),(7.4,'粉色卷帘',3),
            (6.2,'美容会所',13),(4.1,'金色杯标',10),(6.5,'百味鸡',2),(4.9,'迷你站奶茶',0)]),
        (-172.63,-85.75,-227.64,-87.6,[
            (7.7,'RELX',0),(6.4,'瑞幸咖啡',4),(4.6,'阿甘锅盔',9),
            (7.3,'陈香百年卤',0),(4.6,'茶颜铺',2),(3.9,'龙井坊',7),
            (6.0,'沪上阿姨',2),(7.,'我爱我家',10),(7.,'中国银行',4),(4.3,'5G',4)])
    ]
    angles=[atan2(y2-y1,x2-x1) for x1,y1,x2,y2,_ in runs]
    mitres=[0]+[math.tan(.5*(v-u)) for u,v in zip(angles,angles[1:])]+[0]
    a.shop_edge=[]
    for idx,(x1,y1,x2,y2,shops) in enumerate(runs):
        b=s.batch('华清嘉园 · 成府路商铺 '+str(idx+1))
        f,w=_outward(b,(x1,y1),(x2,y2))
        _row(f,a,w,shops,4.69,promenade=True,
             floor_ends=(max(0,mitres[idx]),max(0,mitres[idx+1])))
        f.box((w*.5,3.59,4.61),(w,7.1,.27),a.mortar)
        f.box((w*.5,3.86,2.31),(w,2.14,4.42),a.brown)
        _block(s,f,_rect(0,-.62,w,6.42))
        _forecourt(f,a,w,idx,mitres[idx],mitres[idx+1])
    # Fill the gap between the shops and the staggered upper floor of the corner.
    c.box((-44.91,-87.23,2.32),(29.62,10.25,4.53),a.brown,.046)
    s.skip(1149736790)
    # Electrical cabinets, meter doors, eaves and condensate stacks are visible
    # on the blind return of the tower from the northern pedestrian crossing.
    g,w=_outward(c,(-25.687,-105.9),(-26.25,-94.498))
    for j in range(2):
        x=1.829+j*6.616
        _plaque(g,x,-.348,1.246,1.51,2.29,a.satin,.41)
        _front(g,x,-.357,1.265,1.322,2.01,a.dark)
        for k in range(12):
            g.box((x,-.367,.431+k*.143),(1.294,.129,.072),a.steel)
    g.box((w*.5,-.336,3.903),(w,.438,.117),a.cream)
    # North gate pylons, without blocking the mapped north drive.
    g=s.batch('华清嘉园 · 北门').local((-234.03,-95.76,0),pi+.043)
    for x in (-5.34,4.82):
        g.box((x,0,2.51),(.79,2.43,5.31),a.brown)
        g.box((x,0,4.98),(1.11,2.66,.37),a.scoria)
        g.box((x,-1.25,2.31),(.59,.11,2.51),a.gold)
    g.box((0,0,5.61),(11.2,2.77,1.31),a.scoria)
    g.box((0,0,6.36),(11.87,3.32,.25),a.cream)
    g.text('华 清 嘉 园',(0,-1.51,5.64),.882,a.goldled,width=5.48,depth=.13)
    # Reserve only pylons so the roadway remains continuous.
    for x in (-5.34,4.82):
        _block(s,g,_rect(x-.52,-1.27,1.02,2.51))
    _huaqing_east(s,a)


def _huaqing_east(s,a):
    """East gate, bookstore/café frontage and small premises on Caijing East Rd."""
    b=s.batch('华清嘉园 · 东侧里巷')
    f,l=_outward(b,(-12.8,-176.5),(-24.48,-108.98))
    # Set back from the sidewalk and from the low part of the first tower.
    l=48.29
    _block(s,f,_rect(0,-.22,l,10.91))
    f.box((l/2,6.91,4.98),(l,8.08,10.),a.scoria)
    f.box((l/2,4.98,7.03),(l,10.,6.04),a.white)
    _row(f,a,l,[(8,'SENSATION',0),(9,'小酒馆',3),(8,'青禾食堂',8),
                (9,'Global',1,'WAREHOUSE'),(6,'荒野咖啡',7),(8,'The Bridge',0)],4.21)
    for j in range(12):
        for k in range(2):
            _window(f,a,2.01+4.02*j,5.61+k*2.89,2.88,1.89,3,.114)
    _plaque(f,37.21,-.135,9.771,6.016,1.064,a.ivory,.229)
    f.text('The Bridge',(37.21,-.219,9.78),.83,a.jet,width=5.43,depth=.095)
    # Terrace railings and dark red café surrounds measured from the road.
    for j in range(7):
        x=2.07+j*4.02
        _plaque(f,x,-.175,7.056,3.45,.249,a.bronze,.381)
        for dx in (-1.541,1.541):
            f.box((x+dx,-.184,7.061),(.19,.328,5.292),a.bronze)
        if j%2==0:
            f.box((x,-.169,10.051),(.138,.521,.221),a.jet)
            f.box((x,-.467,9.983),(.194,.129,.107),a.silk)
    f.box((29.577,-.522,3.132),(8.98,1.281,.211),a.red)
    for x in (25.571,33.719):
        f.box((x,-.622,2.088),(.247,.34,4.046),a.coral)
    f.box((29.577,-.899,4.425),(8.074,.133,.641),a.coral)
    f.text('WAREHOUSE',(29.577,-1.018,4.437),.421,a.silk,width=4.66,depth=.065)
    _plant(f,a,34.259,-1.771,5.849,1.216,.49)
    _plant(f,a,13.376,-1.113,11.344,1.264,.52)
    # Enclose the north end of the side wing.
    g=f.local((l,0,0),pi/2)
    for i in range(3):
        _grid(g.local((.171,-.111,.81+i*3.072)),a,9.713,2.298,6,1,a.grey,a.dark)
    g.box((4.972,-.207,3.487),(9.919,.56,.597),a.char)
    g.text('餐厅',(4.453,-.558,3.49),.384,a.whiteled,width=1.369,depth=.063)
    for i in range(3):
        _ac(g,a,1.821+i*2.824,6.317,1.122,True)
    for i in (2,10,19,27,35,43):
        f.box((i,4.21,11.26),(.43,8.23,2.43),a.white)
        f.box((i+1.87,4.12,12.55),(4.2,8.63,.41),a.white)
    for k in range(3):
        f.box((l*.5,.14,10.49+.31*k),(l,.098,.066),a.dark)
    # Return to the service lane with smaller windows, vents and a service stair.
    rear=f.local((l,10.969,0),pi)
    for k in range(13):
        x=(k+.5)*l/13
        for z in (2.436,5.964,8.791):
            if k in (3,7,10) and z==2.436:continue
            _plaque(rear,x,-.083,z,1.881,1.422,a.satin,.173)
            _front(rear,x,-.101,z,1.748,1.292,a.window,.281+(k%4)*.091)
            rear.box((x,-.116,z),(.055,.078,1.317),a.satin)
            rear.box((x,-.152,z-.674),(1.96,.29,.094),a.coping)
        if k in (3,7,10):
            _plaque(rear,x,-.121,1.348,1.976,2.604,a.char,.128)
            _front(rear,x,-.127,1.341,1.833,2.471,a.steel)
            rear.box((x,-.742,2.882),(2.572,1.659,.193),a.scoria)
            rear.box((x,-.54,.081),(2.173,1.366,.197),a.coping)
        if k%2==1:
            rear.cyl((x+1.468,-.151,.227),(x+1.468,-.151,9.875),.062,a.oxide,7)
            _hood(f.local((0,0,10.053)),a,x,9.482,1.441,1.172,1.073)
    _services(f.local((0,0,10.058)),a,[(2.248,8.983),(46.136,8.983)],.136,.336)
    south=s.batch('华清嘉园 · 东门与社区服务')
    f,l=_outward(south,(-5.71,-220.34),(-11.78,-186.05))
    _row(f,a,l,[(6,'自助餐厅',6),(7,'PROPAGANDA',0),(7,'La Bamba',3),
                (8,'便利超市',1),(6,'STEPS',0)],4.51,False)
    f.box((l/2,4.06,2.36),(l,2.83,4.57),a.brown)
    _block(s,f,_rect(0,-.12,l,5.36))
    rear=f.local((l,5.472,0),pi)
    for i in range(9):
        x=l*(i+.5)/9
        if i%4==1:
            _plaque(rear,x,-.109,1.591,2.181,2.875,a.char,.122)
            _front(rear,x,-.125,1.571,2.012,2.715,a.satin)
            rear.box((x,-.839,3.151),(2.677,1.78,.154),a.mortar)
        else:
            _plaque(rear,x,-.094,2.52,2.114,1.51,a.sill,.117)
            _front(rear,x,-.104,2.51,1.94,1.331,a.grey,.318)
            for k in range(3):rear.box((x+(k-1)*.52,-.126,2.495),(.048,.12,1.39),a.steel)
        if i%2==1:
            _hood(f.local((0,0,4.62)),a,x,4.01,1.213,1.166,1.071)
    x,y=-9.61,-224.52
    south.box((x,y,1.46),(3.22,2.43,2.86),a.cream,.168)
    south.box((x,y,2.14),(3.32,2.48,1.27),a.grey,.168)
    south.box((x,y,3.04),(3.94,3.16,.297),a.scoria,.168)
    s.block(_rect(x-1.94,y-1.44,3.88,2.88))


def _club_corner(b,a,w):
    """The two-tier chamfer photographed on the southwest-facing approach.

    The entrance is recessed beneath a projecting continuous glazed upper
    floor. The white shop fascia, transom, floor rise, stair and railings
    follow street views. Tenancies and interiors are approximate.
    """
    h=.544
    b.box((w*.5,2.169,3.17),(w,1.79,6.48),a.dark)
    b.box((w*.5,.854,5.12),(w+.17,4.,2.89),a.char)
    b.box((w*.5,.325,3.667),(w+.34,3.76,.195),a.soffit)
    for z,d,m in [(3.671,1.69,a.satin),(3.827,1.64,a.sill),(6.42,1.68,a.steel),(6.73,2.17,a.cool)]:
        b.box((w*.5,1.-d*.5,z),(w+.42,d+2.19,.156),m)
    _grid(b.local((.057,-1.247,3.884)),a,w-.114,2.535,12,2,a.eclipse,a.dark,.073)
    for z in (6.517,6.611,6.705):
        b.box((w*.5,-1.736,z),(w+.332,.154,.052),a.steel)
    for q in (-.094,w+.094):
        b.box((q,.846,5.153),(.116,4.227,2.547),a.satin)
    b.text('华清商务会馆',(w*.50,-1.422,5.412),.799,a.whiteled,width=6.414,depth=.112)
    for z in (4.051,4.229,4.656):
        b.cyl((.076,-1.581,z),(w-.076,-1.581,z),.024,a.steel,8)
    for j in range(13):
        x=.089+(w-.178)*j/12.
        b.cyl((x,-1.581,3.784),(x,-1.581,4.67),.032,a.steel,9)
    # Recessed entry. The merchant bays left and right are separately framed.
    for i in range(5):
        z=h+.311+i*.602
        for x,width in ((.326,.652),(5.96,2.036),(15.32,1.938),(w-.417,.834)):
            b.box((x,.652,z),(width,1.41,.59),a.sill)
    for j,(x,width) in enumerate([(.647,4.311),(6.988,7.374),(16.278,4.184)]):
        f=b.local((x,.025,h))
        f.box((width*.5,1.204,1.401),(width,.109,2.81),a.wood if j else a.bronze)
        for z in (.443,1.039,1.635,2.231):
            f.box((width*.5,.918,z),(width-.07,.462,.048),a.satin)
            f.box((width*.5,.694,z-.018),(width-.09,.029,.019),a.warmled)
            if j==2:
                for k in range(19):
                    u=.196+k*.209
                    f.cyl((u,.846,z+.022),(u,.846,z+.233),.056,a.green if k%3 else a.coral,9)
                    f.cyl((u,.846,z+.229),(u,.846,z+.335),.022,a.bronze,8)
                    f.cyl((u,.846,z+.085),(u,.846,z+.174),.057,a.cream if k%5 else a.linen,9)
            if j==0:
                for k in range(8):
                    f.box((.359+k*.511,.838,z+.157),(.392,.234,.268),
                          [a.cream,a.rust,a.gold,a.indigo,a.coral][(k+int(z*2))%5])
        if j==1:
            f.box((width*.5,.691,1.372),(width*.51,.875,2.73),a.dark)
            f.box((width*.5,.235,1.428),(width*.363,.045,2.331),a.eclipse)
            f.box((width*.5,.199,1.50),(.053,.067,2.417),a.steel)
        span=width/(6 if j==1 else 4)
        for t in range(6 if j==1 else 4):
            x1=t*span
            _front(f,x1+span*.5,-.012,1.33,span-.031,2.619,a.clear)
            f.box((x1,-.053,1.369),(.081,.113,2.722),a.whitepvc)
            for z in (.079,2.261,2.642):f.box((x1+span*.5,-.061,z),(span-.006,.09,.067),a.steel)
            if abs(x1+span*.5-width*.5)<span:
                u=x1+span*.5+(.37 if x1+span*.5<width*.5 else -.37)
                f.cyl((u,-.184,.72),(u,-.184,1.614),.028,a.chrome,9)
                for z in (.801,1.516):f.cyl((u,-.187,z),(u,.0,z),.023,a.chrome,8)
            else:
                f.box((x1+span*.5,-.077,.845),(span-.024,.027,.117),a.satin)
        f.box((width,-.054,1.362),(.083,.116,2.709),a.steel)
        if j==1:
            _plaque(f,width*.5,-.164,2.695,2.793,.507,a.char,.193)
            f.text('华 清 商 务',(width*.5,-.183,2.691),.233,a.silk,width=2.124,depth=.021)
        elif j==0:
            _plaque(f,width*.5,-.156,2.628,width,.56,a.bronze,.21)
            f.text('便 民 服 务',(width*.5,-.182,2.619),.323,a.goldled,width=2.632,depth=.022)
        else:
            _plaque(f,width*.5,-.166,2.576,width,.75,a.poster,.215)
            f.text('CHEERS',(width*.283,-.211,2.581),.263,a.jet,width=1.864,depth=.017)
            f.cyl((width*.62,-.158,2.581),(width*.62,-.213,2.581),.34,a.coral,28)
            f.text('齐 饮',(width*.84,-.21,2.58),.245,a.coral,width=.86,depth=.02)
        f.box((width*.5,.442,2.914),(width*.824,.527,.076),a.poster)
    for x in (5.918,15.348):
        _front(b,x,-.081,2.27,.253,.318,a.steel)
        _front(b,x,-.093,2.32,.161,.107,a.bsky)
    # Longitudinal ramp under the canopy, plus short flights on the sides.
    b.box((w*.5,.313,.25),(w,2.45,.588),a.granite)
    for end in (.026,w-.026):
        b.box((end,1.35,1.83),(.041,2.744,3.493),a.soffit)
    for a0,a1 in [(.085,3.145),(10.201,w-.073)]:
        for j in range(4):
            top=.544-j*.139
            y=-1.0885-j*.353
            b.box(((a0+a1)/2,y,(top-.065)/2),(a1-a0,.353,top+.065),a.coping)
            b.box(((a0+a1)/2,y-.14,top+.0038),(a1-a0-.08,.047,.0076),a.polished)
    x0,x1=3.145,10.201
    def ramp(x):return -.017+(h+.017)*(x-x0)/(x1-x0)
    pts=[(x,y,ramp(x)) for x,y in [(x0,-2.335),(x1,-2.335),(x1,-.902),(x0,-.902)]]
    b.mesh(pts+[(x,y,-.059) for x,y,z in pts],[(0,1,2,3),(0,4,5,1),(3,2,6,7),(2,1,5,6)],a.granite)
    for y in (-2.284,-1.043):
        for k in range(8):
            x=x0+.093+(x1-x0-.185)*k/7
            z=ramp(x)
            b.cyl((x,y,z),(x,y,z+.958),.029,a.satin,8)
            b.cyl((x,y,z),(x,y,z+.118),.063,a.steel,9)
        for z in (.526,.947):b.cyl((x0,y,ramp(x0)+z),(x1,y,ramp(x1)+z),.033,a.chrome,10)
    for q in (10.289,16.097,w-.111):
        for y,z in ((-2.303,.034),(-1.588,.276),(-.968,.517)):
            b.cyl((q,y,z),(q,y,1.029+.574*(y+2.399)/1.527),.035,a.steel,9)
        for z in (.539,.957):b.cyl((q,-2.399,z+.072),(q,-.872,z+.646),.037,a.chrome,11)
    prev=a.rooms.getstate()
    for x in (5.72,15.411):_ac(b,a,x,.91,.948,False)
    a.rooms.setstate(prev)
    for j in range(10):
        x=(j+.5)*w/10
        b.box((x,-.716,3.557),(1.12,.085,.041),a.silk)
    for x in (2.21,7.25,13.12,18.44):
        a.s.light('华清会馆 · 门廊灯',b.xyz((x,-.957,3.423)),'#ffe5c8',38,.36,
                  'SPOT',b.xyz((x,-1.312,.521)),1.91)


def _huaqing_commercial(s,a):
    """Orange stepped block opposite Yuan Dian, north-west chamfer and shops."""
    s.skip(33457779)
    b=s.batch('华清商务会馆 · 外墙及空调机组')
    ring=[(-320,-134),(-298,-133),(-298.54,-114.0),(-240.82,-111.27),
          (-241.85,-93.13),(-311.06,-96.34),(-320.68,-111.44)]
    _block(s,b,ring,.6)
    b.prism(ring,-.04,6.81,a.brown)
    b.prism(ring,6.8,38.07,a.rust)
    b.prism(ring,38.07,41.54,a.wall)
    b.prism(ring,41.54,41.72,a.mortar)
    for i,(p,q) in enumerate(_edges(ring)):
        f,w = _outward(b,p,q)
        n = max(1,round(w/7.24))
        u = w/n
        for z in (6.78,37.89,41.59):
            f.box((w*.5,-.19,z),(w+.34,.62,.27),a.sill)
        if i!=4:
            _grid(f.local((.16,-.16,.42)),a,w-.32,5.19,max(3,n*4),2,a.eclipse)
        for k in range(n):
            x=(k+.5)*u
            _plaque(f,x,-.104,22.36,u*.68,31.03,a.cream,.16)
            for j in range(11):
                z=8.12+j*2.847
                _window(f,a,x,z,u*.647,2.12,4,.171)
                if a.rng.random()<.74:
                    _ac(f,a,x+u*(.382 if j%3 else -.376),z-.68,.97,i in (4,5))
            _window(f,a,x,39.65,u*.82,2.44,4,.26)
        if i in (4,5,6):
            f.box((w/2,-1.28,42.39),(w+1.12,3.75,.42),a.scoria)
            for k in range(n+1):
                f.box((u*k,-1.05,40.97),(.31,2.16,2.21),a.dark)
    _roofplant(b.local((0,0,41.69)),a,-304.,-104.7,9.02,5.9,2.53)
    _roofplant(b.local((0,0,41.69)),a,-288.6,-103.44,7.11,3.71,2.19)
    b.box((-261.47,-102.16,43.74),(13.15,10.13,4.02),a.scoria,.044)
    b.box((-261.47,-102.16,45.84),(13.78,10.45,.19),a.coping,.044)
    c=s.batch('华清商务会馆 · 北侧商业')
    f,l=_outward(c,(-241.94,-89.57),(-311.09,-92.74))
    _row(f,a,l,[(6.6,'水平有限',0),(5.63,'比格披萨',1),(8.64,'汉堡王',14),
                (8.35,'一品三笑',2),(7.59,'庆丰包子铺',2),(8.01,'永和大王',2),
                (9.42,'麦当劳',0),(8.46,'品奇',8),(6.51,'我爱我家',10)],4.21)
    f.box((l*.5,1.75,5.39),(l,3.44,2.48),a.char)
    _grid(f.local((.061,-.026,4.21)),a,l-.12,2.43,43,1,a.grey,a.dark)
    f.box((l*.5,1.69,6.72),(l+.07,4.08,.32),a.dark)
    # An old street tree is just 21 cm from this step. Notch the stair
    # in plan so its paving, soil and edging meet without burying the trunk.
    a.club_edge=[f.xyz((x,-2.775,0))[:2] for x in (0,l)]
    a.club_angle=f.a
    x,y=56.11727,-2.98298
    a.club_tree=f.xyz((x,y,0))[:2]
    f.prism([(0,-2.775),(x-.79,-2.775),(x-.79,y+.79),(x+.79,y+.79),
             (x+.79,-2.775),(l,-2.775),(l,3.315),(0,3.315)],-.034,.1855,a.granite)
    _plaque(f,47.12,-.751,3.63,2.05,2.01,a.red,.62)
    f.text('M',(47.12,-.884,3.64),1.32,a.goldled,width=1.49,depth=.11)
    _block(s,f,_rect(0,-1.21,l,5.42))
    corner,d=_outward(c,(-311.16,-92.74),(-323.12,-110.42))
    _club_corner(corner,a,d)
    _block(s,corner,_rect(0,-.51,d,3.46))
    lot=s.batch('华清嘉园 · 内院地面停车')
    pads=_rect(-213.78,-215.1,21.08,5.48)
    lot.prism(pads,-.041,.033,a.mortar)
    _block(s,lot,pads)
    for j in range(7):
        x=-211.8+3.46*j
        lot.box((x-1.73,-212.31,.039),(.094,5.331,.009),a.ivory)
        if j==6:break
        for side in (-.8,.8):
            lot.box((x+side,-210.48,.114),(.69,.24,.166),a.jet)
            lot.box((x+side,-210.48,.211),(.413,.243,.035),a.yellow)
        if j==3:continue
        s.car((x,-212.24,.033),pi/2+a.rng.uniform(-.11,.11))


def _elevation(b,a,p,q,floors,spacing=3.25,start=.34,style=0):
    """Ventilated side and yard elevations with masonry piers and sill bands."""
    f,w=_outward(b,p,q)
    n=max(1,round(w/(3.8 if style==0 else 5.65)))
    u=w/n
    for j in range(floors):
        z=start+(j+.51)*spacing
        for k in range(n):
            x=(k+.5)*u
            if style:
                _window(f,a,x,z,u*.86,spacing*.65,4,.093)
            else:
                _window(f,a,x,z,u*.54,spacing*.54,2,.093)
            if a.rng.random()<.141:
                _ac(f,a,x+u*.30,z-spacing*.342,.855,False)
        f.box((w/2,-.072,start+(j+1)*spacing),(w+.14,.265,.154),a.sill)
    if w>8:
        for x in (.59,w-.57):
            f.cyl((x,-.17,start),(x,-.17,start+floors*spacing),.083,a.coping,8)


def _dongyuan(s,a):
    """The angled white metal building at the north-west of the intersection."""
    s.skip(339161809)
    b=s.batch('东源大厦 · 转角玻璃和门头')
    outline=[(-69.16,-24.02),(-50.16,-23.62),(-31.48,-5.73),
             (-31.82,11.65),(-58.72,11.18),(-69.69,1.32)]
    _block(s,b,outline,1.)
    b.prism(outline,4.45,24.84,a.white)
    b.prism([(-66.38,-20.96),(-51.21,-20.75),(-34.49,-4.78),
             (-34.48,10.92),(-58.21,10.52),(-66.72,1.07)],-.028,4.61,a.brick)
    for i,(p,q) in enumerate(_edges(outline)):
        f,w=_outward(b,p,q)
        if i in (0,2):
            if i==0:
                _row(f,a,w,[(8.9,'KFC',1),(10.1,'肯德基',8)],4.51)
                lines=['芝遇 · 私房菜','羊八碗  现切涮羊肉','安妮意大利餐厅','金谷园饺子馆','必胜客']
            else:
                _row(f,a,w,[(8.9,'TOUS les JOURS',6),(8.2,'木北造型',0,'H A I R D R E S S I N G')],4.51)
                # East storefronts, with a short bakery return on the bevel.
                tw=8.9*w/17.1
                for x0,x1 in ((.104,tw-.092),(tw+.096,w-.121)):
                    for z in (3.221,4.371):
                        f.box(((x0+x1)*.5,-.287,z),(x1-x0,.024,.023),a.cool)
                    for x in (x0,x1):
                        f.box((x,-.289,3.796),(.023,.028,1.173),a.cool)
                for x in (.125,tw-.127):
                    f.box((x,-.122,1.619),(.219,.268,2.924),a.green)
                _plaque(f,.442,-1.216,3.824,.874,1.441,a.green,1.263)
                left=f.local((.012,-.867,0),-pi/2)
                left.text('多乐之日',(0,-.072,3.792),.216,a.goldled,width=.573,depth=.084)
                f.box((tw*.5,-.312,4.502),(tw+.128,.77,.119),a.bronze)
                lines=['东源大厦','舞蹈工作室','自习室','桌球俱乐部','西餐厅']
            _plaque(f,w/2,-.123,6.31,w+.02,3.56,a.char,.31)
            for x in (w*.269,w*.722):
                _grid(f.local((x-w*.195,-.151,4.75)),a,w*.39,2.91,4,1,a.grey,a.ivory,.124)
            if i==0:
                f.text('Pizza Hut',(w*.691,-.329,7.91),.68,a.whiteled,width=4.82,depth=.332)
            for k in range(4):
                z=8.54+3.65*k
                _grid(f.local((1.6,-.055,z)),a,w-3.2,2.42,9,1,a.mirror,a.steel,.071)
                caption=lines[3-k] if k!=3 else '6F'
                f.text(caption,(w*.512 if k!=3 else w*.914,-.284,z+3.04),.684,a.coral,
                       width=min(w*.72,len(caption)*.89),depth=.289)
            f.text(lines[0],(w*.47,-.262,24.43),.448,a.char,width=w*.51,depth=.266)
            if i==0:
                _plaque(f,w-1.2,-.32,5.61,3.,3.37,a.jet,.51)
                f.text('必胜客',(w-1.2,-.593,5.73),.528,a.silk,width=2.51,depth=.276)
        elif i==1:
            f.box((w*.5,1.48,4.131),(w,3.063,.19),a.dark)
            f.box((w*.5,2.063,1.953),(w,.119,3.937),a.door)
            for k in range(10):
                x=w*(k+.5)/10
                _plaque(f,x,1.863,2.14,1.968,2.743,a.wood if k%3 else a.poster,.21)
                _front(f,x,1.851,2.618,1.571,.617,a.coral if k%2 else a.teal)
                f.box((x,1.491,3.949),(.194,1.691,.084),a.silk)
            _grid(f.local((.14,-.19,.53)),a,w-.28,3.529,14,1,a.clear,a.steel,.099)
            _grid(f.local((.14,-.19,4.086)),a,w-.28,2.879,14,1,a.grey,a.steel,.112)
            for x in (w*.44,w*.58):
                for dx in (-.118,.118):
                    f.box((x+dx,-.322,1.79),(.037,.116,1.068),a.chrome)
                _front(f,x,-.294,1.442,2.048,.074,a.red)
            for x in (3.47,11.462,15.77,22.26):
                s.light('东源 · 橱窗',f.xyz((x,.728,3.32)),'#ffd3a1',89,.684)
            _plaque(f,2.38,-.419,4.773,4.134,3.574,a.char,.523)
            f.text('必胜客',(2.38,-.551,3.847),.449,a.silk,width=2.213,depth=.125)
            f.face([(.948,-.462,5.333),(2.394,-.462,5.987),
                    (3.612,-.462,5.411),(2.311,-.462,5.468)],a.redled)
            _grid(f.local((w*.195,-.09,7.11)),a,w*.61,15.25,8,5,a.mirror,a.steel,.09)
            _plaque(f,w*.5,-.555,23.88,w*.648,2.19,a.white,.64)
            f.text('东 源 大 厦',(w*.5,-.826,23.88),1.48,a.red,width=13.21,depth=.273)
            f.box((w*.5,-.513,25.62),(w*.71,3.74,.35),a.coping)
            _plaque(f,w*.5,-.394,6.42,w*.632,1.42,a.coral,.54)
            f.text('安妮意大利餐厅',(w*.5,-.594,6.49),.78,a.silk,width=10.657,depth=.19)
            for sig,x in (('美食',2.74),('休闲',w-2.74)):
                for j,label in enumerate(('金谷园','牛肉火锅','韩式料理',sig)):
                    _grid(f.local((x-.98,-.076,8.41+j*3.49)),a,1.96,3.23,2,2,a.grey)
                    _plaque(f,x,-.217,8.42+j*3.48,4.889,1.083,a.ivory,.247)
                    f.text(label,(x,-.302,8.42+j*3.48),.652,
                           a.coral if j%2 else a.char,width=4.68,depth=.179)
            for j in range(4):
                f.box((w*.5,-1.08+j*.265,.139+j*.108),
                      (w-.42,2.77-j*.51,.246),a.coping)
            for x in (w*.37,w*.51,w*.65):
                f.box((x,-.94,2.58),(.15,1.56,4.56),a.steel)
            f.box((w*.51,-.99,4.74),(w*.44,2.27,.18),a.mirror)
            # Blue sign on the right of the glazed entry in the 2022 panorama.
            ww=.297*w
            x=w-.5*ww
            _plaque(f,x,-.58,3.912,ww,1.378,a.prussian,.664)
            f.text("Domino's 达美乐比萨",(x+.433,-.666,3.912),.544,a.silk,width=ww-1.354,depth=.089)
            badge=f.local((w-ww+.624,-.606,3.918))
            for i,col in [(-1,a.bsky),(1,a.coral)]:
                xx=.144*i
                badge.face([(xx+dx,-.013,xx+dz) for dx,dz in
                            ((0,-.281),(.281,0),(0,.281),(-.281,0))],col)
                for offset in ([0] if i>0 else [-.069,.069]):
                    badge.cyl((xx+offset,-.014,xx-offset),(xx+offset,-.029,xx-offset),.046,a.silk,9)
            for t in (w-ww+.538,w-1.017):
                f.cyl((t,-.372,.577),(t,-.372,3.253),.117,a.sill,10)
        else:
            b.beam((p[0],p[1],2.1),(q[0],q[1],2.1),.53,4.67,a.brick)
            _elevation(b,a,p,q,7,3.37,.618,1)
        f.box((w*.5,-.039,24.88),(w+.33,.43,.337),a.satin)
    b.prism(outline,24.87,24.96,a.mortar)
    _service_roof(s,b.local((0,0,24.96)),a,-54.81,3.02,8.31,12.81)
    _service_roof(s,b.local((0,0,24.96)),a,-41.68,-7.01,6.131,6.16,False)
    for y0 in (-18.614,-18.028):
        b.box((-56.1,y0,25.348),(18.73,.376,.371),a.satin)
        for j in range(6):b.box((-64.47+j*3.029,y0,25.041),(.132,.62,.174),a.mortar)
    for x0 in (-64.32,-39.29):b.cyl((x0,7.692,24.939),(x0,7.692,29.92),.049,a.steel,7)
    for x,y,w,d in [(-52.82,-8.75,8.72,6.61),(-41.73,3.02,7.72,4.86),
                    (-62.71,-11.31,3.85,9.26)]:
        _roofplant(b.local((0,0,24.94)),a,x,y,w,d,2.11)
    fore=[(-76.8,-30.64),(-56.84,-30.21),(-32.58,-25),(-24.7,1.5),
          (-29.15,10.39),(-69.46,.98)]
    b.prism(fore,-.053,.165,a.granite)
    _block(s,b,fore)
    for x,y,w in ((-75.23,-27.29,4.82),(-38.8,-24.78,9.83)):
        _plant(b,a,x,y,w,1.37)
    for x,y in ((-39.41,-25.22),(-32.3,-18.3),(-30.45,-12.07)):
        s.tree((x,y,.17),6.78)
    for j in range(6):
        x=-43.72+j*2.23
        y=-23.16+j*.36
        _sphere(b,(x,y,1.08),(.53,.54,.59),a.orange,12,7)
        b.cyl((x,y,.17),(x,y,.58),.084,a.satin,7)


def _pbcsf(s,a):
    """PBC School of Finance. Main gate, red masonry and glass front volume."""
    s.skip(638130168)
    s.skip(638130169)
    b=s.batch('清华大学五道口金融学院 · 主楼')
    ang=.024
    main=b.local((-171.79,-5.84,0),ang)
    body=[(0,0),(41.17,0)]
    for i in range(1,9):
        theta=-pi/2+pi*i/16
        body.append((41.17+6.89*cos(theta),6.89+6.89*sin(theta)))
    body.extend([(48.06,18.54),(0,18.54)])
    _block(s,main,body)
    # The eaves at the east corner are one level below the open trusses.
    # Aerial and frontal views show three openings on the south-east and an
    # open frame on the west. Keep clear space behind the cross-beams.
    brick=s.mat('金融学院 · 赭红砖','#c95d4e',rough=.79,kind='brick')
    coping=s.mat('金融学院 · 红砂岩','#ba6050',rough=.72,kind='stone')
    brass=s.mat('金融学院 · 洗墙灯映金字','#f4bd6f',rough=.39,metal=.47,emit=.247,kind='metal')
    main.prism(body,-.049,27.56,brick)
    main.box((16.04,.47,30.183),(32.08,.94,5.386),brick)
    main.box((16.04,.483,32.865),(32.42,1.171,.166),coping)
    main.box((16.025,.548,33.171),(20.58,.782,1.231),brick)
    for x,y,w,h in ((15.027,.065,22.64,2.073),(29.128,.162,5.734,.531)):
        main.box((x,y,34.804-.5*h),(w,.553,h),brick)
        main.box((x,y,34.871),(w+.116,.661,.143),coping)
    main.box((31.78,.269,33.838),(.60,.833,2.385),brick)
    main.box((16.15,2.11,27.675),(31.85,4.421,.251),coping)
    main.box((16.129,1.743,27.846),(31.923,4.041,.133),a.sill)
    # Principal front ribbon and its four white stone fins.
    _grid(main.local((1.10,-.116,28.423)),a,30.124,1.441,26,1,a.blue,a.satin,.059)
    for x in (6.732,13.114,19.498,25.884):
        main.box((x,-.431,29.085),(.653,.926,2.154),a.sill)
        main.box((x,-.916,29.093),(.469,.071,2.007),a.white)
    for x in (32.089,35.371,38.651,41.927):
        main.box((x,.453,29.916),(.581,1.144,4.911),brick)
        main.box((x,8.666,31.049),(.439,16.414,.438),coping)
        main.box((x,16.64,29.558),(.591,.646,4.122),brick)
    for y,z,h,d in ((.444,31.537,1.346,1.343),(16.64,31.071,.829,.764)):
        main.box((36.99,y,z),(10.573,d,h),brick)
        main.box((36.997,y,z+h*.5+.091),(10.672,d+.151,.211),coping)
    main.box((37.07,.549,27.822),(10.22,1.074,.551),brick)
    # The glazed bay has nine continuous courses of pale slab edges.
    main.box((17.418,-2.16,14.01),(23.43,4.46,26.143),a.mortar)
    window_grid=main.local((5.743,-4.433,1.694))
    cell=23.36/18
    pitch=25.538/9
    for i in range(19):
        window_grid.box((i*cell,-.046,12.77),(.077,.151,25.554),a.satin)
    for j in range(9):
        lit_start=(10,0,4,0,7,0,13,3,0)[j]
        for i in range(18):
            lit=lit_start and 0<=i-lit_start<3
            tint=.766+.009*(j%3) if lit else .424+.057*((i*3+j)%5)
            _front(window_grid,cell*(i+.5),-.022,pitch*(j+.5),cell-.014,pitch-.017,a.grey,tint)
        window_grid.box((11.68,-.051,pitch*(j+.775)),(23.37,.112,.053),a.satin)
    for j in range(10):
        z=1.694+j*(25.538/9.)
        main.box((17.415,-4.338,z),(24.13,1.383,.254),a.sill)
        main.box((17.419,-5.052,z-.074),(24.252,.127,.118),a.cool)
        for x,w in [(3.455,5.321),(30.157,3.376)]:
            main.box((x,-2.073,z),(w,4.302,.253),a.sill)
    for x in (3.349,30.569):
        main.box((x,-3.489,14.215),(.615,.827,26.772),a.sill)
    for f in (main.local((5.701,-4.352,0),-pi/2),
              main.local((29.131,.041,0),pi/2)):
        _grid(f.local((-4.39,-.051,1.691)),a,4.389,25.494,4,9,a.eclipse,a.satin,.074)
    for i,(p,q) in enumerate(_edges(body)):
        f,w=_outward(main,p,q)
        if i==0:
            for j in range(5):
                z=2.932+j*5.264
                for x in (1.815,4.521,33.811,36.963,40.119):
                    _window(f,a,x,z,1.472,2.056,2,.119)
                    f.box((x,-.089,z+1.065),(1.603,.264,.127),a.sill)
                f.box((36.344,-.066,z-1.773),(9.782,.279,.119),a.sill)
        elif 1<=i<=8:
            if i<=7:
                for j in range(5):
                    _front(f,w/2,-.052,2.932+j*5.264,w-.055,1.989,a.grey)
        elif i==len(body)-1:
            # The west gable in photographs is mostly plain, with small
            # paired windows near its rear, above the adjoining buildings.
            for j in range(8):
                for x in (3.213,5.485):
                    _window(f,a,x,2.203+j*3.294,1.143,1.383,2,.084)
                if j%3==0:_ac(f,a,7.045,2.113+j*3.294,.915,False)
            for x in (.46,w-.363):
                f.cyl((x,-.172,.217),(x,-.172,27.8),.065,a.coping,8)
            for x in (.451,6.665,12.445,w-.553):
                f.box((x,.496,29.892),(.667,.995,5.061),brick)
            f.box((w*.5,.496,31.851),(w+.134,1.062,1.151),brick)
            f.box((w*.5,.506,29.127),(w-.057,.981,.693),brick)
            f.box((w*.5,.513,32.491),(w+.22,1.142,.177),coping)
            f.box((w*.5,.468,28.199),(w-.042,1.014,1.396),brick)
        else:
            _elevation(main,a,p,q,8,3.313,.74)
        f.box((w*.5,-.035,27.613),(w+.19,.34,.189),coping)
    for label,x,y,z,width,h in [('中国人民银行研究生部',15.147,-.366,33.888,19.341,1.033),
                                ('清华大学五道口金融学院',16.763,-.169,31.964,16.693,.988),
                                ('PBC SCHOOL OF FINANCE, TSINGHUA UNIVERSITY',16.763,-.141,31.111,16.588,.331)]:
        main.text(label,(x,y,z),h,brass,width=width,depth=.169)
    main.cyl((6.646,-.021,31.757),(6.646,-.204,31.757),.953,brass,24)
    main.torus((6.646,-.227,31.757),(0,-1,0),.736,.047,brick,24,5)
    main.torus((6.646,-.239,31.757),(0,-1,0),.621,.016,brick,24,4)
    for x in (7.228,14.821,22.25):
        main.beam((x,-.083,30.531),(x,-1.167,30.052),.081,.081,a.bronze)
        main.box((x,-1.162,30.052),(.511,.414,.154),a.char)
        main.box((x,-1.171,30.142),(.397,.281,.036),a.warmled)
        s.light('金融学院 · 门楣照明',main.xyz((x,-1.249,30.241)),'#ffd7a1',81,.227,
                'SPOT',main.xyz((x,-.422,32.518)),2.184)
    # Roof plant and lift house. Footprints follow the separated rectangular
    # pads on the orthophoto. The lift and duct heights are estimated.
    main.box((13.836,9.288,30.109),(13.801,16.341,5.237),brick)
    main.box((13.812,9.264,32.714),(14.131,16.58,.216),coping)
    main.box((13.814,9.305,32.865),(13.596,16.051,.109),a.mortar)
    main.box((17.068,12.025,35.386),(7.131,9.632,5.207),brick)
    main.box((17.081,12.025,38.022),(7.438,9.838,.184),coping)
    main.box((17.066,12.019,38.154),(7.096,9.431,.093),a.mortar)
    main.box((26.851,13.257,29.717),(12.48,10.392,4.504),brick)
    main.box((26.851,13.251,31.945),(12.721,10.499,.193),coping)
    main.box((26.842,13.249,32.078),(12.227,10.152,.129),a.soffit)
    for x in (13.469,20.631):
        main.cyl((x,16.956,31.797),(x,16.956,38.158),.071,a.steel,8)
        main.cyl((x,16.956,38.062),(x,16.956,39.717),.034,a.satin,6)
    for f in (main.local((13.497,16.76,35.504),-pi/2),
              main.local((13.497,7.206,35.504))):
        for x in (1.133,4.618):
            _plaque(f,x,-.116,0,1.217,.926,a.char,.161)
            for j in range(5):f.box((x,-.176,-.382+j*.188),(1.082,.159,.079),a.dark)
    _roofplant(main.local((0,0,27.55)),a,4.377,10.147,3.491,5.291,2.23)
    _roofplant(main.local((0,0,27.55)),a,30.181,3.857,5.445,2.359,2.69)
    for x in (4.031,4.731,21.746,22.267):
        main.cyl((x,2.32,28.213),(x,15.71,28.213),.174,a.steel,8)
        for y in (2.32,15.71):
            main.cyl((x,y,27.478),(x,y,28.266),.19,a.satin,8)
    front=s.batch('清华大学五道口金融学院 · 红砖院门')
    c=front.local((-176.,-32.88,0),.033)
    # Preserve the internal service loop and the public entrance drive.
    # The strips follow OSM ways 868296024 and 1151008856.
    from shapely.geometry import Polygon, LineString
    apron=Polygon([c.xyz((x,y,0))[:2] for x,y in _rect(0,0,40.06,24.78)])
    service=LineString([(-153.58,-34.57),(-153.549,-31.956),(-152.55,-23.462)])
    loop=LineString([(-178.734,-11.281),(-173.55,-16.689),(-167.059,-21.73),
                     (-152.55,-23.462),(-144.198,-20.952),(-134.27,-11.68)])
    drive=loop.buffer(2.36,quad_segs=3).union(service.buffer(2.36,quad_segs=3))
    for g in apron.difference(drive).geoms:
        plan=list(g.exterior.coords)[:-1]
        front.prism(plan,-.051,.151,a.granite)
        s.block(plan)
    for x0,y0,x1,y1 in [(1.16,4.17,14.71,6.18),(29.12,4.54,38.44,6.14)]:
        _plant(c,a,.5*(x0+x1),.5*(y0+y1),x1-x0,y1-y0,.49)
    for x in (21.66,23.58):
        c.box((x,.039,.109),(.036,.221,.256),a.bronze)
    # Security desk and glazed window facing the street.
    for x in (29.66,34.45,38.17):
        _plaque(c,x,-.398,1.846,2.53,1.824,a.scoria,.316)
        _grid(c.local((x-1.125,-.452,1.079)),a,2.25,1.52,3,1,a.grey,a.char,.049)
        c.box((x,-.544,1.032),(2.46,.383,.089),a.sill)
    # Main building has a recessed stone entrance box behind the iron gates.
    main.box((18.92,-5.04,2.846),(10.11,3.21,5.73),a.scoria)
    _grid(main.local((15.32,-6.692,.292)),a,7.14,4.26,6,2,a.eclipse,a.bronze)
    main.box((18.91,-6.73,4.42),(7.53,1.92,.22),a.sill)
    main.text('清华大学',(18.87,-6.826,5.171),.61,a.gold,width=3.7,depth=.186)
    for x,w in ((8.83,17.68),(33.93,12.52)):
        c.box((x,1.76,1.78),(w,3.71,3.59),a.terra)
        c.box((x,-.18,.442),(w,.32,.68),a.cream)
        for z in (2.91,3.81):
            c.box((x,.79,z),(w+.43,2.49,.285),a.sill)
        for j in range(5):
            c.box((x+(j/4-.5)*(w-.43),-.15,1.91),(.37,.39,3.54),a.terra)
    for x in (17.94,27.11):
        c.box((x,0,2.35),(.89,1.16,4.77),a.terra)
        c.box((x,-.004,4.79),(1.09,1.47,.279),a.sill)
    for j in range(39):
        x=18.41+j*.217
        c.cyl((x,.103,.26),(x,.103,2.91+.09*sin(j*.421)),.029,a.jet,6)
        if j%2==0:
            c.cyl((x,.103,2.8),(x,.103,3.19),.073,a.bronze,6,.0)
    for z in (.262,.414,1.51,2.68,2.85):
        c.box((22.54,.071,z),(8.61,.096,.071),a.jet)
    c.box((8.91,-.31,1.77),(12.64,.29,1.73),a.scoria)
    c.text('清华大学五道口金融学院',(8.91,-.567,1.94),.774,a.gold,width=10.54,depth=.113)
    c.text('PBC SCHOOL OF FINANCE',(8.91,-.533,1.264),.219,a.silk,width=7.23,depth=.058)
    for x,y,h in [(8.8,5.14,8.2),(33.43,5.63,10.13),(3.23,7.97,5.62)]:
        s.tree(c.xyz((x,y,.61 if y<6 else .151)),h,'pine')
    # Smaller annex to east, beyond the one-storey retail strip.
    d=front.local((-109.47,-4.04,0),.055)
    d.box((12.04,13.01,5.42),(24.08,26.02,10.84),a.terra)
    _block(s,d,_rect(0,0,24.08,26.02))
    for p,q in _edges(_rect(0,0,24.08,26.02)):
        _elevation(d,a,p,q,3,3.41,.21,1)
    _roofplant(d.local((0,0,10.82)),a,13.21,12.06,7.34,4.53,1.45)


def _northwest(s,a):
    _dongyuan(s,a)
    _pbcsf(s,a)
    s.skip(1149696623)
    b=s.batch('成府路北 · 小吃店与服装店')
    f,w=_outward(b,(-136.41,-34.79),(-82.44,-33.29))
    _row(f,a,w,[(6.1,'吴裕泰',14),(4.5,'一口茶',9),
                 (9.1,'三人行  牛羊火锅',13),(2.7,'书报亭',2),
                 (14.,'波司登',8),(4.6,'千果',1),(6.3,'武圣羊汤',9),
                 (5.1,'芯姿芬',2,'Core Zi Fen')],5.14)
    f.box((w/2,9.91,2.52),(w,14.27,5.08),a.scoria)
    f.box((w/2,8.589,5.32),(w+.16,17.196,.216),a.mortar)
    _block(s,f,_rect(0,-.44,w,17.68))
    g=f.local((w,0,0),pi/2)
    g.box((8.531,.092,2.537),(17.076,.198,5.09),a.wall)
    g.box((8.531,-.034,.523),(17.083,.136,.912),a.brick)
    for j in range(6):
        x=1.247+2.874*j
        _grid(g.local((x-.952,-.082,1.388)),a,1.901,1.513,2,1,a.grey,a.satin)
        g.box((x,-.197,3.058),(2.117,.531,.118),a.soffit)
        if j%3!=1:_ac(g,a,x+(2.874 if j==0 else .0),3.878,.975,True)
    _plaque(g,1.437,-.412,4.093,2.694,1.318,a.coral,.501)
    g.text('服饰',(1.437,-.481,4.088),.449,a.silk,width=1.67,depth=.061)
    for x in (2.711,8.571,14.074):
        g.cyl((x,-.137,.029),(x,-.137,5.324),.073,a.steel,7)
    # Low fence and court planting behind the shops.
    _west_railing(b,a,(-81.841,-8.868),(-72.737,-9.327),1.481)
    for x,y in ((-78.246,-15.521),(-80.34,-24.235),(-74.643,-9.316)):
        s.tree((x,y,-.02),a.rooms.uniform(6.78,10.155))
    for x in (4.56,16.13,36.62,44.94,51.43):
        _roofplant(f.local((0,0,5.44)),a,x,5.31,2.87,1.16,.78)
        f.cyl((x,5.26,5.65),(x,12.76,5.65),.18,a.satin,8)
        s.light('成府路北 · 暖橱窗',f.xyz((x,1.14,3.07)),'#ffe1b5',76,.77)
    for x in (.58,22.37,38.92,53.34):
        f.box((x,-.11,2.31),(.092,.37,4.53),a.dark)
    # Tsinghua Garden Hotel and the projections facing the street.
    s.skip(1004693612)
    s.skip(1004693613)
    h=s.batch('清华园宾馆 · 成府路沿街')
    f=h.local((-213.1,-16.51,0),.036)
    body=[(0,0),(32.12,0),(32.12,15.28),(22.47,15.28),(22.47,60.13),
          (31.71,60.13),(31.71,78.31),(0,78.31)]
    _block(s,f,body)
    f.prism(body,-.041,23.68,a.coping)
    for p,q in _edges(body):
        _elevation(f,a,p,q,7,3.19,.69,1)
    f.box((11.66,27.31,24.86),(11.46,21.13,2.47),a.mortar)
    for y in (19.43,27.14,35.78):
        _roofplant(f.local((0,0,26.09)),a,13.32,y,4.72,3.62,1.33)
    f.text('清华园宾馆',(16.26,-.328,21.83),1.48,a.coral,width=10.31,depth=.332)
    f=h.local((-214.56,-33.57,0),.018)
    f.box((18.61,9.93,5.2),(37.22,14.29,10.66),a.wall)
    f.box((18.61,8.86,7.82),(37.22,17.66,6.56),a.white)
    _grid(f.local((.42,-.17,4.56)),a,36.48,5.89,17,2,a.grey,a.satin,.099)
    _row(f,a,37.22,[(7.11,'京八珍',14),(8.47,'CoCo都可',9),
                      (10.71,'海伦司',0,'HELENS'),(10.93,'Heineken',6)],4.58)
    for z in range(12):
        f.box((18.61,-.212,9.27+z*.231),(37.4,.47,.11),a.bronze)
    _block(s,f,_rect(0,-.39,37.22,17.22))


def _foodstreet(s,a):
    """Twin hall shells and suspended perforated cornice over the central lane."""
    s.skip(239265520)
    s.skip(1004693607)
    b=s.batch('五道口国际食尚苑 · 餐饮市集').local((101.16,-20.72,0),.036)
    hall=[(0,0),(26.95,0),(26.95,59.42),(0,59.42)]
    hall2=[(32.7,0),(59.97,0),(59.97,75.4),(0,75.4),(0,64.11),(32.7,64.11)]
    for j,panel in enumerate((hall,hall2)):
        _block(s,b,panel)
        b.prism(panel,4.34,17.92,a.wall)
        base=[(x,max(y,2.87)) for x,y in panel]
        b.prism(base,-.04,4.55,a.coping)
        b.prism(panel,17.9,18.13,a.mortar)
        for k,(p,q) in enumerate(_edges(panel)):
            if k==0:continue
            f,w=_outward(b,p,q)
            if k==1 and j==0 or k==5 and j==1:
                for i in range(4):
                    _grid(f.local((.31,-.036,.44+4.16*i)),a,w-.59,3.03,round(w/1.81),1,a.grey)
                for i in range(7):
                    f.box((w*(i+.5)/7,-.41,3.57),(4.12,.79,.56),a.rng.choice(a.boxes))
                    f.box((w*(i+.5)/7,-.44,3.16),(3.96,.87,.38),a.silk)
            else:
                _elevation(b,a,p,q,4,4.11,.79,1)
            f.box((w*.5,.034,18.37),(w+.13,.31,.59),a.coping)
    r=b.local((0,0,18.13))
    for xx in (21.14,44.53):
        _service_roof(s,r,a,xx,18.664,7.1,19.7)
        _service_roof(s,r,a,xx,42.716,7.22,16.72,False)
    for x0 in (3.19,35.281):
        for h0 in (.32,.65):
            r.cyl((x0,4.22,h0),(x0,55.46,h0),.131,a.satin,8)
        for j in range(9):
            r.box((x0,5.52+j*6.131,.347),(.392,.122,.739),a.mortar)
    for x0,y0,w0,d0 in ((11.93,5.45,16.61,5.281),(16.11,42.57,8.32,4.62),(52.21,24.6,6.14,5.611),(16.29,68.98,19.76,6.19)):
        r.box((x0,y0,.631),(w0,d0,1.31),a.mortar)
        r.box((x0,y0,1.28),(w0+.253,d0+.24,.13),a.sill)
        for j in (-1,1):
            r.box((x0,y0+j*(d0*.50+.013),.791),(w0*.813,.055,.63),a.char)
            for k in range(4):r.box((x0,y0+j*(d0*.50+.057),.588+k*.135),(w0*.81,.107,.042),a.satin)
    for x in (7.16,15.43,38.91,50.35):
        for y in (12.48,33.81,48.87):
            _roofplant(b.local((0,0,18.13)),a,x,y,4.78,2.64,1.78)
            b.cyl((x,y,18.67),(x,y+8.73,18.67),.262,a.satin,9)
    b.box((29.84,4.28,11.48),(5.76,8.56,14.37),a.char)
    _row(b,a,26.95,[(7.14,'汤三叔烤肉',14),(8.54,'驾驶学校',10),
                    (8.4,'ENJOY 欢乐口腔',4),(3.1,'入口',0)],4.51)
    _row(b.local((32.7,0,0)),a,27.27,[(9.65,'新通教育',15),
                 (10.81,'ANTA',8),(6.2,'嘉和一品',2)],4.5)
    # Curtain wall, thin vertical baffles, perforated dark rooftop screen.
    for x in (0,32.7):
        _grid(b.local((x,-.092,4.54)),a,27.02,10.46,17,5,a.grey,a.satin,.085)
        for i in range(10):
            b.box((x+.77+2.76*i,-.336,9.77),(.102,.55,10.38),a.steel)
    b.box((29.97,-.26,16.84),(60.25,.54,3.58),a.char)
    for i in range(155):
        b.box((i*.388,-.59,16.82),(.061,.17,3.34),a.bronze)
    for j in range(11):
        b.box((29.97,-.66,15.14+j*.341),(60.27,.098,.069),a.dark)
    _plaque(b,29.8,-.46,9.88,5.67,10.96,a.white,.71)
    for j in range(4):
        for k in range(3):
            _plaque(b,28.08+1.74*k,-.55,7.63+1.62*j,1.57,1.42,a.boxes[(j*3+k+2)%len(a.boxes)])
    _plaque(b,17.22,-.627,13.57,10.92,1.731,a.char,.563)
    _plaque(b,47.18,-.631,5.64,9.17,1.127,a.ivory,.571)
    b.text('国际食尚苑',(17.22,-.853,13.57),1.316,a.silk,width=10.18,depth=.295)
    b.text('新东方留学',(47.18,-.756,5.64),.86,a.redled,width=8.14,depth=.238)
    for x in (7,18,35.45,44.28,55):
        s.light('食尚苑 · 橱窗',b.xyz((x,1.47,2.85)),'#ffdcaf',91.,.76)
    for j in range(2):
        c=b.local((1.16+32.34*j,-1.48,.0))
        for i in range(3):
            c.box((12.74,.41*i,.105+.088*i),(25.43,1.86-.44*i,.194),a.mortar)


def _cinema(s,a):
    """Club auditorium, hotel, disused cinema entrance and tiled grey facade."""
    for way in (1004693608,1004693609):
        s.skip(way)
    b=s.batch('五道口工人俱乐部 · 电影厅').local((176.93,7.94,0),.033)
    _block(s,b,_rect(0,0,64.42,83.04))
    b.box((32.21,41.52,5.24),(64.42,83.04,10.58),a.coping)
    b.box((18.62,39.44,13.42),(36.41,77.42,6.62),a.wall)
    b.box((17.14,40.12,17.84),(27.41,43.69,2.41),a.scoria)
    b.box((17.14,40.12,19.16),(28.12,44.06,.295),a.satin)
    b.box((50.44,36.02,10.26),(27.92,72.04,13.71),a.white)
    for x,w in [(0,35.66),(35.73,28.64)]:
        _elevation(b,a,(x+w,83.04),(x,83.04),3,3.2,.27,1)
    for p,q in [((64.41,0),(64.41,72)),((0,83.04),(0,0))]:
        _elevation(b,a,p,q,4,3.87,.94)
    for j in range(8):
        _roofplant(b.local((0,0,17.11)),a,55.98,5.26+j*7.61,5.07,2.21,1.86)
    for j in range(8):
        for i in range(29):
            m=a.rng.choice([a.white,a.satin,a.soffit,a.steel,a.mortar,a.mortar,a.dark,a.soffit,a.wall])
            _plaque(b,.637+i*1.266,-.269-a.rng.uniform(0,.108),7.07+j*1.29,1.232,1.258,m,.45)
    b.text('电 影 厅',(18.17,-.673,11.59),1.64,a.red,width=9.91,depth=.423)
    b.box((18.31,-1.45,6.41),(36.96,4.79,.39),a.coping)
    for x in (6.34,30.78):
        b.box((x,-1.81,3.61),(11.79,3.67,5.49),a.wall)
        _grid(b.local((x-5.88,-3.84,1.03)),a,11.78,5.,6,2,a.grey,a.steel)
    _grid(b.local((12.22,-.15,1.22)),a,12.51,4.75,7,2,a.eclipse,a.dark)
    for j in range(7):
        b.box((18.28,-5.22+j*.367,.12+.149*j),(35.88,3.98-.27*j,.235),a.coping)
    for x in (40.21,59.83):
        for z in (3.34,7.28,11.22,15.16):
            _window(b,a,x,z,1.42,2.04,2,.16)
    _grid(b.local((43.03,-.07,.86)),a,12.82,11.51,6,4,a.verdigris,a.cool)
    b.box((49.54,-.56,13.1),(14.16,1.21,.69),a.wall)
    for i,c in enumerate('五道口宾馆'):
        b.text(c,(38.02,-.218,15.73-2.37*i),1.13,a.coral,width=1.28,depth=.223)
    # Older paved setback on Chengfu Road.
    b.prism(_rect(-6.3,-26.22,66.48,27.22),-.044,.177,a.granite)
    _block(s,b,_rect(-6.3,-26.22,66.48,26.22))
    for i in range(19):
        x=-5.26+3.48*i
        if 9.71<x<22.4 or 39.65<x<53.11:continue
        b.box((x,-24.88,1.02),(.137,.132,1.89),a.char)
        for h in (.31,1.79):
            b.box((x+1.74,-24.88,h),(3.47,.092,.079),a.char)
        for j in range(12):
            b.box((x+.29*j,-24.87,1.01),(.048,.051,1.52),a.dark)
        if i%2:
            _plaque(b,x+1.76,-25.,1.04,2.69,1.14,a.coral)
            for k in range(3):
                _front(b,x+1.76,-25.009,1.37-.26*k,1.75,.047,a.cream)
    b.box((18.06,-24.96,.94),(15.8,.71,1.61),a.wall)
    b.text('北京市五道口工人俱乐部',(18.06,-25.461,1.12),.58,a.coral,width=13.7,depth=.136)
    b.text('WUDAOKOU WORKERS CLUB',(18.06,-25.413,.63),.185,a.char,width=9.47,depth=.084)
    # Low shop block by the road junction, separate from the old cinema.
    f=b.local((39.1,-27.79,0))
    f.box((15.99,6.06,3.27),(31.94,6.42,6.63),a.coping)
    f.box((15.99,4.77,5.66),(31.94,9.54,2.55),a.white)
    _grid(f.local((.21,-.08,4.52)),a,31.51,1.89,14,1,a.grey)
    _row(f,a,31.94,[(8.1,'枣糕王',14),(9.77,'便利店',6),(14.5,'明亮眼镜',4)],4.37)
    _block(s,f,_rect(0,-.49,32.12,10.49))
    for x,y in ((-3.15,-13.67),(29.8,-18.6),(6.11,-15.33)):
        s.tree(b.xyz((x,y,.18)),7.4)


def _pumptrack(s,a):
    """Sculpted cycling circuit occupying the mapped track west of the mall."""
    b=s.batch('优盛 · 西街泵道').local((129.20,-183.54,0),.029)
    ring=[(-11.64,-26.8),(-8.58,-30.14),(8.42,-30.14),(11.79,-26.17),
          (11.79,26.17),(8.71,30.31),(-7.68,30.31),(-11.64,25.47)]
    a.pump_edge=_block(s,b,ring,.21)
    b.prism(ring,-.042,.189,a.slate)
    turf=s.mat('成府 · 泵道绿地','#446e44',kind='grass')
    tar=s.mat('成府 · 泵道铺面','#383b39',kind='asphalt')
    rows=192
    offsets=[-3.41,-2.17,-1.92,-1.79,0.,1.79,1.93,2.16,3.41]
    verts,polys,mats=[],[],[]
    for i in range(rows):
        t=2*pi*i/rows
        half=i%(rows//2)
        if half<60:
            u=pi*half/60
            x,y=6.83-.862*sin(2*u)**2,-19.2+38.4*half/60
            dx,dy=-1.724*pi*sin(4*u),38.4
            bank=0.
        else:
            u=pi*(half-60)/36
            x,y=6.83*cos(u),19.2+6.83*sin(u)
            dx,dy=-sin(u),cos(u)
            bank=sin(u)**1.45
        if i>=rows//2:x,y,dx,dy=-x,-y,-dx,-dy
        norm=hypot(dx,dy)
        for k,r in enumerate(offsets):
            h=.23+(.61+.22*sin(15*t)+.31*cos(21*t)+.49*(r+2)*bank)
            z=h if 0<k<len(offsets)-1 else .19
            verts.append((x+dy*r/norm,y-dx*r/norm,z))
        for k in range(len(offsets)-1):
            p=i*len(offsets)+k
            q=(i+1)%rows*len(offsets)+k
            polys.append((p,p+1,q+1,q))
            mats.append(turf if k in (0,len(offsets)-2) else a.sill if k in (2,5) else tar)
    b.mesh(verts,polys,mats,smooth=True)
    b.box((0,0,.195),(6.07,39.92,.015),turf)
    for side in (-1,1):
        for i in range(24):
            y=-24.3+i*2.11
            x=11.35*side
            b.cyl((x,y,.19),(x,y,1.229),.041,a.dark,7)
        for z in (.43,.88,1.21):
            b.cyl((x,-24.3,z),(x,24.26,z),.034,a.dark,7)


def _community(s,a):
    """Low community pavilion, covered courts and mid-block planting."""
    s.skip(1473959474)
    b=s.batch('华清嘉园 · 邻里服务中心').local((-211.9,-177.93,0),.042)
    poly=[(0,0),(17,0),(17,9.),(31.7,9.),(31.7,14.9),
          (47.7,14.9),(47.7,32.8),(0,32.8)]
    b.prism(poly,-.045,6.64,a.cream)
    b.prism(poly,6.64,6.86,a.mortar)
    _block(s,b,poly,.21)
    for p,q in _edges(poly):
        f,w=_outward(b,p,q)
        if w>9.:
            _grid(f.local((.87,-.07,1.26)),a,w-1.74,1.66,max(2,round(w/1.53)),1,a.grey,a.dark)
            _grid(f.local((1.08,-.07,4.53)),a,w-2.16,1.74,max(2,round(w/1.44)),1,a.grey,a.dark)
        f.box((w/2,-.19,3.76),(w+.18,.54,.29),a.sill)
        f.box((w/2,-.19,6.81),(w+.24,.61,.29),a.sill)
        if w>14.:
            for i in range(1+round(w/3.01)):
                f.box((i*w/round(w/3.01),.082,7.49),(.071,.079,1.31),a.dark)
            for z in (7.02,7.35,7.68,8.03):
                f.box((w/2,.082,z),(w,.057,.082),a.dark)
    b.box((5.17,14.13,7.98),(7.19,13.59,2.34),a.soffit)
    b.box((5.17,14.13,9.2),(7.48,13.91,.23),a.coping)
    # Recessed green court visible in the winter orthoview.
    court=s.mat('成府 · 球场塑胶','#427449',kind='court')
    b.box((25.97,23.47,6.91),(24.13,12.51,.092),court)
    for y in (17.76,29.18):
        b.box((25.97,y,6.97),(22.69,.076,.019),a.ivory)
    for x in (14.64,25.97,37.31):
        b.box((x,23.47,6.97),(.088,11.49,.024),a.ivory)
    b.torus((25.97,23.47,6.97),(0,0,1),2.09,.049,a.ivory,27,4)
    # Garden benches and shared recreation, off the mapped driveways.
    g=s.batch('华清嘉园 · 内院长椅与健身器材').local((-174.01,-205.63,0),.026)
    g.box((-7.86,1.47,.086),(24.97,9.82,.182),a.slate)
    _block(s,g,_rect(-20.33,-3.59,25.12,10.58))
    for x in (-17.89,-11.26,-5.17,1.16):
        for side in (-.86,.86):
            g.box((x+side,-1.66,.411),(.165,.675,.52),a.dark)
        for k in range(4):
            g.box((x,-1.95+k*.177,.687),(2.21,.135,.079),a.wood)
        g.box((x,-2.03,.973),(2.19,.083,.379),a.wood)
    for x in (-17.73,-12.44,-7.15,-2.45,2.07):
        g.cyl((x,3.55,.17),(x,3.55,1.61),.071,a.bsky,10)
        for dy in (-.51,.51):
            g.cyl((x,3.55,1.52),(x,3.55+dy,1.53),.039,a.yellow,8)
            g.cyl((x,3.55+dy,.17),(x,3.55+dy,.31),.251,a.bsky,12)
            g.cyl((x,3.55+dy,.31),(x,3.55+dy,.37),.243,a.yellow,12)


def _station_booth(s,b,a,cx,cy,width,depth,ang):
    """Small staffed street facility, closed and unoccupied."""
    c=b.local((cx,cy,.0),ang)
    rim=_rect(-width/2,-depth/2,width,depth)
    c.prism(rim,.12,.923,a.prussian)
    c.prism(rim,2.983,3.191,a.prussian)
    c.box((0,0,3.221),(width+.791,depth+.79,.161),a.satin)
    c.box((.19,.141,3.36),(width-.61,depth-.625,.226),a.dark)
    c.box((.51,.41,3.46),(1.61,.932,.203),a.wall)
    for i,(p,q) in enumerate(_edges(rim)):
        f,l=_outward(c,p,q)
        f.box((0,.01,1.641),(.219,.19,3.04),a.dark)
        f.box((l*.5,-.064,.854),(l+.15,.18,.124),a.steel)
        _grid(f.local((.1,.01,.909)),a,l-.2,2.08,max(2,round(l/1.31)),1,a.grey,a.jet,.073)
        for j in range(round(l/1.03)):
            x=l*(j+.5)/round(l/1.03)
            f.box((x,-.019,.466),(.022,.051,.603),a.satin)
        if i in (0,2):
            _plaque(f,l*.5,-.399,3.31,l+.712,.828,a.prussian,.257)
            f.text('五道口警务工作站',(l*.56,-.454,3.415),.346,a.silk,width=l*.789,depth=.051)
            f.text('P O L I C E',(l*.56,-.456,3.089),.133,a.ivory,width=l*.381,depth=.05)
            f.cyl((l*.07,-.399,3.328),(l*.07,-.449,3.328),.281,a.gold,16)
            f.cyl((l*.07,-.451,3.328),(l*.07,-.474,3.328),.181,a.red,16)
        if i==(1 if ang>2. else 3):
            _plaque(f,l*.48,-.314,1.413,1.35,2.53,a.steel,.41)
            _front(f,l*.48,-.321,1.678,1.174,1.849,a.eclipse,.528)
            f.box((l*.48,-.381,1.682),(.067,.118,1.949),a.chrome)
            for side in (-1,1):
                f.box((l*.48+.136*side,-.446,1.539),(.041,.061,.735),a.ivory)
            f.box((l*.53,-.632,2.841),(l+.85,1.451,.089),a.satin)
            f.box((l*.53,-.879,2.793),(2.29,.217,.032),a.silk)
        if i==(3 if ang>2. else 1):
            _ac(f,a,l*.788,2.62,.957,True)
    _block(s,c,rim,.164)


def _street_flag(b,a,x,y,angle):
    """Folded cloth and the five stars, following the geometry of the folds."""
    f=b.local((x,y,0),angle)
    f.box((0,0,.324),(.747,.755,.421),a.granite)
    f.cyl((0,0,.45),(0,0,8.54),.064,a.satin,11,.042)
    _sphere(f,(0,0,8.56),(.081,.081,.081),a.gold,10,5)
    fabric=a.s.mat('成府 · 红旗布','#d32a26',kind='plain')
    yellow=a.s.mat('成府 · 黄五星','#ffd95a',kind='plain')
    def pt(u,v,dy=0):
        return (.04+u*.071,.001+(u/30)**.64*(.123*sin(.47*u+v*.136)-.033*cos(.74*u)) +dy,
                8.45-.071*v-.0087*u+.059*sin(u*.419+v*.047)*u/30)
    verts=[pt(j,i) for i in range(21) for j in range(31)]
    strips=[]
    for i in range(20):
        for j in range(30):
            k=i*31+j
            strips.append((k,k+31,k+32,k+1))
    f.mesh(verts,strips,fabric,smooth=True)
    for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        angle0=-pi/2 if r==3 else atan2(5-v,5-u)
        for side in (-1,1):
            pts=[]
            for j in range(10):
                rho=r*(.382 if j%2 else 1)
                theta=angle0+pi*j/5
                pts.append(pt(u+rho*cos(theta),v+rho*sin(theta),side*.016))
            for j in range(10):
                f.face([pt(u,v,side*.016),pts[j],pts[(j+1)%10]],yellow)


def _west_railing(b,a,p,q,height=1.48):
    f,w=_outward(b,p,q)
    n=max(1,round(w/2.27))
    for k in range(n+1):
        x=w*k/n
        f.box((x,0,.15+height*.5),(.088,.081,height+.09),a.green)
    for k in range(n*9):
        x=w*(k+.5)/(n*9)
        f.box((x,0,.15+height*.5),(.037,.041,height-.027),a.green)
    for z in (.283,height-.171,height+.071):
        f.box((w*.5,0,z),(w,.07,.066),a.verdigris)


def _cycle_shelter(b,a,x,y,length,width):
    """Arched standing-seam twin canopy, visibly supported at the centre."""
    f=b.local((x,y,0))
    arcs=14
    n=max(3,round(length/4.81))
    def roof(i,j):
        u=2*i/arcs-1
        return (.5*width*u,j*length/n,2.365+.818*(1-u*u))
    for j in range(n):
        for i in range(arcs):
            f.face([roof(i,j),roof(i+1,j),roof(i+1,j+1),roof(i,j+1)],a.ivory)
    for j in range(n+1):
        yj=length*j/n
        f.cyl((0,yj,.135),(0,yj,3.161),.072,a.dark,9)
        for side in (-1,1):
            f.beam((0,yj,1.822),(side*width*.257,yj,2.965),.055,.087,a.satin)
        for i in range(arcs):
            f.beam(roof(i,j),roof(i+1,j),.096,.119,a.dark)
    for k in range(arcs+1):
        w=.047 if k not in (0,arcs) else .128
        f.beam(roof(k,0),roof(k,n),w,w,a.steel)
    f.box((0,length/2,.221),(.256,length,.189),a.satin)
    for k in range(max(3,round(length/5.11))):
        yj=(k+.5)*length/max(3,round(length/5.11))
        f.box((0,yj,3.076),(.194,2.437,.067),a.silk)


def _station_west(s,a):
    """Station forecourts along Heqing and Caijing East roads, before works."""
    for way in (953235184,953235185,1082276063,1190723111,1190723115):
        s.skip(way)
    n=s.batch('站西北 · 街角小亭和东源停车场')
    # The footways generated by the road section continue alongside these lots.
    north=[(1.329,-29.535),(36.89,-28.759),(37.07,-23.306),(42.93,-22.891),
           (41.98,29.91),(17.49,30.29),(12.66,16.92),(3.739,-20.39)]
    n.prism(north,-.045,.142,a.slate)
    _block(s,n,north)
    _station_booth(s,n,a,5.061,-24.79,5.27,5.55,.031)
    # Original service buildings and wash bays beside the antenna mast.
    f=n.local((12.94,4.54,0),-pi/2-.234)
    f.box((8.943,2.147,1.688),(17.886,4.28,3.123),a.coping)
    f.box((8.943,2.147,3.31),(18.34,4.56,.25),a.white)
    for i in range(14):
        f.box((.16+1.35*i,-.019,1.59),(.025,.067,2.89),a.steel)
    for z in (1.08,2.167):
        f.box((8.943,-.031,z),(17.86,.082,.034),a.steel)
    _grid(f.local((3.116,-.08,1.019)),a,11.05,1.38,9,1,a.grey,a.satin,.047)
    _plaque(f,8.94,-.16,3.115,18.18,.68,a.red,.206)
    f.text('东 源 大 厦    电 脑 洗 车',(8.933,-.205,3.119),.364,a.silk,width=12.35,depth=.042)
    for j in (0,1):
        g=f.local((17.9*j,4.28*(1-j),0),pi*(j-.5))
        _plaque(g,2.14,-.08,1.56,3.754,2.81,a.jet,.14)
        for i in range(15):
            g.box((2.14,-.088,1.452+i*.101),(3.74,.057,.091),a.steel)
        _plaque(g,2.14,-.223,3.02,1.662,.517,a.red,.263)
        g.text('入口' if not j else '出口',(2.14,-.272,3.02),.368,a.whiteled,width=1.282,depth=.054)
    # Small flat-roofed office, behind the short service lane.
    shape=[(24.51,7.39),(21.677,-3.47),(24.991,-3.244),(21.45,-19.526),
           (30.521,-21.587),(30.07,8.57)]
    n.prism(shape,.142,3.144,a.white)
    n.prism(shape,3.143,3.361,a.slate)
    for p,q in _edges(shape):
        g,w=_outward(n,p,q)
        if w<5:continue
        _grid(g.local((.71,-.061,1.313)),a,w-1.41,1.372,max(2,round(w/1.42)),1,a.grey,a.steel,.062)
        g.box((w/2,-.072,3.2),(w+.19,.34,.218),a.dark)
    # Keep the mapped mast exposed. The northern and southern roofs are split.
    _cycle_shelter(n,a,37.13,-20.281,22.894,6.26)
    _cycle_shelter(n,a,36.38,12.94,6.494,6.12)
    for x,y,w,d in [(23.73,-13.63,1.39,1.04),(26.04,-6.03,1.46,.741),(27.43,2.33,1.65,1.19)]:
        _roofplant(n.local((0,0,3.344)),a,x,y,w,d,.633)
    f,w=_outward(n,(4.31,-19.43),(15.95,29.31))
    _plant(f,a,w*.5,-.694,w,1.077,.372)
    for i in range(3):
        x=12.43+7.51*i
        _plant(n,a,x,-25.858+.041*x,5.98,1.14,.43)
    for x,y,h in [(10.55,-25.491,8.92),(18.07,-25.06,9.41),
                  (24.36,-24.84,8.95),(39.35,24.31,8.46)]:
        s.tree((x,y,.516 if y<0 else .142),h)
    # Ground parking follows the rail viaduct. The service entrance at y=35
    # remains free, as does the public bus stop at approximately y=75.
    park=[(18.42,38.97),(42.026,38.97),(42.09,107.16),(39.026,135.398),
          (37.985,148.281),(31.169,108.839),(25.448,69.603)]
    n.prism(park,-.035,.046,a.mortar)
    _block(s,n,park)
    def row(c,number,step,missing):
        for i in range(number):
            x=step*i
            c.box((x-step*.5,0,.055),(.072,5.392,.013),a.ivory)
            if i in missing:continue
            s.car(c.xyz((x,0,.046)),c.a+pi/2+a.rooms.uniform(-.055,.055))
        c.box((step*(number-.5),0,.055),(.072,5.392,.013),a.ivory)
    row(n.local((39.026,41.74,0),pi/2),20,3.01,(3,8,15))
    row(n.local((22.68,42.79,0),pi/2-.231),9,3.156,(0,2,5))
    # Parallel parking on the tapered northern approach.
    for i in range(4):
        y=105.23+i*5.89
        x=38.41+.1*i
        n.box((x,y-2.841,.056),(2.38,.077,.015),a.ivory)
        if i!=2:s.car((x,y,.046),pi/2+.017)
    for j in range(4):
        y=8.36+j*5.75
        x=15.462+.239*y
        n.box((x,y-2.743,.161),(2.77,.066,.016),a.ivory,.23)
        s.car((x,y,.142),pi/2-.239+a.rooms.uniform(-.06,.06))
    _west_railing(n,a,(18.48,39.27),(25.37,69.32),1.19)
    _west_railing(n,a,(25.37,69.32),(31.08,108.73),1.19)
    # Parking entrance booth and access lane.
    n.box((21.09,41.09,1.43),(2.05,1.58,2.764),a.satin)
    n.box((21.09,41.09,1.883),(2.14,1.641,1.248),a.grey)
    n.box((21.09,41.09,2.84),(2.38,1.849,.213),a.slate)
    n.box((21.011,30.92,.781),(.382,.438,1.44),a.yellow)
    n.box((21.011,34.04,1.327),(.118,6.11,.19),a.ivory)
    for j in range(8):
        n.box((21.011,31.387+j*.767,1.327),(.131,.329,.196),a.red)
    f=n.local((19.48,30.425,0),-pi/2)
    f.cyl((0,0,.01),(0,0,3.519),.057,a.steel,9)
    _plaque(f,0,-.122,2.911,1.767,1.183,a.bsky,.137)
    f.text('P',(0,-.168,3.081),.537,a.whiteled,width=.45,depth=.04)
    f.text('东源停车场',(0,-.168,2.572),.221,a.silk,width=1.253,depth=.039)
    # Southwest plaza. Tree island and service windows face the approach road.
    b=s.batch('站西南 · 警务亭和石砌树池')
    south=[(-.68,-74.112),(10.56,-72.29),(38.04,-71.563),(38.241,-73.12),
           (44.395,-73.012),(44.57,-118.316),(40.55,-121.76),(40.55,-165.317),
           (17.13,-165.37),(.343,-83.671)]
    b.prism(south,-.05,.14,a.granite)
    _block(s,b,south)
    _station_booth(s,b,a,3.849,-77.61,8.81,4.16,pi+.025)
    _street_flag(b,a,1.459,-74.115,-.285)
    # Granite raised bed and sparse, tall deciduous trees.
    garden=[(2.553,-82.317),(35.423,-81.224),(35.123,-104.931),(6.51,-106.841)]
    b.prism(garden,.12,.681,a.scoria)
    b.prism(garden,.679,.817,a.coping)
    lawn=s.mat('成府 · 站西草木','#5a6d3d',kind='grass')
    b.prism([(3.018,-82.608),(35.027,-81.612),(34.814,-104.506),
             (6.83,-106.342)],.811,.834,lawn)
    for p,q in _edges(garden):
        f,w=_outward(b,p,q)
        if p[1]<-103. and q[1]<-103.:
            for x in (.227*w,.783*w):_plant(f,a,x,-.773,.368*w,1.04,1.026)
        else:_plant(f,a,w*.5,-.773,w-1.22,1.04,1.026)
    for dy in (0,1):
        for i in range(5):
            x=8.93+5.26*i+dy
            y=-86.04-14.37*dy+.049*x
            s.tree((x,y,.834),a.rooms.uniform(8.5,13.36))
            b.cyl((x,y,.841),(x,y,.881),.718,a.scoria,15)
    for y in (-89.156,-96.982):
        b.box((20.921,y,.994),(19.51,1.11,.316),a.hedge,.029)
    # Granite steps and accessible paved connection to the bicycle shelter.
    for j in range(4):
        b.box((19.473,-106.79+j*.31,.172+j*.094),(4.708,1.62-.294*j,.32+.19*j),a.scoria,.037)
    f=b.local((7.11,-111.715,0),-pi/2+.16)
    f.box((8.161,4.038,1.802),(16.322,8.076,3.341),a.wall)
    f.box((8.161,4.038,3.434),(17.862,9.061,.343),a.cream)
    f.box((8.161,4.038,3.716),(16.726,8.581,.323),a.dark)
    f.box((8.161,4.038,3.963),(15.781,7.988,.237),a.coping)
    for p,q in _edges(_rect(0,0,16.32,8.071)):
        g,w=_outward(f,p,q)
        _grid(g.local((.83,-.104,1.943)),a,w-1.66,1.021,round(w/1.14),1,a.grey,a.dark,.071)
        for z in (.374,.615,.856,1.097,1.338,1.579):
            g.box((w*.5,-.023,z),(w,.066,.024),a.scoria)
    for x in (5.13,12.34):
        _plaque(f,x,-.25,1.618,2.14,2.96,a.slate,.351)
        _plaque(f,x,-.368,1.427,1.327,2.371,a.eclipse,.197)
        f.box((x,-.381,1.422),(.088,.061,2.41),a.satin)
        f.box((x,-.782,3.037),(2.379,1.759,.188),a.satin)
    _plaque(f,1.837,-.311,1.814,.823,2.211,a.prussian,.234)
    f.text('公共卫生间',(1.853,-.368,2.227),.197,a.silk,width=.783,depth=.044)
    f.text('WC',(1.853,-.369,1.652),.275,a.ivory,width=.552,depth=.046)
    # Twin canopies. Bicycle rows are populated by the common street pass.
    c=s.batch('站西南 · 自行车棚和栏杆')
    for x in (24.4,33.8):
        _cycle_shelter(c,a,x,-159.461,38.31,8.21)
    _west_railing(c,a,(12.07,-129.74),(17.71,-164.663),1.66)
    _west_railing(c,a,(17.71,-164.663),(39.97,-164.42),1.66)
    f,w=_outward(c,(12.07,-129.74),(17.71,-164.663))
    f.box((w*.5,2.06,.158),(w,3.21,.065),lawn)
    for i in range(5):
        s.tree(f.xyz((2.97+i*7.26,2.18,.205)),a.rooms.uniform(6.65,8.751))
    # The strip between the viaduct and the street narrows to the south.
    flat=[(17.33,-169.271),(40.57,-168.517),(40.937,-212.18),(24.481,-215.007)]
    c.prism(flat,-.049,.043,a.mortar)
    _block(s,c,flat)
    for i in range(12):
        y=-172.67-3.31*i
        c.box((37.597,y+1.656,.051),(5.744,.084,.012),a.ivory)
        if i in (0,4,8):continue
        s.car((37.59,y,.043),pi+a.rooms.uniform(-.069,.069))
    _west_railing(c,a,flat[0],flat[3],1.07)
    for j in range(6):
        x=19.674+1.272*j
        y=-171.671-7.884*j
        s.tree((x,y,.043),a.rooms.uniform(6.94,9.441))


def _lamps(s):
    """Local area lights follow the shared Blender twilight controller."""
    def w(x,y,z):
        return (_U_NW[0]+x*cos(_U_ANGLE)-y*sin(_U_ANGLE),
                _U_NW[1]+x*sin(_U_ANGLE)+y*cos(_U_ANGLE),z)
    for x in (4.91,14.11,23.34,31.88,35.54,44.81):
        s.light('优盛北门 · 暖光',w(59-x,-1.27,2.98),'#ffdfb2',102.,.84)
    for x,y in ((4.823,-4.862),(6.601,-2.962),(15.023,-1.272),(41.275,-1.289)):
        s.light('优盛 · 玻璃橱窗',w(x,y,3.257),'#ffe2bc',99.,.68)
    for y in (-14.9,-33.9,-49.5,-70.3,-89.4,-107.8):
        s.light('优盛西街 · 暖光',w(1.61,y,3.18),'#ffdeb2',81.,.74)
    s.light('波形灯雕 · 蓝光',w(41.6,8.1,1.22),'#4e9dff',117.,1.23)
    for x,y,z in [(117.1,-95.8,3.35),(123.4,-95.8,3.35),(124.9,-100.2,3.1),
                  (120.55,-93.99,3.27),(118.1,-97.48,2.86),(121.55,-102.42,2.94),
                  (116.71,-104.,3.57),(117.6,-97.1,7.51),(123.1,-95.84,7.88),
                  (124.7,-114.6,7.34),(125.73,-130.67,7.34)]:
        s.light('PAGEONE · 阅读灯',(x,y,z),'#ffc27b',106.,.79)
    for x,y in [(-63.4,-22.19),(-55.45,-22.12),(-199.3,-31.5),(-184.9,-31.3),
                (-279.21,-89.99),(-301.2,-90.01),(-310.01,-91.23)]:
        s.light('成府路 · 招牌灯',(x,y,2.61),'#ffdeae',78.,.76)


def _iron_grate(b,a,x,y,angle,h):
    """Recessed slots in a 700 mm cast frame seated on the local paving."""
    f=b.local((x,y,h),angle)
    f.box((0,0,.0005),(.701,.316,.009),a.dark)
    f.box((0,0,.004),(.651,.264,.004),a.rubber)
    for j in range(17):
        f.box(((j-8)*.038,0,.006),(.018,.274,.005),a.dark)
    for d in (-1,1):
        f.box((0,d*.061,.007),(.653,.014,.005),a.dark)


def _passages(s,a,group):
    """Join the shops to the shared street mesh without changing public lots."""
    from siteplan import Plan, WAY, paint, parts
    from shapely.geometry import Polygon, box, MultiLineString
    from shapely.ops import unary_union, split
    from shapely import remove_repeated_points
    p=Plan(s.blocks,s.skip_ids)

    def uncovered(shape):
        mask=unary_union([v.intersection(shape.envelope) for v in
                          (p.drive,p.paths,p.sidewalk,p.planted)])
        return shape.difference(mask)

    # Keep the municipal paver pattern continuous at the same height. The
    # shop kerbs stand above this path, independent of the road's sidewalk.
    stone=s.mat('市政 · 巷道 / Pavers','#8a8881',rough=.7,kind='cobble')
    s.group=group+'/03  华清嘉园 · Huaqing Garden'
    b=s.batch('华清嘉园 · 北门与沿街人行铺装')
    lane=Polygon(a.shop_edge+[(-227.41,-95.93),(-241.62,-96.39)]+
                 a.club_edge+[(-311.8,-78),(-273,-75),(-218,-72),(-166,-69),
                              (-112,-66),(-66,-61),(-23.95,-58.7),(-23.,-78.8)])
    # Penetrations include the two north gate piers and the tree closest
    # to the club steps. Tree coordinates refer to the common planting plan.
    exclusions=[Polygon(q) for q,d in s.blocks if lane.intersects(Polygon(q))]
    soil=s.mat('市政 · 土壤','#766b51',rough=.7,kind='soil')
    # Reserve the seven original centres before procedural planting. This
    # also keeps vehicle and tree clearance stable when lamp sites change.
    centres=[(-216.729,-82.917),(-228.748,-83.211),(-239.811,-85.546),
             (-239.352,-89.904),(-268.521,-87.026),(-281.833,-86.775),a.club_tree]
    for (x,y),height in zip(centres,[10.086,10.68,7.807,10.872,6.341,5.444,5.616]):
        s.tree((x,y,-.017),height,'sophora')
        f=b.local((x,y,0),a.club_angle)
        exclusions.append(Polygon([f.xyz((u,v,0))[:2] for u,v in _rect(-.79,-.79,1.58,1.58)]))
        f.prism(_rect(-.67,-.67,1.34,1.34),-.039,-.016,soil)
        for k in (-1,1):
            f.box((k*.73,0,-.004),(.12,1.58,.062),a.coping)
            f.box((0,k*.73,-.004),(1.34,.12,.062),a.coping)
    apron=uncovered(lane).difference(unary_union(exclusions))
    # Stone headers delineate the municipal herringbone from the shop lots.
    headers=p.paths.intersection(lane.envelope).buffer(.124,quad_segs=3)
    paint(b,remove_repeated_points(apron.intersection(headers),.00005),-.007,a.slate,tint=.49)
    paint(b,remove_repeated_points(apron.difference(headers),.00005),-.007,stone,tint=.47)
    for x,y,angle in [(-42.81,-67.96,.061),(-73.19,-70.227,.116),
                      (-109.96,-74.827,.094),(-145.15,-76.989,.063),
                      (-208.14,-80.628,.041),(-245.51,-83.61,.044)]:
        if apron.contains(box(x-.393,y-.217,x+.393,y+.217)):
            _iron_grate(b,a,x,y,angle,-.007)

    # Follow the kerb of the mapped service lane. Continue round the bookshop
    # into the small blue-green landing seen north of the cycling circuit.
    s.group=group+'/02  西街 · PAGEONE'
    b=s.batch('西街 · 书店和优盛广场衔接铺装')
    lane=WAY[925585356]['xy']
    # The low island inside the turn is continuous with the public paths.
    island=Polygon(lane[:6]+[(106.48,-70.23),(106.48,-61.24),(143.37,-59.94)])
    paint(b,uncovered(island),-.007,stone,tint=.47)
    hull=Polygon(list(reversed(lane[:8]))+[(143.5,-57),(228.4,-56.4),
                 (231.315,-59.8),(241.29,-70.6),(241.29,-78.41),
                 (231.11,-78.62),(157,-113),(154,-176),
                 (138,-176),(135,-157.5),(108.8,-157.5)])
    lots=Polygon(a.plaza_edge).union(Polygon(a.pump_edge))
    spare=uncovered(hull.union(Polygon(a.page_edge))).difference(lots)
    # The thin median between the public footway and cycleway is flush.
    pieces=[]
    for poly in parts(spare):
        if poly.centroid.y>-61:paint(b,poly,-.007,stone,tint=.47)
        else:pieces.append(poly)
    # A collinear junction in the OSM buffers generates a zero-area spike
    # at the left edge of the slope. Remove it before float32 conversion.
    deck=unary_union(pieces).buffer(-.0001,join_style=2).buffer(.0001,join_style=2)

    # The public path drops 167 mm below the mall vestibule. A single 1:35
    # incline over the full width allows rolling access. Continue the narrow
    # inlaid bands of the east square into this sloping stone, cutting each
    # band from its neighbour rather than stacking horizontal sheets.
    def line(x):
        if x>231.315:return -61.1475-(x-231.315)*10.9875/9.9825
        return -63.93+(x-145.9575)*2.7825/85.3575
    def height(x,y):return -.007+.167*max(0,min(1,(line(x)-y)/5.9))
    crest=[(x,line(x)-5.9) for x in (145.74,231.315,243)]
    incline=deck.intersection(Polygon(crest+[(243,-57),(145.74,-57)]))
    flat=deck.difference(incline)
    north=incline.intersection(box(145,-80,231.315,-58))
    def slope(geom,z,mat):
        for piece in parts(remove_repeated_points(geom,.00005)):
            ring=list(piece.exterior.coords)[:-1]
            if not piece.exterior.is_ccw:ring.reverse()
            b.face([(x,y,z(x,y)) for x,y in ring],mat,tint=.51)
    pale=s.mat('成府 · 广场石英白线带','#d5d3c8',.673,kind='stone')
    bands=[]
    u=b.local(_U_NW,_U_ANGLE)
    for j in range(14):
        x=60.33+1.367*j
        w=.424 if j!=10 else .613
        bands.append(Polygon([u.xyz((i,j,0))[:2] for i,j in _rect(x-.5*w,20,w,13)]))
    stripe=unary_union(bands)
    slope(north.intersection(stripe),height,pale)
    slope(north.difference(stripe),height,a.granite)
    slope(incline.difference(north),height,a.granite)

    # Kerb cut at the bookshop entrance with two solid splayed cheeks.
    # Its upper landing precedes the first run of narrow stone inlays.
    def lip(x):return -73.7775+(x-115.1475)*(.6225/8.67)
    def zcut(x,y):return .16*max(0,min(1,(lip(x)-y)/2.56))
    lo,hi=118.06,121.06
    cut=Polygon([(x,lip(x)+dy) for x,dy in ((lo,.03),(hi,.03),(hi,-2.56),(lo,-2.56))])
    slope(flat.intersection(cut),zcut,a.granite)
    flat=flat.difference(cut)
    for x,k in ((lo,-1),(hi,1)):
        wing=Polygon([(x,lip(x)+.03),(x+k*.911,lip(x+k*.911)),(x,lip(x)-2.56)])
        slope(flat.intersection(wing),lambda u,v:.16*abs(x-u)/.911+zcut(u,v),a.coping)
        flat=remove_repeated_points(flat.difference(wing),.00005)
    lane=p.drive.intersection(box(105,-158,147,-61))
    edging=lane.buffer(.214,quad_segs=3)
    paint(b,flat.intersection(edging),.16,a.coping,tint=.5)
    flat=flat.difference(edging)
    blue=s.mat('西街 · 泵道外场','#709698',.77,kind='cast')
    landing=Polygon([(115.9,-152.24),(117.72,-142.48),(131.79,-141.93),(133.19,-151.74)])
    paint(b,flat.intersection(landing),.16,blue,tint=.46)
    flat=flat.difference(landing)
    stonework=box(144,-75,232,-61)
    paint(b,flat.intersection(stonework),.16,a.granite,tint=.51)
    paint(b,flat.difference(stonework),.16,a.slate,tint=.5)

    # The existing mall and track already have vertical sides. Only close
    # the exposed edges, splitting them at both ends of the depressed kerb.
    edges=deck.boundary.difference(lots.boundary.buffer(.0003))
    cuts=MultiLineString([crest]+[[(x,-74),(x,-73)] for x in (lo-.911,lo,hi,hi+.911)])
    edges=split(edges,cuts)
    def top(x,y):
        if lo-.912<=x<=hi+.912 and abs(lip(x)-y)<.04:
            return .16*min(1,max(0,x-hi,lo-x)/.911)
        return height(x,y) if x>145.74 else .16
    for chain in getattr(edges,'geoms',[edges]):
        points=list(chain.coords)
        for (x,y),(u,v) in zip(points,points[1:]):
            if hypot(x-u,y-v)<.001 or max(top(x,y),top(u,v))<.0001:continue
            b.face([(x,y,top(x,y)),(u,v,top(u,v)),(u,v,-.02),(x,y,-.02)],a.coping)
    for x,y,ang in [(137.44,-73.386,.027),(112.35,-77.103,.861),
                    (109.98,-103.41,pi/2+.029),(111.45,-140.37,pi/2+.029)]:
        if flat.contains(box(x-.403,y-.403,x+.403,y+.403)):
            _iron_grate(b,a,x,y,ang,.16)


def build(s):
    """Append street architecture and reserve its individual lots in World."""
    a=Finishes(s)
    group=s.group
    try:
        s.group=group+'/01  优盛大厦 · U-Center'
        _uc_tower(s,a)
        _uc_podium(s,a)
        _uc_plaza(s,a)
        _mall_cafe(s,a)
        s.group=group+'/02  西街 · PAGEONE'
        _page(s,a)
        _pumptrack(s,a)
        s.group=group+'/03  华清嘉园 · Huaqing Garden'
        _huaqing(s,a)
        _huaqing_commercial(s,a)
        _community(s,a)
        s.group=group+'/04  东源大厦 · 金融学院'
        _northwest(s,a)
        s.group=group+'/05  成府路北 · 电影厅'
        _foodstreet(s,a)
        _cinema(s,a)
        s.group=group+'/06  站西 · Station forecourts'
        _station_west(s,a)
        s.group=group+'/07  橱窗与灯光 · Lighting'
        _lamps(s)
        _passages(s,a,group)
    finally:
        s.group=group

