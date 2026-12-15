"""Planting plan, tree pits and understory with rail, facade and utility setbacks.

The densest specimens and grilles follow boulevard sections. Mapped tree points
are honoured when clear. Courtyard, woodland and park planting are estimates.
"""
from siteplan import *
import nursery,metro
from types import SimpleNamespace
def accessories(s,foliage):
    def mat(name,c,k='plain',r=.65,f=.05):return s.mat('树池 · '+name,c,r,f,kind=k)
    iron=mat('铸铁','#39382f','weathered',.59,.45)
    sand=mat('花岗岩边框','#b6ab90','stone')
    steel=mat('铜铆钉','#6d6454','metal',.37,.47)
    wire=mat('绿网','#384934','weathered',.53,.18)
    twig=mat('枯枝','#80673d')
    ochre=[mat('落叶'+str(i),c,'leaf') for i,c in enumerate(('#995729','#b98a37','#835626','#dac361','#777431','#af8231','#b49d52'))]
    for k in range(2):
        b=s.batch('通气树穴  /  '+str(k),proto='pit.'+str(k))
        b.box((0,0,.004),(1.393,1.344,.008),foliage.soil)
        for j in (-1,1):
            b.box((j*.705,0,.025),(.091,1.439,.058),sand)
            b.box((0,j*.683,.025),(1.325,.084,.058),sand)
            if k==0:
                for i in range(11):
                    x=j*(.031+i*.059)
                    for u in (-1,1):
                        z=.241 if abs(x)<.222 else 0.
                        b.box((x,u*(.64+z)*.5,.025),(.031,.64-z,.022),iron)
                for i in range(4):b.box((0,j*(.251+i*.128),.036),(1.335,.024,.022),iron)
                b.box((.247*j,0,.031),(.033,.533,.022),iron)
                for d in (-1,1):b.cyl((j*.572,d*.571,.034),(j*.572,d*.571,.068),.019,steel,7)
            else:
                for i in range(13):
                    x=j*(.025+i*.048)
                    for u in (-1,1):
                        z=.27 if abs(x)<.27 else 0.
                        b.box((x,u*(.64+z)*.5,.019),(.038,.64-z,.019),wire)
                for i in range(4):b.box((0,j*(.297+i*.107),.023),(1.284,.025,.019),wire)
    for k in range(6):
        r=random.Random(998+k)
        b=s.batch('秋叶  /  '+str(k),proto='litter.'+str(k))
        for j in range(r.randint(9,25)):
            x=r.uniform(-1.55,1.55);y=r.gauss(0,.138)
            q=b.local((x,y,.0016+.00023*j),r.random()*2*pi)
            L=r.uniform(.041,.124)
            w=L*r.uniform(.218,.414);h=r.uniform(.003,.021)
            q.mesh([(-.53*L,0,0),(-.077*L,-w,h*.42),(.5*L,0,h*.733),(-.089*L,w,h*.54),(0,0,h)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],r.choice(ochre))
            if j%4==0:q.beam((-.82*L,.012,.002),(0,0,h),.002,.002,twig)
    return SimpleNamespace()
