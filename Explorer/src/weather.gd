extends Node3D
var weather:MultiMeshInstance3D
var rain:ShaderMaterial
var splash:ImageTexture
var game
var amount:float=.0
var cover:float=.0
var last_quality:int=-1
func initialize(root):
    game=root
    var im=Image.create_from_data(2049,2049,false,Image.FORMAT_RG8,game.pilot.roof)
    splash=ImageTexture.create_from_image(im)
    rain=ShaderMaterial.new()
    rain.shader=load("res://rain.gdshader")
    rain.set_shader_parameter("roof",splash)
    rain.render_priority=20
    var q=QuadMesh.new()
    q.material=rain
    var mm=MultiMesh.new()
    mm.transform_format=MultiMesh.TRANSFORM_3D
    mm.mesh=q
    mm.instance_count=14336
    mm.custom_aabb=AABB(Vector3(-13.,-8.,-13.),Vector3(26.,16.,26.))
    var data=PackedFloat32Array()
    data.resize(14336*12)
    for j in 14336:
        data[j*12]=1.
        data[j*12+5]=1.
        data[j*12+10]=1.
    mm.buffer=data
    weather=MultiMeshInstance3D.new()
    weather.name="LeafRain"
    weather.multimesh=mm
    weather.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    weather.layers=2048
    weather.visible=false
    add_child(weather)
    game.camera.cull_mask|=2048

func tick(delta:float):
    var indoor=game.current_room!=null
    var goal=game.light.rain if not indoor else 0.
    var p:Vector3=game.camera.global_position
    var under:float=1. if game.pilot.roof_at(p)>p.y+1.7 else .0
    cover=lerpf(cover,under,1.-exp(-delta*2.66))
    amount=lerpf(amount,goal,1.-exp(-delta*3.81))
    if last_quality!=game.quality:
        last_quality=game.quality
        weather.multimesh.visible_instance_count=[3650,6936,10240,14336][last_quality]
    var visible_here=not indoor and amount>.004
    weather.visible=visible_here
    if visible_here:
        global_position=p
        rain.set_shader_parameter("amount",amount*(1.-smoothstep(46.,192.,game.pilot.height)))
        rain.set_shader_parameter("normalized_wind",[.27,.61,1.,1.813][game.wind_id])
        rain.set_shader_parameter("time_of_day",game.light.night)

