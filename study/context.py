"""Build the surroundings from separate local data. This optional source conversion
writes geo/dem.npz (terrain) or geo/distant.npz (buildings). Use a working copy.

Derived map © OpenStreetMap contributors, ODbL 1.0.
https://www.openstreetmap.org/copyright
Terrain by Mapzen, see CREDITS.md. Source zoom 10 Terrarium PNGs belong in
study/terrain/10_{x}_{y}.png and the source OSM file in geo/full.osm.pbf.
No network connections are opened. Use context.py terrain or context.py buildings.
"""
from pathlib import Path
import numpy as np,math,concurrent.futures as cf,osmium
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
import sys,json

p=Path(__file__).resolve().parent
root=p.parent
t=p/'terrain'
def xy(lon,lat):return (lon-116.331)*85400,(lat-39.992)*111035
def tiles(x,y,z=10):
    lat=y/111035+39.992;lon=x/85400+116.331
    return ((lon+180)/360*2**z,(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)*2**(z-1))
def get(pair):
    x,y=pair
    f=t/f'10_{x}_{y}.png'
    if not f.exists():
        raise FileNotFoundError(f'Provide source tile {f.name} from the AWS Terrain Tiles dataset.')
    rgb=np.array(Image.open(f)).astype(float)
    return rgb[:,:,0]*256+rgb[:,:,1]+rgb[:,:,2]/256-32768
def dem():
    lo=np.floor(tiles(-36000,36000)).astype(int)
    hi=np.ceil(tiles(36000,-36000)).astype(int)
    w,h=hi-lo;x0,y0=lo
    print('DEM',lo,hi,w,h,flush=True)
    with cf.ThreadPoolExecutor(4) as e:
        a=np.stack(list(e.map(get,[(i+x0,j+y0) for j in range(h) for i in range(w)])))
    arr=gaussian_filter(a.reshape(h,w,256,256).transpose(0,2,1,3).reshape(h*256,w*256),.71)
    xx=np.arange(-35640,35641,165,dtype=float)
    x,y=np.meshgrid(xx,xx)
    u,v=tiles(x,y)
    z=map_coordinates(arr,[(v-y0)*256-.5,(u-x0)*256-.5],order=1)
    print('terrain',z.shape,z.min(),z.max(),z[len(z)//2,len(z)//2])
    np.savez_compressed(root/'geo/dem.npz',grid=xx.astype('f4'),elev=z.astype('f4'))
def blockmap():
    class Outer(osmium.SimpleHandler):
        def __init__(self):
            super().__init__()
            self.blocks=[]
        def way(self,w):
            if len(w.nodes)<4 or not w.tags.get('building'):return
            n=w.nodes[0]
            if not n.location.valid() or not 116.20<n.lon<116.46 or not 39.89<n.lat<40.095:return
            xs,ys=xy(n.lon,n.lat)
            if math.hypot(xs,ys)>10300 or (-3750<xs<3000 and -2750<ys<3160):return
            pts=np.array([xy(n.lon,n.lat) for n in w.nodes if n.location.valid()])
            pp=pts[1:]-pts[:-1]
            if not len(pp):return
            dx,dy=pp[np.argmax((pp**2).sum(1))]
            a=math.atan2(dy,dx)
            u,v=math.cos(a),math.sin(a)
            A=np.array([[u,-v],[v,u]])
            rot=pts@A
            lo=rot.min(0);hi=rot.max(0)
            l,b=hi-lo
            if min(l,b)<4 or l*b<130 or max(l,b)>400:return
            x,y=((lo+hi)*.5)@A.T
            k=w.tags.get('building:levels','0')
            try:height=float(k)*3.2
            except:height=0
            if height<2:
                typ=w.tags['building'];id=w.id%100
                height= (1+(w.id%2))*3.65 if typ=='bungalow' else (6 if typ=='apartments' else (5+int(id/29)) if l*b<1200 else (7+(w.id%13)))*3.3
            self.blocks.append([round(c,2) for c in [x,y,l,b,height,a]])
    u=Outer();u.apply_file(str(root/'geo/full.osm.pbf'),locations=True)
    print('distant buildings',len(u.blocks),flush=True)
    np.savez_compressed(root/'geo/distant.npz',buildings=np.array(u.blocks,dtype=np.float32))
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('input',choices=['terrain','buildings'])
    cfg=args.parse_args()
    if cfg.input=='terrain':dem()
    else:blockmap()
