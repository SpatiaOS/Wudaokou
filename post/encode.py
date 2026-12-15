"""Encode one complete Cycles sequence. Never renders, rescales or inserts frames.

Uses FFmpeg with libzimg, libx264, AAC and optionally prores_ks.
Input: 0001.png through 1440.png, 3840x2160 RGB 16-bit, plus a stereo mix.
This script always works into a separate temp file. It checks FFprobe's
stream, chapter and duration metadata before replacing a new destination.
"""
from pathlib import Path
import argparse,subprocess,hashlib,struct,json,shlex,wave,time
def ffprobe(name):
    return json.loads(subprocess.check_output(['ffprobe','-hide_banner','-v','error','-show_streams','-show_format','-show_chapters','-print_format','json',str(name)]))
def sha256(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024**2*4),b''):h.update(block)
    return h.hexdigest()
def verify_sources(a):
    assert a.images.is_dir()
    for i in range(1,1441):
        name=a.images/f'{i:04d}.png'
        with name.open('rb') as f:
            header=f.read(33);f.seek(-8,2);footer=f.read(8)
        assert header[:8]==b'\x89PNG\r\n\x1a\n' and header[12:16]==b'IHDR',name
        assert struct.unpack('>IIBB',header[16:26])==(3840,2160,16,2),name
        assert footer==b'IEND\xaeB\x60\x82',name
    for sound in [a.mix]+([a.city] if a.city else []):
        with wave.open(str(sound),'rb') as wav:
            assert (wav.getnchannels(),wav.getsampwidth(),wav.getframerate(),wav.getnframes())==(2,3,48000,2880000)
    lines=a.chapters.read_text(encoding='utf-8').split('[CHAPTER]')[1:]
    titles=[]
    for line in lines:
        info={k:v for k,v in [r.split('=',1) for r in line.strip().splitlines()]}
        assert info['TIMEBASE']=='1/24'
        titles.append((int(info['START']),int(info['END']),info['title']))
    assert len(titles) in (11,12) and titles[0][0]==0 and titles[-1][1]==1440
    assert all(b[0]==u[1] for u,b in zip(titles,titles[1:]))
    return titles
def filter_chain(prores=False):
    # Preserve Blender's display-referred R'G'B' values, convert the matrix
    # and range once at full precision, then quantize with ordered dithering.
    fmt='yuv444p10le' if prores else 'yuv420p'
    return ('format=gbrp16le,zscale=matrixin=gbr:rangein=full:matrix=709:'
            'range=limited:filter=spline36:dither=ordered:chromal=left,format='+fmt+',setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
def command(a,titles,output):
    prores=a.prores;nt=a.threads
    t=['ffmpeg','-hide_banner','-nostdin','-loglevel','warning','-stats','-y','-filter_threads',str(min(nt,12))]
    t+=['-thread_queue_size','28','-threads',str(min(nt,14)),'-framerate','24','-start_number','1','-i',str(a.images/'%04d.png')]
    t+=['-i',str(a.mix)]
    if a.city:t+=['-i',str(a.city)]
    meta='3' if a.city else '2'
    t+=['-f','ffmetadata','-i',str(a.chapters),'-map','0:v:0','-map','1:a:0']
    if a.city:t+=['-map','2:a:0']
    t+=['-map_metadata',meta,'-map_chapters',meta,'-t','60','-vf',filter_chain(prores)]
    if prores:
        t += ['-c:v','prores_ks','-profile:v','4','-alpha_bits','0','-mbs_per_slice','8','-pix_fmt','yuv444p10le',
              '-bsf:v','prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:a','pcm_s24le']
    else:
        times=','.join(f'{s/24:.8f}' for s,_,_ in titles)
        t += ['-c:v','libx264','-profile:v','high','-level:v','5.1','-preset','slow','-tune','film',
              '-crf','13','-maxrate','210M','-bufsize','240M','-g','48','-keyint_min','1','-force_key_frames',times,
              '-pix_fmt','yuv420p','-c:a','aac','-b:a','320k']
    t+=['-threads:v',str(nt),'-ar','48000','-ac','2',
        '-color_range','tv','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-disposition:a:0','default','-metadata:s:a:0','language=zho',
        '-metadata:s:a:0','handler_name='+('沿途声场 / Along Chengfu' if len(titles)==11 else '城市与配乐 / Full mix')]
    if a.city:t+=['-disposition:a:1','0','-metadata:s:a:1','language=zho','-metadata:s:a:1','handler_name=城市环境声 / City only']
    t+=['-movflags','+faststart+write_colr','-video_track_timescale','24000',str(output)]
    return t
def audit(a,titles,probe):
    vs=[w for w in probe['streams'] if w['codec_type']=='video']
    audio=[w for w in probe['streams'] if w['codec_type']=='audio']
    assert len(vs)==1 and len(audio)==1+int(bool(a.city))
    v=vs[0]
    assert v['codec_name']==('prores' if a.prores else 'h264')
    assert (v['width'],v['height'],int(v['nb_frames']))==(3840,2160,1440)
    assert v['avg_frame_rate']=='24/1' and v['r_frame_rate']=='24/1'
    assert float(v['duration'])==60 and float(v['start_time'])==0
    assert all(v[k]=='bt709' for k in ['color_space','color_transfer','color_primaries'])
    assert abs(float(probe['format']['duration'])-60)<.001
    for i,x in enumerate(audio):
        assert x['codec_name']==('pcm_s24le' if a.prores else 'aac')
        assert int(x['sample_rate'])==48000 and x['channels']==2
        assert abs(float(x['duration'])-60)<.001
        assert int(x['disposition']['default'])==int(i==0)
    assert len(titles)==len(probe['chapters'])
    for (first,last,name),record in zip(titles,probe['chapters']):
        assert name==record['tags']['title'] and abs(float(record['start_time'])-first/24)<=.0011
        assert abs(float(record['end_time'])-last/24)<=.0011
def encode(a):
    assert not a.out.exists(),f'Refusing to overwrite {a.out}'
    assert a.out.suffix.lower()==('.mov' if a.prores else '.mp4')
    titles=verify_sources(a)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    staging=a.out.with_name('.build-'+a.out.name)
    recipe=command(a,titles,staging)
    print(shlex.join(recipe),flush=True)
    start=time.monotonic()
    subprocess.run(recipe,check=True)
    probe=ffprobe(staging)
    audit(a,titles,probe)
    digest=sha256(staging)
    probe['format']['filename']=a.out.name
    record={'sha256':digest,'probe':probe,'elapsed_s':round(time.monotonic()-start,3)}
    a.out.with_suffix(a.out.suffix+'.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    staging.replace(a.out)
    print('\nFinished',a.out,record['elapsed_s'],digest,flush=True)
def flags():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['images','chapters','mix','city','out']:
        p.add_argument('--'+k,type=Path,required=k!='city')
    p.add_argument('--threads',type=int,default=24)
    p.add_argument('--prores',action='store_true')
    return p.parse_args()
if __name__=='__main__':encode(flags())

