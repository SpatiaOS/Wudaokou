"""Beijing municipal fixtures. All structures are modelled in local metres."""
from siteplan import *
from model import World
from streets import flat,strip,arrow
from types import SimpleNamespace
def palette(s):
    def m(name,c,k='paint',r=.48,f=.12,e=0):return s.mat('公共设施  /  '+name,c,rough=r,metal=f,emit=e,kind=k)
    return SimpleNamespace(white=m('隔离栏烤漆','#dfded6','paint',.43,.18),black=m('封盖','#222426'),steel=m('镀锌管','#888986','metal',.49,.58),
        stainless=m('拉丝钢','#b1b5b5','metal',.34,.74),alum=m('拉丝铝','#c5c6c1','metal',.39,.53),steel2=m('旧钢','#60615d','metal',.53,.50),
        post=m('灯杆','#b6b4aa','metal',.42,.53),blue=m('交通蓝','#1255a1'),green=m('街道绿','#126445'),sign=m('反光白','#faf4dc','paint',.38,.13,.115),
        red=m('警示红','#be231c'),amber=m('反光橙','#ffb726','paint',.28,.11,.075),yellow=m('明黄','#f9c420'),cream=m('栏杆反光条','#f3e9a2'),
        grey=m('深灰','#383c40','metal',.56,.45),rubber=m('橡胶','#272526','plain',.87,.0),rust=m('锈蚀','#694734','cast',.76,.13),
        base=m('墩座','#827d77','concrete',.86,.02),panel=m('硬塑','#28362e'),garden=m('绿化带隔板','#407464','paint',.67,.17),
        planting=m('灌木分隔带','#464f27','grass',.83,.0),stone=m('花岗岩','#a59f92','stone',.70,.05),pave=m('深色石材','#766f63','sidewalk',.75,.06),
        dark=m('沥青黑','#1a1b1b','plain',.55,.03),shade=m('信号遮罩','#181a19','metal',.53,.45),shade2=m('外壳','#303436','metal',.56,.51),
        lens=m('熄灭信号灯','#151617','lacquer',.19,.18),stop=m('红灯','#ff2e1d','signal',.19,.13,8.),go=m('绿灯','#1bffd7','signal',.17,.16,6.),
        lamp=m('钠灯','#ffce88','streetlamp',.27,.1,88.),led=m('LED','#fff2d8','streetlamp',.16,.14,93.),ad=m('灯箱亮面','#ffefe0','light',.43,.0,1.42),
        canopy=m('钢棚','#514f4b','metal',.48,.61),glass=m('候车亭玻璃','#a5ccca','clear',.09,.04),poster=m('灯箱底','#ece9da','paint',.48,.03,.29),
        bus=m('公交红','#9b2929'),busg=m('公交绿','#007469'),map=m('公交图','#d0d8c5'),navy=m('霁蓝','#194160'),orange=m('砖橙','#e46739'),
        bin=m('再生蓝','#1f7192'),wood=m('木座椅','#966648','wood',.57,0),grass=m('黄杨','#718333','shrub',.62,0.),olive=m('冬青','#475825','shrub',.6,0),
        sage=m('新叶','#899040','shrub',.64,0),wire=m('架空线','#242322','plain',.58,.14),porcelain=m('瓷绝缘子','#a99882','lacquer',.37,.09))
def pole(b,x,y,h,r,mat,base=0,n=12):
    b.cyl((x,y,base),(x,y,h),r,mat,n,r*.71)
def arch(b,x,y,z,r,h,mat,wide=.019):
    pts=[(x-r,y,z),(x-r,y,z+h-r)]
    for j in range(1,7):
        a=pi-j*pi/6;pts.append((x+cos(a)*r,y,z+h-r+sin(a)*r))
    pts.append((x+r,y,z))
    for p,q in zip(pts,pts[1:]):b.cyl(p,q,wide,mat,6)
def medians(s,m):
    b=s.batch('京式白色护栏  /  Loop panel','bar')
    L=3.2
    for i in range(14):arch(b,(i+.5)*L/14,0,.135,.103,.912,m.white,.015)
    b.box((1.6,0,.152),(3.18,.040,.038),m.white)
    for x in [.01]:
        b.box((x,0,.045),(.235,.39,.081),m.steel2)
        b.box((x,0,.085),(.143,.22,.058),m.steel)
        b.box((x,0,.59),(.053,.053,1.06),m.white)
        b.box((x,0,1.13),(.076,.076,.038),m.white)
        for k in (-1,1):b.box((x,k*.03,.967),(.05,.007,.13),m.cream)
        b.box((x,0,.18),(.078,.079,.04),m.steel)
    b=s.batch('防撞端头  /  End bollard','endbar')
    b.cyl((0,0,0),(0,0,.125),.215,m.rubber,12)
    b.cyl((0,0,.125),(0,0,.85),.152,m.amber,12,.133)
    for h in (.29,.61):b.cyl((0,0,h),(0,0,h+.145),.151,m.black,12,.148)
    b.cyl((0,0,.845),(0,0,.884),.151,m.steel,12)
    # A three-metre raised green trough, concrete under folded metal.
    r=random.Random(3167)
    for i in range(4):
        b=s.batch('沿街冬青绿篱  /  Ligustrum '+str(i),'trough'+str(i))
        b.box((1.5,0,.172),(2.996,1.128,.344),m.base)
        b.box((1.5,0,.356),(3.,1.09,.103),m.planting)
        for sign in (-1,1):
            b.box((1.5,.569*sign,.094),(2.99,.029,.184),m.rust)
            b.box((1.5,.586*sign,.311),(2.985,.032,.37),m.garden)
            b.box((1.5,.59*sign,.504),(2.996,.053,.016),m.steel2)
            b.box((.028,.609*sign,.277),(.041,.018,.402),m.garden)
            for xx in (.12,2.88):
                b.cyl((xx,.574*sign,.427),(xx,.61*sign,.427),.013,m.stainless,6)
        # Small leaf clusters at slightly varying levels, no cards.
        for j in range(22):
            u=(j+.5)*3/22
            for k in range(8):
                v=(k-3.5)*.129
                h=.62+.045*sin(2.9*u+i)+r.uniform(-.025,.025)
                base=m.grass if r.random()<.21 else m.olive
                b.cyl((u,v,.43),(u+r.uniform(-.035,.035),v,h-.025),.128,base,5,.086)
                for _ in range(5):
                    x=u+r.uniform(-.088,.088);y=v+r.uniform(-.072,.072)
                    z=h+r.uniform(-.05,.017)
                    ang=r.random()*pi*2;a=cos(ang);c=sin(ang);w=.029;l=.059
                    b.face([(x-l*a,y-l*c,z-.03),(x+w*c,y-w*a,z),(x+l*a,y+l*c,z+r.uniform(0,.045)),(x-w*c,y+w*a,z)],r.choice([m.grass,m.olive,m.olive,m.sage]))
