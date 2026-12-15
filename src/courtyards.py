"""Ground between buildings, garden paths and street-level fittings.

Run after planting and mobility so that recorded stands, parking places, tree
stems and ingress to each street are known. The coarse site map does not supply
individual flower beds. Shape their contours from the existing planted areas
and the remaining space between the mapped ways. Paths near Huaqing follow the
two paved walks, futsal court and roundel identifiable in the aerial study.
"""
from math import sin,cos,hypot,atan2,pi
from types import SimpleNamespace
import random
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,box
from siteplan import parts,paint,union,tiles

def palette(s):
    def t(name,c,k='cast',f=.69,metal=.0,e=0):
        return s.mat('内院 · '+name,c,f,metal,e,k)
    return SimpleNamespace(
        edge=t('磨圆灰麻边石','#ada598','stone'),slab=t('花岗石地砖','#afa495','yard'),
        brick=t('砖铺路','#a28971','cobble'),band=t('分色砖','#755d4f','stone'),
        grass=[t('林下地被 '+str(i),c,'grass') for i,c in enumerate(['#88934f','#7c843f','#7b8849','#7f9149'])],
        steel=t('庭灯铸铝','#443e34','metal',.41,.61),lamp=t('乳白熔灯','#ffedc1','streetlamp',.23,.04,21.7),
        slate=t('石桌','#837965','stone',.36),black=t('墨色刻线','#382925','plain'))
HQ=Polygon([(-225.8,-128.56),(-221.94,-101.2),(-33.48,-92.83),(-14.72,-152.55),
            (13.72,-320.91),(-206.17,-332.51)])
def walks():
    # Widths include both 90 mm bands. Ingress from all four sides is kept.
    curves=[
      (5.51,[(-229,-137.69),(-178,-135.51),(-125,-133.81),(-90,-132.22),(-63.3,-130.98),(-24,-129)]),
      (5.48,[(-67,-92.43),(-66,-128),(-63.18,-148.15),(-59.3,-178.11),(-57.33,-216.51),(-55.1,-244.76),(-49.47,-288.49),(-42,-326)]),
      (3.31,[(-102,-109),(-95,-145.36),(-92.3,-177.81),(-88.91,-197.37)]),
      (4.8,[(-134.5,-106.),(-130.16,-134.5),(-127.53,-160.1),(-125.21,-176.21),(-116.94,-187.86)]),
      (2.41,[(-226,-228.49),(-205,-227.55),(-168.74,-225.53),(-115,-223.04),(-88,-222.05),(-43,-220.17),(-2.11,-218.44)]),
      (4.1,[(-229,-287.41),(-178,-282.09),(-114.55,-278.36),(-91.58,-274.69),(-44.5,-271.45),(2.41,-269.9)]),
      (3.1,[(-156.09,-132.52),(-153,-185.83),(-151.86,-190.44),(-149.1,-231.51)]),
      (3.14,[(-173.6,-154.19),(-146.84,-153.49),(-132.4,-151.36),(-108.62,-152.93),(-60,-149.93),(-18.55,-148.29)]),
      (2.33,[(-213.31,-180.92),(-176,-178.44),(-152.88,-176.51),(-137,-177.21),(-120,-174.24),(-94.52,-173.62),(-58,-172.),(-4.46,-169.27)]),
      (3.08,[(-105.1,-246.61),(-56.24,-244.27),(2.34,-242.23)]),
      (2.31,[(-159.31,-186.52),(-138,-167),(-126,-153.71)]),
      (2.53,[(-166,-224),(-170,-191.2)]),
      (2.87,[(-192,-281),(-187.87,-328.2)]),
      (2.48,[(-81.7,-224.48),(-76.6,-275)]),
      (2.36,[(-161.24,-118.52),(-170.06,-150.76)]),
      (1.92,[(-146.77,-153.49),(-136.1,-163.41),(-125.87,-173.59)])]
    return union([LineString(points).buffer(w*.5,quad_segs=4,join_style=1) for w,points in curves])
def closeform(shape,d=.77):
    return shape.buffer(-d,quad_segs=3).buffer(d,quad_segs=4).simplify(.054,preserve_topology=True)
