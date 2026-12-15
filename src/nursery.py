"""Metric plant nursery. Connected stems, forks, shoots and folded leaf blades.

All foliage is polygonal. No view-aligned primitives or alpha textures.
Repeated specimens are referenced as native mesh instances, with variations
in height, aspect, orientation, branching, leaf size and pigmentation.
"""
from math import pi,sin,cos,hypot,sqrt,atan2,dist,exp
import random
from types import SimpleNamespace
import numpy as np
from model import circle
TAU=pi*2
def mats(s):
    def m(name,c,k='leaf',r=.66):return s.mat('植物 · '+name,c,rough=r,kind=k)
    def a(name,cols):return [m(name+str(j+1),c) for j,c in enumerate(cols)]
    return SimpleNamespace(
      bark=[m('树皮'+str(i),col,'bark') for i,col in enumerate(('#695a46','#665a49','#736a5e','#564239','#776549'))],
      ivory=m('石灰涂白','#d1cbbe','bark'),twig=m('细枝','#504335','plain'),soil=m('土壤','#715038','soil'),
      branch=m('次枝','#554535','wood'),root=m('根','#473e35','bark'),dark=m('松树皮','#544737','wood'),
      leaf=[a('国槐',['#4c6321','#647a25','#85962d','#5c6f26','#657630']),
            a('悬铃木',['#697b2d','#829334','#798035','#586b2c','#677732']),
            a('银杏',['#88942a','#a9a42a','#c3a82f','#d9b742','#d9ac30']),
            a('白蜡',['#6f7e31','#839039','#87a135','#789333','#95a643']),
            a('栾树',['#847832','#9c8530','#b08c31','#927c2a','#ae702b']),
            a('杨树',['#516c32','#698a32','#617e33','#51642c','#86953f'])],
      pine=a('雪松',['#26402a','#314d37','#425b32','#3d5631','#4c683d']),
      shrub=[a('黄杨',['#384d1d','#4b6224','#567127','#718130','#668138']),
             a('红花檵木',['#523533','#613832','#6c423a','#6b3038','#813332']),
             a('金叶女贞',['#6e8a25','#91a326','#9ca53f','#abaf3d','#819328'])],
      reed=a('芒草',['#706b33','#848439','#98a244','#c6b064','#89954e']),
      clump=a('草坪',['#546327','#647832','#79893a','#897936','#627425']))
def vec_add(p,q):
    return tuple(a+b for a,b in zip(p,q))
def lerp(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))
def pol(a,r=1):return (cos(a)*r,sin(a)*r)
def stem(b,r,base,dh,rad,alpha,bark,wash=True):
    # Root flares and continuous bark under forked leaders. Small eccentricities
    # keep the silhouette from becoming a turned cylinder.
    x,y,z=base;h=dh;r0=rad;v=[];faces=[];mi=[]
    n=16;theta=alpha+r.uniform(-.63,.63)
    lean=r.uniform(.055,.136)
    corner=[r.uniform(.89,1.12) for j in range(n)]
    for i,(v0,sc) in enumerate([(-.037,1.64),(.017,1.29),(.084,1.06),(.32,1.),(.56,.955),(.76,.913),(.91,.874),(1,.857)]):
        t=h*v0
        a,b0=x+cos(theta)*t*lean+.043*sin(7.*v0),y+sin(theta)*t*lean+.061*sin(v0*8.+1.74)
        for j,(cx,sy) in enumerate(circle(n)):
            radius=r0*sc*(1.+sc*(corner[j]-1.))
            v.append((a+cx*radius,b0+sy*radius,t+z+r.uniform(-.033,.04)))
            if i>0:
                k=n*(i-1)+j;l=n*(i-1)+(j+1)%n
                faces.append((k,l,l+n,k+n))
                mi.append(wash if wash is not None and i<4 else bark)
    faces.append(tuple(range(len(v)-n,len(v))));mi.append(bark)
    b.mesh(v,faces,mi,smooth=True)
    return a,b0,z+h
