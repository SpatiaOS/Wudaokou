"""五道口 · Between stations. 24 fps, one sun and one world.

All poses are surveyed in the shared east/north/up metric coordinate frame.
sample(number,frame) is also used for offline clearance and image checks.
The delivered project stores conventional, self-contained Blender keyframes
and markers. The editor can move cameras or remove every camera, independently
of the city, traffic, rolling stock, weather and light.
"""
import json,math
from math import cos,sin,pi,hypot,sqrt
import metro
STARTS=(1,157,276,444,556,677,788,880,972,1092,1224,1320,1441)
NAMES=('五道口上空  /  Wudaokou','十三号线  /  Southbound','成府路  /  Chengfu Road',
       '五道口购物中心  /  U-Center','华清嘉园  /  Huaqing','清华科技园  /  TusPark',
       '双清路  /  Shuangqing Road','清华大学  /  Southeast gate','落日  /  Late sun',
       '驶向上地  /  Northbound','胜算之门  /  The portal','原点大厦  /  Blue hour')
def shot(f):
    import bisect
    return max(1,min(len(NAMES),bisect.bisect_right(STARTS,f)))
def times(n):return STARTS[n-1],STARTS[n]-1
def mix(a,b,u):
    if type(a) in (tuple,list):return tuple(mix(x,y,u) for x,y in zip(a,b))
    return (1.-u)*a+u*b
def soft(t,amount=.32):
    return t+amount*t*(1.-t)*(2.*t-1.)
def turn(a,b,u,c):
    return tuple(y+4.*u*(1.-u)*k for y,k in zip(mix(a,b,u),c))
def nose(f,num):
    p,ang=metro.train_pose(f,num)
    return p[0]-9.548*sin(ang),p[1]+9.548*cos(ang),p[2]+2.136
def ch(x,offset=0.):
    return -44.50+.0341*(x-56.)+offset
def tus(x,y,z):
    a=.02665
    return (-537.67+x*cos(a)-y*sin(a),37.7+x*sin(a)+y*cos(a),z)
def ai(x,y,z):
    a=-.68
    return (-318.35+x*cos(a)-y*sin(a),-7.01+x*sin(a)+y*cos(a),z)
def sample(n,f,variant=0):
    first,last=times(n)
    t=(f-first)/(last-first);u=soft(t,.25)
    focus=0.;ap=5.6;roll=0.;shift=0.
    if n==1:
        eye=turn((-137.,249.,147.),(-29.,130.,77.8),u,(10.,14.,-3.))
        to=mix((42.,-48.,8.49),(52.,-55.,8.84),u)
        lens=35.
    elif n==2:
        x,y,z=nose(f,0)
        v=soft(t,.31)
        gap=mix(51.4,22.4,v)
        cy=y-gap
        eye=(metro._axis(cy)[0]+2.14+.214*sin(pi*t),cy,mix(8.59,8.36,v))
        to=(x+mix(2.36,1.74,v),y+.75,8.41)
        lens=91.;ap=4.5;focus=gap+.84
    elif n==3:
        x=mix(-42.,84.,soft(t,.094))
        z=2.743-1.044*soft(t,.68)
        y=ch(x,-1.932)
        eye=(x,y,z)
        yaw=.073-.064*math.sin(2.63*t)-.28*t**5
        slope=.057+.025*sin(pi*t)-.104*soft(t,.92)+.132*t**5
        to=(x+42.,y+42.*yaw,z+42.*slope)
        lens=29.7;focus=22.5;ap=6.7
    elif n==4:
        eye=turn((99.02,-38.21,8.15),(126.,-35.6,6.73),u,(0.,2.35,-.12))
        to=mix((156.,-107.,15.6),(165.6,-105.,15.25),u)
        lens=21.37;shift=.117
    elif n==5:
        seconds=(f-first)/24.
        x=mix(-126.16,-133.43,soft(t,.085))
        y=mix(-75.64,-78.19,u)+.0324*sin(seconds*1.54*pi+.64)
        z=1.735+.019*cos(seconds*3.08*pi)
        eye=(x,y,z)
        to=mix((-149.85,-85.7,3.758),(-149.,-84.51,2.365),u)
        lens=31.9;focus=11.4;ap=4.
    elif n==6:
        v=soft(t,.26)
        eye=tus(mix(-3.61,1.24,v),mix(-101.64,-26.77,v),mix(13.29,14.17,v)+1.48*sin(pi*v))
        to=tus(mix(1.67,.08,v),mix(-42.,16.,v),mix(13.65,25.55,v))
        lens=25.77;ap=7.1;focus=25.
    elif n==7:
        v=mix(14.,-21.,u)
        eye=(-242.01+v,351.61+1.055*v,2.72-.537*u)
        to=mix((-349.,256.,13.19),(-343.,258.,11.83),u)
        lens=40.74;focus=62.
    elif n==8:
        eye=turn((-372.45,299.72,2.47),(-375.24,317.32,1.565),u,(-.18,0.,-.135))
        to=mix((-375.44,341.,3.15),(-375.75,341.,2.186),u)
        lens=46.;ap=6.3
    elif n==9:
        x=mix(70.,15.,soft(t,.085))
        eye=(x,ch(x,4.989),2.621-.47*u)
        to=(-198.,-58.,mix(9.1,10.8,u))
        lens=48.;focus=34.2
    elif n==10:
        x,y,z=nose(f,1)
        eye=turn((77.,42.,12.61),(105.,86.,30.34),u,(1.42,.17,-.91))
        to=(x-1.,y-10.29,9.86)
        lens=37.;ap=4.5
    elif n==11:
        eye=ai(mix(-11.12,4.62,u),mix(-25.42,-23.6,u),mix(1.95,2.383,u))
        to=ai(mix(-1.24,1.24,u),-2.64,mix(4.41,5.45,u))
        lens=27.45;shift=.028;ap=4.
    elif n==12:
        u=soft(t,.462)
        eye=turn((-366.,-92.,26.95),(-414.3,-109.6,55.8),u,(2.06,2.66,4.58))
        to=mix((-303.,5.92,17.16),(-300.,4.,14.9),u)
        lens=24.18;shift=.022
    else:raise ValueError(n)
    return dict(name='%02d_%d_%04d'%(n,variant,f),eye=eye,to=to,lens=lens,f=f,shift=shift,aperture=ap,focus=focus or math.dist(eye,to),roll=roll)
