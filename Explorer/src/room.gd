extends Node
## Separate interior exhibits are expressed in local metres. Keep the last
## outdoor camera and its walk anchor untouched across exhibit changes.
var game
var kit
var pilot
var light
var camera:Camera3D
var doc:Dictionary
var key:String
var cells:PackedByteArray
var width:int
var rows:int
var level_count:int
var surface:int=5
var minimum:Vector3
var maximum:Vector3
var last_portal:int=0
var caption:String=""
var sources:Array=[]
var previous:Dictionary={}
var last_floor:int=-1
var old_layers:int=1|2|8|32|64|128
var is_hall=false
var hold=Vector3.INF
var lights_valid=false
var centre=Transform3D.IDENTITY
var old_casters:int=0
var indirect:bool=false
const BUFFERS=["gi_day","gi_day_dir","gi_lamp","gi_lamp_dir"]
# These are scene anchors for representative views; room numbers and exact
# window coordinates are not inferred from a user's dormitory photos.
const ANCHORS={
    "Deyi":[2048,.0,.0,.0,.0],
    "Arena":[4096,113.01,6.385,484.86,.0],
    "Ceremony":[4096,113.01,6.385,484.86,.0],
    "Classroom":[8192,39.21,10.64,-134.47,90.],
    "QinS":[65536,642.44,10.96,-142.385,27.],
    "QinN1":[32768,620.36,11.03,-187.8,27.],
    "QinN2":[32768,627.42,11.03,-191.4,27.],
    "Qin10":[16384,601.94,13.16,-226.62,27.],
    "Qin13":[65536,650.55,13.87,-146.6,27.]
}

func v3(a)->Vector3:return Vector3(a[0],a[1],a[2])

func set_domain(loader,player,selection:String)->bool:
    pilot=player
    kit=loader
    key=selection
    is_hall=key=="Arena" or key=="Ceremony"
    doc=kit.json_file("interiors.json")[key]
    width=int(doc.w)
    rows=int(doc.h)
    level_count=doc.floors.size()
    minimum=v3(doc.limits[0])
    maximum=v3(doc.limits[1])
    cells=pilot.unpack_file(key+".walk",width*rows*level_count)
    if cells.size()!=width*rows*level_count:
        kit.last_error="无法加载室内通行图 "+key
        return false
    surface=4 if is_hall else 5
    return true

func initialize(scene,selection:String)->bool:
    game=scene
    light=game.light
    camera=game.camera
    old_layers=camera.cull_mask
    if not set_domain(game.kit,game.pilot,selection):return false
    old_casters=light.sun.shadow_caster_mask
    for k in kit.sectors:previous[k]=kit.sectors[k].visible
    if not await kit.read_section(key):return false
    var loc=ANCHORS[key]
    centre=Transform3D(Basis(Vector3.UP,deg_to_rad(loc[4])),Vector3(loc[1],loc[2],loc[3]))
    game.viewer_frame.global_transform=centre
    kit.sectors[key].global_transform=centre
    camera.cull_mask=(old_layers|16)&~int(loc[0])
    light.sun.shadow_caster_mask=(old_casters|16)&~int(loc[0])
    camera.far=1990.
    camera.near=.026
    pilot.room=self
    light.indoor=true
    light.light_hold=Vector3.INF
    kit.shared("indoor",1.)
    for info in game.room_list:
        if key==info[0]:caption=info[1]
    indirect=load_probes()
    make_lights()
    floor_key(0)
    sync()
    return true

func load_probes()->bool:
    var file_path=kit.path(key+".gi")
    if game.arg.has("nobounce") or not FileAccess.file_exists(file_path):return false
    var f=FileAccess.open(file_path,FileAccess.READ)
    if f==null or f.get_buffer(4).get_string_from_ascii()!="IRR1":return false
    var w=int(f.get_32())
    var h=int(f.get_32())
    var d=int(f.get_32())
    if maxi(w,maxi(h,d))>512 or w*h*d<=0 or f.get_length()!=48+w*h*d*18:return false
    var first=Vector3(f.get_float(),f.get_float(),f.get_float())
    var step=Vector3(f.get_float(),f.get_float(),f.get_float())
    var rays=f.get_32()
    var depth=f.get_32()
    var mat:ShaderMaterial=kit.mats.room
    mat.set_shader_parameter("gi_step",step)
    mat.set_shader_parameter("gi_first",first)
    mat.set_shader_parameter("gi_dims",Vector3(w,h,d))
    mat.set_shader_parameter("gi_frame",centre.affine_inverse())
    for j in 4:
        var fmt=Image.FORMAT_RGBH if j%2==0 else Image.FORMAT_RGB8
        var bytes=w*h*(6 if j%2==0 else 3)
        var slices:Array[Image]=[]
        for z in d:slices.append(Image.create_from_data(w,h,false,fmt,f.get_buffer(bytes)))
        var block=ImageTexture3D.new()
        if block.create(fmt,w,h,d,false,slices)!=OK:return false
        mat.set_shader_parameter(BUFFERS[j],block)
    f.close()
    print("Indirect light ",key," ",w*h*d," probes, ",rays," rays per probe, ",depth," indirect bounces")
    mat.set_shader_parameter("use_bounce",true)
    return true