def swan(b,m,h,side,lamp):
    def piece(p):return (0,side*p[0],h+p[1])
    pts=[(0,-1.52),(.05,-1.07),(.22,-.59),(.49,-.21),(.78,.055),(1.27,.268),(1.99,.421),(2.77,.59)]
    for a,c in zip(pts,pts[1:]):b.cyl(piece(a),piece(c),.047,m.post,10,.046)
    # Rounded cast head and inset diffuser.
    v=b.local(piece((2.94,.585)),pi/2 if side==1 else -pi/2)
    v.prism([(-.36,-.095),(-.18,-.18),(.176,-.18),(.415,-.118),(.50,0),(.413,.118),(.176,.18),(-.18,.18),(-.36,.095)],-.066,.082,m.steel)
    v.box((.075,0,.092),(.47,.255,.048),m.alum)
    v.box((.063,0,-.077),(.61,.276,.044),lamp)
    for k in range(6):v.box((-.127+k*.067,0,.121),(.015,.249,.036),m.steel)
def lamps(s,m):
    for key,h,num in [('single',9.55,1),('double',10.9,2),('avenue',12.65,2)]:
        b=s.batch('弯臂灯  /  '+key,'lamp'+key)
        pole(b,0,0,h-1.,.113 if num==2 else .092,m.post)
        b.cyl((0,0,0),(0,0,.19),.208,m.steel2,12,.182)
        b.cyl((0,0,.188),(0,0,1.01),.15,m.steel,12,.13)
        b.cyl((0,0,1.01),(0,0,1.065),.126,m.stainless,12,.104)
        for k in (-1,1):
            b.box((k*.142,0,.58),(.018,.116,.325),m.steel2)
            for z in (.431,.723):b.cyl((.138*k,0,z),(.157*k,0,z),.012,m.stainless,6)
        for side in ([1,-1] if num==2 else [1]):swan(b,m,h,side,m.lamp if key!='single' else m.led)
        if key=='avenue':
            b.box((0,0,h-.37),(.112,.16,.86),m.steel)
            b.box((0,0,h-.16),(.066,2.68,.77),m.steel2)
            for k in range(10):b.box((0,-1.27+k*.277,h-.16),(.075,.018,.79),m.post)
def sign_plate(v,w,d,h,z,m,back):
    v.box((0,0,z),(w,d,h),back)
    v.box((0,-d*.51,z),(w-.08,.007,h-.08),m)
def street_sign(b,m,name,roman,direction,green=False):
    # Local +Y points along the street being read, the sign faces -Y.
    pole(b,0,0,3.34,.051,m.steel)
    b.cyl((0,0,0),(0,0,.11),.14,m.steel2,10)
    back=m.green if green else m.blue
    sign_plate(b,2.19,.075,.61,3.14,back,m.white)
    b.text(name,(0,-.054,3.23),.246,m.white,width=min(1.44,.31*len(name)))
    b.text(roman,(0,-.057,2.986),.092,m.white,width=min(1.53,len(roman)*.072),bold=False,depth=.012)
    for k in (-1,1):
        t=direction[0 if k<0 else 1]
        b.box((k*.898,-.052,3.14),(.259,.019,.508),m.white)
        b.text(t,(k*.9,-.084,3.21),.18,back,depth=.014)
        b.text({'南':'S','北':'N','东':'E','西':'W'}[t],(k*.9,-.084,3.012),.098,back,depth=.013)
    for z in (2.962,3.288):b.box((0,.052,z),(2.07,.036,.022),m.steel)
    for k in (-1,1):b.box((k*.48,.075,3.13),(.06,.07,.48),m.steel)
def signal(s,m):
    for key,lens in [('open',m.go),('closed',m.stop)]:
        b=s.batch('交叉口信号  /  '+key,'signal'+key)
        b.box((0,.032,0),(.429,.215,1.228),m.shade2)
        b.box((0,-.076,0),(.377,.031,1.178),m.shade)
        for z,mat in zip([.38,0,-.38],[lens if key=='closed' else m.lens,m.lens,lens if key=='open' else m.lens]):
            b.cyl((0,-.09,z),(0,-.116,z),.168,m.black,20)
            b.cyl((0,-.114,z),(0,-.131,z),.139,mat,24)
            for i in range(13):
                a=pi*(i/13*1.23-.115);c=a+pi*1.23/13
                p=lambda t,v:(cos(t)*.17,-.105-v,sin(t)*.17+z)
                b.face([p(a,0),p(c,0),p(c,.156+.09*sin(c)),p(a,.156+.09*sin(a))],m.shade)
        b.box((0,.182,0),(.068,.158,1.15),m.steel2)
        for z in (-.52,.52):b.box((0,.23,z),(.095,.167,.066),m.steel)
    for k,value in [('none',''),('50','50'),('40','40')]:
        b=s.batch('限速限停  /  '+k,'rdsign'+k)
        pole(b,0,0,3.15,.052,m.steel)
        b.cyl((0,0,0),(0,0,.13),.136,m.steel,12)
        b.cyl((0,.025,2.89),(0,-.083,2.89),.425,m.alum,36)
        b.cyl((0,-.084,2.89),(0,-.095,2.89),.407,m.red,36)
        b.cyl((0,-.096,2.89),(0,-.103,2.89),.337,m.sign if value else m.blue,36)
        if value:b.text(value,(0,-.134,2.885),.385,m.black,width=.50)
        else:
            b.beam((-.26,-.11,3.152),(.26,-.11,2.63),.032,.065,m.red)
        b.box((0,0,.91),(.133,.11,.193),m.alum)
