"""Plan check for the city in the local metre grid.

Use with the source set. No network needed. This is a measure of agreement
with shared input data, not independent horizontal survey accuracy. Axes that
use two one-way polylines are compared with their cross-section midpoint.
"""
import sys,math,statistics,csv,json,argparse,collections
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path('src').resolve()))
import siteplan as site
import metro
def paths(ax):
    if ax=='地铁13号线':
        values=[site.WAY[k] for k in [93850534,122090412]]
    else:
        aliases=[ax]+(['展春园西路'] if ax=='王庄路' else [])
        values=[r for r in site.WAYS if r['tags'].get('name') in aliases and
            r['tags'].get('highway') in ['secondary','tertiary','primary']
            and LineString(r['xy']).intersects(site.HD.buffer(32))]
    return [(w['id'],LineString(w['xy']),w['tags'].get('oneway')=='yes' or ax=='地铁13号线') for w in values]
def unit(line,s):
    u=line.interpolate(max(0,s-.2));v=line.interpolate(min(s+.2,line.length))
    r=math.atan2(v.y-u.y,v.x-u.x)
    return math.cos(r),math.sin(r)
def measure(line,source):
    rows=[]
    for m in np.arange(1.,line.length,5):
        p=line.interpolate(m);x,y=p.x,p.y
        if not site.HD.covers(p):continue
        u,v=unit(line,m)
        cross=LineString([(x+v*32,y-u*32),(x-v*32,y+u*32)])
        result={}
        for sid,shape,split in source:
            q=shape.intersection(cross)
            if q.is_empty:continue
            choices=list(q.geoms) if hasattr(q,'geoms') else [q]
            for t in choices:
                if t.geom_type!='Point':continue
                a,b=unit(shape,shape.project(t))
                dot=a*u+b*v
                if abs(dot)<.72:continue
                col=(1 if dot>0 else -1) if split else 0
                d=(t.x-x)*(-v)+(t.y-y)*u
                if col not in result or abs(d)<abs(result[col][0]):result[col]=[d,sid]
        if 0 in result:
            off=result[0][0]
            method='single'
        elif 1 in result and -1 in result:
            off=(result[1][0]+result[-1][0])*.5
            method='paired'
        else:
            off=None;method='missing'
        row=[round(float(m),3),round(x,3),round(y,3),method]
        if off is not None:row.extend([round(off,3),round(x-v*off,3),round(y+u*off,3)])
        else:row.extend([None,None,None])
        for key in [0,1,-1]:row.append(result.get(key,[None,None])[1])
        rows.append(row)
    return rows
def linework(out):
    out.mkdir(exist_ok=True,parents=True)
    rr=LineString([(metro._axis(y)[0],y) for y in range(-820,820,2)])
    counts={};results={};bundle={}
    with (out/'cross_sections.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file)
        w.writerow('corridor station_m x_m y_m method signed_error_m crossing_x_m crossing_y_m single_osm forward_osm reverse_osm'.split())
        for name,shape in [(t.name,t.path) for t in site.AXES]+[('地铁13号线',rr)]:
            src=paths(name)
            rows=measure(shape,src)
            for r in rows:w.writerow([name]+r)
            usable=[r for r in rows if r[4]!=None]
            d=np.abs([r[4] for r in usable])
            high=max(usable,key=lambda x:abs(x[4]))
            results[name]=dict(tested=len(rows),matched=len(d),paired=sum(q[3]=='paired' for q in rows),
                minimum_m=round(float(np.min(d)),3),median_m=round(float(np.median(d)),3),p90_m=round(float(np.percentile(d,90)),3),
                max_m=round(float(np.max(d)),3),max_near=high[1:3],ways=[sid for sid,geom,p in src])
            bundle[name]=dict(model=[[round(x,2),round(y,2)] for x,y in shape.coords],
                osm=[dict(id=sid,line=[[round(x,2),round(y,2)] for x,y in g.coords]) for sid,g,p in src],
                checks=[[r[1],r[2],r[5],r[6]] for r in usable])
    footprints=[]
    for way in site.WAYS:
        if not way['tags'].get('building') or len(way['xy'])<4:continue
        shape=Polygon(way['xy'])
        if not shape.intersects(site.HD):continue
        footprints.append([way['id'],[[round(x,2),round(y,2)] for x,y in way['xy']]])
    source='© OpenStreetMap contributors, ODbL 1.0 · https://www.openstreetmap.org/copyright'
    (out/'accuracy.json').write_text(json.dumps(dict(source=source,bounds=site.HD.bounds,interval_m=5,axes=results),ensure_ascii=False,indent=1),encoding='utf-8')
    mdata=json.dumps(dict(source=source,bounds=site.HD.bounds,axes=bundle,buildings=footprints,accuracy=results),ensure_ascii=False,separators=(',',':'))
    (out/'survey_map.js').write_text('window.SURVEY_MAP='+mdata+';\n',encoding='utf-8')
    for k,r in results.items():
        print(k,r['matched'],'/',r['tested'],'median',r['median_m'],'p90',r['p90_m'],'worst',r['max_m'],r['max_near'])
    print(len(footprints),'source footprints',len(mdata),'chars')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    linework(p.parse_args().out)

