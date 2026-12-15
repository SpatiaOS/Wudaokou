"""Shared bikes, parked e-bikes, front baskets, locks and parking furniture."""
from math import cos,sin,pi,sqrt
from types import SimpleNamespace
import random
def mats(s):
    def m(name,c,k='paint',r=.421,f=.21,e=0):return s.mat('骑行 · '+name,c,r,f,e,k)
    return SimpleNamespace(
        body=[m('美团黄','#f9bf16'),m('哈啰蓝','#1582ca'),m('青桔绿','#26b296'),m('市民车','#343633'),m('珍珠白','#dee2da'),m('绯红','#b53d2c')],
        plastic=m('塑料','#26282c','plain',.56,.1),black=m('车胎','#171b1c','weathered',.73,.031),
        metal=m('镀锌','#969696','metal',.28,.78),spoke=m('钢丝','#999e99','metal',.34,.77),dark=m('钢管','#2b3030','metal',.54,.41),
        alloy=m('铝合金','#bbbcb8','metal',.285,.72),gloss=m('灯罩','#d7e3e5','lacquer',.11,.27,.34),red=m('反光片','#bb1c0f','lacquer',.264,.18,.32),
        white=m('字样','#f2eee2','plain',.44,.08),blackletter=m('字样黑','#2b2b2a','plain',.54,.08),
        yellow=m('反光板','#ed9a13','lacquer',.41,.11,.075),plate=m('车牌白','#dfdfda'),navy=m('车牌蓝','#1f476d'),
        pad=m('皮革','#292724','plain',.71,.01),sign=m('停车标识','#136393'),line=m('车位线','#ece8c9','stripe',.71,.05))
def tube(b,path,r,m,n=7):
    for p,q in zip(path,path[1:]):b.cyl(p,q,r,m,n)
def seat(b,pos,m,length=.228,w=.134,h=.063):
    # Curved saddle or long padded bench, tapered at the front.
    c=b.local(pos)
    nw=14
    v=[];f=[]
    for dz,k in [(-.5,.867),(-.21,1.),(.27,.975),(.5,.76)]:
        for i in range(nw):
            a=i*2*pi/nw
            v.append((cos(a)*k*length*.524,sin(a)*w*.5*k*(1.-cos(a)*.42),dz*h+.008*cos(a*2)))
    for j in range(3):
        for i in range(nw):
            u=j*nw+i;t=j*nw+(i+1)%nw
            f.append((u,t,t+nw,u+nw))
    f.append(tuple(range(3*nw,4*nw)));f.append(tuple(reversed(range(nw))))
    b.mesh(v,f,m,smooth=True)
