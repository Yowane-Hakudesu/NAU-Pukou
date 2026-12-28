extends RefCounted
## The walk field is north up. Row increases southward, matching Godot Z.
## While walking the camera pose is separate from the player's footprint, so
## head bob can never make a valid location collide with a stair or a parapet.
signal step(kind:int,speed:float)
signal changed
const SIDE=4097
const EYE=1.655
const UP_MAX=.4121
const ROAM=0
const FLY=1
var roof:PackedByteArray
var ground:PackedByteArray
var field:PackedByteArray
var clearance:PackedByteArray
var kit
var camera:Camera3D
var places:Dictionary={}
var feet:=Vector3.ZERO
var at:=Vector3.ZERO
var mode:int=ROAM
var current_id:int=3
var yaw:float=0.
var pitch:float=0.
var aim:=Vector2()
var velocity:=Vector3.ZERO
var flying_speed:float=18.
var fov:float=62.
var bob:float=.94
var sensitivity:float=1.
var inverse:=false
var level:=false
var hold_zoom:=false
var step_phase:float=0.0
var amp:float=0.
var crouch:float=0.
var bank:float=0.
var surface:int=5
var height:float=EYE
var air_scale:float=1.
var walked:float=0.
var room=null
var step_count:int=0
var anchor:Dictionary={}
var lean=0.
var fov_spring:float=0.
var stable_floor:float=0.
var last_speed:float=0.
var inertia:float=1.
var room_floor_adjust:=.0
var roll_extra:float=0.
var wind_time:float=0.
var stride_target:float=.76
var pitch_spring:float=0.
var jump_impulse:float=0.
var yaw_impact:float=0.
var trace_count:int=0

func _init(loader,view,points):
    kit=loader
    camera=view
    for t in points:places[int(t.id)]=t
    ground=unpack_file("ground",SIDE*SIDE*2)
    field=unpack_file("surface",SIDE*SIDE)
    clearance=unpack_file("clearance",SIDE*SIDE)
    roof=unpack_file("roof",2049*2049*2)
    assert(ground.size()==SIDE*SIDE*2 and field.size()==SIDE*SIDE and clearance.size()==SIDE*SIDE)

func unpack_file(key:String,expected:int)->PackedByteArray:
    var f=FileAccess.open(kit.path(key+("" if key.ends_with(".walk") else ".packed")),FileAccess.READ)
    if f==null or f.get_32()!=expected:return PackedByteArray()
    var arr=f.get_buffer(f.get_length()-4).decompress(expected,FileAccess.COMPRESSION_ZSTD)
    f.close()
    return arr

func index(p:Vector3)->int:
    var x=roundi(p.x*2.)+2048
    var z=roundi(p.z*2.)+2048
    if x<1 or x>=4096 or z<1 or z>=4096:return 0
    return z*SIDE+x

func roof_at(p:Vector3)->float:
    var col=roundi(p.x)+1024
    var row=roundi(p.z)+1024
    if row<0 or col<0 or col>2048 or row>2048 or roof.is_empty():return -64.
    return roof.decode_u16((row*2049+col)*2)*.01-32.

func h(i:int)->float:
    return float(ground.decode_u16(i*2))*.001-16.

func level_at(p:Vector3)->float:
    var i=index(p)
    if i==0:return 0.
    var u=p.x*2.+2048.
    var v=p.z*2.+2048.
    var k=floori(v)*SIDE+floori(u)
    var a=u-floorf(u)
    var b=v-floorf(v)
    var mid=h(i)
    var a0=h(k)
    var a1=h(k+1)
    var b0=h(k+SIDE)
    var b1=h(k+SIDE+1)
    # Don't smooth across an embankment into the much lower lake bed.
    if absf(a0-mid)>.392:a0=mid
    if absf(a1-mid)>.392:a1=mid
    if absf(b0-mid)>.392:b0=mid
    if absf(b1-mid)>.392:b1=mid
    return lerpf(lerpf(a0,a1,a),lerpf(b0,b1,a),b)

func valid(p:Vector3,prev:Vector3,step_test:bool=true)->bool:
    if room!=null:return room.can_walk(p,prev)
    var i=index(p)
    if i==0 or field[i]==0:return false
    var j=index(prev)
    if i!=j and step_test:
        if absi(i-j)>SIDE+1 or absf(h(i)-h(j))>UP_MAX:return false
        if absi(i-j)>1 and absi(i-j)!=SIDE:
            var dx=i%SIDE-j%SIDE
            if absi(dx)!=1 or field[j+dx]==0 or field[i-dx]==0:return false
    return true

