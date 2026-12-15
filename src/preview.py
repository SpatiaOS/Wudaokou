"""Standalone Cycles review of a section. E.g. python src/preview.py metro --eye 14 -47 3 --to 56 -46 6"""
from pathlib import Path
import sys,os,importlib,argparse,time
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'libs')]
from model import World
from assemble import City,camera,podium
import bpy
def arguments():
    parser=argparse.ArgumentParser()
    parser.add_argument('name')
    parser.add_argument('--eye',nargs=3,type=float,default=(-24,-67,8))
    parser.add_argument('--to',nargs=3,type=float,default=(56,-43,6))
    parser.add_argument('--lens',type=float,default=36)
    parser.add_argument('--shift',type=float,default=0)
    parser.add_argument('--spp',type=int,default=4)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--height',type=int)
    parser.add_argument('--frame',type=int,default=1)
    parser.add_argument('--out')
    parser.add_argument('--blend',action='store_true')
    parser.add_argument('--existing',action='store_true')
    return parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
def main(a):
    path=ROOT/'work'/a.name
    if not a.existing:
        w=World(a.name)
        importlib.import_module(a.name).build(w)
        w.write(path)
        del w
    city=City();city.load(path);city.link()
    podium(city)
    camera(city,a.eye,a.to,a.lens,shift=a.shift)
    sc=city.sc
    sc.frame_set(a.frame)
    sc.render.resolution_x=a.width;sc.render.resolution_y=a.height or round(a.width*9/16)
    sc.render.use_motion_blur=False
    sc.cycles.samples=a.spp
    sc.render.threads=4
    if os.getenv('DEVICE'):
        from shoot import enable
        enable(sc,os.getenv('DEVICE'))
    out=ROOT/'tests'/((a.out or a.name)+'.png')
    sc.render.filepath=str(out)
    if a.blend:city.save(out.with_suffix('.blend'),a.frame)
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':main(arguments())
