extends Node3D
const Assets=preload("res://assets.gd")
const Lighting=preload("res://lighting.gd")
const UI=preload("res://ui.gd")
const Rover=preload("res://rover.gd")
const ROOM_NAMES={"Deyi":"得一楼","Arena":"体育馆","Ceremony":"典礼会场","Classroom":"教学楼","QinS":"沁园","QinN1":"沁园","QinN2":"沁园","Qin10":"沁园","Qin13":"沁园"}
const INTRO_X=119.
var kit
var light
var camera:Camera3D
var visor
var pilot
var current_room=null
var viewer_frame:Node3D
var ready_to_walk=false
var busy=false
var places=[]
var arg:Dictionary={}
var quiet=false
var clock:=0.
var centroids:Dictionary={}
var volume=.64
var fullscreen:=false
var quality_names=["流畅","均衡","高画质","电影"]
var quality=2
var bob_names=["关闭","轻微","自然","手持"]
var bob_scales=[.0,.48,.94,1.272]
var bob_id=2
var outside_anchor=Vector3(133.,2.852,129.)
var views=[
    [2,"clear","润泽湖鸟瞰"],[11,"dusk","斜阳 · 得一楼"],[21,"blue","入夜 · 润泽广场"],
    [23,"night","南门灯火"],[31,"day","湖东树下"],[29,"rain","雨中的竞慧路"],
    [62,"day","水上音乐台"],[105,"clear","柳岸小路"],[54,"day","廉园莲桥"],
    [64,"day","旧校名石"],[67,"clear","润园驿站"],[74,"dusk","操场看台"],
    [93,"night","窗边的小黄鸟"],[97,"day","莲池与小猫"],[1,"day","全校鸟瞰"]]
var room_list=[
    ["Deyi","得一楼","图书馆  ·  五层"],["Arena","体育健身中心","篮球场与看台"],["Ceremony","典礼会场","体育馆  ·  礼堂布置"],
    ["Classroom","教学楼","公共教室  ·  56 座"],["QinS","沁园 · 南侧","宿舍  ·  南侧房型"],["QinN1","沁园 · 北侧一","宿舍  ·  三人间"],
    ["QinN2","沁园 · 北侧二","宿舍  ·  四人间"],["Qin10","沁园 10 幢","宿舍  ·  样间"],["Qin13","沁园 13 幢","宿舍  ·  样间"]]
var cameras={}
var weather_index:=2
var entry_weather="day"
var look_delta=Vector2.ZERO
var flash_mode=false
var settings=ConfigFile.new()
var return_state="title"
var metrics_frame=0
var update_interval=0.
var overlay_clock=0.
var forest=null
var raindrops=null
var ambience=null
var room_entered_from_title=false
var prior_pose={}
var source_string=""
var wind_id:int=2
var wind_names=["静水","微风","随天气","阵风"]
var user_fov=62.
var art_camera=false
var closing=false
var title_clock=0.
var was_started=false

