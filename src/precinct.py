"""Southwest side of the Zhongguancun East Rd / Chengfu Rd junction.

The chamfer and rear court follow OSM 207890262. Residential tiers, glazed
bay groups, mechanical penthouses and commercial signs were counted from
the three street sides. The private courtyard frontage is an estimate.
"""
from siteplan import WAY
from math import sin,cos,pi,dist,atan2
from types import SimpleNamespace
import random
def palette(s):
    def m(n,c,k='plain',r=.53,f=.03,e=0.):return s.mat('转角住区  /  '+n,c,r,f,e,k)
    return SimpleNamespace(
        pink=m('浅赭外墙','#be7974','plaster'),rose=m('陶红附墙','#aa6560','tile'),
        paper=m('奶白墙砖','#d7c5b2','stucco'),plinth=m('柱脚','#85786c','cast'),
        ivory=m('楼层线脚','#dfcebc','stone'),shadow=m('凹缝','#383331','weathered'),
        drab=m('设备墙','#a69585','concrete'),cap=m('屋面','#737069','roof'),
        window=[m('灰窗 '+str(i),t,'glass',.164,.23) for i,t in enumerate(['#395061','#41535a','#343a46','#506779'])],
        silver=m('银铝合金','#c3bcb8','metal',.36,.48),black=m('暗灰钢','#313135','metal',.31,.51),
        rail=m('镀锌栏杆','#726e6a','weathered',.46,.45),
        grille=m('装饰格板','#333333','weathered',.41,.39),
        clear=m('商铺玻璃','#658287','clear',.12,.0),
        wall=m('暖灰内墙','#baad98','plaster',.63,.03,.056),
        stone=m('深灰石材','#3f3e3e','stone'),step=m('门槛','#87817c','cast'),walk=m('檐廊铺装','#a19b8e','paver'),
        leaf=m('超市绿','#336746','paint'),maroon=m('暗红','#842027','paint'),
        sign=m('灯箱字','#f7edde','light',.46,.06,2.83),red=m('红字','#ac3432','light',.39,.12,1.19),
        banner=m('门招','#fff6e6','light',.53,.01,.69),lamp=m('招牌暗灯带','#ffddac','light',.44,.02,4.81),
        bluedoor=m('蓝灰门','#173540','metal'),teal=m('灰蓝陶板','#364e61','tile'),green=m('种植带','#506239','grass'))
def quad(b,x,y,z,w,h,m,tint=None):
    b.face([(x-w*.5,y,z-h*.5),(x+w*.5,y,z-h*.5),(x+w*.5,y,z+h*.5),(x-w*.5,y,z+h*.5)],m,tint=tint)
def fan(b,p):
    b.box((0,-.215,.02),(.823,.37,.555),p.ivory)
    for x in (-.29,.29):
        b.box((x,-.194,-.294),(.072,.425,.068),p.rail)
        b.beam((x,-.347,-.305),(x,-.036,-.532),.054,.047,p.rail)
    b.cyl((-.106,-.401,.023),(-.106,-.432,.023),.232,p.shadow,18)
    for j in range(-4,5):
        u=j*.049
        b.box((-.106,-.435,.024+u),(2*(.236**2-u*u)**.5,.012,.014),p.silver)
    b.cyl((-.106,-.435,.023),(-.106,-.444,.023),.048,p.ivory,12)
    b.box((.277,-.404,.185),(.164,.028,.061),p.bluedoor)
    for a in range(5):b.box((.297,-.406,-.071+.049*a),(.104,.024,.013),p.drab)
    b.beam((.404,-.17,-.06),(.52,.025,-.28),.058,.055,p.rail)
def window(b,p,x,y,z,w,h,r):
    b.box((x,y,z),(w+.133,.107,h+.123),p.silver)
    n=4 if w>2.72 else 2 if w>1.27 else 1
    d=w/n
    for j in range(n):
        xx=x+(j+.5-n*.5)*d
        quad(b,xx,y-.059,z,d-.042,h,r.choice(p.window),r.random())
    if r.random()<.57:b.box((x,y-.062,z+h*.23),(w,.026,.043),p.silver)
    b.box((x,y-.022,z-h/2-.075),(w+.201,.236,.059),p.ivory)
