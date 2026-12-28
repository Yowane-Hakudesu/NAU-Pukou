extends Node
const SHELLS:int=2048|4096|8192|16384|32768|65536
## One extra viewport per active lake, with a reflected transform and a clip
## height shared by the geometry shaders. The main view supplies refraction.
var kit
var main_cam:Camera3D
var environment:Environment
var mirror_env:Environment
var rig:WorldEnvironment
var sun:DirectionalLight3D
var surface:SubViewport
var reflection:Camera3D
var mode:String="day"
var preset:Dictionary
var skies:Dictionary
var active_height:float=-10000.
var active_key:String=""
var use_mirror:=true
var mirror_scale:=.58
var base_exposure:=.94
var ev:=0.0
var wind:int=2
var night:=0.
var rain:=0.
var weather_busy:=false
var focus:Vector3=Vector3.ZERO
var advanced:=true
var indoor:=false
var depth_last:=0.0
var clip_far:=6500.
var visible_lakes:=0
var chosen_lake={}
var near_centre:=Vector3.INF
var near_dir:=Vector3.UP
var near_lens:=-1.
var cycles:int=0
var last_view:Transform3D
var prev_light=""
var sky_image:ImageTexture
var clip_region:AABB
var pool:Array=[]
var washes:Array=[]
var sources:Array=[]
var light_hold:Vector3=Vector3.INF
var local_shadows:int=1|4|512|1024
var local_quota:int=4
var light_heading:Vector3=Vector3.UP
var bias:float=0.0
var weather_names={"day":"晴间云","dusk":"落日","night":"月夜","rain":"雨天","clear":"晴空","blue":"蓝调时刻"}

func initialize(loader,view:Camera3D):
    kit=loader
    main_cam=view
    skies=kit.json_file("skies.json")
    rig=WorldEnvironment.new()
    environment=Environment.new()
    rig.environment=environment
    add_child(rig)
    sun=DirectionalLight3D.new()
    add_child(sun)
    sun.name="Sun"
    sun.shadow_enabled=true
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
    sun.directional_shadow_blend_splits=true
    sun.directional_shadow_pancake_size=96.
    sun.directional_shadow_split_1=.063
    sun.directional_shadow_split_2=.177
    sun.directional_shadow_split_3=.41
    sun.directional_shadow_fade_start=.84
    sun.directional_shadow_max_distance=295.
    sun.shadow_bias=.033
    sun.shadow_normal_bias=.79
    sun.shadow_blur=1.11
    sun.light_angular_distance=.37
    sun.light_volumetric_fog_energy=.86
    sun.light_specular=.84
    environment.background_mode=Environment.BG_SKY
    var world_sky=Sky.new()
    world_sky.sky_material=kit.sky_mat
    world_sky.process_mode=Sky.PROCESS_MODE_QUALITY
    world_sky.radiance_size=Sky.RADIANCE_SIZE_256
    environment.sky=world_sky
    environment.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
    environment.ambient_light_sky_contribution=1.
    environment.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
    environment.ambient_light_energy=.61
    environment.tonemap_mode=Environment.TONE_MAPPER_AGX
    environment.tonemap_agx_white=14.
    environment.tonemap_agx_contrast=1.151
    environment.adjustment_enabled=true
    environment.adjustment_contrast=1.051
    environment.adjustment_saturation=1.11
    environment.ssao_enabled=true
    environment.ssao_radius=1.78
    environment.ssao_intensity=2.43
    environment.ssao_power=1.474
    environment.ssao_detail=.706
    environment.ssao_light_affect=.22
    environment.ssao_ao_channel_affect=.15
    environment.ssil_enabled=true
    environment.ssil_radius=3.271
    environment.ssil_intensity=1.127
    environment.ssil_normal_rejection=1.246
    environment.glow_enabled=true
    environment.glow_blend_mode=Environment.GLOW_BLEND_MODE_ADDITIVE
    environment.glow_normalized=true
    environment.glow_intensity=.178
    environment.glow_strength=.878
    environment.glow_bloom=.0
    environment.glow_hdr_threshold=1.344
    environment.glow_hdr_scale=1.35
    environment.glow_hdr_luminance_cap=9.6
    environment.fog_enabled=true
    environment.fog_mode=Environment.FOG_MODE_EXPONENTIAL
    environment.fog_sun_scatter=.075
    environment.fog_sky_affect=.044
    environment.fog_aerial_perspective=.47
    environment.fog_density=.00047
    environment.volumetric_fog_enabled=true
    environment.volumetric_fog_density=.00041
    environment.volumetric_fog_ambient_inject=.16
    environment.volumetric_fog_length=132.
    environment.volumetric_fog_sky_affect=.11
    environment.volumetric_fog_anisotropy=.53
    mirror_env=environment.duplicate()
    mirror_env.tonemap_mode=Environment.TONE_MAPPER_LINEAR
    mirror_env.tonemap_exposure=1.
    mirror_env.ssao_enabled=false
    mirror_env.ssil_enabled=false
    mirror_env.adjustment_enabled=false
    mirror_env.glow_enabled=false
    mirror_env.volumetric_fog_enabled=false
    surface=SubViewport.new()
    surface.name="LakeMirror"
    surface.own_world_3d=false
    surface.world_3d=get_viewport().world_3d
    surface.handle_input_locally=false
    surface.disable_3d=false
    surface.use_hdr_2d=true
    surface.render_target_update_mode=SubViewport.UPDATE_DISABLED
    surface.render_target_clear_mode=SubViewport.CLEAR_MODE_ALWAYS
    surface.positional_shadow_atlas_size=0
    add_child(surface)
    reflection=Camera3D.new()
    reflection.environment=mirror_env
    reflection.name="ReflectionCamera"
    surface.add_child(reflection)
    reflection.current=true
    reflection.cull_mask=1|8|64|128|262144|SHELLS
    reflection.near=.085
    reflection.far=clip_far
    main_cam.cull_mask=1|2|8|32|64|128|256|512|SHELLS
    main_cam.far=clip_far
    main_cam.near=.047
    main_cam.fov=61.
    resize()
    get_viewport().size_changed.connect(resize)
    kit.mats.water.set_shader_parameter("lake_mirror",surface.get_texture())
    load_lights()
    change_weather("day")