func _ready():
    for entry in OS.get_cmdline_user_args():
        var tok=entry.trim_prefix("--").split("=",true,1)
        arg[tok[0]]=tok[1] if tok.size()>1 else true
    quiet=arg.has("qa")
    kit=Assets.new(self)
    var layer=CanvasLayer.new()
    layer.layer=15
    add_child(layer)
    visor=UI.new()
    layer.add_child(visor)
    visor.chosen.connect(command)
    visor.map_selected.connect(visit)
    print("NAU   ",OS.get_name(),"   ",RenderingServer.get_video_adapter_name()," ",kit.root_path)
    if not quiet:
        settings.load("user://preferences.cfg")
        fullscreen=settings.get_value("graphics","fullscreen",false)
        window_mode()
    await progress(.026,"准备材质与贴图")
    if not await kit.surfaces():
        fail(kit.last_error)
        return
    await progress(.201,"准备天空与光照")
    viewer_frame=Node3D.new()
    add_child(viewer_frame)
    camera=Camera3D.new()
    viewer_frame.add_child(camera)
    camera.current=true
    light=Lighting.new()
    add_child(light)
    light.initialize(kit,camera)
    places=kit.json_file("places.json")
    for p in kit.json_file("cameras.json"):cameras[int(p.id)]=p
    var waterside=kit.json_file("waterside.json")
    if waterside is Array:
        for p in waterside:
            cameras[int(p.id)]=p
            views.append([int(p.id),p.light,p.label])
    views.append_array([
        [128,"clear","欢迎校友常回家看看"],[129,"day","叠石花坛 · 合影"],[130,"clear","三旗台 · 双徽校旗"],
        [131,"day","亲水木台 · 白栏"],[132,"clear","南门广场 · 升旗台"],[133,"clear","润泽湖 · 东侧长廊"],
        [128,"dusk","夕阳下的合影台"],[129,"blue","蓝调时刻 · 归来"],[131,"night","灯下的白色栏杆"],
        [130,"dusk","晚风中的校旗"],[132,"night","广场华灯"],[133,"rain","隔湖听雨"],
        [70,"day","沁园餐厅 · 中庭"],[72,"clear","泽园 · 花窗"],[125,"day","位育楼 · 楼梯间"]])
    pilot=Rover.new(kit,camera,places)
    pilot.bind_keys()
    pilot.jump_to(3)
    raindrops=load("res://weather.gd").new()
    add_child(raindrops)
    raindrops.initialize(self)
    visor.initialize(self,kit,light,pilot,places)
    visor.select_current(3)
    load_settings()
    var sections=[["Campus",.29,"校舍、道路与湖岸"],["Horizon",.527,"远山与城市"],["Props",.668,"路灯、座椅与标识"],["Groves",.748,"树木与灌木"],["Understory",.859,"水生植物与草地"],["Actors",.906,"交通与街景"]]
    for item in sections:
        await progress(item[1],item[2])
        if not await kit.read_section(item[0]):
            fail(kit.last_error)
            return
    await progress(.935,"准备近处枝叶")
    forest=load("res://plant_draw.gd").new()
    add_child(forest)
    if not await forest.initialize(self):
        fail(kit.last_error)
        return
    await progress(.958,"准备环境声")
    ambience=load("res://acoustics.gd").new()
    add_child(ambience)
    ambience.initialize(self)
    await progress(.976,"进入浦口校区")
    get_tree().auto_accept_quit=false
    if arg.has("bench"):
        for vp in [get_viewport(),light.surface]:
            RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(),true)
    ready_to_walk=true
    print("READY  ",Time.get_ticks_msec(),"  geometry ",kit.geom_count,"  stored tris ",kit.total_face_count)
    if quiet:
        visor.visible=false
        visor.begin("test")
        await qa()
    else:
        home()
        await get_tree().process_frame
        get_window().focus_exited.connect(unfocus)

func progress(t:float,label:String):
    visor.percentage=t
    visor.on_loading=label
    visor.queue_redraw()
    await get_tree().process_frame

func fail(why:String):
    visor.on_loading=why
    visor.begin("error")
    push_error(why)
    if quiet:get_tree().quit(2)

func unfocus():
    if visor.mode=="play":open_menu("pause")

func _notification(what):
    if what==NOTIFICATION_WM_CLOSE_REQUEST and ready_to_walk:shutdown()

func shutdown():
    if closing:return
    closing=true
    busy=true
    mouse_mode(false)
    save_settings()
    if ambience!=null:
        ambience.silence()
        # Let the audio thread release streaming buffers before the final frame.
        for i in 12:await get_tree().process_frame
        await get_tree().create_timer(.1,true,false,true).timeout
    get_tree().quit()

func mouse_mode(playable:bool):
    if quiet:return
    Input.set_default_cursor_shape(Input.CURSOR_ARROW)
    Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if playable else Input.MOUSE_MODE_VISIBLE
    if playable:look_delta=Vector2.ZERO

func window_mode():
    if quiet:return
    DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)

func home():
    exit_room(false)
    weather_index=UI.WEATHER.find(entry_weather)
    if light.mode!=entry_weather:light.change_weather(entry_weather)
    mouse_mode(false)
    visor.begin("title")
    visor.hide_hud=false
    camera.fov=39.
    title_clock=0.
    art_camera=false
    orbit(0.)

func orbit(delta:float):
    title_clock+=delta
    var a=title_clock*.055
    var pos=Vector3(INTRO_X+5.5*sin(a),3.79+.42*sin(a*.63),106.+4.38*cos(a))
    var target=Vector3(-25.,11.37,30.)
    camera.position=pos
    camera.look_at(target,Vector3.UP)
    camera.fov=42.6
    pilot.height=pos.y

