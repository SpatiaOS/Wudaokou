"""Map-derived apartment, laboratory and campus buildings plus the distant skyline.

Each parcel is materialised once. Geometry detail is by district and building
category, independent of the film cameras. Heights and exterior styles are
estimates when OSM carries no storey count.
"""
from siteplan import *
from shapely.geometry.polygon import orient
from types import SimpleNamespace
import re
def finishes(s):
    def m(n,c,k='plain',r=.67,f=.02,e=0.,**kw):return s.mat('街坊 · '+n,c,rough=r,metal=f,emit=e,kind=k,**kw)
    plaster=['#bbb3a0','#c8baa8','#bead97','#bebaae','#c6997f','#c0ad91','#d0cbc0','#baa394','#c2c2b4','#cabdaf','#ad7867']
    concrete=['#b2b4b3','#c2bdb4','#9a9b95','#d0cabe','#b1a795','#adb2b0']
    return SimpleNamespace(
        aprons={},
        plaster=[m('住宅'+str(i),c,['plaster','stucco','plaster','concrete'][i%4]) for i,c in enumerate(plaster)],
        masonry=[m('旧红砖'+str(i),c,'brick') for i,c in enumerate(['#af7961','#bb8065','#90574a','#9f8871'])],
        office=[m('幕墙'+str(i),c,'tile' if i%2 else 'stone') for i,c in enumerate(concrete)],
        line=[m('线脚'+str(i),c,'concrete') for i,c in enumerate(['#c0b7a6','#857f72','#a7aaac','#e2d7c3','#ada18a','#78524a'])],
        outer=[m('城区立面'+str(i),c,'urban',.62,.04,0.,pitch=[2.78,3.05,3.38,2.13][i%4],floors=[3.16,3.3,3.12,3.65][i%4]) for i,c in enumerate(plaster+concrete)],
        dist=[m('远景'+str(i),c,'city',.69,.06,0.,pitch=2.5+(i%3)*.4,floors=3.+(i%4)*.18) for i,c in enumerate(['#999789','#999086','#827161','#b4a793','#a8a594','#858587','#90a0a4','#b1b5b0','#766e6a','#89847e'])],
        roof=[m('平屋顶'+str(i),c,'roof') for i,c in enumerate(['#787974','#77766e','#7a7773','#686a69','#767777','#727370','#727778'])],
        tile=[m('坡屋面'+str(i),c,'plaster') for i,c in enumerate(['#855343','#914d36','#5c656a','#6b747d','#603e32'])],
        glass=[m('钢窗'+str(i),c,'glass',.14+(i%3)*.04,.24) for i,c in enumerate(['#344551','#415565','#415558','#30404c','#394b55','#252d31','#4b5657'])],
        frame=[m('铝窗框'+str(i),c,'metal',.39,.26) for i,c in enumerate(['#dedbd0','#a2a39f','#454a4a','#bec1c2','#494447'])],
        dull=m('窗洞','#282a29'),grey=m('灰蓝窗','#45606e','smoke',.24,.25),shade=m('暗间','#242825','paint'),
        zinc=m('屋顶管道','#908e87','metal',.55,.44),dark=m('檐口阴影','#51483f'),pipe=m('落水管','#958c80','metal',.48,.27),
        grille=m('护网','#6c6f6b','metal',.34,.53),ac=m('空调','#b8b4a6','paint',.62,.2),air=m('芦苇灰','#a7a496'),
        vents=m('风机','#414342','metal',.54,.31),crt=m('墙裙','#827c73','cast'),rail=m('栏板','#6b746e','lacquer',.33,.19),
        door=m('单元门','#374445','metal',.51,.58),sign=m('门牌蓝','#15528a'),letters=m('铭牌白','#fffcee','paint',.58,.02,.12),
        light=m('楼道照明','#ffcc86','light',.47,.04,1.5),panel=m('设备外壳','#b0b1aa','metal',.54,.35),
        blue=m('工地蓝','#396388'),wrap=m('脚手架绿','#497367','plaster'),safety=m('塔吊黄','#c98334','metal',.41,.34),
        scaffold=m('施工围挡','#bbc7be','paint'),works=m('基坑','#9c8162','court'),red=m('门廊红','#912a21','paint'))