def linear(item):
    if item.animation_data and item.animation_data.action:
        for fc in item.animation_data.action.fcurves:
            for key in fc.keyframe_points:key.interpolation='LINEAR'
def setup(city):
    import bpy
    from mathutils import Vector,Quaternion
    from assemble import camera
    scene=city.sc
    scene.cycles.samples=672;scene.cycles.adaptive_min_samples=96
    scene.cycles.adaptive_threshold=.0054
    cams=[]
    for n,title in enumerate(NAMES,1):
        first,last=times(n)
        row=sample(n,first)
        name='%02d   %s'%(n,title)
        ob=camera(city,row['eye'],row['to'],row['lens'],name,row['shift'],row['aperture'])
        cams.append(ob)
        ob.rotation_mode='QUATERNION'
        lens=ob.data
        lens.dof.aperture_blades=9
        lens.passepartout_alpha=1.
        marker=scene.timeline_markers.new('%02d   %s'%(n,title.split('  /  ')[0]),frame=first)
        marker.camera=ob
        prev=None
        for frame in range(first-2,last+3):
            row=sample(n,frame)
            ob.location=row['eye']
            q=(Vector(row['to'])-ob.location).to_track_quat('-Z','Y')
            if row['roll']:q=q@Quaternion((0.,0.,1.),row['roll'])
            if prev is not None and q.dot(prev)<0.:q.negate()
            prev=q;ob.rotation_quaternion=q
            ob.keyframe_insert('location',frame=frame)
            ob.keyframe_insert('rotation_quaternion',frame=frame)
            lens.dof.focus_distance=row['focus']
            lens.dof.keyframe_insert('focus_distance',frame=frame)
        linear(ob);linear(lens)
        ob['frames']=[first,last]
    scene.camera=cams[0];scene.frame_set(1)
    return cams
def storyboard(sc,variants=(0,),steps=3):
    for n in sc:
        a,b=times(n)
        for v in variants:
            for i in range(steps):yield sample(n,round(mix(a,b,i/max(1,steps-1))),v)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('first',type=int)
    p.add_argument('last',type=int)
    p.add_argument('--steps',type=int,default=3)
    p.add_argument('--versions',type=int,nargs='+',default=[0])
    a=p.parse_args()
    print(json.dumps(list(storyboard(range(a.first,a.last+1),a.versions,a.steps)),indent=1))