def gantry(s,p,b,m,ax,t,side,key):
    # +X travel, +Y to the driver's left.
    t,offset=mount(p,ax,t,-side,.45,.41)
    a=ax.angle(t)+(pi if side<0 else 0.)
    x,y,z=ax.at(t,-side*(ax.w(t)+offset))
    if sh.contains_xy(p.footprint,x,y):return
    z=p.ground(x,y);root=(x,y,z)
    u=b.local(root,a)
    w=ax.w(t)
    pole(u,0,0,6.96,.136,m.steel)
    u.cyl((0,0,0),(0,0,.38),.227,m.steel2,12,.183)
    u.box((0,0,.09),(.55,.54,.18),m.base)
    for k in (-1,1):
        for l in (-1,1):u.cyl((k*.16,l*.16,.14),(k*.16,l*.16,.257),.028,m.stainless,6)
    length=w-.61+offset-.45
    for h,rad in [(6.15,.095),(6.58,.055)]:u.cyl((0,0,h),(0,length,h),rad,m.steel,12,rad*.77)
    for j in range(1,round(length)):
        u.cyl((0,j-.68,6.17),(0,j,6.55),.026,m.steel,6)
    p.reserve(x,y,.48)
    for l in [length-1.1,length-4.53]:
        if l<1.:continue
        coord=u.xyz((-.29,l,5.96))
        s.instance('signal'+key,coord,a-pi/2)
    # Side post box, ID and pedestrian request buttons.
    u.box((.258,0,1.16),(.29,.357,.56),m.steel2)
    u.box((.26,-.181,1.16),(.244,.018,.49),m.steel)
    u.box((.269,-.19,1.27),(.156,.015,.052),m.cream)
    for i in range(4):u.box((.26,-.191,1.08-.022*i),(.163,.02,.010),m.steel2)
    for i in (-1,1):
        v=u.local((0,0,2.61),i*pi/2)
        v.box((0,-.133,0),(.255,.198,.563),m.black)
        for k,c in [(1,m.stop),(-1,m.go)]:v.cyl((0,-.21,k*.126),(0,-.246,k*.126),.09,c if (k==1)==(key=='open') else m.lens,14)
def directional(b,m,roads):
    # Distance arrows bolted to a double-tube bridge arm.
    a,bottom,c=roads
    for h in [5.62,6.96]:
        b.cyl((0,0,h),(0,8.6,h),.076,m.steel,10,.055)
        b.cyl((0,0,h-.43),(0,2.09,h),.042,m.steel,8)
    pole(b,0,0,7.23,.147,m.steel)
    b.cyl((0,0,0),(0,0,.26),.222,m.steel2,10)
    v=b.local((-.103,5.06,6.31),-pi/2)
    sign_plate(v,6.74,.124,2.01,0,m.blue,m.sign)
    for k in [-2.95,-1.58,0,1.58,2.95]:v.box((k,.115,0),(.052,.069,1.97),m.steel)
    v.text(bottom,(0,-.095,.683),.337,m.sign,width=2.1)
    v.text(a,(-1.89,-.095,.117),.332,m.sign,width=1.99)
    v.text(c,(1.89,-.095,.117),.332,m.sign,width=1.99)
    for h in (-.51,):
        v.box((0,-.079,h),(4.7,.02,.065),m.sign)
        for k in (-1,1):
            v.beam((2.43*k,-.087,h),(2.13*k,-.087,h+.153),.022,.057,m.sign)
            v.beam((2.43*k,-.087,h),(2.13*k,-.087,h-.153),.022,.057,m.sign)
    v.box((0,-.075,-.271),(.074,.028,1.064),m.sign)
    for k in (-1,1):v.beam((0,-.088,.311),(.154*k,-.088,.035),.023,.072,m.sign)
