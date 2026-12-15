"""Package independent Cycles photos for a self-contained tour.

Local HTML pages usually cannot upload a neighbouring JPEG as a WebGL texture.
Encode each native spherical JPEG in a single literal script call. No network
or local web server is required. "unpack" extracts untouched JPEGs as files.
This utility operates only downstream from Blender and never alters the city.
"""
from pathlib import Path
import argparse,json,base64,io,hashlib,os,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
GEO=ROOT/'geo'
read=lambda p:json.loads(p.read_text())
views=read(GEO/'views.json')
NAMES={v['name'] for v in views}
def prepare(site):
    for k in ('ui','media','views'):(site/k).mkdir(exist_ok=True,parents=True)
def data(site):
    from siteplan import AXES
    import metro
    doc={'views':views,'grid':read(GEO/'mapview.json'),
         'roads':[{'name':p.name,'points':[(x,y) for x,y,*_ in p.pts]} for p in AXES],
         'rail':[[round(metro._axis(y)[0],3),y] for y in range(-680,791,5)]}
    (site/'ui/places.js').write_text('window.PLACES='+json.dumps(doc,ensure_ascii=False,separators=(',',':'))+';\n')
def jpg(pic,q=95):
    buf=io.BytesIO()
    pic.save(buf,'JPEG',quality=q,subsampling=0,optimize=True)
    return buf.getvalue()
def publish(source,out,low=False):
    code=source.stem
    assert code in NAMES,code
    with Image.open(source) as image:
        assert image.width==2*image.height
        if not low:assert image.size==(8192,4096) and image.mode=='RGB'
        if image.format=='JPEG':raw=source.read_bytes()
        else:raw=jpg(image if image.mode=='RGB' else image.convert('RGB'),96)
    tmp=out.with_suffix('.new')
    tmp.write_bytes(b'window.WDKphoto("'+code.encode()+b'","data:image/jpeg;base64,'+base64.b64encode(raw)+b'");\n')
    os.replace(tmp,out)
    print(code,len(raw),'JPEG bytes',hashlib.sha256(raw).hexdigest(),flush=True)

def decode(src):
    binary=src.read_bytes()
    start=b'window.WDKphoto("'+src.stem.encode()+b'","data:image/jpeg;base64,'
    assert binary.startswith(start) and binary.endswith(b'");\n')
    return base64.b64decode(binary[len(start):-4],validate=True)
def unpack(src,folder):
    folder.mkdir(exist_ok=True,parents=True)
    for path in sorted(src.glob('[abc]??.js')):
        (folder/(path.stem+'.jpg')).write_bytes(decode(path))
def package(a):
    site=a.site.resolve()
    if a.unpack:return unpack(site/'media',a.unpack)
    prepare(site)
    if a.data:data(site)
    if a.map:
        with Image.open(a.map) as pic:
            assert a.draft or pic.size==(6480,5880)
            (site/'media/plan.jpg').write_bytes(jpg(pic.convert('RGB'),94))
    if a.thumbs:
        for name in sorted(NAMES):
            path=a.thumbs/(name+'.jpg')
            if not path.exists():path=path.with_suffix('.png')
            with Image.open(path) as pic:
                pic.thumbnail((512,288),Image.Resampling.LANCZOS)
                (site/'views'/(name+'.jpg')).write_bytes(jpg(pic.convert('RGB'),90))
    for p in a.files:
        publish(p,site/'media'/(p.stem+'.js'),a.draft)
    if a.check:
        hashes={}
        assert {p.stem for p in (site/'media').glob('[abc]??.js')}==NAMES
        for code in sorted(NAMES):
            raw=decode(site/'media'/(code+'.js'))
            with Image.open(io.BytesIO(raw)) as im:
                assert im.width==im.height*2 and (im.width==8192 or a.draft)
                im.load()
            with Image.open(site/'views'/(code+'.jpg')) as im:im.load()
            hashes[code]=hashlib.sha256(raw).hexdigest()
        assert len(set(hashes.values()))==len(NAMES)
        print('Verified',len(hashes),'spheres and native thumbnails.')
        if a.checklog:a.checklog.write_text(json.dumps(hashes,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--site',type=Path,default=ROOT/'delivery/Tour')
    p.add_argument('--map',type=Path)
    p.add_argument('--data',action='store_true')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--thumbs',type=Path)
    p.add_argument('--unpack',type=Path)
    p.add_argument('--check',action='store_true')
    p.add_argument('--checklog',type=Path)
    p.add_argument('files',nargs='*',type=Path)
    package(p.parse_args())