def lamps(s,m):
    b=s.batch('庭院灯 / Frosted garden lamp',proto='garden.lamp')
    for z,z1,r,mat in [(0,.08,.16,m.edge),(.076,.428,.096,m.steel),(.42,2.78,.06,m.steel),(2.76,2.895,.161,m.steel),(2.887,3.32,.134,m.lamp),(3.3,3.35,.168,m.steel)]:
        b.cyl((0,0,z),(0,0,z1),r,mat,12)
    b.cyl((0,0,3.35),(0,0,3.441),.224,m.steel,12,.043)
    for i in range(4):
        a=i*pi*.5;x=.135*cos(a);y=.135*sin(a)
        b.cyl((x,y,2.861),(x,y,3.31),.011,m.steel,6)
    b=s.batch('小区石棋桌 / Chess table',proto='garden.table')
    b.cyl((0,0,.012),(0,0,.71),.182,m.slate,14,.108)
    b.box((0,0,.742),(.816,.816,.089),m.slate)
    b.box((0,0,.78),(.673,.697,.022),m.edge)
    for i in range(10):b.box((0,(i-4.5)*.063,.7913),(.534,.0019,.002),m.black)
    for i in range(9):
        if i in (0,8):b.box(((i-4)*.066,0,.7916),(.002,.567,.0021),m.black)
        else:
            for side in (-1,1):b.box(((i-4)*.066,side*.1575,.7916),(.0017,.252,.0021),m.black)
    for i in (-1,1):
        for x in (-.067,.067):b.beam((x,i*.284,.792),(-x,i*.158,.792),.002,.002,m.black)
    for j in range(4):
        a=2*pi*j/4.;x=.852*cos(a);y=.852*sin(a)
        b.cyl((x,y,0),(x,y,.39),.116,m.slate,12)
        b.cyl((x,y,.386),(x,y,.47),.174,m.edge,20)
def finish_bed(s,m,b,shape,r,dense):
    """Share the top edge between the planting and the kerb, in metres."""
    if shape.area<(3.3 if dense else 4.71):return False
    inside=shape.buffer(-.12,quad_segs=2)
    if inside.is_empty:return False
    paint(b,shape.difference(inside),.119 if dense else .082,m.edge,base=-.021)
    paint(b,inside,.068 if dense else .045,r.choice(m.grass))
    z=.068 if dense else .045
    if shape.area<7.6:return True
    # Place a short sweep of clipped shrubs at one edge of each patch.
    crop=shape.buffer(-.529,quad_segs=2)
    if crop.is_empty:return True
    for q in parts(crop):
        if q.area<2.5:continue
        line=q.exterior
        d=r.uniform(.38,3.11);scale=r.uniform(.428,.741)
        t=r.choice((0,0,1,2,3,4,5))
        if dense or r.random()<.43:
            count=min(51 if dense else 6,int(line.length/1.373))
            for j in range(count):
                x,y=line.interpolate(d).coords[0];d+=r.uniform(.491,.845)
                s.instance('shrub.'+str(t),(x,y,z),r.random()*2*pi,scale*r.uniform(.92,1.065))
        count=min(160 if dense else 10,int(q.area*(.46 if dense else .17)))
        lo,v,hi,w=q.bounds
        for j in range(count):
            x=r.uniform(lo,hi);y=r.uniform(v,w)
            if not sh.contains_xy(q,x,y):continue
            s.instance('grass.'+str(r.randrange(6)),(x,y,z),r.random()*2*pi,r.uniform(.165,.407))
    return True