def sweep(b,r,p,q,w1,w2,mat,n=7,k=3,arc=.035,bend=.044):
    x,y,z=p;dx,dy,dz=[q[i]-p[i] for i in range(3)]
    l=hypot(dx,dy);size=hypot(l,dz)
    if size<.002:return [p,q]
    ux,uy=(-dy/l,dx/l) if l>1.e-7 else (1.,0.)
    vx,vy,vz=-dz*uy/size,dz*ux/size,l/size
    v=[];f=[];path=[]
    a=r.uniform(-1.,1.)
    for j in range(k+1):
        t=j/k;fl=sin(pi*t)
        rc=w1*(1-t)+w2*t
        co=bend*size*fl*(a+r.uniform(-.45,.45))
        xx=x+dx*t+co*ux;yy=y+dy*t+co*uy;zz=z+dz*t+size*arc*fl
        path.append((xx,yy,zz))
        for i,(c,s) in enumerate(circle(n)):
            dd=rc*r.uniform(.931,1.07)
            v.append((xx+(ux*c+vx*s)*dd,yy+(uy*c+vy*s)*dd,zz+vz*s*dd))
            if j>0:
                h=(j-1)*n+i;z0=(j-1)*n+(i+1)%n
                f.append((h,z0,z0+n,h+n))
    f.append(tuple(range(k*n,(k+1)*n)))
    b.mesh(v,f,mat,smooth=True)
    return path
def blade_mesh(b,R,base,yaw,pitch,length,width,ids,full=True,fan=False,fold=.18):
    # Fold across a slightly curved central vein. No double-sided textures.
    c=np.cos(yaw);s=np.sin(yaw)
    axial=np.column_stack((c*np.cos(pitch),s*np.cos(pitch),np.sin(pitch)))*length[:,None]
    n=len(base)
    roll=R.uniform(-.85,.85,n)
    lateral=(np.column_stack((-s,c,np.zeros(n)))*np.cos(roll)[:,None]+np.column_stack((-c*np.sin(pitch),-s*np.sin(pitch),np.cos(pitch)))*np.sin(roll)[:,None])*width[:,None]
    mid=.60 if fan else .48
    center=base+axial*mid
    tip=base+axial
    tip[:,2]-=R.uniform(.01,.28,n)*length
    if full:
        foldv=np.zeros_like(base);foldv[:,2]=width*fold*2.
        shoulder=base+axial*(.79 if fan else .20)
        pts=[base,shoulder-lateral*.67,center-lateral,tip,center+lateral,shoulder+lateral*.67,center+foldv]
        fs=[(0,1,2,6),(6,2,3),(3,4,6),(6,4,5,0)]
        if fan:
            pts=[base,base+axial*.346-lateral*.306,base+axial*.79-lateral,tip,base+axial*.79+lateral,base+axial*.346+lateral*.306,center+foldv]
    else:
        center[:,2]+=width*fold
        pts=[base,center-lateral,tip,center+lateral]
        fs=[(0,1,2,3)]
    verts=np.stack(pts,axis=1).reshape(-1,3)
    face=[]
    for i in range(n):
        k=i*len(pts)
        face.extend(tuple(k+j for j in f) for f in fs)
    hues=R.uniform(0.,1.,n)
    b.mesh(verts.tolist(),face,np.repeat(ids,len(fs)).tolist(),tint=np.repeat(hues,len(fs)).tolist())
