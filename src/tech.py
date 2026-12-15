"""Wudaokou west precinct. Geometry only, in metric ENU, reference log in research/tech.

Run build(world) once per empty section. Batches compile to independently
editable mesh objects. The source imagery never enters the material pipeline.
"""
from math import pi, sin, cos, tan, hypot, atan2, sqrt, radians, dist
from random import Random
from types import SimpleNamespace
from pathlib import Path
import json

TAU = 2*pi


def _palette(s):
    p = SimpleNamespace()
    def put(key,name,color,kind='plain',r=.6,m=0,e=0,**kw):
        setattr(p,key,s.mat('TS • '+name,color,rough=r,metal=m,emit=e,kind=kind,**kw))
    put('g','Coated azure curtain wall','#31546a','glass',.115,.39)
    put('g2','Reflective mineral tint','#406071','glass',.10,.47)
    put('g3','Frosted blue spandrel','#344c59','metal',.24,.52)
    put('g4','Lobby glass','#acc6ca','clear',.12)
    put('g5','Window smoked sea green','#273d40','smoke',.18,.26)
    put('g7','Low-E transmissive blue','#38708a','clear',.115)
    put('g6','Guard glass','#84b6ca','clear',.14)
    put('edge','Graphite coated steel','#3f444a','metal',.33,.68)
    put('alu','Aluminium anodized','#adb2b3','metal',.30,.54)
    put('dark','Dark bronze powder coating','#292628','metal',.32,.38)
    put('tube','Steel tree pearl powder coat','#d8d5c9','metal',.37,.31)
    put('silver','Bright stainless steel','#c8cace','metal',.23,.80)
    put('shell','Grey rainscreen','#bdbcb9','panel',.48,.08,period=7.3)
    put('beige','Champagne stone','#c5b6a3','stone',.54)
    put('sand','TusPark sandstone','#b99770','stone',.52)
    put('ash','Axial gate granite','#bdb2a4','stone',.53)
    put('ash2','Gate granite bands','#aaa196','stone',.57)
    put('roof','Roof deck','#827f7a','roof')
    put('slab','Light polished concrete','#c3c4c2','cast',.53)
    put('ink','Carved ink','#211b18','paint',.40,.18)
    put('coal','Slate cladding','#444348','stone',.43)
    put('asphalt','Campus service asphalt','#525357','asphalt',.67)
    put('line','Worn white thermoplastic','#e9e5d7','stripe',.59)
    put('pave','Plaza limestone','#aca8a0','paver',.52)
    put('walk','Walkway grey granite','#aaa9a5','sidewalk',.61)
    put('sill','Bush-hammered stone','#a6988b','concrete')
    put('red','Campus paving','#b1806b','cobble')
    put('grass','Landscaping','#708335','grass',.79)
    put('shrub','Holly','#3b542a','shrub',.78)
    put('flower','Chrysanthemum','#fdba46','leaf')
    put('violet','Salvia','#9a739e','leaf')
    put('pink','Petunia','#d3485b','leaf')
    put('turf','Roof sedum','#607344','soil',.82)
    put('interior','Atrium depth','#4b3b2f','plain',.85)
    put('black','Black backing','#1e1c1a','plain',.76)
    put('linen','Retail fittings','#d1c4b1','paint',.55,.10)
    put('white','Ivory enamel','#f4f3eb','paint',.38,.21)
    put('display','Retail light box','#ffdfa4','light',.49,.03,1.61)
    put('rc','Retail ceiling','#fff5e7','light',.5,.035,.72)
    put('oc','Office fluorescent ceiling','#ffe9be','light',.63,.01,.46)
    put('oc2','Office daylight ceiling','#e0ecfa','light',.61,.02,.37)
    put('ow','Lit mineral wall','#dcc69c','light',.73,.02,.31)
    put('ow2','Lit plaster wall','#cdcfd0','light',.72,.01,.238)
    put('ow3','Distant interior','#dacac1','light',.65,.01,.043)
    put('ow4','Warm plaster glow','#ece0ba','light',.62,.01,.153)
    put('ow5','Cool plaster glow','#c3d1d3','light',.62,.01,.127)
    put('blind','Venetian blind','#ece0c9','light',.40,.15,.119)
    put('frost','Backlit storefront glass','#4c6c7c','glass',.18,.42,.067)
    put('warm','2700 K linear lights','#ffca84','light',.29,.18,4.7)
    put('milk','Face lit lettering','#fff5dc','light',.28,.08,2.4)
    put('sign','Genesis channel letters','#fff5dc','light',.28,.08,1.08)
    put('sign2','Genesis white diodes','#cde8ff','light',.31,.04,1.80)
    put('honey','Backlit amber glass','#ffd182','light',.41,.03,1.93)
    put('shopcream','Backlit awning lining','#ffeabf','light',.52,.04,.89)
    put('ice','White LED','#cde8ff','light',.31,.04,4.0)
    put('azure','Holographic blue','#5b78ff','light',.30,.19,2.0)
    put('neon','Lilac strip','#c3b5ff','light',.37,.17,2.7)
    put('darkblue','Blue vitreous enamel','#162961','paint',.23,.33)
    put('shops','Dark green enamel','#243b31','paint',.39,.06)
    put('grape','Violet enamel','#592958','paint',.37,.11)
    put('lime','Satin yellow-green vinyl','#bed03b','paint',.35,.04,.22)
    put('orange','Retroreflective red','#c02323','paint',.35,.05)
    put('ruby','LED cinnabar','#ff3834','light',.30,.12,2.55)
    put('gold','Gold leaf','#ffdb77','metal',.25,.56,.34)
    put('dusk','Indigo video wall','#202b42','metal',.28,.17,.11)
    put('air','胜算之门 • Animated perforated metal','#7e92b7','genesis_led',.22,.64)
    put('led','Violet glass tile','#6e79bd','light',.31,.39,.67)
    put('led2','Cobalt glass tile','#667fc1','metal',.23,.63,.31)
    put('led3','Iridescent blue foil','#8aabdf','metal',.24,.74,.37)
    put('louvers','Bronze sunscreen','#784f3c','metal',.32,.37)
    put('fabric','Membrane','#d8d4cb','paint',.7)
    put('water','Water polished basalt','#17232a','metal',.09,.17)
    put('flag','Flag field','#cb1118','plain',.7)
    put('yellow','Five stars','#ffdc57','plain',.62)
    put('inscription','Matte black stone lettering','#131212','plain',.863,.03)
    return p


def _ellipse(x,y,rx,ry,n=32,a=0,start=0,end=TAU):
    c,s=cos(a),sin(a)
    return [(x+c*rx*cos(t)-s*ry*sin(t),y+s*rx*cos(t)+c*ry*sin(t)) for t in
            [start+(end-start)*i/n for i in range(n+(0 if end-start==TAU else 1))]]


def _curve(p0,p1,p2,p3,n):
    def interp(t):
        a=1-t
        return tuple(a**3*x+3*a*a*t*xx+3*a*t*t*xxx+t**3*xxxx for x,xx,xxx,xxxx in zip(p0,p1,p2,p3))
    return [interp(i/n) for i in range(n+1)]


def _inner(pts,d,closed=False):
    """Positive d to left, preserving shared corners along a facade path."""
    def norm(a,b):
        dx=b[0]-a[0];dy=b[1]-a[1]
        l=hypot(dx,dy)
        return -dy/l,dx/l
    normals=[norm(a,b) for a,b in zip(pts,pts[1:]+([pts[0]] if closed else []))]
    q=[]
    for i,(x,y) in enumerate(pts):
        ax,ay=normals[i-1] if i or closed else normals[0]
        bx,by=normals[i] if i<len(normals) else normals[-1]
        scale=d/max(.40,1+ax*bx+ay*by)
        q.append((x+(ax+bx)*scale, y+(ay+by)*scale))
    return q


def _strip(b,pts,z0,z1,m,width=.2,setback=0,closed=False):
    """Seamless folded flashings, exterior to the right of the path."""
    low=_inner(pts,setback,closed)
    high=_inner(pts,setback+width,closed)
    if closed:
        low.append(low[0]);high.append(high[0])
    v=[(x,y,z) for p,q in zip(low,high) for z in (z0,z1) for x,y in (p,q)]
    fs=[]
    for off in range(0,len(v)-4,4):
        fs.extend([(off,off+4,off+6,off+2),(off+1,off+3,off+7,off+5),
                   (off,off+1,off+5,off+4),(off+2,off+6,off+7,off+3)])
    if not closed:
        o=len(v)-4
        fs.extend([(0,2,3,1),(o,o+1,o+3,o+2)])
    b.mesh(v,fs,m)


def _panel(b,x,y,z,w,h,m,tint=None):
    if min(w,h)<.001:return
    b.face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],m,tint=tint)


def _walk(b,path,loop=False):
    for i,(a,c) in enumerate(zip(path,path[1:]+([path[0]] if loop else []))):
        x,y=a;X,Y=c
        if dist(a,c)<.0001:continue
        yield i,b.local(((x+X)/2,(y+Y)/2,0),atan2(Y-y,X-x)),dist(a,c)


def _block(s,b,w,d,pad=.6,x=0,y=0):
    s.block([b.xyz((x+i*w/2,y+j*d/2,0))[:2] for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],pad)


def _rect(w,d):
    return [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]


def _guard(b,p,a,end,z,h=1.13,n=0):
    x,y=a;X,Y=end
    l=dist(a,end)
    if l<.5:return
    c=b.local((x,y,z),atan2(Y-y,X-x))
    n=n or max(1,round(l/1.8))
    c.box((l/2,0,h),(l+.09,.068,.064),p.silver)
    c.box((l/2,0,.08),(l,.11,.12),p.edge)
    for i in range(n+1):c.box((l*i/n,0,h/2),(.052,.062,h),p.alu)
    _panel(c,l/2,0,h/2,l,h-.09,p.g6)


def _plant(s,b,p,x,y,w,d,z=.17,h=.48,trees=0,bush=True):
    """Masonry trough with jointed stone cope and a real raised planting bed."""
    base=min(z-.036,-.077) if z<.21 else z-.036
    b.box((x,y,(z+h+base)/2),(w,d,z+h-base),p.coal)
    b.box((x,y,z+h+.03),(w+.10,d+.10,.12),p.sill)
    b.box((x,y,z+h+.07),(w-.21,d-.21,.09),p.grass)
    n=max(1,int(max(w,d)/1.6))
    if bush:
        for i in range(n):
            dx,dy=((i+.5)/n-.5)*(w-.38),((i+.5)/n-.5)*(d-.38)
            s.tree(b.xyz((x+(dx if w>=d else 0),y+(dy if d>w else 0),z+h+.08)),min(.88,.62*min(w,d)),'bush')
    for i in range(trees):
        t=(i+.5)/trees-.5
        s.tree(b.xyz((x+(w*t if w>=d else 0),y+(d*t if d>w else 0),z+h+.09)),6.15+i%3*.57)


def _roof_unit(b,p,x,y,z,w=3.4,d=1.8,h=1.9):
    b.box((x,y,z+.11),(w+.42,d+.22,.22),p.sill)
    b.box((x,y,z+h*.5+.22),(w,d,h),p.alu)
    for i in (-1,1):
        b.box((x,y+i*(d*.5+.01),z+.23+h*.5),(w-.22,.035,h-.28),p.dark)
        for j in range(4):b.box((x,y+i*(d*.5+.05),z+.27+h*(j+1)/5),(w-.24,.061,.054),p.alu)
        xx=x+i*.235*w
        b.cyl((xx,y,z+h+.20),(xx,y,z+h+.32),min(w*.207,d*.385),p.dark,14)
        b.cyl((xx,y,z+h+.30),(xx,y,z+h+.35),.12,p.alu,8)


def _lobby(b,p,w,h,z=0,door=True):
    """A shallow double-storey bay behind the curtain wall's actual transparent panels."""
    b.box((0,2.21,z+h*.5),(w+.015,.12,h),p.ow if door else p.rc)
    b.box((0,1,z+.02),(w+.016,2.34,.08),p.beige)
    b.box((0,1,z+h-.07),(w+.016,2.35,.14),p.rc)
    b.box((0,.87,z+h-.18),(w*.68,.13,.05),p.warm)
    if door and w>1.71:
        for j in (-1,1):
            b.box((j*.605,-.09,z+1.43),(1.21,.095,2.78),p.g4)
            b.box((j*1.205,-.095,z+1.43),(.07,.11,2.85),p.alu)
            b.box((j*.04,-.14,z+1.43),(.06,.09,2.79),p.dark)
            b.cyl((j*.184,-.23,z+.75),(j*.184,-.23,z+1.86),.024,p.silver,7)
        b.box((0,-.077,z+2.86),(2.53,.15,.14),p.alu)
    else:
        b.box((0,1.28,z+.56),(w*.68,.69,1.07),p.linen)
        b.box((0,1.28,z+1.12),(w*.74,.79,.09),p.coal)
        for i in range(3):b.box(((i-1)*w*.21,1.45,z+1.3),(.25,.38,.36),[p.alu,p.beige,p.louvers][i])
        b.box((0,2.09,z+h*.62),(w*.72,.10,h*.3),p.display)
        b.box((0,2.03,z+h*.62),(w*.55,.05,.095),p.louvers)
        b.box((0,2.03,z+h*.54),(w*.34,.05,.086),p.louvers)
    _panel(b,0,0,z+h*.5,w,h,p.g4)
    for j in range(3):
        b.box(((j-1)*w/2,-.025,z+h*.5),(.072,.118,h),p.edge)
    b.box((0,-.01,z+h*.86),(w,.105,.076),p.alu)


def _redflag(b,p,x,y,z,w=2.26):
    """Bilaterally cambered field and five separately sized stars in a gentle easterly."""
    H=w*2/3
    def pos(u,v,off=0):
        a=.19*sin(u*8.5)+.074*sin(18*u+v*2.2)
        return (x-u*w, y+a*(.5+u*.52)+off, z-v*H-.09*w*u+.04*w*u*sin(9*u+v))
    verts=[pos(i/24,j/7) for j in range(8) for i in range(25)]
    faces=[(j*25+i,j*25+i+1,(j+1)*25+i+1,(j+1)*25+i) for j in range(7) for i in range(24)]
    b.mesh(verts,faces,p.flag,True)
    for u,v,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        rot=-pi/2 if r==3 else atan2(5-v,5-u)
        for off in (.009,-.009):
            mid=pos(u/30,v/20,off)
            vv=[pos((u+cos(rot+i*pi/5)*r*(.39 if i%2 else 1))/30,(v+sin(rot+i*pi/5)*r*(.39 if i%2 else 1))/20,off) for i in range(10)]
            b.mesh(vv+[mid],[(10,i,(i+1)%10) for i in range(10)],p.yellow)


def _reveal(c,p,w,h,seed,group,retail=False,depth=1.48,commercial=False,lounge=False):
    """Furnish the setback between an exterior window plane and its inner shell.

    Continuous opaque spandrels above and below each opening are formed by
    the host structure. Blinds are individual mesh blades and curtains are
    draped meshes so they keep their occlusion in side and elevated views.
    """
    r=Random(seed)
    q=Random(group)
    value=q.random()+r.uniform(-.10,.10)
    warm=q.random()>.43
    lit=value>(.20 if retail else .36)
    ceiling=(p.oc if warm else p.oc2) if lit else p.coal
    if not lit:wall=r.choice((p.interior,p.edge,p.coal))
    elif value<.49:wall=p.ow3
    elif value<.87:wall=p.ow4 if warm else p.ow5
    else:wall=p.ow if warm else p.ow2
    if lounge:
        lit=warm=True
        ceiling=p.globe
        wall=p.ow if r.random()<.57 else p.ow4
    xlo,xhi=-w/2-.14,w/2+.14
    y=depth
    _panel(c,0,y,h*.5,w+.37,h+.071,wall)
    c.face([(xlo,y+.04,h),(xhi,y+.04,h),(xhi,.04,h),(xlo,.04,h)],ceiling)
    c.face([(xlo,.04,0),(xhi,.04,0),(xhi,y+.08,0),(xlo,y+.08,0)],p.sill)
    if r.random()<.30:
        x=-w/2
        c.face([(x,.10,.01),(x,y,.01),(x,y,h),(x,.10,h)],wall if lit else p.linen)
    if lit:
        c.box((r.uniform(-.07,.07)*w,y*.54,h-.088),(r.uniform(.54,.91)*w,.156,.085),p.milk if warm else p.ice)
        if retail and r.random()>.38:
            c.box((.0,y*.79,h*.76),(w*.95,.104,.063),p.warm if warm else p.milk)
    if retail:
        # A recessed shop window, with a rail of pendant lights or display stock.
        c.box((0,y*.71,.51),(w*.76,y*.32,.97),p.linen if lit else p.coal)
        c.box((0,y*.71,1.02),(w*.85,y*.43,.089),p.alu)
        mode=r.randint(0,3)
        if mode==0:
            _panel(c,0,y-.10,h*.54,w*.66,h*.49,p.led2 if lit else p.edge)
            if commercial:
                for j in range(3):_panel(c,-w*.046,y-.145,h*.58-j*.19,w*(.28+.058*j),.063,p.sign if lit else p.shell)
            else:
                c.text('AI',(0,y-.154,h*.57),.35,p.sign if lit else p.silver,width=.58,depth=.044)
        elif mode==1:
            c.cyl((0,y*.55,h*.71),(0,y*.55,h),.019,p.dark,5)
            c.cyl((0,y*.55,h*.65),(0,y*.55,h*.71),.25,p.display if lit else p.slab,8,.100)
        else:
            for j in range(3):
                x=(j-1)*w*.238
                ht=r.uniform(.31,.713)
                c.box((x,y*.68,1.04+ht/2),(w*.164,.24,ht),r.choice((p.louvers,p.shell,p.slab,p.darkblue,p.coal,p.gold)))
    else:
        mode=r.randrange(5)
        if mode==0:
            _panel(c,w*.17,y-.04,h*.355,min(.84,w*.44),h*.70,p.louvers if warm else p.g3)
            _panel(c,w*.19,y-.065,h*.505,w*.103,h*.22,ceiling)
        elif mode==1:
            c.box((-.16*w,y*.73,.62),(w*.54,y*.37,1.21),p.shell)
            for k in range(3):
                _panel(c,-.16*w,y*.535,.33+k*.34,w*.53,.043,p.edge)
        elif mode==2:
            x=w*.24
            c.box((x,y*.67,h*.36),(.12,y*.65,h*.76),p.slab)
        else:
            # Compact workstation seen above the sill.
            z=.43 if h<2.8 else .82
            c.box((0,y*.70,z),(w*.78,y*.39,.073),p.sill)
            c.box((-.257*w,y*.68,.5*z),(w*.21,.48,z),p.shell)
            c.box((.322*w,y*.67,.5*z),(.058,.49,z),p.alu)
            if w>1.92 and h>3.1:
                c.box((.18*w,y*.365,.91),(.47,.092,.66),p.coal)
                c.box((.18*w,y*.423,.52),(.47,.39,.09),p.edge)
                c.box((.18*w,y*.423,.28),(.11,.11,.54),p.alu)
            x=r.uniform(-.17,.17)*w
            c.box((x,y*.71,z+.22),(.074,.096,.43),p.alu)
            c.box((x,y*.71,z+.45),(min(.83,w*.44),.10,.437),p.edge)
            if lit and r.random()<.42:_panel(c,x,y*.71-.057,z+.45,min(.77,w*.40),.385,p.oc2)
    u=r.random()
    sd=r.choice((-1,1))
    if u<.24:
        # Drawn pleated fabric, varying fullness and gathering.
        shift=r.uniform(.19,.62)
        hanging=r.uniform(.64,.99)*h
        x1=sd*(w*.48)
        x2=x1-sd*w*shift
        n=8
        pts=[(x1+(x2-x1)*j/n+sd*k*(.024-.058*j/n),.215+.086*(j%2),h-.015-k*hanging)
             for k in (0,1) for j in range(n+1)]
        c.mesh(pts,[(j,j+1,j+2+n,j+1+n) for j in range(n)],p.blind if lit else p.sill,True)
    elif u<.47:
        size=r.uniform(.36,1.00)*w
        x=sd*(w-size)*.48
        n=r.randint(3,max(4,round(h/.19)))
        for j in range(n):
            z=h-.17*j-.11
            y=.238
            c.face([(x-size/2,y-.062,z-.067),(x+size/2,y-.062,z-.067),
                    (x+size/2,y+.062,z+.049),(x-size/2,y+.062,z+.049)],p.blind if lit else p.shell)
        c.box((x,.21,h-.17*n),(size,.105,.068),p.alu)
    elif u<.63:
        size=r.uniform(.24,.89)*h
        _panel(c,0,.117,h-size*.5,w*.927,size,p.ow3 if lit else p.sill)
        _panel(c,0,.111,h-size,w*.95,.072,p.silver)


