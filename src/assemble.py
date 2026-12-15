"""Assemble metric mesh sections, linked instances, lights and animation in Blender.

Run from Blender 4.5 or bpy 4.5. The finished .blend has no Python runtime,
linked libraries, downloaded map layers or online dependencies.
"""
from pathlib import Path
from collections import defaultdict
import sys,json,math,os,time,struct
import numpy as np
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import shaders,daylight
from shaders import N
def allocate(name,vs,indices,offsets):
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(vs)//3)
    me.loops.add(len(indices))
    me.polygons.add(len(offsets))
    me.vertices.foreach_set('co',np.ascontiguousarray(vs,dtype=np.float32))
    me.loops.foreach_set('vertex_index',np.ascontiguousarray(indices,dtype=np.int32))
    me.polygons.foreach_set('loop_start',np.ascontiguousarray(offsets,dtype=np.int32))
    return me
def material_slots(me,materials,ids):
    unique,remap=np.unique(ids,return_inverse=True)
    for i in unique:me.materials.append(materials[i])
    if len(unique)>1:me.polygons.foreach_set('material_index',remap.ravel().astype('i4'))
def mesh(path,rec,mats):
    with open(path/rec['file'],'rb') as fp:
        v=np.fromfile(fp,dtype='f4',count=rec['nv'])
        ids=np.fromfile(fp,dtype='i4',count=rec['ni'])
        offs=np.fromfile(fp,dtype='i4',count=rec['nf'])
        mi=np.fromfile(fp,dtype='i4',count=rec['nf'])
        k=np.fromfile(fp,dtype='f4',count=rec['nf'])
        sm=np.fromfile(fp,dtype='?',count=rec['nf'])
    vs=v.reshape(-1,3)
    center=np.zeros(3,dtype='f4')
    if not rec['proto'] and not rec['keys']:
        center=(vs.min(0)+vs.max(0))*.5
        vs-=center
    me=allocate(rec['name'],v,ids,offs)
    material_slots(me,mats,mi)
    attr=me.attributes.new('panel_seed','FLOAT','FACE')
    attr.data.foreach_set('value',k)
    for field in ('road_profile',):
        if field in rec['flags']:
            a=me.attributes.new(field,'FLOAT_VECTOR','POINT')
            a.data.foreach_set('vector',np.asarray(rec['flags'][field],dtype='f4'))
    if np.any(sm):me.polygons.foreach_set('use_smooth',sm)
    me.update(calc_edges=True)
    if os.environ.get('VALIDATE','1')=='1' and me.validate(verbose=False):
        print('Repaired input geometry:',rec['name'],flush=True)
    if rec['signs']:
        me['lettering']='   ·   '.join(dict.fromkeys(s[0] for s in rec['signs']))
    return me,center
def position(obj,loc=(0,0,0),angle=0,scale=(1,1,1),keys=None):
    obj.location=loc
    obj.rotation_euler=(0,0,angle)
    obj.scale=scale
    if keys:
        a0=keys[0][2]
        for f,p,a in keys:
            obj.location=p
            a0+=(a-a0+math.pi)%(2*math.pi)-math.pi
            obj.rotation_euler.z=a0
            obj.keyframe_insert('location',frame=f)
            obj.keyframe_insert('rotation_euler',index=2,frame=f)
        for fc in obj.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
def ground_material(key):
    return shaders.build_material(('基面 / '+key,[.51,.49,.46],.81,0.,0.,key,{}))