def heqing_sign(s,p,m):
    """Southbound multi-line sign, on a single west-kerb post."""
    t=HQ.proj((6.41,63.17))
    x,y,_=HQ.at(t,HQ.w(t)+.734)
    b=s.batch('荷清路  /  成府路路口').local((x,y,p.ground(x,y)),HQ.angle(t)+pi*.5)
    p.reserve(x,y,.37)
    pole(b,0,0,6.745,.106,m.steel)
    b.cyl((0,0,0),(0,0,.217),.217,m.steel2,12)
    v=b.local((0,-.172,5.876))
    sign_plate(v,5.617,.131,2.95,0,m.blue,m.white)
    for h in (-1.136,-.561,.56,1.137):
        v.box((.0,.081,h),(5.457,.046,.052),m.alum)
        v.box((.0,.154,h),(.187,.213,.16),m.steel2)
    v.text('荷 清 路',(0,-.092,1.00),.426,m.sign,width=1.781,depth=.014)
    v.text('HEQING  Rd',(.0,-.092,.626),.161,m.sign,width=1.328,depth=.014)
    for side,label in [(-1,'学院路'),(1,'中关村大街')]:
        d=1.547*side
        v.text('成 府 路',(d,-.092,.316),.439,m.sign,width=1.863,depth=.014)
        v.text('CHENGFU  Rd',(d,-.092,-.053),.16,m.sign,width=1.664,depth=.014)
        v.text('（'+label+'）',(d,-.092,-.561),.309,m.sign,width=1.841,depth=.014)
    v.text('成府路路口',(.0,-.092,-1.116),.226,m.sign,width=1.502,depth=.014)
    v.box((0,-.086,-.419),(.074,.021,.762),m.sign)
    v.box((0,-.085,-.313),(1.108,.023,.076),m.sign)
    for side in (-1,1):
        for dz in (-.152,.152):v.beam((.619*side,-.092,-.313),(.413*side,-.092,-.313+dz),.021,.065,m.sign)
    v.box((-2.355,-.08,.991),(.657,.021,.776),m.sign)
    v.text('南',(-2.361,-.101,1.054),.322,m.blue,depth=.017)
    v.text('S',(-2.36,-.101,.757),.175,m.blue,depth=.017)
    v.text('（东升南路）',(1.836,-.097,.972),.217,m.sign,width=1.371,depth=.015)
def baofusi(s,p,m):
    """Single left turn sign at the SW end of Shuangqing Lu.
    The south boundary and the pole serving the cable span are kept apart.
    """
    t=130.91
    theta=SQ.angle(t)+pi
    px,py,_=SQ.at(t,-9.976)
    z=p.ground(px,py)
    v=s.batch('双清路  /  中关村东路 · 保福寺桥指路牌').local((px,py,z),theta)
    p.reserve(px,py,.424)
    pole(v,0,0,7.021,.119,m.steel)
    v.cyl((0,0,0),(0,0,.22),.194,m.steel2,12)
    v.cyl((0,0,6.99),(0,0,7.065),.138,m.alum,12)
    for k in range(6):
        x=.164*cos(k*pi/3);y=.164*sin(k*pi/3)
        v.cyl((x,y,.199),(x,y,.25),.022,m.post,6)
    for h in (5.876,6.751):
        v.cyl((0,0,h),(0,-6.181,h),.069,m.steel,12,.043)
        v.cyl((0,0,h),(0,-.685,h),.091,m.alum,12,.074)
        v.cyl((0,0,h-.217),(0,0,h+.227),.131,m.steel2,10)
    w=3.73
    b=v.local((-.164,-4.445,6.321),-pi/2)
    sign_plate(b,w,.128,1.98,0,m.blue,m.white)
    for x in (-1.71,-.86,0.,.86,1.71):
        b.box((x,.087,0),(.047,.041,1.878),m.steel)
        for h in (-.45,.43):b.box((x,.115,h),(.11,.055,.158),m.alum)
    b.text('中关村东路',(0,-.086,.544),.491,m.sign,width=2.573,depth=.008)
    b.text('ZHONGGUANCUN East Rd',(0,-.088,.189),.159,m.sign,width=2.58,bold=False,depth=.009)
    b.text('（北四环   保福寺桥）',(0,-.09,-.145),.346,m.sign,width=3.193,depth=.009)
    b.box((.102,-.082,-.62),(1.159,.012,.131),m.sign)
    b.face([(-.62,-.091,-.62),(-.24,-.091,-.832),(-.093,-.091,-.832),(-.314,-.091,-.62),
            (-.093,-.091,-.408),(-.24,-.091,-.408)],m.sign)
    # The junction has a transverse cable bundle and a rolled kerb lip on
    # the SW side of the minor access. Each cable terminates on a bracket.
    v=s.batch('双清路  /  支线过街线缆')
    pts=[(-277.18,295.69),(-292.95,310.97)]
    anchors=[]
    for i,(x,y) in enumerate(pts):
        z=p.ground(x,y)
        a=v.local((x,y,z),theta)
        a.cyl((0,0,0),(0,0,9.39),.17,m.grey,12,.095)
        for h in (8.18,8.75):
            a.box((0,0,h),(1.42,.112,.103),m.steel2)
            for j in (-.552,0,.552):
                a.cyl((j,0,h+.042),(j,0,h+.187),.051,m.porcelain,6)
        for y0 in (-.15,.15):
            a.box((.0,y0,7.84),(.203,.043,.521),m.steel2)
        a.box((.122,.0,8.045),(.18,.324,.09),m.black)
        p.reserve(x,y,.45)
        anchors.append(a)
    for j,x in enumerate((-.552,0,.552,-.552,0,.552,0)):
        h=8.357 if j<3 else 8.92 if j<6 else 7.87
        p0=anchors[0].xyz((x,0,h));p1=anchors[1].xyz((x,0,h))
        last=p0
        for k in range(1,18):
            t=k/17
            x1,y1,z1=[c+(d-c)*t for c,d in zip(p0,p1)]
            z1-=4*t*(1-t)*(.574+.018*j)
            v.cyl(last,(x1,y1,z1),.015 if j<6 else .044,m.wire,5)
            last=(x1,y1,z1)
