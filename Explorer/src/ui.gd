extends Control
## Layout is authored at 1440 x 810 and letterbox-independent. All interactive
## controls (including the north-up campus map) share the same focus system.
signal chosen(action:String)
signal map_selected(id:int)
signal focus_changed
const INK=Color("162e2c")
const MILK=Color("fbf7ec")
const PALE=Color("e2eadf")
const MUTE=Color("b8c9c6")
const GOLD=Color("eec887")
const TEAL=Color("0c2927")
const RUST=Color("a4482d")
const PAPER=Color("f2efe4")
const NIGHT=Color("081817")
const PLACES=["湖畔与校门","教学与行政","山林与人文","书院与餐厅","运动场馆"]
const WEATHER=["day","clear","dusk","blue","night","rain"]
const TOPICS=["湖畔","教学","人文","生活","运动"]
const DIM=Vector2(1440,810)
const CONTROLS=[
    ["W A S D","移动"],["鼠标右键","拉近视野"],["Shift / Alt","加速 / 慢行"],
    ["Ctrl / C","俯身"],["F6","步行与航拍切换"],["空格 / Q","航拍升降"],
    ["滚轮","调节飞行速度"],["B / L","全校俯瞰 / 就近降落"],["M / I","地图 / 室内"],
    ["T / F7","切换天光 / 步行晃动"],["F8 / P","隐藏界面 / 拍照"],["F11 / Esc","全屏 / 菜单"]]
var main
var kit
var light
var pilot
var plain:Font
var heavy:Font
var serif:Font
var latin:Font
var number:Font
var eastern:Font
var scale_factor:=1.
var shift:=Vector2.ZERO
var screen:=DIM
var mode="loading"
var previous="title"
var hits:Array=[]
var focus_id:String=""
var mouse_on:=true
var cursor=Vector2(-20,-20)
var intro_clock:=0.
var global_clock:=0.
var title_blend:=0.
var help_time:=0.
var fade:=0.
var hide_hud:=false
var place_name:="润泽广场"
var secondary:=""
var group:=0
var point_idx:=0
var points=[]
var filtered=[]
var slider_index=-1
var nav_texture:Texture2D
var nav_rect=Rect2(73,113,866,624)
var nav_center=Vector2(.5,.5)
var nav_mag=1.08
var pan=false
var initial_drag=Vector2()
var dragged=false
var highlight_id:int=3
var tip=""
var tip_age=0.
var prompt=""
var on_loading="加载地形"
var percentage=0.
var pressed=""
var focus_spot=0
var label_seconds=0.
var current_bottom=""
var map_memo=""
var menu_toast=""
var last_move:=0.0
var shortcut_hint=0.0
var styles:Dictionary={}
var btnalpha=0.
var compass_opacity=.91
var extra=""

func _ready():
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    plain=make_font(["Microsoft YaHei UI","Microsoft YaHei","Noto Sans CJK SC","SimHei"],410)
    heavy=make_font(["Microsoft YaHei UI","Microsoft YaHei","Noto Sans CJK SC"],650)
    serif=make_font(["Noto Serif SC","Source Han Serif SC","STZhongsong","SimSun"],600)
    eastern=make_font(["Noto Serif SC","STZhongsong","SimSun"],400)
    latin=make_font(["Segoe UI","Arial"],530)
    number=make_font(["Bahnschrift","Segoe UI","Arial"],440)
    recompute()
    get_viewport().size_changed.connect(recompute)

func make_font(names:Array,weight:int=400)->Font:
    var f=SystemFont.new()
    f.font_names=PackedStringArray(names)
    f.font_weight=weight
    f.allow_system_fallback=true
    return f

func recompute():
    screen=get_viewport().get_visible_rect().size
    scale_factor=maxf(.2,minf(screen.x/DIM.x,screen.y/DIM.y))
    shift=(screen-DIM*scale_factor)*.5
    cursor=local_pos(get_viewport().get_mouse_position())
    queue_redraw()

func local_pos(p:Vector2)->Vector2:
    return (p-shift)/scale_factor

func initialize(owner_node,loader,lighting,character,landmarks):
    main=owner_node
    kit=loader
    light=lighting
    pilot=character
    points=landmarks
    nav_texture=kit.img("CampusMap.png")
    filter_points(0)

func filter_points(index:int,target:int=-1):
    group=posmod(index,PLACES.size())
    filtered=points.filter(func(p):return p.group==PLACES[group])
    point_idx=0
    for i in filtered.size():
        if int(filtered[i].id)==target:point_idx=i
    highlight_id=int(filtered[point_idx].id)