class City:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.colls={};self.protos=defaultdict(list);self.lamps={}
        self.sc=s=bpy.context.scene
        s.name='五道口  ·  Wudaokou'
        s['site']='Beijing, China  |  WGS84 116.331000°E, 39.992000°N'
        s['grid']='1 BU = 1 m  |  +X east, +Y north, +Z up; Chengfu Road surface Z=0'
        s['attribution']='© OpenStreetMap contributors, ODbL 1.0  •  openstreetmap.org/copyright'
        s['survey_note']='Exterior reconstruction. Unmeasured dimensions, some footprints, surfaces, planting and rear elevations are estimates.'
        s.render.threads_mode='FIXED'
        s.render.threads=int(os.getenv('THREADS','10'))
        self.instances=[];self.trees=[];self.cars=[];self.counts=defaultdict(int)
        daylight.config(s,int(os.getenv('SAMPLES',48)))
        if os.getenv('OPTICS','1')=='1':
            import optics
            optics.setup(s)
        daylight.sky(s,self.collection('00  光线与镜头  •  Photography/00  天光  •  Daylight'))
        if float(os.getenv('DENSITY','.000235'))>0:
            daylight.atmosphere(s,self.collection('00  光线与镜头  •  Photography/00  天光  •  Daylight'),float(os.getenv('DENSITY','.000235')))
    def collection(self,group):
        if group in self.colls:return self.colls[group]
        if '/' in group:
            par,title=group.rsplit('/',1)
            base=self.collection(par)
        else:base=self.sc.collection;title=group
        c=bpy.data.collections.new(title)
        base.children.link(c);self.colls[group]=c
        return c
    def lamp(self,group,name,pos,color,power,radius,kind,target,cone):
        color=shaders.col(color)[:3]
        interior=any(t in name for t in ('PAGEONE','食尚苑','橱窗','优盛','商业檐口','站台灯','站厅','端厅','入口顶棚','站房东侧','桥底照明','站徽','商场','阅读灯'))
        key=(tuple(color),power,radius,kind,cone,interior)
        if key not in self.lamps:
            li=bpy.data.lights.new(name,kind)
            li.color=color
            if kind in ('SPOT','POINT'):li.shadow_soft_size=radius
            if kind=='AREA':li.size=radius
            if kind=='SPOT':li.spot_size=cone;li.spot_blend=.73
            li.use_custom_distance=True;li.cutoff_distance=max(16,(power**.5)*1.6)
            daylight.light_curve(li,power,int(pos[0]%141)-70,.54 if interior else 0.)
            self.lamps[key]=li
        obj=bpy.data.objects.new(name,self.lamps[key])
        obj.location=pos
        if target is not None:daylight.point(obj,target)
        self.collection(group).objects.link(obj)
    def object(self,g,mesh,name,loc,angle=0,scale=(1,1,1),keys=None):
        obj=bpy.data.objects.new(name,mesh)
        position(obj,loc,angle,scale,keys)
        self.collection(g).objects.link(obj)
        return obj
    def load(self,path):
        path=Path(path)
        data=json.loads((path/'index.json').read_text())
        mats=[shaders.build_material(x) for x in data['materials']]
        for rec in data['batches']:
            me,center=mesh(path,rec,mats)
            if rec['proto']:
                self.protos[rec['proto']].append(me)
            else:
                ob=self.object(rec['group'],me,rec['name'],center,keys=rec['keys'])
                if rec.get('flags',{}).get('bevel'):
                    mod=ob.modifiers.new('Softened edges','BEVEL');mod.width=rec['flags']['bevel'];mod.segments=2
                    mod.limit_method='ANGLE';mod.angle_limit=.6
            self.counts['unique_faces']+=len(me.polygons)
        self.instances.extend(data['instances'])
        self.trees+=data['trees'];self.cars+=data['cars']
        for light in data['lights']:self.lamp(*light)
        print('Imported',path.name,dict(self.counts),flush=True)
    def link(self):
        for group,proto,pos,angle,scale,name,keys in self.instances:
            ls=self.protos.get(proto)
            if not ls:raise KeyError('missing mesh '+str(proto))
            for me in ls:self.object(group,me,name or me.name,pos,angle,scale,keys)
        print('Instanced',len(self.instances),flush=True)
    def sheet(self):
        block=bpy.data.texts.new('请先阅读  •  Scene notes')
        block.write('五道口    WUDAOKOU    /    北京 海淀\n\n1 unit = 1 m, X east, Y north, Z up. Local WGS84 origin 116.331000, 39.992000.\n'
          '道路和建筑来自公开地图并通过地面与空中视角核对。建筑外部为几何重建，估测立面、屋顶、后院与远景不能用于测绘。\n'
          '时间轴 1–1440，每秒 24 帧。按小键盘 0 切换相机，使用标记切换分镜。所有镜头共用本场景。\n'
          'Lighting changes with the frame. Camera cuts use timeline markers. No animated visibility.\n'
          '视口默认简化部分群植和车辆。需要满精度预览时，在几何节点 Linked prototypes 取消勾选 Draft viewport。F12 总是全精度。\n'
          '选中批量物件后按 Tab，移动其中一个点即可移动对应实例。spin 和 size 属性控制角度和尺寸。\n'
          'Mesh sharing is intentional. Object > Relations > Make Single User lets you tailor a single item.\n'
          'The Blender project embeds its textures. The source kit and the survey notes are supplied separately.\n'
          'Map data © OpenStreetMap contributors  •  https://www.openstreetmap.org/copyright  •  ODbL 1.0\n'
          'Material scans CC0 from Poly Haven. Cars CC0 from Mint. Outlined Noto Sans SC, SIL OFL 1.1.\n')
        if '取景  ·  Scout' in bpy.data.workspaces:
            import scout
            scout.notes(block)
    def save(self,path,frame=1):
        self.sheet()
        self.sc.frame_set(frame)
        bpy.context.view_layer.update()
        bpy.context.preferences.filepaths.save_version=0
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active;sp.clip_start=.115;sp.clip_end=38000
                    if not sp.use_local_camera:
                        sp.region_3d.view_distance=123;sp.region_3d.view_location=(50,-44,6)
                    sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
                    sp.overlay.show_overlays=False
                    if screen.name=='Layout':sp.region_3d.view_perspective='CAMERA'
        bpy.ops.file.pack_all()
        path=Path(path).resolve();path.parent.mkdir(parents=True,exist_ok=True)
        print('Writing',path,len(bpy.data.objects),'objects',len(bpy.data.meshes),'meshes',len(bpy.data.materials),'materials',len(bpy.data.images),'images',flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
def podium(city):
    me=bpy.data.meshes.new('Ground')
    me.from_pydata([(-8000,-8000,-.02),(8000,-8000,-.02),(8000,8000,-.02),(-8000,8000,-.02)],[],[(0,1,2,3)])
    me.materials.append(ground_material('court'))
    city.object('Pavement',me,'Test ground',(0,0,0))
def camera(city,pos,target,lens=44,name='01 Survey',shift=0.,dof=0.):
    cam=bpy.data.cameras.new(name)
    cam.lens=lens;cam.sensor_width=36.
    cam.shift_y=shift
    cam.clip_start=.08;cam.clip_end=58000
    obj=bpy.data.objects.new(name,cam)
    city.collection('00  光线与镜头  •  Photography/01  镜头  •  Cameras').objects.link(obj)
    obj.location=pos;daylight.point(obj,target)
    if dof>0:
        cam.dof.use_dof=True;cam.dof.aperture_fstop=dof
        cam.dof.focus_distance=(Vector(target)-obj.location).length
    city.sc.camera=obj
    return obj