func resize():
    var dims=get_viewport().get_visible_rect().size
    var scale=minf(mirror_scale,1792./maxf(1.,dims.x))
    var w=maxi(176,roundi(dims.x*scale))
    var h=maxi(100,roundi(dims.y*scale))
    surface.size=Vector2i(w,h)

func change_weather(key:String):
    if not skies.has(key):return
    mode=key
    preset=skies[key]
    night=float(preset.night)
    rain=1. if key=="rain" else 0.
    var az=deg_to_rad(preset.az)
    var alt=deg_to_rad(preset.alt)
    var dir=Vector3(cos(az)*cos(alt),sin(alt),sin(az)*cos(alt))
    sun.global_position=dir*213.
    sun.look_at(Vector3.ZERO,Vector3.UP)
    var col=preset.color
    sun.light_color=Color(col[0],col[1],col[2])
    sun.light_energy=preset.sun
    sun.shadow_enabled=key!="rain"
    sun.light_angular_distance=.38 if key not in ["dusk","blue"] else .53
    sky_image=kit.raw_tex(preset.file,4096,2048,Image.FORMAT_RGBH,true)
    kit.shared("panorama",sky_image)
    kit.shared("azimuth",preset.u-az/TAU)
    kit.shared("sun_vec",dir)
    kit.shared("solar",Vector3(col[0],col[1],col[2])*preset.sun)
    kit.shared("sky_power",float(preset.energy))
    kit.shared("night",night)
    kit.shared("wetness",rain)
    set_wind(wind)
    environment.ambient_light_energy=.60+night*.13+rain*.26
    environment.glow_intensity=.14+.204*night
    environment.glow_hdr_threshold=1.43-.715*night
    var fog_col=Color(.66,.744,.808)
    if key=="dusk":fog_col=Color(.989,.673,.456)
    if key=="night":fog_col=Color(.293,.398,.512)
    if key=="blue":fog_col=Color(.603,.564,.642)
    if key=="rain":fog_col=Color(.669,.704,.718)
    for env in [environment,mirror_env]:
        env.ambient_light_energy=environment.ambient_light_energy
        env.fog_light_color=fog_col
        env.fog_light_energy=.98-night*.62
        env.fog_aerial_perspective=.425 if key!="dusk" else .28
        env.fog_density=.00039+night*.000122+rain*.00116
        env.fog_sun_scatter=.104 if key=="dusk" else .058
    environment.volumetric_fog_density=.000343+.000403*night+.00151*rain
    environment.volumetric_fog_albedo=fog_col
    base_exposure={"day":.918,"clear":.896,"dusk":1.083,"night":1.572,"blue":1.226,"rain":1.122}[key]
    apply_ev()
    light_hold=Vector3.INF
    near_centre=Vector3.INF
    print("Sky  ",mode,"  gain ",environment.tonemap_exposure)

