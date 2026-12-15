"""Reopen the project alone in a clean directory and compare embedded assets.
Uses Blender's bundled Python modules. Run after finish.py from the recipe root.
No media is read from outside the archive during the second load or mix.
"""
from pathlib import Path
import bpy,sys,hashlib,tempfile,shutil,json,argparse,os

def sha(data):return hashlib.sha256(data).hexdigest()
def catalog():
    out={}
    for im in bpy.data.images:
        if im.source=='VIEWER':continue
        assert im.source=='FILE' and im.packed_file and not im.library,im.name
        out[im.name]=sha(im.packed_file.data)
    return out

def verify(src,file,sound,folder):
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False,use_scripts=False)
    refs=catalog()
    audio={k.name:sha(k.read_bytes()) for k in [sound/'City.wav',sound/'BeforeTheChange.wav']}
    with tempfile.TemporaryDirectory(prefix='Wudaokou_') as tmp:
        tmp=Path(tmp)
        clean=tmp/'independent.blend'
        shutil.copyfile(file,clean)
        os.chdir(tmp)
        bpy.ops.wm.open_mainfile(filepath=str(clean),load_ui=True,use_scripts=False)
        s=bpy.context.scene
        paths=set(bpy.utils.blend_paths(absolute=False,packed=False))
        assert all(path in ['//sound/'+k for k in audio] for path in paths),paths
        assert not any(Path(bpy.path.abspath(path)).exists() for path in paths)
        assert not bpy.data.libraries
        assert len(bpy.data.scenes)==1 and not s.render.use_sequencer
        assert len(s.sequence_editor.strips)==2 and len(bpy.data.sounds)==2
        assert all(x.type=='SOUND' and x.frame_final_duration==1440 for x in s.sequence_editor.strips)
        assert all(i.filepath.startswith('//textures/') for i in bpy.data.images if i.source=='FILE')
        images=catalog()
        assert refs==images
        packed={k.name:sha(k.packed_file.data) for k in bpy.data.sounds}
        assert audio==packed
        assert all(not a.use_module for a in bpy.data.texts)
        files=sorted(k.name for k in tmp.iterdir())
        assert len(files)==1
        bpy.ops.sound.mixdown(filepath=str(folder/'check.wav'),container='WAV',codec='PCM',format='S24',split_channels=False,accuracy=64)
        result=dict(scene=s.name,images=images,audio=packed,source_equivalence=True,sound_strips=len(s.sequence_editor.strips),external_libraries=len(bpy.data.libraries),
                  folder_contents=files,frames=s.frame_end,sound_references=sorted(paths),film_vse=s.render.use_sequencer,embedded_script_count=sum(a.use_module for a in bpy.data.texts))
        (folder/'packed.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
        print('Embedded',len(images),'identical texture maps,',len(packed),'stems.',files,flush=True)
        os.chdir(folder)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',default='work/picture.blend')
    p.add_argument('--final',default='delivery/Wudaokou.blend')
    p.add_argument('--out',default='work')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    verify(Path(args.original),Path(args.final),Path('sound'),Path(args.out).resolve())
