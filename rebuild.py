"""Rebuild the editable Blender project and verify all embedded assets.

Use Blender 4.5.17 LTS. Install the packages from dependencies.txt into a
directory named libs next to this file for Python 3.11. No network is needed
during assembly. Output goes in a new build/ subfolder. Existing .blend
projects are never overwritten. To keep a second version, unpack another
working copy or move the old build/ directory first.
"""
import os,sys,shutil,hashlib,subprocess,json,time,argparse,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha256(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4<<20),b''):h.update(b)
    return h.hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--blender',default=os.environ.get('BLENDER','blender'))
    ap.add_argument('--threads',type=int,default=8)
    ap.add_argument('--compare',type=Path,help='Optional comparison to the distributed .blend (unchanged source files only)')
    ap.add_argument('--only-check',action='store_true',help='Check source input hashes without invoking Blender')
    ap.add_argument('--modified',action='store_true',help='Use deliberately edited sources rather than checking the release hashes')
    a=ap.parse_args()
    exe=shutil.which(a.blender)
    if a.compare:a.compare=a.compare.resolve(strict=True)
    os.chdir(ROOT)
    if a.modified and (a.compare or a.only_check):
        raise ValueError('An edited assembly should be built without --compare or --only-check.')
    if not a.modified:
        manifest=(ROOT/'inputs.sha256').read_text(encoding='utf-8').splitlines()
        editing=(ROOT/'editing.sha256').read_text(encoding='utf-8').splitlines()
        missing,bad=[],[]
        for row in manifest+editing:
            val,path=row.split('  ',1)
            f=ROOT/path
            if not f.is_file():missing.append(path)
            elif sha256(f)!=val:bad.append(path)
        if missing:
            hint=' (Git clone omits geo/, art/, sound/ and tracks/; download SourceKit.zip from GitHub Releases to rebuild from source)' if any(p.startswith(('geo/','art/','sound/','tracks/')) for p in missing) else ''
            shown=', '.join(missing[:8])+(f' (+{len(missing)-8} more)' if len(missing)>8 else '')
            raise FileNotFoundError(f'Missing {len(missing)} input files: {shown}{hint}')
        if bad:raise ValueError('Input hashes changed: '+', '.join(bad))
        print('Verified',len(manifest),'production inputs and',len(editing),'editing inputs.',flush=True)
    if a.only_check:return
    if not exe:raise ValueError('Pass --blender with the full path of the Blender 4.5 executable')
    exe=str(Path(exe).resolve())
    if a.threads<=0:raise ValueError('Positive thread count required.')
    out=ROOT/'build'
    out.mkdir(exist_ok=False)
    (ROOT/'work').mkdir(exist_ok=True)
    folders=dict(THREADS=str(a.threads),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1')
    env=dict(os.environ,**folders)
    def run(stage,py,*args):
        cmd=[exe,'-b','--factory-startup','--disable-autoexec','-t',str(a.threads),'--python-exit-code','1','-P','src/'+py+'.py','--',*map(str,args)]
        print(stage,flush=True)
        start=time.monotonic()
        logfile=out/(stage+'.log')
        with logfile.open('w') as f:
            r=subprocess.run(cmd,env=env,stdout=f,stderr=subprocess.STDOUT)
        if r.returncode:
            print('\n'.join(logfile.read_text(errors='replace').splitlines()[-22:]),file=sys.stderr)
            raise RuntimeError('Failed: '+str(logfile))
        print('  OK in',round(time.monotonic()-start,1),'s',flush=True)
    initial=out/'Picture.blend'
    completed=out/'Wudaokou.blend'
    run('01-geometry','build','--cache','work/geometry','--save',initial)
    with tempfile.TemporaryDirectory(dir=out,prefix='pack-') as tmp:
        raw=Path(tmp)/'Composited.blend'
        run('02-package','finish','--file',initial,'--out',raw)
        run('02b-editing','portable_lens',raw,completed)
    run('03-isolate','archive_test','--original',initial,'--final',completed,'--out',out)
    run('04-internal','equivalence',initial,completed,out/'assembly.json')
    if a.compare:run('05-compare','equivalence',a.compare,completed,out/'comparison.json')
    print('Saved',completed,'\nSHA256',sha256(completed))
if __name__=='__main__':main()