def basket(b,pos,m,accent=None):
    c=b.local(pos)
    for z,rad in ((0,.009),(.227,.013),(.069,.005),(.143,.005)):
        a=.135+.121*z;w=.163+.196*z
        p=[(x*a,y*w,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]
        tube(c,p,rad,m.plastic)
    c.box((0,0,-.009),(.281,.333,.017),m.plastic)
    for d in (-1,1):
        for i in range(-6,7):
            c.cyl((d*.135,i*.026,0),(d*.163,i*.033,.227),.0046,m.dark,4)
        for i in range(-5,6):
            c.cyl((i*.027,d*.163,0),(i*.032,d*.207,.227),.0046,m.dark,4)
    c.box((.158,0,.127),(.018,.212,.101),accent if accent!=None else m.black)
    if accent!=None:
        c.box((.17,.032,.128),(.009,.091,.05),m.white)
        c.box((.17,-.05,.128),(.011,.043,.048),m.black)
def rim(b,m,rad,wire,rimpaint,color,e=False):
    b.torus((0,0,0),(0,1,0),rad-wire,wire,m.black if not rimpaint else color,36 if not e else 30,7)
    b.torus((0,0,0),(0,1,0),rad-1.589*wire,wire*.446,color if not rimpaint else m.alloy,34,5)
    if not e:
        for j in range(22):
            a=j*(pi/11);a1=a+.317*(-1)**j
            b.cyl((.041*cos(a1),.037*(-1)**j,.041*sin(a1)),((rad-.037)*cos(a),0,(rad-.037)*sin(a)),.00191,m.spoke,3)
        for j in (-1,1):
            b.box((.159*j,0,.109*j),(.071,.012,.024),m.yellow)
    else:
        for i in range(6):
            a=pi*i/3;b.beam((0,0,0),((rad-.062)*cos(a),0,(rad-.062)*sin(a)),.044,.036,m.rotor if hasattr(m,'rotor') else m.metal)
        b.cyl((0,-.031,0),(0,.031,0),.137,m.plastic,18)
        for d in (-1,1):b.cyl((0,d*.044,0),(0,d*.032,0),.101,m.metal,16)
    b.cyl((0,-.073,0),(0,.073,0),.045 if not e else .069,m.metal,13)
    b.cyl((0,-.088,0),(0,.088,0),.011,m.plastic,8)
def fender(b,point,r,sign,c,w=.035):
    f=b.local(point)
    for i in range(18):
        u=.37+i*.133;v=u+.133
        f.beam((sign*r*cos(u),0,r*sin(u)),(sign*r*cos(v),0,r*sin(v)),w*2,.012,c)
def bike(s,m,j,ver):
    rng=random.Random(4241+j*71+ver)
    label=['美团单车','哈啰单车','青桔单车','自行车'][j]
    b=s.batch(label+f'  /  {ver}',proto=f'cycle.{j}.{ver}')
    color=m.body[j];frame=color if j!=1 else m.body[4]
    saddle=.88+rng.uniform(-.054,.105)
    rod=m.metal
    radius=.313 if j!=3 else .326
    # Steering of the front wheel is fixed individually, not tied to viewpoint.
    steer=rng.uniform(-.116,.115)
    rear=b.local((-.524,0,radius))
    front=b.local((.524,0,radius),steer)
    for d in (-1,1):
        u=rear if d<0 else front
        rim(u,m,radius,.0225,j==0 and ver==1,color)
        fender(u,(0,0,0),radius+.022,d,color if j!=3 else m.metal)
        for k in (-1,1):
            u.cyl((0,.063*k,0),(.298*d,.031*k,.15),.005,m.dark,5)
    rear.box((-.3,0,.156),(.031,.068,.078),m.red)
    # Welded frame, head tube, fork, stand and brakes.
    for k in (-1,1):
        tube(b,[(-.524,.063*k,radius),(-.072,.052*k,.282),(-.02,.032*k,.273)],.0135,frame)
        tube(b,[(-.524,.067*k,radius+.006),(-.451,.069*k,.466),(-.182,.02*k,.689)],.014,frame)
        tube(front,[(0,.062*k,0),(-.057,.062*k,.198),(-.095,.041*k,.358),(-.105,0,.416)],.0182,color)
    b.cyl((-.043,0,.27),(-.193,0,.744),.028,frame,9)
    b.cyl((-.185,0,.693),(-.262,0,saddle-.012),.0164,rod,8)
    b.cyl((-.19,0,.704),(-.205,0,.748),.035,m.plastic,8)
    seat(b,(-.248,0,saddle),m.pad)
    b.box((-.312,0,saddle-.041),(.067,.144,.037),color)
    b.cyl((.449,0,.627),(.363,0,.921),.033,frame,10)
    tube(b,[(-.067,0,.297),(.071,0,.347),(.195,0,.414),(.322,0,.569),(.437,0,.756)],.034,frame,9)
    if j==3:
        b.cyl((-.158,0,.647),(.395,0,.826),.019,frame,7)
    else:
        tube(b,[(-.117,0,.485),(.101,0,.431),(.238,0,.49),(.405,0,.814)],.013,color)
    for k in (-1,1):
        c=b.local((.247,.036*k,.507),pi if k>0 else 0)
        c.box((0,0,0),(.197,.017,.065),frame)
        if j<3:c.text(label,(0,-.012,0),.038,m.blackletter if j==0 else color if j==1 else m.white,width=.147,depth=.0022)
    b.cyl((.371,0,.886),(.335,0,1.011),.021,m.alloy,8)
    handle=b.local((.336,0,1.014),steer)
    for k in (-1,1):
        tube(handle,[(0,0,0),(.003,.094*k,.008),(-.03,.146*k,.058),(-.061,.251*k,.067)],.012,m.dark)
        handle.cyl((-.025,.143*k,.058),(-.067,.266*k,.067),.02,m.plastic,9)
        handle.cyl((-.026,.132*k,.049),(.039,.213*k,.054),.006,m.black,5)
        handle.cyl((-.026,.139*k,.048),(-.019,.161*k,.053),.024,rod,7)
        tube(handle,[(.009,.112*k,.038),(.091,.137*k,-.087),(.127,.068*k,-.21),(.065,0,-.30)],.0039,m.black,4)
    handle.box((-.012,0,.028),(.089,.104,.034),m.plastic)
    handle.box((-.012,0,.046),(.056,.073,.011),m.white)
    handle.box((-.012,0,.055),(.04,.044,.009),m.black)
    if j<3 or ver==1:
        basket(handle,(.253,0,-.289),m,color)
        handle.cyl((.319,0,-.319),(.372,0,-.319),.026,m.gloss,9)
        for k in (-1,1):handle.beam((.058,.017*k,-.141),(.192,.12*k,-.286),.016,.014,color)
    # Ring lock, chain case, cranks with reflectors, rear carrier and kickstand.
    rounded(b,(-.409,0,.626),(.147,.184,.156),.041,m.dark)
    rounded(b,(-.409,0,.697),(.132,.196,.044),.018,color)
    b.box((-.388,.025,.725),(.069,.103,.011),m.white)
    b.box((-.392,.032,.733),(.046,.043,.006),m.black)
    b.box((-.287,-.068,.309),(.486,.035,.125),color)
    b.cyl((-.051,-.097,.284),(-.051,.069,.284),.092,m.dark,16)
    b.cyl((-.051,-.104,.284),(-.051,-.096,.284),.073,color,16)
    a=rng.uniform(.1,2*pi)
    for k in (-1,1):
        pp=(-.054+.156*cos(a)*k,.113*k,.281+.156*sin(a)*k)
        b.cyl((-.051,.102*k,.283),pp,.0148,m.metal,7)
        b.box((pp[0],pp[1]+.042*k,pp[2]),(.077,.11,.024),m.plastic)
        b.box((pp[0]-.041,pp[1]+.044*k,pp[2]),(.006,.067,.012),m.yellow)
    b.cyl((-.347,.061,.302),(-.41,.216,.014),.012,m.dark,6)
    b.box((-.413,.211,.012),(.071,.031,.019),m.plastic)
    if j==3:
        b.box((-.561,0,.682),(.364,.161,.041),m.rotor if hasattr(m,'rotor') else m.dark)
        for k in (-1,1):b.cyl((-.616,.073*k,.683),(-.524,.062*k,.325),.008,rod,6)
def rounded(b,pos,dim,rad,mat):
    v=[];face=[];h=dim[2]/2
    r=min(rad,dim[0]*.49,dim[1]*.49,h*.99);n=6;ns=4*n
    for dz,mul in [(-h,.02),(-h+.134*r,.50),(-h+.5*r,.866),(-h+r,1.),(h-r,1.),(h-r*.5,.866),(h-.134*r,.5),(h,.02)]:
        for j,(u,w) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for l in range(n):
                a=(j+l/(n-1))*pi/2.
                v.append((pos[0]+u*(dim[0]*.5-r)+r*mul*cos(a),pos[1]+w*(dim[1]*.5-r)+r*mul*sin(a),pos[2]+dz))
    for j in range(7):
        for i in range(ns):
            a=j*ns+i;c=j*ns+(i+1)%ns;face.append((a,c,c+ns,a+ns))
    face.extend([tuple(reversed(range(ns))),tuple(range(7*ns,8*ns))])
    b.mesh(v,face,mat,smooth=True)
def electric(s,m,j):
    r=random.Random(12+j)
    b=s.batch('电动自行车  /  '+str(j),proto='moped.'+str(j))
    c=m.body[[4,3,5,2,4,1][j]]
    for d in (-1,1):
        offset=.565*d
        rim(b.local((offset,0,.244)),m,.244,.046,False,c,True)
        fender(b,(offset,0,.244),.261,d,c,.059)
        for t in (-1,1):
            b.cyl((offset,t*.078,.244),(d*.439,t*.102,.621),.026,m.metal)
    rounded(b,(.079,0,.194),(.936,.368,.079),0.037,c)
    rounded(b,(.065,0,.239),(.855,.372,.044),0.019,m.black)
    rounded(b,(-.285,0,.423),(.458,.376,.412),0.091,c)
    rounded(b,(-.516,0,.556),(.361,.349,.151),0.065,c)
    b.box((-.216,0,.637),(.481,.344,.073),m.plastic)
    seat(b,(-.288,0,.703),m.pad,.66,.386,.143)
    b.box((-.724,0,.619),(.068,.261,.108),m.red)
    b.box((-.765,0,.512),(.021,.187,.083),m.plate)
    b.cyl((.433,0,.241),(.415,0,.873),.087,c,10,.057)
    b.cyl((.413,0,.767),(.373,0,1.035),.039,m.alloy)
    b.cyl((.385,0,.956),(.515,0,.956),.093,m.black,18,.076)
    b.cyl((.501,0,.956),(.527,0,.956),.073,m.gloss,16)
    basket(b,(.611,0,.562),m,c)
    for d in (-1,1):
        b.box((-.24,d*.192,.497),(.347,.015,.068),m.dark)
        b.cyl((-.347,d*.061,.322),(-.427,d*.135,.012),.014,m.dark,6)
        b.cyl((.377,0,1.026),(.296,d*.294,1.057),.015,m.alloy)
        b.cyl((.313,d*.183,1.042),(.289,d*.3,1.06),.022,m.plastic)
        tube(b,[(.349,d*.146,1.043),(.372,d*.232,1.233),(.383,d*.281,1.234)],.008,m.dark)
        b.cyl((.36,d*.267,1.256),(.392,d*.267,1.256),.062,m.plastic,11)
        b.cyl((.356,d*.267,1.256),(.36,d*.267,1.256),.054,m.metal,11)
        b.cyl((.432,d*.129,.917),(.498,d*.129,.917),.027,m.yellow,9)
    b.box((-.67,0,.728),(.342,.269,.046),m.black)
    if j in (1,5):
        v=b.local((-.653,0,.923))
        v.box((0,0,0),(.418,.451,.376),m.body[0] if j==1 else m.body[1])
        v.box((0,0,.178),(.441,.468,.048),m.black)
        for d in (-1,1):
            v.box((d*.197,0,0),(.024,.46,.349),m.black)
            v.box((0,d*.23,-.089),(.419,.016,.028),m.white)
            for k in (-1,1):v.box((d*.21,k*.221,0),(.029,.028,.376),m.black)
def create(s):
    m=mats(s)
    for j in range(4):
        for v in range(2):bike(s,m,j,v)
    for j in range(6):electric(s,m,j)
    b=s.batch('入栏结算  /  停放区',proto='cycle.sign')
    b.cyl((0,0,-.03),(0,0,2.19),.036,m.metal,9)
    b.box((0,-.052,1.929),(.621,.059,.767),m.white)
    b.box((0,-.087,1.929),(.597,.018,.744),m.sign)
    b.text('P',(-.108,-.101,2.052),.308,m.white,depth=.004)
    b.text('非机动车停放区',(0,-.101,1.777),.068,m.white,width=.527,depth=.004)
    b.text('请入栏停放',(0,-.101,1.644),.049,m.white,width=.414,depth=.004)
    c=b.local((.129,-.108,2.01))
    for k in (-1,1):c.torus((k*.068,0,0),(0,1,0),.046,.007,m.white,12,4)
    for u,v in [((-.068,0),(-.022,.063)),((.068,0),(.046,.084)),((-.022,.063),(.046,.052)),((-.068,0),(0,0)),((-.022,.063),(0,0)),((0,0),(.046,.052))]:
        c.cyl((u[0],0,u[1]),(v[0],0,v[1]),.007,m.white,4)
    return m
