"""Measure the two white outer edges of the station roof in an independent orthophoto.
Input: the original 3600 x 3000 reference view (not redistributed).
Its bounding box corresponds to east [-550,650] north [-650,350] in metres.
Only derived distances are exported. Cross-section direction follows the
station in the editable model, increasing local X towards the east.
"""
import numpy as np,cv2,sys,csv,math,json,argparse
from pathlib import Path
sys.path.insert(0,str(Path('src').resolve()))
import metro
def read(source,folder):
    src=cv2.imread(str(source),cv2.IMREAD_GRAYSCALE)
    assert src.shape==(3000,3600)
    a=np.arange(-17.,17.01,.125)
    long=np.arange(-68.,68.,.125)
    x,y=np.meshgrid(a,long)
    u=3*(550+metro.ORIGIN[0]+metro.C*x-metro.S*y)-.5
    v=3*(350-metro.ORIGIN[1]-metro.S*x-metro.C*y)-.5
    m=cv2.remap(src,u.astype('f4'),v.astype('f4'),cv2.INTER_LINEAR)
    stats=[]
    for k in range(-65,66,5):
        profile=np.median(m[abs(long-k)<1.55,:],axis=0)
        # Outward falls on each side of a bright roof. Use 0.75 m across
        # each edge, search between 5 and 14 m on either side of the axis.
        curve=np.convolve(profile,[.25,.5,.25],mode='same')
        grad=np.roll(curve,3)-np.roll(curve,-3)
        edge=[];contrast=[]
        for d in [-1,1]:
            scores=np.where((d*a>=5)&(d*a<=14),d*grad,-1000.)
            j=int(np.argmax(scores));edge.append(a[j]);contrast.append(round(scores[j],3))
        left,right=edge
        w_model=16.16 if abs(k)<19 else 19.88
        stats.append([k,left,right,np.mean(edge),right-left,w_model,round(right-left-w_model,3),*contrast])
    rows=np.array(stats)
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'station_transects.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        w.writerow('local_y_m left_edge_m right_edge_m midpoint_delta_m width_image_m width_model_m width_delta_m contrast_left contrast_right'.split())
        w.writerows(stats)
    print('Widths and centres',rows[:,[0,3,4,6]].tolist())
    print('Contrast minimum',np.min(rows[:,7:]))
    def norm(vals):
        p=np.abs(vals)
        return dict(median_abs_m=round(float(np.median(p)),3),p90_abs_m=round(float(np.percentile(p,90)),3),max_abs_m=round(float(p.max()),3))
    r=dict(source='Esri World Imagery',count=len(stats),metres_per_source_pixel=1/3,
        midpoints=norm(rows[:,3]),widths=norm(rows[:,6]),
        narrow_median_width_m=float(np.median(rows[abs(rows[:,0])<19,4])),
        wide_median_width_m=float(np.median(rows[abs(rows[:,0])>=19,4])))
    print(json.dumps(r));(folder/'station_comparison.json').write_text(json.dumps(r,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();read(a.reference,a.out)