func select_current(id:int):
    if not pilot.places.has(id):return
    var p=pilot.places[id]
    filter_points(PLACES.find(p.group),id)
    place_name=p.name
    secondary=p.group
    label_seconds=4.6

func begin(state:String):
    if mode!=state:
        if mode=="title" or mode=="pause" or mode=="play":previous=mode
        mode=state
        focus_id=""
        pressed=""
        intro_clock=0.
        pan=false
        hits.clear()
        focus_spot=0
    if state=="play":
        focus_id=""
        cursor=Vector2(-500,-500)
    else:cursor=local_pos(get_viewport().get_mouse_position())
    queue_redraw()

func notification_banner(s:String,life:float=2.7):
    tip=s
    tip_age=life
    queue_redraw()

func pulse(delta:float):
    global_clock+=delta
    intro_clock+=delta
    tip_age=maxf(.0,tip_age-delta)
    label_seconds=maxf(.0,label_seconds-delta)
    help_time=maxf(.0,help_time-delta)
    fade=maxf(.0,fade-delta*2.01)
    if mode!="play" or not hide_hud or fade>0. or tip_age>0.:queue_redraw()

func rect(r:Rect2,c:Color,rounding:int=0,edge:Color=Color.TRANSPARENT):
    if rounding<=0 and edge.a<=.0:
        draw_rect(r,c)
        return
    var key=c.to_html()+"/"+str(rounding)+"/"+edge.to_html()
    if not styles.has(key):
        var s=StyleBoxFlat.new()
        s.bg_color=c
        s.set_corner_radius_all(rounding)
        if edge.a>.0:
            s.set_border_width_all(1)
            s.border_color=edge
        styles[key]=s
    draw_style_box(styles[key],r)

func ln(a:Vector2,b:Vector2,c:Color,width:float=1.):
    draw_line(a,b,c,width,true)

func text_at(f:Font,s:String,x:float,y:float,fs:int,c:Color= MILK,alignment:int=HORIZONTAL_ALIGNMENT_LEFT,width:float=-1.):
    draw_string(f,Vector2(x,y),s,alignment,width,fs,c)

func center(f:Font,s:String,x:float,y:float,fs:int,c:Color=MILK):
    var w=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x
    text_at(f,s,x-w*.5,y,fs,c)

func tracked(f:Font,s:String,x:float,y:float,fs:int,spacing:float,c:Color):
    for ch in s:
        text_at(f,ch,x,y,fs,c)
        x+=f.get_string_size(ch,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x+spacing

func grad(r:Rect2,c1:Color,c2:Color,vertical:bool=false):
    var pts=PackedVector2Array([r.position,r.position+Vector2(r.size.x,0.),r.end,r.position+Vector2(0.,r.size.y)])
    var col=PackedColorArray([c1,c1,c2,c2] if vertical else [c1,c2,c2,c1])
    draw_polygon(pts,col)

func arrow(p:Vector2,c:Color,length:float=22.,rev:float=1.):
    var q=p+Vector2(length*rev,0.)
    ln(p,q,c,1.55)
    ln(q+Vector2(-6.*rev,-6.),q,c,1.55)
    ln(q+Vector2(-6.*rev,6.),q,c,1.55)

func reticle(p:Vector2,c:Color,r:float=11.):
    draw_arc(p,r,0.,TAU,64,c,1.2,true)
    draw_circle(p,2.5,c)
    for i in 4:
        var v=Vector2.UP.rotated(i*PI*.5)
        ln(p+v*r*.7,p+v*(r+3.),c,1.1)

func wing(p:Vector2,c:Color):
    var poly=PackedVector2Array([p+Vector2(-13.,-3.),p+Vector2(12.,-11.),p+Vector2(4.,13.),p,p+Vector2(-13.,-3.)])
    draw_polyline(poly,c,1.53,true)
    ln(p,p+Vector2(11.,-10.),c,1.35)

func book(p:Vector2,c:Color):
    for d in [-1,1]:
        var pts=PackedVector2Array([p+Vector2(0.,-8.),p+Vector2(11.*d,-11.),p+Vector2(11.*d,7.),p+Vector2(0.,10.),p+Vector2(0.,-8.)])
        draw_polyline(pts,c,1.45,true)

func seal(x:float,y:float,s:float,c:Color=MILK):
    # Line drawing of the two entrance towers, folded glass atrium and lake.
    for j in [-1,1]:
        var p=Vector2(x,y)
        var a=[Vector2(0,-.19),Vector2(.45,-.19),Vector2(.45,-.68),Vector2(.93,-.68),Vector2(.93,.34)]
        var line=PackedVector2Array()
        for v in a:line.append(p+Vector2(v.x*j,v.y)*s)
        draw_polyline(line,c,s*.073,true)
        ln(p+Vector2(.369*j,-.843)*s,p+Vector2(1.025*j,-.843)*s,c,s*.081)
        for q in [.0,.15,.30,.682]:
            ln(p+Vector2(q*j,-.37 if q>.5 else -.12)*s,p+Vector2(q*j,.29)*s,c,s*.04)
    for j in range(2):
        var wave=PackedVector2Array()
        for i in 33:
            var u=float(i)/32.
            wave.append(Vector2(x+s*(u*2.-1.)*(1.09-.17*j),y+s*(.521+.19*j+.063*sin(11.*u))))
        draw_polyline(wave,c,s*.047,true)

func hit(key:String,r:Rect2,focusable:bool=true)->bool:
    hits.append({"key":key,"r":r,"tab":focusable})
    return focus_id==key

func link(k:String,s:String,x:float,y:float,size_px:int=16,c:Color=PALE):
    var w=plain.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,size_px).x
    var hot=hit(k,Rect2(x-8,y-27,w+16,44))
    text_at(plain,s,x,y,size_px,GOLD if hot else c)
    if hot:ln(Vector2(x,y+9.),Vector2(x+w,y+9.),GOLD,1.4)