func nearest_walkable(p:Vector3,radius:float=180.)->Dictionary:
    var x=clampi(roundi(p.x*2.)+2048,4,4092)
    var z=clampi(roundi(p.z*2.)+2048,4,4092)
    var best:float=1.e20
    var out=Vector3.ZERO
    var found=false
    # Search square rings, exiting once no unvisited point can beat the best
    # landing. A small clearance bias avoids putting the eye in a hedge.
    for ring in (int(radius*2.)+1):
        if float(ring)>sqrt(best)*2.+3.:break
        for side in 4:
            for dx in range(-ring,ring if ring!=0 else 1):
                var u=x+[dx,ring,-dx,-ring][side]
                var v=z+[-ring,dx,ring,-dx][side]
                if u<=1 or u>=4095 or v<=1 or v>=4095:continue
                var i=v*SIDE+u
                if field[i]==0 or clearance[i]<5:continue
                var point=Vector3((u-2048)*.5,h(i),(v-2048)*.5)
                var d=Vector2(p.x-point.x,p.z-point.z).length_squared()
                var score=d+(.41 if field[i]==1 else .0)+maxf(.0,1.5-float(clearance[i])*.125)*.52
                if score<best:
                    best=score
                    out=point
                    found=true
    return {"ok":found,"p":out,"dist":Vector2(p.x-out.x,p.z-out.z).length()}

func look_angles(fwd:Vector3):
    yaw=atan2(-fwd.x,-fwd.z)
    pitch=asin(clampf(fwd.normalized().y,-1.,1.))
    aim=Vector2(yaw,pitch)

func jump_to(id:int,keep_air:bool=false):
    if not places.has(id):return
    var d=places[id]
    current_id=id
    feet=Vector3(d.xyz[0],d.xyz[2],-d.xyz[1])
    yaw=deg_to_rad(d.yaw-90.)
    pitch=deg_to_rad(-d.pitch)
    mode=ROAM
    anchor={"feet":feet,"yaw":yaw,"pitch":pitch}
    if keep_air:
        mode=FLY
        at=feet-Vector3(-sin(yaw),0.,-cos(yaw))*15.+Vector3.UP*26.
        pitch=-.418
    reset()

func aerial():
    if room!=null:return
    if mode==ROAM:anchor={"feet":feet,"yaw":yaw,"pitch":pitch}
    mode=FLY
    at=Vector3(290.,1258.,874.)
    look_angles(Vector3(70.,4.,-123.)-at)
    reset()

func takeoff():
    if mode!=ROAM:return
    anchor={"feet":feet,"yaw":yaw,"pitch":pitch}
    at=camera.position
    mode=FLY
    reset()

func back_to_walk():
    if anchor.is_empty():
        jump_to(current_id)
        return
    yaw=anchor.yaw
    pitch=anchor.pitch
    feet=anchor.feet
    mode=ROAM
    reset()

func land()->float:
    if mode==ROAM:return 0.
    if room!=null:
        back_to_walk()
        return .0
    var dest=nearest_walkable(at)
    if not dest.ok or dest.dist>220.:return -1.
    feet=dest.p
    pitch=clampf(pitch,-.233,.53)
    mode=ROAM
    reset()
    return dest.dist

func reset():
    yaw=wrapf(yaw,-PI,PI)
    aim=Vector2(yaw,pitch)
    stable_floor=feet.y
    amp=.0
    bank=.0
    crouch=.0
    step_phase=.0
    velocity=Vector3.ZERO
    hold_zoom=false
    fov_spring=0.
    pitch_spring=0.
    yaw_impact=0.
    if mode==ROAM:
        at=feet+Vector3.UP*EYE
        surface=field[index(feet)] if room==null else 5
    camera.position=at
    camera.rotation=Vector3(pitch,yaw,0.)
    camera.fov=fov
    height=EYE if mode==ROAM else maxf(0.,at.y-level_at(at))
    changed.emit()

func mouse(delta:Vector2):
    var s=.00204*sensitivity*camera.fov/62.
    aim.x-=delta.x*s
    aim.y=clampf(aim.y+delta.y*s*(1. if inverse else -1.),-1.536,1.536)
    if absf(aim.x)>300.:
        var shift=roundf(aim.x/TAU)*TAU
        yaw-=shift
        aim.x-=shift

func advance(dir:Vector3):
    # Do not permit fast movement to skip a blocked half-metre cell.
    var n=maxi(1,ceili(dir.length()/(.064 if room!=null else .124)))
    var delta=dir/n
    var last=feet
    for j in n:
        var q=feet+delta
        if valid(q,feet):
            feet=q
        else:
            # Try the longer axis first. This resolves wall slides in narrow paths.
            var x=Vector3(delta.x,0.,0.)
            var z=Vector3(0.,0.,delta.z)
            var a=x if absf(x.x)>absf(z.z) else z
            if valid(feet+a,feet):feet+=a
            var b=delta-a
            if valid(feet+b,feet):feet+=b
        if room!=null:feet.y=room.floor_height(feet)
        else:feet.y=level_at(feet)
    return Vector2(feet.x-last.x,feet.z-last.z).length()

