"""Quantize first-hit elevation to decimetres for the point picker.
A 50 cm cell keeps the highest of four quarter-metre centre samples.
"""
import base64,hashlib,json,gzip,os
from pathlib import Path
import numpy as np
from PIL import Image
def prepare(depth,save):
    m=np.asarray(Image.open(depth))
    assert m.dtype==np.uint16 and m.shape==(5880,6480)
    h=m.reshape(2940,2,3240,2).max(axis=(1,3)).astype('f4')/65535*256-8.
    compressed=np.rint(np.maximum(h,0)*10).astype('<u2')
    for x,y,limits in [(110,-40,(0,.06)),(56,-47.5,(13.7,14.1)),(-242,6,(41.2,41.9)),(200,-99,(54.,56.))]:
        v=compressed[int((790-y)*2),int((x+1000)*2)]*.1
        assert limits[0]<=v<=limits[1],(x,y,v)
    raw=compressed.tobytes()
    packed=gzip.compress(raw,compresslevel=7,mtime=0)
    assert gzip.decompress(packed)==raw
    result=dict(bounds=[-1000,-680,620,790],step_m=.5,width=3240,height=2940,frame=226,multiplier=.1,sha256=hashlib.sha256(raw).hexdigest(),
       data=base64.b64encode(packed).decode('ascii'))
    save.write_text('window.WDK_HEIGHT='+json.dumps(result,separators=(',',':'))+';\n')
    print('Height cells',compressed.size,'min/max',h.min(),h.max(),'bytes',len(packed))
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path);ap.add_argument('out',type=Path)
    opt=ap.parse_args()
    prepare(opt.input,opt.out)
