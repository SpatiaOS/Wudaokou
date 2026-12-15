"""Original stereo instrumental '换乘之前 / Before the change'.

Synthesize the 48 kHz 24-bit score and city beds from oscillators and
filtered noise. No recorded music, speech, library sounds or downloads.
The urban sound field uses the exported Blender vehicle and camera paths.
Run with python src/score.py --routes <poses.npz> --out sound.
"""
from pathlib import Path
import math,argparse,json
import numpy as np
import scipy.signal as sp
import soundfile as sf
import film,metro
SR=48000;TOTAL=SR*60;TAU=math.tau
def seconds(d):return np.arange(round(d*SR),dtype=np.float32)/SR
def rms(x):return float(np.sqrt(np.mean(x*x,dtype=np.float64)))
def level(x,db):return x*(10**(db/20)/max(1e-12,rms(x)))
def envelope(t,start,fade=.1):
    k=np.clip((t-start)/fade,0.,1.)
    return k*k*(3.-2.*k)
def brush(t,a,b,fade=.09,tail=None):
    return envelope(t,a,fade)*(1.-envelope(t,b-(tail or fade),tail or fade))
def band(x,lo,hi,n=2):
    typ='bandpass' if lo and hi else 'highpass' if lo else 'lowpass'
    arg=[lo,hi] if lo and hi else lo or hi
    return sp.sosfilt(sp.butter(n,arg,typ,fs=SR,output='sos'),x,axis=0).astype('f4')
def noise(r,t,lo,hi,n=2):
    return level(band(r.standard_normal(t.shape,dtype='f4'),lo,hi,n),0.)
def add(dst,start,mono,gain,pan=0.):
    pos=round(start*SR);a=max(0,pos);b=min(pos+len(mono),len(dst))
    if b<=a:return
    s=slice(a-pos,b-pos)
    v=mono*gain
    dst[a:b,0]+=(v*np.sqrt(.5-.5*pan))[s]
    dst[a:b,1]+=(v*np.sqrt(.5+.5*pan))[s]
def hall(x,r,length,decay,depth,hicut=6300.,lowcut=170.):
    """Filtered, decorrelated early reflections plus an exponential stereo tail."""
    dry=np.array(x);out=np.array(x);t=seconds(length)
    for ch in (0,1):
        h=noise(r,t,lowcut,hicut,2)*np.exp(-t/decay)*envelope(t,.018,.053)*(1-envelope(t,length-.23,.22))
        h*=.38/np.linalg.norm(h)
        for a,f in ((.022,.27),(.043,.21),(.076,.149),(.113,.093),(.187,.077),(.319,.062)):
            h[round((a+r.uniform(-.0024,.004))*SR)]+=f*r.choice([-1,1])
        main=.72*dry[:,ch]+.28*dry[:,1-ch]
        out[:,ch]+=depth*sp.oaconvolve(main,h)[:len(main)]
    return out
