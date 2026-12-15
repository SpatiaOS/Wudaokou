"""Editable point distributions for repeated meshes. No camera culling.
Move a vertex in Edit Mode, or edit the spin and size point attributes.
"""
import bpy
import numpy as np
from collections import defaultdict
def graph():
    name='种植与排布   /   Linked prototypes'
    if name in bpy.data.node_groups:return bpy.data.node_groups[name]
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    for label,typ in [('Points','Geometry'),('Prototype','Object'),('Draft','Object')]:
        g.interface.new_socket(name=label,in_out='INPUT',socket_type='NodeSocket'+typ)
    g.interface.new_socket(name='Instances',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        n=g.nodes.new(kind);n.location=(x,y);return n
    inp=node('NodeGroupInput',-1020,220)
    view=node('GeometryNodeIsViewport',-1260,572)
    enabled=node('FunctionNodeInputBool',-1260,465)
    enabled.boolean=True
    enabled.label='视口简化   /   Draft viewport'
    enabled.width=211
    enabled.name='Draft viewport'
    test=node('FunctionNodeBooleanMath',-970,551)
    test.operation='AND'
    g.links.new(view.outputs[0],test.inputs[0])
    g.links.new(enabled.outputs[0],test.inputs[1])
    switch=node('GeometryNodeSwitch',-710,135)
    switch.label='视口与渲染  /  Work or render'
    switch.input_type='OBJECT'
    g.links.new(test.outputs[0],switch.inputs[0])
    g.links.new(inp.outputs['Prototype'],switch.inputs[1])
    g.links.new(inp.outputs['Draft'],switch.inputs[2])
    obj=node('GeometryNodeObjectInfo',-310,105)
    obj.transform_space='ORIGINAL'
    obj.inputs['As Instance'].default_value=True
    g.links.new(switch.outputs[0],obj.inputs[0])
    out=node('NodeGroupOutput',375,220)
    inst=node('GeometryNodeInstanceOnPoints',110,220)
    g.links.new(inp.outputs[0],inst.inputs[0]);g.links.new(obj.outputs['Geometry'],inst.inputs['Instance'])
    for j,(key,port) in enumerate([('spin','Rotation'),('size','Scale')]):
        a=node('GeometryNodeInputNamedAttribute',-316,-134-190*j)
        a.data_type='FLOAT_VECTOR'
        a.inputs[0].default_value=key
        g.links.new(a.outputs[0],inst.inputs[port])
    g.links.new(inst.outputs[0],out.inputs[0])
    return g
def road_beams(city,group,parent,idx):
    from vehicles import CARS
    import daylight,shaders
    from mathutils import Vector
    key='lamps.'+str(idx%3)
    if key not in city.lamps:
        li=bpy.data.lights.new('近光  /  Low beam','SPOT')
        li.color=shaders.col(['#fff0d2','#f1f6ff','#ffdfad'][idx%3])[:3]
        li.shadow_soft_size=.094;li.spot_size=.512;li.spot_blend=.919
        li.use_custom_distance=True;li.cutoff_distance=22.
        daylight.light_curve(li,83.,idx*8-41)
        city.lamps[key]=li
    # Parent to the animated lamp assembly. Transform follows all four lanes.
    for sign in (-1,1):
        child=bpy.data.objects.new('近光灯',city.lamps[key])
        child.parent=parent
        child.location=(CARS[idx if idx<11 else 7][1]*.5+.026,sign*.561,.671)
        child.rotation_euler=Vector((8.68,sign*.267,-.72)).to_track_quat('-Z','Y').to_euler()
        city.collection(group).objects.link(child)
def moving_car(city,group,index,name,keys):
    """Parent fittings and animate native rim rotation by road distance."""
    from traffic import AXLE
    from math import dist
    k=str(index);id=int(name.split('.')[-1])
    body=city.protos['car.'+k][0]
    ob=city.object(group,body,'流动  %03d  ·  '%id+body.name,keys[0][1],keys[0][2],keys=keys)
    ob['route_index']=id;ob['fleet_type']=index
    if index in (5,7,9,10):
        # Subdued paint variations, left editable on the body.
        tones=[(1.,1.,1.),(.942,.976,.997),(.23,.28,.362),(.702,.731,.768),
               (.917,.887,.771),(.134,.146,.173),(.986,.988,1.),(.529,.597,.609)]
        ob.color=(*tones[(id*3+index)%len(tones)],1.)
    for q in ('trim.'+k,name,'running.'+k):
        for me in city.protos[q]:
            child=city.object(group,me,me.name,(0,0,0));child.parent=ob
    road_beams(city,group,ob,index)
    a,b,r,side=AXLE[index if index<11 else 7]
    theta=0.;samples=[];last=keys[0][1]
    for f,p,_ in keys:
        theta+=dist(p,last)/r
        samples.append((f,theta))
        last=p
    for x,label in [(a,'后轴'),(b,'前轴')]:
        wheel=city.object(group,city.protos['wheel.'+k][0],label+'  /  '+str(id),(x,0,r))
        wheel.parent=ob
        wheel.cycles.motion_steps=3
        for f,angle in samples:
            wheel.rotation_euler.y=angle
            wheel.keyframe_insert('rotation_euler',index=1,frame=f)
        for fc in wheel.animation_data.action.fcurves:
            for kf in fc.keyframe_points:kf.interpolation='LINEAR'
def distribute(city):
    from studio import proxy
    prototype={};draft={}
    keys_by_mesh={q:k for k,v in city.protos.items() for q in v}
    face_full=0;face_draft=0
    sets=defaultdict(list)
    for group,proto,pos,angle,scale,name,keys in city.instances:
        if keys and proto.startswith('car.') and name and name.startswith('tag.'):
            moving_car(city,group,int(proto.split('.')[1]),name,keys)
            continue
        seq=city.protos.get(proto)
        if not seq:raise KeyError('unknown instance '+str(proto))
        for me in seq:
            if keys is not None or name is not None:
                ob=city.object(group,me,name or me.name,pos,angle,scale,keys)
                if keys and proto.startswith('running.'):road_beams(city,group,ob,int(proto.split('.')[1]))
            else:sets[(group,me)].append((pos,angle,scale))
    for (g,me),arr in sets.items():
        if len(arr)<9:
            for pos,a,scale in arr:city.object(g,me,me.name,pos,a,scale)
            continue
        if me not in prototype:
            obj=city.object('90   原型库  •  Linked sources',me,me.name,(0,0,0))
            obj.hide_render=True;obj.hide_set(True)
            prototype[me]=obj
            draft[me]=proxy(city,obj,keys_by_mesh[me])
        pc=bpy.data.meshes.new(me.name+'   /   Sites')
        pc.vertices.add(len(arr))
        pc.vertices.foreach_set('co',np.array([r[0] for r in arr],dtype='f4').ravel())
        for name,values in [('spin',[(0,0,r[1]) for r in arr]),('size',[r[2] for r in arr])]:
            field=pc.attributes.new(name,'FLOAT_VECTOR','POINT')
            field.data.foreach_set('vector',np.array(values,dtype='f4').ravel())
        pc.update()
        s=city.object(g,pc,me.name+f'   × {len(arr)}',(0,0,0))
        m=s.modifiers.new('种植与排布 / Distribution','NODES')
        m.node_group=q=graph()
        m[q.interface.items_tree['Prototype'].identifier]=prototype[me]
        m[q.interface.items_tree['Draft'].identifier]=draft[me]
        s['placements']=len(arr)
        face_full+=len(arr)*len(me.polygons)
        face_draft+=len(arr)*len(draft[me].data.polygons)
    city.sc['instances_full_faces']=face_full
    city.sc['instances_draft_faces']=face_draft
    print('Distribution pass: full / work faces',face_full,face_draft,flush=True)
    print('Distributed',len(city.instances),'placements /',len(prototype),'source meshes',flush=True)
