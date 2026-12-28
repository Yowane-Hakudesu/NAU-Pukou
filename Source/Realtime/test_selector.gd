extends SceneTree
const Assets=preload("res://assets.gd")
const Lighting=preload("res://lighting.gd")
const Rover=preload("res://rover.gd")
var camera:Camera3D
var pilot
var kit
var light
func _init():
    call_deferred("exercise")
func _get_tree():return self
func exercise():
    root.size=Vector2i(1440,810)
    camera=Camera3D.new()
    camera.near=.057
    camera.far=6100.
    camera.fov=61.
    root.add_child(camera)
    kit=Assets.new(root)
    for k in ["stone","glass","water"]:
        kit.mats[k]=ShaderMaterial.new()
    var pts=kit.json_file("places.json")
    pilot=Rover.new(kit,camera,pts)
    light=Lighting.new()
    root.add_child(light)
    light.main_cam=camera
    light.kit=kit
    kit.host=load("res://main.gd").new()
    kit.host.pilot=pilot
    var dummy=Node3D.new()
    root.add_child(dummy)
    var sections=kit.json_file("Campus.json").meshes
    sections.append_array(kit.json_file("Horizon.json").meshes)
    for entry in sections:
        if entry.shader=="water":
            kit.setup(MeshInstance3D.new(),entry,dummy)
    await process_frame
    var active=[]
    var miss=0
    var timings=[]
    for p in pts:
        pilot.jump_to(int(p.id))
        var t=Time.get_ticks_usec()
        var c=light.evaluate(camera.global_transform)
        timings.append(Time.get_ticks_usec()-t)
        if c:
            active.append([int(p.id),c.key])
        elif int(p.id) in [3,31,207,54,97,205,218,110]:miss+=1
    timings.sort()
    print("selected ",active,"  misses ",miss)
    print("median ",timings[22]," us, max ",timings.max()," us")
    var level=kit.json_file("lakes.json").map(func(l):return float(l.z))
    level.append_array([5.914,20.727,17.435,.518,7.194])
    var exercised={}
    for p in kit.json_file("waterside.json"):
        pilot.takeoff()
        camera.position=Vector3(p.eye[0],p.eye[2],-p.eye[1])
        camera.look_at(Vector3(p.target[0],p.target[2],-p.target[1]))
        camera.fov=clampf(rad_to_deg(2.*atan(10.125/p.lens)),14.,75.)
        light.near_centre=Vector3.INF
        var hit=light.evaluate(camera.global_transform)
        if not hit or absf(hit.height-level[int(p.body)])>.005:
            print("MISS ",p.label, " expected ",level[int(p.body)]," got ",hit.key if hit else "none")
            miss+=1
        else:
            exercised[hit.key]=hit.height
    print("unique reflections ",exercised.size()," / ",kit.waters.size(),", errors ",miss)
    kit.host.free()
    quit(0 if miss==0 and exercised.size()==27 else 1)
