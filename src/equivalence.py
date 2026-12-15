"""Compare the original picture project and the standalone edition.
Check geometry, attribute assignment, animation, image hashes and instance data.
Use the Python interpreter in Blender 4.5 or the corresponding bpy wheel.
"""
import sys,bpy,hashlib,json,numpy as np
from pathlib import Path
def update(h,v):h.update(str(v).encode('utf-8')+b'\0')
def numeric(h,data,attr,shape,kind):
    if not len(data):return
    v=np.empty(shape*len(data),dtype=kind)
    data.foreach_get(attr,v)
    h.update(v.data)
def vec(v):
    try:return tuple(v)
    except TypeError:return v
def digest(path):
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
    result={}
    h=hashlib.sha256()
    for m in sorted(bpy.data.meshes,key=lambda a:a.name):
        update(h,[m.name,len(m.polygons),len(m.vertices),[u.name if u else None for u in m.materials]])
        numeric(h,m.vertices,'co',3,'f4')
        numeric(h,m.loops,'vertex_index',1,'i4')
        numeric(h,m.polygons,'loop_start',1,'i4')
        numeric(h,m.polygons,'material_index',1,'i4')
        numeric(h,m.polygons,'use_smooth',1,'?')
        for k in sorted(m.attributes.keys()):
            if k.startswith('.') or k in ('position','material_index'):continue
            a=m.attributes[k];update(h,(k,a.domain,a.data_type))
            typ={'FLOAT':('value',1,'f4'),'BOOLEAN':('value',1,'?'),'INT':('value',1,'i4'),'FLOAT_VECTOR':('vector',3,'f4'),'FLOAT2':('vector',2,'f4'),'FLOAT_COLOR':('color',4,'f4'),'BYTE_COLOR':('color',4,'f4')}.get(a.data_type)
            if typ:numeric(h,a.data,*typ)
    result['mesh_coordinates_topology_materials_and_attributes']=h.hexdigest()
    h=hashlib.sha256()
    for o in sorted(bpy.data.objects,key=lambda a:a.name):
        update(h,(o.name,o.data.name if o.data else None,o.parent.name if o.parent else None,o.hide_render,tuple(tuple(r) for r in o.matrix_world),[i.type for i in o.modifiers]))
    result['objects_at_first_frame']=h.hexdigest()
    h=hashlib.sha256()
    for a in sorted(bpy.data.actions,key=lambda a:a.name):
        update(h,a.name)
        # Camera transforms and lens keys may occupy different slots.
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    update(h,bag.slot.identifier)
                    for c in bag.fcurves:
                        update(h,(c.data_path,c.array_index))
                        for k in ('co','handle_left','handle_right'):numeric(h,c.keyframe_points,k,2,'f4')
                        numeric(h,c.keyframe_points,'interpolation',1,'i4')
    result['animation_and_handles']=h.hexdigest()
    h=hashlib.sha256()
    for m in sorted(bpy.data.materials,key=lambda a:a.name):
        if not m.users:continue
        update(h,(m.name,m.use_nodes,tuple(m.diffuse_color)))
        if not m.use_nodes:continue
        t=m.node_tree
        for n in sorted(t.nodes,key=lambda a:a.name):
            update(h,(n.name,n.type))
            for j in n.inputs:
                if j.is_linked or not hasattr(j,'default_value'):continue
                v=vec(j.default_value)
                if v is not None and not isinstance(v,(tuple,int,float,bool,str)):v=v.name
                update(h,(j.name,v))
        for l in t.links:update(h,(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier))
    result['used_material_inputs_and_connections']=h.hexdigest()
    return result,{m.name:m.users for m in bpy.data.materials}
if __name__=='__main__':
    a,b,out=sys.argv[-3:]
    one,c1=digest(a);two,c2=digest(b)
    delta={k:[c1.get(k),c2.get(k)] for k in sorted(set(c1)|set(c2)) if c1.get(k)!=c2.get(k)}
    print('material delta',delta)
    print({k:one[k]==two[k] for k in one})
    Path(out).write_text(json.dumps({'original':one,'packed':two,'material_delta':delta},ensure_ascii=False,indent=2))
    assert one==two and all((i or 0)==(j or 0) for i,j in delta.values())
