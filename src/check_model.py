"""Check a procedural section on its own. Add --write to create raw meshes."""
from model import *
import importlib,time
for module in sys.argv[1:]:
    if module.startswith('-'):continue
    w=World(module)
    start=time.monotonic()
    importlib.import_module(module).build(w)
    print(module,len(w.materials),'materials',len(w.batches),'batches',len(w.blocks),'blocks',len(w.trees),'trees',len(w.cars),'cars')
    print('Signs',sum(len(d.signs) for d in w.batches),'Faces',sum(len(d.s) for d in w.batches),'Time',round(time.monotonic()-start,1))
    if '--write' in sys.argv:w.write(ROOT/'work'/module)
    for d in w.batches:
        if not d.s:continue
        v=np.frombuffer(d.v,dtype='f4').reshape(-1,3)
        assert np.isfinite(v).all() and len(d.s)==len(d.m)==len(d.k)==len(d.smooth)
        assert min(d.m)>=0 and max(d.m)<len(w.materials)
        assert min(d.i)>=0 and max(d.i)<len(v),d.name
        if '--details' in sys.argv:print(d.name,'v',len(v),'f',len(d.s),v.min(0).round(2),v.max(0).round(2))