func make_lights():
    var group="arena" if is_hall else "study" if key=="Deyi" else "classroom" if key=="Classroom" else "qinroom"
    var all=kit.json_file("lights.json")[group]
    for l in all:
        var p=Vector3(l.p[0]-float(doc.get("origin",0.)),l.p[2],-l.p[1])
        if group=="qinroom" and absf(p.x)>5.99:continue
        if key=="Arena" and l.name.contains("典礼"):continue
        var d=l.direction
        var dir=Vector3(d[0],d[2],-d[1]).normalized() if d!=null else Vector3.DOWN
        var c=l.color
        var watts=float(l.power)
        var size=clampf(l.size,.1,8.5)
        var sky=l.name.contains("漫射") and is_hall or l.name.contains("窗") or l.name.contains("阳台")
        var spot=SpotLight3D.new()
        spot.light_color=Color(c[0],c[1],c[2]).linear_to_srgb()
        spot.light_size=clampf(size*.142,.021,.695)
        spot.spot_range=clampf(sqrt(watts)*.68+size*.4+2.68,4.,8.4) if not is_hall else 31.7
        spot.spot_angle=68.7 if size>.55 else 56.4
        spot.spot_angle_attenuation=.767
        spot.spot_attenuation=1.67 if is_hall else 1.726
        spot.light_specular=.58 if sky else .773
        spot.light_cull_mask=16
        spot.shadow_caster_mask=16
        spot.shadow_bias=.059
        spot.shadow_normal_bias=1.18
        spot.shadow_blur=1.3
        spot.light_volumetric_fog_energy=.0
        add_child(spot)
        spot.global_position=centre*(p+dir*minf(.33,.094+size*.033))
        dir=centre.basis*dir
        spot.look_at(spot.global_position+dir,Vector3.RIGHT if absf(dir.y)>.965 else Vector3.UP)
        var energy=watts*(.192 if is_hall else .049 if key=="Deyi" else .107 if group=="qinroom" else .062)
        sources.append({"p":p,"lamp":spot,"power":energy,"sky":sky})

func sync():
    var env:Environment=light.environment
    env.fog_enabled=true
    env.fog_density=.00051+light.rain*.00111+light.night*.00017
    env.volumetric_fog_enabled=false
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color(.919,.954,1.).lerp(Color(1.,.847,.724),light.night*.7)
    env.ambient_light_energy=(.43 if is_hall else .357)*(1.-light.night*.56)
    if indirect:
        var outdoor=float({"day":1.,"clear":1.09,"dusk":.6,"night":.042,"blue":.224,"rain":.694}[light.mode])
        var sun_color=Vector3(.995,.999,1.).lerp(Vector3(1.,.52,.24),.77 if light.mode=="dusk" else .0)
        var lamp=3.72 if key.begins_with("Qin") else 4.43 if key=="Classroom" else 3.4
        var bounce=2.94 if key=="Classroom" else 2.16
        kit.mats.room.set_shader_parameter("gi_gain",Vector2(outdoor*bounce,lamp*(1.+light.night*.17)))
        kit.mats.room.set_shader_parameter("gi_tint",sun_color)
        env.ambient_light_energy=(.188 if is_hall else .124)*(1.-light.night*.33)
    env.ssao_radius=.84 if not is_hall else 1.4
    env.ssil_radius=1.83 if not is_hall else 3.271
    env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
    light.bias=.164-.45*light.night
    light.apply_ev()
    light.sun.light_energy=light.preset.sun*.644
    light.sun.directional_shadow_split_1=.057
    light.sun.directional_shadow_split_2=.17
    light.sun.directional_shadow_split_3=.449
    light.light_hold=Vector3.INF
    kit.shared("wetness",.0)
    for s in sources:
        s.lamp.light_energy=s.power*((1.-light.night)*.89 if s.sky else 1.+.212*light.night)
    hold=Vector3.INF
    refresh()

