"""Common ground plan. Surveyed axes and street sections in local metres.
The two mapped carriageway lines are collapsed to one measured median, with
variable shoulders. Junctions are polygon unions, shared by strips, markings,
curbs, street furniture, planting and vehicle clearance checks.
"""
import json,math,random,bisect
from math import sin,cos,atan2,hypot,pi,dist,ceil
from pathlib import Path
import numpy as np,shapely as sh
from shapely.geometry import Point,LineString,Polygon,box,MultiPolygon,GeometryCollection
import mapbox_earcut as ear
from model import ROOT
DATA=json.loads((ROOT/'geo/map.json').read_text())
WAYS=DATA['ways']
NODES=DATA['nodes']
WAY={row['id']:row for row in WAYS}
HD=box(-1000,-680,620,790)
MID=box(-1910,-1420,1370,1500)
SITE=box(-3750,-2750,3000,3160)
def parts(geom):
    if geom.is_empty:return
    if geom.geom_type=='Polygon':
        if geom.area>.014:yield geom
    elif hasattr(geom,'geoms'):
        for g in geom.geoms:yield from parts(g)
def poly(g):
    if isinstance(g,Polygon):p=g
    else:
        if len(g)<3:return Polygon()
        p=Polygon(g)
    return p if p.is_valid else p.buffer(0)
def union(ls):
    if not len(ls):return Polygon()
    return sh.union_all(ls,grid_size=.0075)
def extent(p):
    if p.is_empty:return 0
    x,y,u,v=p.bounds;return max(u-x,v-y)
def paint(b,poly,z,m,side=None,tint=None,base=None,smooth=False):
    """Triangulate all holes, optionally extruding a vertical fascia."""
    for p in parts(poly):
        rings=[];ends=[];n=0
        for r in [p.exterior,*p.interiors]:
            a=np.array(r.coords[:-1],dtype='f8')
            if len(a)<3:continue
            rings.append(a);n+=len(a);ends.append(n)
        if not rings:continue
        v=np.concatenate(rings,axis=0)
        f=ear.triangulate_float64(v,np.array(ends,dtype='u4')).reshape(-1,3)
        vv=[(x,y,z) for x,y in v.tolist()]
        if len(f):b.mesh(vv,f.tolist(),m,tint=tint,smooth=smooth)
        if base is not None:
            k=0;fa=[]
            for end in ends:
                fa.extend((i,i+n,(i+1 if i+1<end else k)+n,(i+1 if i+1<end else k)) for i in range(k,end))
                k=end
            b.mesh(vv+[(x,y,base) for x,y in v.tolist()],fa,side if side is not None else m,tint=tint)
def tiles(geom,step=540):
    for p in parts(geom):
        if extent(p)<step*1.3:yield p;continue
        x0,y0,x1,y1=p.bounds
        for x in range(math.floor(x0/step)*step,math.ceil(x1/step)*step,step):
            for y in range(math.floor(y0/step)*step,math.ceil(y1/step)*step,step):
                q=sh.clip_by_rect(p,x,y,x+step,y+step)
                if not q.is_empty:yield from parts(q if q.is_valid else q.buffer(0))
def nearer(x,y):
    return math.hypot(max(0,-715-x,x-300),max(0,-170-y,y-220))
