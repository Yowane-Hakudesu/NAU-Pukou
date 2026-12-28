extends Node
## The water position follows the nearest part of the measured model shoreline,
## the gait event follows distance travelled rather than the rendering rate.
var game
var library:Dictionary={}
var cycles:Dictionary={}
var stems:Array=[]
var players:Array=[]
var steps:Dictionary={}
var shore:PackedVector3Array
var last_location:=Vector3.INF
var source=Vector3.ZERO
var closet=1.e5
var last_clip=-1
var tide:AudioEffectPanner
var shelter:AudioEffectLowPassFilter
var echo:AudioEffectReverb
var gain:float=0.
var counter=0
var step_bus:int
var nature_bus:int
var water_bus:int
var master:int
var ramp=.0
var last_inside=""
var active=false

func bus(tag:String,parent:String)->int:
    var i=AudioServer.bus_count
    AudioServer.add_bus()
    AudioServer.set_bus_name(i,tag)
    AudioServer.set_bus_send(i,parent)
    return i

func asset(tag:String,loop:bool):
    var wave=AudioStreamWAV.load_from_file(game.kit.path("Ambience/"+tag+".wav"))
    if wave!=null and loop:
        wave.loop_mode=AudioStreamWAV.LOOP_FORWARD
        wave.loop_begin=0
        wave.loop_end=roundi(wave.get_length()*wave.mix_rate)
    return wave

func voice(parent:String):
    var player=AudioStreamPlayer.new()
    add_child(player)
    player.bus=parent
    player.volume_db=-78.
    return player

func initialize(scene):
    game=scene
    master=bus("Campus","Master")
    AudioServer.set_bus_volume_db(master,-80.)
    var limiter=AudioEffectHardLimiter.new()
    AudioServer.add_bus_effect(master,limiter)
    step_bus=bus("Stride","Campus")
    echo=AudioEffectReverb.new()
    echo.dry=1.
    echo.wet=.067
    echo.room_size=.4
    echo.damping=.684
    AudioServer.add_bus_effect(step_bus,echo)
    nature_bus=bus("Outside","Campus")
    shelter=AudioEffectLowPassFilter.new()
    shelter.cutoff_hz=18000
    AudioServer.add_bus_effect(nature_bus,shelter)
    water_bus=bus("Water","Outside")
    tide=AudioEffectPanner.new()
    AudioServer.add_bus_effect(water_bus,tide)
    for t in ["grove","cove","shower"]:
        var a=voice("Water" if t=="cove" else "Outside")
        a.stream=asset(t,true)
        if a.stream==null:return
        a.play()
        stems.append(a)
    for t in ["leaf","pave","wood"]:
        var clips=[]
        for i in 9:
            var w=asset(t+str(i),false)
            if w!=null:clips.append(w)
        steps[t]=clips
    for i in 4:players.append(voice("Stride"))
    for lake in game.kit.json_file("lakes.json"):
        for p in lake.shore:shore.append(Vector3(p[0],lake.z,-p[1]))
    game.pilot.step.connect(strike)
    active=true

func strike(kind:int,speed:float):
    if game.volume<.001 or game.visor.mode!="play" or game.pilot.mode!=0:return
    var key="leaf" if kind==1 else "wood" if kind in [6,4] else "pave"
    if kind==4 and game.current_room==null:key="pave"
    var clips=steps[key]
    if clips.is_empty():return
    var i=randi()%clips.size()
    if i==last_clip:i=(i+3)%clips.size()
    last_clip=i
    var p=players[counter%players.size()]
    counter+=1
    p.stream=clips[i]
    p.pitch_scale=randf_range(.928,1.032)+minf(speed,5.)*.017
    if kind==3:p.pitch_scale*=.946
    p.volume_db=randf_range(-1.1,1.2)-5.97+lerpf(-6.4,2.,smoothstep(.41,3.3,speed))
    if key=="leaf":p.volume_db-=1.67
    if game.current_room!=null:p.volume_db-=1.17
    p.play()

func nearest(p:Vector3):
    var d=1.e14
    for t in shore:
        var r=p.distance_squared_to(t)
        if r<d:
            d=r
            source=t
    closet=sqrt(d)
    last_location=p

func tick(dt:float):
    if not active:return
    var mode=game.visor.mode
    var pos:Vector3=game.camera.global_position
    var room=game.current_room
    var indoor=room!=null
    var dark:float=game.light.night
    var rain:float=game.light.rain
    var target=1.-exp(-dt*2.67)
    if not indoor and pos.distance_squared_to(last_location)>1.16:nearest(pos)
    if not indoor:
        var dot=(source-pos).normalized().dot(game.camera.global_basis.x)
        tide.pan=lerpf(tide.pan,dot*.635,target)
    var key=room.key if indoor else "campus"
    if last_inside!=key:
        last_inside=key
        var wide=key in ["Arena","Ceremony"]
        echo.room_size=.793 if wide else .65 if key=="Deyi" else .37 if indoor else .236
        echo.wet=.346 if wide else .234 if key=="Deyi" else .124 if indoor else .052
        echo.predelay_msec=36.8 if wide else 24.3 if key=="Deyi" else 12.7
        echo.damping=.49 if indoor else .747
    var fly:float=game.pilot.height if not indoor else .0
    var m:float=game.volume*(1. if mode in ["play","test"] else .63 if mode=="title" else .39)
    gain=lerpf(gain,m,target*1.427)
    AudioServer.set_bus_volume_db(master,linear_to_db(maxf(gain,.00001)))
    AudioServer.set_bus_mute(master,game.volume<.001)
    shelter.cutoff_hz=lerpf(shelter.cutoff_hz,1640. if indoor else 15300.-7820.*dark,target)
    var cover:float=.205 if indoor else 1.-smoothstep(14.,234.,fly)*.918
    var weights=[(.536-.296*dark-.232*rain)*cover,.586*(1.-smoothstep(1.3,24.8,closet)) if not indoor else .0,.833*rain*cover*(1.-.35*game.raindrops.cover)]
    for i in 3:
        var v=stems[i]
        var x=lerpf(db_to_linear(v.volume_db),weights[i],target)
        v.volume_db=linear_to_db(maxf(x,.000035))


func silence():
    if not active:return
    active=false
    AudioServer.set_bus_volume_db(master,-80.)
    AudioServer.set_bus_mute(master,false)
    for player in stems+players:
        if player.has_stream_playback() and game.quiet:
            print("Audio teardown ",player.bus," ",player.get_playback_position()," s   ",player.get_stream_playback().get_instance_id())
        player.stop()
        player.stream=null
        player.queue_free()
    stems.clear()
    players.clear()
    steps.clear()