def hardscape(s,m):
    b=s.batch('路边长凳 / Slatted seat','bench')
    for x in [-.717,.717]:
        b.box((x,0,.226),(.11,.46,.45),m.grey)
        b.box((x,0,.041),(.187,.539,.076),m.steel)
        b.beam((x,.163,.385),(x,.264,.824),.071,.072,m.steel2)
    for j in range(5):b.box((0,-.213+.104*j,.472),(1.89,.091,.043),m.wood)
    for j in range(3):b.box((0,.181+.022*j,.585+.097*j),(1.89,.038,.084),m.wood)
    for k in (-1,1):
        b=s.batch('分类废物箱  /  Recycling '+str(k),'waste'+str(k))
        b.box((0,0,.072),(.92,.482,.145),m.steel2)
        b.box((0,0,.565),(.093,.442,1.025),m.grey)
        b.box((0,0,1.077),(.989,.518,.061),m.grey)
        for j in (-1,1):
            tone=m.bin if j>0 else m.steel2
            b.box((.254*j,0,.463),(.396,.411,.692),tone)
            b.box((.254*j,0,.826),(.4,.406,.05),m.black)
            b.box((.254*j,0,.847),(.366,.368,.03),m.rubber)
            b.box((.254*j,-.209,.743),(.27,.015,.029),m.white)
            b.text('可回收物' if j>0 else '其他垃圾',(.254*j,-.216,.504),.05,m.white,width=.235,depth=.006)
            for i in (-1,1):b.box((.254*j+i*.153,0,.921),(.037,.27,.173),m.steel)
    b=s.batch('车止石柱  /  Bollard','bollard')
    b.cyl((0,0,0),(0,0,.63),.091,m.stainless,12)
    b.cyl((0,0,.53),(0,0,.604),.094,m.red,12)
    b.cyl((0,0,.626),(0,0,.67),.091,m.steel,12,.068)
    b.cyl((0,0,0),(0,0,.047),.168,m.steel2,12)
    b=s.batch('配电柜  /  Street cabinet','cabinet')
    b.box((0,0,.13),(1.43,.85,.26),m.base)
    b.box((0,0,1.052),(1.32,.777,1.62),m.steel)
    b.box((0,0,1.901),(1.396,.852,.086),m.steel2)
    for k in (-1,1):
        b.box((.325*k,-.404,1.05),(.628,.051,1.585),m.post)
        b.box((.046*k,-.438,1.05),(.048,.036,.204),m.grey)
        for y in [-.55,.435]:
            for j in range(6):b.box((.325*k,-.439,1.05+y+j*.033),(.439,.036,.013),m.steel2)
    b.box((.323,-.438,1.211),(.261,.034,.181),m.amber)
    b.text('配电箱',(.32,-.469,1.22),.064,m.black,width=.202,depth=.008)
    b=s.batch('花钵  /  Granite planter','planter')
    b.cyl((0,0,.015),(0,0,.576),.323,m.stone,14,.433)
    b.cyl((0,0,.549),(0,0,.621),.449,m.pave,14)
    b.cyl((0,0,.604),(0,0,.637),.383,m.planting,14)
    for j in range(24):
        a=j*2.39996;r=.32*((j+.5)/24)**.5;x,y=r*cos(a),r*sin(a)
        b.cyl((x,y,.635),(x*1.4,y*1.4,.891+.112*cos(4*a)),.041,m.olive,5,.113)
        b.cyl((x*1.4,y*1.4,.891+.112*cos(4*a)),(x*1.5,y*1.5,.936+.112*cos(4*a)),.048,m.orange if j%2 else m.yellow,6,.061)
