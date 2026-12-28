extends SceneTree
const Rover=preload("res://rover.gd")
const Data=preload("res://assets.gd")
var kit
var points
var rover
var camera
var violations=0
func _init():
    call_deferred("exercise")
func check(valid:bool,what:String):
    if not valid:
        print("FAIL "+what)
        violations+=1
func exercise():
    kit=Data.new(root)
    camera=Camera3D.new()
    root.add_child(camera)
    points=kit.json_file("places.json")
    rover=Rover.new(kit,camera,points)
    print("TEST ",points.size())
    var row=0
    var head=0.
    var rolls=0.
    var H=0.
    var feet_start=Vector3()
    var tiny=[]
    for pt in points:
        var id=int(pt.id)
        rover.jump_to(id)
        check(rover.field[rover.index(rover.feet)]>0,str(id)+" not on ground")
        H=maxf(H,absf(rover.level_at(rover.feet)-rover.feet.y))
        feet_start=rover.feet
        rover.takeoff()
        for j in 35:rover.tick(1./60.,Vector3(1.,1.,1.),true,false)
        check(camera.position.y>feet_start.y+5.,"climb "+str(id))
        rover.back_to_walk()
        check(rover.feet.distance_to(feet_start)<.00002,"resume")
        var travel=0.
        for k in 4:
            rover.jump_to(id)
            rover.yaw+=k*PI*.5
            rover.aim.x=rover.yaw
            var offset=rover.walked
            for j in 240:
                rover.tick(1./60.,Vector3(0.,0.,1.),j>119,false)
                check(rover.field[rover.index(rover.feet)]>0,str(id)+" invalid")
                rolls=maxf(rolls,absf(camera.rotation.z))
                var dy=camera.position.y-rover.stable_floor-Rover.EYE
                head=maxf(head,absf(dy))
                row+=1
            travel+=rover.walked-offset
        if travel<7.:tiny.append([id,travel])
    print("gait cases ",row," z error ",H," bob ",head," roll deg ",rad_to_deg(rolls)," confined ",tiny)
    check(H<.003,"pose")
    rover.jump_to(29)
    rover.bob=0.
    for j in 220:
        rover.tick(.015,Vector3(0.,0.,1.),false,false)
        check(absf(camera.rotation.z)<.0001 and absf(camera.position.y-rover.stable_floor-Rover.EYE)<.0001,"steady")
    rover.takeoff()
    for p in [Vector3(106.,18.,62.),Vector3(0.,90.,0.),Vector3(5.,55.,-334.)]:
        rover.at=p
        var stamp=Time.get_ticks_msec()
        var dist=rover.land()
        print(p," -> ",rover.feet," ",dist,"m ",Time.get_ticks_msec()-stamp,"ms")
        check(dist>=0 && rover.field[rover.index(rover.feet)]>0,"land")
        rover.takeoff()
    # First-person sweeps across Runze Square, in plaza coordinates.
    var count=0
    for pair in [[Vector2(-12.,-187.),Vector2(-16.3,-187.)],[Vector2(12.,-187.),Vector2(16.3,-187.)],[Vector2(7.,-184.),Vector2(7.,-176.65)],[Vector2(0.,-186.),Vector2(0.,-178.85)],[Vector2(-1.85,-243.),Vector2(-1.85,-237.18)],[Vector2(7.,-199.),Vector2(7.,-181.)],[Vector2(-7.,-181.),Vector2(-7.,-199.)]]:
        var previous=deck(pair[0])
        check(rover.field[rover.index(previous)]>0,"start deck "+str(count))
        var stop=false
        for i in range(1,181):
            var sample=deck(pair[0].lerp(pair[1],float(i)/180.))
            if not rover.valid(sample,previous):
                stop=true
                break
            previous=sample
        print("Deck path ",count," ends at ",previous," barrier ",stop)
        check(stop==(count<5),"walk sweep "+str(count))
        count+=1
    print("PASS" if not violations else "FAILURES "+str(violations))
    quit(1 if violations else 0)
func deck(p:Vector2)->Vector3:
    var target=Vector3(p.x+3.25-p.y,0.,-p.x-3.25-p.y)*.70710678
    target.y=rover.level_at(target)
    return target

