"""Extract Beijing OSM PBF to the metric local grid. All OSM data © OpenStreetMap contributors, ODbL."""
import osmium as osm, json, sys
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'geo'
def xy(lon,lat):return [round((lon-116.331)*85400,3),round((lat-39.992)*111035,3)]
def within(x,y):return -4050<x<3300 and -3100<y<3460

# Only include rendering and road comparison attributes in the distributed data.
def public_tags(tags):
    allowed = frozenset('addr:housename amenity area building building:levels height highway indoor landuse lanes layer leaf_type leisure level location name natural oneway parking railway roof:shape sport tunnel type waterway width'.split())
    return {k:v for k,v in tags.items() if k in allowed}

class Data(osm.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.ways=[]
        self.nodes=[]
        self.relations=[]
        self.wids=set()
    def node(self,n):
        if not n.tags:return
        if 116.281<n.location.lon<116.37 and 39.963<n.location.lat<40.024:
            x,y=xy(n.location.lon,n.location.lat)
            if within(x,y):self.nodes.append(dict(id=n.id,xy=[x,y],tags=public_tags(n.tags)))
    def way(self,w):
        if len(w.nodes)<2:return
        n=w.nodes[0]
        if not n.location.valid() or not (116.26<n.lon<116.40 and 39.94<n.lat<40.045):return
        pts=[xy(n.lon,n.lat) for n in w.nodes if n.location.valid()]
        if not any(within(*p) for p in pts):return
        self.ways.append(dict(id=w.id,xy=pts,tags=public_tags(w.tags)))
        self.wids.add(w.id)
    def relation(self,r):
        if r.tags.get("type") not in ("multipolygon","building"):return
        members=[(m.ref,m.role) for m in r.members if m.type=='w' and m.ref in self.wids]
        if members:self.relations.append(dict(id=r.id,members=members,tags=public_tags(r.tags)))
def main():
    d=Data()
    d.apply_file(str(src/'full.osm.pbf'),locations=True)
    print(len(d.ways),len(d.nodes),len(d.relations))
    data={'ways':d.ways,'nodes':d.nodes,'relations':d.relations}
    (src/'map.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    for w in d.ways+d.nodes:
        if 'name' not in w['tags']:continue
        name=w['tags']['name']
        if name in ['成府路','双清路','五道口','清华大学东门','清华大学东南门','东升大厦','五道口购物中心','华清嘉园','清华科技园','原点大厦','荷清路']:
            print(w['id'],name,str(w['xy'])[:220],str(w['tags'])[:230])
if __name__=='__main__':main()