def freq(m):return 440.*2**((m-69)/12.)
def key(tone,v,r,mode=0):
    f=freq(tone)*r.uniform(.99931,1.00072)
    dur=4.64 if mode!=2 else 3.16
    t=seconds(dur);y=np.zeros_like(t)
    if mode==0:
        # Felt hammer. Slight inharmonicity, paired strings and a separate soundboard.
        weight=[.78, .454, .261, .198, .07, .076, .041, .021, .027, .01, .012, .006]
        detune=r.uniform(.00065,.0022)
        for j,a in enumerate(weight,1):
            ff=f*j*(1.+.000069*j*j)
            if ff>11400:break
            decay=(2.184/(1.+.0017*f))/(j**.616)
            d=np.exp(-t/decay)*(.67+.33*np.exp(-t/.172))
            a*=r.uniform(.81,1.108)*(.31+.69*v**.67 if j>2 else 1.)
            p=r.uniform(-1.03,1.03);theta=t*(TAU*ff)
            y+=a*d*(.695*np.sin(theta+p)+.305*np.sin(theta*(1+detune)+p+.534))
        y*=envelope(t,0.,.0089)
        y+=.061*noise(r,t,135,1951)*np.exp(-t/.027)*envelope(t,0.,.005)
        y+=.073*np.exp(-t/.117)*np.sin(TAU*t*r.uniform(138,188))*envelope(t,0.,.021)
    elif mode==1:
        for k,a in enumerate((.92,.37,.115,.071,.016,.021),1):
            phase=t*(TAU*k*f)+.058*k*np.sin(TAU*t*.527)
            y+=a*np.sin(phase)*np.exp(-t/(1.79/k**.418))
        y*=envelope(t,0,.081)
    elif mode==2:
        for k,a in [(1.,.77),(2.012,.372),(2.997,.089),(4.073,.273),(6.864,.154),(10.794,.061)]:
            y+=a*np.sin(TAU*t*k*f+r.uniform(-.1,.1))*np.exp(-t*(1.96+.48*k))
        y*=envelope(t,0,.0047)
        y+=.039*noise(r,t,525,3477)*np.exp(-t/.013)*envelope(t,0,.0031)
    else:
        for k,a in [(1.,.77),(2.,.31),(3.,.15),(4.,.063),(5.,.07),(6.,.02)]:
            for z in (-1.,1.):
                phase=TAU*t*(k*f+r.uniform(.11,.53)*z)+.16*np.sin(TAU*t*r.uniform(.49,1.39)+k)
                y+=a*np.sin(phase+r.uniform(0,TAU))
        y*=brush(t,0,4.57,1.164,2.904)*(.5+.167*np.sin(2.26*t+r.random()))
    return y*(1.-envelope(t,dur-.308,.29))*v