func play(show_help:bool=true):
    visor.begin("play")
    visor.visible=true
    visor.help_time=5.8 if show_help else 1.4
    visor.label_seconds=4.1
    mouse_mode(true)
    if not was_started:visor.fade=1.0
    was_started=true
    pilot.velocity=Vector3.ZERO

func open_menu(menu:String):
    if visor.mode=="play":pilot.velocity=Vector3.ZERO
    if visor.mode in ["play","title","pause"]:return_state=visor.mode
    if menu=="pause" and visor.mode=="play":return_state="play"
    mouse_mode(false)
    visor.begin(menu)
    if menu=="map":
        var p=pilot.at if current_room==null else outside_anchor
        var nearest=nearest_id(p)
        var target=pilot.places[nearest]
        visor.filter_points(UI.PLACES.find(target.group),nearest)
        visor.nav_mag=1.08
        visor.nav_center=Vector2(.5,.5)
        visor.navigate_point(visor.point_idx)
    if menu=="pause":visor.help_time=0.

func back():
    if visor.mode=="play":open_menu("pause")
    elif visor.mode=="pause":play(false)
    elif visor.mode=="title":return
    elif visor.mode=="error":get_tree().quit()
    elif visor.mode=="about" and visor.previous=="settings":visor.begin("settings")
    elif return_state=="play":play(false)
    elif return_state=="title":visor.begin("title")
    else:visor.begin("pause")

func nearest_id(p:Vector3)->int:
    var best=1.e16
    var near_id=3
    for q in places:
        var d=Vector2(q.xyz[0]-p.x,q.xyz[1]+p.z).length_squared()
        if d<best:
            best=d
            near_id=int(q.id)
    return near_id

func jump(id:int):
    if id==0:
        pilot.aerial()
        visor.place_name="浦口校区"
        visor.secondary="自由航拍"
    else:
        pilot.jump_to(id)
        visor.select_current(id)

func visit(id:int):
    if busy:return
    exit_room(false)
    art_camera=false
    pilot.fov=user_fov
    jump(id)
    play()
    visor.fade=.84

func fly_toggle():
    art_camera=false
    pilot.fov=user_fov
    if pilot.mode==Rover.ROAM:
        pilot.takeoff()
        visor.notification_banner("航拍模式   ·   Q 下降，空格上升")
    else:
        pilot.back_to_walk()
        if current_room==null:visor.select_current(nearest_id(pilot.feet))
        visor.notification_banner("步行模式   ·   已回到起飞点")
    play()

func go_aerial():
    exit_room(false)
    pilot.fov=user_fov
    art_camera=false
    jump(0)
    play()
    visor.fade=.56

func viewpoint(i:int):
    exit_room(false)
    var row=views[i]
    var p=cameras[row[0]]
    if light.mode!=row[1]:light.change_weather(row[1])
    if pilot.mode==Rover.ROAM:pilot.takeoff()
    pilot.at=Vector3(p.eye[0],p.eye[2],-p.eye[1])
    pilot.look_angles(Vector3(p.target[0],p.target[2],-p.target[1])-pilot.at)
    pilot.fov=clampf(rad_to_deg(2.*atan(10.125/p.lens)),14.,75.)
    pilot.reset()
    art_camera=true
    visor.place_name=row[2]
    visor.secondary="取景机位  /  "+light.weather_names[light.mode]
    play()
    visor.fade=.67

func weather(step:int=1):
    weather_index=posmod(UI.WEATHER.find(light.mode)+step,UI.WEATHER.size())
    var key=UI.WEATHER[weather_index]
    light.change_weather(key)
    if visor.mode=="title":entry_weather=key
    if visor.mode=="play":
        visor.notification_banner("天光   /   "+light.weather_names[key])
    if current_room!=null:current_room.sync()

func command(action:String):
    if action=="quit":
        shutdown()
        return
    if busy or not ready_to_walk:return
    var token=action.split("/")
    var arg1=token[1] if token.size()>1 else ""
    match token[0]:
        "start":visit(3)
        "play":play(false)
        "fly":
            if visor.mode=="title":go_aerial()
            else:fly_toggle()
        "home":home()
        "close":back()
        "weather":weather()
        "settings","map","inside","album","about":open_menu(action)
        "credits":
            visor.begin("about")
            visor.previous="settings"
        "photos":
            if not quiet:OS.shell_open(picture_path())
        "shot":viewpoint(int(arg1))
        "room":enter_room(arg1)
        "outside":exit_room(true)
        "more","less":adjust(arg1,1 if token[0]=="more" else -1)
        "restore":
            settings=ConfigFile.new()
            load_settings()
            visor.notification_banner("已恢复默认设置")
    if not quiet:save_settings()

