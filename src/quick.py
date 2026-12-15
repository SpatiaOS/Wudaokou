"""Independent spatial review with multiple named geometric layers."""
from pathlib import Path
import os,sys,bpy,json
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'src'),str(root/'libs')]
from assemble import City,camera,podium
from scatter import distribute
import importlib
from model import World
from shoot import run,get_args
a=get_args()
names=os.getenv('TESTSET','metro,streets').split(',')
c=City()
for n in names:
    path=root/'work'/('trial_'+n)
    if not os.getenv('READ') or not (path/'index.json').exists():
        w=World(n)
        if n in ('streets','streetlife'):
            import streets,siteplan
            importlib.import_module(n).build(w,siteplan.Plan())
        else:importlib.import_module(n).build(w)
        w.write(path);del w
    c.load(path)
distribute(c)
if 'streets' not in names:podium(c)
camera(c,(0,-47,2),(56,-44,7),41.)
if os.getenv('SAVE'):c.save(root/'work/quick.blend')
run(a)
