"""Metric procedural mesh kit for the Wudaokou survey model.

Use World.batch() to collect a named, editable Blender object. Coordinates are
in metres ENU. local() composes rigid Z transforms without creating objects.
Store independent sections with World.write(); no Blender process required.
"""
from pathlib import Path
from math import sin,cos,pi,hypot,sqrt,atan2,dist
from array import array
from functools import lru_cache
import json,os,random,sys
from numbers import Integral
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def rgb(c):
    if isinstance(c,str):
        h=c.strip('#')
        if len(h)==3:h=''.join(k+k for k in h)
        return [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return list(map(float,c[:3]))
@lru_cache(None)
def circle(n):
    return tuple((cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n))
BOX=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def outline(p):
    q=[]
    for xy in p:
        pt=(float(xy[0]),float(xy[1]))
        if not q or pt!=q[-1]:q.append(pt)
    if len(q)>1 and q[-1]==q[0]:q.pop()
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(q,q[1:]+q[:1]))<0:q.reverse()
    return q
class Raw:
    def __init__(self,group,name,proto):
        self.name=name
        self.group=group
        self.proto=proto
        self.v=array('f')
        self.i=array('i')
        self.s=array('i')
        self.m=array('i')
        self.k=array('f')
        self.smooth=array('b')
        self.keys=[]
        self.signs=[]
        self.random=random.Random(str(group)+'/'+name)
        self.flags={}
    def add(self,verts,faces,material,smooth=False,tint=None):
        off=len(self.v)//3
        self.v.extend(c for v in verts for c in v)
        if not isinstance(faces,(list,tuple)):faces=list(faces)
        n=len(faces)
        if isinstance(material,Integral):
            self.m.extend([int(material)]*n)
        else:
            if len(material)!=n:raise ValueError((self.name,n,len(material)))
            self.m.extend(material)
        if isinstance(smooth,(list,tuple)):
            self.smooth.extend(smooth)
        else:self.smooth.extend([int(smooth)]*n)
        if isinstance(tint,(tuple,list)):self.k.extend(tint)
        else:self.k.extend([self.random.random() if tint is None else tint]*n)
        for face in faces:
            if len(face)<3:raise ValueError(('face',self.name,face))
            self.s.append(len(self.i))
            self.i.extend(off+j for j in face)
    def save(self,fn):
        if not self.s:return
        assert len(self.m)==len(self.s)==len(self.k)==len(self.smooth)
        with open(fn,'wb') as f:
            for a in (self.v,self.i,self.s,self.m,self.k,self.smooth):a.tofile(f)
    def record(self):
        return dict(name=self.name,group=self.group,proto=self.proto,keys=self.keys,signs=self.signs,flags=self.flags,nv=len(self.v),ni=len(self.i),nf=len(self.s))