def music():
    r=np.random.default_rng(120413)
    # The main motif descends from F# to an open A and returns in the coda.
    # Each column is one 3-second bar with different upper extensions.
    bars=[
    (38,[50,57,61,66]),(38,[52,57,62,66]),(35,[47,54,57,62]),(35,[50,54,59,61]),
    (31,[50,55,59,64]),(33,[52,57,59,62]),(38,[50,57,62,66]),(37,[49,52,57,64]),
    (35,[47,54,59,62]),(31,[50,55,57,62]),(40,[52,55,59,66]),(33,[49,52,57,62]),
    (38,[50,54,57,64]),(42,[49,54,57,62]),(31,[50,55,59,62]),(33,[50,52,57,64]),
    (35,[47,54,57,62]),(31,[50,55,59,64]),(38,[50,57,62,66]),(38,[54,57,62,64])]
    line=[[(.30,69,.71),(1.39,66,.45),(2.13,64,.54)],
          [(.02,62,.691),(1.623,57,.41),(2.59,61,.31)],
          [(.37,62,.41),(1.17,69,.49),(2.41,66,.37)],
          [(.15,64,.32),(1.127,62,.336)],
          [(.08,59,.64),(1.18,64,.57),(1.558,66,.52),(2.244,69,.49)],
          [(.12,71,.572),(1.191,69,.41),(2.25,64,.43)],
          [(.13,66,.624),(.768,69,.316),(1.539,74,.521),(2.622,76,.399)],
          [(.39,73,.574),(1.543,69,.518),(2.266,64,.43)],
          [(.27,62,.534),(1.321,59,.415),(1.72,57,.393)],
          [(.435,59,.45),(1.523,62,.58),(2.288,66,.442)],
          [(.031,67,.625),(.849,66,.384),(1.524,64,.41),(2.353,59,.328)],
          [(.25,61,.378),(1.148,64,.383),(2.31,69,.45)],
          [(.67,66,.649),(1.792,64,.274),(2.265,62,.473)],
          [(.44,57,.379),(1.157,59,.444),(2.306,61,.532)],
          [(.027,62,.603),(.774,66,.327),(1.609,69,.41),(2.265,71,.413)],
          [(.153,76,.481),(1.155,74,.481),(1.859,69,.357)],
          [(.022,66,.434),(1.182,62,.374),(2.386,61,.317)],
          [(.287,59,.542),(1.204,62,.514),(1.926,64,.447),(2.253,69,.376)],
          [(.143,74,.603),(1.358,69,.411),(2.26,66,.427)],
          [(.033,62,.492),(.564,69,.286)]]
    soft=np.zeros((TOTAL,2),'f4');keys=soft.copy();air=soft.copy();low=soft.copy();pulse=soft.copy()
    for j,((root,ch),melody) in enumerate(zip(bars,line)):
        base=j*3.
        for i,note in enumerate(ch):
            add(air,base-.624+r.uniform(-.117,.117),key(note,.56 if i<2 else .48,r,3),.163,(-.51,.6,-.62,.477)[i])
        add(low,base+.057,key(root,.612 if j not in (0,19) else .392,r,1),.62,.025)
        if j in (2,5,6,7,10,11,13,14,15,16):
            add(low,base+1.526,key(root+12,.33,r,1),.49,-.04)
        for i in range(3 if j<19 else 2):
            add(soft,base+.132+i*.041+r.uniform(-.013,.016),key(ch[i],r.uniform(.225,.367),r),.462,(-.14,.201,-.24)[i])
        if j not in (0,3,8,12,18,19):
            arp=(1,3,2,1) if j%2 else (2,3,1,3)
            for n,(k,amp) in enumerate(zip(arp,(.31,.193,.26,.216))):
                t=base+.763+n*.563+r.uniform(-.018,.018)
                add(soft,t,key(ch[k],amp,r,2),.388,-.473*(1 if n%2 else -1))
        for dt,note,vel in melody:
            add(keys,base+dt,key(note,vel,r),.71,.203*math.sin(1.73*j+dt))
            if j in (0,1,6,7,9,14,15,17,18):
                add(keys,base+dt+.036,key(note+12,vel*.22,r,2),.48,-.272)
        if 4<=j<=17 and j not in (8,12):
            for k in ([0,2] if j not in (6,7,14,15) else [0,1.5,2.5]):
                t=seconds(.671)
                th=TAU*(48.7*t+2.6*(1-np.exp(-t/.046)))
                kick=np.sin(th)*envelope(t,0,.006)*np.exp(-t/.148)
                kick+=.15*noise(r,t,82,173)*np.exp(-t/.069)*envelope(t,0,.008)
                add(pulse,base+k*.75,kick,.312 if k==0 else .2)
            for k in (1.,3.):
                t=seconds(.311)
                snare=noise(r,t,699,4817)*np.exp(-t/.049)*envelope(t,0,.0038)+2.27*np.sin(t*TAU*508)*np.exp(-t/.018)
                add(pulse,base+.75*k+.013,snare,.039,.21 if k==1 else -.3)
            for k in range(8):
                t=seconds(.152)
                add(pulse,base+.19+k*.375+r.uniform(-.009,.008),noise(r,t,4436,10082)*np.exp(-t/.027)*envelope(t,0,.008),.016*(1.+.63*(k%2)),r.uniform(-.66,.69))
    keys=band(keys,97.,5742);soft=band(soft,112.,3516)
    echoes=np.zeros_like(keys)
    for j,amp in enumerate((.113,.056,.044),1):
        dt=round((.566*j)*SR)
        echoes[dt:]=echoes[dt:]+amp*keys[:-dt,::-1 if j%2 else 1]
    out=hall(soft+keys+echoes,r,3.01,.541,1.013,6240.,169.)
    out+=hall(air,r,3.642,.55,1.25,4280,193)
    out+=low+hall(pulse,r,1.068,.159,.313,7079.,347.)
    t=seconds(60)
    out*=(brush(t,0,59.996,.321,2.583)*np.interp(t,[0,3,5.81,6.83,11.34,13.,21.,23.87,27.,30.,35.,38.,42.,45.,47.,49.,51.,55.,58.,60.],
                 [.91,.87,.9,.76,.77,.87,.963,.81,.84,.88,.87,.854,1.,.96,.79,.83,.99,1.,.84,.78]))[:,None]
    return band(out,31.,13991.)
