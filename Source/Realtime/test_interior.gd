extends SceneTree
const Room=preload("res://room.gd")
const Rover=preload("res://rover.gd")
const Data=preload("res://assets.gd")
var violations=0
var lines=0
var meters=0.
var cases=0
var portal_count=0
var room
var pilot
func _init():
    call_deferred("test")
func check(ok:bool,label:String):
    if not ok:
        if violations<12:print("FAIL ",label)
        violations+=1

func flight(s:Dictionary,k:int,down:bool):
    var xl=s.x-s.offset
    var xr=s.x+s.offset
    var z=s.z
    var start=room.doc.floors[k]
    var end=room.doc.floors[k+1]
    var mid=(start+end)*.5
    var pts=[Vector3(xl,start,z+.85),Vector3(xl,start,z),Vector3(xl,mid,z-s.run),Vector3(xl,mid,z-s.run-.79),Vector3(xr,mid,z-s.run-.79),Vector3(xr,mid,z-s.run),Vector3(xr,end,z),Vector3(xr,end,z+.85)]
    if down:pts.reverse()
    pilot.feet=pts[0]
    check(room.can_walk(pilot.feet,pilot.feet),"entry %s / %s / %s"%[s.core,k,down])
    for i in range(1,pts.size()):
        var seg:Vector3=pts[i]-pts[i-1]
        seg.y=0.
        for j in 50:
            meters+=pilot.advance(seg/50.)
            cases+=1
        check(pilot.feet.distance_to(pts[i])<.012,"stair %d / %d / %s / %d: %s -> %s"%[s.core,k,down,i,pilot.feet,pts[i]])
    lines+=2
func test():
    var kit=Data.new(root)
    var cam=Camera3D.new()
    root.add_child(cam)
    pilot=Rover.new(kit,cam,kit.json_file("places.json"))
    room=Room.new()
    root.add_child(room)
    pilot.room=room
    for key in kit.json_file("interiors.json"):
        check(room.set_domain(kit,pilot,key),key)
        for portal in room.doc.portals:
            if portal.get("free",false):continue
            portal_count+=1
            var p=room.v3(portal.feet)
            check(room.can_walk(p,p),key+" "+portal.title)
            var total=0.
            for j in 8:
                pilot.feet=p
                var a=j*.25*PI
                var dir=Vector3(cos(a),0.,sin(a))
                for i in 48:
                    total+=pilot.advance(dir*.044)
                    cases+=1
                    check(room.can_walk(pilot.feet,pilot.feet),key+" "+str(j))
            check(total>.643,key+" trapped "+portal.title)
        for s in room.doc.stairs:
            for k in int(s.levels):
                flight(s,k,false)
                flight(s,k,true)
    print("indoor sites 9  visits ",portal_count,"  ascents / descents ",lines,"  length ",meters,"  cases ",cases,"  failures ",violations)
    quit(1 if violations else 0)

