"""Turn Noto Sans SC outlines into manifold, editable sign lettering.
Text is placed on each object's local XZ plane, the front normal is -Y.
Font outlines are source assets under the SIL OFL. No text textures are used.
"""
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from math import sqrt,cos,sin
import numpy as np, mapbox_earcut as ear
import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from model import ROOT

class Curves(BasePen):
    def __init__(self,gs):
        super().__init__(gs)
        self.contours=[]
    def _moveTo(self,p):self.contours.append([p])
    def _lineTo(self,p):self.contours[-1].append(p)
    def _curveToOne(self,p1,p2,p3):
        p0=self.contours[-1][-1]
        for t in (.2,.4,.6,.8,1.):
            s=1-t
            self._lineTo(tuple(s**3*a+3*t*s*s*b+3*t*t*s*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)))
    def _qCurveToOne(self,p1,p2):
        p0=self.contours[-1][-1]
        m=max(abs(u-2*v+w) for u,v,w in zip(p0,p1,p2))
        n=max(1,min(8,round(sqrt(m*.15))))
        for j in range(1,n+1):
            t=j/n;s=1-t
            self._lineTo(tuple(s*s*a+2*s*t*b+t*t*c for a,b,c in zip(p0,p1,p2)))
    def _closePath(self):pass
@lru_cache(None)
def font(bold):
    f=TTFont(str(ROOT/'art/NotoSansSC.ttf'),lazy=True)
    return f.getGlyphSet(location={'wght':720 if bold else 440}),f.getBestCmap()
def fill(outlines):
    polys=[Polygon(line).buffer(0) for line in outlines if len(line)>=3]
    if not polys:return []
    # A winding-aware set difference keeps overlapping strokes filled.
    outers=[];holes=[]
    for line in outlines:
        if len(line)<3:continue
        p=Polygon(line)
        if p.area<.5:continue
        (holes if p.exterior.is_ccw else outers).append(p.buffer(0))
    if not outers:outers,holes=holes,outers
    if not outers:return []
    if holes:
        out=[]
        for ext in outers:
            rings=[h for h in holes if ext.covers(h.representative_point()) and h.area<ext.area]
            out.append(ext.difference(shapely.union_all(rings)) if rings else ext)
    else:out=outers
    result=shapely.union_all(out).simplify(1.8,preserve_topology=True)
    return [orient(p,sign=1.) for p in shapely.get_parts(result) if p.area>1]
@lru_cache(3500)
def glyph(ch,bold):
    gs,cmap=font(bold)
    if ch in ('\t','\n','　'):ch=' '
    name=cmap.get(ord(ch))
    if not name:
        print('Missing glyph',repr(ch))
        name=cmap[ord('·')]
    g=gs[name]
    pen=Curves(gs)
    g.draw(pen)
    vs=[];fs=[]
    for poly in fill(pen.contours):
        v=[];ends=[];loops=[]
        for ring in [poly.exterior,*poly.interiors]:
            a=len(v);v.extend(list(ring.coords)[:-1]);b=len(v);ends.append(b)
            loops.extend((i,i+1 if i+1<b else a) for i in range(a,b))
        f=ear.triangulate_float64(np.array(v,'f8'),np.array(ends,'u4')).reshape(-1,3)
        j=len(vs);k=len(v)
        vs.extend((x,y,z) for y in (0,1) for x,z in v)
        fs.extend((j+a,j+b,j+c) for a,b,c in f.tolist())
        fs.extend((j+k+c,j+k+b,j+k+a) for a,b,c in f.tolist())
        fs.extend((j+a,j+k+a,j+k+b,j+b) for a,b in loops)
    return g.width,vs,fs
def compile_text(batch):
    for text,pos,height,mat,angle,width,bold,depth in batch.d.signs:
        vs=[];fs=[];cursor=0
        for ch in text:
            advance,verts,faces=glyph(ch,bold)
            off=len(vs);vs.extend((x+cursor,y,z) for x,y,z in verts)
            fs.extend(tuple(i+off for i in f) for f in faces)
            cursor+=advance+25
        if not vs:continue
        v=np.array(vs,dtype=float)
        lo=v.min(0);hi=v.max(0);v[:,[0,2]]-=((lo+hi)*.5)[[0,2]]
        s=max(1,hi[2]-lo[2])
        v[:,2]*=height/s
        v[:,0]*=width/max(1,hi[0]-lo[0]) if width else height/s
        v[:,1]*=max(.001,depth)
        if angle:
            a=cos(angle);b=sin(angle)
            v[:,:2]=v[:,:2]@np.array([[a,b],[-b,a]])
        v+=np.array(pos)
        batch.d.add(v.tolist(),fs,mat,tint=.5)
