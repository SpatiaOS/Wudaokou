"""Attach the two editable sound stems to a packed Blender city.
Run blender -b --factory-startup -P src/finish.py -- --file work/picture.blend.
The existing scene remains the sole source of every film image.
"""
import sys,hashlib,argparse,shutil,contextlib
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import film

def digest(data):
    return hashlib.sha256(data).hexdigest()
def finish(src,out,sound):
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    assert s.frame_start==1 and s.frame_end==1440 and s.render.fps==24
    assert not (s.sequence_editor and len(s.sequence_editor.strips)) and not list(bpy.data.sounds)
    textures=[i for i in bpy.data.images if i.source=='FILE']
    assert all(im.packed_file for im in textures)
    manifest={i.name:digest(i.packed_file.data) for i in textures}
    for im in textures:
        # 'Unpack to project directory' yields a private subdirectory.
        path='//textures/'+Path(im.filepath).name
        im.filepath_raw=path
        for pf in im.packed_files:
            if not pf.is_property_readonly('filepath'):pf.filepath=path
    seq=s.sequence_editor or s.sequence_editor_create()
    s.render.ffmpeg.audio_mixrate=48000
    s.render.use_sequencer=False
    s.render.threads_mode="AUTO"
    staging=src.parent/"sound"
    with contextlib.ExitStack() as cleanup:
        if not staging.exists():
            staging.mkdir()
            cleanup.callback(staging.rmdir)
        for channel,name,title in [(1,'City.wav','01   城市声场  /  Streets & trains'),(2,'BeforeTheChange.wav','02   换乘之前  /  Before the Change')]:
            file=staging/name
            if not file.exists():
                shutil.copyfile(sound/name,file)
                cleanup.callback(file.unlink)
            if digest(file.read_bytes())!=digest((sound/name).read_bytes()):
                raise FileExistsError(f'Different audio file exists in {file}')
            strip=seq.strips.new_sound(title,"//sound/"+name,channel,1)
            strip.volume=1.;strip.mute=False;strip.show_waveform=True
            strip.color_tag='COLOR_04' if channel==1 else 'COLOR_05'
            clip=strip.sound
            clip.pack()
            clip.filepath='//sound/'+name
            assert strip.frame_final_duration==1440
            assert digest(clip.packed_file.data)==digest(file.read_bytes())
        bpy.ops.file.make_paths_relative()
        print("Strip records",list(bpy.utils.blend_paths(absolute=False,packed=False)),flush=True)
    s.audio_volume=1.
    s['地理原点 • WGS84']=[116.331,39.992]
    s['米制坐标 • ENU']='东 +X，北 +Y，竖直 +Z，成府路车道为相对零高程'
    s['坐标换算 • Local plane']='x = (lon - 116.331) × 85400     y = (lat - 39.992) × 111035'
    s['数据 • Map']='© OpenStreetMap contributors, Open Database License 1.0 • https://www.openstreetmap.org/copyright'
    s['制作说明 • Scope']='多年份资料的外景重建。部分细节依据相邻建筑和可见立面估建，不作测绘依据。'
    s['声音 • Sound']='两条独立音轨，48 kHz / 24 bit / stereo。画面由 Cycles 直接渲染。'
    s['演算 • Resolution']='3840 × 2160   ·   24 fps   ·   60 s   ·   Cycles'
    page=next(iter(bpy.data.texts))
    existing=page.as_string()
    page.clear()
    page.write(existing)
    page.write("""
城市坐标与浏览
    工作区默认相机取景与实体预览。按小键盘 0 退出取景。用中键环绕，Shift 加中键平移，滚轮缩放。
    在大纲视图中选定目标物体，将指针移至三维视图，按小键盘句点聚焦。
    全局原点在五道口站西北侧，x = (经度 − 116.331) × 85400，y = (纬度 − 39.992) × 111035。
    想另拍镜头可先另存副本，清除副本中的相机绑定标记，再添加相机。车辆、列车和照明会继续按帧运动。
    第 1 帧为日间。第 1046 帧是夕照。第 1440 帧为蓝调时刻。全局光照为压缩的艺术时间。
    室内仅在部分临街房间、站台、商铺和列车中建模。远处建筑按距离简化。

声音与输出
    视频序列编辑器只有两条内嵌立体声音轨。通道 1 为城市声场，通道 2 为器乐曲《换乘之前》。
    画面输出保持合成器与 Cycles。图像序列与声音可分别导出，详细方法见交付目录内的说明。
    渲染器默认使用 CPU 以兼容不同设备。可根据本机设备切换至 GPU。镜头表如下。

""")
    for i,name in enumerate(film.NAMES,1):
        a,b=film.times(i)
        page.write(f'    {i:02d}    {a:4d} – {b:4d}     {(a-1)/24:6.2f} s    {name}\n')
    page.write("""
资料与许可
    公开地图 © OpenStreetMap contributors，ODbL 1.0。地形参考 AWS Terrain Tiles。
    贴图扫描来自 Poly Haven，基础车辆网格来自 Mint，采用 CC0。
    中文字形由 Noto Sans SC 轮廓转换而来，SIL Open Font License 1.1。
    现场影像仅用于测读。品牌、校名和相关标识各归原权利人。
    更多链接、估计范围和可重复构建的源文件随附于交付资料。
""")
    page.cursor_set(0,character=0)
    assert {i.name:digest(i.packed_file.data) for i in textures}==manifest
    assert len(seq.strips)==2 and all(x.type=='SOUND' for x in seq.strips)
    assert not bpy.data.libraries
    bpy.context.preferences.filepaths.save_version=0
    s.frame_set(1)
    bpy.context.view_layer.update()
    out.parent.mkdir(exist_ok=True,parents=True)
    print('saving',len(textures),'images',len(seq.strips),'stereo stems in',out,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--file',required=True,type=Path)
    p.add_argument('--out',default=ROOT/'delivery/Wudaokou.blend',type=Path)
    p.add_argument('--sound',default=ROOT/'sound',type=Path)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    finish(opt.file.resolve(),opt.out.resolve(),opt.sound.resolve())