def traffics(poses,models,r):
    """Vehicle approach, tyre bands and engine speed from 24 Hz world transforms."""
    out=np.zeros((TOTAL,2),'f4');log=[]
    for n in [3,4,5,7,9,12]:
        start,end=film.times(n)
        f=np.arange(start,end+1)
        keyframes=[film.sample(n,v) for v in f]
        cam=np.asarray([i['eye'] for i in keyframes])
        axis=np.asarray([i['to'] for i in keyframes])-cam
        ax=axis[:,:2];ax/=np.linalg.norm(ax,axis=1,keepdims=True)
        right=ax[:,::-1]*[1,-1]
        cars=poses[:,f-1,:2]
        vel=np.linalg.norm(np.gradient(cars,axis=1)*24.,axis=2)
        delta=cars-cam[:,:2][None,:,:]
        dist=np.sqrt(np.sum(delta**2,axis=2)+(cam[:,2]-1.1)**2)
        times=(f-1)/24.
        hottest=dist.min(1).argsort()[:8]
        for node in hottest:
            di=dist[node];imin=di.argmin()
            if di.min()>36. or vel[node].max()<2.13:continue
            ts=times[di<min(di.min()*4.5+3.,39.)]
            ini=max(times[0],ts[0]-.371)
            last=min(times[-1]+1/24.,ts[-1]+.411)
            dur=last-ini
            if dur<.133:continue
            local=seconds(dur);q=local.astype(float)+ini
            interp=lambda x:np.interp(q,times,x)
            spread=np.clip((delta[node]*right).sum(1)/di,-1,1)
            pan=.77*interp(spread)
            dst=interp(di)
            speed=interp(vel[node])
            amp=(1./(1.+.044*dst**1.47))*(.321+.778*speed/11.)*brush(local,0,dur,.136,.256)
            amt=r.uniform(.36,.544)*{3:1.,4:.719,5:.7,7:.88,9:.95,12:.61}[n]
            tread=noise(r,local,319,1578)+.81*noise(r,local,99,413)+.285*noise(r,local,1720,5351)
            grit=noise(r,local,24,86)
            body=noise(r,local,57,111)
            doppler=343./(343.+np.clip(interp(np.gradient(di)*24),-50.,50.))
            ev=int(models[node]) in (7,8,10,11,12)
            rpm=r.uniform(1.9,3.1)*speed+14.
            ph=TAU/SR*np.cumsum(rpm*doppler*(1+.0029*np.sin(q*26.)))
            base=np.sin(ph*2)+.42*np.sin(ph*3)+.249*np.sin(ph*4)+.094*np.sin(ph*6)
            tone=base*(.173 if ev else .885)
            if ev:tone+=.067*np.sin(ph*14)+.039*np.sin(ph*19)
            add(out,ini,tread*(.84+.12*grit)+.493*body+tone,amp*amt,pan)
            log.append([int(n),int(node),round(times[imin],3),round(float(di.min()),2),round(float(spread[imin]),3)])
    return out,log