func set_wind(which:int):
    wind=which
    var base:float={"day":1.136,"clear":1.36,"blue":.668,"dusk":.782,"night":.687,"rain":1.071}[mode]
    for item in [kit.mats.water,kit.mats.silk,kit.mats.stone]:item.set_shader_parameter("wave_force",[.113,.583,base,1.827][which])

func apply_ev():
    environment.tonemap_exposure=base_exposure*pow(2.,ev+bias)

func sight(origin:Vector3,target:Vector3)->bool:
    # Reject long sightlines behind a building or a slope before allocating
    # a second 3-D render. Tiny occluders and handrails are intentionally ignored.
    var d=target-origin
    var n=ceili(d.length()/2.82)
    if n<8:return true
    var high=0
    var actor=kit.host.pilot
    var step=d/n
    var point=origin+step
    for k in range(1,n-1):
        if point.y<actor.roof_at(point)-.13:
            high+=1
            if high>1:return false
        else:high=0
        point+=step
    return true

func evaluate(v:Transform3D)->Dictionary:
    var pos=v.origin
    var forward=-v.basis.z
    if pos.distance_squared_to(near_centre)<2.56 and absf(pos.y-near_centre.y)<.312 and near_dir.dot(forward)>.9984 and absf(main_cam.fov-near_lens)<1.2:
        return chosen_lake
    near_centre=pos
    near_dir=forward
    near_lens=main_cam.fov
    var candidates=[]
    var planes=main_cam.get_frustum()
    visible_lakes=0
    for patch in kit.waters:
        if pos.y<patch.height+.033:continue
        var box:AABB=patch.box
        var offset:Vector3=patch.mid-pos
        var dist=offset.length()
        var closest=pos.clamp(box.position,box.end)
        var proximity=pos.distance_to(closest)
        if proximity>minf(680.,71.+5.35*patch.radius):continue
        if proximity>22. and patch.size/(1.+dist*dist)<.00142:continue
        var visible=true
        for plane in planes:
            if plane.distance_to(box.get_support(-plane.normal))>0.:
                visible=false
                break
        if not visible:continue
        visible_lakes+=1
        var weight=clampf((forward.dot(offset)/maxf(dist,.01))*.76+.35,.065,1.)*minf(1.75,sqrt(patch.size)*.719/maxf(1.,dist))
        weight+=1.96/(1.+proximity)
        if absf(patch.height-active_height)<.02:weight*=1.165
        if patch.key.contains("主水面"):weight*=1.27
        if weight>.024:candidates.append([weight,patch])
    candidates.sort_custom(func(a,b):return a[0]>b[0])
    chosen_lake={}
    var hf=tan(deg_to_rad(main_cam.fov*.52))
    var wh=get_viewport().get_visible_rect().size
    var wf=hf*wh.x/wh.y
    for hit in candidates:
        var patch:Dictionary=hit[1]
        var visible=false
        var samples:PackedVector3Array=patch.anchors
        var attempts=0
        # A winding creek can have a thousand probes. Check nearby visible
        # probes before testing distant rays along the full bounding box.
        if samples.size()>96 and pos.distance_to(pos.clamp(patch.box.position,patch.box.end))<23.:
            for to in samples:
                var vec:Vector3=to-pos
                var along=vec.dot(forward)
                if vec.length_squared()<342. and along>.075 and absf(vec.dot(v.basis.x))<along*wf+.77 and absf(vec.dot(v.basis.y))<along*hf+.77:
                    visible=true
                    break
        if visible:
            chosen_lake=patch
            break
        for to in samples:
            var delta:Vector3=to-pos
            var depth=delta.dot(forward)
            if depth<.04 or absf(delta.dot(v.basis.x))>depth*wf+1. or absf(delta.dot(v.basis.y))>depth*hf+1.:continue
            if sight(pos,to):
                visible=true
                break
            attempts+=1
            if attempts>=21:break
        if visible or samples.is_empty():
            chosen_lake=patch
            break
    return chosen_lake

