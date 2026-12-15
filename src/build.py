"""Assemble the unified Beijing scene in Blender 4.5.

Run  blender -b --factory-startup --python-exit-code 1 -P src/build.py
Optional local Python precompile: python src/build.py -- --geometry-only
Then use -- --read on the Blender command. Both stages use the same directory.
"""
from pathlib import Path
import sys,os,time,json,argparse,importlib,gc
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'libs')]
def args():
    p=argparse.ArgumentParser()
    p.add_argument('--geometry-only',action='store_true')
    p.add_argument('--read',action='store_true')
    p.add_argument('--cache',default='work/compiled')
    p.add_argument('--parts',default='metro,tech,dong,skyline,precinct,heritage,heqing,jiayuan,streets,streetlife,urban,mobility,flora')
    p.add_argument('--save',default='delivery/Wudaokou.blend')
    p.add_argument('--survey',action='store_true')
    p.add_argument('--seq-start',type=int,default=1)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
LANDMARKS={
    'jiayuan':'06  街坊与天际线  •  Urban fabric/09  五道口嘉园  •  Jiayuan',
    'heqing':'06  街坊与天际线  •  Urban fabric/07  荷清路西  •  Heqing Road',
    'precinct':'06  街坊与天际线  •  Urban fabric',
    'heritage':'06  街坊与天际线  •  Urban fabric/08  清华园站旧址  •  Old station',
    'skyline':'06  街坊与天际线  •  Urban fabric',
    'metro':'01  五道口站与线路  •  Line 13',
    'tech':'02  原点社区与清华园  •  TusPark',
    'dong':'03  商业与居住  •  Wudaokou East'}
def compile(a):
    from model import World
    import siteplan
    root=ROOT/a.cache
    tree=[];cars=[];blocked=[];skip=set();start=time.monotonic()
    p=None;summary={}
    for name in a.parts.split(','):
        module=importlib.import_module(name)
        w=World(LANDMARKS.get(name,name))
        if name in LANDMARKS:
            module.build(w)
            blocked.extend(w.blocks);skip.update(w.skip_ids)
        else:
            if p is None:
                p=siteplan.Plan(blocked,skip)
                p.fixed_trees=[pos for pos,h,kind in tree if h>2.1]
            if name in ('mobility','flora'):
                p.clearance()
                module.build(w,p,cars if name=='mobility' else tree)
            else:module.build(w,p)
        tree+=w.trees;cars+=w.cars
        w.write(root/name)
        summary[name]=dict(unique_faces=sum(len(d.s) for d in w.batches),instances=len(w.instances),lights=len(w.lights),stats=w.stats)
        del w;gc.collect()
        print('Elapsed',round(time.monotonic()-start,2),name,flush=True)
    (root/'stats.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,default=lambda x:x.item()))
def compose(a):
    import bpy
    from assemble import City,camera
    from scatter import distribute
    from shaders import cache
    cache.clear()
    c=City()
    if 'mobility' in a.parts.split(','):
        import vehicles
        vehicles.import_meshes(c)
    for name in a.parts.split(','):c.load(ROOT/a.cache/name)
    distribute(c)
    if a.survey:camera(c,(-113,-181,115),(62,-39,18),41.)
    else:
        import film
        film.setup(c)
        if 'metro' in a.parts.split(',') and (ROOT/'geo/views.json').exists():
            import scout
            scout.install(c)
    if a.save:
        c.save(ROOT/a.save,a.seq_start)
    return c
if __name__=='__main__':
    a=args()
    if not a.read:compile(a)
    if not a.geometry_only:compose(a)