func _input(e:InputEvent):
    if not visor or busy:return
    if not ready_to_walk:
        if visor.mode=="error":visor.handle(e)
        return
    if visor.mode!="play" and visor.handle(e):
        get_viewport().set_input_as_handled()
        return
    if e is InputEventKey and e.pressed and not e.echo:
        if e.keycode==KEY_ESCAPE:back()
        elif e.keycode==KEY_F11:adjust("fullscreen",1)
        elif e.keycode==KEY_M:
            if visor.mode=="map":back()
            elif visor.mode in ["title","play","pause"]:open_menu("map")
        elif e.keycode==KEY_I:
            if visor.mode=="inside":back()
            elif visor.mode in ["title","play","pause"]:open_menu("inside")
        elif e.keycode==KEY_J:
            if visor.mode=="album":back()
            elif visor.mode in ["title","play","pause"]:
                visor.album_tab=3
                open_menu("album")
        elif e.keycode==KEY_T:weather()
        elif visor.mode=="play":
            match e.keycode:
                KEY_F6,KEY_F:fly_toggle()
                KEY_B:go_aerial()
                KEY_L:
                    if pilot.mode==Rover.FLY:
                        var dist=pilot.land()
                        if dist<0.:
                            visor.notification_banner("附近没有落地点，按 F6 返回")
                        else:
                            visor.notification_banner("已落地" if dist<1. else "已移至附近可步行处    %d m"%roundi(dist))
                            pilot.fov=user_fov
                            art_camera=false
                            if current_room==null:visor.select_current(nearest_id(pilot.feet))
                KEY_G:
                    adjust("wind",1)
                    visor.notification_banner("水面风力   /   "+wind_names[wind_id])
                KEY_F7:
                    bob_id=0 if bob_id else 2
                    pilot.bob=bob_scales[bob_id]
                    visor.notification_banner("步行晃动   /   "+bob_names[bob_id])
                    save_settings()
                KEY_F8:
                    visor.hide_hud=not visor.hide_hud
                    visor.queue_redraw()
                KEY_P:photograph()
                KEY_H:visor.help_time=6.
                KEY_TAB:
                    if current_room!=null:exit_room(true)
                KEY_R:
                    if current_room==null:visit(nearest_id(pilot.at))
                    else:current_room.reset_player()
                KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6:
                    if current_room!=null:current_room.floor_key(int(e.keycode-KEY_1))
                    else:weather(e.keycode-KEY_1-UI.WEATHER.find(light.mode))
                KEY_MINUS,KEY_KP_SUBTRACT:adjust("exposure",-1)
                KEY_EQUAL,KEY_KP_ADD:adjust("exposure",1)
    elif visor.mode=="play":
        if e is InputEventMouseMotion:
            pilot.mouse(e.relative)
        elif e is InputEventMouseButton and e.pressed:
            if e.button_index in [MOUSE_BUTTON_WHEEL_DOWN,MOUSE_BUTTON_WHEEL_UP]:
                var step=1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else -1
                if pilot.mode==Rover.FLY and not e.shift_pressed:
                    pilot.flying_speed=clampf(pilot.flying_speed*pow(1.32,step),.75,118.)
                else:
                    pilot.fov=clampf(pilot.fov-step*3.,24.,90.)


