"""Check native car animation against other cars and against fixed road users.

Uses 2D oriented rectangles at each integer frame and checks total rim spin
against hub distance. Mirrors are included. Does not simulate traffic rules or
test every off-road prop. Input data are exported by clearance.py.
"""
from pathlib import Path
import math,sys,json,argparse
import numpy as np
from scipy.spatial import cKDTree
from traffic import AXLE,CARS
import film
def shape(idx):
    return CARS[idx if idx<11 else 7][1:3]
def halfextent(theta,LW,angle):
    d=theta-angle
    return .5*(np.abs(np.cos(d))*LW[...,0]+np.abs(np.sin(d))*LW[...,1])
def gap(p,q,a,b):
    delta=p[...,:2]-q[...,:2]
    out=None
    for axis in (p[...,2],p[...,2]+np.pi*.5,q[...,2],q[...,2]+np.pi*.5):
        clearance=np.abs(delta[...,0]*np.cos(axis)+delta[...,1]*np.sin(axis))
        clearance-=halfextent(p[...,2],a,axis)+halfextent(q[...,2],b,axis)
        out=clearance if out is None else np.maximum(clearance,out)
    return out
def verify(info,rows):
    reg=info['model_id'];p=info['poses'].astype(float)
    tracks=rows['mobility']['stats']['traffic']
    count=len(p)
    assert count==len(tracks) and p.shape[1]==1440
    assert all(n[1]==reg[i] for i,n in enumerate(tracks))
    sz=np.array([shape(j) for j in reg])
    fixed=[];dims=[];kinds=[]
    for x,y,z,a,idx in rows['mobility']['stats']['car_positions']:
        fixed.append((x,y,a));dims.append(shape(int(idx)));kinds.append('parked')
    for x,y,z,a,idx in rows['mobility']['stats']['bike_positions']:
        fixed.append((x,y,a));dims.append((1.69,.72 if idx else .61));kinds.append('bike')
    for x,y,a in info['buses']:
        fixed.append((x,y,a));dims.append((11.98,2.67));kinds.append('bus')
    for x,y,z,h in rows['flora']['stats']['core_plants']:
        fixed.append((x,y,0.));dims.append((.434,.434));kinds.append('tree')
    fixed=np.array(fixed,dtype=float);dims=np.array(dims,dtype=float)
    static=cKDTree(fixed[:,:2])
    bad={};groups={};mins={};check_count=0
    def record(kind,dist,i,j,f):
        data=(int(i),int(j),int(f)+1)
        if kind not in mins or mins[kind]['separation_m']>dist:
            mins[kind]=dict(separation_m=round(float(dist),5),ids_frame=data,point=p[i,f,:2].round(2).tolist())
        if dist<0:
            key=str((kind,int(i),int(j)))
            if key not in bad or bad[key]['overlap_m']<-dist:
                bad[key]=dict(group=kind,ids_frame=data,overlap_m=round(float(-dist),5),xy=p[i,f].round(3).tolist(),
                    other_xy=(p[j,f] if kind=='moving' else fixed[j]).round(3).tolist(),track=tracks[i],other=tracks[j] if kind=='moving' else None)
    for k,q in enumerate(p.transpose(1,0,2)):
        i,j=cKDTree(q[:,:2]).query_pairs(7.8,output_type='ndarray').T
        if len(i):
            v=gap(q[i],q[j],sz[i],sz[j]);check_count+=len(v)
            h=v.argmin()
            record('moving',v[h],i[h],j[h],k)
            for h in np.where(v<0)[0]:record('moving',v[h],i[h],j[h],k)
        coo=cKDTree(q[:,:2]).sparse_distance_matrix(static,9.4,output_type='coo_matrix')
        i,j=coo.row,coo.col
        if len(i):
            v=gap(q[i],fixed[j],sz[i],dims[j]);check_count+=len(v)
            types=np.asarray([kinds[b] for b in j])
            for kind in set(types):
                a=np.flatnonzero(types==kind)
                h=a[np.argmin(v[a])]
                record(kind,v[h],i[h],j[h],k)
            for h in np.where(v<0)[0]:record(kinds[j[h]],v[h],i[h],j[h],k)
    travel=np.linalg.norm(np.diff(p[:,:,:2],axis=1),axis=2)
    speed=travel*24.
    radii=np.array([AXLE[idx if idx<11 else 7][2] for idx in reg])
    rotation=info['wheels'].astype('f8')
    equal=np.max(np.abs(rotation[:,1,:]-rotation[:,0,:]))
    rolling=(rotation[:,0,-1]-rotation[:,0,0])*radii
    err=np.abs(rolling-travel.sum(axis=1))
    c=np.array([film.sample(film.shot(i),i)['eye'] for i in range(1,1441)])
    movers_section={}
    for n in range(1,len(film.NAMES)+1):
        first,last=film.times(n)
        q=p[:,first-1:last];ds=q[:,:,:2]-c[None,first-1:last,:2]
        x=ds[:,:,0]*np.cos(q[:,:,2])+ds[:,:,1]*np.sin(q[:,:,2])
        y=-ds[:,:,0]*np.sin(q[:,:,2])+ds[:,:,1]*np.cos(q[:,:,2])
        dx=np.maximum(0.,np.abs(x)-.5*sz[:,0,None])
        dy=np.maximum(0.,np.abs(y)-.5*sz[:,1,None])
        dz=np.maximum(0.,c[None,first-1:last,2]-np.array([CARS[j if j<11 else 7][3]+(.147 if j>=11 else 0.) for j in reg])[:,None])
        ds=np.sqrt(dx*dx+dy*dy+dz*dz)
        ix,jx=np.unravel_index(ds.argmin(),ds.shape)
        movers_section[n]=[round(float(ds.min()),4),int(ix),int(first+jx)]
    return dict(frames=1440,cars=count,fixed_records=len(fixed),broad_phase_pairs=check_count,
                minimum_projected_clearance=mins,
                overlaps=list(bad.values()),maximum_speed_kmh=round(float(speed.max()*3.6),2),
                max_axle_angle_difference_rad=round(float(equal),6),rolling_distance_error_m=round(float(err.max()),5),
                min_distance_to_moving_car_envelope_by_shot=movers_section)
if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('name')
    par.add_argument('--work',default='work')
    a=par.parse_args()
    root=Path(a.work)
    r=verify(np.load(root/('routes_'+a.name+'.npz')),json.loads((root/('stats_'+a.name+'.json')).read_text()))
    (root/('traffic_'+a.name+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print('Overlaps',len(r['overlaps']),r.pop('overlaps')[:3])
    print(r)
