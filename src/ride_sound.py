"""Original uninterrupted stereo street soundtrack for the R01 flight.

Use Python with numpy/scipy/soundfile after ride_field.py. The source field
is sampled from the packed .blend. Ears are offset in camera coordinates.
Per-emitter delays use relative motion at the speed of sound. Broad surfaces
damp high frequencies. Additional colour, late reflections, signal levels
and wind are sound design choices. This is an illustrative virtual recording.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d,uniform_filter1d
from scipy import signal
from score import seconds,noise,hall,level,band,add,envelope,brush,rms,SR,TOTAL,TAU
T=np.arange(1440)/24.
SOUND_SPEED=343.
def interp(t,source):
    return np.interp(t,T,source)
def power(x):
    return 20.*np.log10(max(1.e-9,rms(x)))
def road_wave(r,t,velocity,kind):
    """Tyre noise, motor, air, intermittent pavement and wheel harmonics."""
    v=np.maximum(0.,velocity)
    fraction=(v/10.6)**1.18
    tread=noise(r,t,300,1910)+.46*noise(r,t,1427,4882)+.19*noise(r,t,4331,9007)
    texture=noise(r,t,11,32)
    low=noise(r,t,73,297)+.68*noise(r,t,47,95)
    flutter=noise(r,t,2.,6.)
    wheel=TAU/SR*np.cumsum(v/(TAU*r.uniform(.29,.365)))
    electric=kind in (7,8,10,11,12)
    pulse=TAU/SR*np.cumsum((r.uniform(12.2,15.4)+v*r.uniform(1.156,2.467))*(1.+.0098*flutter))
    grit=.094*texture+.071*np.sin(wheel)+.051*np.sin(wheel*2.)+.845
    rubber=(.163+fraction)*(.676*tread+.45*low)*grit
    if electric:
        f=TAU/SR*np.cumsum(66.+v*59.)
        motor=.071*np.sin(f)+.042*np.sin(1.987*f)+.028*np.sin(3.91*f)
    else:
        motor=.466*np.sin(pulse*2.)+.246*np.sin(pulse*3.01)+.147*np.sin(pulse*4.)+.096*np.sin(pulse*6.)
    return rubber+motor*(.45+.55*fraction)+(.173+.11*fraction)*low

def rail_wave(r,t,velocity,k):
    """Track impulse pairs, traction harmonics and low-frequency viaduct vibration."""
    v=np.maximum(.05,velocity)
    length=np.cumsum(v)/SR
    spin=TAU/SR*np.cumsum(78.6+v*11.74)
    drive=(np.sin(spin)+.451*np.sin(spin*2.007)+.327*np.sin(spin*3.009))*.24
    grit=(noise(r,t,34,95)+.791*noise(r,t,118,275))
    contact=noise(r,t,360,1130)+.343*noise(r,t,1302,3980)
    brake=noise(r,t,1141,1222,4)+.701*noise(r,t,2299,2444,4)
    jitter=.098*noise(r,t,18,31)
    shudder=(.98+.126*np.sin(TAU*length/2.36+k)+jitter)
    ticks=np.zeros(len(t))
    for x in np.arange(.63+r.uniform(0,.51),length[-1],9.79):
        for d in (0.,2.18):
            i=np.searchsorted(length,x+d)
            n=min(len(t)-i,int(.293*SR))
            if n<32:continue
            u=t[:n]
            sound=(.78*noise(r,u,97,482)+.457*noise(r,u,1142,3485))*np.exp(-46.*u)
            sound+=.94*(np.sin(TAU*82.5*u)+.83*np.sin(TAU*220.*u))*np.exp(-23.*u)
            ticks[i:i+n]+=sound*envelope(u,0.,.00145)*r.uniform(.71,1.19)
    y=(.632*grit+.453*contact)*shudder+.10*brake+drive+.922*ticks
    return y*(.135+.906*np.minimum(1.,v/13.6))
def foreground(field,r):
    src,head,right,dist,clear,kinds=[field[k] for k in ('sources','eye','right','distance','audible','types')]
    v=np.linalg.norm(np.gradient(src,1./24,axis=1),axis=-1)
    count=len(kinds)
    autos=np.zeros((TOTAL,2),'f4')
    trains=np.zeros_like(autos)
    cue=[]
    for i in np.argsort(dist.min(1)):
        rail=i>=count
        radius=98. if rail else 61.
        d=dist[i]
        ix=np.flatnonzero((d<radius)&(v[i]>1.45))
        if not len(ix):continue
        if not rail and d.min()>46.5 and v[i].max()<3.1:continue
        near=int(d.argmin())
        start=max(0,int(ix[0])-9)
        stop=min(1440,int(ix[-1])+12)
        origin=start/24.
        local=seconds((stop-start)/24.)
        if len(local)<SR*.13:continue
        t=local.astype(float)+origin
        idx=slice(start*2000,stop*2000)
        vel=interp(t,v[i])
        # Simulate propagation in the time domain, using the source at the
        # estimated time of emission and listener orientation at reception.
        first=src[i]-head
        r0=d/SOUND_SPEED
        pos=np.column_stack([interp(T-r0,a) for a in src[i].T])
        delta=pos-head
        moving_dist=np.linalg.norm(delta,axis=1)
        azimuth=np.sum(delta*right,axis=1)/moving_dist
        dry=rail_wave(r,local,vel,i-count) if rail else road_wave(r,local,vel,int(kinds[i]))
        gain=r.uniform(1.21,1.57) if rail else r.uniform(.494,.87)
        variable=interp(t,moving_dist)
        pan=interp(t,azimuth)
        visible=interp(t,gaussian_filter1d(clear[i].astype(float),2.3))
        amp=gain*(7.25/(variable+2.9))**1.173
        amp*=brush(local,0.,len(local)/SR,.266,.33)*(1.-envelope(variable,radius*.679,radius*.317))
        dry=band(dry,31.,13755.)
        bass=band(dry,28.,373. if rail else 548.)
        mid=band(dry,366. if rail else 537.,2365.)
        top=band(dry,2224.,11670.)
        lo=(.628 if rail else .322)+( .372 if rail else .678)*visible
        mi=(.258 if rail else .132)+( .742 if rail else .868)*visible
        hi=(.058+.941*visible)*np.exp(-variable/137.)
        sample=np.arange(len(local),dtype=float)
        dest=trains if rail else autos
        for ch,side in [(0,-1.),(1,1.)]:
            shadow=.5*(1.-side*pan)
            ear=delta-right*(.0875*side)
            lag=interp(t,np.linalg.norm(ear,axis=1))/SOUND_SPEED
            u=sample-lag*SR
            wave=np.interp(u,sample,bass,left=0.)*lo
            wave+=np.interp(u,sample,mid,left=0.)*mi*(1.-.155*shadow)
            wave+=np.interp(u,sample,top,left=0.)*hi*(1.-.589*shadow)
            dest[idx,ch]+=amp*wave*np.sqrt(.5+.278*side*pan)
        cue.append(dict(kind='rail' if rail else 'road',source=int(i-count if rail else i),
                        closest_s=round(float(T[near]),4),distance_m=round(float(d[near]),3),
                        speed_m_s=round(float(v[i,near]),3),direct=bool(clear[i,near]),azimuth=round(float(azimuth[near]),5)))
    return autos,trains,cue

def space(field,r,t):
    """Smooth 24 Hz visibility samples to shape diffuse and reflected energy."""
    sky=field['dirs'][:,2]>.25
    top=field['dirs'][:,2]>.63
    side=np.abs(field['dirs'][:,2])<.36
    ret=field['returns']
    up=(ret[:,sky]>92.).mean(1)
    canopy=np.clip((10.-ret[:,top])/6.,0.,1.).mean(1)
    close=np.mean(np.exp(-ret[:,side]/18.),axis=1)
    def follow(data,smooth):
        return interp(t,gaussian_filter1d(data.astype(float),smooth))
    roof=follow(canopy,2.35)
    walls=follow(close,4.76)
    opaque=follow(1.-up,2.84)
    wind=follow(np.linalg.norm(np.gradient(field['eye'],1./24,axis=0),axis=1)/19.,6.)
    height=interp(t,np.maximum(1.,field['eye'][:,2]))
    sky_wind=(.63+.6*height/37.)*(.31+.73*wind)*(.961-.72*opaque)
    diffuse=np.zeros((TOTAL,2),'f4')
    rumble=noise(r,t,71,262)
    # A gentle campus fade responds to northing, independent of the edit.
    campus=envelope(interp(t,field['eye'][:,1]),146.,150.)
    for ch in range(2):
        traffic=.354*noise(r,t,48,168)+.659*noise(r,t,142,461)+.481*rumble+.468*noise(r,t,493,1831)+.256*noise(r,t,1467,4743)
        air=.427*noise(r,t,107,241)+.24*noise(r,t,211,820)+.152*noise(r,t,752,3122)
        leaves=noise(r,t,2465,6186)+.447*noise(r,t,973,3271)
        gusts=.81+.121*np.sin(3.216*t)+.06*np.cos(t*5.11+ch*2.31)+.05*np.sin(8.72*t+ch*1.711)
        base=(.109+.026*walls-.013*roof)*(1.-.57*campus)
        diffuse[:,ch]+=traffic*base*(1.+.117*np.sin(.913*t+ch))+.138*air*sky_wind*gusts
        diffuse[:,ch]+=leaves*gusts**1.7*(.0057+.028*campus+.013*brush(t,13.,21.,2.,4.))
    # A few distant, overlapping calls near the trees, no recorded sounds.
    for start,az,k in [(51.59,.346,1.05),(51.884,.211,1.13),(53.54,-.657,.953),(54.97,-.47,.868),
                       (55.388,-.376,.88),(57.31,.72,1.124),(57.482,.704,1.293),(58.17,.608,1.032)]:
        dur=r.uniform(.12,.27);u=seconds(dur)
        freq=k*np.interp(u/dur,[0.,.214,.659,1.],[2884.,2352.,3019.,2647.])+37.*np.sin(132.*u+start)
        w=TAU/SR*np.cumsum(freq)
        bird=np.sin(w)+.136*np.sin(2.014*w)+.106*noise(r,u,2117.,4933.)
        add(diffuse,start,bird*brush(u,0.,dur,dur*.236,dur*.52),r.uniform(.039,.085),az)
    return diffuse,roof,walls,opaque


def process(path,out):
    np.random.seed(1361)
    r=np.random.default_rng(703473)
    field=dict(np.load(path))
    t=seconds(60)
    traffic,rail,events=foreground(field,r)
    diffuse,roof,walls,opaque=space(field,r,t)
    print('emitters',len(events),'levels before mix',*[round(power(x),2) for x in (traffic,rail,diffuse)],flush=True)
    # Keep a fraction of the viaduct vibration radiating from the underside.
    structure=band(rail,38.,148.,3)
    y=diffuse+traffic*.656+rail*.656+structure*(.648*roof)[:,None]
    exterior=(.08+.52*walls+.42*opaque)[:,None]*y
    tunnel=(.11*walls+.88*roof)[:,None]*y
    early=hall(tunnel,r,.976,.126,.905,4126.,53.)-tunnel
    late=hall(exterior,r,1.204,.224,.493,3483.,116.)-exterior
    y=y+.61*early+.73*late
    y=band(y,35.,14815.)*brush(t,0.,59.999,.821,2.13)[:,None]
    energy=np.sqrt(np.maximum(1.e-10,uniform_filter1d(np.mean(y*y,axis=1),int(SR*.303))))
    printable=[]
    for i in range(60):
        row=slice(i*SR,(i+1)*SR)
        printable.append([i]+[round(float(power(x[row])),3) for x in (traffic,rail,diffuse,y)])
    # Slowly changing linked gain retains the stereo image, followed by
    # peak normalization and headroom for re-encoding to AAC.
    detector=np.maximum(energy,.151)
    y*=((detector/.151)**(-.549))[:,None]
    y=level(y,-21.32)
    y*=min(1.,.803/np.max(np.abs(y)))
    out.mkdir(exist_ok=True,parents=True)
    print('mix',round(power(y),3),'peak',round(20*np.log10(np.max(abs(y))),3),'corr',np.corrcoef(y.T)[0,1])
    assert np.isfinite(y).all()
    sf.write(out/'AlongChengfu.wav',y,SR,subtype='PCM_24')
    (out/'continuity.json').write_text(json.dumps(dict(emitters=events,levels_before_compression=printable,
            rms_dbfs=power(y),peak_dbfs=20.*np.log10(np.max(abs(y))),sample_rate=SR,seconds=60,ray_count=int(field['rays'][0])),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--field',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('sound'))
    a=p.parse_args()
    process(a.field,a.out)