class Axis:
    """Abscissa is chainage. Each knot holds x,y, kerb half-width, car lane edge."""
    def __init__(self,name,pts,lanes,side):
        self.name=name
        self.pts=pts
        self.s=[0.]
        self.angles=[]
        for p,q in zip(pts,pts[1:]):
            self.s.append(self.s[-1]+dist(p[:2],q[:2]))
            self.angles.append(atan2(q[1]-p[1],q[0]-p[0]))
        self.L=self.s[-1]
        self.path=LineString([p[:2] for p in pts])
        self.junctions=[]
        self.lanes=lanes
        self.side=side
    def at(self,s,v=0,z=0):
        i=max(0,min(len(self.s)-2,bisect.bisect_right(self.s,s)-1))
        a=self.angles[i];p=self.pts[i];t=s-self.s[i]
        return (p[0]+cos(a)*t-sin(a)*v,p[1]+sin(a)*t+cos(a)*v,z)
    def angle(self,s):
        i=max(0,min(len(self.angles)-1,bisect.bisect_right(self.s,s)-1))
        return self.angles[i]
    def w(self,s):return float(np.interp(s,self.s,[p[2] for p in self.pts]))
    def edge(self,s):return float(np.interp(s,self.s,[p[3] for p in self.pts]))
    def proj(self,pt):return self.path.project(Point(*pt[:2]))
    def ends(self,s,extra=0,channel='road'):
        # Distance from each intersecting street is measured at our median.
        return any(-a-extra<=s-t<=a+extra for t,a in self.junctions)
    def spans(self,extra=0,end=0):
        p=end
        for s,r in sorted(self.junctions):
            if s-r-extra>p+.1:yield p,s-r-extra
            p=max(p,s+r+extra)
        if p<self.L-end:yield p,self.L-end
    def counts(self,s,side=1):
        x,y,_=self.at(s)
        if self.name=='成府路':
            if -338<x<-68:return 3 if self.edge(s)>8.95 else 2
            if 176<x<405:return 3
        if self.name=='中关村东路' and -230<y<194:return 3
        return self.lanes
    def polygon(self):
        # Variable width ribbon with mitred joins, including the street throat.
        def boundary(sign):
            q=[]
            for i,(x,y,w,e) in enumerate(self.pts):
                a=self.angles[max(0,i-1)];b=self.angles[min(i,len(self.angles)-1)]
                ang=.5*(a+b)
                d=sign*w/max(.5,cos(.5*(a-b)))
                q.append((x-sin(ang)*d,y+cos(ang)*d))
            return q
        return poly(boundary(1)+boundary(-1)[::-1])
# Central divider of Chengfu Road. Independent widths for motor traffic and
# the parallel cycle/service lanes. Central crossing fixed to the rail survey.
CH=Axis('成府路',[
 (-1810,-132,15.7,7.3),(-1294,-104.5,17.5,7.5),(-935,-91.9,17.35,7.3),(-845,-87.8,17.2,7.3),
 (-704,-81.8,17.5,7.4),(-627,-77.3,18.2,7.2),(-537,-73.3,18.3,7.25),
 (-450,-69.1,18.85,9.8),(-362,-65.,19.3,10.1),(-265,-61.3,18.2,9.85),
 (-219,-59.6,16.4,9.45),(-169,-57.9,15.9,9.5),(-112,-55.2,14.9,9.25),
 (-70,-51.4,13.5,8.1),(-17.2,-47.,12.8,6.9),(56.,-44.5,12.8,6.90),(110,-42.66,12.9,6.9),
 (158,-41.05,13.5,7.6),(207,-39.5,14.5,9.15),(274,-37.2,15.,9.75),(386,-33.8,14.3,9.4),
 (530,-28.1,13.8,7.2),(939,-13.9,14.4,7.3),(1340,.1,14.8,7.3)],2,4.25)
ZH=Axis('中关村东路',[(-331,-794,17.5,10.0),(-342,-570,18.5,10.4),(-346,-430,19,10.35),(-354,-238,18.7,10.3),(-362,-65,19.6,10.85),(-368.5,68,18.8,10.8),(-373.,150,18.9,10.6),(-374.9,212,15.8,8.9),(-375.43,233,14.53,8.29)],2,4.15)
# At Heqing this arm ends in a T. The stretch north of Qinghua East
# Road resumes separately, across the Tongfang site (OSM 121510225).
SQ=Axis('双清路',[(-375,211,9.5,5.6),(-355,229,9.55,6.8),(-270,319,9.45,6.6),(-216,376,9.45,6.7),(-145,450,9.6,6.7),(-1,599,10.1,7.1),(8,607,11.,7.)],2,3.8)
HQ=Axis('荷清路',[(-17.2,-47,10.4,6.75),(3.3,41,10.6,6.75),(13,81,10.15,6.65),(23.7,131,10.,6.65),(26.8,164,10.4,6.7),(26.8,187,10.35,6.45),(23,242,10.1,6.45),(14,450,10.2,6.45),(7.8,607,10.2,6.7),(0,787,10.25,6.62)],2,3.6)
CJ=Axis('财经东路',[(40,-590,8.2,6.6),(46,-558,8.3,6.52),(44,-445,8.2,6.3),(39,-375,8.05,6.3),(24,-289,8.15,6.5),(-14,-70,9.,6.65),(-17.2,-47,9.9,6.7)],2,3.2)
WZ=Axis('王庄路',[(303,-727,10.35,6.65),(284,-279,10.6,6.75),(278,-111,10.55,6.75),(274,-37.2,10.8,6.9),(270,5,10.55,6.75),(264,157,10.1,6.6),(261,219,10.25,6.75),(254,412,10.26,6.8),(248,629,10.4,6.7),(246,805,10.2,6.7)],2,3.74)
AXES=[CH,ZH,SQ,HQ,CJ,WZ]
INTERSECTIONS=[((-362,-65), [(CH,24),(ZH,24)]),((-17.2,-47),[(CH,14.6),(HQ,17.42),(CJ,16.)]),((274,-37.2),[(CH,15.),(WZ,18.6)]),((-374,211),[(ZH,18.3),(SQ,22.)]),((7,606),[(HQ,19.2),(SQ,27.92)]),((-845,-87.8),[(CH,12.)]),((-346,-430),[(ZH,9.4)]),((261,219),[(WZ,10.)]),((254,412),[(WZ,11.)]),((284,-279),[(WZ,9.)]),((24,-289),[(CJ,8.5)])]
for pt,ls in INTERSECTIONS:
    for axis,r in ls:axis.junctions.append((axis.proj(pt),r))
