"""Station parking, cycle banks and street traffic, all in the same city plan."""
from siteplan import *
import traffic,bicycles,metro
from collections import defaultdict
from shapely import affinity
def fbox(x,y,a,L,W):
    c=cos(a);s=sin(a)
    return Polygon([(x+c*u*L*.5-s*v*W*.5,y+s*u*L*.5+c*v*W*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
def randomcar(r,road=False):
    return r.choices(range(13),[23,6,7,9,1,8,14,22,5,13,19,11 if road else 0,6 if road else 0])[0]
class Fill:
    def __init__(self,s,p):
        self.s=s;self.p=p;self.r=random.Random(7390163)
        self.cars=[];self.bikes=[];self.motor=0;self.trips=[];self.occ=defaultdict(list)
        self.consented=[];self.mounts=[]
    def space(self,shape):
        x,y,u,v=shape.bounds
        return [(i,j) for i in range(int(x//7),int(u//7)+1) for j in range(int(y//7),int(v//7)+1)]
    def available(self,shape):
        return not any(g.intersects(shape) for k in self.space(shape) for g in self.occ[k])
    def reserve(self,shape):
        for k in self.space(shape):self.occ[k].append(shape)
        self.p.zone(shape)
    def car(self,x,y,z,a,idx=None,lit=False,scale=1.):
        r=self.r
        choice=randomcar(r,lit) if idx is None else idx
        rec=traffic.CARS[choice if choice<11 else 7]
        shape=fbox(x,y,a,rec[1]*scale+.118,rec[2]*scale+.054)
        if not self.available(shape):return False
        self.reserve(shape)
        self.s.instance('car.'+str(choice),(x,y,z+.003),a,scale)
        self.s.instance('trim.'+str(choice),(x,y,z+.003),a,scale)
        if lit:self.s.instance('running.'+str(choice),(x,y,z+.003),a,scale)
        self.mounts.append((x,y,z+.003,a,choice,scale))
        self.cars.append([round(v,3) for v in (x,y,z,a,choice)])
        return True
    def bike(self,x,y,z,a,ratio=.19):
        r=self.r;var=r.choice([0,0,1,2,2,3,4,4,5]);el=r.random()<ratio
        proto='moped.'+str(var) if el else 'cycle.%d.%d'%(r.choice([0,0,0,0,1,1,1,1,2,2,3]),r.randrange(2))
        shape=fbox(x,y,a,1.69,.595 if not el else .706)
        if not self.available(shape):return False
        self.reserve(shape)
        scale=r.uniform(.951,1.047)
        self.s.instance(proto,(x,y,z+.0013),a,(scale,scale,scale))
        self.bikes.append([round(v,3) for v in (x,y,z,a,int(el))])
        if el:self.motor+=1
        return True
    def row(self,x,y,z,angle,length,flip=True,prob=.91,ratio=.19,sign=True,lines=True):
        # Angle follows curb, racks perpendicular with a slight natural lean.
        r=self.r;b=self.markers.local((x,y,z),angle)
        if lines:
            for d in (-1,1):
                b.box((length/2,d*.978,.0058),(length,.058,.0067),self.cm.line)
                b.box(((.5+.5*d)*length,0,.0058),(.058,1.991,.0067),self.cm.line)
        if sign:self.s.instance('cycle.sign',b.xyz((.008,.885,0)),angle)
        t=.58
        while t<length-.43:
            d=-1 if flip else 1
            u,v,w=b.xyz((t,r.uniform(-.115,.097),0))
            if r.random()<prob and not any(abs(u-c[0])<.88 and abs(v-c[1])<.89 for c in self.consented):
                self.bike(u,v,w,angle+d*pi*.5+r.uniform(-.144,.137)+(pi if r.random()<.072 else 0),ratio)
            t+=r.uniform(.697,.871)
    def station(self):
        s=self.s;p=self.p;r=self.r
        s.group='08  出行  •  Mobility/01  非机动车停放  •  Bicycles'
        self.markers=s.batch('入栏结算区分界  /  Bicycle bays')
        self.cm=bicycles.create(s)
        for x in (22.3,26.5,31.7,35.9):
            self.row(x,-157.324,.140,pi/2,34.1,x in (22.3,31.7),.847,.274,x==22.3)
        for x in (35.51,38.74):
            self.row(x,-19.51,.142,pi/2,21.54,x<37,.88,.317,x<37)
            self.row(x-.67,13.271,.142,pi/2,5.891,x<37,.88,.131,False)
        # Shared-bike bays along the eastern edge of the rail site and by the
        # eastern U-Center service road. Keep the memorial and gate unobstructed.
        paving=s.mat('停车湾  /  面砖','#989487',kind='paver')
        for x,y,angle,length,z,n in [(68.65,-22.98,pi/2+.032,13.07,.159,1),(82.3,4.84,pi/2+.032,24.51,.162,2),
                                  (70.1,-111.47,pi/2+.024,23.97,.161,2),(71.21,-144.81,pi/2+.024,19.75,.162,2),
                                  (248.29,-151.78,pi/2+.028,32.21,.153,2),(246.57,-111.26,pi/2+.028,26.,.153,2)]:
            # These oblongs use the mapped bicycle parking footprints. Reserve
            # the edges before courtyard vegetation is distributed.
            local=self.markers.local((x,y,0),angle)
            u,v,_=local.xyz((length*.5,-(n-1)*2.24,0))
            w=2.325+(n-1)*4.48
            shape=fbox(u,v,angle,length+.571,w)
            if shape.intersection(p.drive).area>shape.area*.32:continue
            local.box((length*.5,-(n-1)*2.24,(z-.031)*.5),(length+.571,w,z+.031),paving)
            p.zone(shape)
            for k in range(n):
                xx,yy,_=local.xyz((0,-4.48*k,0))
                self.row(xx,yy,z,angle,length,k==0,.78 if n==2 else .83,.109,k==0)
        # Additional curbside bays. Re-test every location against the street
        # furniture, crossing setbacks, pre-assigned plantings and tactile strips.
        for ax,a,b,side,rate in [
            (HQ,-19,29,-1,.81),(HQ,47,65,-1,.87),(CJ,-105,-82,-1,.94),(CJ,-146,-119,-1,.91),
            (CJ,-211,-164,1,.69),(CJ,-258,-221,1,.66),(CJ,-129,-88,1,.8),
            (CH,140,195,-1,.95),(CH,202,226,-1,.89),(CH,-254,-212,-1,.51),(CH,-150,-125,-1,.68),(CH,-96,-60,-1,.76),
            (CH,-151,-129,1,.73),(CH,-111,-63,1,.714),(CH,-748,-578,1,.42),
            (CH,-566,-487,-1,.43),(CH,-330,-295,1,.396),(ZH,76,103,1,.68),(ZH,138,182,-1,.79),
            (ZH,-336,-198,-1,.44),(ZH,-269,-156,1,.51),(SQ,-309,-261,1,.544),(WZ,-204,-171,-1,.71),
            (WZ,23,88,-1,.68),(HQ,142,193,1,.59)]:
            direction=0 if ax in (CH,SQ) else 1
            us=[ax.proj((r0,ax.at(ax.L*.54)[1])) if direction==0 else ax.proj((ax.at(ax.L*.5)[0],r0)) for r0 in (a,b)]
            # A projection of a long oblique street is not an X abscissa.
            if ax==SQ:us=[ax.proj((x0,x0+596)) for x0 in (a,b)]
            for t in np.arange(min(us),max(us),.871):
                if ax.ends(t,7.5) or r.random()>rate:continue
                x,y,z=ax.at(t,side*(ax.w(t)+r.uniform(.874,1.028)),.145)
                theta=ax.angle(t)-side*(1.047+r.uniform(-.122,.132))
                shape=fbox(x,y,theta,1.71,.658)
                if not p.sidewalk.contains(shape) or shape.intersects(p.taken):continue
                if any(abs(x-v[0])<1.21 and abs(y-v[1])<1.25 for v in self.consented):continue
                self.bike(x,y,z,theta,.241 if ax is CH else .361)
    def lots(self,items):
        p=self.p;s=self.s;r=self.r
        s.group='08  出行  •  Mobility/02  停车场  •  Motor vehicles'
        for pos,theta in items:self.car(*pos,theta)
        b=s.batch('停车位  /  Yard markings')
        white=s.mat('泊位线','#dcdbcf',kind='stripe')
        black=s.mat('橡胶车挡','#2e2d2c',kind='weathered')
        yellow=s.mat('车挡反光','#d6a33d',kind='paint')
        for w,shape in p.parkings:
            if w['id']==128753745 or shape.area<33:continue
            corners=list(shape.minimum_rotated_rectangle.exterior.coords)
            a,c,d=corners[:3]
            if dist(a,c)<dist(c,d):a,c,d=corners[1:4]
            L,W=dist(a,c),dist(c,d);ang=atan2(c[1]-a[1],c[0]-a[0])
            n=max(1,int((L-.29)/2.67))
            center=shape.minimum_rotated_rectangle.centroid.coords[0]
            root=b.local((*center,0),ang)
            slots=[]
            if W<5.1:continue
            if W<13.75:slots=[(-W/2+2.684,1)]
            else:
                slots=[(-W/2+2.728,1),(W/2-2.728,-1)]
                for t in np.arange(-W/2+13.46,W/2-12.5,15.27):slots.extend([(t,-1),(t+5.314,1)])
            width=min(2.832,(L-.275)/n)
            sh.prepare(shape)
            near=nearer(*center)<420
            for yy,di in slots:
                for j in range(n):
                    xx=(j-.5*(n-1))*width;x,y,_=root.xyz((xx,yy,0))
                    if abs(metro._axis(max(-1700,min(y,1700)))[0]-x)<8.2:continue
                    hit=fbox(x,y,ang,width-.27,4.946)
                    if not shape.contains(hit) or p.drive.intersects(hit) or p.footprint.intersects(hit) or p.sidewalk.intersects(hit) or p.taken.intersects(hit) or not self.available(hit):continue
                    root.box((xx+width*.5,yy,.001),(.079,5.093,.003),white)
                    root.box((xx,yy-di*2.54,.001),(width,.082,.003),white)
                    if near:
                        for u in (-.714,.714):
                            root.box((xx+u,yy-di*1.887,.053),(.569,.153,.103),black)
                            root.box((xx+u,yy-di*1.887,.109),(.184,.141,.013),yellow)
                    if r.random()>(.826 if near else .69):continue
                    x,y,z=root.xyz((xx+r.uniform(-.102,.117),yy+r.uniform(-.046,.199),-.003))
                    self.car(x,y,z,ang+di*pi/2+r.uniform(-.048,.047)+(pi if r.random()<.23 else 0))
    def lanes(self):
        # Occasional parallel parking clusters on secondary residential streets.
        s=self.s;p=self.p;r=self.r
        s.group='08  出行  •  Mobility/03  街巷停车  •  Local streets'
        # Give stoops, projecting lintels and entrance platforms room beyond
        # the mapped wall line. This is a setback on side streets only.
        stoops=p.footprint.buffer(1.27,quad_segs=2)
        sh.prepare(stoops)
        for w,line,width in p.track:
            x0,y0=line.coords[0]
            if line.length<21 or width<2.056 or nearer(x0,y0)>691:continue
            if w['tags']['highway'] not in ('residential','service','living_street','unclassified'):continue
            if r.random()<.361:continue
            for side in ([-1,1] if width>3.11 else [r.choice([-1,1])]):
                for t in np.arange(r.uniform(6.,16.),line.length-7.,r.uniform(5.72,7.92)):
                    if r.random()<.35:continue
                    x,y=line.interpolate(t).coords[0]
                    ax,ay=line.interpolate(t-2.48).coords[0];bx,by=line.interpolate(t+2.48).coords[0]
                    if hypot(bx-ax,by-ay)<4.87:continue
                    a=atan2(by-ay,bx-ax)
                    x-=side*sin(a)*(width+1.31);y+=side*cos(a)*(width+1.31)
                    if abs(x-metro._axis(y)[0])<12.51:continue
                    if (-351<x<-238 and -59<y<49) or (-432<x<-300 and 246<y<399) or 0<x<160 and -239<y<105:continue
                    a+=r.uniform(-.043,.043)
                    hit=fbox(x,y,a,5.124,2.222)
                    if stoops.intersects(hit) or p.no_plant.intersects(hit) or p.sidewalk.intersects(hit) or p.planted.intersects(hit) or p.taken.intersects(hit) or not self.available(hit):continue
                    if any(abs(x-v[0])<2.8 and abs(y-v[1])<2.8 for v in self.consented):continue
                    self.car(x,y,p.ground(x,y),a+(pi if side>0 else 0))
    def main(self):
        # Queues at the red cross-street signals. The Chengfu direction stays
        # green. Moving cars use separate lanes and a shared speed per lane.
        s=self.s;p=self.p;r=self.r
        s.group='08  出行  •  Mobility/04  信号灯与公共汽车  •  Waiting'
        for ax,pt,di,lat,length,offset in [
          (ZH,(-362,-65),1,-5.38,5,31.),(ZH,(-362,-65),1,-1.854,3,30.1),
          (ZH,(-362,-65),-1,4.97,6,30.6),(ZH,(-362,-65),-1,1.95,3,32.),
          (HQ,(-17,-47),-1,5.,5,21.),(HQ,(-17,-47),-1,1.77,2,23.),
          (CJ,(-17,-47),1,-1.85,5,22.1),(CJ,(-17,-47),1,-5.013,3,24.),
          (WZ,(274,-37),1,-5.,6,24.),(WZ,(274,-37),-1,1.83,3,23.),
          (SQ,(-374,211),-1,1.984,4,29.),(HQ,(7,606),-1,1.91,5,24.5)]:
            t=ax.proj(pt)-di*offset
            for j in range(length):
                pos=ax.at(t,lat,.001)
                self.car(*pos,ax.angle(t)+(pi if di<0 else 0)+r.uniform(-.013,.013),lit=True)
                t-=di*r.uniform(5.77,7.1)
        # Parked public service buses clear of the central carriageways.
        for x,side,n in [(-171,-1,'307'),(129,1,'331'),(-779,1,'331')]:
            t=CH.proj((x,-49));q=CH.at(t,side*(CH.w(t)-1.641),.005)
            angle=CH.angle(t)+(pi if side>0 else 0.)
            hit=fbox(q[0],q[1],angle,11.951,2.66)
            if not self.available(hit):continue
            self.reserve(hit)
            s.instance('bus.'+n,q,angle)
        for x,y,di,number in [(-805,-97,1,4),(-629,-90,1,6),(-547,-65,-1,7),(-408,-87,1,4),
                (-279,-77,1,5),(-123,-69,1,4),(350,-45,1,5),(505,-17,-1,4),(620,-20,-1,7)]:
            t=CH.proj((x,y))
            for j in range(number):
                if not CH.ends(t,9.) and CH.w(t)-CH.edge(t)>4.31:
                    px,py,z=CH.at(t,-di*(CH.w(t)-1.247),.001)
                    self.car(px,py,z,CH.angle(t)+(pi if di<0 else 0)+r.uniform(-.024,.024))
                t+=r.uniform(5.89,7.33)
    def trip(self,ax,basis,lane,idx,t0,di,offset,speed,stop=None):
        """Sample a whole route, optional smooth deceleration into a queue."""
        s=self.s
        samples=[]
        # Keys include a short margin on either side of the shutter.
        for f in range(-7,1451,6):
            tm=(f-1.)/24.
            travel=di*speed*tm
            if stop is not None:
                duration=(stop-t0)*di/speed
                brake=min(4.35,speed/2.33,duration*.62)
                roll=duration-.5*brake
                if tm>roll:
                    left=max(0.,brake+roll-tm)
                    travel=(stop-t0)-di*speed*.5*left*left/brake
            u=basis+t0+travel
            # A symmetric baseline rounds the changes of bearing, including a
            # small wheelbase margin for the long sedan.
            qs=[ax.at(u+ds,offset,.004) for ds in (-4.,-1.36,0.,1.36,4.)]
            pt=tuple(sum(z[j] for z in qs)/5 for j in range(3))
            a=atan2(qs[-1][1]-qs[0][1],qs[-1][0]-qs[0][0])
            samples.append((f,pt,a+(pi if di<0 else 0)))
        seq=len(self.trips)
        tag=traffic.register(s,self.paint,self.plate_points[idx],idx,seq)
        # One transform per vehicle. The rims, lights, registration and
        # fittings are parented to it when the Blender objects are created.
        s.instance('car.'+str(idx),samples[0][1],samples[0][2],name=tag,keys=samples)
        self.trips.append([lane,idx,round(t0,3),di,offset,speed,ax.name,round(basis,4),stop])
    def moving(self):
        s=self.s
        # A repeatable traffic schedule, independent of how many vehicles
        # have been parked on side streets. Keep a clear eastbound interval.
        r=random.Random(744359)
        s.group='08  出行  •  Mobility/05  成府路车流  •  Moving traffic'
        origin=CH.proj((56.,-44.5))
        for lane,(di,offset,speed,spacing) in enumerate([(1,-5.12,9.76,46.),(-1,1.941,10.76,57.),(-1,5.11,8.70,68.),(1,-1.864,10.75,69.)]):
            t=-1090. if di==1 else -573.
            while t<(548. if di==1 else 1042.):
                idx=randomcar(r,True)
                if di==1 and offset>-3.1 and -255<t<-121:
                    t+=r.uniform(spacing*.6,spacing*1.55)
                    continue
                self.trip(CH,origin,lane,idx,t,di,offset,speed)
                t+=r.uniform(spacing*.574,spacing*1.382)
        # Approaching the signal to the southeast gate on Shuangqing Lu.
        s.group='08  出行  •  Mobility/06  双清路车流  •  Shuangqing'
        for lane,di,off,speed,starts,stop0 in [
           (4,-1,1.976,8.53,[111.,195.,283.,397.,523.],56.6),
           (5,-1,4.936,9.17,[81.,134.,246.,321.,437.,483.,542.],33.34),
           (6,1,-1.963,5.09,[42.,112.,164.,316.,394.],494.),
           (7,1,-5.01,6.38,[63.,176.,299.,359.,434.],509.)]:
            # The first car to arrive gets the front of the queue, regardless
            # of which direction the road survey chose for its centre line.
            # Keep the turn pockets unobstructed at the NE end.

            order={t:k for k,t in enumerate(sorted(starts,key=lambda x:-x*di))}
            for k,t0 in enumerate(starts):
                stop=stop0-6.54*di*order[t0]
                assert (stop-t0)*di>4.5
                idx=11 if lane==5 and k==4 else randomcar(r,True)
                self.trip(SQ,0.,lane,idx,t0,di,off,speed,stop)
        # North and south approaches to the Chengfu junction. Leave gaps for
        # the existing queue. The leading cars stay behind the crossing.
        s.group='08  出行  •  Mobility/07  中关村东路车流  •  Approaches'
        origin=ZH.proj((-362.,-65.))
        for lane,di,off,speed,starts,stop0 in [
           (8,1,-1.854,9.86,[98.,174.,242.,290.,406.,468.,573.,654.],49.74),
           (9,1,-5.381,8.37,[104.,198.,278.,433.,490.,526.,580.,645.],64.17),
           (10,1,-8.68,8.09,[64.,144.,225.,264.,357.,440.,561.,637.],33.96),
           (11,-1,1.95,6.57,[81.,147.,218.],52.02),
           (12,-1,4.97,6.17,[106.,175.,241.],69.39),
           (13,-1,8.754,3.67,[53.,95.,112.,163.,199.,238.],32.16)]:
            for k,initial in enumerate(starts):
                idx=randomcar(r,True)
                self.trip(ZH,origin,lane,idx,-di*initial,di,off,speed,-di*(stop0+k*6.48))
    def kerb(self):
        """Pickup and cycle banks outside the west offices, beyond the medians."""
        r=random.Random(98325)
        p=self.p
        self.s.group='08  出行  •  Mobility/08  路侧停靠  •  Pickup'
        # These are service-lane positions. The road overhang leaves a
        # separate cycle corridor. Anchor start/end in physical coordinates.
        for ax,points,side in [
             (ZH,[-26.,-18.4,-10.1,-3.97,13.7,20.4,27.9,35.2,65.4,72.,90.,131.,138.,145.,151.3],-1),
             (ZH,[-28.,-20.4,-9.57,4.3,10.91,48.46,55.9,67.,89.,112.4,119.1,125.34,148.,155.],1),
             (CH,[-323.,-314.,-306.,-298.3,-263.2,-251.72,-234.75,-214.9],1),
             (CH,[-501.,-491.,-478.5,-455.11,-448.8,-420.43,-413.61],-1),
             (HQ,[52.,58.64,67.61,87.46,96.12,101.89,108.,116.14,121.88,149.51,172.,178.,200.,213.],1)]:
            for v in points:
                t=ax.proj((-366.,v)) if ax is ZH else ax.proj((v,-64.)) if ax is CH else float(np.interp(v,[pt[1] for pt in ax.pts],ax.s))
                if ax.ends(t,4.71):continue
                x,y,z=ax.at(t,side*(ax.w(t)-1.328),.004)
                a=ax.angle(t)+(pi if side>0 else 0)+r.uniform(-.024,.024)
                q=fbox(x,y,a,5.068,2.134)
                if any(q.contains(Point(a[:2])) for a in self.consented if abs(a[0]-x)<3.6 and abs(a[1]-y)<3.6):continue
                if q.intersects(p.taken) or q.intersects(p.footprint):continue
                self.car(x,y,z,a,idx=randomcar(r,True))
        for ax,lo,hi,side in [(ZH,-31.,-12.,-1),(ZH,3.,21.,-1),(ZH,36.,68.,-1),(CH,-307.,-283.,1),
                             (CH,-331.,-310.,1),(CH,-432.,-405.,-1),(SQ,-298.,-248.,1),(HQ,-2.,39.,1),(HQ,51.,69.,1),(HQ,91.,114.,1)]:
            a,b=[ax.proj((-366.,v) if ax is ZH else (v,v+596.) if ax is SQ else (v,-65.)) for v in (lo,hi)]
            if ax is HQ:a,b=np.interp([lo,hi],[pt[1] for pt in ax.pts],ax.s)
            for t in np.arange(a,b,.814):
                if ax.ends(t,6.34) or r.random()<.16:continue
                x,y,z=ax.at(t,side*(ax.w(t)+1.08),.146)
                theta=ax.angle(t)-side*r.uniform(.87,1.28)
                q=fbox(x,y,theta,1.74,.641)
                if not p.sidewalk.contains(q) or q.intersects(p.taken):continue
                if any(abs(x-v[0])<1.33 and abs(y-v[1])<1.4 for v in self.consented):continue
                self.bike(x,y,z,theta,.42)
def build(s,p,cars):
    s.group='08  出行  •  Mobility'
    fill=Fill(s,p)
    fill.paint,fill.plate_points=traffic.create(s)
    fill.consented=list(getattr(p,'fixed_trees',[]))
    fill.station()
    fill.lots(cars)
    fill.lanes()
    fill.main()
    fill.kerb()
    fill.moving()
    s.stats['plate_alphabet']=traffic.registration_bank(s,fill.paint,fill.plate_points,fill.mounts)
    numbers=[traffic.registration(idx,2000+i)[0] for i,(_,_,_,_,idx,_) in enumerate(fill.mounts)]+[traffic.registration(t[1],i)[0] for i,t in enumerate(fill.trips)]
    s.stats['unique_car_tags']=len(set(numbers))
    assert len(set(numbers))==len(numbers)
    s.stats.update(parked_and_waiting=len(fill.cars),moving=len(fill.trips),bicycles=len(fill.bikes)-fill.motor,electric_bikes=fill.motor,car_positions=fill.cars,bike_positions=fill.bikes,traffic=fill.trips)
    print('Parking',len(fill.cars),'bicycles',len(fill.bikes),'traffic',len(fill.trips),flush=True)