def railbed(r):
    """Rail/wheel beat, drive harmonics and speed-dependent broadband airflow."""
    y=np.zeros((TOTAL,2),'f4');log=[]
    # A cut bridges a little early into each train shot. Wheel rhythm is
    # tied to displacement. The speeds are from the two animation splines.
    for k,begin,end,fade,tail,level0,az in [
            (0,.2,6.57,6.011,.19,.124,.29),
            (0,5.921,12.32,.99,1.03,.672,-.185),
            (0,15.29,18.91,.91,1.163,.245,-.07),
            (1,40.825,45.83,.886,1.048,.156,-.218),
            (1,44.711,51.76,1.68,1.206,.656,.128)]:
        dur=end-begin;t=seconds(dur)
        tf=np.linspace(begin,end,int(dur*24)+3)
        p=np.array([metro.train_pose(v*24+1,k,0)[0] for v in tf])
        vel=np.linalg.norm(np.gradient(p,tf,axis=0),axis=1)
        speed=np.interp(t,tf-begin,vel)
        travelled=np.cumsum(speed)/SR
        ratio=np.minimum(1.,speed/17.)
        pan=az+.131*np.sin(t*1.46)
        window=brush(t,0,dur,fade,tail)
        if k==0 and begin==5.921:window*=.618+.448*envelope(t,.7,3.9)
        rumble=noise(r,t,33,97)+.52*noise(r,t,127,183)
        air=noise(r,t,188,742)+.46*noise(r,t,962,2310)+.298*noise(r,t,2092,6290)
        roll=.56*rumble*(.94+.143*np.sin(TAU*travelled/2.64))+.316*air*(.89+.091*np.sin(TAU*travelled/9.7))
        drive=TAU/SR*np.cumsum(29.+12.26*speed)
        inv=np.sin(drive*1.01)+.71*np.sin(drive*3.024)+.319*np.sin(drive*5.989)+.482*np.sin(drive*1.984)
        whine=.88*noise(r,t,1088,1189,3)+.387*noise(r,t,2348,2465,3)
        ticks=np.zeros_like(t)
        for mark in np.arange(2.85,travelled[-1],9.73):
            for ofs in (0,1.978):
                i0=np.searchsorted(travelled,mark+ofs)
                size=min(len(t)-i0,int(.237*SR))
                if size<24:continue
                u=t[:size];kicks=(noise(r,u,74,279)+.84*noise(r,u,1224,3458))*np.exp(-u*42.)
                ring=.78*np.sin(u*TAU*211.)*np.exp(-u*17.)+.64*np.sin(u*TAU*554.)*np.exp(-u*22.)
                ticks[i0:i0+size]+=(kicks+ring)*envelope(u,0,.0027)*r.uniform(.64,1.132)
        # Metal-carbody vibration and switching harmonics of a traction motor.
        motor=TAU/SR*np.cumsum(178.+42.*speed)
        carrier=.72*np.sin(motor+.24*np.sin(drive*2))+.28*np.sin(1.019*motor)
        spin=carrier*(.113+.03*np.sin(TAU*travelled/4.42))+.038*np.sin(motor*1.97)
        rail=.71*noise(r,t,388,422)+.53*noise(r,t,793,875)+.38*noise(r,t,1913,2074)
        sound=roll+inv*(.153 if k==1 else .107)+ticks*.754+whine*.043+spin*.659+rail*.098
        add(y,begin,sound,window*level0*(.493+.465*ratio),pan)
        add(y,begin+.021,noise(r,t,122,1253)*.256,window*level0*(.36+.47*ratio),-pan)
        log.append([k,begin,end,round(float(vel[0]),2),round(float(vel[-1]),2)])
    return y,log