def shop(s,b,p,r,i,w):
    fronts={
        1:[('WUMEI  物美',.23,p.leaf),('便民服务',.14,p.rose),('数字口腔',.316,p.grille),('',.314,p.teal)],
        2:[('',1.,p.teal)],
        3:[('妮尚 护肤造型',.48,p.grille),('爱秀  护肤造型',.52,p.grille)],
        4:[('宠氏  宠物家园',1.,p.stone)],
        0:[('',.48,p.teal),('便利店',.52,p.leaf)]}
    for z,ht in ((.1,.141),(.21,.116),(.33,.122)):
        b.box((w*.5,-1.37+z*2.85,z),(w+.03,2.75-5.54*z,ht),p.step)
    x0=0.
    for order,(name,fac,mat) in enumerate(fronts.get(i,[('',1.,p.stone)])):
        width=fac*w
        c=b.local((x0+width*.5,0,0));x0+=width
        if i>3 and i<7 and not name:
            c.box((0,-.157,4.12),(width,.32,8.23),p.drab)
            for k in range(round(width/4.3)):
                xx=(k+.5)*width/round(width/4.3)-.5*width
                window(c,p,xx,-.359,5.91,2.41,1.727,r)
                if k%4:c.box((xx,-.298,1.83),(2.74,.15,2.96),p.grille)
                else:
                    c.box((xx,-.329,1.707),(1.44,.135,2.884),p.bluedoor)
                    c.box((xx,-.722,3.202),(2.42,1.15,.144),p.stone)
            continue
        n=max(2,round(width/2.22));d=width/n
        c.box((0,-.379,7.63),(width+.034,.795,1.23),p.stone)
        c.box((0,-.472,6.392),(width+.069,.912,1.135),mat)
        c.box((0,-.223,5.76),(width,.585,.336),p.shadow)
        if i==3:
            for j in range(17):c.box((0,-.958,5.81+.136*j),(width-.052,.086,.057),p.grille)
            if order==0:
                for j,t in enumerate('妮尚护肤造型'):
                    c.text(t,(-.47*width,-1.039,7.49-j*.86),.617,p.sign,width=.635,depth=.058)
            else:
                c.box((0,-.983,4.39),(width-.08,.134,2.87),p.grille)
                c.box((width*.28,-1.069,3.49),(width*.402,.145,1.52),p.banner)
                c.text('宠氏  宠物家园',(width*.28,-1.153,3.47),.46,p.red,width=width*.34,depth=.046)
        if name:
            c.text(name,(0,-1.049,6.385),.731,p.sign,width=min(width*.78,len(name)*1.157),depth=.075)
        for j in range(n):
            x=(j+.5-n*.5)*d
            c.box((x,-.067,2.99),(d,.147,5.24),p.wall if j%3 else p.stone)
            c.box((x-d/2,-.57,3.213),(.101,1.11,5.91),mat if j%4==0 else p.black)
            if j%5!=1:
                quad(c,x,-.883,3.008,d-.064,5.1,p.clear)
                c.box((x,-.412,3.33),(d-.14,.217,.153),p.wall)
                c.box((x,-.915,3.563),(d,.083,.119),p.black)
                c.box((x,-.093,3.821),(d-.182,.229,1.63),p.wall if j%5 else p.banner)
                if j!=n//2:
                    c.box((x,-.374,.729),(d*.773,.417,.73),p.drab)
                    for k in range(4):
                        xx=x+d*(k-1.5)*.174
                        height=r.uniform(.21,.82)
                        c.box((xx,-.417,1.115+height*.5),(d*.123,.225,height),r.choice([p.grille,p.rose,p.wall,p.rail]))
                else:
                    for k in (-1,1):
                        c.box((x+k*.113,-.945,1.557),(.031,.034,.94),p.silver)
                        c.box((x+k*.03,-.906,1.902),(.033,.04,2.824),p.black)
                c.box((x,-.546,5.397),(d*.791,.22,.066),p.lamp)
                if j%4==0:
                    s.light('橱窗  /  转角',c.xyz((x,-.515,4.616)),'#ffcf9a',64.,.215)
            else:
                c.box((x,-.364,2.97),(d-.021,.751,5.29),mat)
                if not name:c.box((x,-.76,1.74),(d*.808,.083,2.70),p.maroon)
        c.box((0,-1.042,8.279),(width+.06,.243,.161),p.ivory)
