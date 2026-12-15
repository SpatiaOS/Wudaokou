"""Publish the two native camera tracks as local chapter data and film stills.

The continuous track is broken into named navigation intervals only. The
Blender camera, keys, soundtrack and video are continuous across every name.
The two CSV inputs are exported by film_index.py and route_index.py.
"""
from pathlib import Path
import argparse,json,csv,math
from PIL import Image
FEATURE=(1,222,316,498,601,686,855,918,1046,1166,1286,1440)
FLIGHT=(
    (1,1,'优盛广场','U-Center','b04 b03 b06'),
    (145,182,'高架东侧','The east approach','a13 b02 b05'),
    (241,265,'穿过五道口站','Under Line 13','a03 a06 a07'),
    (306,352,'成府路','Chengfu Road','b11 a02 b14'),
    (424,517,'华清嘉园','Huaqing','b07 b08 b10'),
    (598,664,'华清北门','The north gate','b15 b09 b18'),
    (724,808,'原点大厦','AI Genesis','c04 c05 c17'),
    (872,935,'转向北行','Turning north','c14 c15 c06'),
    (1003,1076,'中关村东路','Zhongguancun East','c08 c03 c14'),
    (1172,1226,'双清路口','Shuangqing junction','c10 c08 c09'),
    (1285,1435,'清华东南门','Tsinghua University','c09 c18 c10'),
)
def output_chapters(dest,title,ids):
    lines=[';FFMETADATA1','title='+title,'artist=Wudaokou','comment=Blender 4.5 LTS  ·  Cycles  ·  24 fps']
    for a,b,name in ids:
        lines+=['[CHAPTER]','TIMEBASE=1/24','START='+str(a-1),'END='+str(b),'title='+name]
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text('\n'.join(lines)+'\n',encoding='utf-8')
def plates(folder,dest,frames,kind):
    dest.mkdir(exist_ok=True,parents=True)
    for i,f in enumerate(frames,1):
        files=[folder/f'{f:04d}.{extension}' for extension in ['png','jpg']]
        src=next(p for p in files if p.exists())
        with Image.open(src) as p:
            assert p.size[0]*9==p.size[1]*16
            p.thumbnail((800,450),Image.Resampling.LANCZOS)
            p.convert('RGB').save(dest/f'{kind}{i:02d}.jpg',quality=92,subsampling=0,optimize=True)
def rows(file):
    with file.open(encoding='utf-8-sig') as f:
        data=list(csv.DictReader(f))
    assert list(map(lambda row:int(row['frame']),data))==list(range(1,1441))
    return data
def export(a):
    core=rows(a.master)
    shots=[]
    for i in range(1,13):
        part=[p for p in core if int(p['shot'])==i]
        shots.append((int(part[0]['frame']),int(part[-1]['frame']),part[0]['title_zh']))
    out=a.site/'ui';out.mkdir(exist_ok=True,parents=True)
    take=rows(a.route)
    points=[];pos=None;travel=0.
    for i,key in enumerate(take):
        new=[float(key[k]) for k in ('east_m','north_m','height_m')]
        if pos is not None:travel+=math.dist(pos,new)
        pos=new
        vec=new+[float(key[k]) for k in ('yaw_deg_from_north','pitch_deg','lens_mm')]+[travel]
        points.append([round(x,5) for x in vec])
    clips=[]
    for i,(f,p,title,en,adjacent) in enumerate(FLIGHT):
        end=FLIGHT[i+1][0]-1 if i+1<len(FLIGHT) else 1440
        assert f<=p<=end
        clips.append(dict(id=i+1,cn=title,en=en,start=f,end=end,preview=p,sensor=36.,near=adjacent.split()))
    seq=dict(fps=24,cuts=clips,path=points,length=round(travel,4))
    (out/'route.js').write_text('window.FLIGHT='+json.dumps(seq,ensure_ascii=False,separators=(',',':'))+';\n')
    output_chapters(a.out/'feature.meta','五道口  ·  Wudaokou',shots)
    output_chapters(a.out/'route.meta','从优盛到清华东门  ·  Along Chengfu Road',[(c['start'],c['end'],c['cn']) for c in clips])
    if a.film_stills:plates(a.film_stills,a.site/'views',FEATURE,'film')
    if a.route_stills:plates(a.route_stills,a.site/'views',[f[1] for f in FLIGHT],'route')
    print('12 shots, 1 continuous camera,' ,len(clips),'landmarks,',round(travel,3),'m.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--master',type=Path,required=True);p.add_argument('--route',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--site',type=Path,default=Path('delivery/Tour'))
    p.add_argument('--film-stills',type=Path);p.add_argument('--route-stills',type=Path)
    export(p.parse_args())