def shelter(s,p,m,ax,x,y,name,lines,side):
    # Front glass opens toward the road. The bus board is next to the kerb.
    t=ax.proj((x,y))
    # Avoid the access road through the west end of Dongshengyuan. At
    # Xiwangzhuang there is a narrow service lane parallel with the carriageway.
    raised=ax is SQ
    if raised:t+=14.8
    elif ax is ZH and side>0:t+=5.3
    a=ax.angle(t)+(pi if side<0 else 0)
    w=ax.w(t);center=ax.at(t,side*(w+(3.63 if raised else 1.45)),.157 if raised else .145)
    if sh.contains_xy(p.footprint,*center[:2]):return
    b=s.batch('公交站  /  '+name).local(center,a)
    if raised:
        b.box((.22,0,-.105),(10.94,2.62,.21),m.pave)
        b.box((.22,-1.183,-.08),(10.91,.212,.174),m.stone)
        for i in range(32):
            b.box((-4.91+i*.331,-.848,.002),(.325,.259,.008),m.cream)
        for sign in (1,-1):
            u=b.local((.22+sign*5.47,0,0),0 if sign>0 else pi)
            u.mesh([(i,j,z) for (i,z) in [(0,-.213),(1.46,-.213),(1.46,-.177),(0,0)] for j in [-1.31,1.31]],
                   [(0,2,4,6),(1,7,5,3),(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0)],m.pave)
        p.zone(Polygon([b.xyz((xx,yy,0))[:2] for xx,yy in [(-6.77,-1.34),(7.2,-1.34),(7.2,1.34),(-6.77,1.34)]]))
    for off in [-4.15,0,4.15]:
        pole(b,off,.71,2.93,.086,m.canopy)
        b.box((off,.71,.096),(.38,.38,.19),m.steel2)
        b.beam((off,.711,2.65),(off,-1.11,3.06),.11,.138,m.canopy)
        b.beam((off,.711,2.19),(off,-.343,2.899),.085,.1,m.steel2)
    b.box((0,-.08,3.11),(9.18,2.25,.178),m.canopy)
    b.box((0,-.07,3.216),(9.37,2.35,.041),m.alum)
    b.box((0,-1.212,3.115),(9.096,.032,.108),m.bus)
    for i in (-1,1):
        b.box((i*2.13,-.817,3.016),(3.44,.103,.045),m.led)
        b.box((i*2.072,.761,1.566),(3.85,.052,1.912),m.glass)
        b.box((i*2.072,.676,.634),(4.153,.106,.123),m.canopy)
        b.box((i*2.072,.675,2.514),(4.1,.115,.114),m.canopy)
    u=b.local((-2.05,.639,1.565))
    u.box((0,0,0),(3.96,.157,1.824),m.steel2)
    u.box((0,-.094,0),(3.784,.041,1.68),m.poster)
    u.box((0,-.125,.64),(3.78,.029,.342),m.bus)
    u.text(name,(-.94,-.158,.64),.19,m.sign,width=min(1.61,len(name)*.215),depth=.008)
    u.text('北京公交   BEIJING PUBLIC TRANSPORT',(.941,-.158,.646),.075,m.sign,width=1.635,depth=.008)
    for j,route in enumerate(lines[:4]):
        h=.285-.297*j
        u.box((-1.54,-.13,h),(.586,.021,.257),m.busg if j%2 else m.blue)
        u.text(route,(-1.54,-.155,h),.17,m.sign,width=.35,depth=.01)
        color=m.navy if j%2 else m.busg
        u.box((.316,-.128,h+.046),(2.90,.013,.014),color)
        for q in range(18):
            i=-1.092+.165*q
            u.cyl((i,-.134,h+.052),(i,-.146,h+.052),.041 if q==7 else .025,m.red if q==7 else color,8)
            u.box((i,-.127,h-.056),(.023,.013,.097 if q%2 else .117),m.steel2)
            u.box((i+.044,-.127,h-.056),(.012,.013,.067),m.steel2)
    u=b.local((2.04,.656,1.58))
    u.box((0,0,0),(3.996,.172,1.796),m.canopy)
    u.box((0,-.107,0),(3.828,.052,1.659),m.ad)
    u.box((-.486,-.14,0),(2.824,.018,1.568),m.navy)
    u.text('书香海淀',(-.49,-.192,.24),.4,m.sign,width=1.96)
    u.text('全民阅读    共享美好',(-.49,-.187,-.246),.123,m.sign,width=1.897)
    for i in range(8):
        x=.997+i*.108
        u.box((x,-.142,-.23+.081*sin(i)),(.084,.025,.96+.14*sin(i)),[m.bus,m.green,m.navy,m.orange][i%4])
    b.box((4.92,-.366,1.683),(.656,.128,2.256),m.post)
    b.box((4.92,-.438,1.713),(.598,.053,2.098),m.poster)
    b.box((4.92,-.48,2.558),(.619,.039,.38),m.bus)
    pole(b,4.92,-.375,.71,.076,m.steel)
    b.text('公交站',(4.92,-.506,2.547),.138,m.white,width=.507,depth=.01)
    for j,l in enumerate(lines[:4]):
        b.text(l,(4.92,-.493,2.17-j*.344),.21,m.navy,width=.394,depth=.009)
    b.box((0,-.044,.465),(6.22,.411,.098),m.steel2)
    for j in (-2.86,-.82,.82,2.86):b.box((j,-.044,.213),(.085,.271,.43),m.canopy)
    for i in range(3):b.box((0,-.189+.15*i,.516),(6.19,.12,.021),m.alum)
    s.light(name+' • 候车亭',b.xyz((0,-.826,2.915)),'#ffecbb',78,2.7,'AREA',b.xyz((0,-2.5,0)))
    p.zone(Polygon([b.xyz((xx,yy,0))[:2] for xx,yy in [(-5,-1.65),(5.6,-1.65),(5.6,1.47),(-5,1.47)]]))
    for i in range(-5,6):p.reserve(*b.xyz((i,0,0))[:2],1.6)
def utility(s,p,m):
    s.group='05  城市地表  •  Public realm/07  电力与通信  •  Utilities'
    b=s.batch('架空线与瓷瓶 / Wires and insulators')
    def span(coords):
        prev=None
        for i,(x,y) in enumerate(coords):
            if sh.contains_xy(p.trunk,x,y):
                axis=min(AXES,key=lambda a:a.path.distance(Point(x,y)))
                t=axis.proj((x,y));a=axis.angle(t);u,v,z=axis.at(t)
                sign=1. if (y-v)*cos(a)-(x-u)*sin(a)>0 else -1.
                x,y,_=axis.at(t,sign*(axis.w(t)+.926))
            if sh.contains_xy(p.drive,x,y):
                axis=min(AXES,key=lambda a:a.path.distance(Point(x,y)))
                t=axis.proj((x,y));a=axis.angle(t);u,v,z=axis.at(t)
                sign=1. if (y-v)*cos(a)-(x-u)*sin(a)>0 else -1.
                t,d=mount(p,axis,t,sign,.976,.32)
                x,y,_=axis.at(t,sign*(axis.w(t)+d))
            z=p.ground(x,y)
            if not z or sh.contains_xy(p.footprint,x,y):continue
            p.reserve(x,y,.7)
            pole(b,x,y,10.83,.169,m.base,z,10)
            a=(atan2(coords[i+1][1]-y,coords[i+1][0]-x) if i+1<len(coords) else atan2(y-coords[i-1][1],x-coords[i-1][0]))
            u=b.local((x,y,z),a);nodes=[]
            for h,w,n in [(10.29,2.46,4),(9.63,1.71,3),(6.01,.75,2)]:
                u.box((0,0,h),(.103,w,.102),m.steel2)
                for k in [-1,1]:u.beam((0,0,h-.669),(0,w*.36*k,h),.046,.052,m.steel)
                for j in range(n):
                    off=(j/(n-1)-.5)*w*.87
                    u.cyl((0,off,h),(0,off,h+.26),.036,m.steel,6)
                    for t in range(3):u.cyl((0,off,h+.085+.05*t),(0,off,h+.11+.05*t),.07,m.porcelain,8,.057)
                    nodes.append(u.xyz((0,off,h+.252)))
            u.box((-.144,.017,3.82),(.283,.454,.571),m.steel2)
            if prev:
                length=dist(prev[0],nodes[0])
                if length<65:
                    for j,(start,end) in enumerate(zip(prev,nodes)):
                        v=start
                        for k in range(1,10):
                            t=k/9
                            w=tuple(a+t*(b-a) for a,b in zip(start,end))
                            w=w[:2]+(w[2]-4*t*(1-t)*length*(.015 if j<7 else .022),)
                            b.cyl(v,w,.012 if j<7 else .026,m.wire,4)
                            v=w
            prev=nodes
    span([(-341,5),(-345,45),(-347,91),(-351,138),(-352,180),(-334,239),(-307,264),(-279,294),(-247,328),(-217,358),(-185,391),(-151,425),(-120,456),(-88,488),(-54,524),(-22,558)])
    span([(-684,-60),(-638,-57),(-601,-56),(-561,-54),(-502,-50),(-458,-46),(-410,-45)])
    span([(-122,-37),(-80,-35),(-41,-31),(6,-32),(31,-28)])
    span([(113,-27),(155,-24),(189,-22),(229,-20),(252,-21)])
    span([(0,-73),(9,-117),(17,-160),(24,-203),(32,-244),(40,-275)])