def face(b,x0,x1,y,z0,z1,m,tint=None):
    if x0>=x1 or z0>=z1:return
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,tint=tint)
def templates(s,m):
    b=s.batch('室外机 / Condenser','cond')
    b.box((0,-.213,0),(.872,.362,.576),m.ac)
    b.cyl((-.095,-.4,0),(-.095,-.42,0),.234,m.vents,16)
    b.cyl((-.095,-.417,0),(-.095,-.432,0),.057,m.ac,10)
    for i in range(-4,5):
        a=math.sqrt(max(0,.223**2-(i*.049)**2))
        b.box((-.095,-.433,i*.049),(2*a,.012,.014),m.air)
    for x in (.229,.271,.313,.355):b.box((x,-.398,-.042),(.008,.015,.283),m.vents)
    for x in (-.284,.284):
        b.box((x,-.205,-.306),(.059,.447,.038),m.zinc)
        b.beam((x,-.036,-.523),(x,-.37,-.312),.036,.035,m.grille)
    b.box((.284,-.409,.198),(.192,.019,.056),m.blue)
    b.cyl((.435,-.195,-.19),(.56,-.034,-.367),.029,m.zinc,6)
    b=s.batch('屋面排风 / Cooling plant','roof_vent')
    b.box((0,0,.39),(1.19,1.19,.77),m.panel)
    for d in range(4):
        u=b.local((0,0,0),d*pi*.5)
        u.box((0,-.601,.435),(1.04,.031,.534),m.vents)
        for i in range(6):u.box((0,-.622,.221+i*.084),(1.045,.042,.023),m.air)
    b.cyl((0,0,.777),(0,0,.851),.515,m.ac,14)
    b.cyl((0,0,.845),(0,0,.877),.465,m.vents,18)
    for i in range(4):
        a=i*pi*.25
        b.box((0,0,.886),(.887,.018,.019),m.air,a)
    b.cyl((0,0,.877),(0,0,.903),.087,m.air,8)
    b=s.batch('屋顶水箱 / Tank','tank')
    b.cyl((0,0,0),(0,0,1.544),.786,m.zinc,16)
    for i in [.181,.621,1.199,1.519]:b.cyl((0,0,i),(0,0,i+.042),.809,m.panel,16)
    b.cyl((0,0,1.535),(0,0,1.768),.773,m.panel,16,.166)
def height(w,q,r):
    t=w['tags'];typ=t.get('building','yes');name=t.get('name','')
    x,y=q.centroid.coords[0]
    office=typ in ('university','school','commercial','college','office','hospital','hotel','retail') or any(k in name for k in ('大厦','商务','学院','中心','学校','大学','实验','饭店','酒店','医院','科学','研究','科技'))
    tier=3.88 if office else 3.08
    l,b=q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1]
    def number(key):
        a=re.search(r'[0-9.]+',t.get(key,''))
        if a:
            try:return float(a[0])
            except:pass
    h=number('height');lev=number('building:levels')
    if w['id'] in (122100013,916931904):return 17.85,6,False
    if name=='华源世纪商务楼':lev=6
    if name=='清华园站旧址':lev=1;tier=5.3
    if h and 2.5<=h<265:return h,max(1,round(lev or h/tier)),office
    if not lev:
        if q.area<57 or min(l,b)<5.2 or typ in ('shed','garages','garage','greenhouse','toilets','service','ruins','bungalow'):lev=1
        elif q.area<192:lev=r.choice([1,1,1,2]) if typ=='yes' else 3
        elif typ in ('school','kindergarten'):lev=4 if q.area>560 else 3
        elif typ in ('house','industrial'):lev=2
        elif abs(x-8)<160 and 86<y<488:lev=r.choice([5,6,6,6])
        elif x< -710 and -17<y<616:lev=r.choice([4,5,5,6])
        elif -96<y<50 and -800<x<-380:lev=r.choice([3,4,5])
        elif 210<y<760 and -620<x<5:lev=r.choice([4,5,6])
        elif office:lev=r.choice([5,5,6,8,9,10]) if q.area>960 else r.choice([3,4,5])
        elif q.area>1900 and min(l,b)>28:lev=r.choice([6,10,12,14])
        elif q.area>968 and max(l,b)<50 and min(l,b)>24 and (y<-190 or x>240):lev=r.choice([9,12,14,16])
        else:lev=r.choice([5,6,6,6,6,7])
    return max(3.2,lev*tier),int(max(1,lev)),office
