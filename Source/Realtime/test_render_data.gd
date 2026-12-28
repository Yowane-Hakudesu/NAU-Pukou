extends SceneTree
const Assets=preload("res://assets.gd")
const Forest=preload("res://plant_draw.gd")
var kit
func _init():call_deferred("test_bands")
func test_bands():
    var stage=Node3D.new()
    root.add_child(stage)
    kit=Assets.new(stage)
    for k in ["stone","hill","glass","grove","leaf","sprig","water","silk","bank"]:
        var s=ShaderMaterial.new()
        s.shader=Shader.new()
        kit.mats[k]=s
    for k in ["Understory","Actors","Props","Horizon","Groves"]:
        if not await kit.read_section(k):
            print("FAIL ",k,kit.last_error)
            quit(1)
            return
    var forest=Forest.new()
    stage.add_child(forest)
    if not await forest.initialize(self):
        print("FAIL ",kit.last_error)
        quit(1)
        return
    for q in range(4):
        var micro=[]
        var tris=[]
        var placed=[]
        for el in kit.json_file("places.json"):
            var p=Vector3(el.xyz[0],el.xyz[2]+1.655,-el.xyz[1])
            forest.refresh(p,q)
            micro.append(forest.elapsed)
            tris.append(forest.cost)
            placed.append(forest.last_count)
            var hits=0
            for k in forest.groups:
                var g=forest.groups[k]
                if g.visible and k%3!=2:hits+=g.multimesh.visible_instance_count
            if hits!=forest.last_count:push_error("count "+str(el.name))
        micro.sort();tris.sort();placed.sort()
        print("profile ",q,"  update us median/max ",micro[22],"/",micro.max(),"  tris ",tris[22],"/",tris.max(),"  stems ",placed[22],"/",placed.max())
    forest.refresh(Vector3(0.,600.,0.),2)
    print("aerial swaps ",forest.last_count," 0 expected")
    quit(0)