func tick(dt:float,dir:Vector3,fast:bool,duck:bool,precise:bool=false):
    var delta=minf(dt,.095)
    var run=mode==ROAM
    var easing=1.-exp(-delta*(47. if run else 23.))
    var turn=aim.x-yaw
    yaw=lerpf(yaw,aim.x,easing)
    pitch=lerpf(pitch,aim.y,easing)
    var fwd=Vector3(-sin(yaw),0.,-cos(yaw))
    var side=Vector3(cos(yaw),0.,-sin(yaw))
    var view_dir=fwd*cos(pitch)+Vector3.UP*sin(pitch)
    var target_fov=fov
    var r:float=0.
    var pitch_offset:float=0.
    var yaw_offset:float=0.
    wind_time+=delta
    if run:
        var step_dir=(fwd*dir.z+side*dir.x).limit_length(1.)
        var speed=1.01 if duck else .912 if precise else 4.93 if fast else 2.17
        if room!=null:speed=minf(speed,2.9)
        velocity=velocity.lerp(step_dir*speed,1.-exp(-delta*(14.8 if step_dir.length_squared()>.01 else 21.)))
        var stride=advance(velocity*delta)
        walked+=stride
        var curr_speed=stride/maxf(.00001,delta)
        last_speed=curr_speed
        var jogging=smoothstep(2.25,4.72,curr_speed)
        if room==null:surface=field[index(feet)]
        else:surface=room.surface
        var cycle=maxf(.58,lerpf(.722,1.114,jogging))
        var old=step_phase
        step_phase=step_phase+stride*PI/cycle
        if floori((step_phase+.17)/PI)>floori((old+.17)/PI) and curr_speed>.21:
            step_count+=1
            step.emit(surface,curr_speed)
        step_phase=fposmod(step_phase,TAU)
        amp=lerpf(amp,smoothstep(.03,1.9,curr_speed)*(1.+jogging*.53),1.-exp(-delta*10.4))
        crouch=lerpf(crouch,.495 if duck else 0.,1.-exp(-delta*10.97))
        stable_floor=lerpf(stable_floor,feet.y,1.-exp(-delta*16.5))
        var a=bob*amp
        var lateral=.0315*sin(step_phase+.11)*a
        var pulse=(-.0262*cos(2.*step_phase+.27)-.0041*cos(4.*step_phase))*a
        var still=bob*(1.-minf(amp,1.))
        pulse+=.0026*still*sin(wind_time*1.42)
        pitch_offset=(.0049*sin(2.*step_phase-.465)+.00094*sin(4.*step_phase))*a+.00051*still*sin(wind_time*1.42)
        yaw_offset=.00237*a*sin(step_phase+.68)
        bank=lerpf(bank,clampf(-turn*.055-dir.x*amp*.008,-.033,.033),1.-exp(-delta*9.))
        r=-.0116*a*sin(step_phase-.29)+bank*bob
        height=EYE-crouch
        at=Vector3(feet.x,stable_floor+height+pulse,feet.z)+side*lateral
        if jogging>0.:target_fov+=jogging*3.35
    else:
        var facing=fwd if level else view_dir
        var v=(facing*dir.z+side*dir.x+Vector3.UP*dir.y).limit_length(1.)
        var speed=flying_speed*(3.18 if fast else .21 if precise else 1.)
        if room!=null:speed=minf(5.3,speed*.315)
        velocity=velocity.lerp(v*speed,1.-exp(-delta*(7.2 if v.length_squared()>.01 else 9.4)))
        at+=velocity*delta
        if room==null:
            at=at.clamp(Vector3(-1510.,-9.,-1730.),Vector3(1710.,1730.,1570.))
            var base=level_at(at)
            if field[index(at)]==0 and base<0.:base=maxf(-.065,base)
            at.y=maxf(base+.318,at.y)
            height=at.y-base
        else:
            at=at.clamp(room.minimum,room.maximum)
            height=at.y-room.floor_height(at)
        bank=lerpf(bank,clampf(-turn*.197-.143*velocity.dot(side)/maxf(speed,5.),-.051,.051),1.-exp(-delta*5.54))
        r=bank*.45
        last_speed=velocity.length()
    if hold_zoom:target_fov*=.518
    camera.fov=lerpf(camera.fov,target_fov,1.-exp(-delta*10.94))
    camera.position=at
    camera.rotation=Vector3(pitch+pitch_offset,yaw+yaw_offset,r)

func update_input(delta:float):
    var dir=Vector3(Input.get_axis("go_left","go_right"),Input.get_axis("go_down","go_up"),Input.get_axis("go_back","go_forward"))
    var fast=Input.is_physical_key_pressed(KEY_SHIFT)
    var duck=Input.is_physical_key_pressed(KEY_CTRL) or Input.is_physical_key_pressed(KEY_C)
    hold_zoom=Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
    tick(delta,dir,fast,duck,Input.is_physical_key_pressed(KEY_ALT))

func bind_keys():
    var keys={"go_forward":[KEY_W,KEY_UP],"go_back":[KEY_S,KEY_DOWN],"go_left":[KEY_A,KEY_LEFT],"go_right":[KEY_D,KEY_RIGHT],"go_up":[KEY_SPACE,KEY_E],"go_down":[KEY_CTRL,KEY_Q]}
    for action in keys:
        if not InputMap.has_action(action):InputMap.add_action(action)
        for k in keys[action]:
            var e=InputEventKey.new()
            e.physical_keycode=k
            InputMap.action_add_event(action,e)