def roof(s,b,m,q,h,wall,trim,details,rng,office,sloped):
    # Capped parapet profiles cover each edge. The fill remains continuous.
    p=q.representative_point()
    cx,cy=p.x,p.y
    corners=list(q.minimum_rotated_rectangle.exterior.coords)
    v,u,w=corners[:3]
    if dist(v,u)<dist(u,w):v,u,w=corners[1:4]
    width,depth=dist(v,u),dist(u,w)
    a=atan2(u[1]-v[1],u[0]-v[0])
    core=b.local((q.centroid.x,q.centroid.y,h),a)
    if sloped and width*depth<1.13*q.area and min(width,depth)>4.8:
        ht=min(3.,depth*.18);d=depth*.51;l=width*.51
        core.mesh([(-l,-d,.04),(l,-d,.04),(l,d,.04),(-l,d,.04),(-l+1.25,0,ht),(l-1.25,0,ht)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],rng.choice(m.tile))
        core.box((0,0,ht),(width-2.2,.24,.156),m.dark)
        for k in [-1,1]:
            core.box((0,k*d,.031),(width*1.024,.157,.18),m.dark)
        return
    paint(b,q,h+.01,rng.choice(m.roof))
    if details<2:
        if details and q.area>360:b.box((cx,cy,h+.97),(min(width*.21,7),min(depth*.31,4.6),1.91),trim,a)
        return
    inset=q.buffer(-1.36,join_style=2)
    if inset.is_empty:return
    if width>13 and depth>6.42:
        hub=b.local((cx,cy,h),a)
        sw,sd=min(8.15,width*.32),min(5.52,depth*.42)
        hub.box((0,0,1.344),(sw,sd,2.653),trim)
        hub.box((0,0,2.73),(sw+.32,sd+.32,.163),m.crt)
        hub.box((-sw*.22,-sd*.5-.053,1.08),(.96,.087,2.12),m.door)
        if details==3:
            for k in [1,-1]:
                hub.box((0,k*sd*.523,1.73),(sw*.47,.078,.528),m.vents)
                for i in range(4):hub.box((0,k*(sd*.523+.059),1.59+i*.109),(sw*.48,.058,.034),m.ac)
            if rng.random()<.45:
                s.instance('tank',hub.xyz((sw*.18,0,2.82)),a)
            if rng.random()<.65:
                for j in [0,.34]:
                    hub.cyl((j,0,2.8),(j,0,5.42+j),.038,m.grille,6)
                    for z in (5.33,4.95,4.54):hub.box((j,0,z),(1.276,.056,.042),m.zinc)
    # Rooftop exhaust banks and repeated vents follow the long axis.
    for k in (-1,1):
        for x in np.arange(-width*.41,width*.43,3.17 if office else 7.423):
            y=k*depth*.29
            u,v,z=core.xyz((x,y,.014))
            if not sh.contains_xy(inset,u,v) or (abs(x)<width*.135 and abs(y)<depth*.27):continue
            if office or (details==3 and rng.random()<.39):s.instance('roof_vent',(u,v,z),a,rng.uniform(.84,1.51))
            else:
                core.box((x,y,.397),(.785,.876,.781),trim)
                core.box((x,y,.813),(.974,1.03,.105),m.crt)
            if details==3 and sh.contains_xy(inset,*core.xyz((x+2.76,y,0))[:2]):
                core.box((x+1.44,y,.236),(2.85,.265,.244),m.zinc)