class Planting:
    def __init__(self,s,p):
        self.p=p;self.s=s;self.r=random.Random(26945);self.grid={};self.count={}
        self.kept=[];self.respond=0
        self.stop=p.taken.buffer(.483,quad_segs=2)
        self.fences=p.footprint.buffer(1.25,quad_segs=2)
        self.land=p.no_plant.buffer(1.42,quad_segs=2)
        self.beds=p.planted.buffer(-1.14,quad_segs=2)
        self.closed=union([o for w,o in p.parkings]+[p.sidewalk]).buffer(.54,quad_segs=2)
        for a in (self.stop,self.fences,self.land,self.beds,self.closed):sh.prepare(a)
    def near(self,x,y,d):
        i=int(x//6.);j=int(y//6.)
        return any((xx-x)**2+(yy-y)**2<d*d for u in range(i-1,i+2) for v in range(j-1,j+2) for xx,yy in self.grid.get((u,v),()))
    def register(self,x,y):
        self.grid.setdefault((int(x//6.),int(y//6.)),[]).append((x,y))
    def tree(self,x,y,z,h,kind=None,quality=None,side=False,rotate=None):
        r=self.r;d=nearer(x,y)
        if kind in ('bush','shrub','hedge') or h<1.94:
            pref='shrub.';idx=r.choice([0,0,1,2,3,5,5]);k=h
        elif kind in ('pine','cedar','conifer'):
            pref='conifer.';idx=r.randrange(3);k=h*.1
        else:
            q=quality if quality is not None else (3 if d<173 else 2 if d<340 else 1 if d<665 else 0)
            if q==3:
                choices={'ginkgo':[4],'plane':[1,3,7,1],'sophora':[0,2,6,0,2,5],'poplar':[10]}
                pref='arbor.';idx=r.choice(choices.get(kind,[0,0,1,1,2,3,4,5,5,6,7,8,2,1,0,9,10,5,1,8,0,6]))
            elif q==2:pref='arbor.';idx=r.choice([11,12,12,13,14,15,16,17,17,11,15,11,13,12])
            else:pref='woodland.';idx=r.choice([0,1,2,3,4,4,2,3,1,0,5,4]) if q==1 else r.randrange(6,13)
            k=h*.1
        wide=r.uniform(.818,1.122)
        if side:wide*=.925
        self.s.instance(pref+str(idx),(x,y,z),rotate if rotate!=None else r.uniform(0.,2*pi),(k*wide,k*wide*r.uniform(.82,1.05),k))
        self.count[pref]=self.count.get(pref,0)+1
        if h>2.3:
            self.register(x,y)
            if d<158:self.kept.append(tuple(round(t,3) for t in (x,y,z,h)))
    def plain(self,x,y,w=3.6):
        return not (sh.contains_xy(self.land,x,y) or sh.contains_xy(self.stop,x,y) or sh.contains_xy(self.closed,x,y) or self.near(x,y,w))
    def right_of_way(self,x,y):
        if y<-1800 or y>1855:return True
        return abs(x-metro._axis(y)[0])>(12.89 if -145<y<27 else 9.78)
    def avenue(self):
        p=self.p;s=self.s;r=self.r
        for ax in AXES:
            s.group='07  园林  •  Vegetation/01  林荫道  •  '+ax.name
            for sign in (-1,1):
                for a,b in ax.spans(6.33,2.):
                    t=a+r.uniform(1.3,6.6)
                    while t<b:
                        px,py,_=ax.at(t);t0=t
                        t+=r.uniform(8.10,10.74) if ax in (CH,ZH,SQ) else r.uniform(7.03,9.42)
                        if ax==CH and 15<px<110:continue
                        if ax==ZH and py>235:continue
                        if ax==HQ and px>12 and sign<0 and 47<py<221:continue
                        if ax==CH and 94<px<213 and sign<0 and r.random()<.55:continue
                        if ax==CH and -362<px<-243 and sign==1 and r.random()<.23:continue
                        if ax==ZH and -67<py<37 and sign==-1 and r.random()<.28:continue
                        for off in [0.,1.4,-1.61,2.37]:
                            tt=t0+off
                            if tt<a or tt>b:continue
                            x,y,z=ax.at(tt,sign*(ax.w(tt)+.952),.151)
                            if sh.contains_xy(self.fences,x,y) or sh.contains_xy(self.stop,x,y) or self.near(x,y,4.8):continue
                            if not sh.contains_xy(p.sidewalk,x,y) or not self.right_of_way(x,y):continue
                            ang=ax.angle(tt)
                            if not all(sh.contains_xy(p.sidewalk,*ax.at(tt+j,sign*(ax.w(tt)+u))[:2]) for j in (-.62,.62) for u in (.33,1.6)):continue
                            h=r.uniform(7.2,10.83)
                            if ax is CH:
                                h*=1.15 if px<-235 else .873
                                if px>106:h*=.839
                                kind=r.choice(['sophora','plane',None,None,'sophora','ginkgo'])
                            elif ax is ZH:
                                h*=1.204 if abs(py)>68 else .996
                                kind=r.choice(['sophora','sophora','plane',None,'sophora','ginkgo'])
                            else:kind=r.choice(['plane',None,'sophora',None,'ginkgo','poplar'])
                            self.tree(x,y,z,h,kind,3 if nearer(x,y)<306 else 2,True)
                            s.instance('pit.'+str(1 if r.random()<.25 else 0),(x,y,.145),ang)
                            if nearer(x,y)<241:
                                for cur in range(r.randrange(1,4)):
                                    tq=tt+r.uniform(-3.5,3.5)
                                    pos=ax.at(tq,sign*(ax.w(tq)-.434),.0022)
                                    if sh.contains_xy(p.drive,*pos[:2]):s.instance('litter.'+str(r.randrange(6)),pos,ang,r.uniform(.83,1.35))
                                for cur in range(r.randrange(1,5)):
                                    tq=tt+r.uniform(-2.31,2.31);pos=ax.at(tq,sign*(ax.w(tq)+r.uniform(.374,3.46)),.1484)
                                    if sh.contains_xy(p.sidewalk,*pos[:2]):s.instance('litter.'+str(r.randrange(6)),pos,ang,r.uniform(.77,1.22))
                            break
    def corridors(self):
        s=self.s;r=self.r
        s.group='07  园林  •  Vegetation/02  林带与校园  •  Belts'
        # Trees lean over both sides of the railway reservation. Leave junctions,
        # the two booked station forecourts and the undercroft unobstructed.
        for sign in (-1,1):
            for y in np.arange(-1250.,1360.,6.42):
                y+=r.uniform(-1.,1.)
                if -167<y<32:continue
                x=metro._axis(y)[0]+sign*r.uniform(10.55,18.42)
                if not self.plain(x,y,3.92):continue
                self.tree(x,y,self.p.ground(x,y),r.uniform(6.96,13.22),r.choice(['poplar','poplar','sophora',None,'plane']))
        for node in NODES:
            if node['tags'].get('natural')!='tree':continue
            x,y=node['xy'];e=nearer(x,y)
            if e>1140 or not self.right_of_way(x,y) or not self.plain(x,y,3.6):continue
            evergreen=node['tags'].get('leaf_type')=='needleleaved'
            self.tree(x,y,self.p.ground(x,y),r.uniform(5.41,12.38),'pine' if evergreen and e<396 else None)
        for w,line,width in self.p.track:
            a=line.coords[0];e=nearer(*a)
            if e>1050 or line.length<19:continue
            if w['tags'].get('highway') in ('track','living_street'):continue
            for sign in (-1,1):
                if width<3.32 and r.random()<.645:continue
                for t in np.arange(r.uniform(2.,9.),line.length-1.8,r.uniform(7.5,11.5)):
                    a=line.interpolate(t-.56).coords[0];b=line.interpolate(t+.56).coords[0]
                    u=atan2(b[1]-a[1],b[0]-a[0]);dx=sign*(width+r.uniform(1.71,4.47))
                    x=a[0]-sin(u)*dx;y=a[1]+cos(u)*dx
                    if self.right_of_way(x,y) and self.plain(x,y,4.5) and not special(x,y):
                        self.tree(x,y,self.p.ground(x,y),r.uniform(6.28,11.4),None)
    def infill(self):
        s=self.s;p=self.p;r=self.r
        rng=np.random.default_rng(56171)
        # Polygonal set difference, computed in plan without consulting cameras.
        far=union([q for w,q in p.lots if not MID.intersects(q)]+[p.drive,p.water,p.paths])
        sh.prepare(far)
        s.group='07  园林  •  Vegetation/03  街坊庭院  •  Courtyards'
        for j,(step,lo,hi,dens,growth) in enumerate([(5.42,0.,385.,.385,.934),(7.67,385.,1000.,.408,.891),(10.77,1000.,1740.,.414,.867),(14.7,1740.,5000.,.412,.826)]):
            low=[max(-3750,-715-hi),max(-2750,-170-hi)]
            high=[min(3000,300+hi),min(3160,220+hi)]
            if j>1:s.group='07  园林  •  Vegetation/04  城市林冠  •  Greater district'
            xx,yy=np.meshgrid(np.arange(low[0],high[0],step),np.arange(low[1],high[1],step))
            x=xx.ravel()+rng.uniform(-.45,.45,xx.size)*step;y=yy.ravel()+rng.uniform(-.45,.45,xx.size)*step
            d=np.hypot(np.maximum(np.maximum(0,-715.-x),x-300.),np.maximum(np.maximum(0,-170.-y),y-220.))
            g=sh.contains_xy(self.beds,x,y)
            prob=np.where(g,growth,dens*(.984+.54*np.sin(x*.042+y*.067)*np.cos(y*.037-x*.017)))
            mask=(d>=lo)&(d<hi)&(rng.random(len(x))<prob)
            mask&=~sh.contains_xy(far,x,y)&~sh.contains_xy(self.land,x,y)&~sh.contains_xy(self.stop,x,y)&~sh.contains_xy(self.closed,x,y)
            for x,y,e,g in zip(x[mask].tolist(),y[mask].tolist(),d[mask].tolist(),g[mask].tolist()):
                if not self.right_of_way(x,y) or self.near(x,y,3.29 if g else 4.23):continue
                if e<450 and special(x,y):continue
                h=r.uniform(5.68,13.39) if g else r.uniform(5.23,10.94)
                if e>837:h*=1.283
                if e<270 and not g and sh.contains_xy(self.fences,x,y):continue
                q=(3 if e<97 and r.random()<.47 else 2 if e<265 else 1 if e<728 else 0)
                self.tree(x,y,-.014 if g else -.02,h,'pine' if q>1 and r.random()<.091 else None,q)
                if q>=2 and g and r.random()<.34:
                    for u in range(r.randint(1,3)):
                        th=r.random()*pi*2;dx=x+cos(th)*1.41;dy=y+sin(th)*1.41
                        if sh.contains_xy(self.beds,dx,dy) and self.plain(dx,dy,.79):
                            self.tree(dx,dy,-.014,r.uniform(.43,1.1),'bush')
    def groundcover(self):
        p=self.p;s=self.s;r=self.r
        s.group='07  园林  •  Vegetation/05  绿地与草丛  •  Understory'
        rng=np.random.default_rng(70258)
        for shape in parts(p.planted.intersection(box(-916,-420,536,462))):
            x,y,a,b=shape.bounds
            if shape.area<8:continue
            n=int(min(8400,(a-x)*(b-y)*.371))
            xx=rng.uniform(x,a,n);yy=rng.uniform(y,b,n)
            mask=sh.contains_xy(shape,xx,yy)&~sh.contains_xy(p.no_plant,xx,yy)&~sh.contains_xy(self.stop,xx,yy)&~sh.contains_xy(self.closed,xx,yy)
            for x,y in zip(xx[mask],yy[mask]):
                if abs(x-metro._axis(y)[0])<7.04 or special(x,y):continue
                s.instance('grass.'+str(r.randrange(6)),(x,y,-.014),r.random()*2*pi,r.uniform(.17,.56))
def special(x,y):
    # Plazas with independent designed planting and shared public entrances.
    return ((-441<x<-297 and 245<y<357) or (-396<x<-365 and 349<y<456)
         or (0<x<141 and -158<y<27) or (71<x<121 and -257<y<-156)
         or (-355<x<-236 and -50<y<35) or (-471<x<-376 and -47<y<61)
         or (-207<x<-26 and -103<y<-25) or (-96<x<17 and -135<y<38)
         or (99<x<274 and -79<y<-13))
def build(s,p,trees):
    s.group='07  园林  •  Vegetation/06  苗圃  •  Prototypes'
    mats=nursery.create(s);accessories(s,mats)
    plant=Planting(s,p)
    s.group='07  园林  •  Vegetation/00  地标种植  •  Designed planting'
    for (x,y,z),h,k in trees:
        plant.tree(x,y,z,h,k,3 if nearer(x,y)<331 else 2)
    # Stable seeds keep boulevard planting independent of landmark shrub counts.
    for seed,method in [(35261,plant.avenue),(29645,plant.corridors),(75732,plant.infill),(91512,plant.groundcover)]:
        plant.r=random.Random(seed)
        method()
    import courtyards
    courtyards.avenue_edges(s,p)
    s.stats.update(by_species=plant.count,core_plants=plant.kept)
    print('Canopy counts',plant.count,flush=True)
