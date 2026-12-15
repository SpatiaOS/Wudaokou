"""Compare every presentation frame to its own original 16-bit Blender render.

SSIM/PSNR here measure encoding drift only. Compare in the actual coded
chroma format. The stream SHA-256 is recorded separately from the frame MD5s.
The original master and all decoded frames must have unique content.
"""
from pathlib import Path
import argparse,subprocess,json,statistics,shlex,re,time,math
from encode import filter_chain,ffprobe,sha256

def parse(file,key,total):
    data=[]
    for ln in file.read_text().splitlines():
        rec=dict(c.split(':',1) for c in ln.split() if ':' in c)
        assert int(rec['n'])==len(data)+1
        data.append(float(rec[key]))
    assert len(data)==total
    return dict(n=len(data),minimum=min(data),minimum_frame=data.index(min(data))+1,mean=statistics.mean(data),median=statistics.median(data),p05=sorted(data)[int(.05*(len(data)-1))])
def check(a):
    info=ffprobe(a.master)
    video=next(z for z in info['streams'] if z['codec_type']=='video')
    n=int(video['nb_frames'])
    assert n==a.count
    assert video['avg_frame_rate']=='24/1'
    assert int(video['width'])==3840 and int(video['height'])==2160
    mov=video['codec_name']=='prores'
    pix='yuv444p10le' if mov else 'yuv420p'
    assert all(video[k]=='bt709' for k in ('color_primaries','color_space','color_transfer'))
    root=a.out.resolve();root.mkdir(exist_ok=True,parents=True)
    chain=('[0:v]format='+pix+',settb=1/24,setpts=N,split=2[cmp][c2];'
           '[1:v]'+filter_chain(mov)+',settb=1/24,setpts=N,split=2[raw][r2];'
           '[cmp][raw]ssim=stats_file=ssim.txt:shortest=1[decoded];'
           '[c2][r2]psnr=stats_file=psnr.txt:shortest=1[out];[out]nullsink')
    t=['ffmpeg','-v','warning','-hide_banner','-nostdin','-xerror','-stats','-y','-filter_complex_threads',str(a.threads),
       '-threads',str(min(12,a.threads)),'-i',str(a.master.resolve()),'-framerate','24','-start_number','1',
       '-threads',str(min(14,a.threads)),'-i',str(a.images.resolve()/'%04d.png'),'-filter_complex',chain,'-an','-map','[decoded]',
       '-threads','4','-vsync','0','-c:v','rawvideo','-pix_fmt',pix,'-f','framemd5','content.md5']
    start=time.monotonic()
    print(shlex.join(t),flush=True)
    subprocess.run(t,check=True,cwd=str(root))
    keys=[]
    for line in (root/'content.md5').read_text().splitlines():
        if line.startswith('#'):continue
        parts=[s.strip() for s in line.split(',')]
        assert int(parts[2])==len(keys)
        keys.append(parts[-1])
    assert len(keys)==n and len(set(keys))==n
    frames=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,duration_time,flags',
         '-show_packets','-show_entries','packet=pts_time,duration_time,flags','-print_format','json',str(a.master)])
    timeline=sorted(json.loads(frames)['packets'],key=lambda p:float(p['pts_time']))
    assert len(timeline)==n
    for i,v in enumerate(timeline):
        assert abs(float(v['pts_time'])-i/24)<.00001
        assert abs(float(v['duration_time'])-1./24)<.00001
    keys=[i for i,v in enumerate(timeline) if 'K' in v['flags']]
    assert all(round(float(c['start_time'])*24) in keys for c in info['chapters'])
    report=dict(file=a.master.name,sha256=sha256(a.master),width=3840,height=2160,frames=n,rate='24/1',unique_decodes=n,compared_as=pix,
                sample_times_ok=True,keyframes=len(keys),chapters=len(info['chapters']),chapter_keyframes=True,
                SSIM=parse(root/'ssim.txt','All',n),PSNR_dB=parse(root/'psnr.txt','psnr_avg',n),check_s=round(time.monotonic()-start,1))
    print(json.dumps(report,indent=2),flush=True)
    (root/'image_check.json').write_text(json.dumps(report,indent=2))
    assert report['SSIM']['minimum']>.9 and report['PSNR_dB']['minimum']>28.,'Check alignment and frame quality.'
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ['master','images','out']:ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--count',type=int,default=1440)
    ap.add_argument('--threads',type=int,default=16)
    check(ap.parse_args())