def position_ok(p,x,y,d=1.2):
    if sh.contains_xy(p.footprint,x,y):return False
    return not any(abs(a-x)<r+d and abs(c-y)<r+d and (x-a)**2+(y-c)**2<(d+r)**2 for a,c,r in p.reserved)
def mount(p,axis,t,side,d,r):
    """Find clear paving on the same kerb where access lanes cut the sidewalk."""
    x,y,_=axis.at(t,side*(axis.w(t)+d))
    if not sh.contains_xy(p.drive,x,y):return t,d
    for _,dt,off in sorted((i*i+1.28*j*j,i,d+j) for i in range(-9,10) for j in (0,.42,.93,1.47,1.65,1.76,1.88,2.05,2.26,2.61,3.23,3.95)):
        if t+dt<1 or t+dt>axis.L-1:continue
        x,y,_=axis.at(t+dt,side*(axis.w(t+dt)+off))
        if p.ground(x,y)!=.145 or not position_ok(p,x,y,r):continue
        if p.sidewalk.contains(Point(x,y).buffer(r,quad_segs=2)):return t+dt,off
    return t,d
def layout(s,p,m):
    rng=random.Random(2860)
    s.group='05  城市地表  •  Public realm/04  公交站  •  Waiting'
    busloc=[(CH,-170,-75,'五道口',['86','307','331','375'],-1),(CH,-189,-49,'五道口',['331','375','398','438'],1),
            (CH,129,-36,'地铁五道口站',['307','331','375','398'],1),(CH,171,-57,'地铁五道口站',['331','375','398','632'],-1),
            (ZH,-362,-336,'东升园',['86','630','634'],1),(ZH,-339,-331,'东升园',['86','630','634'],-1),
            (HQ,21,75,'五道口北',['307','331','375'],-1),(WZ,251,133,'王庄路南口',['375','398'],1),
            (WZ,265,-114,'展春园西路北口',['86','398','660'],1),(WZ,287,-160,'展春园西路北口',['86','398','660'],-1),
            (CH,-770,-90,'清华园',['307','331','375','630'],-1),(CH,-780,-72,'清华园',['307','331','375','630'],1),
            (SQ,-220,372,'西王庄小区',['355','438','450','577'],-1)]
    for ax,x,y,n,lines,side in busloc:shelter(s,p,m,ax,x,y,n,lines,side)
    s.group='05  城市地表  •  Public realm/05  路口  •  Junction equipment'
    b=s.batch('信号灯与标牌 / Gantries')
    names={CH:('CHENGFU Lu','西东'),ZH:('ZHONGGUANCUN EAST Rd','南北'),SQ:('SHUANGQING Lu','南北'),HQ:('HEQING Lu','南北'),CJ:('CAIJING EAST Rd','南北'),WZ:('WANGZHUANG Lu','南北')}
    for j,(pt,ls) in enumerate(INTERSECTIONS):
        for ax,r in ls:
            t=ax.proj(pt)
            for k in (-1,1):
                q=t-k*(r+2.)
                if q<3 or q>ax.L-3:continue
                # Signal heads hang beyond the crossing from approaching traffic.
                u=max(1,min(ax.L-1,t+k*(r+.21)))
                if abs(u-t)<r*.72:u=q-k*1.32
                gantry(s,p,b,m,ax,u,k,'open' if ax in (CH,ZH) and not(ax is ZH and j==0) else 'closed')
                c=q-k*6.9
                c,offset=mount(p,ax,c,-k,.925,.24)
                x,y,_=ax.at(c,-k*(ax.w(c)+offset))
                if sh.contains_xy(p.drive,x,y):continue
                if not position_ok(p,x,y,.62):continue
                p.reserve(x,y,.5)
                who=ax.name;roman,directions=names[ax]
                if ax is WZ and y<-38:who='展春园西路';roman='ZHANCHUNYUAN WEST Rd'
                a=ax.angle(c)+(pi if k<0 else 0)
                v=b.local((x,y,p.ground(x,y)),a)
                street_sign(v,m,who,roman,directions if k>0 else directions[::-1],ax is not CH)
    for ax,x,y,side,words in [(CH,183,-40,1,('王庄路','成府路','展春园西路')),(CH,83,-43,-1,('财经东路','成府路','荷清路')),
         (CH,-289,-63,-1,('中关村东路','成府路','清华大学')),(CH,-470,-69,1,('清华大学','成府路','中关村东路')),
         (CH,-96,-54,1,('荷清路','成府路','财经东路')),(ZH,-370,38,-1,('五道口','中关村东路','中关村大街')),
         (ZH,-359,-177,1,('中关村大街','清华大学','五道口')),
         (WZ,270,58,-1,('学院路','展春园西路','五道口'))]:
        t=ax.proj((x,y));pos=ax.at(t,-side*(ax.w(t)+.62))
        if not position_ok(p,*pos[:2],.55):continue
        angle=ax.angle(t)+(pi if side<0 else 0)
        directional(b.local((*pos[:2],p.ground(*pos[:2])),angle),m,words)
        p.reserve(*pos[:2],.61)
    heqing_sign(s,p,m)
    baofusi(s,p,m)
    utility(s,p,m)
    for ax in AXES:
        s.group='05  城市地表  •  Public realm/06  '+ax.name+'  •  Street fixtures'
        for a,z in ax.spans(4.65,2.0):
            if z-a<4.6:continue
            if ax is ZH and a>990:continue
            if ax is SQ:
                if a>70:continue
                z=min(z,111.58)
            n=round((z-a)/3.2);d=(z-a)/max(1,n)
            for j in range(n):
                t=a+j*d
                x,y,_=ax.at(t)
                if nearer(x,y)>810:continue
                q=ax.at(t+d)
                s.instance('bar',(x,y,.001),atan2(q[1]-y,q[0]-x),(d/3.2,1,1))
            for t in (a,z):
                if nearer(*ax.at(t)[:2])<635:s.instance('endbar',ax.at(t),ax.angle(t))
        for sign in (-1,1):
            if ax in (CH,ZH,HQ,WZ):
                for a,z in ax.spans(6.4):
                    for t in np.arange(a,z-2.95,3.):
                        x,y,_=ax.at(t)
                        if nearer(x,y)>395:continue
                        if ax is CH:
                            if -210<x<-30 and (x<-108 or sign<0):continue
                            if -33<x<6 or 35<x<102:continue
                            if 127<x<266:continue
                        if ax is ZH and y>204:continue
                        if ax is HQ and y<109:continue
                        if ax is WZ and y<30:continue
                        if any(bax is ax and bsign==sign and abs(ax.proj((xx,yy))-t)<14 for bax,xx,yy,_,__,bsign in busloc):continue
                        if ax.w(t)-ax.edge(t)<3.5:continue
                        pos=ax.at(t,sign*(ax.edge(t)+.84),.002)
                        s.instance('trough'+str(rng.randrange(4)),pos,ax.angle(t))
            # Streetlight mounts: between the motor and service lanes, or at kerb edge.
            for i,t in enumerate(np.arange(16.+(14 if sign>0 else 0),ax.L-6.,31.6 if ax in (CH,ZH) else 35.5)):
                if ax.ends(t,3.4):continue
                x,y,_=ax.at(t)
                if nearer(x,y)>720:continue
                if ax is CH and 20<x<110:continue
                if ax is ZH and y>232:continue
                on_divider=(ax in (CH,ZH) and (x<-240 if ax is CH else y<204))
                off=(ax.edge(t)+.85 if on_divider else ax.w(t)+.72)
                if not on_divider:
                    t,off=mount(p,ax,t,sign,.72,.312)
                    off+=ax.w(t)
                x,y,_=ax.at(t,sign*off)
                if not on_divider and sh.contains_xy(p.drive,x,y):continue
                if not position_ok(p,x,y,.41):continue
                angle=ax.angle(t)+(pi if sign>0 else 0)
                kind='avenue' if ax is ZH and on_divider else 'double' if on_divider else 'single'
                base=(x,y,p.ground(x,y));s.instance('lamp'+kind,base,angle)
                p.reserve(x,y,.421)
                if nearer(x,y)<274:
                    for k in ([-1,1] if on_divider else [1]):
                        u=x-2.91*k*sin(angle);v=y+2.91*k*cos(angle)
                        h={'avenue':13.07,'double':11.32,'single':9.97}[kind]+base[2]
                        s.light('路灯  /  '+ax.name,(u,v,h-.118),'#ffaa5f' if on_divider or i%4 else '#ffdfb1',1640. if k>0 else 861.,.31,'SPOT',(u-1.5*k*sin(angle),v+1.5*k*cos(angle),0),2.48)
            for j,t in enumerate(np.arange(rng.uniform(12,45),ax.L-4,19.3)):
                if ax.ends(t,6.2):continue
                x,y,_=ax.at(t,sign*(ax.w(t)+rng.uniform(2.58,3.67)))
                if nearer(x,y)>313 or not position_ok(p,x,y,1.37):continue
                if ax is CH and 8<x<119:continue
                z=p.ground(x,y)
                if z<.1:continue
                kind=rng.choice(['bench','bench','waste1','waste-1','planter','cabinet'])
                a=ax.angle(t)+(0 if sign>0 else pi)
                s.instance(kind,(x,y,z),a)
                p.reserve(x,y,1.18 if kind=='bench' else .77)
                if j%3==0:
                    q,offset=mount(p,ax,t+3.32,sign,1.,.26)
                    u,v,_=ax.at(q,sign*(ax.w(q)+offset))
                    if sh.contains_xy(p.drive,u,v):continue
                    if not position_ok(p,u,v,.61):continue
                    s.instance('rdsign'+('50' if j%4==0 else '40' if j%4==1 else 'none'),(u,v,p.ground(u,v)),a+pi/2)
                    p.reserve(u,v,.365)
        # Short strings of retractable bollards, with gaps to access the pavement.
        for t,r in ax.junctions:
            for k in (-1,1):
                for d in (-1,1):
                    for i in range(5):
                        q=t+k*(r+3.6+i*1.76)
                        if q<2 or q>ax.L-2:continue
                        x,y,_=ax.at(q,d*(ax.w(q)+.519))
                        if not position_ok(p,x,y,.325):continue
                        z=p.ground(x,y)
                        if z>.1:
                            s.instance('bollard',(x,y,z))
                            p.reserve(x,y,.234)
def build(s,p):
    s.group='05  城市地表  •  Public realm/05  基础设施  •  Fixtures'
    m=palette(s);medians(s,m);lamps(s,m);signal(s,m);hardscape(s,m)
    layout(s,p,m)
    s.stats['fixed_lights']=len(s.lights)