func mirror_pose():
    var v=main_cam.global_transform
    var pos=v.origin
    var fwd=-v.basis.z
    var target:Dictionary={}
    if use_mirror and not indoor and pos.y<468.:
        target=evaluate(v)
    else:
        visible_lakes=0
        near_centre=Vector3.INF
    if target.is_empty():
        surface.render_target_update_mode=SubViewport.UPDATE_DISABLED
        kit.mats.water.set_shader_parameter("mirror_mix",0.)
        active_key=""
        return
    var height:float=target.height
    var label:String=target.key
    if abs(active_height-height)>.001:
        active_height=height
        kit.shared("mirror_height",height)
    active_key=label
    kit.mats.water.set_shader_parameter("mirror_mix",1.)
    var basis=v.basis
    var reflected=Basis(basis.x.reflect(Vector3.UP)*-1.,basis.y.reflect(Vector3.UP),basis.z.reflect(Vector3.UP)*-1.)
    pos.y=2.*height-pos.y
    reflection.global_transform=Transform3D(reflected,pos)
    reflection.fov=main_cam.fov
    reflection.keep_aspect=main_cam.keep_aspect
    reflection.near=main_cam.near
    # A stationary camera still refreshes the animated foliage and moving
    # highlights. In motion render a new reflected view each frame.
    var stable=last_view.is_equal_approx(v) and prev_light==mode
    cycles=(cycles+1)%6
    if not stable or cycles%3==0 or kit.host.quality>=3:surface.render_target_update_mode=SubViewport.UPDATE_ONCE
    else:surface.render_target_update_mode=SubViewport.UPDATE_DISABLED
    prev_light=mode
    last_view=v

func update(altitude:float):
    var far_shadow=clampf(270.+maxf(0.,altitude-5.)*2.25,270.,1675.)
    far_shadow=roundf(far_shadow/22.)*22.
    if indoor:far_shadow=96.
    if abs(depth_last-far_shadow)>1.:
        depth_last=far_shadow
        sun.directional_shadow_max_distance=far_shadow
    if not indoor:
        var air=smoothstep(35.,1045.,altitude)
        var fog=(.00039+night*.000122+rain*.00116)*(1.-.79*air)
        if absf(environment.fog_density-fog)>.0000016:
            environment.fog_density=fog
            mirror_env.fog_density=fog
            environment.volumetric_fog_density=(.000343+.000403*night+.00151*rain)*(1.-.86*air)
    refresh_pool()
    mirror_pose()


# Short optics on the timber platform; long asymmetric wall washers on the
# two library wings. The beam aims come from the fixtures in the Blender scene.
func beam(tag:String,where:Vector3,direction:Vector3,tint:Color,energy:float,throw_m:float,angle:float,decay:float):
    var l=SpotLight3D.new()
    l.name="Accent_%02d"%washes.size()
    l.visible=false
    l.spot_range=throw_m
    l.spot_angle=angle
    l.spot_attenuation=decay
    l.spot_angle_attenuation=1.72
    l.light_color=tint
    l.light_size=.159
    l.light_specular=.2
    l.light_volumetric_fog_energy=.102
    l.light_cull_mask=1|2|4|8|32|128|SHELLS
    add_child(l)
    l.look_at_from_position(where,where+direction,Vector3.UP)
    washes.append([l,energy,tag])

