extends Node
## Grid-based switching of the same stem in all three passes. Near trees are
## multimeshes of individual shoots, leaves and bark. Far trees are rendered
## with projected crowns. Id 0 is reserved for distant hill vegetation.
const CELL=33.
var kit
var game
var doc
var mask:ImageTexture
var stage:Node3D
var swaps:PackedByteArray
var trans:Array[Transform3D]=[]
var props:Array[Dictionary]=[]
var grid:Dictionary={}
var groups:Dictionary={}
var models:Dictionary={}
var ids:Array=[]
var last_pos=Vector3.INF
var prev_quality=-1
var drawn:Array=[]
var last_count=0
var count_fine=0
var count_middle=0
var cost=0
var elapsed=0

func initialize(g)->bool:
    game=g
    kit=game.kit
    doc=kit.json_file("stems.json")
    var f=FileAccess.open(kit.path("stems.dat"),FileAccess.READ)
    if f==null:
        kit.last_error="未找到植被坐标"
        return false
    var data=kit.read_array(f,TYPE_PACKED_FLOAT32_ARRAY)
    f.close()
    if data==null or data.size()!=int(doc.count)*13:
        kit.last_error="树木数据格式不一致"
        return false
    swaps.resize(int(doc.width*doc.height))
    swaps.fill(0)
    mask=ImageTexture.create_from_image(Image.create_from_data(doc.width,doc.height,false,Image.FORMAT_R8,swaps))
    kit.mats.grove.set_shader_parameter("swapped",mask)
    stage=await kit.read_section("Botany")
    if stage==null:return false
    var meshlist=kit.json_file("Botany.json").meshes
    for item in meshlist:
        var j=doc.index.find(item.meta.species)
        assert(j>=0)
        if int(item.meta.lod)==0:
            props.append({"kind":item.meta.kind,"name":item.label,"high_cost":int(item.faces)})
            assert(j==props.size()-1)
        else:
            props[j].mid_cost=int(item.faces)
        models[3*j+int(item.meta.lod)]=kit.template_data.Botany[int(item.id)]
    trans.resize(int(doc.count))
    ids.resize(int(doc.count))
    for i in int(doc.count):
        var k=i*13
        var j=int(data[k])
        var x=Vector3(data[k+1],data[k+5],data[k+9])
        var y=Vector3(data[k+2],data[k+6],data[k+10])
        var z=Vector3(data[k+3],data[k+7],data[k+11])
        var p=Vector3(data[k+4],data[k+8],data[k+12])
        trans[i]=Transform3D(Basis(x,y,z),p)
        ids[i]=j
        var cell=Vector2i(floori(p.x/CELL),floori(p.z/CELL))
        if not grid.has(cell):grid[cell]=[]
        grid[cell].append(i)
    return true

func cluster(k:int,n:int):
    var group
    if groups.has(k):
        group=groups[k]
    else:
        group=MultiMeshInstance3D.new()
        var j=int(k/3)
        var pass_id=int(k%3)
        group.name=props[j].name+"_"+str(pass_id)
        var mm=MultiMesh.new()
        mm.transform_format=MultiMesh.TRANSFORM_3D
        mm.mesh=models[j*3+(1 if pass_id>0 else 0)]
        group.multimesh=mm
        group.layers=[256,512,1024][pass_id]
        group.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if pass_id!=0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        stage.add_child(group)
        groups[k]=group
    var m:MultiMesh=group.multimesh
    if m.instance_count<n:
        m.visible_instance_count=-1
        m.instance_count=maxi(8,nearest_po2(n))
    return m

func refresh(where:Vector3,quality:int):
    var dist=last_pos.distance_squared_to(where)
    var far=where.y>155.
    if far and drawn.is_empty() and prev_quality==quality:return
    if dist<1.692 and prev_quality==quality:return
    var begin=Time.get_ticks_usec()
    last_pos=where
    prev_quality=quality
    var r:float=[35.,52.,72.,92.][quality]
    var x=floori(where.x/CELL)
    var z=floori(where.z/CELL)
    var ext=ceili((r+4.)/CELL)
    var picks=[]
    var budget:int=[135000,351000,711000,1810000][quality]
    var med_budget:int=[207000,384000,675000,1160000][quality]
    var current:Dictionary={}
    for u in range(x-ext,x+ext+1):
        for v in range(z-ext,z+ext+1):
            for i in grid.get(Vector2i(u,v),[]):
                var p=trans[i].origin
                var species=props[ids[i]]
                var bush=species.kind=="bush"
                p.y+=.647 if bush else 4.85
                var d=where.distance_squared_to(p)
                var stayed=swaps[i+1]
                var range_end=r*(.597 if bush else 1.)+(3.5 if stayed else .0)
                if d>range_end*range_end:continue
                var priority=d*(1.37 if bush else .904)
                if stayed>0:priority*=.846
                if stayed>130:priority*=.841
                picks.append([priority,i,d])
    picks.sort_custom(func(a,b):return a[0]<b[0])
    for i in drawn:swaps[i+1]=0
    drawn.clear()
    var total=0
    var close=0
    var fine=0
    for item in picks:
        var i:int=item[1]
        var j:int=ids[i]
        var species=props[j]
        var range_hi:float=[10.2,16.9,23.7,34.8][quality]
        if species.kind=="bush":range_hi*=.631
        if species.kind=="weeping":range_hi*=1.438
        if species.kind=="other":range_hi*=1.24
        var use_hi=item[0]<range_hi*range_hi and close+species.high_cost<budget and species.high_cost!=species.mid_cost
        if total+species.mid_cost>med_budget and not use_hi:continue
        if use_hi:
            add_item(current,3*j,i)
            close+=species.high_cost
            fine+=1
        # Branch meshes in channel 1024 are seen by the mirror and shadow
        # maps. A sharp close-up can still have a complete leaf canopy.
        add_item(current,3*j+(2 if use_hi else 1),i)
        total+=species.mid_cost
        swaps[i+1]=255 if use_hi else 96
        drawn.append(i)
    for k in groups:
        if not current.has(k):groups[k].visible=false
    for k in current:
        var count=current[k].size()
        var group=cluster(k,count)
        for t in count:group.set_instance_transform(t,trans[current[k][t]])
        group.visible_instance_count=count
        groups[k].visible=true
    if last_count or not drawn.is_empty():
        mask.update(Image.create_from_data(doc.width,doc.height,false,Image.FORMAT_R8,swaps))
    count_fine=fine
    count_middle=drawn.size()-fine
    last_count=drawn.size()
    cost=total+close
    elapsed=Time.get_ticks_usec()-begin

func add_item(d:Dictionary,k:int,i:int):
    if not d.has(k):d[k]=[]
    d[k].append(i)