func quality_set():
    var q=quality
    light.advanced=q>=2
    light.local_shadows=int(arg.get("localmask",1|4|512|1024|(128 if q==3 else 0)))
    light.local_quota=int(arg.get("shadows",[0,0,3,5][q]))
    light.environment.ssao_enabled=q>=1
    light.environment.ssil_enabled=q>=2
    light.environment.volumetric_fog_enabled=q>=2 and current_room==null
    light.environment.ssr_enabled=q>=3
    light.environment.ssr_max_steps=48
    light.environment.ssr_depth_tolerance=.26
    light.mirror_scale=[.327,.452,.614,.893][q]
    kit.mats.water.set_shader_parameter("local_trace",[.76,.86,1.,1.][q])
    light.resize()
    get_viewport().scaling_3d_scale=[.69,.862,1.,1.][q]
    get_viewport().mesh_lod_threshold=[2.53,1.84,1.21,.718][q]
    light.surface.mesh_lod_threshold=[4.18,3.42,2.78,1.67][q]
    get_viewport().use_taa=true
    get_viewport().use_debanding=q>=1
    light.light_hold=Vector3.INF
    light.sun.light_angular_distance=[.0,.18,.37,.47][q]
    light.reflection.cull_mask=1|8|128|512|1024|262144|Lighting.SHELLS
    if q>1:light.reflection.cull_mask|=64
    if q>2:light.reflection.cull_mask|=32
    light.reflection.far=[1600.,2900.,4900.,6500.][q]
    if q==0:light.use_mirror=false
    if q>=1:light.use_mirror=settings.get_value("graphics","mirror",true)

func load_settings():
    quality=clampi(int(arg.get("quality",settings.get_value("graphics","quality",2))),0,3)
    bob_id=clampi(int(settings.get_value("control","bob",2)),0,3)
    volume=clampf(float(settings.get_value("sound","volume",.6)),.0,1.)
    wind_id=clampi(int(settings.get_value("graphics","wind",2)),0,3)
    light.set_wind(wind_id)
    user_fov=clampf(float(settings.get_value("control","fov",61.)),40.,86.)
    pilot.fov=user_fov
    pilot.bob=bob_scales[bob_id]
    light.ev=clampf(float(settings.get_value("graphics","exposure",-.2)),-1.8,1.8)
    pilot.sensitivity=clampf(float(settings.get_value("control","sensitivity",1.)),.3,2.4)
    quality_set()
    light.apply_ev()

func save_settings():
    if quiet or not ready_to_walk:return
    settings.set_value("graphics","quality",quality)
    settings.set_value("graphics","wind",wind_id)
    settings.set_value("graphics","exposure",light.ev)
    settings.set_value("graphics","fullscreen",fullscreen)
    if quality!=0:settings.set_value("graphics","mirror",light.use_mirror)
    settings.set_value("control","sensitivity",pilot.sensitivity)
    settings.set_value("control","bob",bob_id)
    settings.set_value("control","fov",user_fov)
    settings.set_value("sound","volume",volume)
    settings.save("user://preferences.cfg")

func adjust(id:String,step:int):
    match id:
        "weather":weather(step)
        "quality":
            quality=posmod(quality+step,quality_names.size())
            quality_set()
        "mirror":light.use_mirror=not light.use_mirror
        "wind":
            wind_id=posmod(wind_id+step,wind_names.size())
            light.set_wind(wind_id)
        "exposure":
            light.ev=clampf(snappedf(light.ev+step*.1,.1),-1.8,1.8)
            light.apply_ev()
            if visor.mode=="play":visor.notification_banner("曝光   /   %+.1f EV"%light.ev)
        "fov":
            user_fov=clampf(user_fov+step*3,40.,86.)
            pilot.fov=user_fov
            if visor.mode!="title":camera.fov=user_fov
        "bob":
            bob_id=posmod(bob_id+step,bob_names.size())
            pilot.bob=bob_scales[bob_id]
        "sensitivity":pilot.sensitivity=clampf(snappedf(pilot.sensitivity+step*.1,.1),.3,2.4)
        "volume":volume=clampf(snappedf(volume+step*.1,.1),0.,1.)
        "fullscreen":
            fullscreen=not fullscreen
            window_mode()
    save_settings()

func picture_path()->String:
    var folder=ProjectSettings.globalize_path("user://Photos")
    DirAccess.make_dir_recursive_absolute(folder)
    return folder

func photograph():
    if flash_mode:return
    flash_mode=true
    visor.visible=false
    await RenderingServer.frame_post_draw
    var pic=get_viewport().get_texture().get_image()
    var t=Time.get_datetime_string_from_system(false,true).replace(" ","_").replace(":","-")
    var name="NAU_"+t+"_%03d.png"%(Time.get_ticks_msec()%1000)
    var file=picture_path().path_join(name)
    var err=pic.save_png(file)
    visor.visible=true
    flash_mode=false
    print("Photo  ",file,"  ",err)
    if not visor.hide_hud:visor.notification_banner("照片已保存   ·   "+name if err==OK else "保存失败，请检查磁盘空间")