def _rotunda(s,p):
    """Two interlocked elliptical volumes with distinct slab depths and closed perimeter walls."""
    b=s.batch('原点大厦  01B  /  west drum, ribbons & retail interiors')
    drum=_ellipse(-310.4,71.6,17.7,25.1,41,.035,-.18,4.07)
    drum += [(-316.0,56.2),(-312.0,61.0),(-305,63.9),(-297.2,64.1)]
    glass=_ellipse(-306.7,65.1,9.43,12.7,44,.041)
    b.prism(_inner(drum[:42],1.81)+drum[42:],-.035,40.84,p.edge)
    b.prism(_inner(glass,1.73,True),13.36,44.46,p.edge)
    b.prism(glass,13.33,14.61,p.sill)
    b.prism(glass,41.80,44.46,p.g3)
    _strip(b,glass,44.47,44.91,p.alu,.27,-.031,True)
    b.prism(_inner(glass,.13,True),44.42,44.54,p.roof)
    for i in range(3):_roof_unit(b,p,-310.97+4.18*i,64.10,44.55,3.54,2.24,1.75)
    for a,loops,z0,dz in ((drum,6,14.47,4.33),(glass,7,14.62,3.88)):
        small=a is glass
        for i in range(loops):
            z=z0+i*dz
            t=3.48 if small else 2.22
            _strip(b,a,z,z+.26,p.alu,.44,-.30,True)
            _strip(b,a,z+t+.33,z+dz+.317,p.g3 if small else p.shell,2.28,-.015,True)
            _strip(b,a,z+t+.31,z+t+.40,p.silver,.38,-.24,True)
            if not small:
                _strip(b,a,z+t+.44,z+dz+.16,p.shell,.51,-.244,True)
                _strip(b,a,z+t+.52,z+t+.58,p.alu,.74,-.45,True)
            for j,c,w in _walk(b,a,True):
                if not small and j>=38:
                    c.box((0,.93,z+1.47),(w+.11,2.18,2.62),p.shell)
                    c.box((-w/2,-.18,z+1.51),(.033,.077,2.41),p.ash2)
                    c.box((0,-.176,z+1.56),(w,.066,.029),p.ash2)
                    continue
                _panel(c,0,-.091,z+t/2+.33,w-.041,t,p.g7)
                c.box((-w/2,-.134,z+t/2+.33),(.061,.108,t+.10),p.silver if small else p.edge)
                if small or j%2==0:c.box((0,-.123,z+t*.72+.30),(w,.088,.073),p.alu)
                if (not small and j>=4) or (small and (j>=20 or i==6)):
                    hot=small and ((i==6 and 21<=j<=40) or (i in (2,4,5) and 27<=j<=30))
                    _reveal(c.local((0,0,z+.31)),p,w,t,4319+j*609+i*719,167*(i+3)+j//(3 if small else 4)+26713*small,lounge=hot)
                    if hot:
                        c.box((0,.57,z+t+.19),(w+.034,.39,.102),p.warm)
                        if j%2==1:
                            c.cyl((0,.50,z+t*.68),(0,.50,z+t+.18),.018,p.edge,6)
                            c.cyl((0,.50,z+t*.68),(0,.50,z+t*.68+.21),.148,p.honey,11,.083)
                        if j in (24,29,34,39):
                            s.light('圆筒角厅 • 端厅',c.xyz((0,.83,z+t*.72)), '#ffae4d',51,.29)
        if not small:
            # Arms carry a row of luminaires clear of the projecting spandrels.
            for j,c,w in _walk(b,a):
                if j not in (27,31,35,38,40):continue
                c.box((0,-1.03,14.07),(.143,2.27,.151),p.alu)
                _wash(s,c,p,.0,-2.02,14.14,(0,.08,26.8),138 if j<38 else 192,.796,'#ffe4c7')
                c.box((0,-.776,41.37),(.154,1.52,.097),p.alu)
                c.box((0,-1.48,41.34),(.72,.134,.141),p.edge)
                c.box((0,-1.48,41.259),(.67,.116,.025),p.sign)
                s.light('原点 • 西翼檐口',c.xyz((0,-1.67,41.18)),'#ffead0',94,3.77,
                        'AREA',c.xyz((0,.0,27.5)))
        if small:
            for j in range(6):_strip(b,a,42.14+j*.405,42.29+j*.405,p.alu,.34,-.25,True)
        else:
            b.prism(a,40.32,40.88,p.slab)
            _strip(b,a,40.88,41.44,p.shell,.26,.09,True)
            _strip(b,a,41.34,41.53,p.alu,.54,-.055,True)
            for i in range(4):
                z=.16+4.52*i
                _strip(b,a,z,z+.26 if i!=3 else z+.86,p.alu,2.18,-.19,True)
            for j,c,w in _walk(b,a,True):
                if j>=41:continue
                for i in range(3):
                    z=.41+i*4.52
                    _panel(c,0,-.082,z+2.14,w-.077,4.28,p.g4 if i==0 else p.g7)
                    c.box((0,-.145,z+3.26),(w,.117,.086),p.alu)
                    if i==0 and 24<=j<=38:
                        _display(c.local((0,1.25,z)),p,w+.015,4.23,173+j*143)
                        if j in (25,29,33,36):
                            s.light('西翼橱窗',c.xyz((0,-1.55,3.53)),'#ffe4ba',252,1.12)
                    elif j>=4:
                        _reveal(c.local((0,0,z)),p,w,4.23,9136+j*431+i*319,1978+i*314+j//3,True)
                c.box((-w/2,-.066,6.85),(.107,.25,13.7),p.silver)


def _garden(s,b,p):
    """Twin rooflights, sedum strips and the maintenance walk on the visible podium roof."""
    # The long axes and mullions align to the local north-south planning grid.
    for j in range(2):
        c=b.local((-295.81+18.47*j,19.73+.55*j,14.03),.029)
        c.box((0,0,.155),(14.91,9.48,.35),p.sill)
        c.box((0,0,.331),(14.67,9.32,.21),p.dark)
        for k in range(7):
            x=(k-3)*2.035
            for sign in (-1,1):
                y=sign*4.49
                c.face([(x-.984,y,.466),(x+.984,y,.466),(x+.984,0,.968),(x-.984,0,.968)],p.g3)
                c.face([(x-.977,y,.493),(x+.977,y,.493),(x+.977,0,.996),(x-.977,0,.996)],p.g6)
                c.beam((x-1.018,y,.45),(x-1.018,0,1.01),.11,.12,p.alu)
                c.beam((x+1.018,y,.45),(x+1.018,0,1.01),.061,.12,p.silver)
        c.box((0,0,1.02),(14.53,.174,.144),p.silver)
        for sign in (-1,1):
            c.box((0,sign*4.58,.433),(14.73,.227,.157),p.alu)
            c.box((sign*7.26,0,.643),(.21,9.24,.511),p.edge)
    c=b.local((-286.54,20.0,14.03),.029)
    c.box((0,6.18,.032),(2.62,50.34,.091),p.pave)
    for x,w in [(-14.21,25.77),(12.48,22.26)]:
        c.box((x,6.84,.031),(w,2.67,.091),p.pave)
    for j in range(25):
        c.box((0,j*1.98-17.45,.082),(2.57,.025,.023),p.sill)
    for x,y,w,d in ((-15.35,15.92,12.43,6.71),(8.42,-11.67,12.66,6.59),(-11.47,24.51,11.44,6.69)):
        c.box((x,y,.052),(w,d,.091),p.red)
        for j in (-1,1):c.box((x,y+j*d/2,.082),(w,.13,.099),p.sill)
    for x,y in [(-16.1,15.76),(-8.14,24.68),(11.64,-11.77)]:
        _roof_unit(c,p,x,y,.095,3.40,2.48,1.12)
        for j in (-1,1):c.cyl((x+.48*j,y+1.25,.079),(x+.48*j,y+2.37,.079),.054,p.alu,7)
    for x,y,w,d in [(-10.52,10.36,16.79,1.45),(9.05,10.81,12.67,2.45),(-25.03,14.20,2.21,9.63),
                    (19.16,-2.62,2.59,14.68),(5.09,21.34,5.62,1.72),(-3.53,-10.04,1.65,7.63)]:
        _plant(s,c,p,x,y,w,d,.031,.24,0)
    for x,y in [(-13.61,18.48),(-19.42,22.31),(17.12,-4.73),(12.21,14.48)]:
        s.tree(c.xyz((x,y,.047)),3.45,'plane')
    for j in range(7):
        x=-23.09+3.84*j
        c.box((x,12.49,.182),(.118,.118,.374),p.edge)
        c.box((x,12.49,.41),(.135,.135,.093),p.sign)


def _genesis_lighting(s,base):
    """A separate light schedule for Genesis. Work surfaces stay much dimmer than the displays."""
    p=SimpleNamespace(**vars(base))
    def tone(name,color,power,rough=.62):
        return s.mat('TS • 原点 / '+name,color,rough=rough,metal=.018,emit=power,kind='light')
    p.title=tone('Stone channel letters','#fff5dc',1.49,.27)
    p.oc=tone('Indirect warm ceiling','#f1d2a4',.216)
    p.oc2=tone('Indirect neutral ceiling','#d3d9d5',.153)
    p.ow=tone('Ochre meeting room','#d8b779',.172)
    p.ow2=tone('Outer office','#c2caca',.112)
    p.ow3=tone('Secondary partitions','#b4ada1',.021)
    p.ow4=tone('Pale birch panelling','#dfc390',.072)
    p.ow5=tone('Frosted glazed return','#afc2bb',.053)
    p.dimwall=tone('Frosted aisle glass','#b5bbc5',.027)
    p.pinewall=tone('Partition on the borrowed-light side','#d6b384',.052)
    p.difflamp=tone('Late task lighting','#f9dba8',.51,.42)
    p.stepglow=tone('Recessed tread lighting','#ffd19b',2.27,.35)
    p.blind=tone('Linen screens','#d2bf9f',.053)
    p.globe=tone('Pendant shade','#ffc575',1.07,.37)
    p.opaque=tone('Diffuse glass partition','#98a6ac',.061)
    p.strip1=tone('Task light 3000 K','#ffce85',1.54,.34)
    p.strip2=tone('Task light 4200 K','#eae8cc',1.18,.34)
    p.pave=s.mat('TS • 原心广场 / Flame finished granite','#dcd6c9',rough=.46,kind='paver',period=2.58)
    p.granite=s.mat('TS • 原心广场 / Honed stone bands','#c8c3b9',rough=.44,kind='stone',period=2.73)
    p.trim=s.mat('TS • 原心广场 / Dark granite bands','#787575',rough=.49,kind='stone',period=1.83)
    p.shell=s.mat('TS • 原点 / Travertine rainscreen','#d5d1c9',rough=.51,metal=.045,kind='panel',period=7.3)
    return p


def _wash(s,c,p,x,y,z,target,power,cone,color,name='原点 • 白麻石洗墙'):
    """Small aimable luminaire. Origin is on the deck, light starts just beyond the glass."""
    c.box((x,y,z+.04),(.47,.285,.085),p.edge)
    for dx in (-.18,.18):c.box((x+dx,y,z+.145),(.034,.13,.25),p.alu)
    pos=(x,y,z+.216)
    ray=tuple((a-b)/dist(target,pos) for a,b in zip(target,pos))
    def pt(d):return tuple(a+d*b for a,b in zip(pos,ray))
    c.beam(pt(-.074),pt(.047),.354,.17,p.edge)
    c.beam(pt(.045),pt(.06),.321,.141,p.milk)
    # A broad emitting surface stands for the row of small lenses along a
    # cornice. Unlike a cluster of point sources it has no circular beam edge.
    if target[2]>z:
        s.light(name,c.xyz(pt(.229)),color,power,4.55,'AREA',c.xyz(target))
    elif target[1]<-19:
        # The broad group models the run of lenses across the parapet.
        s.light(name,c.xyz(pt(.497)),color,power*.162,4.72,'AREA',c.xyz(target))
    else:
        s.light(name,c.xyz(pt(.219)),color,power,1.06,'SPOT',c.xyz(target),cone)


def _origin(s,p):
    """Original Dongsheng site, as renovated. Plaza faces the southwest junction."""
    p=_genesis_lighting(s,p)
    s.skip(33457835)
    deck=[(-341.8,-32.5),(-338.2,-37.2),(-272.2,-33.6),(-247.1,-16.1),(-231,-12.9),
          (-232.2,84.4),(-270.3,84.8),(-290.1,104.2),(-332.7,103.6),(-334.4,80),(-341,63)]
    s.block(deck)
    b=s.batch('原点大厦  01  /  curved upper offices')
    # Plan in surveyed orientation, arc gets deeper toward the midpoint.
    arc=_curve((-302.0,58.4),(-268.9,54.8),(-253.2,28.4),(-253.3,6.3),25)
    back=_curve((-234.8,25.9),(-240.4,59.5),(-264.0,80.6),(-302.2,85.7),22)
    inset=[(-249.18,5.66),(-249.18,-5.5),(-250.9,-5.5),(-243.9,-9.3),
           (-233.7,-9),(-233.9,2.5),(-235.68,2.51)]
    cap=41.25
    b.prism(_inner(arc,2.58)+inset+_inner(back,1.79)+[(-315.4,81.7),(-315.7,67)],13.45,cap,p.shell)
    _strip(b,arc,13.45,14.56,p.shell,3.49,-.035)
    _strip(b,arc,40.69,41.32,p.shell,3.12,-.04)
    # Rooms span between one and four window bays with coordinated lights and glazing.
    rand=Random(2397)
    rooms={}
    for fl in range(6):
        k=0
        while k<len(arc)-1:
            cluster=rand.randrange(1000,100000)
            n=rand.choice((1,2,2,3,4))
            for i in range(k,k+n):rooms[fl,i]=cluster
            k+=n
    # The concave side has a continuous shaded reveal between stacked pale bands.
    for path,isfront in ((arc,True),(back,False)):
        n=6
        for i in range(n):
            z=14.42+4.39*i
            if not isfront:
                _strip(b,path,z-.23,z+.34,p.alu,2.06,-.13)
                _strip(b,path,z+3.27,z+4.38,p.shell,2.15,-.054)
            else:
                _strip(b,path,z-.06,z+.23,p.alu,3.66,-.16)
                _strip(b,path,z+3.29,z+4.38,p.shell,3.64,-.054)
            _strip(b,path,z+3.35,z+4.10,p.shell,.32,-.23)
            _strip(b,path,z+3.25,z+3.42,p.silver,.52,-.46)
            if isfront:_strip(b,path,z+4.00,z+4.14,p.alu,.49,-.42)
            _strip(b,path,z+.21,z+.29,p.alu,.29,-.24)
            for j,c,w in _walk(b,path):
                if isfront:
                    _office(c.local((0,0,z-.185)),p,w,3.92,1721+i*37+j*869,rooms[i,j],world=s)
                    c.box((0,-.115,z+1.81),(.065,.129,3.33),p.alu)
                    c.box((0,-.122,z+2.75),(w,.154,.074),p.alu)
                    c.box((0,-.12,z+.26),(w,.16,.14),p.g3)
                else:
                    _reveal(c.local((0,0,z+.31)),p,w,2.96,3956+i*941+j*27,8128+i*314+j//3)
                    c.box((0,-.153,z+1.81),(.065,.098,2.96),p.edge)
                    c.box((0,-.122,z+2.75),(w,.154,.074),p.alu)
                for k in (-1,1):
                    x=k*w*.25
                    _panel(c,x,-.156,z+1.53,w*.5-.065,2.44,p.g7)
                    _panel(c,x,-.152,z+3.01,w*.5-.071,.48,p.g7)
                    if i%2==j%3 and k==1:
                        c.box((x,-.185,z+2.38),(w*.5-.10,.065,.058),p.edge)
        for j,c,w in _walk(b,path):
            c.box((-w/2,-.19,27.93),(.079,.18,26.78),p.alu)
        _strip(b,path,cap-.19,cap+.15,p.alu,.57,-.26)
        _strip(b,path,cap+.14,cap+.84,p.shell,.18,.03)
        _strip(b,path,cap+.83,cap+.92,p.silver,.31,-.04)
    # End cap. The large unbroken stone return and vertical lettering are
    # prominent in the 2026 and pre-refit street views alike.
    side=[(-253.3,6.3),(-250.9,5.6),(-250.9,-5.5),(-243.9,-9.3),(-233.7,-9),(-233.9,2.5),(-234.8,25.9)]
    b.prism(side+[(-242,32),(-252,23)],-.06,13.45,p.shell)
    b.prism(side+[(-242,32),(-252,23)],cap,cap+.34,p.shell)
    for i,c,w in _walk(b,side):
        if i in (1,5):
            c.box((0,.93,14.07),(w+.086,2.01,1.52),p.shell)
            for j in range(6):
                z=14.45+j*4.39
                n=max(2,round(w/1.81))
                for k in range(n):
                    x=(k+.5-n*.5)*w/n
                    _reveal(c.local((x,0,z+.397)),p,w/n,2.69,61718+27*k+j*135+i*663,2198+j*631+i*26+k//3)
                    _panel(c,x,-.033,z+1.74,w/n-.052,2.68,p.g7)
                    c.box((x-w/(2*n),-.046,z+1.73),(.058,.092,2.7),p.edge)
                c.box((0,-.083,z+2.52),(w,.16,.064),p.alu)
                c.box((0,.91,z+3.931),(w+.086,1.90,1.727),p.shell)
                c.box((0,-.083,z+3.36),(w,.32,.15),p.alu)
                c.box((0,-.084,z+.213),(w,.31,.095),p.alu)
                for k in range(1,5):
                    c.box(((k/5-.5)*w,-.062,z+3.91),(.024,.043,1.48),p.ash2)
        elif i==0:
            c.box((.0,1.32,27.56),(w+.19,2.70,27.64),p.shell)
            for j in range(6):
                c.box((.0,.0,14.79+j*4.39),(w+.18,.56,.27),p.alu)
        if i==2:
            # Project from the lower retail roof toward the vertical name wall.
            for sign in (-1,1):
                _wash(s,c,p,sign*2.13,-3.01,13.801,(sign*1.79,.07,27.1),328,.83,'#ffebd6')
                c.box((sign*2.13,-.728,41.47),(.119,1.545,.098),p.alu)
                c.box((sign*2.13,-1.46,41.44),(.71,.134,.131),p.edge)
                c.box((sign*2.13,-1.46,41.363),(.67,.119,.031),p.sign)
                s.light('原点 • 东翼檐口',c.xyz((sign*2.13,-1.72,41.22)),'#ffe4cc',105,3.85,
                        'AREA',c.xyz((sign*1.84,.0,27.8)))
            for j,t in enumerate('原点大厦'):
                c.text(t,(0,-.15,38.2-j*2.52),2.02,p.title,width=2.02,depth=.12)
        if i==4:
            for j,t in enumerate('原点大厦'):
                c.text(t,(.46,-.13,38.0-j*2.56),1.95,p.title,width=1.95,depth=.10)
        if i in (2,3,4):
            for j in range(20):c.box((0,-.014,2.2+1.93*j),(w,.04,.034),p.ash2)
            for j in range(1,6):c.box(((j/6-.5)*w,-.013,20.7),(.028,.035,41.3),p.ash2)
    _rotunda(s,p)
    # Roof and courtside equipment.
    for j,(x,y,a) in enumerate([(-279,67,-.42),(-259,54,-.76),(-244.8,34,-1.16),(-244.2,16,-1.50)]):
        c=b.local((x,y,cap),a)
        c.box((0,0,.96),(11.8,5.25,1.98),p.sill)
        c.box((0,0,1.99),(12.02,5.55,.20),p.coal)
        for k in (-3.6,.2,3.8):_roof_unit(c,p,k,0,2.09,2.8,1.75,.87)
    b.cyl((-238,3,41),(-238,3,48.4),.047,p.alu,7)
    # Separate retail and common foyer, reconstructed with full-depth glazing.
    b=s.batch('原点大厦  02  /  finned retail podium & sky garden')
    bow=_curve((-322.4,43.7),(-314.3,20.0),(-297.1,-3.0),(-265.5,-10.3),44)
    hide=[(-246.2,-4.7),(-237.8,4.5),(-238.0,34.6),(-278.2,75.8),(-313.0,83)]
    base=bow+hide
    b.prism(_inner(bow,2.95)+hide,-.04,13.75,p.sill)
    for z in (4.38,8.91,13.44):b.prism(base,z-.062,z+.242,p.alu)
    b.prism(base,13.65,13.96,p.sill)
    b.prism(_inner(base,1.42,True),13.958,14.02,p.turf)
    for z in (.23,4.42,8.94,13.57):
        _strip(b,bow,z,z+.27,p.tube,.98,-.69)
        if z>=4:_strip(b,bow,z-.09,z+.015,p.alu,.77,-.62)
        if z in (4.42,13.57):_strip(b,bow,z-.122,z-.077,p.ice,.055,-.59)
    _strip(b,bow,.153,.244,p.trim,.918,-.681)
    _strip(b,bow,.163,.247,p.granite,.40,-1.074)
    for j,c,w in _walk(b,bow):
        for k in (0,1):
            _arcade(c,p,w,k,j)
        if j in range(1,43):
            _showroom(c,p,w+.022,j)
        else:
            _panel(c,0,.02,2.28,w,4.20,p.g5)
        c.box((-w/2,-.031,2.34),(.19,.39,4.19),p.tube if j%2==0 else p.alu)
        c.box((0,.07,14.55),(w+.02,.054,1.27),p.g6)
        c.box((w/2,.04,14.55),(.058,.11,1.30),p.silver)
        c.box((0,.06,15.20),(w+.03,.126,.074),p.alu)
    # Independent over-door signs fixed to the mullion caps.
    for i,c,w in _walk(b,bow):
        if i in (16,22,29): c.box((0,-.55,11.1),(1.41,.23,3.98),p.darkblue)
        if i in (22,29): c.text('AI',(0,-.71,11.48),.65,p.sign2,width=.95)
        if i==16:c.text('原点',(0,-.72,11.60),.50,p.sign2,width=1.10)
        if i==26:
            c.box((0,-.82,4.06),(8.15,1.85,.26),p.darkblue)
            c.text('北京AI原点社区',(0,-1.789,4.03),.30,p.sign2,width=4.45)
    c=b.local((-264.65,-13.25,0),-.49)
    c.box((0,.54,10.32),(17.92,3.04,15.03),p.dark)
    c.box((0,-1.04,10.71),(17.58,.15,13.78),p.dusk)
    for j in range(12):
        c.box((0,-1.122,4.04+j*1.14),(17.48,.016,.009),p.edge)
    for j in range(10):
        c.box(((j-4.5)*1.74,-1.124,10.67),(.012,.019,13.63),p.edge)
    for sign in (-1,1):
        for j in range(34):
            c.box((sign*8.985,.63,3.06+j*.432),(.119,2.65,.084),p.edge)
    for j in range(4):c.box(((j-1.5)*4.64,-.10,1.51),(.29,.61,3.05),p.edge)
    c.box((0,.93,1.49),(17.65,.21,2.97),p.coal)
    for j in range(7):
        x=(j-3)*2.46
        _display(c.local((x,.69,.19)),p,2.43,2.54,439+j*27)
    for j in (-1,1):s.light('屏下橱窗',c.xyz((j*5.17,-.46,2.41)),'#f8e6d3',91,.36)
    _east_retail(s,b,p)
    c=b.local((-324.1,46.39,0),-1.195)
    c.box((0,.53,7.13),(10.0,2.18,14.29),p.edge)
    for i in range(-5,6):c.box((i*.88,-.61,7.18),(.053,.14,13.50),p.alu)
    c.text('秀儿四九城',(0,-.77,12.80),.90,p.sign,width=5.94)
    c.text('新 京 菜',(0,-.77,11.60),.53,p.sign,width=3.08)
    _garden(s,b,p)
    # Retail bays on the wrap-around return toward the pedestrian lane.
    for i,c,w in _walk(b,hide[:-1]):
        if i==0 or w<6:continue
        n=max(2,round(w/3.5))
        for k in range(n):
            x=(k+.5-n/2)*w/n
            _panel(c,x,-.031,2.28,w/n-.16,3.91,p.g5)
            c.box((x,-.093,4.25),(w/n,.46,.18),p.alu)
            if i==1:c.box((x,-.112,1.38),(.093,.25,2.42),p.tube)
    # The curved rear continues to grade above a narrow service lane.
    path=back[11:]
    _strip(b,path,-.037,13.48,p.sill,9.24,1.73)
    for j in range(4):
        z=.155+j*4.46
        _strip(b,path,z-.051,z+.48,p.alu,2.18,-.21)
        _strip(b,path,z+.49,z+.60,p.edge,2.13,-.11)
    for i,c,w in _walk(b,path):
        for j in range(3):
            _reveal(c.local((0,0,.749+j*4.46)),p,w,3.91,715+i*301+j*714,1287+i//2+j*471,j==0)
            _panel(c,0,-.025,2.71+j*4.46,w-.125,3.91,p.g7)
            c.box((0,-.114,3.65+4.46*j),(w,.145,.106),p.alu)
        c.box((-w/2,-.091,6.88),(.164,.276,13.55),p.alu)
        c.box((0,-.061,6.88),(.079,.211,13.55),p.alu)
    _plaza(s,p,deck,bow)

def _loft(b,sections,m,smooth=False,closed=True,caps=False):
    n=len(sections[0])
    verts=[v for row in sections for v in row]
    faces=[]
    for row in range(len(sections)-1):
        for i in range(n if closed else n-1):
            k=row*n
            faces.append((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i))
    if closed and caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    b.mesh(verts,faces,m,smooth)


def _forecourt(b,p,deck,bow):
    """One continuous stone bed. The coping, paving and slot channels share cut edges."""
    import shapely as sh
    from shapely.geometry import Polygon,Point
    from shapely.ops import triangulate
    top=.165
    path=_ccw(deck)
    b.face([(x,y,-.08) for x,y in reversed(path)],p.pave)
    for a,d in zip(path,path[1:]+path[:1]):
        b.face([(*a,-.08),(*d,-.08),(*d,top),(*a,top)],p.pave)
    def finish(shape,mat):
        for part in sh.get_parts(shape):
            if part.area<1.e-6:continue
            if not part.interiors:
                poly=_ccw(list(part.exterior.coords))
                b.face([(x,y,top) for x,y in poly],mat,tint=.47)
            elif hasattr(sh,'constrained_delaunay_triangles'):
                for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                    pts=_ccw(list(tri.exterior.coords))
                    b.face([(x,y,top) for x,y in pts],mat,tint=.47)
            else:
                for tri in triangulate(part):finish(tri.intersection(part),mat)
    bed=Polygon(path)
    # Long radial courses follow the concave entrance. Slotted drains are
    # recessed in the granite itself, clear of the raised elliptical dais.
    for pts,lo,hi,material in (
        (bow[1:43],.72,1.43,p.granite),(bow[1:43],1.43,1.494,p.trim),
        (bow[1:43],3.19,3.38,p.granite),(bow[1:43],6.41,6.92,p.granite),
        (bow[1:43],6.92,6.99,p.trim),
        (path[:3],.54,.91,p.trim),(path[:3],.91,1.4,p.granite),
        (path[-1:]+path[:1],.53,.86,p.trim)):
        d1,d2=(-hi,-lo) if pts[0] in bow else (lo,hi)
        band=Polygon(_inner(pts,d1)+_inner(pts,d2)[::-1])
        portion=bed.intersection(band)
        finish(portion,material)
        bed=bed.difference(band)
    # Flush inspection covers and their cast rings, visible at walking height.
    for x,y in [(-335.24,-13.27),(-313.11,-26.02),(-289.86,-18.44),
                (-324.76,22.85),(-281.37,-14.29)]:
        rim=Point(x,y).buffer(.403,quad_segs=11)
        if not bed.contains(rim):continue
        bed=bed.difference(rim)
        face=Point(x,y).buffer(.352,quad_segs=11)
        finish(rim.difference(face),p.trim)
        finish(face,p.edge)
        b.torus((x,y,top+.004),(0,0,1),.286,.009,p.alu,24,4)
        for d in (-1,1):b.box((x+d*.215,y,top+.005),(.052,.126,.013),p.ink)
    finish(bed,p.pave)


def _letter_return(b,p,ch,width):
    """Offset the actual Noto glyph in metres for an even metal rim behind its luminous face."""
    import typekit,shapely
    from shapely.affinity import affine_transform
    gs,cmap=typekit.font(True)
    pen=typekit.Curves(gs)
    gs[cmap[ord(ch)]].draw(pen)
    poly=shapely.union_all(typekit.fill(pen.contours))
    u,v,x,z=poly.bounds
    sx,sz=width/(x-u),.291/(z-v)
    scaled=affine_transform(poly,(sx,0,0,sz,-sx*(u+x)*.5,-sz*(v+z)*.5+4.493))
    for outline in shapely.get_parts(scaled.buffer(.019,quad_segs=3)):
        _raised_contour(b,outline,p.darkblue,(-.153,-.078))


def _plaza(s,p,deck,bow):
    """AI Genesis pedestrian forecourt with two air wells adapted into a portal."""
    b=s.batch('原心广场  03  /  steps, lawns and flag court')
    _forecourt(b,p,deck,bow)
    # Ground courses run with the two streets, while the dais points at the junction.
    c=b.local((-314.4,-9.25,0),-.68)
    for i in range(3):
        r=22.5-i*.66;v=11.45-i*.62
        a=_ellipse(0,1.6,r,v,72,.06)
        z=.16+.147*i
        c.prism(a,z,z+.147,p.granite if i<2 else p.pave)
        _strip(c,a,z+.076,z+.112,p.edge,.086,-.028,True)
        _strip(c,a,z+.112,z+.146,p.slab,.185,-.049,True)
        if i==1:_strip(c,a,z+.073,z+.099,p.stepglow,.054,-.036,True)
    for i in (-1,1):
        x,y=(i*14.5,-6.52-i*.24)
        shape=_ellipse(x,y,7.28,2.64,30,i*.16)
        coping=_inner(shape,.184,True)
        _loft(c,[[(u,v,.164) for u,v in shape],[(u,v,.812) for u,v in coping]],p.alu,True,caps=True)
        c.prism(coping,.81,.845,p.silver)
        c.prism(_inner(coping,.15,True),.84,.887,p.grass)
        _strip(c,shape,.281,.323,p.stepglow,.052,-.018,True)
        for k in (19,22,25):
            u,v=shape[k]
            q,r=coping[k]
            c.cyl((q,r,.613),(u,v,.613),.06,p.alu,10)
            c.cyl((u,v,.613),(u,v-.008,.613),.047,p.sign,10)
            s.light('原心广场 • 花池嵌灯',c.xyz((u,v-.074,.581)),'#ffcf8a',2.7,.108,
                    'SPOT',c.xyz((u+(u-q)*2.71,v+(v-r)*3.83,.174)),1.93)
        for j in (-1,0,1):
            s.tree(c.xyz((x+j*2.86,y,.88)),.58,'bush')
    for i in (-1,0,1):
        x=15.26+i*2.69
        h=17.45 if i==0 else 15.71
        c.cyl((x,1.8,.585),(x,1.8,1.33),.229,p.silver,14,.141)
        c.cyl((x,1.8,1.32),(x,1.8,h),.113,p.silver,14,.061)
        c.cyl((x,1.8,h),(x,1.8,h+.12),.096,p.silver,12,.008)
        if i==0:_redflag(c,p,x,1.8,h-.24,2.80)
        else:
            vs=[(x-u*.20,1.8+.106*sin(u*.86),h-.32-v*1.44-.029*u+.088*sin(u*.85+v)) for v in (0,1) for u in range(11)]
            c.mesh(vs,[(j,j+1,j+12,j+11) for j in range(10)],p.white,True)
    # Separate low planter wrapping the identity sign; caption formed by raised letters.
    c=b.local((-285.5,-26.74,.165),-.21)
    e=_ellipse(0,1.15,11.45,4.37,48)
    c.prism(e,0,.56,p.sill);c.prism(_inner(e,.21,True),.555,.65,p.grass)
    _strip(c,e,.09,.15,p.stepglow,.072,-.05,True)
    c.cyl((.78,2.46,.51),(.78,2.46,1.15),2.15,p.alu,36,3.88)
    c.cyl((.78,2.46,1.15),(.78,2.46,1.24),3.88,p.alu,36)
    c.cyl((.78,2.46,1.23),(.78,2.46,1.27),3.64,p.grass,36)
    c.text('AI原点社区',(0,-1.92,1.75),1.05,p.sign,width=8.41,depth=.105)
    c.text('AI GENESIS COMMUNITY',(0,-1.90,.982),.354,p.sign,width=8.48,depth=.085)
    for i in range(13):
        s.tree(c.xyz((i*1.32-7.7,2.1,.64)),.83,'bush')
    # A bus-sized mobile exhibit and smaller illuminated display cases.
    c=b.local((-275.4,-8.1,.165),-.51)
    c.box((0,0,1.2),(6.15,2.27,2.31),p.white)
    for i in (-1,1):
        for j in (-1,1):c.cyl((i*2,j*.94,.42),(i*2,j*1.17,.42),.41,p.black,16)
        c.box((0,i*1.149,1.64),(5.18,.075,1.05),p.g5)
        for j in range(4):c.box((j*1.37-1.94,i*1.22,1.69),(.065,.07,1.21),p.alu)
        c.box((i*3.12,0,1.54),(.108,2.19,1.48),p.g5)
        c.box((i*3.10,0,.68),(.11,2.19,.097),p.ice)
    c.text('AI 原点社区',(0,-1.18,.733),.32,p.darkblue,width=2.27)
    c.box((0,0,2.383),(5.95,2.24,.118),p.alu)
    c.box((.31,0,2.497),(1.53,1.49,.146),p.linen)
    for i in (-1,1):
        c.box((0,1.201*i,2.16),(5.57,.065,.072),p.led2)
        c.box((0,1.199*i,1.12),(5.52,.071,.091),p.darkblue)
        for j in (-2.04,2.04):
            c.cyl((j,1.165*i,.42),(j,1.198*i,.42),.218,p.alu,12)
            c.cyl((j,1.19*i,.42),(j,1.218*i,.42),.084,p.edge,8)
        c.box((2.28,1.202*i,.809),(.518,.046,.045),p.alu)
    for x,y in [(-272,-16.3),(-319.4,19.5),(-284.1,-4.5)]:
        c=b.local((x,y,.165),-.61)
        c.box((0,0,.16),(1.69,1.2,.31),p.edge)
        c.box((0,0,1.66),(1.41,.7,2.97),p.silver)
        _panel(c,0,-.373,1.67,1.29,2.76,p.darkblue)
        c.text('AI',(0,-.43,2.36),.49,p.milk,width=.85)
        for j in range(7):c.box((0,-.391,1.84-.155*j),(.98-.14*(j%4),.024,.029),p.azure)
    # Outer street planting respects the pedestrian crossing and the service driveway.
    for i in range(5):
        x,y=-340.50-i*.265,18.34+8.03*i
        _plant(s,b,p,x,y,1.97,5.30,.165,.15,trees=1)
    for i in range(7):
        x,y=-256.4+2.62*i,-27.3+.104*i
        b.cyl((x,y,.0),(x,y,.79),.093,p.alu,9)
        b.cyl((x,y,.62),(x,y,.67),.099,p.orange,9)
    b=s.batch('胜算之门  04  /  iridescent elliptical wind towers')
    c=b.local((-318.35,-7.01,.604),-.68)
    # Stacked continuous elliptic LED bands on splayed shrouds.
    for sign in (-1,1):
        x,y=8.85*sign,.15*sign
        for i in range(15):
            t=i/15
            z=5.48*t
            rx=3.94+.95*t;ry=2.35+.86*t
            a=_ellipse(x,y,rx,ry,56,.39)
            d=_ellipse(x,y,rx+.06,ry+.058,56,.39)
            _loft(c,[[(u,v,z) for u,v in a],[(u,v,z+.334) for u,v in d]],p.air,True)
            _strip(c,d,z+.328,z+.366,p.edge,.13,-.015,True)
        top=_ellipse(x,y,4.97,3.29,56,.39)
        c.prism(top,5.44,5.57,p.alu)
        c.prism(_inner(top,.25,True),5.565,5.60,p.dark)
        for j in range(17):
            xx=x+(j-8)*.49
            L=5.13*sqrt(1-((xx-x)/4.34)**2)
            c.box((xx,y+(xx-x)*.18,5.627),(.135,L,.079),p.edge)
    link=_curve((-8.9,-2.98),(-3.72,-4.4),(4.45,-4.25),(9,-2.97),34)
    _strip(c,link,3.63,5.416,p.led2,1.54,0)
    for i in range(5):
        z=3.63+i*.355
        _strip(c,link,z,z+.304,p.air,.15,-.086)
        _strip(c,link,z+.31,z+.366,p.silver,.21,-.143)
        if i in (0,4):_strip(c,link,z+.125,z+.158,p.led3,.039,-.135)
    # Draw each letter tangentially along the actual curved connector.
    trim=s.batch('胜算之门  04B  /  channel letter returns')
    logo='AI GENESIS COMMUNITY'
    for k,ch in enumerate(logo):
        if ch.isspace():continue
        j=6+k
        x,y=link[j];X,Y=link[j+1]
        g=c.local(((x+X)/2,(y+Y)/2,0),atan2(Y-y,X-x))
        width=.089 if ch=='I' else .376
        g.text(ch,(0,-.168,4.493),.291,p.sign2,width=width,depth=.017)
        _letter_return(trim.local(g.origin,g.a),p,ch,width)
    for sign in (-1,1):
        c.cyl((8.85*sign,.15*sign,-.02),(8.85*sign,.15*sign,.035),2.07,p.edge,48)
    # Low sidelight from video wells, luminous soffits, and the storefront strip.
    for j in (-1,1):
        s.light('胜算之门 • 内沿',c.xyz((j*4.04,-.94,1.03)),'#6488ff',117,.93)
        s.light('胜算之门 • 泛光',c.xyz((j*8.83,-3.08,.72)),'#6f8aff',56,.91)
        # Broad spill from the actual underside of the curved LED bridge.
        s.light('胜算之门 • 光带反射',c.xyz((j*2.21,-4.109,3.53)),'#c0cbff',37,2.29,
                'AREA',c.xyz((j*2.46,-7.9,.0)))
    for j,d,w in _walk(b,bow):
        # At the outer parapet project down toward the open central square.
        # Vary throw along the arc so that the ends stop short of the streets.
        if j in (4,11,17,23,29,35,40):
            throw={4:10.4,11:13.9,17:20.4,23:24.4,29:21.7,35:16.5,40:11.5}[j]
            d.box((0,-.353,13.805),(.172,.99,.14),p.alu)
            _wash(s,d,p,0,-.751,13.868,(0,-throw,.27),
                  2530 if throw<14 else 4150 if throw<19 else 5430,1.385,'#fff1e2','原心广场 • 檐上泛光')
        if j%6!=3:continue
        s.light('商业檐口 • 暖光',d.xyz((0,-.409,4.081)),'#ffc785',192,.864,
                kind='SPOT',target=d.xyz((0,.14,.32)),cone=2.16)
        s.light('广场 • 泛光',d.xyz((0,-.79,4.032)),'#ffe1b6',395,.51,
                kind='SPOT',target=d.xyz((0,-5.3,.15)),cone=1.74)
    for i in range(3):
        _plant(s,b,p,-334.26-i*.45,9.66+i*8.07,3.76,6.06,.17,.37)
    for j in range(6):
        _plant(s,b,p,-326.77+j*4.79,-30.37+j*.27,4.32,1.39,.165,.38)
    for x,y in ((-331.19,33.77),(-334.51,42.62),(-337.88,57.4)):
        s.car((x,y,.167),1.58)
    for x,y in ((-259.65,-20.40),(-262.80,-20.81)):
        s.car((x,y,.164),1.59)
    _wall(s,p)


def _wall(s,p):
    """Genesis community pearl wall at the entrance from Chengfu Road."""
    b=s.batch('原力场  05  /  exhibition wall')
    c=b.local((-223.68,-10.45,.14),.049)
    c.box((0,0,2.97),(12.41,1.08,5.69),p.darkblue)
    c.box((0,-.08,2.96),(12.23,1.14,5.53),p.led3)
    c.box((0,0,.19),(12.97,1.44,.37),p.alu)
    for j in (-1,1):
        for k in range(8):
            rad=1.52+.526*k
            for i in range(42):
                x=rad*cos(i*TAU/42)
                z=rad*sin(i*TAU/42)
                if abs(z)>2.27 or abs(x)>5.43 or ((i+k)%2 and k<4): continue
                m=(p.silver,p.led3,p.neon,p.alu,p.ice,p.led2)[(i+k+2)%6]
                c.cyl((x,.63*j,2.97+z),(x,.78*j,2.97+z),.163 if k<=4 else .14,m,9)
        c.cyl((0,.62*j,2.97),(0,.73*j,2.97),1.37,p.darkblue,36)
        d=c.local((0,0,0),0 if j<0 else pi)
        d.text('聚向原点',(0,-.79,3.32),.225,p.ice,width=1.91)
        d.text('共创未来',(0,-.79,2.91),.225,p.ice,width=1.91)
        d.text('GENESIS COMMUNITY',(0,-.79,2.41),.118,p.milk,width=1.81)
    _plant(s,c,p,-3.3,-2.21,6.5,1.80,.035,.29)
    _plant(s,c,p,4.33,-1.65,4.2,1.10,.041,.27)
    _block(s,c,13.4,4.87,y=-1.01)


def _office(e,p,w,dz,seed,cluster=0,world=None):
    """Open-plan daylight zone, workstations and partitions behind the actual glazing."""
    rnd=Random(seed)
    wing=Random(81913+cluster if cluster else seed)
    value=wing.random()+rnd.uniform(-.14,.14)
    genesis=world is not None
    active=value>(.392 if genesis else .26)
    warm=wing.random()>.45
    ceiling=(p.oc if warm else p.oc2) if active else p.linen
    if not active:
        wall,blind=p.interior,p.linen
    elif value<.51:
        wall,blind=p.ow3,p.silver
    elif value<.85:
        wall,blind=(p.ow4 if warm else p.ow5),p.blind
    else:
        wall,blind=(p.ow if warm else p.ow2),p.blind
    if genesis:
        # Offices share a switch group. Individual desk use and light filtering
        # across the corridor are independent of the group's ceiling circuit.
        fit=Random(seed*977+cluster*3)
        spill=not active and (value>.130 or fit.random()>.77)
        task=active and fit.random()<.53
        if spill:
            wall=fit.choice((p.ow3,p.dimwall,p.interior,p.pinewall if warm else p.dimwall))
            ceiling=p.dimwall if value>.215 else p.linen
            blind=fit.choice((p.sill,p.linen,p.ow3))
        if task:
            wall=fit.choice((p.pinewall if warm else p.dimwall,p.ow3,p.linen))
        elif active and fit.random()<.36:
            wall=p.ow4 if warm else p.ow5
    if genesis and active:
        # A perimeter bulkhead and acoustic shadow line set back the luminous ceiling.
        e.box((0,.356,dz-.502),(w+.009,.487,.11),p.opaque)
        e.box((0,.603,dz-.513),(w,.048,.114),p.edge)
    # A door, a bookcase or a side-lit return interrupt the rear wall at different depths.
    back=2.265
    e.box((0,back,dz*.5),(w+.27,.16,dz),wall)
    if genesis:
        # The convector and luminous edge of the acoustic ceiling terminate
        # behind the glass. Keep the external spandrel fully independent.
        e.box((0,1.214,dz-.26),(w+.16,2.352,.38),ceiling)
        e.box((0,1.202,.29),(w+.13,2.396,.49),p.coal)
        e.box((.0,.117,.579),(w*.977,.211,.089),p.edge)
        if active and fit.random()<.31:
            e.box((0,.271,2.591),(w*.936,.053,.064),p.alu)
    else:
        e.box((0,1.07,dz-.26),(w+.16,2.64,.38),ceiling)
        e.box((0,1.09,.29),(w+.13,2.62,.49),p.coal)
    if rnd.random()<.4:e.box((-w/2,1.14,dz*.48),(.12,2.43,dz*.97),wall)
    if active:
        n=rnd.choice((1,1,2))
        for j in range(n):
            y=.60+.86*j+rnd.uniform(0,.36)
            strip=(p.strip1 if warm else p.strip2) if genesis else (p.warm if warm else p.ice)
            x=rnd.uniform(-.11,.11)*w
            span=w*rnd.uniform(.36,.76)
            e.box((x,y,dz-.49),(span,.124,.073),strip)
            if genesis and j==0:
                e.box((x,y,dz-.46),(span+.062,.182,.051),p.alu)
                if task:
                    side=fit.choice((-.154,.104))
                    world.light('原点 • 阅读灯',e.xyz((x,y,dz-.596)),
                                '#ffda9e' if warm else '#e1eae5',fit.choice((7,11,15)),.36,
                                'SPOT',e.xyz((x+w*side,2.13,1.64)),1.93)
        if value>.55 and rnd.random()>.45:
            e.box((rnd.uniform(-.14,.14)*w,back-.111,dz*.693),(w*rnd.uniform(.32,.61),.054,.067),
                  (p.strip1 if warm else p.strip2) if genesis else (p.milk if warm else p.ice))
    if rnd.random()<.42:
        qx=w*rnd.choice((.22,-.26))
        _panel(e,qx,back-.091,1.64,min(.95,w*.33),2.17,p.g3 if seed%3 else p.louvers)
        _panel(e,qx+.14,back-.102,1.94,.17,.57,ceiling)
        if genesis:
            e.box((qx,back-.123,2.741),(min(1.,w*.34),.071,.074),p.alu)
            if spill:
                _panel(e,qx+.14,back-.119,1.94,.146,.539,p.ow if warm else p.ow2)
    elif genesis and (active or spill):
        # Narrow borrowed-light panes break up unoccupied rooms. In open-plan
        # bays, independently framed opaque screens mask part of the rear wall.
        side=fit.choice((-1,1))
        span=fit.uniform(.29,.67)*w
        xx=(w-span)*side*fit.uniform(.12,.41)
        y=back-.111
        if spill:
            lit=fit.choice((p.ow4,p.ow3,p.ow,p.dimwall)) if warm else fit.choice((p.ow5,p.dimwall,p.ow2))
            _panel(e,xx,y,1.829,span,1.893,lit)
            e.box((xx,y-.022,1.626),(span,.057,.119),p.dimwall)
            e.box((xx+side*.142*span,y-.024,1.82),(.052,.059,1.92),p.edge)
        else:
            _panel(e,xx,y,1.829,span,1.893,fit.choice((p.opaque,p.dimwall,p.ow3,p.pinewall)))
            if fit.random()<.64:
                for z in (1.31,1.96,2.57):
                    e.box((xx,y-.116,z),(span,.23,.047),p.sill)
                for k in range(3):
                    e.box((xx+(k-1)*.187*span,y-.179,2.145),(.122,.191,.331),
                          fit.choice((p.linen,p.louvers,p.edge,p.coal)))
        for sign in (-1,1):
            e.box((xx+sign*span*.5,y-.021,1.838),(.044,.063,1.969),p.alu)
            e.box((xx,y-.018,1.832+.947*sign),(span,.058,.042),p.edge)
    mode=rnd.randrange(7)
    if mode==0:
        # Meeting table and stackable chairs in the larger bays.
        e.box((0,1.42,1.27),(w*.61,.78,.086),p.linen)
        for x in (-w*.23,0,w*.23):
            e.box((x,1.64,.88),(.13,.19,.74),p.dark)
            e.box((x,.84,1.01),(.45,.45,.09),p.edge)
            e.box((x,.64,1.24),(.46,.083,.58),p.edge)
    elif mode==1:
        x=rnd.uniform(-.22,.22)*w
        e.box((x,1.62,1.35),(w*.47,.48,1.64),p.beige)
        for k in range(3):e.box((x,1.33,.78+k*.45),(w*.48,.05,.046),p.alu)
        for k in range(5):
            e.box((x+(.11*k-.21)*w,1.31,.98+rnd.uniform(-.04,.02)),(.09,.14,.33),rnd.choice((p.black,p.coal,p.louvers,p.shell)))
    elif mode==2:
        # A deep open bay below a drop-ceiling, with a partition to one side.
        e.box((w*.29,1.48,1.80),(.096,1.61,2.48),p.linen)
        e.box((w*.32,1.14,2.22),(.067,1.2,.12),p.alu)
    else:
        m=2 if w>4 or (w>2.73 and rnd.random()>.65) else 1
        for i in range(m):
            x=w*((i+.5)/m-.5)+rnd.uniform(-.126,.126)*w/m
            c=e.local((x,1.24+rnd.uniform(-.23,.29),0),rnd.choice((-.02,.01,.12,-.24,.32)))
            c.box((0,0,1.22),(1.15,.64,.076),p.linen if seed%3 else p.beige)
            for sign in (-1,1):c.box((.476*sign,0,.87),(.055,.60,.68),p.edge)
            if genesis:
                c.box((.0,.257,1.07),(1.02,.038,.26),p.coal)
                c.box((-.03,.221,1.39),(1.024,.048,.263),p.opaque if active else p.sill)
                if (active or spill) and fit.random()<.33:
                    # Reading lamp with a shaded aperture and desk clamp.
                    c.box((-.481,.131,1.28),(.116,.116,.041),p.edge)
                    c.beam((-.481,.131,1.28),(-.503,.121,1.724),.029,.034,p.alu)
                    c.beam((-.503,.121,1.724),(-.372,.084,1.783),.029,.036,p.alu)
                    c.box((-.368,.082,1.781),(.241,.078,.041),p.alu)
                    c.box((-.368,.082,1.751),(.217,.061,.023),p.difflamp)
                if seed%4==0:
                    c.cyl((.36,-.07,1.26),(.36,-.07,1.402),.064,p.linen,7,.079)
                    for h in range(5):
                        ang=h*TAU/5
                        c.beam((.36,-.07,1.39),(.36+.101*cos(ang),-.07+.106*sin(ang),1.57+.045*sin(h)),.044,.063,p.shops)
                if seed%3==2:
                    for k in range(3):c.box((.245,-.12,1.268+.018*k),(.23,.159,.017),p.linen if k==2 else p.alu,angle=.07*k)
            if rnd.random()>.17:
                a=rnd.choice((1.,-1.))
                c.box((-.23*a,.02,1.48),(.034,.051,.41),p.alu)
                c.box((-.23*a,.0,1.68),(.58,.079,.34),p.black)
                if active and rnd.random()>.61:
                    _panel(c,-.23*a,-.052,1.68,.506,.276,p.oc2)
                elif genesis and spill and fit.random()<.39:
                    _panel(c,-.23*a,-.049,1.68,.508,.276,p.opaque)
                    _panel(c,-.23*a,-.055,1.636,.311,.034,p.ow2)
                c.box((.21*a,-.36,1.29),(.51,.18,.033),p.coal)
            if rnd.random()>.17:
                c.box((.11,.66,1.24),(.48,.12,.63),p.edge)
                c.box((.11,.47,.96),(.45,.43,.10),p.coal)
                c.cyl((.11,.42,.53),(.11,.42,.94),.036,p.silver,6)
    if rnd.random()<.61:
        count=rnd.randint(3,18)
        x=-w/4 if seed%2 else w/4
        for j in range(count):
            e.box((x,.21,dz-.62-j*.14),(w*.49,.106,.066),blind)
        e.box((x,.216,dz-.62-count*.14),(w*.49,.09,.058),p.alu)
    if rnd.random()<.19:
        shade=rnd.uniform(.68,2.11)
        x=0 if w<4 else rnd.choice((-.25,.25))*w
        span=w*.935 if w<4 else w*.47
        _panel(e,x,.095,dz-.50-shade/2,span,shade,p.ow3 if active else p.sill)
        e.box((x,.068,dz-.54-shade),(span,.065,.052),p.alu)
    e.box((0,.09,dz-.48),(w,.095,.11),p.alu)


def _arcade(b,p,w,k,j):
    """Two upper storeys of the curved podium, triple mullions and recessed AI exhibition space."""
    z=4.63+k*4.52
    a=b.local((0,0,z))
    rng=Random(j*43+k*117+133)
    group=Random(j//4+k*347+63)
    value=group.random()
    rear=p.interior if value<.28 else p.ow3 if value<.81 else p.ow5
    ceiling=p.ow2 if value<.56 else p.oc
    if k==0 and 11<=j<=32:
        rear=(p.ow4,p.opaque,p.ow,p.ow3,p.ow5)[((j-11)//3)%5]
        ceiling=p.oc if j<26 else p.oc2
    a.box((0,2.77,2.10),(w+.11,.23,4.27),rear)
    a.box((0,1.43,4.14),(w+.16,3.39,.24),ceiling)
    a.box((0,1.21,.12),(w+.10,3.23,.26),p.slab)
    if value>.46:
        a.box((0,1.37,3.938),(w*.84,.15,.084),p.ice if value>.7 else p.milk)
        a.box((0,1.54,.79),(w*.87,.51,1.11),p.linen)
        a.box((0,1.54,1.36),(w*.92,.66,.08),p.edge)
        if j%3!=0:
            a.box((-.25,1.51,1.58),(.068,.066,.49),p.alu)
            a.box((-.25,1.53,1.87),(.58,.13,.32),p.dark)
            if value>.7:_panel(a,-.25,1.451,1.87,.521,.26,p.oc2)
    if (j+k)%4==1:
        a.box((w*.36,1.62,2.02),(.071,1.98,3.70),p.granite if j%3 else p.louvers)
        a.box((w*.36,.62,2.02),(.094,.056,3.71),p.alu)
    if (j+2*k)%5==1:
        _panel(a,0,2.632,1.90,w*.82,1.89,p.edge)
        _panel(a,0,2.602,1.90,w*.75,1.76,p.opaque if value>.46 else p.coal)
        for t in (-1,1):a.box((t*w*.27,2.464,3.01),(.033,.259,.065),p.silver)
        a.box((0,2.316,3.04),(w*.83,.071,.073),p.strip1 if value>.5 else p.alu)
    if k==0 and j in (14,15,24,25,27,28,32):
        for x in (-w*.254,w*.254):
            a.cyl((x,.866,2.83),(x,.866,4.04),.014,p.edge,6)
            a.cyl((x,.866,2.76),(x,.866,2.91),.118,p.globe,10,.074)
    if rng.random()<.30:
        h=rng.uniform(1.,3.72)
        a.box((-w*.24,.34,4.07-h/2),(w*.41,.036,h),p.ow3 if value>.4 else p.coal)
    # The transoms and slender grouped aluminium fins are particularly noticeable at night.
    for sign in (-1,1):
        x=sign*w*.25
        _panel(a,x,-.037,2.068,w*.5-.061,3.85,p.g7)
        a.box((x,-.088,3.12),(w*.496,.074,.061),p.alu)
    a.box((0,-.078,2.13),(.057,.092,4.19),p.edge)
    a.box((-w/2,-.18,2.12),(.23,.44,4.24),p.alu)
    for dx in (-.105,0,.105):
        a.box((-w/2+dx,-.31,2.13),(.055,.41,4.23),p.tube if dx else p.silver)
    a.box((-w/2,-.332,4.155),(.35,.38,.078),p.alu)
    a.box((-w/2,-.332,4.094),(.19,.24,.055),p.warm if k==1 else p.neon)


def _showroom(c,p,w,j):
    """Street-level exhibition windows: tables, touch displays and an unobstructed lobby."""
    rnd=Random(377+j*11)
    hasdoor=j in (15,18,19,20,21,26,27,28,30,36)
    c=c.local((0,.49,.30))
    # Bronze reveals, staggered entrance lighting and individually framed
    # cases provide depth behind the low-iron glass at pedestrian height.
    wall=(p.oc2,p.ow4,p.ow,p.oc,p.opaque,p.ow,p.oc2,p.ow4,p.oc)[j//5]
    c.box((0,2.25,2.0),(w+.02,.11,4.10),wall)
    c.box((0,2.143,.164),(w,.069,.16),p.trim)
    c.box((0,2.078,3.591),(w,.221,.111),p.louvers if j<26 else p.alu)
    for r in range(3):
        c.box((0,.45+.54*r,3.795),(w,.039,.031),p.edge)
    if hasdoor:
        _panel(c,0,2.164,1.675,w*.78,3.171,p.opaque if j%3 else p.interior)
        for k in (-1,1):
            c.box((k*w*.401,2.079,1.702),(.085,.183,3.145),p.louvers if j<22 else p.edge)
            c.box((k*w*.348,2.064,1.727),(.024,.061,3.019),p.strip1 if j<22 else p.strip2)
        c.box((0,.421,.087),(w*.922,.76,.019),p.coal)
        c.box((0,.025,.099),(w*.94,.059,.025),p.silver)
    elif j%3:
        _panel(c,0,2.173,1.917,w*.739,2.368,p.louvers if j%2 else p.coal)
        _panel(c,0,2.142,1.912,w*.701,2.278,p.ow if j%2 else p.opaque)
        c.box((0,2.096,3.051),(w*.702,.172,.049),p.strip1 if j%2 else p.strip2)
        for k in (-1,1):
            c.box((k*w*.377,1.822,1.894),(.052,.692,2.416),p.alu)
    if j in (6,16,24,29,33,38):
        c.cyl((.19,.593,2.42),(.19,.593,3.834),.017,p.dark,6)
        c.cyl((.19,.593,2.31),(.19,.593,2.50),.119,p.globe,12,.067)
    c.box((0,1.11,.02),(w+.07,2.37,.11),p.slab)
    c.box((0,1.14,3.95),(w+.09,2.47,.24),p.rc)
    c.box((0,1.31,3.81),(w*.84,.12,.065),p.milk if j%5>1 else p.warm)
    if j%5==1:
        c.cyl((-w/2,.83,.03),(-w/2,.83,3.93),.177,p.edge,11)
        c.cyl((-w/2,.83,.23),(-w/2,.83,2.92),.184,p.alu,11)
    if hasdoor:
        c.box((0,-.03,1.49),(w-.06,.049,2.84),p.g4)
        for sign in (-1,1):
            c.box((sign*w*.461,-.099,1.48),(.056,.076,2.87),p.silver)
            c.cyl((sign*.18,-.21,.92),(sign*.18,-.21,1.97),.019,p.silver,7)
        c.box((0,-.113,1.49),(.08,.071,2.89),p.edge)
        c.box((0,-.152,2.724),(.32,.109,.088),p.dark)
        for sign in (-1,1):
            _panel(c,sign*w*.246,-.061,1.316,w*.316,.053,p.linen)
            _panel(c,sign*w*.246,-.064,1.251,w*.316,.019,p.silver)
            c.box((sign*w*.40,-.102,.16),(.198,.114,.122),p.silver)
        c.box((0,-.073,2.91),(w,.099,.117),p.alu)
    elif j in (3,7,10,12,17,22,25,31,34,41):
        c.box((0,1.41,.57),(w*.60,.81,1.04),p.silver)
        c.box((0,1.41,1.12),(w*.69,.88,.064),p.warm)
        c.cyl((0,1.42,1.16),(0,1.42,1.47),.229,p.dark,11)
        c.cyl((0,1.42,1.47),(0,1.42,1.87),.255,p.white,11,.166)
        c.cyl((0,1.42,1.87),(0,1.42,2.13),.162,p.alu,11,.081)
    elif j%5 in (0,1):
        c.box((0,1.13,1.27),(.59,.43,2.28),p.coal)
        c.box((0,1.13,1.85),(.91,.18,1.37),p.edge)
        _panel(c,0,1.02,1.85,.83,1.28,p.led if j%2 else p.neon)
        c.text('AI',(0,1.006,2.04),.26,p.milk,width=.42,depth=.009)
    elif j%4==0:
        c.box((0,.89,.54),(w*.78,.43,.98),p.beige)
        c.box((0,.89,1.01),(w*.93,.53,.083),p.edge)
        for a in range(3):
            c.box(((a-1)*.41,.90,1.22+rnd.random()*.05),(.26,.26,.39),rnd.choice((p.alu,p.white,p.orange,p.gold)))
    else:
        c.box((0,1.63,.69),(w*.82,.51,1.25),p.linen)
        c.box((0,1.63,1.33),(w*.87,.59,.077),p.alu)
        c.box((0,1.63,1.78),(.081,.13,.95),p.edge)
        c.box((0,1.63,1.91),(w*.67,.13,.64),p.dark)
        _panel(c,0,1.551,1.91,w*.62,.58,p.led if j%3 else p.milk)
    if not hasdoor:
        _panel(c,0,.008,1.92,w-.076,3.62,p.g4)
    _panel(c,0,.017,3.45,w-.071,.62,p.g4 if hasdoor else p.g6)
    c.box((0,-.038,3.10),(w-.024,.10,.079),p.alu)
    c.box((-w/2,-.081,2.01),(.091,.123,3.99),p.alu)
    c.box((0,-.05,.26),(w-.015,.089,.073),p.silver)


def _display(e,p,w,h,seed):
    """Glazed retail fittings set in front of the structural return, facing -Y."""
    rng=Random(seed)
    warm=seed%3==0
    light=p.display if warm else p.rc
    back=rng.choice((p.ow,p.oc,p.oc2,p.display))
    e.box((0,-.134,h/2),(w,.234,h),back)
    e.box((0,-.53,.07),(w,1.02,.14),p.beige)
    e.box((0,-.53,h-.08),(w,1.02,.16),light)
    e.box((0,-.49,h*.6),(w*.41,.34,h*.63),p.ow2 if warm else p.ow)
    for j in range(3):
        z=.76+j*.66
        e.box((0,-.52,z),(w*.88,.48,.06),p.linen)
        for i in range(4):
            x=(i-1.5)*w*.209
            e.box((x,-.59,z+.198),(w*.173,.22,rng.uniform(.31,.45)),rng.choice((p.louvers,p.coal,p.alu,p.orange,p.slab,p.milk)))
    _panel(e,0,-.95,h/2,w-.084,h-.226,p.g4)
    e.box((-w/2,-.96,h/2),(.088,.17,h),p.alu)
    e.box((w/2,-.954,h/2),(.072,.159,h),p.alu)
    e.box((0,-.91,h-.033),(w+.054,.53,.152),p.alu)
    e.box((0,-1.02,h-.179),(w*.89,.075,.094),p.warm if warm else p.ice)


def _east_retail(s,b,p):
    """Recess under the east end of the office crescent, continuous around the corner."""
    path=[(-256.41,-15.28),(-244.28,-11.48),(-236.56,-10.90),(-232.26,-7.71),(-232.00,-1.32)]
    b.prism(path+[(-232.39,2.97),(-240.65,3.18),(-252.02,.76)],-.028,4.47,p.coal)
    _strip(b,path,4.29,4.65,p.sill,2.47,-1.19)
    _strip(b,path,4.19,4.28,p.milk,.09,-1.19)
    for j,c,w in _walk(b,path):
        n=max(2,round(w/2.55))
        for k in range(n):
            x=(k+.5-n/2)*w/n
            _display(c.local((x,.0,.17)),p,w/n-.015,3.99,j*81+k*71)
        if j in (0,1,3):
            s.light('东翼橱窗',c.xyz((0,-1.40,3.61)),'#ffdbb0',252,.89)
    # Dark double-height ribbons run over the ground-floor windows.
    arc=[(-256.06,-14.76),(-242.07,-10.89),(-235.69,-10.62),(-232.49,-7.54),(-232.14,-1.31)]
    b.prism(_inner(arc,1.16)+[(-233.59,1.54),(-245.04,2.13),(-251.01,-1.72)],4.43,13.52,p.g3)
    for k,c,w in _walk(b,arc):
        n=max(2,round(w/1.42))
        for j in (0,1):
            for i in range(n):
                x=(i+.5-n/2)*w/n
                _reveal(c.local((x,0,4.713+j*4.46)),p,w/n,4.09,2457+i*738+k*27+j*1347,7123+i//3+k*457+j*219,True,.94)
                _panel(c,x,-.043,6.78+j*4.46,w/n-.094,4.11,p.g7)
                c.box((x-w/(2*n),-.17,6.78+j*4.46),(.133,.41,4.32),p.tube)
            c.box((0,.55,8.93+4.46*j),(w+.07,1.77,.29),p.silver)
    _strip(b,arc,13.44,13.81,p.slab,1.03,-.68)
    _strip(b,arc,13.36,13.43,p.milk,.074,-.63)


def _occupancies(seed,count):
    """Stable grouped office schedules, distinct by building, floor and wing."""
    rng=Random(str(seed))
    occupied=rng.choice((.07,.15,.18,.23,.27,.39,.45))
    panes=[]
    while len(panes)<count:
        lit=rng.random()<occupied
        bay=rng.uniform(.713,.947) if lit else rng.uniform(.12,.595)
        for k in range(rng.choice((1,1,1,2,2,3))):
            panes.append(bay+rng.uniform(-.041,.041))
    return panes


def _tower_fitout(s,p,pos,az,tower):
    """Lit perimeter rooms vary between four independently occupied towers."""
    b=s.batch('启迪 '+tower+' 座  /  tenant floors and window shades').local(pos,az)
    # The structural grids are linked meshes. Individual office bays remain local
    # to the tower, ensuring distinct night elevations even on the opposite sides.
    rng=Random('ts-tenant-lights '+tower)
    for i,c,length in _walk(b,_rect(34.8,36.4),True):
        span=length/4
        for f in range(3,22):
            z=8.825+4.06*f
            occupancy=rng.choice((.02,.08,.14,.18,.25,.28,.39,.51))
            for k in range(4):
                if rng.random()>=occupancy:continue
                warm=rng.random()>.43
                bright=rng.random()
                wall=p.ow3 if bright<.23 else (p.ow4 if warm else p.ow5) if bright<.74 else (p.ow if warm else p.ow2)
                a=c.local(((k-1.5)*span,0,z))
                # All extents are tucked inside the solid frame and in front of the inner wall.
                _panel(a,0,1.66,2.035,span-.14,3.98,wall)
                a.face([(-span/2,1.91,3.93),(span/2,1.91,3.93),(span/2,.01,3.93),(-span/2,.01,3.93)],p.oc if warm else p.oc2)
                for q in (-1,1):
                    x=q*(span/2-.16)
                    a.face([(x,.10,.01),(x,1.78,.01),(x,1.78,4.0),(x,.10,4.0)],p.interior)
                y=rng.uniform(.83,1.31)
                x=rng.uniform(-1.28,1.28)
                if bright>.23:
                    a.box((x,y,3.81),(rng.uniform(2.84,5.92),.167,.097),p.milk if warm else p.ice)
                # Recessed doors, a half-height partition and suspended shades.
                if rng.random()>.32:
                    _panel(a,rng.choice((-2.65,-1.69,1.63,2.13)),1.63,1.23,rng.uniform(1.09,2.22),2.32,p.g3)
                for l in range(2):
                    x=(l-.5)*span*.46
                    if rng.random()>.35:
                        _panel(a,x,1.31,1.13,span*.35,rng.uniform(.36,1.15),p.sill)
                        _panel(a,x+.62,1.06,1.67,.67,.40,p.ink)
                    if rng.random()>.62:
                        h=rng.uniform(.76,3.68)
                        _panel(a,x,.14,3.97-h/2,span*.41,h,p.blind if bright>.59 else p.sill)
                        _panel(a,x,.11,3.96-h,span*.41,.089,p.alu)


def _tower(s,p,side):
    """A square 25-level curtain wall, with a triple-height glazed corner and membrane roof."""
    key='THU • office '+str(side)
    b=s.batch('启迪  /  双层玻璃幕墙与膜构屋冠  '+str(side),proto=key)
    w,d=34.8,36.4
    podium=8.825
    pitch=4.06
    levels=22
    crown=podium+pitch*levels
    b.box((0,0,(crown+.14)*.5),(w-4.76,d-4.76,crown+.26),p.dark)
    b.box((0,0,103.35),(w-.36,d-.36,9.38),p.g3)
    for i,c,l in _walk(b,_rect(w,d),True):
        step=l/4
        ext=(side==1 and i in (0,3)) or (side==-1 and i in (1,2))
        special=3 if ext else 0
        # Recessed base, through offices and retail on both grades.
        c.box((0,1.47,4.45),(l,1.53,8.87),p.edge)
        for k in range(4):
            x=(k-1.5)*step
            c.box((x-step*.5,.18,4.41),(.57,.98,8.82),p.ash2)
            for j in (-1,1):
                _panel(c,x+j*step*.244,.164,2.22,step*.46,3.94,p.g5)
                _panel(c,x+j*step*.244,.19,6.38,step*.46,3.85,p.g2)
            c.box((x,.17,4.17),(step,.72,.28),p.ash)
        for k in range(5):
            x=(k-2)*step
            c.box((x,.048,(108+podium)/2),(.45,.48,108-podium),p.edge)
            c.box((x,-.193,(108+podium)/2),(.29,.024,108-podium),p.alu)
        for f in range(levels):
            z=podium+pitch*f
            use_rooms= f<=2
            if use_rooms:
                c.box((0,1.12,z+.07),(l,2.91,.28),p.sill)
            else:
                c.box((0,2.15,z+pitch*.5),(l-.38,.35,pitch+.006),p.g3)
                c.box((0,1.02,z+.052),(l-.35,2.25,.134),p.edge)
            for k in range(4):
                x=(k-1.5)*step
                # Bright slab edge at each office line, with independent lower spandrel.
                if k!=special:
                    c.box((x,-.10,z+.16),(step,.31,.22),p.edge)
                    c.box((x,-.27,z+.16),(step,.041,.098),p.alu)
                    _panel(c,x,-.03,z+.54,step-.32,.58,p.g3)
                    if (i%2==1 and f%2==0) or (i==2 and f<12):
                        for zc in (.27,.69,1.15):
                            c.box((x,-.27,z+zc),(step-.06,.54,.054),p.alu)
                elif f%3==1:
                    c.box((x,-.52,z+.08),(step+.60,2.35,.31),p.edge)
                    c.box((x,-1.72,z+.15),(step+.78,.21,.085),p.alu)
                    for j in range(3):c.box((x,-1.53,z+.49+j*.29),(step,.042,.044),p.silver)
                    for j in (-1,0,1):c.box((x+step*.46*j,-1.55,z+.62),(.051,.051,1.05),p.alu)
                n=5
                if use_rooms:
                    _office(c.local((x,0,z),0),p,step,pitch,11937*(side+2)+i*12+77*k+f)
                for j in range(n):
                    xc=x+(j-(n-1)*.5)*step/n
                    height=pitch-(.82 if k!=special else .17)
                    mat=p.g4 if use_rooms else (p.g7 if k!=special else p.g6)
                    _panel(c,xc,-.026,z+pitch-height*.5-.036,step/n-.06,height,mat)
                for j in range(1,n):
                    _panel(c,x+(j/n-.5)*step,-.043,z+pitch*.5,.072,pitch,p.edge)
                if k!=special:
                    c.box((x,-.053,z+2.61),(step,.099,.061),p.edge)
                    if f%3!=1:
                        _panel(c,x,-.073,z+2.98,step*.49,.17,p.silver)
            if f%3==1:
                c.box((0,-.09,z+.058),(l+.39,.59,.31),p.edge)
        for j in range(9):
            z=crown+.43+j*1.03
            c.box((0,-.115,z),(l,.52,.212),p.edge)
            if j>1:c.box((0,-.39,z),(l,.116,.105),p.alu)
        c.box((0,-.12,107.96),(l+1.22,1.08,.42),p.edge)
        c.box((0,-.67,108.12),(l+1.32,.092,.10),p.alu)
        for j in range(3):
            # Four roof ridges read as inward-draining sail structures from overhead.
            x=(j-1)*l*.268
            y=1.008
            w0=l*.248
            for k in (-1,1):
                c.beam((x+k*w0/2,y,107.99),(x,7.62,109.77),.102,.13,p.silver)
            v=[(x-w0/2,y,107.99),(x+w0/2,y,107.99),(x+w0/2,7.26,108.13),(x-w0/2,7.26,108.13),(x,7.62,109.77)]
            c.mesh(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],p.fabric)
    b.box((0,0,108.04),(w*.46,d*.47,.34),p.roof)
    for ix in (-4.5,0,4.5):
        for iy in (-4.2,.4,4.6):
            _roof_unit(b,p,ix,iy,108.21,3.54,2.28,1.14)
    # Continuous corner columns with real rebates behind the corner glazing.
    for x in (-1,1):
        for y in (-1,1):
            b.box((x*(w/2-.84),y*(d/2-.82),54),(.76,.76,108),p.edge)
            b.box((x*(w/2-.15),y*(d/2-.14),54),(.46,.50,108),p.alu)
    return key


def _steel_rib(b,p,run_x,run_y,rise):
    """Continuous tapered arch. The wide lower flange meets the column collar."""
    length=hypot(run_x,run_y)
    ux,uy=run_x/length,run_y/length
    vertices=[]; faces=[]; materials=[]
    n=28
    for j in range(n+1):
        t=j/n
        sn,cs=sin(.5*pi*t),cos(.5*pi*t)
        x,y,z=run_x*(1-cs),run_y*(1-cs),5.76+rise*sn
        # Rotate the cross section with the arch tangent at every station.
        speed=hypot(length*sn,rise*cs)
        nx,ny,nz=-ux*rise*cs/speed,-uy*rise*cs/speed,length*sn/speed
        web=.112-.042*t
        lip=.162-.056*t
        drop=.142+.181*(1-t)**4-.043*t
        seat=.099-.013*t
        profile=((-lip,-drop),(lip,-drop),(lip,.046-drop),(web,.046-drop),
                 (web,seat),(-web,seat),(-web,.046-drop),(-lip,.046-drop))
        vertices.extend((x-uy*d+nx*v,y+ux*d+ny*v,z+nz*v) for d,v in profile)
        if j==n:continue
        for k in range(8):
            a=8*j+k;d=8*j+(k+1)%8
            faces.append((a,d,d+8,a+8))
            materials.append(p.white if k in (0,3,5) else p.alu if k in (2,6) else p.tube)
    faces.extend((tuple(reversed(range(8))),tuple(range(n*8,n*8+8))))
    materials.extend((p.tube,p.tube))
    b.mesh(vertices,faces,materials)


def _steelshade(s,p):
    """Ruled aluminium canopy. Each scallop is a ribbed three-dimensional steel flower."""
    key='THU • 钢树'
    c=s.batch('钢树  /  fabricated steel ribs and ruled sunshades',proto=key)
    c.cyl((0,0,0),(0,0,.28),.47,p.silver,14,.42)
    c.cyl((0,0,.22),(0,0,5.87),.26,p.tube,12,.34)
    for i in range(4):
        d=c.local((0,0,0),i*pi/2)
        d.box((0,-.244,3.24),(.31,.109,6.26),p.white)
        d.box((0,-.314,2.47),(.22,.08,4.63),p.tube)
        d.box((0,-.331,5.18),(.212,.068,.72),p.alu)
        d.box((0,-.348,4.772),(.254,.082,.073),p.edge)
        for sign in (-1,1):
            d.cyl((sign*.083,-.361,4.873),(sign*.083,-.403,4.873),.028,p.silver,6)
    for height,rad in ((.32,.434),(5.59,.384),(5.75,.411)):
        c.cyl((0,0,height),(0,0,height+.076),rad,p.alu,16)
    # Tree crowns are twisted shells. Their real louvres reveal daylight and sky.
    for k in range(4):
        a=k*pi/2
        b=c.local((0,0,0),a)
        L,R=(6.872,7.30) if k%2==0 else (7.30,6.872)
        def arm(t,sign):
            return (L*(1-cos(.5*t*pi))*sign,R*(1-cos(.5*t*pi)),5.76+7.67*sin(.5*t*pi))
        def trunk(t):return (0,R*(1-cos(.5*t*pi)),5.76+6.57*sin(.5*t*pi))
        # Each diagonal belongs to two fields, so build its web only once.
        _steel_rib(b,p,L,R,7.67)
        _steel_rib(b,p,0,R,6.57)
        for sgn in (-1,1):
            b.beam((0,R,12.33),(sgn*L,R,13.43),.179,.197,p.tube)
            # Tangential blades close each triangular field. Their endpoints
            # are on the two load-bearing ribs, with one secondary bracing rail.
            for j in range(2,39):
                t=j/39
                b.beam(arm(t,sgn),trunk(t*.902+.098),.061,.082,p.white)
            last=None
            for j in range(2,21):
                t=j/20
                x,y,z=arm(t,sgn)
                _,u,v=trunk(t*.902+.098)
                here=(x*.52,y*.52+u*.48,z*.52+v*.48-.067)
                if last is not None:b.beam(last,here,.106,.106,p.alu)
                last=here
    return key


def _tus(s,p):
    """Street, undercroft and elevated landscape levels are stitched by the two actual stair flights."""
    keys={side:_tower(s,p,side) for side in (-1,1)}
    base=(-537.67,37.7,0)
    az=.02665
    for i in (84729855,207890265,207890263,207890269):s.skip(i)
    b=s.batch('启迪科技大厦  11  /  双层基座与沿街商业').local(base,az)
    _block(s,b,112,131,pad=1.31,y=-11.6)
    for key,side,rowsgn in [('A',-1,1),('B',1,1),('C',-1,-1),('D',1,-1)]:
        x=side*35.88;y=rowsgn*33.99
        pos=b.xyz((x,y,0))
        s.instance(keys[side],pos,az,name='科技大厦 '+key+' 座  /  25 levels')
        _tower_fitout(s,p,pos,az,key)
        d=b.local((x,y,0),0 if rowsgn<0 else pi)
        face=d.local((0,-18.20,0),0)
        if key in ('A','C'):
            face.text('TusPark',(-side*3.70,-.63,104.53),2.82,p.milk,width=16.4,depth=.26)
            face.text('清华科技园',(-side*3.70,-.63,101.52),1.41,p.milk,width=10.5,depth=.23)
            c=face.local((side*12.17,-.71,103.36),0)
            for h,k,mat in ((0,1,p.ruby),(1,-1,p.gold)):
                c.beam((-2.02*k,0,-1.51),(.16*k,0,1.89),1.01,.88,mat)
            c.text('启迪控股',(0,-.36,-2.26),.80,p.milk,width=6.23)
        if key=='D':
            face.text('阳光保险',(-2.19,-.63,104.11),2.50,p.milk,width=14.93,depth=.27)
            face.cyl((-12.02,-.49,104.1),(-12.02,-.79,104.1),1.79,p.gold,26)
            face.cyl((-12.02,-.806,104.3),(-12.02,-.83,104.3),1.05,p.milk,26)
        if key=='B':face.text('启迪科技大厦',(0,-.67,104),2.05,p.milk,width=17.34,depth=.23)
        east=d.local((17.40,-.52,0),pi/2)
        if key=='D':
            east.text('启迪科技大厦',(0,-.69,104.33),2.19,p.ruby,width=21.2,depth=.26)
        # Basement retail and raised entrance signs. Doors are bays inset into a canopy.
        for hh,cw in ((.17,4.00),(8.86,3.92)):
            for k in (-1,1):
                face.box((k*8.65,-.65,hh+cw+.19),(16.30,1.56,.22),p.alu)
                face.box((k*8.65,-.72,hh+cw+.06),(15.46,.075,.075),p.warm)
                _lobby(face.local((k*8.63,-.53,hh)),p,4.01,cw,0,True)
                face.box((k*8.63,-.39,hh+cw*.52),(4.59,.33,.066),p.alu)
        if key in ('C','D'):
            for sign,txt in enumerate(('小龙坎','林溪茶舍') if key=='C' else ('全聚德','MANNER COFFEE')):
                x=(2*sign-1)*8.60
                face.box((x,-.51,5.29),(12.65,.66,1.52),p.coal)
                face.text(txt,(x,-.89,5.25),1.05 if sign==0 else .76,p.ruby if sign==0 else p.milk,width=5.31 if sign==0 else 8.63,depth=.075)
            face.text(key,(14.51,-.65,11.36),1.86,p.milk,width=1.45)
        # L-shaped columns carry the skylobby over the shop cornice.
        for xx in (-17.48,-8.71,0,8.71,17.48):
            face.box((xx,-.40,4.4),(.42,1.13,8.8),p.ash)
    # On the actual elevated podium, road passages at grade remain unobstructed.
    z=8.82
    b.box((0,0,z-.56),(109.31,107.3,1.12),p.sill)
    b.box((0,0,z+.028),(109.26,107.18,.056),p.walk)
    for j in (-1,1):
        for x in (-54.32,54.32):
            _guard(b,p,(x,j*1.27),(x,j*53.42),z+.06)
        x=13.74*j
        for y in (-49,-37,-24,-11,11,24,36,48):
            b.box((x,y,3.9),(.74,.72,7.8),p.sill)
            b.box((x,y,7.41),(1.03,1.09,.70),p.sill)
            b.box((x,y,7.61),(5.98,.119,.098),p.warm)
        b.box((0,j*53.67,8.60),(109.66,.16,.118),p.alu)
    for x in (-10.88,10.88):
        for i in range(4):
            _plant(s,b,p,x,-41.1+i*27.6,3.03,9.3,z+.06,.41,trees=1)
    for ik in range(8):
        y=ik*13.22-46.27
        b.box((0,y,z+.062),(21.18,.22,.013),p.sill)
    # Downstands support 12 steel trees aligned with the north and south approaches.
    steel=_steelshade(s,p)
    for i in range(6):
        y=(i-2.5)*14.6
        for j in (-1,1):
            s.instance(steel,b.xyz((j*6.872,y,z+.059)),az,name='钢树 '+str(i*2+1+(1 if j>0 else 0)))
            s.light('钢树 • 上洗',b.xyz((j*6.24,y,z+.244)),'#ffe5c3',256,.21,
                    kind='SPOT',target=b.xyz((j*6.82,y,z+7.37)),cone=1.72)
            b.cyl((j*6.24,y,z+.036),(j*6.24,y,z+.127),.146,p.warm,12)
            # Concealed downlight at the junction of the four branching ribs.
            b.box((j*6.482,y,z+5.502),(.218,.334,.111),p.alu)
            b.box((j*6.471,y,z+5.438),(.175,.283,.029),p.sign)
            # Two individually aimed light heads on the inner bracket skim
            # the white underside of the blades and the junction of the ribs.
            for sign in (-1,1):
                b.box((j*6.509,y+sign*.235,z+5.543),(.189,.232,.13),p.alu)
                b.box((j*6.486,y+sign*.235,z+5.623),(.142,.183,.034),p.milk)
                s.light('钢树 • 冠缘反射',b.xyz((j*6.354,y+sign*.24,z+5.75)),'#ffdeb2',148,.261,
                        'SPOT',b.xyz((j*4.472,y+sign*3.71,z+10.53)),1.406)
            s.light('钢树 • 通道照明',b.xyz((j*6.41,y,z+5.31)),'#ffe1b8',252,.314,
                    'SPOT',b.xyz((j*3.74,y,z+.043)),1.88)
    # Side walks above the service lane. A double height cut is maintained through the base.
    for side in (-1,1):
        for j in range(3):
            x=side*(22+j*12.6)
            b.box((x,1.4,7.63),(7.68,.20,.114),p.warm)
        for yy in range(-3,4):
            b.box((side*16.3,yy*16,7.58),(.21,5.38,.18),p.milk)
    _stairs(s,p,base,az)
    _dome(s,p,base,az)


def _stairs(s,p,base,az):
    c=s.batch('成府路台阶  12  /  water stair & TusPark sign').local(base,az)
    y=-74.93
    z=.163
    dz=8.884-z
    run=21.47
    n=54
    c.box((0,y+7.77,.062),(109.97,27.01,.20),p.pave)
    for i in (-1,1):
        x=i*10.71
        for j in range(n):
            h=(j+1)*dz/n
            t=y+(j+.50)*run/n
            c.box((x,t,z+h/2),(13.20,run/n+.006,h),p.ash2)
            c.box((x,t-run/n/2,z+h-.031),(13.26,.064,.044),p.ash)
        for dx in (-6.32,-1.73,2.65,6.34):
            a=x+dx
            c.cyl((a,y,z+.98),(a,y+run,z+dz+.98),.043,p.silver,8)
            for f in range(14):
                q=f/13
                c.cyl((a,y+run*q,z+dz*q-.052),(a,y+run*q,z+dz*q+1.02),.042,p.silver,7)
        xx=i*29.34
        _plant(s,c,p,xx,y+10.42,18.1,4.4,.164,.52,2)
        _plant(s,c,p,xx+i*16.2,y+10.42,10.6,4.4,.163,.52,1)
        _plant(s,c,p,xx,y+.79,18.16,3.72,.165,.35,2)
    for j in range(9):
        h=dz*(j+1)/9
        x=0
        t=y+(j+.50)*run/9
        c.box((x,t,z+h/2),(8.09,run/9+.019,h),p.coal)
        c.box((x,t-.03,z+h),(8.04,run/9+.063,.082),p.water)
        c.box((x,t-.08-run/18,z+h*.98),(7.9,.063,.094),p.azure)
    c.box((0,y+run-.88,9.18),(13.61,1.61,.70),p.darkblue)
    c.box((0,y+run-1.76,9.40),(13.64,.067,.069),p.azure)
    c.text('TusPark',(0,y+run-1.57,10.82),2.36,p.milk,width=13.24,depth=.28)
    for j in (-1,1):
        _guard(c,p,(j*17.5,-53.63),(j*54.51,-53.63),8.90)
        for i in range(3):
            s.tree(c.xyz((j*(21.2+i*12.7),y+5.4,z)),7.78+1.22*i)
    for x in (-34.5,-31.4,-28.3,21.75,25.05,28.35):
        s.car(c.xyz((x,-58.63,.163)),pi/2+az)


def _dome(s,p,base,az):
    """Garden opening, ring seating and diagonal barrel shell behind the towers."""
    s.skip(207410357)
    b=s.batch('阳光厅  13  /  sunken court and glass vault').local(base,az)
    _block(s,b,122.5,121,pad=.35,x=0,y=142.3)
    # North landing, arcade spans over the public service road immediately below.
    z=8.875
    b.box((0,61.91,z-.64),(27.12,16.56,1.28),p.sill)
    for i in (-1,1):
        _guard(b,p,(i*13.52,53.65),(i*13.52,70.16),z)
    for i in (-1,1):
        # Steps, inclined handrails and the two planted ends of the north podium.
        for j in range(52):
            a=84.49+j*.333
            h=8.87-j*.169
            b.box((i*30.21,a,h*.5),(16.1,.336,h),p.sill)
        for x in (22.24,26.27,30.23,34.18,38.25):
            b.cyl((i*x,84.37,9.87),(i*x,101.71,1.13),.046,p.silver,7)
            for j in range(13):
                a=84.37+j*1.441
                h=8.87-j*.725
                b.cyl((i*x,a,h-.092),(i*x,a,h+1.01),.042,p.silver,7)
        _guard(b,p,(i*13.52,70.20),(i*57.18,70.20),z)
        _guard(b,p,(i*57.18,70.20),(i*57.18,84.41),z)
        _guard(b,p,(i*38.45,84.41),(i*57.18,84.41),z)
        _plant(s,b,p,i*47.21,81.53,16.67,3.21,z,.41,3)
        f=b.local((i*47.35,84.49,0),pi)
        for k in range(5):
            x=(k-2)*3.55
            _panel(f,x,-.042,4.33,3.31,7.26,p.g5)
            f.box((x-1.77,-.21,4.29),(.23,.54,8.56),p.alu)
            f.box((x,-.17,4.33),(3.57,.38,.17),p.alu)
        f.box((0,-.59,8.44),(18.37,1.53,.42),p.alu)
    b.box((0,77.35,4.418),(115,14.24,8.902),p.sill)
    for j in range(8):
        h=8.86-(j+1)*1.061
        b.box((0,84.4+j*1.39,h/2),(40.,2.03,h),p.grass if j%2 else p.ash2)
    # Raised ring terraces leave the lower datum intact, with no texture-only cover.
    a=b.local((-.64,116.1,0),.48)
    a.prism(_ellipse(0,0,34.4,37.3,55),-.065,.184,p.pave)
    for j in range(6):
        rx,ry=17.5+2.25*j,20.3+2.62*j
        h=.225+1.02*(j+1)
        for start,end in [(.08,2.48),(2.72,4.18),(4.65,6.16)]:
            path=_ellipse(0,0,rx,ry,18,0,start,end)
            _strip(a,path,.19,h,p.ash2,2.42,-1.18)
            _strip(a,path,h,h+.162,p.sill,2.55,-1.24)
            _strip(a,path,h+.163,h+.20,p.turf,1.38,-.79)
    # Dome ribs are parabolic sections, not alpha cards.
    def pt(x,t):
        z=12.7*sqrt(max(0.,1-(x/15.4)**2))
        a=pi*t
        return x,-sin(a-pi*.5)*10.6,1.15+sin(a)*z
    n,m=14,16
    vv=[pt(-14.85+29.7*i/n,j/m) for i in range(n+1) for j in range(m+1)]
    faces=[]
    for i in range(n+1):
        for j in range(m+1):
            k=i*(m+1)+j
            if i<n and j<m:faces.append((k,k+1,k+m+2,k+m+1))
            if i<n:a.beam(vv[k],vv[k+m+1],.131,.127,p.alu)
            if j<m:a.beam(vv[k],vv[k+1],.16,.142,p.silver)
    a.mesh(vv,faces,p.g6)
    for sign in (-1,1):
        for k in range(8):
            x=sign*14.85
            t=(k+.5)*pi/8
            y=10.6*cos(t)
            h=12.7*sqrt(1-(14.85/15.4)**2)*sin(t)+1.08
            a.box((x,y,h*.5),(.108,.12,h),p.silver)
        a.box((x,0,1.32),(.16,19.75,2.30),p.g5)
        a.box((0,sign*10.6,.659),(29.85,.37,1.09),p.alu)
    for i in range(4):
        a.box((-10.1+i*6.25,0,.81),(2.46,1.67,1.29),p.linen)
        a.box((-10.1+i*6.25,0,1.57),(2.56,1.83,.16),p.warm)
    for side in (-1,1):
        for i in range(6):
            x=side*(42.1+3.10*(i%2)); y=95.71+i*16.4
            _plant(s,b,p,x,y,4.87,8.21,.15,.36,1)
    b.box((0,181.56,.02),(112.5,32.72,.265),p.grass)
    b.box((0,182.63,.165),(8.7,35.45,.058),p.pave)
    for i in range(7):
        for j in (-1,1):
            s.tree(b.xyz((j*11.25,165.77+i*5.41,.157)),4.32+.46*(i%3))


def _gate_ink(b,p):
    """Hand-drawn outlines, each fitted to its own extent on the granite.

    Pen pressure and the split tips are carried by the contours themselves.
    Dimensions and offsets are in metres relative to the front of the wall.
    """
    import shapely
    from shapely.geometry import Polygon

    def letter(cx,cz,w,h,spread,*strokes):
        # The outlines share a local drawing grid with the downstroke along +v.
        # Close stray pinholes at the crossings without rounding off the nibs.
        ink=shapely.union_all([Polygon([(x,-v) for x,v in path]) for path in strokes])
        ink=ink.buffer(1.8+spread,quad_segs=3).buffer(-3.6,quad_segs=3).buffer(1.8,quad_segs=3)
        x0,v0,x1,v1=ink.bounds
        def place(x,y,v):
            return cx+w*((x-x0)/(x1-x0)-.5), y, cz+h*((v-v0)/(v1-v0)-.5)
        for part in shapely.get_parts(ink.simplify(.84,preserve_topology=True)):
            if part.area<49:continue
            shape=Polygon(part.exterior,[r for r in part.interiors if Polygon(r).area>64])
            _raised_contour(b,shape,p.inscription,(-.018,.006),place)

    # 清. A long, low return on the left. The two strokes below 青 remain open.
    letter(-2.092,.743,.472,.701,.25,
        [(65,95),(81,106),(94,128),(83,188),(68,251),(65,294),(72,337),
         (69,384),(61,461),(63,487),(75,503),(95,500),(126,415),(138,358),
         (142,319),(137,256),(142,240),(160,227),(252,177),(323,133),
         (384,89),(391,53),(402,48),(415,62),(414,89),(405,106),(322,162),
         (265,191),(162,247),(150,260),(152,329),(149,370),(141,417),
         (110,515),(94,559),(78,579),(63,585),(43,557),(39,533),
         (47,467),(51,402),(43,356),(44,305),(63,202),(69,142)],
        [(268,270),(268,199),(275,168),(295,86),(315,40),(332,29),
         (324,69),(317,105),(321,131),(309,178),(321,192),(335,184),
         (339,206),(312,225),(289,249),(279,265)],
        [(240,306),(257,290),(302,264),(333,235),(349,238),(349,261),
         (319,278),(260,314),(245,315)],
        [(214,398),(236,372),(278,337),(317,308),(334,311),(335,326),
         (326,364),(324,511),(319,539),(307,548),(288,522),(306,508),
         (311,355),(307,338),(272,364),(266,381),(268,407),(276,448),
         (251,485),(242,532),(226,563),(211,568),(211,552),(227,490),
         (233,421)])
    # 華. Narrow upper left hook, broad central downstroke, two angular turns.
    letter(-.695,.737,.423,.714,1.20,
        [(55,247),(78,225),(143,187),(219,152),(260,142),(322,106),
         (373,77),(382,88),(375,103),(323,126),(258,155),(169,195),
         (99,234),(63,250)],
        [(145,107),(155,111),(165,132),(166,188),(158,213),(148,220),
         (141,204),(146,170)],
        [(174,242),(235,160),(283,100),(321,44),(339,34),(350,41),
         (344,55),(292,104),(236,176),(216,215),(204,239),(220,249),
         (239,262),(220,281),(213,311),(211,362),(214,435),(217,578),
         (207,590),(191,588),(190,555),(191,393),(185,350),(192,307),
         (185,264)],
        [(195,236),(269,199),(288,191),(307,195),(330,215),(326,230),
         (309,243),(259,298),(213,334),(197,335),(237,294),(267,252),
         (280,223),(270,217),(205,248)],
        [(43,382),(100,347),(113,317),(135,323),(184,275),(228,257),
         (210,281),(151,342),(114,352),(65,386),(44,389)],
        [(54,471),(135,417),(214,367),(297,307),(310,312),(308,326),
         (253,371),(168,421),(86,481),(63,486)],
        [(150,504),(156,485),(198,474),(242,446),(267,420),(258,403),
         (198,367),(175,350),(219,356),(268,380),(306,403),(316,422),
         (281,438),(208,485)])
    # 大 is smaller than its neighbours and deliberately retains the open eye.
    letter(.699,.73,.286,.401,2.32,
        [(32,527),(85,490),(118,441),(145,372),(164,279),(172,201),
         (184,94),(167,48),(191,59),(236,101),(268,145),(275,191),
         (239,200),(238,247),(261,239),(275,230),(278,184),(319,213),
         (333,240),(320,261),(233,312),(211,334),(180,407),(140,470),
         (84,523),(57,534)],
        [(54,334),(131,312),(183,277),(253,242),(294,238),(266,285),
         (212,317),(141,359),(73,378)],
        [(275,412),(317,427),(355,450),(379,487),(371,502),(326,513),
         (311,460)])
    # 學. Distinct loops above the sweep and a thin, curved hook at the foot.
    letter(2.088,.767,.454,.792,1.72,
        [(47,222),(84,251),(115,295),(130,327),(112,374),(91,403),
         (73,414),(56,393),(45,342),(69,362),(94,361),(107,339),
         (100,305),(58,255)],
        [(110,217),(153,211),(197,201),(218,202),(230,214),(211,242),
         (185,290),(159,317),(132,325),(106,319),(120,337),(145,343),
         (158,364),(182,326),(214,325),(224,303),(232,263),(253,236),
         (261,214),(239,193),(214,180),(170,188),(118,202)],
        [(140,272),(175,220),(203,188),(230,143),(256,96),(272,52),
         (271,11),(292,20),(310,51),(297,82),(268,127),(229,167),
         (211,211),(178,258)],
        [(223,228),(291,207),(349,186),(377,183),(402,203),(390,234),
         (350,280),(317,315),(283,343),(256,352),(281,316),(265,287),
         (298,295),(322,282),(358,238),(368,207),(352,207),(261,237),
         (227,271)],
        [(105,467),(122,441),(173,412),(218,379),(272,339),(309,319),
         (295,342),(240,378),(198,410),(229,416),(256,390),(284,423),
         (273,442),(240,461),(229,481),(236,527),(250,615),(246,656),
         (235,675),(182,664),(164,646),(211,650),(230,645),(225,590),
         (212,499),(215,474),(225,443),(210,434),(139,456)],
        [(16,596),(33,575),(73,568),(148,525),(210,494),(244,484),
         (268,496),(257,519),(233,551),(186,575),(216,545),(240,513),
         (211,508),(166,536),(110,577),(41,611),(19,607)])


def _raised_contour(b,shape,material,depths,xyz=None):
    """Extrude a closed XZ polygon with counters, keeping the front face toward -Y."""
    import shapely
    import numpy as np
    import mapbox_earcut as ear
    shape=shapely.geometry.polygon.orient(shape,sign=1)
    v=[];ends=[];loops=[]
    for ring in [shape.exterior,*shape.interiors]:
        n=len(v);v.extend(list(ring.coords)[:-1]);m=len(v);ends.append(m)
        loops.extend([(i,i+1 if i+1<m else n) for i in range(n,m)])
    tri=ear.triangulate_float64(np.asarray(v,dtype='f8'),np.asarray(ends,dtype='u4')).reshape(-1,3).tolist()
    N=len(v)
    vs=[xyz(x,y,z) if xyz else (x,y,z) for y in depths for x,z in v]
    fs=tri+[(i+N,k+N,j+N) for i,j,k in tri]+[(i,i+N,j+N,j) for i,j in loops]
    b.mesh(vs,fs,material)


def _gardenrail(c,p,radius,n,z=.17):
    """Repeated painted loop and buttress fence supported just above the lawn curb."""
    for i in range(n):
        a=i*TAU/n
        b=c.local((radius*sin(a),-radius*cos(a),z),a)
        w=2*radius*tan(pi/n)
        for h in (.041,.296):b.box((0,0,h),(w+.021,.014,.021),p.white)
        b.cyl((-w/2,0,0),(-w/2,0,.45),.017,p.white,5)
        l=w/3
        for k in range(3):
            x=(k-1)*l
            for sign in (-1,1):b.beam((x,0,.026),(x+sign*l*.40,0,.32),.016,.02,p.white)
            b.beam((x-l*.40,0,.32),(x,0,.38),.016,.021,p.white)
            b.beam((x+l*.40,0,.32),(x,0,.38),.016,.021,p.white)


def _pier(c,p,side_of_gate):
    """Through-arch in the gate pier, solid transom with three lanterns below the open fanlight."""
    radius=1.70
    spring=5.263
    # Solid legs, joints in the granite facing, and separate stone footings.
    for sign in (-1,1):
        cy=sign*(3.46+radius)/2
        c.box((0,cy,4.27),(3.29,3.46-radius,8.52),p.ash2)
        for k in range(12):
            c.box((0,cy,.481+.687*k),(3.47,3.46-radius+.036,.644),p.ash,tint=.51+.027*k)
        c.box((0,sign*2.71,.387),(3.78,2.01,.692),p.ash2)
    c.box((0,0,4.56),(3.46,3.45,1.411),p.ash)
    c.box((0,0,3.87),(3.57,3.52,.194),p.ash2)
    c.box((0,0,spring-.04),(3.57,3.54,.114),p.ash2)
    # Extruded half-cylinder soffit. Top of the opening is clear through both stone faces.
    pts=[(radius*cos(j*pi/20),spring+radius*sin(j*pi/20)) for j in range(21)]
    for (y,z),(Y,Z) in zip(pts,pts[1:]):
        c.face([(-1.731,y,z),(1.731,y,z),(1.731,Y,Z),(-1.731,Y,Z)],p.ash2)
        for k in (-1,1):
            x=k*1.731
            q=[(x,y,z),(x,Y,Z),(x,Y,8.35),(x,y,8.35)]
            c.face(q[::-1] if k>0 else q,p.ash)
    for k in (-1,1):
        f=c.local((k*1.732,0,0),k*pi/2)
        for j in range(4):
            h=5.655+.683*j
            cutoff=sqrt(max(0,radius**2-(h-spring)**2))
            for side in (-1,1):
                width=radius-cutoff
                _panel(f,side*(cutoff+width/2),-.019,h,width,.025,p.ash2)
        for i in (-1,0,1):
            x=.859*i
            f.box((x,-.127,4.95),(.119,.324,.113),p.coal)
            f.box((x,-.302,4.99),(.089,.087,.381),p.edge)
            f.cyl((x,-.312,4.96),(x,-.312,5.34),.123,p.honey,8,.162)
            f.cyl((x,-.312,5.32),(x,-.312,5.40),.186,p.edge,8,.107)
            f.cyl((x,-.312,5.38),(x,-.312,5.51),.054,p.edge,8,.016)
    # Flower bowls sit beside the columns, clear of the curved vehicle entrance.
    c=c.local((side_of_gate*1.99,.41,0))
    c.cyl((0,-4.73,.019),(0,-4.73,.317),.474,p.ash,18,.306)
    c.cyl((0,-4.73,.308),(0,-4.73,.815),.323,p.ash,18,.841)
    c.cyl((0,-4.73,.787),(0,-4.73,.944),.864,p.ash2,18,.839)
    c.cyl((0,-4.73,.941),(0,-4.73,1.143),.762,p.shrub,15,.667)


def _gate(s,p):
    """The southern-facing main gate on the eastern campus axis, not the western arch."""
    for i in (1128051495,1128051496):s.skip(i)
    g=(-375.47,329.60,0)
    a=.036
    b=s.batch('清华东南门  21  /  granite stone, calligraphic ink & flower ring').local(g,a)
    _block(s,b,22.36,91,pad=.24,x=0,y=-25.5)
    # Paved pedestrian island between the two service drives.
    outline=[(-10.55,5.13),(-6.51,10.38),(.26,12.67),(7.02,10.07),(10.72,5.65)]
    # Preserve the east-west service crossing between the paved approach and the island.
    north=outline+[ (10.91,-50.68),(-10.76,-50.68)]
    south=[(-10.73,-58.19),(-10.13,-80.31),(-8.96,-82.63),(-5.97,-84.74),
           (5.43,-84.94),(8.14,-83.68),(10.42,-80.94),(10.92,-58.19)]
    for island in (north,south):
        b.prism(island,-.065,.154,p.red)
        _strip(b,_ccw(island),.0,.172,p.sill,.21,-.062,True)
    for xx in [-8.20,-3.93,0,3.92,8.2]:
        b.box((xx,-25.34,.158),(.112,50.60,.016),p.sill)
        b.box((xx,-68.5,.158),(.112,20.55,.016),p.sill)
    for i in range(20):
        yy=-78.75+4.33*i
        if -58.6<yy<-50.4:continue
        w=16.78 if yy>5 else 20.17
        b.box((0,yy,.157),(w,.095,.015),p.sill)
        for xx in (-8.20,-3.93,0,3.92,8.2):b.box((xx,yy,.17),(.24,.24,.022),p.coal)
    b.cyl((0,0,.141),(0,0,.175),9.24,p.walk,64)
    for i,c,w in _walk(b,_ccw(north),True):
        if i not in (0,1,2,3) or w<2.1:continue
        c.box((0,-.441,.017),(1.13,.53,.024),p.ink)
        for j in range(10):c.box(((j-4.5)*.11,-.441,.041),(.053,.514,.054),p.alu)
    b.cyl((0,0,.09),(0,0,.233),8.72,p.ash2,64)
    b.cyl((0,0,.231),(0,0,.314),8.52,p.grass,64)
    b.box((0,.0,.320),(.74,16.91,.045),p.red)
    b.box((0,0,.368),(7.70,.98,.145),p.ash2)
    # Letter proportions and the six stone panels follow the campus archive photograph.
    for i in range(6):
        b.box(((i-2.5)*1.194,0,.956),(1.187,.826,1.032),p.ash,tint=.36+i*.042)
    _gate_ink(b.local((0,-.416,.24)),p)
    rear=b.local((0,.416,.0),pi)
    for k,t in enumerate('自强不息厚德载物'):
        rear.text(t,((k-3.5)*.636+(-.084 if k<4 else .084),-.022,.948),.395,p.ink,width=.39,depth=.028)
    _gardenrail(b,p,8.615,42,.237)
    # Recessed uplights low in the planting bed, aimed at the two granite faces.
    for sign in (-1,1):
        for xx in (-2.26,.0,2.26):
            d=b.local((xx,sign*2.04,.30))
            d.cyl((0,0,0),(0,0,.21),.119,p.edge,10)
            d.cyl((0,0,.2),(0,0,.232),.11,p.alu,10)
            s.light('校园 • 卧壁灯',d.xyz((0,0,.319)),'#ffebc9',25,.283,'SPOT',
                    b.xyz((xx,sign*.36,1.18)),1.69)
    _flowers(s,p)
    rng=Random(639)
    for j in range(1133):
        t=rng.random()*TAU;r=sqrt(rng.random())*8.02
        x=r*sin(t);y=r*cos(t)
        if (abs(x)<.44 or (abs(y)<.72 and abs(x)<4.07)):continue
        variety=0 if r>6.91 else 1 if r>5.3 else 2
        s.instance('THU • flower'+str(variety),b.xyz((x,y,.311)),rng.random()*TAU,rng.uniform(.71,1.34))
    for j in (-1,1):
        _plant(s,b,p,5.30*j,-29.52,7.56,29.9,.154,.25,trees=0,bush=True)
        for i in range(4):
            s.tree(b.xyz((5.74*j,-17.05-i*7.93,.53)),8.06+i*.64,'pine')
        for i in range(6):
            c=b.local((j*9.08,-48.3+i*7.20,.16),0)
            c.cyl((0,0,0),(0,0,3.78),.061,p.edge,7,.045)
            c.cyl((0,0,3.61),(0,0,3.76),.16,p.silver,9)
            c.cyl((0,0,3.70),(0,0,4.13),.184,p.milk,11,.175)
            c.cyl((0,0,4.12),(0,0,4.24),.24,p.edge,9,.07)
            s.light('校园 • 步道灯',c.xyz((0,0,3.87)),'#ffda9c',75,.34)
        # Lacquered steel barrier arms with parallel channels, outside the through lane.
        c=b.local((j*10.54,-38.0,0),0)
        for i in range(18):
            y=i*1.82
            c.box((0,y,.664),(.074,.074,1.05),p.white)
            for h in (.32,1.095):c.box((0,y+.91,h),(.05,1.83,.043),p.white)
            for k in range(8):c.box((0,y+.22*k+.16,.715),(.027,.03,.805),p.white)
    poles=s.batch('清华东南门  22  /  eight columns & side pavilions').local((-375.03,355.59,.0),a)
    for j in (-1,1):
        x=j*7.75
        c=poles.local((x,3.40,0))
        _block(s,c,4.51,9.08)
        # Banded piers flank the two open vehicular bays. Four cylindrical columns at either end.
        _pier(c,p,j)
        for t in range(9):
            theta=t*TAU/9
            s.tree(c.xyz((j*1.99+.54*cos(theta),-4.32+.54*sin(theta),1.010)),.48,'bush')
        for u in (-.748,.748):
            for v in (-3.47,3.47):
                c.cyl((u,v,.37),(u,v,7.96),.457,p.ash,20,.413)
                c.cyl((u,v,.17),(u,v,.69),.556,p.ash2,16,.48)
                c.cyl((u,v,7.78),(u,v,8.08),.457,p.ash2,16,.55)
        for z,w,d,h,mt in [(8.09,4.04,8.03,.20,p.ash2),(8.65,4.52,8.58,.96,p.ash),(9.42,3.68,7.64,.61,p.ash2)]:
            c.box((0,0,z),(w,d,h),mt)
        c.box((0,0,9.76),(3.67,7.65,.091),p.sill)
        # Copings span each through zone without an infill wall.
        c=poles.local((j*16.97,3.26,0))
        c.box((0,0,5.20),(15.54,6.32,1.29),p.ash)
        c.box((0,0,5.94),(15.74,6.58,.17),p.ash2)
        c.box((0,0,4.51),(15.40,6.22,.19),p.ash2)
        for k in (-1,0,1):
            c.box((k*4.56,0,4.38),(2.38,.146,.084),p.milk)
        s.light('校园 • 门房檐灯',c.xyz((0,-.15,4.213)),'#ffe0b4',143,.734,'SPOT',
                c.xyz((0,-1.03,.0)),2.29)
        s.light('校园 • 门柱辅光',c.xyz((-j*6.723,-3.12,4.18)),'#ffe1b9',75,.441,
                'SPOT',poles.xyz((j*7.75,-.19,3.53)),1.82)
        c.box((j*5.62,2.81,2.44),(4.71,12.02,4.74),p.ash)
        c.box((j*5.52,6.31,4.97),(4.92,6.09,.28),p.ash2)
        _block(s,c,5.4,13.3,x=j*5.58,y=3.76)
        c.box((j*5.64,-3.263,3.13),(2.22,.063,.65),p.louvers)
        c.text('清华大学',(j*5.64,-3.323,3.17),.328,p.gold,width=1.87)
        # Glazed gatehouses, bollards and road indications as seen from the southern plaza.
        for sign in (-1,1):
            xx=sign*2.39
            c.box((xx,0,.484),(1.77,3.09,.832),p.ash2)
            c.box((xx,0,1.84),(1.71,2.98,1.87),p.g5)
            c.box((xx,0,2.91),(1.93,3.32,.33),p.edge)
            for q in (-1,1):c.box((xx+q*.83,-1.49,1.82),(.074,.071,1.88),p.silver)
            c.box((xx,-1.67,2.87),(1.62,.067,.123),p.warm)
        for xx in (-4.73,4.73):
            for i in range(6):
                c.cyl((xx,-4.40+i*1.67,.09),(xx,-4.40+i*1.67,.74),.092,p.alu,8)
        gate=poles.local((j*9.71,-12.18,0))
        gate.cyl((0,0,.014),(0,0,3.48),.055,p.edge,9)
        gate.box((0,0,3.11),(1.94,.095,.74),p.white)
        gate.box((0,-.061,3.11),(1.88,.051,.68),p.darkblue)
        gate.text('东南门',(0,-.097,3.27),.23,p.white,width=1.03)
        gate.text('SOUTHEAST GATE',(0,-.106,2.99),.112,p.white,width=1.55)
    # Trees line the main axis; keep the skyline clear to the original central main building.
    for j in (-1,1):
        for i in range(12):
            yy=23.6+i*7.33
            s.tree(poles.xyz((j*(12.66+(i%3)*.51),yy,.085)),13.13+1.72*sin(i*2.381)+.108*i,'plane')
        poles.box((j*12.64,64.2,.042),(4.06,97.43,.12),p.grass)
        poles.box((j*16.85,64.2,.042),(3.56,97.43,.157),p.pave)


def _flowers(s,p):
    """Small multi-stem groups, shared around the campus lawn and dressed borders."""
    for variety,color in enumerate((p.pink,p.flower,p.violet)):
        b=s.batch('花卉  /  '+('秋菊','万寿菊','马蔺')[variety],proto='THU • flower'+str(variety))
        rand=Random(41+variety)
        for j in range(35):
            a=j*2.4
            r=rand.uniform(.025,.185)
            h=rand.uniform(.073,.295)
            c=b.local((r*.5*cos(a),r*.5*sin(a),0),a)
            c.mesh([(0,0,-.025),(.86*r,-.028,h*.69),(.88*r,.006,h*.72),(.86*r,.027,h*.69),
                    (1.37*r,.003,h*.91)],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],p.shrub)
        for j in range(9):
            a=j*2.405
            r=rand.uniform(.022,.18)
            h=rand.uniform(.16,.289)
            x=r*cos(a);y=r*sin(a)
            c=b.local((x,y,h),a)
            b.beam((x*.51,y*.51,-.03),(x,y,h),.007,.006,p.shrub)
            c.cyl((0,0,0),(0,0,.034),.014,p.flower,5,.008)
            n=6 if variety!=2 else 4
            for k in range(n):
                d=c.local((0,0,0),TAU*k/n)
                h0=rand.uniform(.017,.056)
                d.mesh([(0,0,0),(.037,-.016,h0*.69),(.045,.000,h0),(.036,.017,h0*.72),(.024,0,.013)],
                       [(0,1,4),(4,1,2),(4,2,3),(0,4,3)],color)


def _ccw(pts):
    a=[tuple(p) for p in pts]
    if a[0]==a[-1]:a.pop()
    if sum(x*v-u*y for (x,y),(u,v) in zip(a,a[1:]+a[:1]))<0:a.reverse()
    return a


def _faceted(b,p,poly,h,levels,clad,window,style='punched',bottom=.0,gap=3.78,roof=True,shared=None):
    """Masonry, ribbon and unitised elevations with raised sills and projected cornice."""
    xy=_ccw(poly)
    b.prism(xy,bottom-.044,bottom+h,clad)
    step=h/levels
    isglass=style in ('glass','frit','band','louvre')
    for i,c,w in _walk(b,xy,True):
        if w<1.45:continue
        n=max(1,round(w/gap))
        span=w/n
        c.box((0,-.113,bottom+.30),(w+.07,.242,.61),p.coal)
        for f in range(levels):
            z=bottom+f*step
            bays=_occupancies((c.origin,i,f,style),n)
            viewH=step*(.83 if isglass else .72 if style=='grid' else .623)
            viewW=span*(.944 if isglass else .715 if style=='grid' else .553)
            for k in range(n):
                x=(k+.5)*span-w/2
                t=bays[k]
                if isglass:
                    for sign in (-1,1):
                        _panel(c,x+sign*span*.251,-.053,z+step*.521,span*.478,viewH,window,tint=(t+.013*sign)%1)
                    if f%2==1 and k%3==1:
                        _panel(c,x,-.081,z+step*.695,span*.61,.083,p.alu)
                else:
                    _panel(c,x,-.039,z+step*.527,viewW,viewH,window,tint=t)
                    _panel(c,x,-.057,z+step*.527,.078,viewH+.041,p.alu if style=='grid' else p.shell)
                    _panel(c,x,-.061,z+step*.716,viewW+.021,.062,p.edge)
                    _panel(c,x,-.043,z+step*.527-viewH*.5-.052,viewW+.24,.112,p.ash2)
            if isglass:
                c.box((0,-.054,z+.16),(w,.21,.13),p.alu if style=='band' else p.edge)
                if style=='frit':
                    c.box((0,-.12,z+step*.24),(w,.27,.055),p.alu)
                    c.box((0,-.12,z+step*.53),(w,.25,.088),p.edge)
                if style=='louvre':
                    for j in range(7):c.box((0,-.314,z+step*(j+.9)/7.5),(w,.31,.091),p.louvers)
            elif style=='grid':
                c.box((0,-.11,z+.44),(w,.27,.21),clad)
            if style=='band':
                c.box((0,-.139,z+.33),(w,.28,.46),clad)
                c.box((0,-.235,z+.58),(w,.51,.09),p.alu)
        if isglass or style=='grid':
            for k in range(n+1):
                x=k*span-w/2
                if shared and dist(c.xyz((x,0,0))[:2],shared)<.005:continue
                c.box((x,-.10,bottom+h/2),(.167 if isglass else .264,.245,h),p.alu if isglass else clad)
                if style=='louvre':c.box((x,-.274,bottom+h/2),(.12,.51,h),p.louvers)
        c.box((0,-.26,bottom+h-.082),(w+.38,.64,.239),clad)
        c.box((0,-.31,bottom+h+.118),(w+.49,.73,.174),p.alu)
    if roof:
        b.prism(xy,bottom+h-.04,bottom+h+.12,p.roof)
        _strip(b,xy,bottom+h+.071,bottom+h+.72,clad,.284,.054,True)
        _strip(b,xy,bottom+h+.687,bottom+h+.79,p.alu,.41,.0,True)


def _fit(s,p):
    """Information technology building. Stair-step sunshades turn around the exposed corner."""
    b=s.batch('校门西翼  23  /  信息科学技术大楼 · FIT')
    step=[(-437.08,357.26),(-437.34,363.67),(-429.11,363.98),(-429.33,370.23),
          (-421.67,370.51),(-421.94,376.65),(-414.21,376.92),(-414.45,382.97),
          (-410.73,383.10),(-411.05,395.82)]
    q=[(-530,354)]+step+[(-412.67,443.09),(-518.1,439.51),(-517.5,425.02),
       (-431.29,428.53),(-429.47,385.77),(-530.42,382.33)]
    s.block(q,.92)
    h=22.75
    _faceted(b,p,q,h,5,p.shell,p.g5,'grid',gap=3.63)
    # Continuous horizontal fins across the southwest-facing group of stepped labs.
    for i,c,w in _walk(b,step):
        n=max(2,round(w/1.76))
        for j in range(5):
            z=.087+j*4.538
            c.box((0,-.353,z+2.25),(w+.156,.716,4.52),p.slab)
            t=_occupancies(('FIT',i,j),n)
            for k in range(n):
                x=(k+.5)*w/n-w/2
                _panel(c,x,-.738,z+2.03,w/n-.043,2.93,p.g2,tint=t[k])
                _panel(c,x-w/(2*n),-.765,z+2.04,.066,2.98,p.edge)
                _panel(c,x,-.75,z+3.99,.031,1.02,p.ash2)
            if j:
                for k in range(6):
                    c.box((0,-.936,z+.63+.517*k),(w+.43,.617,.086),p.alu if k%2==0 else p.edge)
                for k in (-1,1):
                    c.box((k*(w*.5-.26),-.996,z+1.94),(.053,.21,2.92),p.alu)
            else:
                for k in (-1,1):
                    c.box((k*(w*.5-.19),-.95,2.28),(.35,.47,4.53),p.shell)
                c.box((0,-.72,3.98),(w+.11,.41,.19),p.ash)
        c.box((0,-.326,h+.55),(w+.18,.91,1.51),p.slab)
        c.box((0,-.393,h+1.34),(w+.26,1.18,.108),p.alu)
        for k in range(n+1):
            _panel(c,(k/n-.5)*w,-.79,h+.47,.033,1.61,p.ash2)
        if i==len(step)-2:
            c.text('FIT',(-3.13,-.916,h+.43),1.04,p.orange,width=2.61,depth=.121)
    c=b.local((-411.96,419.57,.0),pi/2+.033)
    c.box((0,-.488,23.01),(47.83,1.75,1.38),p.shell)
    c.box((0,-.162,23.99),(49.13,4.37,.19),p.alu)
    for k in range(16):
        c.beam(((k-7.5)*3.11,-.26,23.49),((k-7.5)*3.11,-2.16,23.93),.068,.123,p.edge)
    for x in (-490,-468,-446,-429):
        _roof_unit(b,p,x,366,22.89,5.24,3.44,1.77)
    c=b.local((-473.68,378.04,h+.119),.035)
    c.box((0,0,.178),(62.93,6.51,.421),p.alu)
    for j in range(18):
        x=(j-8.5)*3.46
        c.box((x,0,.471),(3.36,6.24,.19),p.g3)
        c.box((x-1.72,0,.591),(.113,6.48,.142),p.silver)
    # Central glass vault and the two-storey western entrance shown on the campus plan.
    a=b.local((-493.19,404.11,.0),.035)
    arc=_ellipse(0,0,14.87,9.73,38)
    a.prism(arc,.0,8.48,p.g3)
    _strip(a,arc,8.33,8.79,p.alu,.54,-.27,True)
    _strip(a,arc,.09,.38,p.sill,.35,-.143,True)
    for i,e,w in _walk(a,arc,True):
        _panel(e,0,-.08,4.35,w-.073,7.99,p.g2)
        e.box((-w/2,-.134,4.34),(.122,.17,8.07),p.alu)
    for i in range(-6,7):
        x=2.02*i
        length=17.16*sqrt(1-(x/14.34)**2)
        a.box((x,0,8.64),(.196,length,.184),p.silver)
    for sign in (-1,1):
        a.box((0,sign*2.88,8.68),(26.87,.22,.21),p.tube)
    c=b.local((-512.43,404.31,.0),-pi/2+.036)
    _block(s,c,22.71,13.69)
    c.box((0,1.28,5.21),(21.72,8.61,10.36),p.slab)
    for j in range(6):
        x=(j-2.5)*3.47
        _lobby(c.local((x,-5.24,.16)),p,3.39,4.30,0,j in (2,3))
        _panel(c,x,-5.16,7.42,3.43,5.37,p.g7)
        _reveal(c.local((x,-5.07,4.89)),p,3.43,5.24,7188+j*871,6188,False,1.52)
        c.box((x-1.74,-5.25,5.30),(.118,.178,10.15),p.silver)
    c.box((0,-4.44,10.32),(22.03,4.86,.34),p.slab)
    c.box((0,-5.71,4.65),(21.61,5.82,.38),p.alu)
    c.text('信息科学技术大楼',(0,-8.70,4.62),.433,p.ink,width=8.34,depth=.059)
    # Planted campus edge outside the cycleway. The path crosses the setbacks, not a closed volume.
    for j in range(6):
        _plant(s,b,p,-493.25+j*10.74,351.16+j*.181,7.69,2.22,.016,.32,1)
    for j in range(5):
        x=-429.16+6.01*j
        y=355.36+6.03*j
        s.tree((x,y,.0),10.99+.46*j,'plane')
    for j in range(7):
        _parking(s,b,p,-404.96-j*.106,394.67+3.62*j,.017,pi+.035,j not in (2,6))


def _huaye(s,p):
    """Huaye and LCD building group, with CCB at the outside corner of the courtyard."""
    b=s.batch('校门东翼  24  /  华业大厦 · 液晶大楼')
    tile=s.mat('TS • glazed ivory tile','#e4dfd5',kind='tile',rough=.38)
    clay=s.mat('TS • fired clay accent tile','#b88668',kind='tile',rough=.47)
    q=[(-343.23,386.12),(-279.22,387.24),(-282.31,455.92),(-344.3,453.83),
       (-343.94,438.37),(-296.94,439.91),(-296.22,402.93),(-344.1,402.47)]
    s.block(q,.74)
    _faceted(b,p,q,23.65,6,tile,p.g5,gap=3.77)
    for i,c,w in _walk(b,q,True):
        for j in range(6):
            c.box((0,-.154,3.78+j*3.94),(w,.18,.148),clay)
        c.box((0,-.174,24.38),(w+.16,.422,.16),clay)
    a=b.local((-337.02,419.81,.0),.034)
    _faceted(a,p,_rect(13.71,46.17),23.48,6,tile,p.g5,gap=4.17)
    _block(s,a,13.73,46.28)
    # Small punched windows in the side of the academic block, tiled stair towers at the ends.
    c=a.local((-7.14,.0,0),-pi/2)
    c.box((0,.24,11.86),(47.77,.67,23.66),tile)
    for j in range(6):
        for k in range(10):
            x=4.2*(k-4.5)
            t=.173 if k in (3,6) else 2.45
            _panel(c,x,-.182,2.26+j*3.94,t,2.31,p.g5)
            _panel(c,x,-.216,2.26+j*3.94,.075,2.34,p.alu)
            _panel(c,x,-.224,2.79+j*3.94,t,.071,p.edge)
        c.box((0,-.184,3.79+j*3.94),(47.92,.17,.145),clay)
    for j,x in enumerate((-22.10,-4.78,19.86,28.28)):
        d=c.local((x,-.83,0))
        w=6.38 if j<2 else 7.61
        h=24.16+1.18*(j%2)
        d.box((0,2.83,h/2),(w,7.32,h),tile)
        for k in range(6):
            d.box((0,2.83,3.86+3.944*k),(w+.076,7.39,.192),clay)
            if j==0 or j==1:
                for side in (-1,1):
                    _panel(d,side*1.17,-.874,2.39+3.941*k,.32,2.17,p.g5)
        d.box((0,2.81,h+.064),(w+.164,7.51,.244),p.ash)
    for x,y in [(-333.76,385.94),(-345.64,430.74)]:
        c=b.local((x,y,.0))
        c.cyl((0,0,.08),(0,0,24.95),1.59,p.g3,18)
        for j in range(7):
            c.cyl((0,0,.05+j*3.97),(0,0,.38+j*3.97),1.69,p.alu,18)
        c.cyl((0,0,24.18),(0,0,25.12),1.74,tile,21)
        for j in range(10):
            u,v=1.588*cos(j*pi/5),1.588*sin(j*pi/5)
            c.cyl((u,v,.1),(u,v,24.18),.039,p.alu,5)
    # Sub-entrance and bank, verified by campus map and procurement directions.
    a=b.local((-295.15,375.18,.0),.025)
    arc=_ellipse(-.23,-.27,12.81,12.53,17,.0,-pi/2,.0)
    q=[(-13.34,-12.80)]+arc+[(12.6,13.13),(-13.33,13.13)]
    s.block([a.xyz((*pt,0))[:2] for pt in q],.27)
    a.prism(_inner(q,1.79,True),-.037,10.32,tile)
    for z,ht in ((.17,.57),(3.61,1.68),(8.54,1.91)):
        _strip(a,q,z,z+ht,tile,2.22,-.13,True)
        _strip(a,q,z+ht-.07,z+ht+.059,p.alu,.72,-.37,True)
    for i,c,w in _walk(a,q,True):
        n=max(1,round(w/2.21))
        for k in range(n):
            x=(k+.5-n/2)*w/n
            for f,z in enumerate((.68,5.22)):
                h=(2.98,3.39)[f]
                _reveal(c.local((x,.0,z)),p,w/n,h,51906+k*197+i*377+f*419,7167+i//4+f*148,False,1.38)
                _panel(c,x,-.063,z+h/2,w/n-.11,h,p.g7)
                c.box((x-w/(2*n),-.061,z+h/2),(.119,.141,h+.05),p.alu)
                _panel(c,x,-.084,z+h*.66,w/n,.078,p.alu)
        if i in (0,len(q)-1):
            c.box((0,-.261,4.48),(w-.29,.49,1.58),p.darkblue)
            c.text('中国建设银行',(0,-.55,4.51),.841,p.sign,width=7.76,depth=.083)
            if i==len(q)-1:
                c.box((0,-.271,9.61),(w-.39,.61,1.79),tile)
                c.text('华 业 大 厦',(0,-.638,9.62),1.24,p.ink,width=10.14,depth=.093)
    a.prism(q,10.39,10.61,p.roof)
    _strip(a,q,10.61,11.04,p.sill,.42,.0,True)
    c=b.local((-317.76,381.82,.0),.014)
    c.box((0,1.26,4.34),(18.61,9.06,8.64),tile)
    for k in range(5):
        _lobby(c.local(((k-2)*3.57,-5.54,.18)),p,3.51,3.98,0,k in (1,2))
    c.box((0,-4.84,4.45),(19.12,3.63,.37),p.alu)
    c.text('华业大厦',(0,-6.76,4.41),.51,p.ink,width=5.28,depth=.05)
    for i in range(5):_roof_unit(b,p,-332.8+i*7.85,397.3,23.78,4.46,2.04,1.30)
    for i in range(3):_roof_unit(b,p,-290.40,410.11+i*7.62,23.78,3.45,1.94,1.14)
    lot=[(-349.76,351.11),(-319.51,350.37),(-312.51,356.37),(-312.18,368.50),
         (-299.54,369.08),(-290.33,384.21),(-336.72,389.77),(-350.64,383.33)]
    s.block(lot,.18)
    b.prism(lot,-.063,.122,p.pave)
    for j in range(5):
        _parking(s,b,p,-342.52+j*3.22,378.84,.124,pi/2+.01,j!=2)
    for j in range(4):
        _parking(s,b,p,-340.8+j*3.46,357.47,.125,-pi/2,j!=3)
    for j in range(4):
        _plant(s,b,p,-344.84+j*8.15,352.31,5.24,1.55,.123,.23,1)
    for j in range(4):
        _plant(s,b,p,-351.23,400.42+j*11.46,1.99,6.87,.05,.22,1)


def _campus(s,p,osm):
    _fit(s,p)
    _huaye(s,p)
    _main_hall(s,p,osm)


def _main_hall(s,p,osm):
    """Long sightline from the main gate. The 2002 addition brings the central section to 55.22 m."""
    way=79699845
    s.skip(way)
    b=s.batch('东区主楼  25  /  main building and portico')
    q=_ccw(osm[way])
    s.block(q,.65)
    warm=s.mat('TS • Rose granite','#bb9381',kind='stone',rough=.52)
    light=s.mat('TS • Sandstone panels','#c9af9c',kind='panel',rough=.55)
    b.prism(q,-.033,22.48,light)
    a=b.local((-396.32,925.07,0),.0286)
    a.box((0,13.61,21.5),(108.3,27.31,42.93),warm)
    a.box((0,22.38,22.5),(55.25,46.77,45.01),light)
    a.box((0,22,48.85),(50.8,41.95,7.67),p.g3)
    a.box((0,23.41,53.88),(32.5,18.02,2.68),p.shell)
    a.box((0,22.21,52.91),(55.78,44.85,.57),p.shell)
    for j in (-1,1):
        a.box((44.98*j,16.51,22.4),(18.51,35.06,44.81),light)
        a.box((44.98*j,16.51,44.97),(19.9,36.41,.47),p.ash)
        a.box((44.98*j,16.51,45.34),(20.13,36.5,.18),p.shell)
        a.box((31.94*j,13.5,43.15),(8.36,27.8,.37),p.shell)
        c=a.local((j*54.31,15.93,.0),j*pi/2)
        for i in range(9):
            for k in range(10):_panel(c,(i-4)*3.76,-.023,2.85+4.29*k,2.07,2.68,p.g5)
    for j in range(27):
        x=(j-13)*3.977
        y=-1.06 if abs(x)<27.7 or abs(x)>35.3 else -.05
        for k in range(10):
            h=2.88+4.11*k
            _panel(a,x,y-.029,h,2.25,2.59,p.g5)
            _panel(a,x,y-.063,h,.085,2.58,p.alu)
            _panel(a,x,y-.06,h+.45,2.27,.051,p.alu)
        a.box((x,y-.041,43.23),(3.97,.21,.159),p.ash2)
        if j>6 and j<20:
            x=(j-13)*3.87
            a.box((x,1.006,48.98),(.527,1.26,7.89),p.ash)
            _panel(a,x+1.15,.964,48.97,1.65,6.77,p.g2)
            _panel(a,x-1.15,.964,48.97,1.65,6.77,p.g2)
    a.box((0,-2.24,5.63),(65.56,6.06,7.71),p.g5)
    a.box((0,-4.45,10.64),(70.13,8.92,1.22),p.ash)
    for j in range(14):a.box(((j-6.5)*4.88,-7.53,5.91),(.91,.99,8.64),p.shell)
    for i in range(12):a.box((0,-11.45+i*.346,1.04+i*.08),(74.37,.374,2.1+i*.158),p.sill)
    a.cyl((0,-29.14,.04),(0,-29.14,37.32),.21,p.silver,12,.081)
    _redflag(a,p,.0,-29.14,36.99,5.39)
    for i in (79699857,79699868):
        s.skip(i)
        _faceted(b,p,_ccw(osm[i]),9.28,2,light,p.g5,'punched',7.15,4.25)
    for i in (79699846,84653294):
        s.skip(i)
        q=_ccw(osm[i])
        s.block(q,.5)
        _faceted(b,p,q,18.70,4,warm,p.g5,'punched',gap=3.93)
    # A shallow office row around the stepped rear of the central auditorium.
    for i,c,w in _walk(b,_ccw(osm[way]),True):
        if i==0 or i==1 or w<2.95:continue
        for j in range(5):
            for k in range(n:=max(1,round(w/4.28))):
                _panel(c,(k+.5-n/2)*w/n,-.06,2.81+j*4.21,min(2.19,w/n*.57),2.58,p.g5)


def _shops(b,p,names,w):
    """One row of retail bays, entry soffits and individually lit tenant lettering."""
    n=len(names)
    dx=w/n
    for i,name in enumerate(names):
        c=b.local(((i+.5-n/2)*dx,0,.146))
        for j in (-1,1):
            _lobby(c.local((j*dx*.242,.0,0)),p,dx*.482,3.41,.006,j==(1 if i%2 else -1))
        c.box((0,-.19,3.94),(dx-.06,.54,1.01),(p.coal,p.orange,p.dark,p.louvers)[i%4])
        c.box((0,-.45,4.49),(dx-.04,.19,.117),p.alu)
        c.text(name,(0,-.495,3.96),.52 if len(name)<9 else .414,p.milk,width=min(dx*.82,len(name)*.69),depth=.04)
        c.box((0,-.47,3.46),(dx-.16,.073,.042),p.warm)
        c.box((dx*.476,0,2.19),(.18,.52,4.36),p.beige)
        for sign in (-1,1):
            c.box((sign*dx*.48,-.63,2.23),(.105,1.12,4.31),p.edge)
        c.box((0,-.5,4.63),(dx,1.79,.10),p.g4)
        if i%2:
            c.box((dx*.36,-1.15,3.31),(.103,.72,1.18),p.darkblue)
            c.text(name[0],(dx*.36+.077,-1.19,3.44),.385,p.milk,pi/2,.37)


def _booth(s,b,p):
    """AI pop-up shop. Round-return aluminium shell, floating backlit fascia and fitted interior."""
    c=b.local((-224.72,68.17,.155),-pi/2+.032)
    def rounded(r):
        arc=[]
        for i,(x,z) in enumerate(((4.78,2.77),(-4.78,2.77),(-4.78,.66),(4.78,.66))):
            arc+=_ellipse(x,z,r,r,8,0,i*pi/2,(i+1)*pi/2)
        return arc
    ring=rounded(.657)
    inner=rounded(.45)
    # Extrude along the local depth axis, preserving an opening in both ends of the ring.
    sec=[(ring,.0),(ring,3.01),(inner,3.01),(inner,.0),(ring,.0)]
    _loft(c,[[(x,y,z) for x,z in a] for a,y in sec],p.white,False)
    c.box((0,2.77,1.71),(9.89,.34,3.07),p.linen)
    c.box((0,1.54,.21),(9.86,2.87,.14),p.pave)
    c.box((0,1.49,3.16),(9.55,2.83,.16),p.rc)
    for i in range(4):
        x=(i-1.5)*2.22
        c.box((x,1.32,3.05),(1.41,.164,.081),p.sign)
    c.box((-4.39,1.47,1.72),(1.71,2.74,2.98),p.white)
    c.box((-4.49,.065,1.73),(1.36,.06,2.79),p.white)
    c.cyl((-4.84,.01,.77),(-4.84,-.014,.77),.382,p.yellow,24)
    c.beam((-4.49,-.02,.37),(-3.90,-.02,1.63),.45,.09,p.darkblue)
    c.cyl((-3.9,-.055,1.68),(-3.9,-.081,1.68),.16,p.led,21)
    c.text('AI  GENESIS',(-4.31,-.033,2.43),.158,p.darkblue,width=1.19,depth=.016)
    # Shop fittings and independent window display frames, seen through the unitised glazing.
    for j in range(3):
        x=-2.83+j*1.78
        c.box((x,2.55,1.77),(1.61,.12,2.57),p.darkblue)
        c.box((x,2.42,2.67),(1.42,.16,.34),p.led2)
        for k in range(4):
            z=.57+.48*k
            c.box((x,2.32,z),(1.57,.58,.048),p.white)
            for i in range(4):
                c.box((x-.54+.36*i,2.19,z+.147),(.224,.21,.217+.063*sin(i*.9+k)),
                      (p.linen,p.orange,p.g3,p.gold,p.shell,p.white)[(13*i+k*7+j)%6])
    c.box((3.42,1.81,.76),(2.81,.86,1.04),p.white)
    c.box((3.43,1.79,1.32),(2.92,.98,.12),p.silver)
    c.box((2.81,1.71,1.61),(.58,.42,.49),p.coal)
    c.box((3.67,1.70,1.57),(.49,.12,.43),p.led2)
    for side in (-1,1):
        for j in range(2):
            span=1.675 if side<0 else 1.777
            x=.721+side*(.93+(j+.50)*span)
            _panel(c,x,.049,1.731,span,2.973,p.g4)
            c.box((x-span*.492*side,.021,1.74),(.094,.091,3.07),p.edge)
            pts=[]
            for up in (0,1):
                for i in range(10):
                    u=x+(i/9-.5)*span
                    pts.append((u,-.014,.35+.032*sin(1.7*u)+up*(.68+.17*cos(.63*u))))
            c.mesh(pts,[(i,i+1,i+11,i+10) for i in range(9)],p.lime)
        x=.721+side*.465
        _panel(c,x,.047,1.51,.91,2.41,p.g4)
        c.box((x+side*.43,.01,1.54),(.088,.13,2.65),p.dark)
        c.box((x-side*.43,.01,1.54),(.081,.13,2.65),p.dark)
        c.cyl((x-side*.246,-.13,.91),(x-side*.246,-.13,1.84),.038,p.edge,8)
    c.box((.722,.007,2.78),(1.91,.132,.153),p.edge)
    c.box((.723,.061,2.98),(1.83,.11,.29),p.white)
    c.text('北京 AI 原点社区',(.73,-.025,2.977),.139,p.darkblue,width=1.58,depth=.013)
    c.cyl((4.16,.0,1.45),(4.16,-.023,1.45),.51,p.darkblue,24)
    c.cyl((4.16,-.031,2.01),(4.16,-.055,2.01),.364,p.sign,24)
    c.text('AI 潮流',(4.16,-.074,1.43),.193,p.silver,width=.862,depth=.023)
    c.box((.0,.07,3.63),(2.95,.19,.44),p.darkblue)
    c.text('AI',(-1.06,-.077,3.83),.709,p.white,width=.77,depth=.119)
    c.text('原点',(.34,-.065,3.67),.36,p.sign,width=.86,depth=.141)
    c.box((.04,.04,4.01),(.91,.18,.229),p.led)
    c.text('AI  LAB',(.0,-.071,4.013),.104,p.sign2,width=.716,depth=.03)
    for j in range(3):
        q=_ellipse(1.04,3.81,.53+j*.08,.32+.1*j,18,.0,-.33,2.32)
        for (x,z),(X,Z) in zip(q,q[1:]):c.beam((x,.035,z),(X,.035,Z),.057,.069,(p.led,p.azure,p.sign)[j])
    c.box((5.64,1.71,.387),(.48,1.13,.78),p.white)
    c.cyl((5.84,1.74,.423),(5.93,1.74,.423),.307,p.edge,18)
    for j in range(7):c.box((5.94,1.74,.189+.072*j),(.04,.561,.024),p.alu)
    s.light('星光大道 • 展亭',c.xyz((.78,.61,2.80)),'#fff6df',192.0,.58)


def _counter(c,p,w,seed,kind):
    """Two-metre-deep open retail display. Glazing is on the outer face of the frame."""
    r=Random(seed)
    warm=kind in ('bakery','tea','foyer')
    ceiling=p.honey if warm else p.rc
    rear=p.shopcream if warm else p.oc2
    z=.20
    # True jambs, shop ceiling, display wall and interior floor.
    _panel(c,0,2.52,2.25,w+.012,4.23,rear)
    c.box((0,1.27,z),(w,2.69,.13),p.pave)
    c.box((0,1.27,4.22),(w+.014,2.79,.21),ceiling)
    for k in (-1,1):
        c.box((k*(w*.5-.05),1.27,2.18),(.105,2.72,4.06),p.beige)
    n=max(2,round(w/1.76))
    span=w/n
    for j in range(n):
        x=(j+.50-.50*n)*span
        e=c.local((x,0,.24))
        if j==n//2:
            e.box((0,2.47,1.49),(span*.88,.06,2.92),p.g3)
            _panel(e,0,2.424,1.73,span*.71,2.45,p.ow if warm else p.ow2)
            for k in (-1,1):
                e.box((k*.051,-.086,1.31),(.046,.078,2.58),p.alu)
                e.cyl((k*.172,-.162,.78),(k*.172,-.162,1.83),.022,p.silver,7)
                _panel(e,k*span*.25,-.052,1.31,span*.49,2.50,p.g4)
            e.box((0,-.074,2.58),(span,.084,.093),p.edge)
        else:
            e.box((0,1.96,1.61),(span*.86,.31,2.85),p.louvers if warm else p.edge)
            _panel(e,0,1.786,2.47,span*.75,.63,p.display if warm else p.oc2)
            _panel(e,0,1.766,2.54,span*.46,.058,p.louvers)
            _panel(e,0,1.751,2.39,span*.34,.047,p.coal)
            for k in range(3):
                zz=.858+k*.429
                e.box((0,1.75,zz),(span*.75,.43,.107),p.beige)
                for m in (-1,0,1):
                    e.box((m*.214*span,1.66,zz+.164),(span*.171,.216,r.uniform(.22,.31)),
                          r.choice((p.shell,p.linen,p.orange,p.gold,p.shops,p.ash2)))
            if kind=='bakery':
                e.box((0,.761,.48),(span*.91,.72,.91),p.linen)
                e.box((0,.769,1.17),(span*.91,.69,.531),p.g4)
                e.box((0,.766,1.464),(span*.92,.714,.056),p.silver)
                e.box((0,.766,1.404),(span*.83,.35,.042),p.warm)
                for m in (-1,0,1):
                    x=m*.238*span
                    e.cyl((x,.75,.934),(x,.75,1.071),.17,p.beige,11)
                    e.cyl((x,.75,1.067),(x,.75,1.133),.176,p.white,11)
                    e.cyl((x+.05,.74,1.122),(x+.05,.74,1.202),.054,p.orange,8,.021)
            elif kind=='tea':
                e.box((0,.87,.53),(span*.84,.732,1.05),p.ash)
                e.box((0,.86,1.09),(span*.87,.813,.078),p.linen)
                for m in (-1,0,1):
                    x=m*.20*span
                    e.cyl((x,.76,1.11),(x,.76,1.32),.072,p.white,9,.096)
                    e.cyl((x,.76,1.32),(x,.76,1.36),.098,p.shops,9)
            else:
                e.box((0,.83,.68),(span*.86,.66,1.34),p.linen)
                e.box((0,.87,1.39),(span*.92,.713,.113),p.shops)
                e.box((.0,.76,1.58),(.38,.09,.328),p.edge)
                _panel(e,0,.696,1.571,.316,.25,p.oc2)
            if warm:
                e.cyl((0,.61,2.689),(0,.61,3.98),.017,p.ink,6)
                e.cyl((0,.61,2.532),(0,.61,2.809),.197,p.display,10,.087)
        _panel(e,0,-.018,1.96,span-.071,3.91,p.g4)
        e.box((-span*.5,-.086,1.985),(.089,.146,4.03),p.alu)
        e.box((0,-.053,3.01),(span,.116,.058),p.edge)
        e.box((0,1.45,3.764),(span*.76,.147,.072),p.warm if warm else p.ice)
        if j%2==0:
            e.box((0,-.432,3.911),(span*.69,.103,.071),p.sign)
    c.box((0,-.348,4.72),(w-.072,.827,1.14),p.beige if kind=='bakery' else p.edge)
    c.box((0,-.541,5.291),(w,.97,.123),p.alu)
    c.box((0,-.72,4.124),(w-.17,.13,.076),p.warm if warm else p.sign)
    c.box((0,-.937,4.047),(w-.19,.49,.079),p.honey if warm else p.rc)


def _west_arcade(s,p):
    """The west entrance and two commercial runs flank the transverse service crossing."""
    b=s.batch('原点社区  08  /  中关村东路商业廊 · 奈雪 便利蜂 好利来')
    for section,(yy,w,tenants) in enumerate(((134.92,42.22,(('便利蜂  24h','grocer'),('HOLILAND','bakery'),('好利来','bakery'))),
                                               (180.38,26.41,(('奈雪的茶','tea'),('NAYUKI PRO','tea'))))):
        c=b.local((-341.47-(yy-135)*.044,yy,.0),-pi/2+.039)
        _block(s,c,w,8.36,.41)
        # Window plane is at y=-4.15. Structural wall is recessed 2.8 metres.
        c.box((0,.82,2.73),(w-4.92,3.99,5.43),p.sill)
        c.box((0,0,.047),(w+.01,8.24,.206),p.walk)
        c.box((0,0,5.47),(w+.24,8.48,.37),p.slab)
        c.box((0,.0,5.73),(w+.31,8.56,.229),p.alu)
        d=c.local((0,-4.11,0))
        dx=(w-.43)/len(tenants)
        for k,(label,kind) in enumerate(tenants):
            e=d.local(((k+.5-len(tenants)*.5)*dx,0,.0))
            _counter(e,p,dx,7565+139*section+413*k,kind)
            m=p.warm if kind=='bakery' else p.sign
            e.text(label,(.0,-.823,4.71),.777 if label!='NAYUKI PRO' else .648,m,width=min(dx*.735,len(label)*1.01),depth=.074)
            for j in (-1,1):
                e.box((j*(dx/2-.117),-.376,2.72),(.223,.94,5.32),p.ash2)
                e.box((j*(dx/2-.139),-.882,2.71),(.067,.093,4.86),p.honey)
                s.light('中关村东路 • 橱窗',e.xyz((j*dx*.233,-.286,3.31)), '#ffca83' if kind=='bakery' else '#ffe3b4',324,.71)
            s.light('中关村东路 • 商业檐口',e.xyz((0,-1.11,4.07)),'#ffb25d' if kind=='bakery' else '#ffdeae',342,1.07,
                    kind='SPOT',target=e.xyz((0,-4.75,.081)),cone=1.86)
        for side in (-1,1):
            a=c.local((side*w/2,0,0),side*pi/2)
            _counter(a,p,8.12,21176+section*651+side,'bakery' if not section else 'tea')
            a.text('好利来' if not section else '奈雪的茶',(0,-.825,4.691),.772,p.sign,width=3.81,depth=.104)
            s.light('转角橱窗',a.xyz((0,-1.02,3.35)),'#ffce87',335,.82)
        back=c.local((0,4.11,0),pi)
        for j in range(round(w/4.86)):
            dx=w/round(w/4.86)
            e=back.local(((j+.5)*dx-w/2,0,.14))
            _reveal(e,p,dx,4.89,8326+711*j,5139+j//3,True,1.04,True)
            _panel(e,0,-.075,2.51,dx-.123,4.79,p.g7)
            e.box((-dx/2,-.12,2.59),(.18,.22,5.24),p.alu)
        # A low glass bakery occupies the southern end. Baffles on the upper bar
        # run from the white entrance frame to the taller mass near the north end.
        if not section:
            e=c.local((9.87,.0,5.84))
            e.box((0,0,.15),(21.64,8.08,.32),p.roof)
            _roof_unit(e,p,-4.3,.51,.34,3.61,1.72,.99)
        roof=26.10 if section else 20.76
        x=0 if section else (roof-w)*.50
        e=c.local((x,0,5.78))
        e.box((0,.0,5.36),(roof-3.63,4.59,10.73),p.coal)
        for z in (.12,3.65,7.23,10.88):
            e.box((0,.0,z),(roof+.09,8.32,.37),p.edge)
            e.box((0,.0,z+.19),(roof+.27,8.49,.112),p.alu)
        for i,q,length in _walk(e,_rect(roof,8.21),True):
            n=max(2,round(length/3.28))
            for k in range(n):
                xx=(k+.5-n/2)*length/n
                for f in range(3):
                    z=.327+f*3.59
                    _reveal(q.local((xx,.01,z)),p,length/n,3.33,31998+i*118+k*143+f*143+section*714,9177+i*61+f*814+k//2,False,1.39)
                    _panel(q,xx,-.042,z+1.663,length/n-.067,3.31,p.g7)
                    q.box((xx,-.113,z+2.42),(length/n,.137,.074),p.alu)
                q.box((xx-length/(2*n),-.133,5.47),(.103,.163,10.93),p.edge)
            if i!=2:
                for k in range(24):
                    q.box((0,-.423,.763+k*.414),(length+.24,.225,.142),p.louvers)
                n=max(2,round(length/.81))
                for k in range(n):
                    q.box(((k+.5-n/2)*length/n,-.318,5.47),(.115,.569,9.98),p.louvers)
            if i==1 and not section:
                q.box((0,-.695,8.12),(2.08,.41,2.02),p.louvers)
                q.text('AI',(0,-.963,8.213),.841,p.warm,width=1.34,depth=.141)
    # Linking volume visibly bridges the marked access road. The lane under it remains open.
    c=b.local((-342.62,161.61,.0),-pi/2+.039)
    c.box((0,.0,11.67),(11.09,8.07,9.89),p.edge)
    c.box((0,.0,16.75),(11.32,8.33,.41),p.alu)
    for side in (-1,1):
        q=c.local((0,4.11*side,0),0 if side<0 else pi)
        for i in range(4):
            x=(i-1.5)*2.68
            _panel(q,x,-.045,11.91,2.58,9.46,p.g5,tint=.51+i*.051)
            q.box((x-1.33,-.105,11.84),(.105,.156,9.73),p.edge)
        for j in range(18):q.box((0,-.34,7.42+j*.51),(11.22,.37,.11),p.louvers)
    c.box((0,-.11,6.42),(11.48,8.82,1.23),p.shell)
    c.box((0,-.27,5.81),(11.04,8.37,.121),p.shopcream)
    c.text('原点社区',(0,-4.631,6.28),.578,p.sign,width=5.67,depth=.08)
    for j in (-1,1):
        c.box((j*5.12,-.05,2.94),(.85,8.56,5.76),p.slab)
        c.box((j*4.74,-.24,2.93),(.18,8.48,5.56),p.sill)
        c.box((j*3.75,-.216,5.65),(.156,8.32,.122),p.honey)
    c.box((3.55,.85,1.23),(1.54,2.83,2.44),p.g3)
    c.box((3.55,.85,2.58),(1.96,3.22,.39),p.alu)
    c.box((3.55,.85,.39),(1.73,3.14,.79),p.sill)
    s.light('中关村东路 • 入口顶棚',c.xyz((.0,-.28,5.35)),'#ffe8cc',377,1.27)


def _lab_facing(s,b,p,q):
    """Deep south-facing bays on the public-facing side of Dongsheng block C."""
    edge=sorted(_walk(b,q,True),key=lambda entry:entry[1].origin[1])[0]
    _,a,w=edge
    n=max(3,round(w/3.31))
    for k in range(n):
        x=(k+.5-n/2)*w/n
        c=a.local((x,-2.16,.154))
        # The old blind wall is the structural backing, 2.16 m behind the front windows.
        for f in range(4):
            z=f*4.51
            _reveal(c.local((0,0,z+.126)),p,w/n,4.11,21728+317*k+f*411,12763+f*347+k//3,f==0,1.38)
            if f==0:
                _panel(c,0,-.075,2.14,w/n-.083,4.07,p.g4)
                c.box((0,-.151,3.24),(w/n,.19,.09),p.alu)
                c.box((0,-.45,3.82),(w/n+.051,.98,.79),p.coal)
                c.box((0,-.83,3.41),(w/n-.105,.21,.076),p.honey)
                if k%4==1:
                    s.light('东升 C 座 • 橱窗',c.xyz((.0,-1.26,3.13)),'#ffc177',282,.78)
            else:
                _panel(c,0,-.075,z+2.19,w/n-.094,4.15,p.g7)
                c.box((0,-.17,z+3.09),(w/n,.17,.086),p.alu)
            c.box((0,.93,z+.027),(w/n+.06,2.36,.231),p.edge)
        c.box((-w/(2*n),-.167,8.83),(.159,.41,17.92),p.alu)
        c.box((0,.97,17.91),(w/n+.06,2.41,.262),p.alu)
    for k in range(21):
        a.box((0,-2.461,5.16+k*.61),(w+.14,.26,.115),p.louvers)
    for side in (-1,1):
        a.box((side*w/2,-1.11,8.97),(.327,2.54,17.91),p.edge)
    a.text('AI 原点社区',(0,-3.157,3.991),.532,p.sign,width=5.51,depth=.081)


def _lane_fittings(s,d,p):
    """Small objects inside the eight restaurant bays on Xingguang Avenue.

    Work within the actual door, sill, counter and ceiling offsets of _shops.
    The merchandise and colours are visual estimates, not a tenant directory.
    """
    layout=('酸汤米粉','小火锅','京味小炒','江南菜','牛肉面','涮肉','手冲咖啡','今日上新')
    b=s.batch('星光大道  06B  /  counters, menus and window fittings').local(d.origin,d.a)
    for i,title in enumerate(layout):
        shop=b.local(((i-3.5)*65.87/8,0,.152))
        door=1 if i%2 else -1
        dx=65.87*.242/8
        window=shop.local((-door*dx,0,0))
        entry=shop.local((door*dx,0,0))
        shade=(p.louvers,p.orange,p.coal,p.shops,p.darkblue,p.grape,p.louvers,p.shops)[i]
        # Transom extrusion, window vinyl held by the glass, and the entry mat.
        for frame in (window,entry):
            frame.box((0,-.04,.079),(3.931,.277,.044),p.silver)
            for z in (1.064,1.155):
                for side in (-1,1):
                    frame.box((.991*side,-.02,z),(1.886,.012,.025),shade)
            frame.box((0,-.097,3.26),(3.957,.197,.086),p.edge)
        entry.box((0,-.563,.008),(2.238,.699,.023),p.coal if i%2 else p.orange)
        for j in range(9):
            entry.box((0,-.851+j*.069,.023),(2.108,.015,.008),p.interior)
        for side in (-1,1):
            entry.box((side*.184,-.244,1.395),(.114,.02,.167),p.white)
            entry.text('推' if side<0 else '拉',(side*.184,-.257,1.406),.067,p.ink,width=.066,depth=.006)
            # A drawer and a menu to each side of the clear entry opening.
            u=entry.local((side*1.59,.606,.054))
            u.box((0,0,.45),(.502,.54,.854),shade)
            u.box((0,.01,.883),(.57,.6,.055),p.linen)
            u.box((0,.02,1.18),(.24,.277,.499),p.interior)
            u.box((0,-.163,1.204),(.191,.106,.273),p.frost)
            u.box((0,-.22,1.23),(.111,.009,.079),p.honey)
            u.box((0,.021,1.948),(.581,.079,.93),shade)
            u.box((0,-.026,1.948),(.495,.02,.874),p.ow3)
            u.text(title,(0,-.047,2.185),.074,p.ink,width=.422,depth=.011)
            for k in range(4):
                u.box((-.045,-.044,2.062-k*.077),(.21+.025*((i+k)%3),.01,.021),p.louvers)
                u.box((.176,-.044,2.062-k*.077),(.055,.01,.024),shade)
            u.box((0,-.047,1.631),(.391,.018,.077),shade)
            # Paired hanging rails fix the frame to the soffit.
            for x in (-.214,.214):u.cyl((x,.024,2.403),(x,.024,3.219),.009,p.dark,5)
            for y in (.83,1.56):
                entry.cyl((1.37*side,y,2.425),(1.37*side,y,3.306),.013,p.edge,6)
                entry.cyl((1.37*side,y,2.39),(1.37*side,y,2.66),.135,p.honey if i%3 else p.led,12,.095)
        # Service counter, illuminated kickboard and stack of cups.
        for u in range(13):
            window.box(((u-6)*.197,.927,.518),(.119,.047,.884),shade if u%3 else p.louvers)
        window.box((0,.886,.194),(2.56,.06,.043),p.warm)
        window.box((0,.846,.694),(1.041,.111,.342),p.black)
        window.text(title,(0,.776,.697),.119,p.milk,width=.883,depth=.017)
        for k in range(7):
            x=.397+(k%3)*.183
            y=1.032+.146*(k//3)
            h=1.167
            for j in range(3+(k+i)%4):
                window.cyl((x,y,h),(x,y,h+.09),.049,p.white if i%2 else p.gold,9,.061)
                h+=.024
            window.cyl((x,y,h+.07),(x,y,h+.088),.066,p.dark,10)
        # Screens, steel rail and bottles on a shallow glass shelf.
        window.box((-.936,1.065,1.192),(.411,.261,.063),p.dark)
        window.box((-.936,1.103,1.343),(.058,.059,.23),p.silver)
        window.box((-.936,1.068,1.575),(.501,.062,.312),p.dark)
        window.box((-.936,1.033,1.575),(.451,.013,.266),p.led2)
        window.box((0,1.846,1.684),(2.667,.324,.053),p.louvers)
        for j in range(12):
            x=(j-5.5)*.21
            h=1.707
            mat=(p.orange,p.shops,p.linen,p.dark,p.louvers,p.grape)[(i+j//2)%6]
            window.cyl((x,1.825,h),(x,1.825,h+.213),.058,mat,7)
            window.cyl((x,1.825,h+.2),(x,1.825,h+.292),.027,mat,7)
            window.cyl((x,1.825,h+.071),(x,1.825,h+.161),.061,p.linen,8)
        # Door hours on a metal blade, flush with the window stile.
        frame=entry.local((door*1.858,-.105,1.776))
        frame.box((0,0,0),(.334,.068,.496),shade)
        frame.text('营业中',(0,-.043,.093),.073,p.white,width=.252,depth=.009)
        frame.text('10 – 22',(0,-.043,-.081),.057,p.linen,width=.247,depth=.008)


def _genesis(s,p,osm):
    """East return and pedestrian arcade into the AI community's northern campus frontage."""
    for way in (674479410,1340828676,1145843681,760873814,760873815,993287084):
        s.skip(way)
    s.block([(-331.1,114),(-278.5,83),(-227.5,82),(-228.8,145),(-318,151),(-332,133)])
    b=s.batch('星光大道  06  /  east return, arcade & kiosks')
    c=b.local((-233.60,32.55,0),pi/2+.031)
    c.box((0,1.75,8.41),(66.9,3.83,16.65),p.shell)
    for i in range(4):
        z=i*4.03+4.66
        c.box((0,-1.05,z),(66.84,2.11,.375),p.alu)
        if i<3:
            for j in range(22):
                x=(j-10.5)*3.
                _reveal(c.local((x,-1.82,z+.185)),p,3.0,3.57,1735+i*619+j*841,9780+i*317+j//2,i==0)
                _panel(c,x,-1.862,z+1.98,2.91,3.57,p.g7)
                c.box((x-1.49,-1.89,z+2.01),(.091,.123,3.98),p.edge)
            for k in range(4):
                c.box((0,-2.09,z+.44+k*.96),(66.94,.43,.088),p.alu)
    for sign in (-1,1):c.box((sign*33.22,-1.08,8.41),(.45,1.89,16.61),p.shell)
    d=c.local((0,-3.21,0))
    lane=SimpleNamespace(**vars(p))
    lane.rc, lane.ow, lane.milk, lane.warm=p.ow2,p.ow4,p.sign,p.honey
    lane.display=p.oc
    _shops(d,lane,('贵凤凰','呷哺呷哺','新京菜','醉爱','东方宫','火锅','咖啡馆','星光大道'),65.87)
    _lane_fittings(s,d,p)
    # Recessed storefront light sources below the eight projecting cornices.
    for i in range(8):
        x=(i-3.5)*65.87/8
        shop=d.local((x,0,.152))
        door=1 if i%2 else -1
        dx=65.87*.242/8
        # Timber and frosted-glass door reveals and small warm-white pendants.
        # These are entirely behind the existing glass and projecting fascia.
        v=shop.local((door*dx,.0,.0))
        v.box((0,2.079,1.414),(2.62,.132,2.754),p.louvers if i%3 else p.edge)
        for sign in (-1,1):
            _panel(v,sign*.614,2.002,1.452,1.189,2.564,p.ow3 if i%2 else p.ow4)
            v.box((sign*1.246,1.943,1.45),(.032,.093,2.535),p.display)
        panel=shop.local((-door*dx,.0,.0))
        for k in (-1,0,1):
            xk=.873*k
            drop=2.41+.124*((k+i)%3)
            panel.cyl((xk,.671,drop),(xk,.671,3.31),.015,p.edge,6)
            panel.cyl((xk,.671,drop-.099),(xk,.671,drop+.134),.144,p.louvers if i%3 else p.dark,10,.069)
            panel.cyl((xk,.671,drop-.132),(xk,.671,drop-.094),.123,p.honey,10)
        if i in (0,2,3,5,7):
            panel.box((door*1.41,.551,1.697),(.596,.107,1.096),p.coal)
            _panel(panel,door*1.41,.488,1.698,.521,1.006,p.ow)
            for j in range(4):
                _panel(panel,door*1.41,.478,1.876-.115*j,.375-.037*j,.037,p.louvers)
            panel.box((door*1.41,.572,.628),(.061,.091,1.161),p.edge)
        for sign in (-1,1):
            d.box((x+sign*1.706,-.474,3.659),(.381,.142,.116),p.edge)
            d.box((x+sign*1.706,-.479,3.592),(.341,.128,.027),p.milk)
        tint=('#ffcd8d','#ffdeb6','#ffdfb9','#ffcc8b')[i%4]
        s.light('星光大道 • 商业檐口',d.xyz((x,-.525,3.507)),tint,154 if i%3 else 202,.56,
                'SPOT',d.xyz((x,-2.15,.143)),2.08)
    # Clockwise concave tower completion on the east, as visible above the shopfront.
    q=[(-237.18,6.43),(-235.02,37.0),(-237.05,67.61),(-256.04,66.60),(-263.51,38.6),(-250.09,7.22)]
    b.prism(q,.0,13.55,p.sill)
    _,e,w=next(_walk(b,q[2:4]))
    for j in range(3):
        z=.15+j*4.44
        for k in range(6):
            x=(k-2.5)*w/6
            _reveal(e.local((x,-1.67,z+.32)),p,w/6,3.83,5372+k*173+j*387,17368+j*144+k//3,j==0,1.43)
            _panel(e,x,-1.74,z+2.30,w/6-.089,3.84,p.g7)
            e.box((x-w/12,-1.75,z+2.25),(.122,.142,4.27),p.alu)
        e.box((0,-.91,z+.156),(w,2.13,.377),p.edge)
        e.box((0,-1.8,z+3.16),(w,.149,.107),p.alu)
    e.box((0,-.81,13.41),(w,2.21,.357),p.alu)
    for i in (-1,1):
        for j in range(6):
            _roof_unit(c,p,j*9.45-22.9,1.10+i*1.02,16.79,3.20,1.15,.83)
    # Narrow retail street. Maintain the lane from the Chengfu Road path, past F and west toward C.
    q=[(-238,-19),(-216.32,-17),(-219.5,136),(-230.08,146.01),(-265.31,148.68),
       (-268.34,140.49),(-239.11,135.59),(-233.43,125.40)]
    b.prism(q,-.056,.142,p.walk)
    for j in range(18):
        y=-6.8+j*7.88
        x=-221.7-.024*y
        c=b.local((x,y,.143),.034)
        if j not in (0,1,9,10,11,15):
            _plant(s,c,p,.0,0,1.86,4.63,.0,.33,1,False)
            c.box((-1.26,.0,.55),(.46,3.12,.113),p.louvers)
            for k in (-1,1):c.box((-1.26,k*1.27,.29),(.36,.11,.55),p.edge)
        if j%2==0:
            c.cyl((-1.44,2.89,0),(-1.44,2.89,4.38),.067,p.edge,9)
            c.box((-1.86,2.89,4.38),(.97,.144,.17),p.alu)
            c.box((-1.87,2.89,4.28),(.87,.11,.044),p.milk)
            c.box((-1.482,2.89,4.185),(.144,.183,.252),p.edge)
            c.cyl((-1.44,2.89,.01),(-1.44,2.89,.43),.128,p.edge,10,.089)
            s.light('星光大道 • 路灯',c.xyz((-1.905,2.89,4.128)),'#ffdfb7',159,.29,
                    'SPOT',c.xyz((-3.166,2.89,.021)),2.199)
            c.box((-1.44,2.89,3.09),(.08,.77,1.53),p.darkblue)
            c.text('AI',(-1.501,2.89,3.36),.29,p.ice,-pi/2,.54)
    _booth(s,b,p)
    # Low-rise labs and their exterior timber louvers, captured from the west carriageway.
    b=s.batch('原点社区  07  /  Xingguang Avenue lab buildings')
    for way,H,f in ((674479410,18.11,4),(1340828676,20.15,5)):
        q=_ccw(osm[way])
        s.block(q,.38)
        _faceted(b,p,q,H,f,p.edge,p.g2,'louvre',gap=4.41)
        if way==674479410:_lab_facing(s,b,p,q)
        for j in range(3):
            x,y=(-316.4,146.9+8.67*j) if way==674479410 else (-276.1+11.29*j,103.7)
            _roof_unit(b,p,x,y,H+.15)
    _west_arcade(s,p)
    q=_ccw(osm[1145843681])
    s.block(q,.4)
    # Approximate northern academic block with an open interior courtyard, based on the aerial footprint.
    c=b.local((-241.53,189.40,0),.047)
    q=[(-19.8,-28.63),(18.87,-28.63),(18.87,-15.47),(-8.40,-15.47),(-8.40,18.24),
       (15.61,18.24),(15.61,30.16),(-17.97,30.16),(-17.97,25.14),(-19.80,25.14)]
    _faceted(c,p,q,23.02,5,p.shell,p.g2,'frit',gap=3.52)
    c.box((0,-29.47,4.70),(20.81,4.23,.36),p.alu)
    for i in range(5):
        _lobby(c.local(((i-2)*3.60,-29.11,0)),p,3.53,4.27,.17,i in (1,2,3))
    c.text('清华大学人工智能学院',(.0,-30.16,5.61),.89,p.milk,width=13.65,depth=.093)
    for i in range(4):_roof_unit(c,p,-12,-12+i*8.,23.16,3.88,2.14,1.55)
    for i in range(4):
        _plant(s,c,p,-16.5+i*11.0,-33.27,6.46,2.06,.13,.27,1)
    for j in range(8):
        x=-331.6+.04*j
        s.tree((x,121.2+j*10.15,.08),6.88+.47*(j%4))
    for i in range(4):
        _plant(s,b,p,-232.41,98.45+8.47*i,2.20,4.63,.143,.26,0)


def _sohu(s,p,osm):
    """Sohu Internet Plaza. The projecting south volume and metal fins face Chengfu Road."""
    s.skip(33457774)
    b=s.batch('搜狐网络大厦  14  /  Sohu Internet Plaza')
    q=_ccw(osm[33457774])
    b.prism([(-454.0,-36.15),(-402.1,-34.04),(-401.14,42.49),(-405.06,86.28),(-454.82,88.70)],-.060,.145,p.walk)
    s.block(q,1.93)
    _faceted(b,p,q,56.42,13,p.edge,p.g2,'frit',gap=3.29)
    b.prism(q,56.52,57.01,p.roof)
    # Overhang, air-handling equipment, raised louvre screen.
    c=b.local((-431.83,41.84,0),.028)
    c.box((-1.7,0,57.50),(18.6,57.20,1.17),p.alu)
    c.box((-1.7,0,58.25),(18.9,57.45,.36),p.sill)
    for j in range(8):
        _roof_unit(c,p,-6.45,-22.+6.37*j,58.43,4.2,3.12,1.09)
        _roof_unit(c,p,2.44,-22.+6.37*j,58.43,5.18,3.82,1.04)
    # Unitised glazing, horizontal shades reduced at the middle and broadening near corners.
    d=b.local((-411.84,50.08,.0),pi/2+.028)
    for k in range(13):
        z=4.34*k
        for j in (-1,1):
            d.box((j*22.60,-.68,z+4.27),(9.95,1.67,.201),p.alu)
            d.box((j*22.60,-.82,z+4.39),(10.13,1.91,.088),p.edge)
        if k>1:
            for j in range(3):d.box((0,-.43,z+1.12*j+.92),(34.21,.57,.096),p.alu)
    for k in range(-6,7):
        d.box((k*3.22,-.38,33),(.135,.33,46.2),p.silver)
    for k in range(6):
        d.box((0,-.88,54.3+.68*k),(54.32,1.28,.08),p.alu)
    _shops(d.local((-.16,-1.14,0)),p,('星巴克','中信银行','HSBC 汇丰银行','7-Eleven'),52.96)
    # Three-storey stepped entrance volume with corner glazing and blade canopy.
    c=b.local((-426.63,4.83,0),.027)
    c.box((0,-.65,28.95),(15.93,9.11,58.00),p.g3)
    for sign in (-1,1):
        d=c.local((sign*7.97,.88,0),sign*pi/2)
        for f in range(13):
            for k in range(5):_panel(d,(k-2)*1.78,-.052,2.59+4.30*f,1.72,3.99,p.g)
            d.box((0,-.21,4.40+4.28*f),(9.38,.44,.23),p.edge)
    for i in range(13):
        for k in range(9):
            _panel(c,(k-4)*1.74,-5.26,2.75+4.32*i,1.68,4.19,p.g2)
        c.box((0,-5.42,4.84+4.32*i),(16.24,.48,.201),p.alu)
        c.box((0,-5.43,5.03+4.32*i),(16.38,.58,.12),p.edge)
    c.box((0,-.67,58.1),(20.86,17.22,.66),p.alu)
    c.box((0,-.67,58.51),(21.04,17.43,.181),p.edge)
    c.box((0,-6.65,43.28),(11.32,3.22,.46),p.alu)
    for j in range(3):_lobby(c.local(((j-1)*4.25,-5.60,.0)),p,4.23,4.40,.163,j==1)
    c.box((0,-6.63,4.91),(14.48,5.22,.41),p.alu)
    c.box((0,-6.77,5.18),(14.97,5.55,.15),p.coal)
    c.text('搜狐网络大厦',(0,-9.62,5.24),.49,p.milk,width=6.38,depth=.06)
    # Free-standing glass directory at the southeast corner.
    c=b.local((-414.76,-11.14,.0),.50)
    _block(s,c,10.67,5.15,pad=.67)
    c.box((0,0,.51),(4.49,3.66,1.44),p.coal)
    for sign in (-1,1):
        c.box((sign*1.84,0,6.04),(.127,2.06,10.24),p.alu)
        c.box((0,sign*.764,6.06),(3.77,.086,10.22),p.g6)
    for i,t in enumerate('清华科技园'):
        c.text(t,(-.82,-.96,8.42-i*1.45),1.23,p.milk,width=1.04,depth=.13)
    for i,t in enumerate('TusPark'):
        c.text(t,(.76,-.93,10.16-i*1.122),.877,p.milk,width=.81,depth=.115)
    c=b.local((-426.9,-31.91,0),.035)
    for j in range(6):
        _plant(s,c,p,-20.63+j*7.29,1.66,6.95,2.06,.149,.37,1)
    for k in range(6):
        _plant(s,b,p,-405.82-.23*k,22.8+10.3*k,2.33,8.95,.149,.42,1)
    for j in range(6):s.car(c.xyz((-18.80+3.07*j,8.36,.147)),pi/2+.035)

def _unis(s,p,osm):
    """The rounded south wing and stepped north wing share an east-side forecourt."""
    for way in (226753088,226753170):
        s.skip(way)
        s.block(osm[way],1.07)
    b=s.batch('紫光大厦  15  /  UNIS & north arcade')
    # Interior drive and pavement following the chamfered entrance to Zhongguancun East Road.
    deck=[(-465.31,181.55),(-446.81,178.99),(-437.68,180.5),(-431.49,177.09),
          (-399.32,208.35),(-400.42,268.75),(-463.78,267.84)]
    b.prism(deck,-.045,.147,p.pave)
    s.block(deck,.2)
    # The measured outline has a rounded quadrant at the southwest end.
    arc=_ellipse(-455.80,216.02,30.58,30.22,23,.03,-pi/2,.0)
    cap=38.81
    core=arc+[(-425.37,217.81),(-457.47,217.11),(-456.87,185.65)]
    b.prism(core,-.052,cap,p.shell)
    for j in range(9):
        z=.16+j*4.29
        _strip(b,arc,z+.52,z+3.29,p.edge,.132,-.041)
        _strip(b,arc,z+.47,z+.59,p.alu,.46,-.39)
        _strip(b,arc,z+3.19,z+3.28,p.alu,.46,-.39)
        _strip(b,arc,z+3.34,z+4.65,p.shell,.19,-.118)
        bays=_occupancies((j,'unis'),len(arc))
        for i,c,w in _walk(b,arc):
            _panel(c,0,-.094,z+1.87,w-.064,2.55,p.g2,tint=bays[i])
            c.box((-w/2,-.117,z+1.82),(.069,.138,2.64),p.edge)
            if j==0 and 5<=i<=15:
                _lobby(c.local((0,-.27,.0)),p,w+.015,3.69,.17,8<=i<=11)
            if j==1 and 5<=i<=15:
                c.box((0,-.34,z+1.28),(w+.144,.51,2.54),p.orange)
                if 7<=i<=14:
                    chars='招商银行'
                    if i%2==1:c.text(chars[(i-7)//2],(0,-.663,z+1.28),1.13,p.milk,width=1.21,depth=.077)
    for i,c,w in _walk(b,core[len(arc)-1:]):
        if w<5:continue
        for j in range(9):
            for k in range(9):
                _panel(c,(k-4)*w/9,-.026,2.03+4.29*j,w/9-.13,2.56,p.g)
            c.box((0,-.18,3.55+4.29*j),(w,.43,.10),p.alu)
    # Double staggered barrel of open aluminium blades above the uppermost ribbon.
    for j in range(9):
        _strip(b,arc,38.88+.37*j,39.01+.37*j,p.alu,.34,-.15)
    for i,c,w in _walk(b,arc):
        c.box((-w/2,-.047,40.35),(.085,.297,3.31),p.alu)
    for i in (0,5,12,22):
        x,y=arc[i]
        b.cyl((x,y,38.68),(x,y,42.85),.046,p.silver,7,.024)
    for i in range(3):_roof_unit(b,p,-450.83+6.05*i,210.77,cap+.022,3.91,2.87,1.31)
    # Lower-height infill and the hotel wing are set behind the corner.
    bridge=b.local((-445.3,229.22,.0),.024)
    _faceted(bridge,p,_rect(23.73,25.62),32.11,8,p.edge,p.g2,'frit',gap=4.11)
    for j in range(8):
        _plant(s,bridge,p,16.13+j*2.21,-8.64,2.05,1.48,.15,.31,0,False)
    c=b.local((-434.57,253.25,.0),.021)
    q=[(-23.63,-14.28),(8.18,-14.28),(8.18,-8.05),(23.01,-8.05),
       (23.01,13.47),(-23.63,13.47)]
    _faceted(c,p,q,32.77,8,p.shell,p.g,'band',gap=3.63)
    for i in range(5):
        x=-23.2+i*7.62
        c.box((x,-14.61,16.89),(.38,.76,33.54),p.shell)
    for j in range(3):
        _roof_unit(c,p,-13+j*11.64,3.42,32.92,5.12,3.54,1.79)
    f=c.local((24.21,7.63,0),pi/2)
    f.box((0,.91,24.85),(8.32,1.89,15.16),p.g3)
    f.text('UNIS',(0,-.12,30.37),1.72,p.milk,width=6.22,depth=.12)
    for j in range(4):f.box((0,-.35,18.23+j*3.81),(8.39,1.28,.158),p.alu)
    c=b.local((-419.85,238.36,.0),pi/2+.024)
    c.box((0,1.31,5.76),(31.92,16.62,11.57),p.coal)
    for j in range(5):
        x=(j-2)*6.17
        c.box((x,-7.19,8.27),(5.33,.68,6.33),p.ash2)
        c.box((x,-7.55,8.31),(5.11,.057,5.98),p.g5)
        for i in range(9):
            c.box((x,-7.69,5.59+i*.404),(5.06,.29,.092),p.alu)
        c.box((x,-7.73,8.41),(.16,.18,6.11),p.shell)
        _lobby(c.local((x,-7.32,.0)),p,6.04,4.19,.18,j%2==0)
    c.box((0,-7.13,4.72),(32.07,2.03,.46),p.sill)
    # Drive-up hotel entrance and an off-street parking aisle.
    c=b.local((-432.06,228.54,.0),pi/2+.012)
    for i in (-1,1):
        c.box((i*5.85,-3.02,2.46),(.46,.67,4.90),p.alu)
        _lobby(c.local((i*2.98,-.43,.0)),p,5.80,4.67,.163,True)
    c.box((0,-2.07,5.04),(13.64,5.58,.43),p.alu)
    c.text('紫光大厦',(0,-4.91,5.11),.61,p.milk,width=4.78,depth=.066)
    for k in range(5):
        pos=(-407.91-k*.068,230.84+k*4.83,.149)
        s.car(pos,pi-.10*k)
    for j in range(4):
        _plant(s,b,p,-403.18-.075*j,212.9+j*13.77,1.83,6.47,.149,.31,1)
    # Ground-floor commercial arcade south of the campus visitor gate.
    q=_ccw(osm[226753170])
    _faceted(b,p,q,18.74,5,p.alu,p.g2,'band',gap=4.15)
    c=b.local((-437.47,290.14,0),.035)
    c.box((0,-2.62,.034),(69.38,10.98,.23),p.walk)
    _shops(c.local((9.8,-1.16,0)),p,('中国联通','咖啡厅','便利店'),43.65)
    for j in range(6):
        _roof_unit(c,p,-24.38+j*9.21,7.,18.88,4.78,3.21,1.45)
        if j>=2:_plant(s,c,p,-28.07+j*11.1,-5.65,4.95,1.94,.152,.37,1)
    for j in range(5):
        s.car(c.xyz((-30.54+j*3.11,-2.99,.158)),pi/2+.035)


def _innov(s,p,osm):
    """Twin light-coloured office slabs and a high glazed lobby on the north edge of the park."""
    s.skip(105276040)
    s.block(osm[105276040],.7)
    b=s.batch('创新大厦  16  /  twin slabs & portico').local((-553.83,284.55,0),.0291)
    b.box((0,-17.57,.04),(121.93,42.21,.216),p.pave)
    # The two pale office blocks carry paired punched windows with recessed vertical returns.
    for i in (-1,1):
        c=b.local((i*37.16,3.66,0))
        _faceted(c,p,_rect(36.76,43.12),59.64,14,p.slab,p.g,'grid',gap=3.18)
        c.box((-i*15.02,-21.62,29.98),(6.33,1.27,59.79),p.g3)
        c.box((-i*16.22,-22.14,30.34),(4.23,1.47,60.11),p.slab)
        for j in range(14):
            _panel(c,-i*12.08,-22.32,j*4.26+2.07,2.34,4.13,p.g2)
            c.box((-i*12.08,-22.43,j*4.26+.03),(2.64,.57,.135),p.alu)
        c.box((0,5.09,60.63),(24.12,8.84,1.82),p.shell)
        for j in range(4):
            _roof_unit(c,p,-8.7+j*5.88,4.69,61.54,4.15,3.65,1.18)
            _roof_unit(c,p,-7.9+j*5.37,-8.72,59.80,3.88,3.04,1.42)
        # Stepped side and front annexes, ground to upper lobby.
        d=c.local((i*20.53,4.69,.0))
        _faceted(d,p,_rect(8.76,31.05),18.39,4,p.edge,p.g2,'glass')
        c.box((-i*1.50,-20.28,8.12),(29.28,10.41,16.24),p.g3)
        for j in range(13):
            x=-i*1.5+(j-6)*2.22
            for k in range(4):_panel(c,x,-25.55,k*3.97+2.12,2.10,3.83,p.g2)
            c.box((x-1.096,-25.63,8.1),(.117,.24,16.13),p.alu)
    c=b.local((0,1.18,0))
    _faceted(c,p,_rect(35.87,36.78),31.82,7,p.slab,p.g,'band',gap=3.56)
    c.box((0,-24.23,8.91),(79.64,8.43,17.56),p.g3)
    for j in range(31):
        x=(j-15)*2.55
        for k in range(4):_panel(c,x,-28.52,k*4.36+2.19,2.47,4.26,p.g4 if k==0 else p.g2)
        c.box((x-1.26,-28.61,8.92),(.088,.24,17.61),p.alu)
    # Deep portico and freestanding steel colonnade.
    c.box((0,-27.61,17.74),(96.62,11.06,1.16),p.slab)
    c.box((0,-27.69,18.39),(96.91,11.23,.20),p.alu)
    for j in range(11):
        x=(j-5)*8.92
        c.cyl((x,-31.53,.11),(x,-31.53,17.62),.48,p.tube,15)
        c.cyl((x,-31.53,.13),(x,-31.53,.52),.62,p.alu,16,.57)
        if 2<=j<=7:
            for k in range(25):c.box((x+4.47,-28.94,6.9+.396*k),(8.67,.44,.128),p.alu)
    for j in range(6):
        c.box((0,-35.14+j*.39,.198+.085*j),(27.11,.408,.186+.17*j),p.slab)
    c.box((0,-30.93,.604),(27.27,4.52,1.09),p.slab)
    for j in (-1,1):
        for k in range(6):
            c.box((j*(8.71+k*.21),-33.94,.94),(.17,2.91,1.51),p.ash2)
        _plant(s,c,p,j*38.60,-35.71,28.63,2.77,.148,.31,4)
        c.box((j*13.44,-32.35,3.54),(.48,1.04,4.92),p.alu)
    for j in range(5):
        _lobby(c.local(((j-2)*4.36,-29.06,.0)),p,4.21,4.61,1.15,j in (1,2,3))
    c.box((0,-32.39,6.08),(29.82,8.20,.28),p.g6)
    for i in range(12):
        c.box(((i-5.5)*2.68,-32.39,6.19),(.141,8.41,.191),p.alu)
    c.box((0,-36.48,6.07),(30.02,.23,.38),p.alu)
    c.text('创新大厦',(0,-36.64,6.14),.67,p.milk,width=5.48,depth=.057)
    for i in (-1,1):
        for j in range(3):
            s.car(c.xyz((i*(16.07+3.09*j),-35.49,.15)),pi/2+.0291)


def _west(s,p,osm):
    """West edge of TusPark. Preserve the L and T plans along both service roads."""
    office_data=(
        (105276039,'威盛',46.67,11,p.sand,p.g,'grid',(-650.97,-18.15),.024),
        (84733862,'科建大厦',44.33,11,p.shell,p.g2,'band',(-651.77,79.21),.026),
        (158134860,'立业大厦',44.24,11,p.slab,p.g,'frit',(-649.81,148.38),.033),
        (164902852,'创业大厦',44.14,11,p.slab,p.g2,'band',(-650.17,214.85),.026))
    for way,name,H,n,wall,glass,style,entrance,angle in office_data:
        s.skip(way)
        s.block(osm[way],1.13)
        b=s.batch(name+'  /  TusPark west edge')
        if way==84733862:
            q=osm[way]
            shoulder=(q[0][0]+.585*(q[5][0]-q[0][0]),q[0][1]+.585*(q[5][1]-q[0][1]))
            _faceted(b,p,[q[3],q[4],q[5],shoulder],H,n,wall,glass,style,gap=3.38)
            _faceted(b,p,[q[0],q[1],q[2],shoulder],24.91,6,p.slab,p.g2,'band',gap=3.10,shared=shoulder)
        else:
            _faceted(b,p,osm[way],H,n,wall,glass,style,gap=3.48)
        f=b.local((*entrance,0),angle)
        if way==105276039:
            f.box((-1.77,4.63,.018),(56.66,59.87,.259),p.pave)
            f.box((-1.77,.0,4.72),(38.37,2.68,9.21),p.sand)
            _shops(f.local((-6.24,-1.81,0)),p,('咖啡厅','威盛'),18.54)
            for j in range(4):
                x=3.41+j*3.22
                f.box((x,-.612,25.56),(2.63,.78,41.57),p.g3)
                for k in range(10):
                    _panel(f,x,-1.06,6.65+k*4.23,2.58,3.54,p.g)
                    f.box((x,-1.12,4.69+k*4.23),(3.23,.61,.56),p.sand)
                f.box((x-1.57,-1.02,25.25),(.55,1.61,42.80),p.sand)
            for i in range(14):
                x=(i-7)*2.67
                f.box((x,-.83,43.26),(.43,1.82,8.97),p.sand)
            f.box((-1.34,-.83,47.66),(35.36,1.82,.45),p.sand)
            for i in range(4):
                x=3.22+i*3.16
                _panel(f,x,-1.53,2.42,2.81,4.11,p.g5)
                f.box((x,-1.62,3.91),(2.82,.19,.156),p.alu)
            f.text('VIA  威盛' ,(-10.07,-1.81,43.54),1.67,p.darkblue,width=12.14,depth=.203)
            for i in range(4):
                _plant(s,f,p,-17.61+11.42*i,-17.88,10.11,2.79,.15,.29,2)
            for i in range(6):
                s.car(f.xyz((-19.14+3.31*i,-9.19,.15)),angle+pi/2)
            for i in range(3):_roof_unit(f,p,-14.65+7.53*i,18.46,H+.15,6.12,3.25,1.37)
            c=f.local((23.43,17.11,.0),pi/2)
            _lobby(c.local((0,-.96,0)),p,8.76,4.31,.17,True)
            c.box((0,-1.16,4.69),(10.32,3.49,.39),p.alu)
            continue
        # Paired terminal wings with steel-and-glass entry and sheltered forecourt.
        f.box((-.37,-1.26,.044),(27.15,5.31,.21),p.pave)
        for j in (-1,1):
            _lobby(f.local((j*2.69,-.62,0)),p,5.36,4.,.155,True)
            f.cyl((j*5.7,-2.13,.12),(j*5.7,-2.13,4.31),.163,p.alu,9)
        f.box((0,-1.62,4.43),(13.46,4.68,.36),p.alu)
        f.text('HICOFFEE' if way==84733862 else name,(0,-4.03,4.47),.54,p.milk,width=5.36,depth=.076)
        if way==84733862:
            # The southern return is lower, framed in dark steel and a projecting roof visor.
            for x in (-5.,0,5.):
                _roof_unit(f,p,x,10.46,H+1.42,3.90,2.68,1.25)
            f.box((-9.12,8.84,H+.94),(48.72,22.22,.56),p.alu)
            f.box((-8.76,8.45,H+1.32),(48.77,22.41,.20),p.shell)
            f.box((-23.73,-12.87,25.30),(20.41,27.71,.52),p.slab)
            f.box((-23.73,-12.89,25.64),(20.73,28.03,.15),p.alu)
            for j in range(6):
                f.box((-14.42,-24.81+4.72*j,22.73),(.23,.26,5.41),p.alu)
            for j in range(7):f.box((-23.29,-24.43+j*3.81,25.78),(16.86,.25,.29),p.edge)
            f.text('科建大厦',(7.11,-.49,42.69),1.07,p.ink,width=6.15,depth=.139)
            _plant(s,f,p,18.91,9.31,3.22,16.24,.02,.33,2)
        else:
            # Pale granite surrounds, a darker recessed corner and pairs of punched lights at every floor.
            d=f.local((14.23,10.17,0),pi/2)
            d.box((0,-.32,H/2),(20.36,1.09,H),p.shell)
            d.box((-4.46,-.92,19.83),(10.32,.17,39.64),p.edge)
            for k in range(10):
                z=2.09+k*4.
                for j in range(4):_panel(d,-4.49+(j-1.5)*2.49,-1.05,z,2.41,3.74,p.g2)
                d.box((-4.47,-1.22,z+1.72),(10.49,.59,.21),p.slab)
                if k!=8:
                    _panel(d,5.37,-.94,z,6.36,2.23,p.g)
                    d.box((5.37,-1.02,z),(.11,.23,2.24),p.alu)
            d.cyl((4.58,-.92,38.41),(4.58,-1.12,38.41),1.32,p.darkblue,16)
            d.text(name,(-1.71,-1.13,42.01),1.13,p.darkblue,width=7.44,depth=.127)
            f.box((-10.88,11.56,H+.88),(31.53,10.11,1.52),p.alu)
            for j in range(3):_roof_unit(f,p,-18.56+j*7.34,11.56,H+1.64,5.22,2.14,1.41)
            _plant(s,f,p,18.78,9.62,2.92,18.19,.05,.34,3)
            for j in range(6):s.car(f.xyz((-11.89+4.86*j,-10.54,.021)),angle+pi/2)
            for j in range(3):_plant(s,f,p,-9.03+j*9.,-15.43,8.54,1.66,.046,.29,1)


def _fence(b,p,start,end,z=.16,h=.91,dark=False):
    """Freestanding steel picket rail with rounded upper channels."""
    d=dist(start,end)
    if d<.5:return
    q=b.local((*start,z),atan2(end[1]-start[1],end[0]-start[0]))
    n=max(1,round(d/2.06))
    m=p.edge if dark else p.white
    for i in range(n+1):
        x=i*d/n
        q.box((x,.0,h*.50),(.062,.068,h),m)
        if i%2==0:q.box((x,0,.068),(.21,.32,.13),p.ash2)
        q.box((x,0,h-.026),(.082,.083,.061),m)
    for a in (.16,h-.18):q.box((d*.5,0,a),(d+.03,.043,.039),m)
    for j in range(n*7):
        x=(j+.5)*d/(n*7)
        q.box((x,0,h*.514),(.027,.033,h-.229),m)


def _parking(s,b,p,x,y,z,angle,occupied=True):
    """One numbered-width bay in local metres. The car library uses +X as its heading."""
    c=b.local((x,y,z),angle)
    for j in (-1,1):
        c.box((0,j*1.294,.006),(5.01,.066,.008),p.line)
        c.box((1.75,j*.73,.061),(.156,.59,.117),p.edge)
        c.box((1.75,j*.73,.119),(.16,.29,.017),p.yellow)
    c.box((2.48,0,.008),(.066,2.52,.012),p.line)
    if occupied:s.car(c.xyz((-.18,.0,.003)),c.a)


def _apron(s,p):
    """Twin access branches. The public centreline ends at (-375.43, 233)."""
    b=s.batch('东南门  20  /  campus approach and split access lanes')
    # Northwest and northeast edges follow OSM service links 28416144 and 28440872.
    # A thin asphalt wearing course ties into the common road surface and continues
    # beneath the kerbed planter. The main traffic lane passes on either side.
    west=[(-389.93,232.88),(-391.64,243.2),(-392.26,266.4),(-393.27,293.8),
          (-394.25,318.7),(-394.79,334.68),(-394.13,340.85),(-391.47,345.12),
          (-385.19,351.17),(-380.85,355.95),(-381.73,384.22),(-385.28,469.84)]
    east=[(-360.88,232.88),(-356.13,239.39),(-351.58,249.48),(-352.16,267.89),
          (-353.86,318.45),(-354.56,335.74),(-355.74,342.13),(-359.18,346.64),
          (-364.47,351.52),(-369.00,356.21),(-369.86,384.54),(-373.28,470.24)]
    road=west+east[::-1]
    s.block(road,.18)
    b.prism(road,-.061,.014,p.asphalt)
    # Paving over the service roads stops at the mapped western and eastern entrances.
    for side,wall in ((-1,west),(1,east)):
        for i,c,w in _walk(b,wall):
            if i>=8:continue
            if i==2:
                # The transverse access road remains at grade between the busier lanes.
                gap=8.50
                begin=max(.25,274.9-wall[i][1]-gap/2)
                for x0,x1 in ((0,begin),(begin+gap,w)):
                    if x1-x0<.12:continue
                    c.box(((x0+x1-w)/2,-side*.91,.056),(x1-x0,1.84,.184),p.walk)
                    c.box(((x0+x1-w)/2,-side*.098,.078),(x1-x0,.21,.172),p.sill)
                continue
            # Leave the southeast end at grade for traffic on the diagonal approach.
            inset=4.54 if side==1 and i==0 else 0.
            c.box((inset*.5,-side*.97,.056),(w+.03-inset,1.98,.184),p.walk)
            c.box((inset*.5,-side*.124,.079),(w+.04-inset,.25,.17),p.sill)
    # Side-mounted railings and guide markings. Cars never follow a straight arrow onto the island.
    for path in ([(-389.79,236.18),(-390.97,270.57)],
                 [(-391.48,279.45),(-393.71,329.92)],
                 [(-353.37,252.81),(-354.05,271.15)],
                 [(-354.56,280.78),(-355.94,323.79)]):
        _fence(b,p,*path,.016,.79)
    for pos,end in (((-378.56,233.09),(-386.3,247.8)),((-371.43,233.12),(-357.66,248.46))):
        for i,c,w in _walk(b,[pos,end]):
            for k in range(5):c.box(((k-2)*w/5,0,.018),(w/9,.103,.005),p.line)
    # Real traffic island, including the pointed nose, asphalt aprons and white/red flexible posts.
    tip=[(-381.08,246.02),(-375.9,241.11),(-367.34,240.81),(-362.22,245.54)]
    _strip(b,tip,.015,.022,p.line,.178)
    for j in range(13):
        t=(j+.5)/13
        x=-381.32+19.69*t
        y=241.29+6.01*abs(2*t-1)**2.12
        if abs(x+371.42)<.71:continue
        c=b.local((x,y,.017),0)
        c.cyl((0,0,.0),(0,0,.115),.13,p.dark,8,.112)
        c.cyl((0,0,.09),(0,0,.77),.068,p.white,9,.057)
        for k in range(3):c.cyl((0,0,.23+k*.18),(0,0,.30+k*.18),.068,p.orange,9)
    # Zebra crossing, oriented along the real diagonal instead of perpendicular to the obsolete road.
    a=b.local((-374.15,231.7,.0),.702)
    for j in range(23):
        x=(j-11)*.944
        a.box((x,0,.023),(.44,3.98,.008),p.line)
    # Planted southern half. A 2.7 m path connects through the service crossing to the central axis.
    g=b.local((-375.47,329.60,0),.036)
    for j in (-1,1):
        _plant(s,g,p,j*5.61,-70.09,7.88,18.79,.154,.118,0,False)
        for k in range(3):
            _plant(s,g,p,j*8.46,-76+k*6.43,1.01,5.95,.404,.17,0)
        for k in range(3):
            s.tree(g.xyz((j*(5.95+.63*(k%2)),-76.02+6.38*k,.37)),8.48+k*1.16,'plane')
        _fence(g,p,(j*10.08,-79.77),(j*10.08,-58.72),.16,.85)
        _fence(g,p,(j*9.97,-80.41),(j*1.72,-81.14),.16,.85)
        # Litter bins, small entrance kiosks and grey concrete pyramids near the kerb.
        c=g.local((j*9.13,-59.47,.161),j*.048)
        c.box((0,0,.076),(1.96,2.25,.148),p.sill)
        c.box((0,0,.71),(1.61,1.85,1.19),p.louvers)
        c.box((0,0,1.83),(1.58,1.82,1.23),p.g5)
        for u in (-1,1):
            for v in (-1,1):c.box((u*.786,v*.906,1.79),(.067,.07,1.25),p.alu)
        c.box((0,0,2.56),(1.88,2.08,.24),p.alu)
        c.box((0,0,2.72),(2.03,2.24,.104),p.dark)
        for k in range(5):
            x=j*10.3
            y=-77.56+k*3.23
            g.cyl((x,y,.158),(x,y,.56),.32,p.sill,4,.109)
        for x in (j*6.53,j*7.46):
            g.box((x,-59.42,.46),(.66,.65,.82),p.edge)
            g.box((x,-59.42,.835),(.71,.70,.124),p.alu)
        c=g.local((j*11.37,-49.72,.016),0 if j>0 else pi)
        c.cyl((0,0,.01),(0,0,3.44),.045,p.alu,8)
        c.cyl((0,0,2.93),(0,-.091,2.93),.32,p.orange,28)
        c.cyl((0,-.095,2.93),(0,-.12,2.93),.262,p.white,28)
        c.text('25',(.0,-.144,2.916),.222,p.ink,width=.344)
    # Campus boulevard and cycle separators, clear of the eight piers and central sightline.
    c=b.local((-375.21,355.57,.0),.035)
    for j in (-1,1):
        c.box((j*7.71,63.26,.092),(4.16,97.72,.153),p.red)
        c.box((j*5.67,63.26,.103),(.174,97.72,.169),p.sill)
        for k in range(9):
            c.box((j*2.71,19.4+k*10.88,.024),(.084,4.87,.008),p.line)
        _fence(c,p,(j*5.72,15.10),(j*5.72,110.66),.166,.736)
    c.box((0,63.36,.021),(.121,97.92,.005),p.line)
    for k in range(7):
        c.box((0,9.54+k*1.46,.028),(.091,1.16,.009),p.line)


def _sq_lots(s,p):
    """Triangular parking courts and the low boundary wall framing the dual carriageway."""
    b=s.batch('双清路  26  /  east gate corner, parking courts and masonry fence')
    north=[(-349.49,280.80),(-341.26,279.52),(-303.91,317.67),(-321.81,337.36),(-350.81,333.04)]
    s.block(north,.17)
    b.prism(north,-.061,.123,p.walk)
    for i in range(5):
        _parking(s,b,p,-345.64,282.7+3.46*i,.125,.043,i!=1)
    for i in range(7):
        _parking(s,b,p,-344.82+3.42*i,328.68+.17*i,.125,pi/2+.033,i not in (0,5))
    for j in range(1,5):
        _plant(s,b,p,-347.82+j*8.19,277.23+8.81*j,2.10,3.86,.13,.275,1)
    # South corner. The old parking triangular court is visible on the imagery.
    triangle=[(-348.8,201.3),(-276.7,203.92),(-278.25,294.33),(-348.98,218.66)]
    s.block(triangle,.05)
    b.prism(triangle,-.047,.098,p.asphalt)
    for i in range(10):
        _parking(s,b,p,-286.69-.106*i,220.04+3.19*i,.100,pi*.01,i not in (2,6))
    for j in range(6):
        _parking(s,b,p,-311.75-.066*j,218.63+3.22*j,.100,pi+.035,j!=3)
    for j in range(5):
        _plant(s,b,p,-340.92+12.71*j,209.76,8.48,2.83,.098,.32,1)
    a=[(-350.11,198.42),(-350.21,218.93),(-323.29,248.81),(-277.62,296.42)]
    for i,c,w in _walk(b,a):
        n=max(1,round(w/6.78))
        for k in range(n):
            x=(k+.5)*w/n-w/2
            q=c.local((x,0,.0))
            q.box((0,0,.281),(w/n,.66,.784),p.beige)
            q.box((0,0,.709),(w/n,.76,.14),p.ash)
            q.box((0,0,1.363),(w/n,.11,1.41),p.edge)
            q.box((-w/(2*n),0,1.16),(.51,.68,2.32),p.ash)
            q.box((-w/(2*n),0,2.31),(.59,.76,.174),p.slab)
            q.cyl((-w/(2*n),0,2.43),(-w/(2*n),0,2.78),.171,p.milk,10,.126)
            for u in (-1,1):
                d=q.local((0,0,.0),pi if u>0 else 0)
                color=(p.led2,p.grass,p.orange,p.louvers,p.darkblue,p.led3)[(i*7+k)%6]
                d.box((0,-.11,1.37),(w/n-.77,.14,1.24),color)
                d.box((-1.58,-.19,1.64),(1.41,.039,.096),p.white)
                for t in range(3):
                    d.box((-1.15+.16*t,-.19,1.39-.16*t),(2.19+.23*t,.039,.048),p.white)
                d.cyl((1.65,-.19,1.42),(1.65,-.243,1.42),.41,p.white,16)
                d.cyl((1.65,-.254,1.42),(1.65,-.267,1.42),.27,color,16)
            if i>0:
                s.tree(c.xyz((x,-3.39,.102)),9.18+1.79*sin(k*2.34),'plane')


def _tongfang(s,p,osm):
    """The nine-storey Tongfang Building on Shuangqing Road, across from Huayuan."""
    s.skip(757866056)
    b=s.batch('双清路  27  /  同方大厦 · 清华园支行')
    q=[tuple(x) for x in osm[757866056][:-1]]
    s.block(q,1.02)
    # Punched west block. The four groups of windows on the chamfer overlook the bus stop.
    rect=[q[6],q[5],q[4],(-248.27,467.02),q[0]]
    pitch=3.73
    h=pitch*9+.16
    b.prism(rect,-.047,h,p.slab)
    for i,c,w in _walk(b,rect,True):
        n=(4,9,7,5,21)[i]
        c.box((0,-.116,.43),(w,.286,.86),p.sill)
        for j in range(9):
            z=.18+j*pitch
            qlit=_occupancies(('tf',i,j),n)
            for k in range(n):
                x=w*((k+.5)/n-.5)
                if i==0:x=w*(-.391,-.122,.094,.392)[k]
                width=2.49 if i==0 else .583*w/n
                _panel(c,x,-.045,z+1.83,width,1.81,p.g5,tint=qlit[k])
                _panel(c,x,-.061,z+2.35,width,.078,p.alu)
                _panel(c,x,-.066,z+.87,width+.18,.135,p.ash2)
                for side in (-1,1):
                    _panel(c,x+side*width*.17,-.071,z+1.83,.083,1.82,p.alu)
            for v in (.54,3.10,3.64):
                _panel(c,0,-.032,z+v,w,.047,p.ash2)
            if j in (2,7):
                c.box((0,-.126,z+3.38),(w+.11,.37,.11),p.sill)
            if i==0:
                for u in (-.271,.241):_panel(c,u*w,-.037,z+1.87,.054,pitch,p.ash2)
    _strip(b,rect,h-.12,h+.67,p.shell,.45,-.08,True)
    _strip(b,rect,h+.56,h+.74,p.alu,.65,-.18,True)
    b.prism(_inner(rect,.20,True),h-.042,h+.065,p.roof)
    c=b.local((-256.42,407.64,0),.777)
    c.box((0,0,h+1.08),(11.81,10.73,2.13),p.sill)
    c.box((0,0,h+2.24),(12.48,11.06,.27),p.slab)
    for i in (-1,1):
        for j in (-1,1):_roof_unit(c,p,i*2.88,j*2.75,h+2.37,4.27,2.89,1.38)
    # Curved east block joins to the narrower rear lot at the northern tip.
    arc=_curve((-247.52,439.51),(-216.63,436.37),(-202.64,438.81),(-182.2,466.65),29)
    north=[(-179.03,469.81),(-248.33,467.02)]
    poly=arc+north
    s.block(poly,.24)
    b.prism(_inner(arc,2.27)+[(-180.4,469.67),north[1]],-.051,h,p.g3)
    _strip(b,arc,.008,.37,p.slab,2.91,-.15)
    for f in range(9):
        z=.16+f*pitch
        sill=0 if f<3 else .85
        top=3.55 if f<3 else 2.98
        _strip(b,arc,z+top,z+pitch+.069,p.white,2.68,-.08)
        if f>=3:_strip(b,arc,z+.027,z+sill,p.slab,2.63,-.044)
        _strip(b,arc,z+top+.10,z+top+.19,p.alu,.45,-.242)
        for j,c,w in _walk(b,arc):
            if f==0 and 5<=j<=11:
                _lobby(c.local((0,-.03,.16)),p,w+.02,3.51,0,7<=j<=9)
                continue
            _panel(c,0,-.045,z+(top+sill)/2,w-.038,top-sill,p.g7)
            _reveal(c.local((0,.0,z+sill)),p,w,top-sill,77821+457*f+j*33,12143+923*f+j//4,f==0,commercial=True)
            c.box((-w/2,-.08,z+(top+sill)/2),(.077,.125,top-sill),p.edge)
            _panel(c,0,-.064,z+top-.49,w,.056,p.alu)
            _panel(c,0,-.057,z+(top+sill)/2,.063,top-sill,p.alu)
    _strip(b,arc,4.20,4.46,p.alu,1.13,-1.02)
    _strip(b,arc,4.11,4.19,p.sign,.09,-.99)
    _strip(b,arc,h-.10,h+.93,p.shell,2.65,-.25)
    b.prism(poly,h-.05,h+.16,p.roof)
    for i,c,w in _walk(b,[arc[-1]]+north+[arc[0]]):
        if i==2:continue
        n=max(1,round(w/3.78))
        c.box((0,.19,h*.5),(w,.43,h+.13),p.shell)
        for f in range(9):
            z=.16+f*pitch
            lights=_occupancies(('tfN',i,f),n)
            for j in range(n):
                x=(j+.5-n*.5)*w/n
                _panel(c,x,-.056,z+1.96,w/n*.673,1.92,p.g5,tint=lights[j])
                _panel(c,x,-.066,z+1.96,.084,1.98,p.alu)
                _panel(c,x,-.077,z+2.47,w/n*.68,.073,p.alu)
        c.box((0,.0,h+.49),(w,.42,.71),p.shell)
    a=b.local((-220.57,438.19,.157),.13)
    a.box((0,.61,4.56),(22.91,2.06,1.46),p.coal)
    a.box((0,-.29,3.85),(23.26,3.79,.27),p.alu)
    a.box((0,-1.92,3.72),(22.64,.15,.087),p.sign)
    a.text('北京银行',(0,-.49,4.56),1.09,p.ruby,width=7.66,depth=.141)
    a.text('BANK OF BEIJING',(7.40,-.48,4.47),.51,p.sign,width=5.86,depth=.107)
    for j in (-1,1):
        for x in (4.72,10.80):
            a.cyl((x*j,-1.47,.0),(x*j,-1.47,3.77),.127,p.silver,9)
            a.cyl((x*j,-1.47,.0),(x*j,-1.47,.43),.158,p.sill,9)
    for j in range(3):_roof_unit(b,p,-243.11+j*5.04,462.14,h+.165,4.32,2.65,1.62)
    for j in range(2):_roof_unit(b,p,-205.18+j*4.38,455.78,h+.165,3.82,2.26,1.41)
    # The frontage stays clear of the Shuangqing Road bicycle lane.
    lot=[(-265.72,346.7),(-182.98,434.78),(-183.88,463.5),(-248.55,446.05),(-266.71,391.72)]
    s.block(lot,.17)
    b.prism(lot,-.054,.129,p.pave)
    for i in range(6):
        _parking(s,b,p,-240.86,406.41+i*3.18,.13,pi+.035,i!=3)
    for i in range(7):
        _parking(s,b,p,-224.97+i*2.38,411.75+i*2.56,.13,-.774,i not in (2,5))
    for i in range(5):
        _parking(s,b,p,-256.71+i*2.31,380.63+i*2.36,.13,2.36,i!=2)
    for x,y in [(-258.51,361.51),(-240.26,381.82),(-228.24,393.51),(-205.91,417.77),(-193.41,430.71)]:
        _plant(s,b,p,x,y,2.17,2.47,.132,.308,1)


def _huayuan(s,p,osm):
    """Retail frontage at 88 Shuangqing Road. Service alley along the two rear sides."""
    s.skip(207890268)
    b=s.batch('双清路  28  /  华源世纪商务楼 · 华源世纪休闲广场')
    # The map gives faceted arcs. Finer circular ends follow the site photographs.
    east=_ellipse(-193.54,360.68,9.97,8.83,18,.0,0,pi)
    west=_ellipse(-237.18,310.03,13.20,10.91,20,.0,pi/2,1.5*pi)
    via=tuple(osm[207890268][8])
    q=east+[via]+west+[(-184.09,299.12)]
    s.block(q,.36)
    core=_inner(q,1.72,True)
    h=13.77
    b.prism(core,-.052,h,p.sill)
    for z,ht,mat in ((.09,.24,p.ash2),(3.62,1.13,p.sand),(4.62,.24,p.ash2),
                     (8.24,.71,p.beige),(8.88,.18,p.alu),(12.82,1.01,p.ash2),(13.66,.35,p.slab)):
        _strip(b,q,z,z+ht,mat,2.56,-.53,True)
    for path in (east,west):
        if path is east:
            # A dark, rolled cornice follows the corner above the bakery.
            _strip(b,path,8.18,9.01,p.edge,.44,-.757)
            for level in (8.21,8.87):
                _strip(b,path,level,level+.083,p.alu,.263,-.878)
        else:
            _strip(b,path,8.53,8.72,p.alu,.94,-.83)
        _strip(b,path,13.28,13.89,p.alu,1.14,-.99)
        _strip(b,path,13.21,13.32,p.edge,1.18,-.97)
        for j,c,w in _walk(b,path):
            # Two glazed upper levels are separated by a pronounced wraparound band.
            for f in range(2):
                z=4.83+4.19*f
                H=3.39+.40*f
                if f==1 and j%2==1:
                    c.box((0,.602,z+1.91),(w-.073,2.03,3.87),p.ash if path is east else p.sill)
                else:
                    _reveal(c.local((0,0,z)),p,w,H,2361+214*j+9*f+(413 if path is east else 0),4911+j//3+196*f,True,1.21,commercial=True)
                    _panel(c,0,-.05,z+H/2,w-.073,H,p.g7)
                    c.box((-w*.5,-.102,z+H/2),(.113,.149,H),p.edge)
                    c.box((0,-.093,z+H*.64),(w,.124,.113),p.edge)
                if path is east:
                    if f==0 and j%4==1:
                        c.box((0,-.244,z+H/2),(w*.68,.47,H+.062),p.beige)
                    if f==1 and j%2==0:
                        c.box((0,-.19,z+H-.309),(w+.02,.613,.631),p.ash)
                        for side in (-1,1):
                            c.box((side*(w*.5-.076),-.19,z+1.57),(.155,.555,3.167),p.beige)
                        c.box((0,-.182,z+H-.632),(w-.297,.219,.107),p.edge)
                if j%4==0:
                    c.cyl((-w/2,-.34,z-.1),(-w/2,-.34,z+H+.12),.319,p.ash2,9)
            _reveal(c.local((0,0,.26)),p,w,3.31,16614+j*37,7236+j//3,True,1.27,commercial=True)
            _panel(c,0,-.057,1.91,w-.071,3.30,p.g4)
            c.box((-w/2,-.116,1.92),(.12,.16,3.43),p.edge)
            if j%5==1:c.cyl((-w/2,-.28,.074),(-w/2,-.28,3.71),.243,p.ash,10)
            for t in range(3):
                c.box(((t-1)*w*.29,-1.021,13.56),(.057,.118,.63),p.silver)
    # Inside the L, signs follow the street-view sequence and mapped tenant locations.
    configs=(
        ([east[-1],via],(('HEYTEA 喜茶',p.coal),('宏状元粥店',p.dark),('巴依老爷',p.louvers),
                         ('永和大王',p.orange),('STARBUCKS',p.shops),('7-Eleven',p.dark))),
        ([via,west[0]],(('中国光大银行',p.grape),('24h 自助银行',p.grape),
                        ('面香八方',p.louvers),('咖啡厅',p.dark),('KFC',p.orange))))
    for row,(path,names) in enumerate(configs):
        _,c,w=next(_walk(b,path))
        span=w/len(names)
        for j,(name,mat) in enumerate(names):
            x=(j+.5)*span-w/2
            d=c.local((x,-.004,0))
            for k in (-1,1):
                e=d.local((k*span*.25,0,.26))
                _reveal(e,p,span*.50,3.38,43551+row*784+j*39+k,15680+j,True,1.43,commercial=True)
                _panel(e,0,-.068,1.69,span*.50-.08,3.36,p.g4)
                e.box((-span*.25,-.11,1.68),(.091,.126,3.37),p.edge)
                if k==1:
                    for side in (-1,1):
                        e.cyl((side*.181,-.21,.96),(side*.181,-.21,1.93),.024,p.silver,7)
                    e.box((0,-.138,1.52),(.073,.112,3.06),p.edge)
                    e.box((0,-.17,2.87),(span*.49,.13,.087),p.edge)
            d.box((0,-.38,4.08),(span-.072,.661,1.29),mat)
            d.box((0,-.67,3.46),(span-.08,.273,.095),p.alu)
            d.box((0,-.724,3.42),(span-.27,.093,.055),p.sign)
            if row==0 and j==0:
                # Grey portal and solid sign pier where the two storefronts meet.
                d.box((-span*.361,-.293,1.805),(span*.27,.575,3.257),p.coal)
                d.box((span*.47,-.26,1.796),(.397,.487,3.193),p.edge)
                d.text(name,(0,-.78,4.06),.601,p.sign,width=4.65,bold=False,depth=.077)
            else:
                d.text(name,(0,-.762,4.07),.63,p.sign if name!='24h 自助银行' else p.gold,width=min(span*.83,len(name)*.84),depth=.059)
            d.box((-.5*span,-.19,2.03),(.245,.484,3.92),p.ash)
            for f in range(2):
                z=4.79+4.23*f
                ht=3.44+.38*f
                _reveal(d.local((0,0,z)),p,span,ht,3165+j*917+127*f,197+f*147+j//2,True,1.49,commercial=True)
                _panel(d,0,-.047,z+ht/2,span-.24,ht,p.g7)
                if row==0 and j<2 and f==1:
                    # Two vertical punched windows above each of the first two shops.
                    # Leave the glazing in its original reveal behind the masonry.
                    for k in (-1,0,1):
                        d.box((k*span*.432,-.168,z+ht*.5),
                              (span*.268 if not k else span*.135,.586,ht+.03),p.ash)
                    d.box((0,-.223,z+ht-.433),(span-.82,.564,.888),p.ash)
                    for side in (-1,1):
                        t=d.local((side*span*.25,0,z))
                        for dx in (-.116,.116):
                            t.box((dx*span,-.157,1.44),(.108,.227,2.956),p.dark)
                        for height in (.093,1.68,2.16,2.87):
                            t.box((0,-.152,height),(span*.23,.195,.102),p.edge)
                else:
                    for k in range(3):
                        d.box(((k-1)*span*.25,-.094,z+ht/2),(.083,.142,ht+.04),p.dark)
                    d.box((-span/2,-.17,z+ht/2),(.53,.49,ht+.02),p.ash2 if row==1 else p.beige)
                    # Both ends finish inside the piers, short of the adjoining transom.
                    d.box((0,-.134,z+ht*.75),(span-.146,.218,.088),p.alu)
            if row==0 and j==1:
                d.box((0,-.392,6.49),(span-.15,.62,3.533),p.edge)
                d.box((0,-.697,6.49),(span-.387,.137,3.262),p.shell)
            if row==0 and j>=2:
                message,back=(('巴依老爷',p.louvers),('永和大王',p.sand),('CoCo',p.orange),('兰熊酸奶',p.beige))[j-2]
                d.box((0,-.36,6.42),(span-.27,.61,3.17),back)
                d.text(message,(0,-.733,6.44),.778,p.sign,width=3.71,depth=.077)
    # Tall lettering and the semicircular green fascia facing the north end of the service road.
    a=b.local((-218.71,321.24,.0),pi-.012)
    a.box((0,.0,10.25),(2.83,1.59,11.49),p.coal)
    for j,t in enumerate('华源世纪休闲广场'):
        a.text(t,(0,-.893,14.95-j*1.25),.921,p.gold,width=.918,depth=.116)
    _strip(b,east[2:],3.29,4.78,p.shops,.94,-.89)
    _strip(b,east[2:],3.39,3.43,p.gold,.066,-.94)
    _strip(b,east[2:],4.63,4.69,p.gold,.066,-.94)
    # Individual letters sit on the curved shopfront, including the return
    # on the west side directly beside HEYTEA. Individual backs reach the green fascia.
    for i,c,w in _walk(b,east):
        if i in (4,9,14):
            c.box((w*.5+.042,-.942,4.02),(.059,.093,1.186),p.gold)
        if i in (6,7,8):
            word=('TOUS','les','JOURS')[i-6]
            c.text(word,(0,-.966,4.028),.536 if i!=7 else .457,p.sign,
                   width=(1.66,1.11,1.712)[i-6],depth=.082)
        if i in (11,12):
            for k,ch in enumerate(('多乐','之日')[i-11]):
                c.text(ch,((k-.5)*.89,-.965,4.023),.494,p.gold,width=.479,bold=False,depth=.079)
        if i in (15,16,17):
            for x,ch in (((.082,'多'),),((-.421,'乐'),(.422,'之')),((-.097,'日'),))[i-15]:
                c.text(ch,(x,-.968,4.023),.562,p.sign,width=.533,bold=False,depth=.084)
        if i==17:
            c.box((w*.5-.203,-.345,1.756),(.434,.671,3.146),p.shops)
    _strip(b,west[:14],3.64,4.75,p.darkblue,.85,-.82)
    for i,c,w in _walk(b,west):
        if i in (4,9):c.text(('咖啡','轻食')[(i-4)//5],(0,-1.01,4.19),.54,p.sign,width=2.11,depth=.064)
    # Rear facades with grilles, painted doors, roof equipment and the continuous parapet.
    for i,c,w in _walk(b,[west[-1],q[-1],east[0]]):
        c.box((0,.756,6.99),(w,1.77,13.74),p.slab)
        n=round(w/3.87)
        for j in range(n):
            x=(j+.5-n/2)*w/n
            for k in range(3):
                z=2.19+4.21*k
                _panel(c,x,-.176,z,2.16,1.99,p.g5)
                _panel(c,x,-.195,z,.077,2.05,p.alu)
            if j%5==2:
                c.box((x,-.17,1.52),(2.71,.38,2.87),p.edge)
                for k in range(7):_panel(c,x,-.394,.54+k*.317,2.43,.123,p.alu)
    b.prism(_inner(q,.29,True),13.83,14.09,p.roof)
    _strip(b,q,14.06,14.61,p.sill,.35,.04,True)
    _strip(b,q,14.59,14.70,p.alu,.53,-.043,True)
    for j in range(5):
        _roof_unit(b,p,-191.70,320.16+j*6.92,14.12,3.61,2.64,1.81)
        _roof_unit(b,p,-239.26+j*5.21,309.62,14.12,3.35,2.18,1.29)
    # Parking inside the L is bounded by the two mapped service lanes.
    lot=[(-241.26,328.97),(-214.09,329.43),(-214.12,356.79)]
    s.block(lot,.10)
    b.prism(lot,-.057,.069,p.asphalt)
    for j in range(6):
        _parking(s,b,p,-233.99+j*3.39,332.29,.072,pi/2,j!=2)
    for j in range(3):
        _parking(s,b,p,-218.23,339.17+3.58*j,.072,pi,j!=0)
    # A shallow pavement remains clear of the frontage-access lane.
    _strip(b,q[:40],-.046,.153,p.red,1.54,-1.49)
    for x,y in ((-201.02,368.33),(-244.30,321.31),(-252.07,312.6)):
        _plant(s,b,p,x,y,1.73,1.02,.148,.417)
    for x,y in ((-205.37,354.24),(-205.68,335.74),(-231.74,322.61)):
        c=b.local((x,y,.156))
        c.cyl((0,0,0),(0,0,4.42),.061,p.edge,9)
        for sign in (-1,1):
            c.beam((0,0,3.83),(.436*sign,0,4.34),.081,.089,p.edge)
            c.box((.57*sign,0,4.40),(.76,.19,.143),p.edge)
            c.box((.59*sign,0,4.316),(.67,.14,.059),p.sign)


def led_material(g,bs,color):
    """Native Blender shader for the perforated LED skin on the raised air wells.

    Called by shaders.construct while assembling the .blend file. The animated
    phase is a material value with ordinary keyframes. Its field uses metric
    object coordinates, so moving a light, well or camera cannot slide the LEDs.
    """
    import shaders
    power=shaders.dusk(g)
    clock=g.new('Value','蓝紫涟漪   ·   Animated phase')
    for f in (1,144,288,432,576,720,864,1008,1152,1296,1440):
        clock.outputs[0].default_value=(f-1)*.05961
        clock.outputs[0].keyframe_insert('default_value',frame=f)
    phase=clock.outputs[0]
    coord=g.new('TexCoord','基座   ·   Local metres')
    x,y,z=g.set(g.new('SeparateXYZ'),coord.outputs['Object']).outputs
    xn,yn,zn=g.set(g.new('SeparateXYZ'),coord.outputs['Normal']).outputs
    # The long axis of the entry sculpture is rotated southwest. Two orthogonal
    # emitter grids meet continuously around the curved return.
    u=g.add(g.mul(x,.77757),g.mul(y,-.62879))
    v=g.add(g.mul(x,.62879),g.mul(y,.77757))
    nv=g.math('ABSOLUTE',g.add(g.mul(xn,.62879),g.mul(yn,.77757)))
    weight=g.ramp(nv,.60,.83)
    def dot(c):
        return g.math('COSINE',g.mul(c,TAU/.075))
    horizontal=g.add(g.mul(dot(u),weight),g.mul(dot(v),g.math('SUBTRACT',1.,weight)))
    dots=g.ramp(g.add(horizontal,dot(z)),.63,1.96,.14,1.14)
    # A continuous base below the raster carries light between pixels in distant shots.
    curve=g.math('SINE',g.add(g.mul(v,.67),g.mul(z,1.46)))
    q=g.add(g.mul(u,.37),g.mul(v,.12))
    t=g.add(q,g.mul(z,1.81))
    a=g.math('SINE',g.add(g.add(t,curve),phase))
    wave=g.math('SINE',g.add(g.add(g.mul(z,3.8),g.mul(q,-1.3)),g.mul(phase,-.49)))
    cyan=g.ramp(a,-.52,.83)
    white=g.mul(g.ramp(a,.54,.99),g.ramp(wave,.15,.87))
    lilac=shaders.col('#b577ff')
    blue=shaders.col('#2f87ff')
    tint=g.mix(cyan,lilac,blue)
    lamp=g.mix(white,tint,shaders.col('#8bfbff'))
    ripple=g.add(.22,g.mul(1.71,g.ramp(wave,-.19,1.)))
    glow=g.add(.078,g.mul(g.add(.021,dots),g.add(ripple,g.mul(white,2.4))))
    level=g.mul(power['Power'],g.ramp(power['Night'],0.,1.,.50,1.26))
    finish=g.mix(.35,color,tint)
    g.set(bs,Base_Color=finish,Emission_Color=lamp,Emission_Strength=g.mul(level,glow),
          Roughness=.275,Metallic=.62,Coat_Weight=.51,Coat_Roughness=.19)
    return bs.outputs[0]


def build(s):
    """Build the west precinct in the supplied World before serialising the 3D meshes."""
    p=_palette(s)
    _origin(s,p)
    _tus(s,p)
    _gate(s,p)
    _apron(s,p)
    _sq_lots(s,p)
    with (Path(__file__).resolve().parents[1]/"geo"/"map.json").open() as f:
        osm={row["id"]:row["xy"] for row in json.load(f)["ways"]}
    _campus(s,p,osm)
    _tongfang(s,p,osm)
    _huayuan(s,p,osm)
    _genesis(s,p,osm)
    _sohu(s,p,osm)
    _unis(s,p,osm)
    _innov(s,p,osm)
    _west(s,p,osm)