def exclude_way(w):
    t=w['tags']
    name=t.get('name')
    if w['id'] in [1150482280,1151011882,22799948]:return True
    if name not in ('成府路','双清路','王庄路','展春园西路','中关村东路','荷清路','财经东路'):return False
    a=LineString(w['xy']);x,y=a.interpolate(.5,normalized=True).coords[0]
    if name=='中关村东路':return -789<y<336
    if name=='双清路':return 180<y<619 and abs(y-x-596)<60
    if name=='成府路':return -1800<x<1344
    if name in ('王庄路','展春园西路'):return -730<y<810
    if name=='财经东路':return -595<y
    if name=='荷清路':return -65<y<787
    return False
TYPICAL={'motorway':9.,'motorway_link':4.5,'trunk':8.4,'primary':7.8,'secondary':7.2,'tertiary':5.9,'unclassified':3.85,'residential':3.55,'service':2.35,'pedestrian':2.4,'living_street':3.2,'cycleway':1.65,'footway':1.25,'path':1.04,'track':1.75,'steps':1.15}
def width(t):
    hw=t['highway']
    if 'width' in t:
        try:return min(15,float(t['width'].rstrip('m '))*.5)
        except:pass
    default=TYPICAL.get(hw,3.)
    if hw in ('motorway','trunk','primary','secondary','tertiary'):
        if t.get('oneway')=='yes':default-=1.1
        if t.get('lanes','').isdigit():default=float(t['lanes'])*1.73+1.35
    return max(.52,default)