def spray(b,m,R,r,pairs,ia,full=True):
    # Alternating leaf nodes follow each twig, with a mix of broadside and
    # drooping blades at the ends. Positions are tied to the woody scaffold.
    if not pairs:return
    pp=np.array(pairs)
    v1=pp[:,0,:];v2=pp[:,1,:];dif=v2-v1
    M=len(pp)
    n=(18 if ia==0 else 15) if full else 9
    t=(np.arange(n)[None,:]+R.uniform(.07,.96,(M,n)))/n
    p=v1[:,None,:]+dif[:,None,:]*(t[:,:,None]*.91+.10)
    aa=np.arctan2(dif[:,1],dif[:,0])[:,None]
    side=(-1.)**np.arange(n)
    yaw=aa+side[None,:]*(R.uniform(.66,1.93,(M,n))-.47*t)+R.normal(0,.33,(M,n))
    pitch=R.uniform(-.36,.67,(M,n))+.41*(1-t)-.11
    length=R.uniform(.107,.227,(M,n))
    if ia==0:length*=.82
    if ia==2:length*=.79
    if not full:length*=1.35
    else:length*=.908
    width=R.uniform(.318,.513,(M,n))*length
    if ia in (0,3):width*=.83
    color=np.clip(R.integers(0,5,(M,1))+R.integers(-1,2,(M,n)),0,4)
    ids=np.array(m.leaf[ia])[color]
    blade_mesh(b,R,p.reshape(-1,3),yaw.flatten(),pitch.flatten(),length.flatten(),width.flatten(),ids.flatten(),full,ia==2)
def broad(s,m,idx,ia,full):
    proto='arbor.'+str(idx)
    b=s.batch(('槐树','悬铃木','银杏','白蜡','栾树','钻天杨')[ia]+f'   /   {idx:02d}',proto=proto)
    r=random.Random(72209+idx);R=np.random.default_rng(980+idx)
    bark=m.bark[idx%len(m.bark)]
    a=r.uniform(0,TAU);dw=r.uniform(.162,.218) if ia!=2 else .154
    ht=r.uniform(2.78,3.47)
    p=stem(b,r,(0.,0.,0.),ht,dw,a,bark,m.ivory if idx%4!=1 else None)
    if full:
        for i in range(9):
            th=TAU*i/9.+r.uniform(-.1,.1)
            xx,yy=pol(th,r.uniform(.26,.42))
            b.cyl((xx,yy,-.047),(xx*.19,yy*.19,r.uniform(.118,.43)),.046,m.ivory if idx%4!=1 else bark,8,r.uniform(.05,.107))
    pairs=[]
    nc=r.choice([6,7,7,8]) if full else 6
    if ia==5:nc=8
    wide={0:1.09,1:1.,2:.7,3:.885,4:.94,5:.535}[ia]
    # Leaders grow from a connected shaft. Tend toward a vaulted street form.
    top=(p[0]+r.uniform(-.38,.38),p[1]+r.uniform(-.38,.38),r.uniform(5.77,6.96))
    trunk=sweep(b,r,(p[0],p[1],p[2]-.174),top,dw*.829,.027,bark,10,7,-.02,.044)
    term=[]
    for j in range(nc):
        step=round((j/(nc-1))**1.53*7)
        start=trunk[step];u=j/nc
        phi=a+j*2.39996+r.uniform(-.41,.34)
        crownrad=wide*r.uniform(2.41,3.81)*(1.-.36*u)
        dz=r.uniform(1.49,2.56)*(1.-.2*u)
        leader=vec_add(start,(*pol(phi,crownrad*.56),dz))
        rad=dw*(.535-.295*u)
        run=sweep(b,r,start,leader,rad,rad*.33,bark,9 if full else 6,4,-.064,.096)
        for l in range(5 if full else 4):
            anchor=run[min(l+1,4)]
            heading=phi+(-1)**l*r.uniform(.27,1.49)
            if l==4:heading=phi+r.uniform(-.35,.35)
            span=r.uniform(.65,1.49)*wide
            h=r.uniform(.12,1.18)-u*.52
            if j==0 and l<3:h+=.20
            target=vec_add(anchor,(*pol(heading,span),h))
            limb=sweep(b,r,anchor,target,rad*.449,.012,bark,6,3,.055,.093)
            count=5 if full else 3
            for ll in range(count):
                root=limb[min(3,1+int(ll*3/count))]
                bearing=heading+(-1)**ll*r.uniform(.00,1.52)
                alt=r.uniform(-.51,.98)
                length=r.uniform(.41,1.064)*wide
                tip=vec_add(root,(*pol(bearing,length),alt))
                if tip[2]<3.62:tip=tip[:2]+(3.62+r.random()*.42,)
                twig=sweep(b,r,root,tip,.018,.0055,m.branch,5,2,.076,.14)
                if r.random()<.026:continue
                for k in range(4 if full else 3):
                    aa=bearing+k*2.4513+r.uniform(-1.,1.)
                    i0=r.choice([1,2,2])
                    root2=lerp(twig[i0-1],twig[i0],r.uniform(.28,1.))
                    rt=vec_add(root2,(*pol(aa,r.uniform(.22,.674)*sqrt(wide)),r.uniform(-.32,.51)))
                    if full:b.cyl(root2,rt,.0072,m.twig,4,.0027)
                    for l1 in range(3 if full else 2):
                        phi0=aa+r.uniform(-1.25,1.25)
                        pt=lerp(root2,rt,r.uniform(.08,.94))
                        q=vec_add(pt,(*pol(phi0,r.uniform(.153,.412)),r.uniform(-.36,.294)))
                        if full:b.cyl(pt,q,.0037,m.twig,3,.00124)
                        pairs.append((pt,q))
                    pairs.append((root2,rt))
    spray(b,m,R,r,pairs,ia,full)
    normalize(b,10.)
    return proto
