"""One continuous, unbound third-person fly-through in the same city.

sample() derives a smooth metric camera path on native film time. install()
adds only the unbound R01 camera to the scouting collection. This route never
changes the master cameras, render visibility, buildings, lights, or motion.
Use R01 for an uninterrupted virtual flight from the east to the university.
"""
import math
from math import cos,sin,radians
from pathlib import Path
import numpy as np
# seconds, east, north, height, horizontal bearing, elevation, bank.
# Azimuth unwraps through north. A single spline covers all control points.
STATIONS=(
    (0,240.5,-9.,36.35,214.3,-4.47,0),
    (3.3,190.,-17.2,26.22,221.,-8.94,-1.3),
    (6.,146.,-26.61,14.32,241.,-7.,-2.6),
    (8.,114.,-32.1,7.27,258.,-6.,-1.4),
    (9.1,96.4,-33.48,3.99,264.7,-4.,-.64),
    (10.,82.,-33.925,2.435,267.,-1.,.02),
    (11.,66.,-34.492,2.011,267.8,.46,0),
    (12.,50.,-35.039,2.086,268.,.53,0),
    (13.25,30.,-35.695,2.06,268.,1.,0),
    (14.65,7.6,-36.539,2.37,267.3,2.,.34),
    (16.,-14.,-37.94,4.92,264.9,3.3,.713),
    (18.,-46.,-43.82,12.49,257.,-.5,.32),
    (20.4,-84.4,-50.6,19.65,244.,-4.6,-.931),
    (23.5,-134.,-56.94,23.8,236.,-6.13,-.95),
    (26.,-174.,-60.34,24.78,244.,-8.,-.37),
    (29.,-222.,-63.31,26.13,264.,-9.,.14),
    (31.5,-262.,-66.13,27.42,285.,-9.86,.27),
    (33.6,-295.6,-67.14,28.7,308.,-10.6,1.67),
    (35.55,-325.,-63.64,29.3,334.,-11.4,3.8),
    (37.1,-346.,-49.71,28.84,357.,-11.,4.6),
    (38.8,-359.54,-25.16,27.94,375.,-9.8,2.6),
    (40.8,-365.13,11.,26.31,372.,-7.39,.24),
    (43.4,-368.43,60.,24.29,354.,-6.91,-1.22),
    (47.,-371.82,129.,19.6,345.,-6.4,-.52),
    (50.5,-373.14,196.,12.53,354.,-6.25,1.1),
    (53.3,-372.847,249.,6.233,359.,-4.,.18),
    (55.4,-374.13,284.,3.978,360.,-1.26,-.35),
    (57.1,-374.97,304.,2.813,360.,.45,-.07),
    (58.6,-375.13,315.26,1.942,360.,1.85,0),
    (59.56,-375.1,319.05,1.67,360.,2.07,0),
    (60.,-375.1,319.34,1.65,360.,2.1,0))
def fit():
    data=np.array(STATIONS)
    t,y=data[:,0],data[:,1:]
    n=len(t)
    a=np.eye(n)
    b=np.zeros_like(y)
    h=np.diff(t)
    slope=np.diff(y,axis=0)/h[:,None]
    for j in range(1,n-1):
        a[j,j-1]=h[j-1];a[j,j]=2*(h[j-1]+h[j]);a[j,j+1]=h[j]
        b[j]=6*(slope[j]-slope[j-1])
    return t,y,np.linalg.solve(a,b)
TIMES,POSES,ACC=fit()
def pose(time):
    i=max(0,min(len(TIMES)-2,int(np.searchsorted(TIMES,time))-1))
    delta=TIMES[i+1]-TIMES[i]
    b=(time-TIMES[i])/delta;a=1.-b
    pos=a*POSES[i]+b*POSES[i+1]+((a*a-1)*a*ACC[i]+(b*b-1)*b*ACC[i+1])*(delta**2/6.)
    return tuple(float(v) for v in pos)
def sample(f):
    time=(f-1)/24
    x,y,z,a,b,c=pose(time)
    yaw,pitch=radians(a),radians(b)
    distance=18. if 8.<=time<16. else 32.
    to=(x+sin(yaw)*cos(pitch)*distance,y+cos(yaw)*cos(pitch)*distance,z+sin(pitch)*distance)
    pull=max(0.,min(1.,(time-52.15)/7.8))
    lens=22.67+5.83*pull**2*(3-2*pull)
    return dict(name=f'route{int(time//2):02d}_{f:04d}',f=f,eye=(x,y,z),to=to,lens=lens,roll=-radians(c),yaw=a%360,pitch=b)

def install(scene,collection):
    """Add an independent animated camera. No timeline marker is created."""
    import bpy
    from mathutils import Quaternion,Vector
    data=bpy.data.cameras.new('R01    从优盛到清华东门  ·  连续航线')
    data.sensor_width=36.;data.clip_start=.038;data.clip_end=56000.
    data.lens=sample(1)['lens'];data.display_size=.7
    data.dof.use_dof=True;data.dof.focus_distance=17.;data.dof.aperture_fstop=7.1
    data.dof.aperture_blades=9
    data.passepartout_alpha=.89
    cam=bpy.data.objects.new(data.name,data)
    cam.rotation_mode='QUATERNION'
    cam['route_id']='r01'
    cam['航线 / Virtual flight']='优盛广场 → 站下慢行通道 → 华清嘉园 → 原点大厦 → 中关村东路 → 东南门'
    collection.objects.link(cam)
    prev=None
    for frame in range(-1,1443):
        v=sample(frame)
        cam.location=v['eye']
        data.lens=v['lens']
        data.keyframe_insert('lens',frame=frame)
        q=(Vector(v['to'])-cam.location).to_track_quat('-Z','Y')@Quaternion((0.,0.,1.),v['roll'])
        if prev is not None and q.dot(prev)<0.:q.negate()
        prev=q.copy();cam.rotation_quaternion=q
        cam.keyframe_insert('location',frame=frame)
        cam.keyframe_insert('rotation_quaternion',frame=frame)
    # Camera and lens can share an action with distinct slots in Blender 4.5.
    # Sample both slots linearly between our baked poses, including the shutter.
    for item in (cam,data):
        anim=item.animation_data
        for layer in anim.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    if bag.slot==anim.action_slot:
                        for channel in bag.fcurves:
                            for key in channel.keyframe_points:key.interpolation='LINEAR'
                            channel.update()
    scene.frame_set(scene.frame_current)
    return cam
if __name__=='__main__':
    import sys,json
    path=Path(sys.argv[-1])
    pts=[sample(k) for k in range(1,1441)]
    path.write_text(json.dumps(pts,indent=1))
    speed=np.linalg.norm(np.diff([q['eye'] for q in pts],axis=0),axis=1)
    print(round(float(speed.sum()),2),'m, peak',round(float(speed.max()*24),2),'m/s')