class Plan:
    def __init__(self,custom=(),skips=()):
        self.blocks=[poly(p).buffer(d,quad_segs=2) for p,d in custom if len(p)>=3]
        self.skips=set(skips)
        self.custom=union(self.blocks)
        self.outer=SITE
        self.track=[];self.green=[];self.water=[];self.pitches=[];self.parks=[];self.pathways=[];self.parkings=[]
        self.lots=[]
        drive=[];walk=[];hard=[];minor=[]
        for w in WAYS:
            t=w['tags'];pts=w['xy']
            if len(pts)<2:continue
            x,y=pts[0]
            if not (-3910<x<3200 and -3010<y<3330):continue
            hw=t.get('highway')
            if hw and hw not in ['corridor','elevator','construction','platform'] and t.get('level','0') in ('0','0;1') and t.get('tunnel','no') not in ('yes','building_passage') and t.get('indoor')!='yes' and t.get('layer','0') not in ('-1','-2','-3'):
                if not exclude_way(w):
                    if hw in ('service','footway','cycleway','path','steps','track','pedestrian','living_street') and not MID.intersects(Point(x,y)):continue
                    path=LineString(pts)
                    if path.length<.4:continue
                    pedestrian=hw in ('footway','cycleway','path','steps','track','pedestrian')
                    area=t.get('area')=='yes' and len(pts)>3
                    u=width(t)
                    p=poly(pts) if area else path.buffer(u,cap_style=1,join_style=1,quad_segs=3)
                    if p.is_empty:continue
                    if pedestrian:
                        walk.append(p);self.pathways.append((w,path,u))
                    else:
                        if hw in ('residential','service','unclassified','living_street'):minor.append(p)
                        else:drive.append(p)
                        self.track.append((w,path,u))
            elif len(pts)>3:
                if 'building' in t:
                    if w['id'] in self.skips or t['building'] in ('construction','no','underground','roof','train_station','subway_entrance') or t.get('location')=='underground' or t.get('layer')=='-1':continue
                    p=poly(pts)
                    if p.is_empty or p.area<9:continue
                    for q in parts(p):
                        if not SITE.contains(q.centroid):continue
                        if HD.intersects(q) and not self.custom.is_empty:
                            if self.custom.intersects(q) and (self.custom.contains(q.representative_point()) or self.custom.intersection(q).area>q.area*.14):continue
                        self.lots.append((w,q))
                elif t.get('natural')=='water' or t.get('waterway') in ('riverbank','canal') and pts[0]==pts[-1]:self.water.append(poly(pts))
                elif t.get('leisure') in ('pitch','track','stadium','sports_centre') and pts[0]==pts[-1] and MID.contains(Point(x,y)):self.pitches.append((w,poly(pts)))
                elif t.get('natural') in ('grassland','scrub','wood') or t.get('landuse') in ('grass','forest','flowerbed','meadow') or t.get('leisure') in ('park','garden'):
                    self.green.append(poly(pts))
                elif t.get('amenity')=='parking' and t.get('parking','surface') not in ['underground','multi-storey'] and MID.contains(Point(x,y)):
                    self.parkings.append((w,poly(pts)))
        trunk=union([a.polygon() for a in AXES]).buffer(4.2,quad_segs=5).buffer(-4.2,quad_segs=5)
        self.trunk=trunk
        major=union(drive+[trunk]).intersection(SITE)
        self.drive=union(minor+[major]).intersection(SITE)
        self.paths=union(walk).intersection(MID).difference(self.drive)
        self.footprint=union([p for w,p in self.lots if MID.intersects(p)]+[self.custom])
        self.water=union(self.water)
        # A walking surface outside the kerb remains continuous between addresses.
        self.sidewalk=union([a.polygon().buffer(a.side,quad_segs=4) for a in AXES]+[major.intersection(HD).buffer(2.,quad_segs=2)]).difference(self.drive)
        self.sidewalk=self.sidewalk.buffer(.45,quad_segs=2).buffer(-.45,quad_segs=2)
        self.sidewalk=self.sidewalk.difference(self.footprint.buffer(-.10,quad_segs=2))
        self.planted=union(self.green).difference(self.drive)
        self.no_plant=union([self.drive.intersection(MID),self.paths,self.footprint,self.water.intersection(MID)]+[p for w,p in self.pitches])
        self.noprop=union([self.drive.intersection(HD),self.footprint,self.water.intersection(HD)])
        self.reserved=[]
        self.reserved_geo=[]
        self.empty=Polygon()
        for p in (self.footprint,self.drive,self.sidewalk,self.trunk,self.paths,self.no_plant,self.noprop,self.planted,self.custom):
            sh.prepare(p)
    def ground(self,x,y):
        if sh.contains_xy(self.sidewalk,x,y):return .145
        if sh.contains_xy(self.drive,x,y):return 0
        if sh.contains_xy(self.paths,x,y):return -.007
        if sh.contains_xy(self.planted,x,y):return -.014
        return -.02
    def reserve(self,x,y,r):self.reserved.append((float(x),float(y),float(r)))
    def zone(self,p):self.reserved_geo.append(p)
    def clearance(self):
        a=self.reserved_geo+[Point(x,y).buffer(r,quad_segs=3) for x,y,r in self.reserved]
        self.taken=union(a)
        sh.prepare(self.taken)
if __name__=='__main__':
    import time
    a=time.monotonic();p=Plan()
    print(round(time.monotonic()-a,2),'seconds',len(p.lots),'building polygons',len(p.track),'roads',len(p.pathways),'paths',len(p.parkings),'parking lots',len(p.pitches),'fields')
    for axis in AXES:print(axis.name,axis.L,axis.junctions)