func enter_room(key:String):
    if not ROOM_NAMES.has(key):return
    var model=load("res://room.gd")
    if model==null:return
    busy=true
    if current_room!=null:exit_room(false)
    var p=pilot
    outside_anchor=p.at
    prior_pose={"anchor":p.anchor.duplicate(),"feet":p.feet,"mode":p.mode,"at":p.at,"yaw":p.yaw,"pitch":p.pitch,"fov":p.fov,"id":p.current_id}
    visor.begin("loading")
    visor.visible=not quiet
    await progress(.44,"进入"+ROOM_NAMES[key])
    current_room=model.new()
    add_child(current_room)
    if not await current_room.initialize(self,key):
        busy=false
        exit_room(false)
        fail(kit.last_error)
        return
    busy=false
    play()
    visor.fade=.92

func exit_room(resume:bool):
    if current_room==null:return
    current_room.tear_down()
    current_room.queue_free()
    current_room=null
    for prop in ["anchor","feet","mode","at","yaw","pitch","fov"]:pilot.set(prop,prior_pose[prop])
    pilot.current_id=prior_pose.id
    pilot.room=null
    pilot.reset()
    quality_set()
    visor.select_current(nearest_id(pilot.at))
    visor.prompt=""
    if resume:
        play()
        visor.fade=.75

func _process(delta:float):
    if not ready_to_walk or busy:return
    clock+=delta
    if visor.mode=="title":orbit(delta)
    elif visor.mode=="play":
        if not quiet or arg.has("keys"):
            pilot.update_input(delta)
        update_interval-=delta
        if update_interval<=0.:
            update_interval=.43
            if current_room==null and not art_camera:
                var near_id=nearest_id(pilot.at)
                if near_id!=pilot.current_id and pilot.height<65.:
                    var item=pilot.places[near_id]
                    var d=Vector2(pilot.at.x-item.xyz[0],pilot.at.z+item.xyz[1]).length()
                    if d<24.:
                        pilot.current_id=near_id
                        visor.select_current(near_id)
            if current_room!=null:current_room.refresh()
    if visor.mode not in ["loading","error"]:
        if not arg.has("cards"):forest.refresh(camera.global_position,quality)
        raindrops.tick(minf(.114,delta))
        light.update(pilot.height)
    if ambience!=null:ambience.tick(minf(delta,.131))
    visor.pulse(delta)

func perf(vp:Viewport)->Array:
    var id=vp.get_viewport_rid()
    var vis=RenderingServer.viewport_get_render_info(id,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
    var shadow=RenderingServer.viewport_get_render_info(id,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
    var cpu=RenderingServer.viewport_get_measured_render_time_cpu(id)
    var gpu=RenderingServer.viewport_get_measured_render_time_gpu(id)
    return [vis,shadow,cpu,gpu]
func stats():
    if arg.has("bench"):print("  forest ",forest.count_fine," + ",forest.count_middle," = ",forest.cost," tris  ",forest.elapsed," us")
    print("  t=",Time.get_ticks_msec(),"   FPS ",Engine.get_frames_per_second(),"  calls ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),"  prim ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),"  VRAM ",int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.)," MiB  ",light.active_key," at ",light.active_height,"  ",light.visible_lakes," bodies in view")