def build(s):
    p=palette(s)
    sohu_court(s,p,random.Random(33457774))
    r=random.Random(207890262)
    pts=[tuple(q) for q in WAY[207890262]['xy'][:-1]]
    s.skip(207890262);s.block(pts,.873)
    s.group='06  街坊与天际线  •  Urban fabric/07  成府路口西南侧  •  Southwest corner'
    b=s.batch('红墙住宅 · 立面与层板  /  Corner apartments')
    h0=8.475;step=2.887;top=h0+step*12
    b.prism(pts,-.17,h0,p.grille)
    b.prism(pts,h0,top-2*step,p.pink)
    b.prism(pts,top-2*step,top,p.paper)
    b.prism(pts,top,top+.297,p.cap)
    fan(s.batch('空调挂机  /  Ventilation',proto='redapt.cond'),p)
    shopfront=s.batch('成府路口 · 下店上宅  /  Corner shops')
    equipment=s.batch('住宅屋面  /  Stair cores')
    for i,(q,t) in enumerate(zip(pts,pts[1:]+pts[:1])):
        length=dist(q,t)
        a=atan2(t[1]-q[1],t[0]-q[0])
        e=b.local((*q,0.),a)
        shop(s,shopfront.local((*q,0),a),p,r,i,length)
        n=[6,18,5,11,6,8,16][i]
        pitch=(length-.79)/n
        e.box((length*.5,.046,h0-.029),(length+.133,.82,.34),p.ivory)
        for k in range(13):
            z=h0+step*k
            e.box((length*.5,-.047,z),(length+.098,.178,.149),p.ivory)
        for k in range(n):
            x=(k+.5)*pitch+.395
            v=e.local((x,0,h0))
            sheltered=(k in [2,5,10,13,16] if i==1 else k in [1,4,7,9] if i==3 else k in [2] if i==2 else k%4==1)
            attic=i in (1,3) and (k in (1,2,3,8,9,10,11,14,15))
            if sheltered:
                depth=r.choice([.93,1.24,1.32])
                v.box((0,-.5*depth,step*5.01),(pitch-.19,depth,step*10.04),p.rose)
                v.box((0,-.5*depth,step*11.),(pitch-.19,depth,step*2.),p.paper)
                for j in range(13):v.box((0,-.5*depth,step*j),(pitch-.045,depth+.184,.12 if j!=12 else .316),p.ivory)
            else:depth=0.
            attic_h=r.choice([.88,1.26]) if attic else 0.
            for j in range(12):
                z=(j+.55)*step
                w=pitch-.38 if sheltered else 1.11 if i==2 else min(1.41,pitch*.41)
                off=0. if sheltered or i==2 else .064 if k%3==0 else -.416
                window(v,p,off,-depth-.038,z,w,1.55 if sheltered else 1.411,r)
                if sheltered and depth>1:
                    for side in (-1,1):
                        d=v.local((side*(pitch-.18)*.5,-depth*.5,z),side*pi*.5)
                        quad(d,0,-.029,0,depth*.689,1.39,r.choice(p.window))
                        d.box((0,-.046,.481),(depth*.75,.092,.029),p.ivory)
                if not sheltered and r.random()<(.34 if i==2 else .70):
                    s.instance('redapt.cond',v.xyz((off+.877,-.116,z-.696)),a)
            if attic:
                v.box((0,-.076,step*12+.5*attic_h),(pitch-.111,.33,attic_h),p.paper)
            v.box((0,-.062,step*12+.624+attic_h),(pitch+.022,.414,.117),p.ivory)
            v.box((0,.018,step*12+.296+attic_h),(pitch+.018,.242,.567),p.paper)
        for xx in (.155,length-.225):
            e.cyl((xx,-.094,8.285),(xx,-.094,top+.316),.073,p.drab,8)
            for k in range(12):
                e.box((xx,-.107,h0+step*k+.663),(.188,.177,.054),p.rail)
    for i,(x,y,a,d,w) in enumerate([(-423,-106,.028,7.1,8.2),(-404,-110,.53,7.2,7.85),(-396,-132,pi/2+.028,8.11,9.21),(-398,-159,pi/2+.028,7.34,6.65)]):
        c=equipment.local((x,y,top+.29),a)
        h=3.928 if i==1 else 3.29
        c.box((0,0,h*.5),(d,w,h),p.paper)
        c.box((0,0,h+.118),(d+.432,w+.471,.278),p.ivory)
        c.box((0,0,h+.27),(d-.02,w-.034,.098),p.cap)
        for side in (-1,1):
            u=c.local((0,-.5*w*side,0),0 if side==1 else pi)
            for j in (-1,1):
                quad(u,j*d*.307,-.045,2.191,d*.27,1.518,p.shadow)
                for k in range(9):u.box((j*d*.307,-.071,1.531+.154*k),(d*.29,.097,.064),p.rail)
            u.box((0,-.058,1.011),(1.03,.198,2.088),p.grille)
        for j in (-1,1):
            u=c.local((d*.317*j,w*.134,0.))
            u.box((0,0,h+.594),(1.418,1.84,.735),p.drab)
            u.cyl((0,0,h+.944),(0,0,h+1.147),.565,p.grille,18)
        for j in range(4):
            u=c.local((d*.36,(j-1.5)*1.61,0.))
            u.cyl((0,.23,.18),(0,.23,h+.834),.071,p.rail,7)
        for j in (-1,1):
            c.cyl((j*d*.495,-w*.49,h+.229),(j*d*.495,-w*.49,h+1.472),.023,p.rail,6)
    for j in range(10):
        y=-114.32-j*5.49;x=-403.95+(y+114.32)*-.025
        c=equipment.local((x,y,top+.316),.025)
        c.box((0,0,.743),(2.32,1.96,1.582),p.drab)
        c.box((0,0,1.579),(2.658,2.187,.173),p.ivory)
        for side in (-1,1):quad(c.local((0,0,0),0 if side==1 else pi),0,-1.005,.843,1.722,.726,p.rail)
    # Block setback is small on the east and generous on the north. The
    # public pavement continues at street level. A separate forecourt steps up.
    apr=[(-435.75,-94.4),(-397.14,-93.41),(-386.53,-106.1),(-385.27,-170.76),(-391.3,-170.75),(-396.,-111.86),(-402.,-102.48),(-435.91,-102.98)]
    shopfront.prism(apr,-.095,.086,p.walk)
    s.block(apr)
    # The frontage is only three metres deep after allowing for the
    # shop steps. Keep the bays parallel to the kerb and a clear entrance.
    for x in (-432.08,-426.27,-417.63,-411.12,-405.26):
        y=-95.835+(x+432.08)*.019
        s.car((x,y,.087),.023+r.uniform(-.024,.017)+(pi if x<-423 else 0.))
    for y in (-113.4,-122.2,-142.2,-151.6,-161.5):
        x=-386.21-(y+120.)*.017
        s.tree((x,y,.087),r.uniform(8.58,11.95))
    s.stats['apartment_207890262']=dict(levels='12 residential, two-storey retail podium',eaves=top)