def avenue_edges(s,p):
    # Only the previously unassigned court around existing trees is available.
    # Gardens with their own paving, paths and vehicle bays remain independent.
    scope=box(-936,-584,548,752)
    leave=union([g.intersection(scope) for g in (p.footprint,p.sidewalk,p.paths,p.planted,p.drive,p.water,p.taken)]+
                [g.intersection(scope) for w,g in p.parkings+p.pitches if scope.intersects(g)])
    leave=leave.buffer(.075,quad_segs=2)
    core=HQ.difference(leave)
    mask=union([HQ,box(-341,-137,-222,-69),box(-229,-106,-21,-60),box(30,-610,109,749),box(-472,-258,-406,-157),
                box(-427,228,-302,467),box(-352,-53,-242,54),box(-590,-60,-469,260),
                box(-370,-52,-363,273),box(-510,-56,-380,101),box(274,-299,547,-44)])
    base=scope.difference(leave).difference(mask)
    sh.prepare(base)
    patches=[]
    r=random.Random(19713)
    # Quarter-block pocket gardens around existing trees. Shrub sizes and
    # court outlines are inferred, and never depend on the direction of view.
    for row in s.instances:
        key=row[1];x,y,z=row[2]
        if not key.startswith(('arbor.','conifer.','woodland.')) or z>-.019:continue
        if not sh.contains_xy(base,x,y):continue
        w,d=r.uniform(1.35,3.88),r.uniform(1.28,3.11)
        if x<0 and y>286:d*=1.67;w*=1.36
        patches.append(box(x-w,y-d,x+w,y+d))
    other=union(patches).intersection(base)
    m=palette(s)
    s.group='07  园林  •  Vegetation/07  宅间绿地  •  Pocket gardens'
    b=s.batch('宅间花池与草坪  /  Residential gardens')
    count=0
    for q in parts(other):
        for shape in parts(closeform(q,1.02)):
            count+=int(finish_bed(s,m,b,shape,r,False))
    r=random.Random(1235)
    s.group='07  园林  •  Vegetation/08  华清嘉园  •  Courtyards'
    plaza=s.batch('华清嘉园 · 路面与小径  /  Garden walks')
    b=s.batch('华清嘉园 · 宅间绿地  /  Garden beds')
    main=walks()
    eye=Point(-55.77,-244.27).buffer(8.37,quad_segs=14)
    pads=union([box(-164.3,-168.5,-144.6,-142.74),box(-172.28,-223.48,-130.33,-193.26),
                box(-222.11,-287.27,-168.61,-266.74),eye,box(-128.43,-264.51,-108.31,-230.06),
                box(-97.22,-151.54,-66.51,-131.05)])
    path=main.union(pads)
    residual=core.difference(path)
    beds=closeform(residual.difference(p.footprint.intersection(HQ.buffer(10)).buffer(2.64,quad_segs=2)),1.97)
    beds=union([q for q in parts(beds) if q.area>16.])
    # Hardscape trees keep their existing positions. Avoid drawing over
    # root collars when a path widens into the paved court.
    centers=[(x,y) for key,v,(x,y,z),*rest in s.instances
                  if -236<x<26 and -334<y<-86 and v.startswith(('arbor.','conifer.','woodland.'))]
    rim=beds.buffer(-.62,quad_segs=2)
    pits=[]
    for x,y in centers:
        if not core.contains(Point(x,y)) or rim.contains(Point(x,y)):continue
        patch=box(x-.726,y-.726,x+.726,y+.726)
        if not core.contains(patch):continue
        pits.append(patch)
        s.instance('pit.'+str(r.randrange(2)),(x,y,-.017),.0)
    tree_pits=union(pits)
    beds=beds.difference(tree_pits)
    area=core.difference(beds).difference(tree_pits)
    paving=main.intersection(area).difference(eye)
    edging=paving.difference(main.buffer(-.14,quad_segs=2))
    paint(plaza,edging,-.006,m.band,base=-.021)
    paint(plaza,paving.difference(edging),-.006,m.brick,base=-.021)
    paint(plaza,area.difference(paving),-.006,m.slab,base=-.021)
    for i in range(3):
        inner=Point(-55.77,-244.27).buffer(6.41-i*2.13,quad_segs=15)
        ring=inner.difference(inner.buffer(-(.18 if i==0 else .12),quad_segs=3))
        paint(plaza,ring.intersection(area),-.004,m.band)
    num=0
    for q in parts(beds):num+=int(finish_bed(s,m,b,q,r,True))
    lamps(s,m)
    trunks=union([Point(x,y).buffer(.56,quad_segs=2) for x,y in centers])
    possible=area.difference(trunks)
    occupied=[]
    def fit(x,y,rad):
        if any(hypot(x-u,y-v)<k+rad for u,v,k in occupied):return False
        if not possible.contains(Point(x,y).buffer(rad,quad_segs=3)):return False
        occupied.append((x,y,rad))
        return True
    for x,y in [(-158,-150.11),(-152.91,-159.82),(-158.2,-162.63),(-158.,-218.),(-151.4,-206.51),
                (-137.61,-214.4),(-148,-216.7),(-187.15,-276.5),(-73.28,-144.83),(-89,-146.85)]:
        if fit(x,y,1.46):s.instance('garden.table',(x,y,-.006),.045+r.uniform(-.18,.18))
    for pad in parts(pads):
        rr=pad.buffer(-.84)
        if rr.is_empty:continue
        for piece in parts(rr):
            path=piece.exterior
            for d in range(1,int(path.length),6):
                x,y=path.interpolate(d).coords[0];xx,yy=path.interpolate(d+.43).coords[0]
                if fit(x,y,1.14):s.instance('bench',(x,y,-.006),atan2(yy-y,xx-x))
    for obj in parts(main):
        rr=obj.buffer(-.374,quad_segs=1)
        for g in parts(rr):
            for ring in [g.exterior,*g.interiors]:
                for d in range(7,int(ring.length),24):
                    x,y=ring.interpolate(d).coords[0]
                    if not any(k>=2 and hypot(x-u,y-v)<11 for u,v,k in occupied) and fit(x,y,.49):
                        occupied[-1]=(x,y,2.)
                        s.instance('garden.lamp',(x,y,-.006),0.)
                        s.light('华清内院  /  Garden walk',(x,y,2.819),'#ffdfa1',48.,.263)
    s.stats.update(garden_beds=count,huaqing_beds=num,tree_grilles=len(pits),huaqing_surface_m2=round(core.area,3),huaqing_green_m2=round(beds.area,3))
    return beds