def soundscape(routes):
    track=np.load(routes);r=np.random.default_rng(5148200)
    tires,near=traffics(track['poses'],track['model_id'],r)
    rail,train=railbed(r)
    t=seconds(60);fx=np.zeros_like(tires);distance=fx.copy()
    # A bed of diffuse traffic in the near distance. Attenuation and
    # spectrum change as the lens enters the station and the campus.
    ramp=np.interp(t,[0.,3.3,6.,8.2,10.8,11.6,14.,16.,18.,21.,23.1,24.,27.63,29.,31.3,33.6,35.9,37.5,39.9,40.6,43.,44.6,46.,50.7,53.,57.22,60.],
                     [.45,.49,.57,.49,.46,.87,.93,.93,.88,.71,.59,.683,.524,.45,.332,.83,.87,.45,.39,.74,.94,.91,.49,.436,.513,.62,.49])
    under=brush(t,15.97,17.31,.42,.424)+brush(t,40.32,42.72,.344,.435)
    diffuse=noise(r,t,64,223)
    for i in (0,1):
        motor=noise(r,t,81,342)+.981*diffuse+noise(r,t,40,86)*.58
        hiss=noise(r,t,394,1436)+.328*noise(r,t,1200,3195)+.176*noise(r,t,3723,6550)
        swell=(.816+.13*np.sin(2.17*t+.99*i)+.053*np.sin(3.973*t))
        distance[:,i]+=ramp*swell*(.114*motor+.10*hiss)*(1.+.15*under)
        # Fine leaves at human eye height. No voice, cadence of a crowd or footsteps.
        leaves=noise(r,t,1926,6947)
        breeze=brush(t,22.71,28.421,1.1,2.14)+brush(t,35.94,40.862,1.55,1.98)+.527*brush(t,50.75,55.83,1.42,.61)
        distance[:,i]+=leaves*breeze*(.036+.016*np.sin(6.71*t)+.008*np.sin(7.764*t+i*.17))
        distance[:,i]+=noise(r,t,106,914)*breeze*.056
    # Damped metal bicycle bells, two independent resonances. Ring is local.
    for when,az,v in [(23.913,.71,.238),(24.047,.673,.151),(34.872,.84,.081)]:
        u=seconds(1.524)
        bell=np.zeros_like(u)
        for f,a,decay in [(1133,.33,.118),(1572,.91,.275),(1586,.43,.448),(3431,.49,.197),(5214,.185,.071),(6921,.13,.044)]:
            bell+=a*np.sin(u*TAU*f)*np.exp(-u/decay)
        bell+=noise(r,u,744,4821)*np.exp(-u/.009)*.27
        add(fx,when,bell*brush(u,0,1.51,.0016,.211),v,az)
    # Small bird calls in the canopy outside the south-east gate.
    for when,az,v,factor in [(25.409,-.71,.069,.91),(25.637,-.62,.041,.866),(36.987,.553,.072,.99),(37.342,.514,.073,1.04),
                             (38.831,-.87,.06,1.197),(39.168,-.85,.059,1.141),(39.31,-.84,.031,1.199)]:
        u=seconds(.244);z=u/.243
        ps=TAU/SR*np.cumsum(np.interp(z,[0,.21,.442,.72,1.],[2420.,2797.,3320.,2333.,2518.])*factor+53*np.sin(116.*u))
        add(fx,when,(np.sin(ps)+.136*np.sin(ps*2.006))*brush(u,0,r.uniform(.157,.23),.046,.108),v,az)
    # A low wash of air across the top of the glass canopy.
    for i in range(2):fx[:,i]+=noise(r,t,55,392)*brush(t,27.37,33.476,2.137,1.285)*.095
    # Slab reflections last a fraction longer than the car under the bridge.
    covered=(distance+tires)*(under[:,None])
    bridge=hall(covered,r,.999,.127,1.091,4215,72)
    y=distance+.734*tires+rail+fx+.463*(bridge-covered)
    y=hall(y,r,.614,.107,.285,3727.,139.)
    y=band(y,32.,14720.)*brush(t,0.,59.969,1.258,2.32)[:,None]
    return y,dict(vehicles=near,train=train)
def master(y):
    # A linked stereo compressor, offline centred 210-ms detector.
    from scipy.ndimage import uniform_filter1d
    e=np.sqrt(np.maximum(1.e-12,uniform_filter1d(np.mean(y*y,axis=1),int(.211*SR))))
    red=np.maximum(1.,e/.111)**(-.481)
    return red[:,None]
def create(routes,out):
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    tune=level(music(),-21.799)
    town,log=soundscape(routes)
    town=level(town,-27.683)
    total=town+tune
    gain=master(total)
    fact=total*gain
    # Use the identical linked gain on both stems to keep the sum reversible.
    tune*=gain;town*=gain
    adj=min(.853/max(np.max(np.abs(fact)),np.max(np.abs(tune)),np.max(np.abs(town))),10**(-19.89/20)/rms(fact))
    for name,y in [('BeforeTheChange',tune),('City',town),('Wudaokou',town+tune)]:
        y*=adj
        print(name,'peak',round(float(np.max(abs(y))),4),'rms',round(20*np.log10(rms(y)),2),'LR correlation',round(np.corrcoef(y.T)[0,1],3),flush=True)
        sf.write(out/(name+'.wav'),y,SR,subtype='PCM_24')
    (out/'cues.json').write_text(json.dumps(log,ensure_ascii=False,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--routes',type=Path,default=Path('work/routes_v11.npz'))
    ap.add_argument('--out',type=Path,default=Path('sound'))
    arg=ap.parse_args()
    create(arg.routes,arg.out)
