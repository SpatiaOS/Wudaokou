"""Decode and compare every stereo soundtrack to its original 24-bit mix."""
from pathlib import Path
import sys,json,subprocess,argparse,re,math
import numpy as np
from encode import ffprobe
def samples(f,stream):
    data=subprocess.check_output(['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-threads','3','-i',str(f),
        '-map',f'0:a:{stream}','-f','f32le','-c:a','pcm_f32le','pipe:1'])
    return np.frombuffer(data,dtype='<f4').reshape((-1,2))
def levels(f,stream,duration):
    a=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-threads','3','-i',str(f),
        '-map',f'0:a:{stream}','-t',str(duration),'-filter_threads','3','-af','ebur128=peak=true:framelog=verbose',
        '-f','null','-'],capture_output=True,check=True,text=True)
    text=a.stderr.split('Summary:')[-1]
    return [float(re.search(re.escape(k)+r':\s*(-?[\d.]+)',text).group(1)) for k in ['I','LRA','Peak']]
def audit(a):
    source=[a.mix]+([a.city] if a.city else [])
    streams=[s for s in ffprobe(a.master)['streams'] if s['codec_type']=='audio']
    assert len(streams)==len(source)
    result=[]
    for i,ref in enumerate(source):
        s=streams[i]
        assert int(s['sample_rate'])==48000 and int(s['channels'])==2
        x=samples(a.master,i)
        y=samples(ref,0)
        n=round(48000*a.seconds)
        assert n<=len(x)<n+1024 and len(y)>=n
        orig=len(x)
        x=x[:n].astype('f8');y=y[:n].astype('f8')
        assert np.isfinite(x).all() and np.max(np.abs(x))<1.
        signal=np.mean(y**2,axis=0)
        noise=np.mean((x-y)**2,axis=0)
        corr=[float(np.corrcoef(xx,yy)[0,1]) for xx,yy in zip(x.T,y.T)]
        assert min(corr)>.99
        snr=[round(10*math.log10(p/q),3) if q>0. else None for p,q in zip(signal,noise)]
        if s['codec_name']=='pcm_s24le':assert np.array_equal(x,y)
        mean,ran,peak=levels(a.master,i,a.seconds)
        assert peak<0
        result.append(dict(track=i+1,source=ref.name,codec=s['codec_name'],samples=n,unused_padding=orig-n,
            duration_s=a.seconds,channels=2,rate=48000,LUFS=mean,LRA=ran,dBTP=peak,
            bit_exact_PCM=bool(np.array_equal(x,y)),SNR_dB=snr,corr=corr))
    print(json.dumps(result,indent=2),flush=True)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    a.out.write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ['master','mix','city','out']:ap.add_argument('--'+k,type=Path,required=(k!='city'))
    ap.add_argument('--seconds',type=float,default=60.)
    audit(ap.parse_args())