def normalize(b,target):
    v=np.frombuffer(b.d.v,dtype=np.float32).reshape(-1,3)
    v*=target/v[:,2].max()
def pine(s,m,idx):
    proto='conifer.'+str(idx)
    b=s.batch('雪松  /   '+str(idx),proto=proto)
    R=np.random.default_rng(445+idx);r=random.Random(335+idx)
    p=stem(b,r,(0,0,0),2.34,.163,.7,m.dark,None)
    top=sweep(b,r,(p[0],p[1],p[2]-.150),(.23,-.14,10.),.134,.025,m.dark,10,15,0,.018)
    sus=[]
    for n in range(102):
        l=n/102.;a=n*2.3999+r.uniform(-.19,.19)
        spread=r.uniform(1.81,3.27)*(1.-l**1.36)+.08
        base=top[round(l*15.)]
        end=vec_add(base,(*pol(a,spread),r.uniform(-.37,.42)+.35*l))
        p=sweep(b,r,base,end,.039*(1.-l*.72),.006,m.dark,5,4,-.131,.033)
        for j in range(max(6,round(11*spread))):
            k=r.randint(0,3);beg=lerp(p[k],p[k+1],r.random())
            rr=r.uniform(.22,.72)*min(1.,spread)
            aa=a+(-1)**j*r.uniform(.26,1.31)
            q=vec_add(beg,(*pol(aa,rr),r.uniform(.041,.26)))
            b.cyl(beg,q,.009,m.dark,4,.003)
            sus.append((beg,q,aa))
    verts=[];faces=[];ids=[]
    for p,q,a in sus:
        mi=r.choice(m.pine)
        for j in range(14):
            t=r.random();v=lerp(p,q,t);u=a+(-1.)**j*r.uniform(.52,1.47)
            k=len(verts)
            h=r.uniform(.11,.25)*(1.-t*.5)
            tip=vec_add(v,(*pol(u,h),r.uniform(-.02,.149)))
            mv=lerp(v,tip,.47)
            w=r.uniform(.029,.067)
            verts.extend((v,vec_add(mv,(*pol(u+pi*.5,w),.027)),tip,vec_add(mv,(*pol(u-pi*.5,w),.017))))
            faces.append((k,k+1,k+2,k+3));ids.append(mi if j%3 else r.choice(m.pine))
    b.mesh(verts,faces,ids)
    normalize(b,10.)
    return proto