class Batch:
    def __init__(self,raw,origin=(0,0,0),angle=0.):
        self.d=raw
        self.origin=origin
        self.a=angle
        self.c,self.s=cos(angle),sin(angle)
        self.simple=(angle==0 and tuple(origin)==(0,0,0))
    def xyz(self,pos):
        if self.simple:return tuple(pos)
        u,v,h=self.origin
        x,y,z=pos
        return (u+self.c*x-self.s*y,v+self.s*x+self.c*y,h+z)
    def local(self,origin,angle=0):
        return Batch(self.d,self.xyz(origin),self.a+angle)
    def key(self,frame,loc,angle=0):
        self.d.keys.append([int(frame),self.xyz(loc),float(self.a+angle)])
    def mesh(self,verts,faces,m,smooth=False,tint=None):
        self.d.add(verts if self.simple else (self.xyz(p) for p in verts),faces,m,smooth,tint)
    def face(self,verts,m,tint=None):
        verts=list(verts)
        if len(verts)>3 and tuple(verts[0])==tuple(verts[-1]):verts.pop()
        if len(verts)>=3:self.mesh(verts,[range(len(verts))],m,tint=tint)
    def box(self,pos,size,m,angle=0,tint=None):
        x,y,z=self.xyz(pos)
        w,d,h=abs(size[0])*.5,abs(size[1])*.5,abs(size[2])*.5
        if min(w,d,h)<1e-6:return
        a=self.a+angle
        c,s=(self.c,self.s) if not angle else (cos(a),sin(a))
        x0,y0,x1,y1=w*c-d*s,w*s+d*c,w*c+d*s,w*s-d*c
        zz=z+h;z-=h
        self.d.add(((x-x0,y-y0,z),(x+x1,y+y1,z),(x+x0,y+y0,z),(x-x1,y-y1,z),
                    (x-x0,y-y0,zz),(x+x1,y+y1,zz),(x+x0,y+y0,zz),(x-x1,y-y1,zz)),BOX,m,tint=tint)
    def cyl(self,p1,p2,r,m,n=10,r2=None,smooth=True):
        x,y,z=p1;X,Y,Z=p2
        dx,dy,dz=X-x,Y-y,Z-z
        l=hypot(dx,dy)
        L=hypot(l,dz)
        if L<1e-6:return
        n=max(3,int(n))
        ux,uy=(-dy/l,dx/l) if l>1e-7 else (1,0)
        vx,vy,vz=-dz*uy/L,dz*ux/L,l/L
        r2=r if r2 is None else r2
        rows=[(ux*c+vx*s,uy*c+vy*s,vz*s) for c,s in circle(n)]
        ring1=[(x+a*r,y+b*r,z+c*r) for a,b,c in rows]
        if r2<=1e-6:
            self.mesh(ring1+[p2],[tuple(reversed(range(n)))]+[(i,(i+1)%n,n) for i in range(n)],m,[False]+[smooth]*n)
        else:
            ring2=[(X+a*r2,Y+b*r2,Z+c*r2) for a,b,c in rows]
            self.mesh(ring1+ring2,[tuple(reversed(range(n))),tuple(range(n,n+n))]+[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)],m,[False,False]+[smooth]*n)
    def beam(self,p1,p2,width,height,m):
        x,y,z=p1;X,Y,Z=p2
        dx,dy,dz=X-x,Y-y,Z-z;l=hypot(dx,dy);L=hypot(l,dz)
        if L<1e-6:return
        ux,uy=(-dy/l,dx/l) if l>1e-7 else (1,0)
        vx,vy,vz=-dz*uy/L,dz*ux/L,l/L
        def cross(x,y,z):
            return [(x+i*width*.5*ux+j*height*.5*vx,y+i*width*.5*uy+j*height*.5*vy,z+j*height*.5*vz) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.mesh(cross(*p1)+cross(*p2),BOX,m)
    def prism(self,pts,z0,z1,m,tint=None):
        p=outline(pts);n=len(p)
        if n<3:return
        z0,z1=min(z0,z1),max(z0,z1)
        self.mesh([(x,y,z) for z in (z0,z1) for x,y in p],[tuple(reversed(range(n))),tuple(range(n,n+n))]+[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)],m,tint=tint)
    def torus(self,pos,normal,r,wire,m,n=32,k=6):
        x,y,z=pos
        dx,dy,dz=normal;l=hypot(dx,dy);L=hypot(l,dz)
        ux,uy=(-dy/l,dx/l) if l>1e-7 else (1,0)
        vx,vy,vz=-dz*uy/L,dz*ux/L,l/L
        vs=[];fs=[]
        for i,(a,b) in enumerate(circle(n)):
            u,v,w=ux*a+vx*b,uy*a+vy*b,vz*b
            for j,(c,s) in enumerate(circle(k)):
                tr=r+c*wire;t=s*wire/L
                vs.append((x+tr*u+t*dx,y+tr*v+t*dy,z+tr*w+t*dz))
                f=(i+1)%n;g=(j+1)%k
                fs.append((i*k+j,f*k+j,f*k+g,i*k+g))
        self.mesh(vs,fs,m,smooth=True)
    def text(self,text,pos,height,m,angle=0,width=None,bold=True,depth=.018):
        if not str(text).strip():return
        self.d.signs.append((str(text),self.xyz(pos),float(height),int(m),self.a+angle,float(width) if width is not None else None,bool(bold),float(depth)))
class World:
    def __init__(self,group='01 City'):
        self.group=group;self.batches=[];self.materials=[];self.mat_ids={};self.blocks=[];self.skip_ids=set()
        self.trees=[];self.cars=[];self.instances=[];self.lights=[];self.stats={}
    def mat(self,name,color,rough=.62,metal=0,emit=0,kind='plain',**props):
        spec=[str(name),rgb(color),float(rough),float(metal),float(emit),kind,props]
        key=str(spec)
        if key not in self.mat_ids:
            self.mat_ids[key]=len(self.materials)
            self.materials.append(spec)
        return self.mat_ids[key]
    def batch(self,name,proto=None):
        d=Raw(self.group,str(name),proto)
        self.batches.append(d)
        return Batch(d)
    def instance(self,proto,pos,angle=0,scale=(1,1,1),name=None,keys=None):
        if isinstance(scale,(int,float)):scale=(scale,)*3
        self.instances.append((self.group,proto,tuple(pos),float(angle),tuple(scale),name,keys))
    def block(self,points,pad=0):
        q=outline(points)
        if len(q)>2:self.blocks.append((q,float(pad)))
    def skip(self,way_id):self.skip_ids.add(int(way_id))
    def tree(self,pos,height,kind='deciduous'):self.trees.append((tuple(pos),float(height),kind))
    def car(self,pos,angle):self.cars.append((tuple(pos),float(angle)))
    def light(self,name,pos,rgb,power,radius=.18,kind='POINT',target=None,cone=1.9):
        self.lights.append((self.group,name,pos,rgb,float(power),float(radius),kind,target,cone))
    def write(self,path,letters=True):
        path=Path(path)
        path.mkdir(parents=True,exist_ok=True)
        data=dict(materials=self.materials,blocks=self.blocks,skip=sorted(self.skip_ids),trees=self.trees,cars=self.cars,instances=self.instances,lights=self.lights,stats=self.stats)
        if letters:
            from typekit import compile_text
            for d in self.batches:
                if d.signs:compile_text(Batch(d))
        data['batches']=[]
        for i,d in enumerate(self.batches):
            if not d.s:continue
            info=d.record()
            info['file']=f'{i:04d}.bin'
            d.save(path/info['file'])
            data['batches'].append(info)
        (path/'index.json').write_text(json.dumps(data,ensure_ascii=False,default=lambda v:v.item() if isinstance(v,np.generic) else list(v)))
        print(path.name,len(data['batches']),'meshes',len(self.materials),'materials',sum(len(d.s) for d in self.batches),'faces',len(self.instances),'instances',flush=True)