func qa():
    var dir=arg.qa
    DirAccess.make_dir_recursive_absolute(dir)
    var recording
    if arg.has("mix"):
        recording=AudioEffectRecord.new()
        AudioServer.add_bus_effect(0,recording)
        recording.set_recording_active(true)
    if arg.has("off"):
        for field in arg.off.split(","):
            match field:
                "reflection":light.use_mirror=false
                "shadows":light.sun.visible=false
                "post":
                    light.environment.volumetric_fog_enabled=false
                    light.environment.ssao_enabled=false
                    light.environment.ssil_enabled=false
                    light.environment.glow_enabled=false
                _:
                    if kit.sectors.has(field):kit.sectors[field].visible=false
    var samples=arg.get("views","3-day,3-dusk,3-night,0-day")
    for frame in samples.split(","):
        visor.visible=false
        visor.begin("test")
        var tok=frame.split("-")
        var action=tok[0]
        if tok.size()>1 and tok[1]!=light.mode and light.skies.has(tok[1]):
            light.change_weather(tok[1])
        if action.is_valid_int():
            if current_room!=null:exit_room(false)
            jump(int(action))
        elif action.begins_with("pool"):
            var index=int(action.trim_prefix("pool"))
            viewpoint(15+index)
            visor.visible=false
            if tok.size()>1 and tok[1]!=light.mode and light.skies.has(tok[1]):
                light.change_weather(tok[1])
        elif action=="postcard":
            visor.visible=true
            visor.begin("play")
            var key=InputEventKey.new()
            key.pressed=true
            key.keycode=KEY_J
            _input(key)
            if visor.mode!="album" or visor.album_tab!=3 or views.size()!=60:
                push_error("J did not open the reunion camera sheet")
            else:print("Reunion shortcut OK  ",views.size()," shots")
        elif action.begins_with("album") and action.length()>5:
            open_menu("album")
            visor.album_tab=clampi(int(action.trim_prefix("album")),0,ceili(views.size()/15.)-1)
            visor.visible=true
        elif action.begins_with("reverse"):
            var ix=int(action.trim_prefix("reverse"))
            viewpoint(ix)
            var p=cameras[views[ix][0]]
            var centre=Vector3(p.target[0],p.target[2],-p.target[1])
            pilot.at=centre*2.-pilot.at
            pilot.look_angles(centre-pilot.at)
            pilot.reset()
            visor.visible=false
        elif action.begins_with("frame"):
            var key=int(action.trim_prefix("frame"))
            views.append([key,light.mode,"构图检查"])
            viewpoint(views.size()-1)
            views.pop_back()
            visor.visible=false
        elif action.begins_with("shot"):
            viewpoint(int(action.trim_prefix("shot")))
            visor.visible=false
        elif action.split("_")[0] in ROOM_NAMES:
            var rn=action.split("_")
            await enter_room(rn[0])
            if rn.size()>1:current_room.floor_key(int(rn[1])-1)
            visor.visible=arg.has("hud")
        elif action in ["title","cover"]:
            entry_weather=light.mode
            home()
            visor.visible=action=="title"
        elif action.begins_with("walk"):
            visit(int(action.trim_prefix("walk")))
            visor.fade=.0
        elif action in ["map","settings","pause","album","inside","about"]:
            open_menu(action)
            visor.visible=true
        elif action=="fly":
            go_aerial()
            visor.fade=.0
        elif action.begins_with("wind"):
            wind_id=clampi(int(action.substr(4)),0,3)
            light.set_wind(wind_id)
        elif action.begins_with("move"):
            visor.begin("play")
            for j in 80:
                pilot.tick(.016,Vector3(0.,0.,1.),false,false)
                await RenderingServer.frame_post_draw
        kit.mats.water.set_shader_parameter("debug_pass",int(tok[2]) if tok.size()>2 else 0)
        if arg.has("fov"):camera.fov=float(arg.fov)
        var start=Time.get_ticks_msec()
        var rec=[]
        var prev=Time.get_ticks_usec()
        var frames=int(arg.get("frames",26))
        for j in frames:
            await RenderingServer.frame_post_draw
            if arg.has("bench"):
                var now=Time.get_ticks_usec()
                if j>mini(frames/2,16):rec.append([float(now-prev)/1000.]+perf(get_viewport())+perf(light.surface))
                prev=now
        if arg.has("bench") and not rec.is_empty():
            var f=FileAccess.open(dir.path_join(frame.validate_filename()+".json"),FileAccess.WRITE)
            f.store_string(JSON.stringify(rec))
            f.close()
        stats()
        var pic=get_viewport().get_texture().get_image()
        var err=pic.save_png(dir.path_join(frame.validate_filename()+".png"))
        print("QA ",frame,"  result ",err,"   dt ",Time.get_ticks_msec()-start," ms")
        if arg.has("mirror") and light.active_key!="":
            var ref=light.surface.get_texture().get_image()
            ref.convert(Image.FORMAT_RGB8)
            ref.linear_to_srgb()
            ref.save_png(dir.path_join(frame.validate_filename()+"_refl.png"))
    print("Audio active ",ambience.active,"  foot events ",ambience.counter,"  shore distance ",ambience.closet)
    if recording!=null:
        recording.set_recording_active(false)
        var wav=recording.get_recording()
        if wav!=null:wav.save_to_wav(dir.path_join("mix.wav"))
    print("DONE")
    shutdown()