func tear_down():
    kit.mats.room.set_shader_parameter("use_bounce",false)
    for attr in BUFFERS:kit.mats.room.set_shader_parameter(attr,null)
    for s in sources:s.lamp.visible=false
    pilot.room=null
    camera.cull_mask=old_layers
    light.sun.shadow_caster_mask=old_casters
    game.viewer_frame.global_transform=Transform3D.IDENTITY
    camera.far=light.clip_far
    camera.near=.047
    for k in kit.sectors:kit.sectors[k].visible=previous.get(k,false)
    kit.shared("indoor",0.)
    kit.shared("wetness",light.rain)
    light.indoor=false
    light.light_hold=Vector3.INF
    light.bias=.0
    light.apply_ev()
    light.sun.light_energy=light.preset.sun
    light.sun.directional_shadow_split_1=.063
    light.sun.directional_shadow_split_2=.177
    light.sun.directional_shadow_split_3=.41
    var env:Environment=light.environment
    env.fog_enabled=true
    env.ssao_radius=1.78
    env.ssil_radius=3.271
    env.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
    env.ambient_light_energy=.60+light.night*.13+light.rain*.26

func nearest_level(y:float)->int:
    for i in range(1,level_count):
        if y<(doc.floors[i-1]+doc.floors[i])*.5:return i-1
    return level_count-1

# Return the closest elevation compatible with the approach to a stair.
# At the turn landing, both lanes meet at the half-storey mark. Only
# the side facing the floor may be entered at the other end.
func height_at(p:Vector3)->float:
    if not doc.stairs.is_empty():
        for s in doc.stairs:
            var dx=p.x-float(s.x)
            var run=float(s.run)
            var depth=float(s.z)-p.z
            if depth<0. or depth>run+1.979 or absf(dx)>1.996:continue
            var levels=int(s.levels)
            if p.y>doc.floors[levels]+.54:continue
            if absf(dx)>1.53 or depth>run+1.489 or (depth<run+.235 and absf(dx)<.396):return -999.
            var h=-999.
            var progress=clampf(depth/run,0.,1.)*.5
            if dx>0.:progress=1.-progress
            for i in levels:
                var near=lerpf(doc.floors[i],doc.floors[i+1],progress)
                if absf(near-p.y)<absf(h-p.y):h=near
            return h
    var i=nearest_level(p.y)
    var col=roundi((p.x-doc.x0)*doc.ppm)
    var row=roundi((p.z-doc.z0)*doc.ppm)
    if col<0 or row<0 or col>=width or row>=rows:return -999.
    if cells[col+row*width+i*width*rows]==0:return -999.
    return float(doc.floors[i])

func can_walk(p:Vector3,prev:Vector3)->bool:
    return absf(height_at(p)-prev.y)<.217

func floor_height(p:Vector3)->float:
    var y=height_at(p)
    if y< -500.:return doc.floors[nearest_level(p.y)]
    return y

func floor_key(index:int):
    if index<0 or index>=doc.portals.size():return
    var shot=doc.portals[index]
    var start=shot
    if shot.get("free",false):
        for t in doc.portals:
            if not t.get("free",false):
                start=t
                break
    pilot.mode=0
    pilot.feet=v3(start.feet)
    pilot.look_angles(v3(start.target)-pilot.feet-Vector3.UP*1.655)
    pilot.anchor={"feet":pilot.feet,"yaw":pilot.yaw,"pitch":pilot.pitch}
    pilot.fov=game.user_fov
    if shot.get("free",false):
        pilot.at=v3(shot.eye)
        pilot.mode=1
        pilot.look_angles(v3(shot.target)-pilot.at)
        pilot.fov=clampf(rad_to_deg(2.*atan(10.125/shot.lens)),33.,76.)
    pilot.reset()
    last_portal=index
    last_floor=-1
    game.visor.place_name=caption
    game.visor.secondary=shot.title
    game.visor.label_seconds=4.2
    refresh()

func reset_player():floor_key(last_portal)

func refresh():
    var v:Vector3=camera.position
    if v.distance_squared_to(hold)>.62 or game.quality>=2!=lights_valid:
        hold=v
        lights_valid=game.quality>=2
        var nearest=[]
        for s in sources:
            var dist=s.p.distance_squared_to(v)
            s.lamp.visible=key!="Deyi" or (dist<2520. and absf(s.p.y-v.y)<7.85)
            if s.lamp.visible and lights_valid and dist<(528. if is_hall else 104.):
                nearest.append([dist,s.lamp])
            elif s.lamp.shadow_enabled:s.lamp.shadow_enabled=false
        nearest.sort_custom(func(a,b):return a[0]<b[0])
        for i in nearest.size():nearest[i][1].shadow_enabled=i<(7 if game.quality>=3 else 4)
    var floor=nearest_level(v.y-1.655)
    if last_floor!=floor:
        if last_floor>=0 and key=="Deyi":
            game.visor.secondary="第 %d 层"%(floor+1)
            game.visor.label_seconds=2.38
        last_floor=floor
        var prompt=""
        if key=="Deyi":prompt="%dF    ·    1 – 5 楼层    6 阅览室    Tab 回到校园"%(floor+1)
        elif doc.portals.size()>1:prompt="1 – %d 切换机位    ·    Tab 回到校园"%doc.portals.size()
        else:prompt="Tab 回到校园"
        game.visor.prompt=prompt