def compact(s,m,idx,ia):
    """Outer districts. Volume preserved using several thousand leaf clusters."""
    proto='woodland.'+str(idx)
    b=s.batch('背景树冠  /  '+str(idx),proto=proto)
    r=random.Random(40030+idx);R=np.random.default_rng(690+idx)
    bark=m.bark[idx%len(m.bark)]
    p=stem(b,r,(0.,0.,0.),2.9,.18,1.,bark,None)
    pts=[];ids=[]
    for i in range(25):
        a=i*2.399;r0=r.uniform(.52,2.79)
        x,y=pol(a,r0)
        center=vec_add(p,(x,y,r.uniform(2.8,5.63)-.187*r0*r0))
        b.cyl(p,center,.056,bark,5,.011)
        col=r.choice(m.leaf[ia])
        radius=r.uniform(1.01,1.83)
        for j in range(93 if idx<6 else 38):
            d=R.normal(0.,1.,3);d*=radius*r.random()**.455/max(.03,np.linalg.norm(d))
            pts.append(vec_add(center,d));ids.append(col if j%4 else r.choice(m.leaf[ia]))
    n=len(pts)
    blade_mesh(b,R,np.array(pts),R.uniform(0.,TAU,n),R.uniform(-.94,.96,n),R.uniform(.32,.82,n),R.uniform(.15,.342,n),np.array(ids),False)
    normalize(b,10.)
    return proto
def shrub(s,m,idx):
    proto='shrub.'+str(idx)
    b=s.batch('球形灌木  /   '+str(idx),proto=proto)
    r=random.Random(535+idx);R=np.random.default_rng(345+idx)
    ia=[0,0,0,2,1,0][idx]
    anchors=[];ids=[]
    for i in range(45):
        a=i*2.399;r0=r.uniform(.05,.523)
        x,y=pol(a,r0);end=(x,y,.41+.437*sqrt(max(.01,1.-(r0/.525)**2))+.04*r.random())
        b.cyl((.26*x,.26*y,-.031),end,.009,m.twig,5,.003)
        col=r.choice(m.shrub[ia])
        for j in range(69):
            d=R.normal(0.,1.,3);d*=.183*r.random()**.394/max(.03,np.linalg.norm(d))
            anchors.append(vec_add(end,d));ids.append(col if j%3 else r.choice(m.shrub[ia]))
    n=len(anchors)
    blade_mesh(b,R,np.array(anchors),R.uniform(0.,TAU,n),R.uniform(-.43,.769,n),R.uniform(.054,.126,n),R.uniform(.018,.048,n),np.array(ids),False)
    normalize(b,1.)
    return proto
def grass(s,m,idx):
    proto='grass.'+str(idx)
    b=s.batch('芒草与麦冬  /  '+str(idx),proto=proto)
    r=random.Random(4555+idx)
    for j in range(320 if idx<3 else 157):
        a=j*2.3999;d=r.uniform(.01,.214);x,y=pol(a,d)
        h=r.uniform(.36,.9)*(.74-d)
        lean=d*r.uniform(.61,1.88);v=[]
        for t in (0.,.34,.65,1.):
            w=.0147*(1.05-t*t)
            u=a+r.uniform(-.14,.14);a1,b1=pol(u,lean*t**1.76)
            for k in (-1,1):v.append((x+a1-k*w*sin(a),y+b1+k*w*cos(a),h*(t-.426*t**3)-.031))
        b.mesh(v,[(i,i+2,i+3,i+1) for i in (0,2,4)],r.choice(m.reed if idx%2 else m.clump))
    normalize(b,1.)
    return proto
def create(s):
    mats0=mats(s)
    species=[0,1,0,1,2,3,0,1,3,4,5,0,1,3,2,0,5,3]
    for i,a in enumerate(species):broad(s,mats0,i,a,i<11)
    for i in range(3):pine(s,mats0,i)
    for i in range(6):shrub(s,mats0,i)
    for i in range(6):grass(s,mats0,i)
    for i in range(13):compact(s,mats0,i,[0,0,1,1,3,4,0,0,1,1,3,0,3][i])
    return mats0
