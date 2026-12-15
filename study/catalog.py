"""Inspect the currently open packed Blender city, never save the file.
Export object names, hierarchy and material slots at the beginning of the film.
Rebuild with Blender -b --disable-autoexec CITY.blend -P catalog.py -- NEW_DIR
"""
from pathlib import Path
from collections import Counter,defaultdict
from mathutils import Vector
import csv,sys,math,json,os,bpy
def table(file,cols,rows):
    with file.open('x',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        writer.writerow(cols)
        for row in rows:
            # Prevent spreadsheet execution of unusual names in a customized city.
            writer.writerow([("'"+x if isinstance(x,str) and len(x) and x[0] in '=+-@\r\t\n' else x) for x in row])
def run(dest):
    dest.mkdir(exist_ok=True,parents=True)
    scene=bpy.context.scene
    if scene.get('地理原点 • WGS84') is None:raise ValueError('Select the main Wudaokou city scene first.')
    paths=defaultdict(list)
    def walk(c,path):
        for obj in c.objects:paths[obj].append(path or c.name)
        for child in c.children:
            walk(child,(path+' › ' if path else '')+child.name)
    walk(scene.collection,'')
    before=scene.frame_current
    scene.frame_set(1)
    try:
        mats=[];rows=[];types=Counter();protos=Counter();drafts=Counter();inst={}
        for o in scene.objects:
            mod=next((x for x in o.modifiers if x.type=='NODES' and x.node_group and
                x.node_group.interface.items_tree.get('Prototype') and x.node_group.interface.items_tree.get('Draft')),None)
            if mod:
                full,proxy=[mod[mod.node_group.interface.items_tree[key].identifier] for key in ('Prototype','Draft')]
                count=len(o.data.vertices)
                inst[o]=(full,proxy,count)
                protos[full]+=count
                drafts[proxy]+=count
        for o in sorted(scene.objects,key=lambda item:(paths[item][0],item.name)):
            data=o.data
            animated=[];parent=o.parent
            if o.animation_data and o.animation_data.action:animated.append('物体')
            if data and data.animation_data and data.animation_data.action:animated.append('数据')
            while parent:
                if parent.animation_data and parent.animation_data.action:
                    animated.append('父级');break
                parent=parent.parent
            mesh=o.type=='MESH'
            dist=inst.get(o)
            full=dist[0] if dist else None
            proxy=dist[1] if dist else None
            N=dist[2] if dist else ''
            kind='点阵' if dist else '渲染原型' if o in protos else '视口替身' if o in drafts else {
              'LIGHT':'光源','MESH':'网格','CAMERA':'相机','EMPTY':'控制物体','CURVE':'曲线','FONT':'文字'}.get(o.type,o.type)
            types[kind]+=1
            loc=[round(float(v),4) for v in o.matrix_world.translation]
            extent=['']*6
            if mesh and data.vertices:
                pts=[o.matrix_world@Vector(corner) for corner in o.bound_box]
                extent=[round(fn(p[k] for p in pts),4) for fn in (min,max) for k in range(3)]
            rows.append([' | '.join(paths[o]),o.name,kind,o.parent.name if o.parent else '',data.name if data else '',
                         data.users if data else '',len(data.polygons) if mesh else '',N,full.name if full else '',proxy.name if proxy else '',
                         ' / '.join(animated),len(o.material_slots),int(o.hide_render),*loc,*extent])
            for j,slot in enumerate(o.material_slots):
                if slot.material:mats.append([o.name,j,slot.material.name,slot.link,slot.material.users])
        table(dest/'objects.csv',['集合路径','物体名称','用途','父级','数据块','数据用户数','原始面数','点阵数量','渲染原型名称','视口替身名称','关键帧来源','材质槽数','隐藏渲染',
              '原点东','原点北','原点高','包围盒西','包围盒南','包围盒下','包围盒东','包围盒北','包围盒上'],rows)
        table(dest/'slots.csv',['物体名称','槽号从零开始','材质名称','关联层级','材质用户数'],mats)
        print('CATALOG',json.dumps(dict(objects=len(rows),roles=types,placement_points=sum(protos.values()),
              materials=len({k[2] for k in mats}),slots=len(mats),collections=len(bpy.data.collections)),ensure_ascii=False))
    finally:scene.frame_set(before)
if __name__=='__main__':run(Path(sys.argv[sys.argv.index('--')+1]).resolve())