def sohu_court(s,p,r):
    """Street garden between the Sohu directory and the right of way.
    The two diagonal walkways connect the transport stop to the foyer.
    """
    from siteplan import poly,box,LineString,union,paint,parts,Point,AXES
    from shapely.geometry.polygon import orient
    s.group='06  街坊与天际线  •  Urban fabric/10  东路街心花园  •  Kerb gardens'
    b=s.batch('搜狐网络大厦前  /  Street gardens')
    stone=s.mat('东路 • 墨灰台阶','#898177',kind='cast')
    pavement=s.mat('东路 • 园路','#9a9285',kind='paver')
    topsoil=s.mat('东路 • 庭院土','#443729',kind='soil')
    ceramic=s.mat('东路 • 台基压顶','#c2b8a5',kind='stone')
    low=s.mat('东路 • 景观灯','#ffda94',.43,.06,5.5,'light')
    meadow=s.mat('东路 • 常青地被','#606639',kind='grass')
    hedge=s.mat('东路 • 卫矛','#43572d',kind='shrub')
    area=poly([(-421.42,-35.34),(-396.92,-34.44),(-389.13,-28.55),(-391.26,15.92),(-402.01,15.55),(-413.31,8.41),(-413.1,-3.),(-422.,-8.14)])
    area=area.difference(poly(WAY[33457774]['xy']).buffer(2.9)).difference(union([ax.polygon().buffer(ax.side+.425) for ax in AXES]))
    # The paving of the entrance abuts the existing platform at x=-402.
    join=poly([(-402.1,-34.04),(-401.14,42.49),(-352.,62.),(-355,-40.)])
    surface=area.intersection(join)
    paint(b,surface,.142,pavement,side=stone,base=-.046)
    paths=union([LineString(v).buffer(width) for width,v in [
        (2.93,[(-433,-9.62),(-409,-11.06),(-391,-24.67),(-385,-30.38)]),
        (2.34,[(-424,-44),(-413.8,-13.84),(-411.,6.22),(-392.,9.27)]),
        (1.8,[(-411,-11.71),(-389.,-10.61)]),
        (1.72,[(-404.,-33.33),(-404.75,-7.71),(-413.,9.2)])]])
    plots=area.buffer(-1.11).difference(paths)
    for pl in parts(plots):
        if pl.area<8.:continue
        inner=pl.buffer(-.261,join_style=2)
        if inner.area<2.:continue
        paint(b,pl,.431,stone,side=stone,base=-.081)
        paint(b,pl.buffer(.041).difference(inner),.517,ceramic,side=ceramic,base=.428)
        paint(b,inner,.48,meadow,side=topsoil,base=.426)
        line=inner.buffer(-.48)
        for q in parts(line):
            outline=q.exterior
            for i in range(round(outline.length/.815)):
                pt=outline.interpolate((i+.5)*.815)
                if pt.x<-408 and pt.y<-26:continue
                s.tree((pt.x,pt.y,.478),r.uniform(.61,.87),'bush')
        for q in parts(inner.buffer(-.237)):
            for l,d in zip(q.exterior.coords,list(q.exterior.coords)[1:]):
                if dist(l,d)<2.63:continue
                c=b.local((*l,.477),atan2(d[1]-l[1],d[0]-l[0]))
                c.box((dist(l,d)*.5,0,.1),(dist(l,d),.344,.199),hedge)
        s.block(list(pl.exterior.coords))
    old=[]
    for x,y,h,k in [(-395,-26.35,10.8,'plane'),(-399.1,-25.28,8.4,'plane'),(-398,-15.03,8.41,'plane'),
            (-395.2,-6.41,11.21,'plane'),(-398.4,-2.19,12.65,'pine'),(-401.64,-3.13,9.57,'pine'),(-402.11,2.35,10.92,'plane'),
            (-397.43,4.13,7.48,'pine'),(-408.7,-19.42,13.8,'plane'),(-408.6,-26.45,9.73,'plane'),
            (-417.17,-24.63,9.41,'plane'),(-398.3,12.92,11.73,'plane')]:
        if not plots.buffer(-.37).contains(Point(x,y)):continue
        s.tree((x,y,.478),h,k)
        old.append((x,y))
    for x,y in [(-393,-29.72),(-397.11,-11.43),(-396.9,7.47),(-412.3,-19.36),(-405.45,-29.55)]:
        if not area.contains(Point(x,y)):continue
        b.box((x,y,.519),(.19,.164,.825),p.rail)
        b.box((x,y,.933),(.17,.141,.134),low)
        b.box((x,y,1.011),(.204,.181,.038),p.black)
        s.light('东路 • 草坪灯',(x,y,.904),'#ffd491',11,.278)
    s.stats['street_garden_trees']=len(old)