func load_lights():
    var items=kit.json_file("lights.json").geometry
    for info in items:
        var p=info.p
        var c=info.color
        var d=info.direction
        var dir=Vector3(d[0],d[2],-d[1]).normalized() if d!=null else Vector3.ZERO
        var t={"pos":Vector3(p[0],p[2],-p[1]),"watts":info.power,"color":Color(c[0],c[1],c[2]).linear_to_srgb(),"r":info.r,"dir":dir,"name":info.name}
        if t.name=="归来 · 地灯":
            # The physical lamps sit to the sides. Cross-aim them at the centre
            # of the letters to keep the rounded plinth below clipping.
            var n=Vector3(.7071,0.,.7071)
            beam("letters",t.pos+n*.19,dir-n*.277-Vector3.UP*.066,t.color,1.35,5.6,31.,1.18)
            continue
        elif t.name=="得一 · 柱脚泛光":
            beam("pier",t.pos,dir,t.color,32.,22.5,26.,1.31)
            t.watts*=.064
        elif t.name=="得一 · 塔楼洗墙":
            beam("tower",t.pos,dir,t.color,6.75,10.5,37.,1.17)
            t.watts*=.071
        elif t.name=="旗台洗光":
            var n=Vector3(.7071,0.,.7071)
            var right=Vector3(.7071,0.,-.7071)
            var from:Vector3=t.pos+n*1.83
            beam("silk",from,Vector3.UP*13.8-n*3.54-right*1.31,Color("fff2df"),16.,21.8,12.,1.14)
            t.watts*=.67
        elif t.name=="亲水木台 · 水线洗光":
            beam("edge",t.pos,dir,t.color,.93,4.3,64.,1.32)
            continue
        sources.append(t)
    for i in 103:
        var l=OmniLight3D.new()
        l.name="Path_"+str(i)
        l.visible=false
        l.omni_attenuation=1.72
        l.light_specular=.76
        l.light_volumetric_fog_energy=.34
        l.light_cull_mask=1|2|4|8|32|128|SHELLS
        l.shadow_enabled=false
        pool.append(l)
        add_child(l)

func refresh_pool():
    var cp=main_cam.global_position
    var forward:Vector3=-main_cam.global_basis.z
    if cp.distance_squared_to(light_hold)<12. and forward.dot(light_heading)>.705:return
    light_hold=cp
    light_heading=forward
    for item in washes:
        var l:SpotLight3D=item[0]
        var d=cp.distance_to(l.global_position)
        l.visible=not indoor and night>.045 and d<577.
        l.light_energy=item[1]*night*night*(1.-smoothstep(457.,577.,d))
        l.shadow_enabled=l.visible and d<25. and advanced and item[2]=="letters"
        l.shadow_caster_mask=local_shadows|SHELLS
        l.shadow_bias=.035
        l.shadow_normal_bias=.47
    var ranking=[]
    if not indoor and night>.05:
        var front=-main_cam.global_basis.z
        for cell in sources:
            var delta:Vector3=cell.pos-cp
            var distance=delta.length()
            if distance>506.:continue
            var score:float=distance/maxf(.34,1.+.48*front.dot(delta.normalized()))/clampf(pow(cell.watts/130.,.27),.66,1.52)
            if cell.name.begins_with("得一"):score*=.453
            ranking.append([score,cell])
        ranking.sort_custom(func(a,b):return a[0]<b[0])
    for i in pool.size():
        var l:OmniLight3D=pool[i]
        if i>=ranking.size():
            l.visible=false
            continue
        var info:Dictionary=ranking[i][1]
        var w=float(info.watts)
        l.visible=true
        l.global_position=info.pos+info.dir*.19
        l.light_color=info.color
        l.omni_range=clampf(sqrt(w)*.84+1.88,3.1,28.)
        l.light_energy=clampf(w*.047,.34,72.)*night*night
        l.light_size=clampf(info.r*.45,.08,.4)
        l.shadow_caster_mask=local_shadows|SHELLS
        l.shadow_enabled=i<local_quota and cp.distance_squared_to(l.global_position)<503. and advanced
        l.shadow_bias=.065
        l.shadow_normal_bias=1.17