def entrance_step(batch,local,m,x,w):
    """Share one paving surface where opposing landings meet in a lane."""
    u,v,_=local.xyz((x,-.526,.0))
    i,j=int(u//5.),int(v//5.)
    pts=[local.xyz((x+dx*w,dy,0))[:2] for dx,dy in
         ((-.5,-1.151),(.5,-1.151),(.5,.099),(-.5,.099))]
    q=Polygon(pts)
    for a in range(i-1,i+2):
        for c in range(j-1,j+2):
            for existing in m.aprons.get((a,c),()):
                if q.intersects(existing):
                    q=q.difference(existing)
    # Keep object coordinates for door details away from shared corners.
    m.aprons.setdefault((i,j),[]).append(q)
    if abs(q.area-w*1.25)<.00001:
        local.box((x,-.526,.083),(w,1.25,.152),m.crt)
    elif q.area>.001:
        paint(batch,q,.159,m.crt,base=.007)
def level_facades(s,b,m,p,h,n,office,detail,trim,wall,rng,style):
    hd=detail==3
    q=orient(p,sign=1.)
    outline=list(q.exterior.coords)
    tiers=h/n
    glass=rng.choice(m.glass)
    frame=rng.choice(m.frame[:3] if not office else m.frame[-3:])
    first_door=True
    for (x,y),(u,v) in zip(outline,outline[1:]):
        length=hypot(u-x,v-y)
        if length<.67:continue
        a=atan2(v-y,u-x)
        e=b.local((x,y,0),a)
        if detail>1:
            e.box((length*.5,0,h+.203),(length+.055,.251,.418),trim)
            e.box((length*.5,-.023,h+.439),(length+.151,.335,.104),m.crt)
            e.box((length*.5,-.066,.58),(length+.065,.131,1.21),m.crt)
        if length<2.58:continue
        # Windows occupy both ends and sides, with narrower service walls.
        count=max(1,round((length-.6)/(2.33 if office else 3.24)))
        inc=(length-.55)/count
        if inc<1.41:continue
        balcony=not office and sin(a+pi/2)>.66 and length>12 and style%3!=1
        if hd and length>7.21:
            for loc in (.247,length-.26):
                e.cyl((loc,-.133,.4),(loc,-.133,h),.061,m.pipe,8)
                for f in range(0,n,2):e.box((loc,-.113,1.72+f*tiers),(.169,.154,.043),m.grille)
        for floor in range(n):
            mid=(floor+.561)*tiers
            if detail>1 and floor>0 and (office or floor%3==0) and length>6.:
                e.box((length*.5,-.052,floor*tiers+.172),(length+.09,.15,.14 if office else .122),trim)
            for k in range(count):
                xx=.275+(k+.5)*inc
                ww=min((.88 if office else .647)*inc,3.4)
                hh=min(2.55 if office else 1.82,tiers*(.644 if office else .582))
                gl=glass if rng.random()<.73 else rng.choice(m.glass)
                if floor==0 and length>7.0 and ((first_door and k==count//2) or (length>34 and k%6==2)):
                    first_door=False
                    wd=min(2.3,inc*.925)
                    e.box((xx,-.123,1.204),(wd,.204,2.399),m.door)
                    face(e,xx-wd*.43,xx+wd*.43,-.234,.79,2.29,glass)
                    if detail>1:
                        e.box((xx,-.584,2.677),(wd+.533,1.39,.171),trim)
                        entrance_step(b,e,m,xx,wd+.47)
                        e.box((xx,-.26,1.13),(.051,.053,2.235),frame)
                        e.box((xx,-.143,2.792),(.537,.15,.156),m.light)
                    continue
                wu=ww*.5;hu=hh*.5
                if detail==1:
                    face(e,xx-wu,xx+wu,-.055,mid-hu,mid+hu,gl)
                    continue
                face(e,xx-wu-.067,xx+wu+.067,-.038,mid-hu-.086,mid+hu+.075,frame)
                face(e,xx-wu,xx+wu,-.053,mid-hu,mid+hu,gl)
                face(e,xx-.032,xx+.032,-.064,mid-hu,mid+hu,frame)
                if hd:
                    e.box((xx,-.086,mid-hu-.058),(ww+.243,.276,.098),trim)
                    face(e,xx-wu,xx+wu,-.077,mid+hu-.414,mid+hu-.357,frame)
                    if rng.random()<(.08 if office else .312) and inc-ww>.78:
                        s.instance('cond',e.xyz((xx+inc*.358,-.085,mid-hu+.129)),a,scale=.85)
                if balcony and k%4 in (1,2) and floor>=1:
                    width=inc*.971;d=.898 if k%4==1 else .753
                    e.box((xx,-d*.5,mid-.902),(width,d,.74),trim)
                    e.box((xx,-d*.5,mid+1.221),(width+.005,d+.06,.144),trim)
                    face(e,xx-width*.469,xx+width*.469,-d-.016,mid-.54,mid+1.15,rng.choice(m.glass))
                    for t in (-.488,.488):e.box((xx+width*t,-d*.5,mid+.284),(.103,d,1.744),frame)
                    face(e,xx-width*.456,xx+width*.456,-d-.041,mid+.635,mid+.697,frame)
                    for mm in (-.154,.154):face(e,xx+mm*width-.034,xx+mm*width+.034,-d-.062,mid-.51,mid+1.22,frame)
                elif hd and floor>0 and not office and rng.random()<.068:
                    # A narrow rail and external grille; repeated angle brackets.
                    for t in (-.611,.133):e.box((xx,-.211,mid+t),(ww+.115,.046,.044),m.grille)
                    for t in range(8):e.box((xx-wu+t*ww/7,-.217,mid-.24),(.023,.026,.769),m.grille)
def structure(s,b,w,p,m,detail):
    rnd=random.Random(w['id'])
    h,n,office=height(w,p,rnd)
    style=rnd.randrange(23)
    wall=rnd.choice(m.office if office else (m.masonry if style%4==2 else m.plaster))
    trim=rnd.choice(m.line)
    if w['id'] in (122100013,916931904):
        wall=m.masonry[0 if w['id']==122100013 else 1]
        trim=m.line[0];style=2
    if detail==0:wall=rnd.choice(m.outer)
    # Preserve true mapped concavities and plate orientation.
    q=p.simplify(.105 if detail>1 else .25,preserve_topology=True)
    if q.area<8:return
    q=orient(q,sign=1)
    pts=list(q.exterior.coords)[:-1]
    if not q.interiors:
        b.prism(pts,-.155,h,wall)
    else:paint(b,q,h,wall,side=wall,base=-.155)
    if detail:
        sloped=not office and n<=7 and (style%6==0 or w['tags'].get('roof:shape','') in ('gabled','hipped'))
        if w['id']==122100032:sloped=True
        roof(s,b,m,q,h,wall,trim,detail,rnd,office,sloped)
        level_facades(s,b,m,q,h,n,office,detail,trim,wall,rnd,style)
    else:
        paint(b,q,h+.037,rnd.choice(m.roof))
    if detail>1 and w['tags'].get('name') and n>1:
        b.d.flags.setdefault('osm',[]).append(w['id'])
def construction(s,p,m):
    import renewal
    # Western living quarters of the University of Geosciences, under renewal.
    s.group='06  街坊与天际线  •  Urban fabric/02  西区改造  •  Renewal'
    b=s.batch('成府路20号院 / Construction and courtyards')
    plot=Polygon([(291,-56),(517,-48),(523,-244),(301,-249)])
    p.zone(plot)
    # Use the mapped construction and road envelopes, never draw over a mapped building.
    valid=plot.difference(p.footprint.buffer(1.)).difference(p.drive)
    paint(b,valid,-.006,m.works)
    near_valid=valid.buffer(.2)
    d=renewal.site(s,p,m)
    occupied=[]
    for a,c in zip(list(plot.exterior.coords),list(plot.exterior.coords)[1:]):
        length=dist(a,c);n=round(length/3.62)
        u=b.local((*a,0),atan2(c[1]-a[1],c[0]-a[0]))
        for i in range(n):
            x=(i+.5)*length/n
            if 28<x<36 or 110<x<116:continue
            if not near_valid.contains(Point(u.xyz((x,0,0))[:2])):continue
            u.box((x,0,1.24),(length/n-.023,.135,2.5),m.scaffold)
            u.box((x,0,.29),(length/n,.153,.48),m.blue)
            u.box((x,0,2.47),(length/n,.187,.156),m.blue)
    rng=random.Random(2516)
    for i,(x,y,wd,dp,n) in enumerate([(327,-96,47,18,8),(395,-91,50,17,10),(468,-93,49,18,11),(456,-156,34,19,6),(453,-205,43,18,9),(335,-201,42,18,4),(380,-205,30,17,6),(392,-155,28,16,3)]):
        if not valid.contains(box(x-wd*.51,y-dp*.51,x+wd*.51,y+dp*.51)):continue
        v=b.local((x,y,0),.04)
        occupied.append(box(x-wd*.54-.5,y-dp*.5-4.9,x+wd*.54+.5,y+dp*.5+1.5))
        renewal.frame(v,m,d,wd,dp,n,rng,('R1','R2','R3','R4','R5','C1','C2','C3')[i])
        for f in range(n):
            v.box((0,0,3.11*f+.18),(wd,dp,.36),m.crt)
            if f<n-2:
                v.box((0,0,3.11*f+1.55),(wd-.7,dp-.61,2.86),m.wrap)
                for k in (-1,1):
                    for j in np.arange(-wd*.5+1.827,wd*.5-1,3.5):
                        v.box((j,(dp*.5-.214)*k,3.11*f+1.66),(2.1,.228,1.761),m.dull)
            else:
                for x0 in np.linspace(-wd*.5+.5,wd*.5-.5,10):
                    for y0 in [-dp*.5+.5,0,dp*.5-.5]:v.box((x0,y0,3.11*f+1.66),(.745,.73,3.04),m.crt)
        v.box((0,0,3.11*n+.11),(wd,dp,.216),m.crt)
        for k in [-1,1]:
            v.box((0,k*(dp*.5+.13),n*3.11), (wd+.7,.173,2.67),m.wrap)
            for x0 in np.arange(-wd*.5,wd*.5,1.544):
                v.box((x0,k*(dp*.5+.27),n*3.11),(.068,.078,3.21),m.zinc)
    for j,(x,y,h,a) in enumerate([(395,-117,60,.27),(493,-179,71,2.99)]):
        if not valid.contains(Point(x,y)):continue
        occupied.append(box(x-2.1,y-2.1,x+2.1,y+2.1))
        v=b.local((x,y,0),a)
        v.box((0,0,.303),(4.24,4.24,.794),m.crt)
        for f in range(4):
            u=v.local((0,0,0),f*pi/2)
            u.box((.867,-.867,h*.5),(.169,.169,h),m.safety)
            for k in np.arange(.25,h-2.2,2.2):
                u.beam((-.87,-.86,k),(.87,-.86,k+2.2),.105,.105,m.safety)
                u.beam((-.87,-.86,k),(.87,-.86,k),.101,.101,m.safety)
        v.box((-9,0,h), (51.5,1.22,.64),m.safety)
        v.box((0,0,h+4),(.55,.51,9.2),m.safety)
        v.box((14,0,h),(5.1,2.2,1.9),m.crt)
        v.box((-1.76,1.12,h+1.3),(1.8,1.68,2.38),m.safety)
        v.box((-1.76,1.2,h+1.61),(1.837,1.691,1.54),m.grey)
        for end in (-33,-16,15):v.beam((0,0,h+7.8),(end,0,h+.2),.094,.096,m.zinc)
        v.box((-26,0,h-8.1),(.065,.075,16.2),m.vents)
        v.box((-26,0,h-16.3),(.67,.62,.876),m.safety)
    renewal.yard(s,b,m,d,valid,occupied,rng)
def surroundings(s,p,m):
    s.group='06  街坊与天际线  •  Urban fabric/04  山脊与远郊  •  Horizon'
    b=s.batch('西山与燕山  /  Relief')
    dem=np.load(ROOT/'geo/dem.npz')
    a=dem['grid'].astype(float)
    x,y=np.meshgrid(a,a)
    radius=np.hypot(x,y)
    z=(dem['elev']-53.4)*np.clip((radius-4800.)/3000.,0.,1.)-3.
    z=np.where(radius<10400.,np.minimum(z,-4),z)
    vs=np.stack([x.ravel(),y.ravel(),z.ravel()],axis=1)
    n=len(a);idx=np.arange(n*n).reshape(n,n)[:-1,:-1].ravel()
    faces=np.stack([idx,idx+1,idx+n+1,idx+n],axis=1)
    mt=[s.mat('远山 · '+str(i),col) for i,col in enumerate(['#667264','#585f52','#515e54','#454f47','#46534c'])]
    b.mesh(vs.tolist(),faces.tolist(),[mt[i] for i in np.clip(((z[:-1,:-1].ravel()+24.)/94.).astype(int),0,4)],smooth=True)
    ar=np.load(ROOT/'geo/distant.npz')['buildings']
    rr=random.Random(78311)
    for i,row in enumerate(ar.tolist()):
        if i%3000==0:b=s.batch('城市远界  /  District '+str(i//3000+1))
        x,y,l,d,h,a=row
        if h<3.4 or h>230:continue
        b.box((x,y,h*.5-2.3),(l,d,h+4.6),rr.choice(m.dist),a)
    s.stats['context_blocks']=len(ar)
def build(s,p):
    s.group='06  街坊与天际线  •  Urban fabric/01  住宅与校园  •  Neighbourhood'
    m=finishes(s)
    templates(s,m)
    batches={}
    count=[0,0,0,0]
    planrows=[]
    for w,q in p.lots:
        x,y=q.centroid.coords[0]
        if q.intersection(p.trunk).area>q.area*.32:continue
        er=nearer(x,y)
        if -895<x<435 and -645<y<754:
            er=min(er,min(path.path.distance(q) for path in AXES)+80.)
        detail=3 if er<153 else 2 if er<447 else 1 if er<788 else 0
        name=w['tags'].get('name') or w['tags'].get('addr:housename')
        if q.area>18000 and not name and detail<=1:detail=0
        if detail==3 and name:
            b=s.batch(name+'  /  '+str(w['id']))
        else:
            d=136 if detail>1 else 356 if detail==1 else 635
            key=(math.floor(x/d),math.floor(y/d),detail)
            if key not in batches:batches[key]=s.batch('街坊  '+str(round(key[0]*d))+' E   '+str(round(key[1]*d))+' N   /   '+str(detail))
            b=batches[key]
        structure(s,b,w,q,m,detail);count[detail]+=1
        if detail>=2:planrows.append([w['id'],round(x,1),round(y,1),name,round(height(w,q,random.Random(w['id']))[0],1),detail])
    s.stats.update(context_detail_counts=count,near_parcels=planrows)
    construction(s,p,m);surroundings(s,p,m)