func key_box(s:String,x:float,y:float,w:float=26.,c:Color=MILK):
    rect(Rect2(x,y,w,24),Color(c,.047),3,Color(c,.58))
    center(latin,s,x+w*.5,y+17,14,c)

func primary(k:String,s:String,x:float,y:float,width:float,bright:bool=false):
    var r=Rect2(x,y,width,58.)
    var hot=hit(k,r)
    var fill=(GOLD if hot else MILK) if bright else (Color(MILK,.18) if hot else Color(MILK,.035))
    rect(r,fill,4,Color.TRANSPARENT if bright else Color(MILK,.47))
    var c=INK if bright else MILK
    if k in ["start","play","return","apply"]:reticle(Vector2(x+32,y+29),c,9.)
    elif k=="fly":wing(Vector2(x+33,y+29),c)
    elif k=="map":book(Vector2(x+33,y+29),c)
    text_at(heavy,s,x+59,y+36,19,c)
    arrow(Vector2(x+width-51.+(4. if hot else .0),y+29),c,24.)

func draw_full(c:Color):
    draw_rect(Rect2(-shift/scale_factor-Vector2.ONE,screen/scale_factor+Vector2(2,2)),c)

func _draw():
    hits.clear()
    draw_set_transform(shift,0.,Vector2.ONE*scale_factor)
    match mode:
        "loading","error":load_screen()
        "title":home(false)
        "pause":home(true)
        "map":map_page()
        "settings":preferences()
        "play":overlay()
        "about":about()
        "inside":interiors()
        "album":album()
    if fade>0. and mode=="play":draw_full(Color(NIGHT,fade*.68))
    if tip_age>.0 and not(hide_hud and mode=="play"):
        var w=plain.get_string_size(tip,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x+52.
        var x=720.-w*.5
        rect(Rect2(x,29,w,42),Color(TEAL,.91),5)
        center(plain,tip,720,56,16,MILK)
    if styles.size()>220:styles.clear()

func load_screen():
    draw_full(NIGHT)
    seal(720,335,31,GOLD)
    center(serif,"南 审 漫 游",720,443,43)
    center(plain,on_loading,720,515,16,MUTE)
    ln(Vector2(525,557),Vector2(915,557),Color(MILK,.16),1.4)
    ln(Vector2(525,557),Vector2(525+390*percentage,557),GOLD,1.8)
    if mode=="error":
        link("quit","退出",697,617,18)
    else:
        center(number,str(int(percentage*100.))+" %",720,590,14,GOLD)
    center(latin,"NANJING AUDIT UNIVERSITY    /    PUKOU CAMPUS",720,756,12,Color(PALE,.59))

func weather_control():
    var x=1171.
    var y=708.
    var hot=hit("weather",Rect2(x-13,y-22,176,76))
    var col=GOLD if hot else MILK
    var at=WEATHER.find(light.mode)
    var lamp=Vector2(x+16,y+7)
    draw_arc(lamp,7.,0.,TAU,38,col,1.45,true)
    for i in 8:
        var v=Vector2.RIGHT.rotated(i*PI*.25)
        ln(lamp+v*10,lamp+v*13.4,col,1.22)
    text_at(plain,light.weather_names[light.mode],x+49,y+14,17,col)
    arrow(Vector2(x+133,y+8),col,18.)
    for i in WEATHER.size():
        ln(Vector2(x+i*26,y+37),Vector2(x+21+i*26,y+37),GOLD if i==at else Color(MILK,.48),2.45 if i==at else 1.32)

func home(paused:bool):
    var extra_x=shift.x/scale_factor
    var extra_y=shift.y/scale_factor
    if paused:draw_full(Color(NIGHT,.335))
    grad(Rect2(-extra_x,-extra_y,extra_x+920,810+extra_y*2.),Color("081815ec"),Color("08181500"))
    grad(Rect2(-extra_x,565,1440+extra_x*2.,245+extra_y),Color("06180f00"),Color("031713ba"),true)
    var x=98.
    seal(x+23,76,20.5,GOLD)
    text_at(heavy,"南京审计大学",x+72,73,18)
    tracked(latin,"NANJING AUDIT UNIVERSITY",x+73,94,10,1.34,Color(PALE,.82))
    if not paused:
        tracked(latin,"PUKOU   /   NANJING",x+2,218,14,3.01,GOLD)
        tracked(serif,"南审漫游",x-5,325,86,5.1,MILK)
        text_at(eastern,"浦口校区",x+2,379,25,PALE)
        ln(Vector2(x+127,372),Vector2(x+184,372),Color(GOLD,.9),1.15)
        text_at(plain,"秋日 · 润泽湖",x+209,379,19,PALE)
    else:
        tracked(latin,"PUKOU   /   PAUSED",x+2,213,14,2.71,GOLD)
        text_at(serif,"暂停漫游",x-3,303,66)
        text_at(plain,place_name+"    /    "+("步行" if pilot.mode==0 else "航拍"),x+2,361,21,PALE)
    var top=446.
    primary("play" if paused else "start","继续漫游" if paused else "步行探索",x,top,283,true)
    primary("fly","切换至步行" if paused and pilot.mode==1 else "自由航拍",x,top+73.,283)
    link("map","校园地图",x,639,18)
    link("inside","室内参观",x+122.,639,18)
    link("album","取景机位",x+244.,639,18)
    link("settings","画质与操作",x,736,16)
    link("home" if paused else "about","回到首页" if paused else "关于",x+134.,736,16)
    link("quit","退出",x+(248. if paused else 215.),736,16)
    weather_control()


func draw_header(title:String,en:String):
    draw_full(Color("091b19ed"))
    var hot=hit("close",Rect2(64,31,99,52))
    var c=GOLD if hot else MILK
    arrow(Vector2(102,59),c,24.,-1.)
    text_at(plain,"返回",116,65,16,c)
    ln(Vector2(182,43),Vector2(182,77),Color(MILK,.32))
    text_at(serif,title,211,71,32)
    tracked(latin,en,1325-en.length()*8.52,65,12,1.78,Color(GOLD,.9))

func world_to_map(p:Vector3)->Vector2:
    return Vector2((p.x+776.)/1776.,(p.z+1016.)/1776.)

func map_to_screen(p:Vector2)->Vector2:
    return nav_rect.get_center()+(p-nav_center)*nav_mag*nav_rect.size.x

func marker_dir(pos:Vector2,yaw:float):
    var arrow_dir=Vector2.UP.rotated(-yaw)
    var left=arrow_dir.rotated(PI*.5)
    draw_circle(pos,13.,MILK)
    draw_circle(pos,10.,Color("0b4544"))
    var pt=PackedVector2Array([pos+arrow_dir*27.,pos+left*7.5,pos+arrow_dir*3.,pos-left*7.5])
    draw_colored_polygon(pt,Color("044e55"))
    draw_circle(pos,3.85,MILK)

func clamp_map():
    var half=nav_rect.size*.5/(nav_mag*nav_rect.size.x)
    nav_center=nav_center.clamp(half,Vector2.ONE-half)

func zoom_map(factor:float,mpos:Vector2):
    var off=(mpos-nav_rect.get_center())/(nav_rect.size.x*nav_mag)
    var zoom=clampf(nav_mag*factor,1.,6.)
    nav_center+=off*(1.-nav_mag/zoom)
    nav_mag=zoom
    clamp_map()
    queue_redraw()

func map_page():
    draw_header("校园地图","CAMPUS MAP")
    nav_rect=Rect2(76,111,768,620)
    var r=nav_rect
    var src_size=r.size*2048./nav_mag/r.size.x
    var src=Rect2(nav_center*2048.-src_size*.5,src_size)
    draw_texture_rect_region(nav_texture,r,src)
    var panel=Rect2(844,111,520,620)
    rect(panel,PAPER)
    var pos=pilot.at
    var hero=pilot.room==null
    if not hero:pos=main.outside_anchor
    var current=map_to_screen(world_to_map(pos))
    for i in points.size():
        var place=points[i]
        var p=map_to_screen(world_to_map(Vector3(place.xyz[0],0.,-place.xyz[1])))
        if not r.grow(-12.).has_point(p):continue
        var sel=int(place.id)==highlight_id
        var same=place.group==PLACES[group]
        if not same:draw_circle(p,4.0,Color(TEAL,.53))
        else:draw_circle(p,6.8,MILK);draw_circle(p,4.55,RUST)
        if not sel:hit("marker/"+str(int(place.id)),Rect2(p-Vector2(8.,8.),Vector2(16,16)),false)
    if r.grow(-25.).has_point(current):marker_dir(current,pilot.yaw)
    var active=filtered[point_idx]
    var pp=map_to_screen(world_to_map(Vector3(active.xyz[0],0.,-active.xyz[1])))
    if r.grow(-6.).has_point(pp):
        draw_circle(pp,13.,RUST)
        draw_circle(pp,8.,MILK)
        draw_circle(pp,4.3,RUST)
        draw_arc(pp,17.,0.,TAU,64,Color(RUST,.52),1.4,true)
        var name_width=heavy.get_string_size(active.name,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x+29.
        var lbl=Vector2(clampf(pp.x-name_width*.5,r.position.x+4,r.end.x-name_width-4.),pp.y-55 if pp.y>r.position.y+62 else pp.y+19)
        rect(Rect2(lbl,Vector2(name_width,34.)),TEAL,3)
        center(heavy,active.name,lbl.x+name_width*.5,lbl.y+23,16)
    var north=Vector2(r.position.x+39.,r.position.y+42.)
    draw_circle(north,25.,Color(PAPER,.94))
    center(number,"N",north.x,north.y-4.,14,INK)
    draw_colored_polygon(PackedVector2Array([north+Vector2(0.,-1.),north+Vector2(6.,15.),north+Vector2(0.,11.),north-Vector2(6.,-15.)]),INK)
    for i in 3:
        var box=Rect2(95,586+40*i,39,39)
        var hot=hit(["zoom+","zoom-","recenter"][i],box)
        rect(box,GOLD if hot else MILK,2)
        if i==2:reticle(box.get_center(),INK,8.)
        else:center(plain,"+" if i==0 else "−",box.get_center().x,box.position.y+27.,23,INK)
    var scalew=100.*nav_mag*nav_rect.size.x/1776.
    var factor=1. if scalew<126. else .5
    var a=Vector2(808,698)
    ln(a-Vector2(scalew*factor,0.),a,INK,2.8)
    center(number,"100 m" if factor>.75 else "50 m",a.x-scalew*factor*.5,a.y-9,14,INK)
    var x=884
    text_at(heavy,"地点",x,161,26,INK)
    text_at(latin,"45",957,160,19,RUST)
    text_at(plain,"滚轮缩放   /   拖动地图",1176,157,14,Color("557067"))
    for i in 5:
        var xx=x+90.*i
        var hot=hit("category/"+str(i),Rect2(xx-4,177,75,43))
        var c=RUST if group==i or hot else Color("52665c")
        text_at(heavy if group==i else plain,TOPICS[i],xx+8,205,17,c)
        if i==group:ln(Vector2(xx,219),Vector2(xx+50,219),RUST,2.55)
    ln(Vector2(x,222),Vector2(x+439,222),Color(INK,.17))
    for i in filtered.size():
        var item=filtered[i]
        var active_row=point_idx==i
        var y=231+35.0*i
        var hot=hit("point/"+str(i),Rect2(x-5,y,444,34.))
        if active_row or hot:rect(Rect2(x-5,y,444,34),Color("dce3d4") if active_row else Color("e8e7d9"),2)
        var c=RUST if active_row else INK
        text_at(number,"%02d"%[i+1],x+7,y+23,14,Color(c,.75))
        text_at(heavy if active_row else plain,item.name,x+48,y+24,16,c)
        var dist=Vector2(pos.x-item.xyz[0],pos.z+item.xyz[1]).length()
        var s=("%d m"%roundi(dist)) if dist<1000. else ("%.2f km"%(dist*.001))
        text_at(number,s,x+312,y+22,14,Color(c,.76),HORIZONTAL_ALIGNMENT_RIGHT,106)
    var go_rect=Rect2(x-5,647,444,54)
    var hgo=hit("goto",go_rect)
    rect(go_rect,RUST if hgo else INK,3)
    text_at(heavy,"前往"+active.name,x+21,681,18,MILK)
    arrow(Vector2(x+383,674),MILK,26)
    text_at(plain,"方向键选择分区和地点    ·    回车前往    ·    M 关闭",76,768,14,Color(PALE,.81))
    text_at(latin,"© OpenStreetMap contributors",1118,768,14,Color(PALE,.81))

func compact_button(key:String,caption:String,area:Rect2,selected:bool=false):
    var hot=hit(key,area)
    var c=GOLD if hot else MILK if selected else Color(TEAL,.19)
    rect(area,c,4,Color.TRANSPARENT if selected or hot else Color(MILK,.24))
    center(plain,caption,area.get_center().x,area.get_center().y+6.,16,INK if selected or hot else MILK)

func preferences():
    draw_header("画质与操作","PREFERENCES")
    text_at(heavy,"光照与镜头",86,156,23)
    text_at(heavy,"键盘和鼠标",859,156,23)
    ln(Vector2(790,133),Vector2(790,741),Color(MILK,.147))
    var list=[
        ["天光",light.weather_names[light.mode],"weather"],
        ["画质",main.quality_names[main.quality],"quality"],
        ["湖面实时倒影","开启" if light.use_mirror else "关闭","mirror"],
        ["水面风力",main.wind_names[main.wind_id],"wind"],
        ["画面曝光","%+.1f EV"%light.ev,"exposure"],
        ["镜头视野",str(int(pilot.fov))+"°","fov"],
        ["步行晃动",main.bob_names[main.bob_id],"bob"],
        ["鼠标灵敏度","%.1f ×"%pilot.sensitivity,"sensitivity"],
        ["环境音量",str(roundi(main.volume*100))+" %","volume"],
        ["显示模式","全屏" if main.fullscreen else "窗口","fullscreen"]]
    for i in list.size():
        var y=173+i*51.8
        var row=list[i]
        text_at(plain,row[0],87,y+32,17,PALE)
        var hot=hit("less/"+row[2],Rect2(374,y,56,47))
        arrow(Vector2(417,y+25),GOLD if hot else PALE,22.,-1.)
        var on=hit("more/"+row[2],Rect2(441,y,252,47))
        center(heavy,str(row[1]),544,y+32,17,GOLD if on else MILK)
        arrow(Vector2(648,y+25),GOLD if on else PALE,22.)
        ln(Vector2(86,y+50),Vector2(697,y+50),Color(MILK,.127))
    link("restore","恢复默认设置",87,726,16,GOLD)
    link("credits","数据来源与许可",538,726,16,MUTE)
    for j in CONTROLS.size():
        var y=207.+j*41.5
        text_at(heavy,CONTROLS[j][0],861,y+10.,16,GOLD)
        text_at(plain,CONTROLS[j][1],1066,y+10.,16)
    text_at(plain,"J 选机位，G 调风力。F6 返回起飞点，L 就近降落。",860,742,14,MUTE)

func overlay():
    if hide_hud:return
    var free=pilot.mode==pilot.FLY
    var pos=pilot.at
    var show=help_time>.01
    var lower=label_seconds>.01 or show
    var x=51.
    if lower:
        grad(Rect2(-shift.x/scale_factor,633,732.+shift.x/scale_factor,180.+shift.y/scale_factor),Color("061a19b4"),Color("061a1900"))
        var ty=690.
        tracked(latin,"PUKOU   /   "+("FLIGHT" if free else "WALK"),x,ty,12,1.76,GOLD)
        text_at(serif,place_name,x,ty+48.,32)
        if secondary!="":text_at(plain,secondary,x,ty+79.,14,Color(PALE,.89))
    if free:
        rect(Rect2(1122.,39.,268.,43.),Color(TEAL,.75),4)
        var alt=pilot.height
        text_at(number,("H  %5.1f m     /    %4.1f m·s" % [alt,pilot.flying_speed]),1145.,67.,18,MILK)
    if show:
        var s="WASD 移动    F6 航拍    M 地图    J 取景    Esc 菜单"
        if free:s="空格 / Q 升降    滚轮调速    J 取景    L 落地    F6 返回"
        if pilot.room!=null:s="WASD 移动    F6 自由视角    I 换场景    Tab 返回室外"
        var w=plain.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x+49.
        rect(Rect2(1387.-w,719.,w,47.),Color(TEAL,.74),3)
        center(plain,s,1387.-w*.5,748.,15,MILK)
    if prompt!="":
        var w=plain.get_string_size(prompt,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x+66.
        rect(Rect2(720.-w*.5,632.,w,44),Color(TEAL,.91),3)
        center(plain,prompt,720,660,16,MILK)


func about():
    draw_header("关于南审漫游","PROJECT NOTES")
    seal(114,190,27,GOLD)
    text_at(serif,"南京审计大学  ·  浦口校区",178,204,40)
    var blocks=[
        ["复原依据","综合校方校园地图、航拍与建筑照片、公开平面图和个人实拍建模。场景以米为单位，采用局部坐标。"],
        ["尺度说明","楼高、部分楼位、地形、步道与室内陈设含推定。用于漫游展示，不能用于实地导航、测绘或施工。"],
        ["地形与道路","© OpenStreetMap contributors  ·  ODbL 1.0     /     Copernicus DEM GLO-30  ·  欧盟与 ESA 提供。"],
        ["制作工具","Blender  ·  Godot Engine  ·  Poly Haven 的 CC0 扫描素材与 HDRI。原始来源及许可见随附的 notices 文件夹。"],
        ["本地数据","照片和选项保存在本机。游戏可离线运行。按 P 保存无界面画面，按 F8 隐藏提示。"]]
    for j in blocks.size():
        var y=291.+j*79.
        text_at(heavy,blocks[j][0],87,y,17,GOLD)
        text_at(plain,blocks[j][1],257,y,17,PALE)
        ln(Vector2(85,y+31),Vector2(1338,y+31),Color(PALE,.13))
    text_at(plain,"个人复原作品，非校方发布。",87,722,16,MUTE)
    link("photos","打开照片目录",1187,720,16,GOLD)

func interiors():
    draw_header("室内参观","INTERIORS")
    text_at(plain,"选择场景进入。室内使用单独模型，按 Tab 可回到室外原位置。",82,142,17,MUTE)
    for j in main.room_list.size():
        var row=main.room_list[j]
        var x=82.+(j%3)*431.
        var y=174.+floorf(float(j)/3.)*163.
        var box=Rect2(x,y,409.,144.)
        var hot=hit("room/"+row[0],box)
        var c=INK if hot else MILK
        rect(box,PAPER if hot else Color(MILK,.055),5,Color(MILK,.18))
        text_at(number,"%02d"%[j+1],x+23.,y+32.,16,RUST if hot else GOLD)
        text_at(serif,row[1],x+22.,y+79.,26,c)
        text_at(plain,row[2],x+23.,y+117.,15,Color(c,.74))
        arrow(Vector2(x+352,y+70.),c,24.)
    if pilot.room!=null:link("outside","回到校园",82,727,18,GOLD)
    else:text_at(plain,"宿舍与教室为典型空间复原。",82,729,15,MUTE)

var album_tab:=0
func album():
    draw_header("取景机位","VIEWPOINTS")
    var names=["校园精选","湖岸与池塘","溪涧与水庭","校友归来"]
    var page_count=ceili(main.views.size()/15.)
    album_tab=clampi(album_tab,0,page_count-1)
    for k in page_count:
        var x=82.+k*167.
        var r=Rect2(x,111.,151.,44.)
        var active=album_tab==k
        var hot=hit("albumtab/"+str(k),r)
        if active:rect(r,GOLD,3)
        elif hot:rect(r,Color(MILK,.14),3)
        else:rect(r,Color(MILK,.055),3)
        text_at(heavy,names[k],x,140.,17,INK if active else MILK,HORIZONTAL_ALIGNMENT_CENTER,151.)
    text_at(plain,"按 G 调风力，T 换天光，P 拍照。可从机位继续飞行。",711,141,16,MUTE,HORIZONTAL_ALIGNMENT_RIGHT,642.)
    for j in range(album_tab*15,mini(main.views.size(),album_tab*15+15)):
        var row=main.views[j]
        var x=82.+(j%3)*431.
        var y=180.+floorf(float(j%15)/3.)*108.
        var r=Rect2(x,y,409.,89.)
        var hot=hit("shot/"+str(j),r)
        rect(r,PAPER if hot else Color(MILK,.058),4,Color(MILK,.14))
        var c=INK if hot else MILK
        text_at(number,"%02d"%[j+1],x+20,y+53,16,RUST if hot else GOLD)
        text_at(serif,row[2],x+66,y+54,22,c)
        arrow(Vector2(x+352,y+44.),c,22.)
    link("photos","打开照片目录",82,758,16,GOLD)
    text_at(plain,"←   →    切换分组",1040,758,15,MUTE,HORIZONTAL_ALIGNMENT_RIGHT,200.)
    text_at(number,"%02d  /  %02d"%[album_tab+1,page_count],1253,759,16,GOLD,HORIZONTAL_ALIGNMENT_RIGHT,100.)

func over(p:Vector2)->String:
    for i in range(hits.size()-1,-1,-1):
        if hits[i].r.has_point(p):return hits[i].key
    return ""

func move_selection(step:int):
    var options=[]
    for h in hits:
        if h.tab:options.append(h.key)
    if options.size()==0:return
    var i=options.find(focus_id)
    focus_id=options[posmod((i if i>=0 else -1)+step,options.size())]
    mouse_on=false
    queue_redraw()

func navigate_point(i:int):
    point_idx=posmod(i,filtered.size())
    highlight_id=int(filtered[point_idx].id)
    var p=filtered[point_idx]
    var loc=world_to_map(Vector3(p.xyz[0],0.,-p.xyz[1]))
    var screen_pos=map_to_screen(loc)
    if not nav_rect.grow(-43.).has_point(screen_pos):
        nav_center=loc
        clamp_map()
    queue_redraw()

func activate(action:String):
    if action=="":return
    var v=action.split("/")
    var id=int(v[1]) if v.size()>1 else 0
    match v[0]:
        "albumtab":
            album_tab=id
            focus_id=action
        "marker":
            var d=pilot.places[id]
            filter_points(PLACES.find(d.group),id)
            navigate_point(point_idx)
        "point":navigate_point(id)
        "category":
            filter_points(id)
            navigate_point(0)
        "zoom+":zoom_map(1.31,nav_rect.get_center())
        "zoom-":zoom_map(.76,nav_rect.get_center())
        "recenter":
            nav_mag=1.08
            nav_center=Vector2(.5,.5)
        "goto":map_selected.emit(highlight_id)
        _:chosen.emit(action)
    queue_redraw()

func handle(e:InputEvent)->bool:
    if mode=="play" or mode=="loading":return false
    if e is InputEventMouseMotion:
        mouse_on=true
        cursor=local_pos(e.position)
        if pan and mode=="map":
            nav_center-=e.relative/scale_factor/(nav_rect.size.x*nav_mag)
            clamp_map()
            if cursor.distance_to(initial_drag)>4.:dragged=true
        var new_id=over(cursor)
        if new_id!=focus_id:
            focus_id=new_id
            focus_changed.emit()
        Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if focus_id!="" else Input.CURSOR_ARROW)
        queue_redraw()
        return true
    if e is InputEventMouseButton:
        cursor=local_pos(e.position)
        if e.button_index==MOUSE_BUTTON_LEFT:
            if e.pressed:
                pressed=over(cursor)
                if mode=="map" and nav_rect.has_point(cursor) and not pressed in ["zoom+","zoom-","recenter"]:
                    pan=true
                    initial_drag=cursor
                    dragged=false
                elif mode=="map":pan=false
                if e.double_click and mode=="map" and pressed.begins_with("point/"):
                    activate(pressed)
                    activate("goto")
                    pressed=""
            else:
                var key=over(cursor)
                if pressed==key and not (pan and dragged):activate(key)
                pan=false
                pressed=""
            return true
        if e.pressed and mode=="map" and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
            var up=e.button_index==MOUSE_BUTTON_WHEEL_UP
            if nav_rect.has_point(cursor):zoom_map(1.19 if up else 1./1.19,cursor)
            else:navigate_point(point_idx+(-1 if up else 1))
            return true
        if e.pressed and e.button_index==MOUSE_BUTTON_RIGHT:activate("close")
    if e is InputEventKey and e.pressed and not e.echo:
        if mode=="album" and e.keycode in [KEY_LEFT,KEY_RIGHT]:
            activate("albumtab/"+str(posmod(album_tab+(1 if e.keycode==KEY_RIGHT else -1),ceili(main.views.size()/15.))))
            return true
        if mode=="map":
            match e.keycode:
                KEY_LEFT,KEY_RIGHT:
                    filter_points(group+(1 if e.keycode==KEY_RIGHT else -1))
                    navigate_point(0)
                    return true
                KEY_UP,KEY_DOWN:
                    navigate_point(point_idx+(1 if e.keycode==KEY_DOWN else -1))
                    return true
                KEY_ENTER,KEY_KP_ENTER:
                    activate("goto")
                    return true
        match e.keycode:
            KEY_DOWN,KEY_TAB:
                move_selection(-1 if e.shift_pressed else 1)
                return true
            KEY_UP:
                move_selection(-1)
                return true
            KEY_ENTER,KEY_KP_ENTER,KEY_SPACE:
                if focus_id!="":activate(focus_id)
                elif mode=="title":activate("start")
                elif mode=="pause":activate("play")
                return true
    return false

