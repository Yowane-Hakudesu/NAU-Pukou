extends RefCounted
## Runtime loader for prebatched meshes. Does not import glTF or compile binary
## extensions on the player's PC. Only packed numerical arrays are decoded.
var root_path:String
var mats:Dictionary={}
var textures:Dictionary={}
var basemap:Texture2DArray
var normalmap:Texture2DArray
var sky_mat:ShaderMaterial
var waters:Array=[]
var live:Dictionary={}
var sectors:Dictionary={}
var template_data:Dictionary={}
var plant_textures:Texture2DArray
var total_face_count:int=0
var geom_count:int=0
var pending_clock:=0
var lod_bias:=1.0
var host:Node
var last_error:String=""
var quiet:bool=false

func _init(owner_node:Node):
    host=owner_node
    root_path=ProjectSettings.globalize_path("res://../Campus/") if OS.has_feature("editor") else OS.get_executable_path().get_base_dir().path_join("Campus")
    if OS.get_environment("NAU_GAME_DATA")!="":
        root_path=OS.get_environment("NAU_GAME_DATA")
    pending_clock=Time.get_ticks_msec()

func path(file:String)->String:
    return root_path.path_join(file)

func json_file(file:String):
    return JSON.parse_string(FileAccess.get_file_as_string(path(file)))

func img(file:String,mip:bool=true)->ImageTexture:
    var im=Image.load_from_file(path(file))
    if im==null or im.is_empty():
        push_error("File missing "+file)
        return null
    if mip and max(im.get_width(),im.get_height())>4:im.generate_mipmaps()
    var tex=ImageTexture.create_from_image(im)
    textures[file]=tex
    return tex

func raw_tex(file:String,w:int,h:int,fmt:Image.Format,mip:bool=false)->ImageTexture:
    var im=Image.create_from_data(w,h,false,fmt,FileAccess.get_file_as_bytes(path(file)))
    if mip:im.generate_mipmaps()
    return ImageTexture.create_from_image(im)

func yield_draw():
    if Time.get_ticks_msec()-pending_clock>=75:
        await host.get_tree().process_frame
        pending_clock=Time.get_ticks_msec()

func surfaces()->bool:
    var f=FileAccess.open(path("surface2048.bc7"),FileAccess.READ)
    if f==null:
        last_error="缺少材质包  surface2048.bc7"
        return false
    var w=f.get_32()
    var count=f.get_32()
    var bytes_a=f.get_32()
    var bytes_b=f.get_32()
    if w!=2048 or count!=41 or f.get_length()!=16+(bytes_a+bytes_b)*count:
        last_error="校园材质包不完整"
        return false
    var first:Array[Image]=[]
    var second:Array[Image]=[]
    for j in count:
        first.append(Image.create_from_data(w,w,true,Image.FORMAT_BPTC_RGBA,f.get_buffer(bytes_a)))
        second.append(Image.create_from_data(w,w,true,Image.FORMAT_BPTC_RGBA,f.get_buffer(bytes_b)))
        await yield_draw()
    f.close()
    basemap=Texture2DArray.new()
    normalmap=Texture2DArray.new()
    if basemap.create_from_images(first)!=OK:
        last_error="显卡无法解码 BC7 材质"
        return false
    first.clear()
    await yield_draw()
    if normalmap.create_from_images(second)!=OK:
        last_error="显卡无法解码 BC7 法线"
        return false
    second.clear()
    await yield_draw()
    var lookup=raw_tex("lookup.bin",512,4,Image.FORMAT_RGBAF)
    var detail=img("detail.png")
    var waves=img("waves.png")
    var names={"silk":"silk","bank":"bank","stone":"campus","hill":"hill","glass":"glass","grove":"grove","leaf":"leaf","sprig":"sprig","water":"lake"}
    for k in names:
        var sm=ShaderMaterial.new()
        sm.shader=load("res://"+names[k]+".gdshader")
        sm.set_shader_parameter("lookup",lookup)
        sm.set_shader_parameter("detail",detail)
        if k in ["stone","grove","leaf","sprig","bank"]:
            sm.set_shader_parameter("base_tiles",basemap)
        mats[k]=sm
    var flora=FileAccess.open(path("foliage.rgba"),FileAccess.READ)
    var layers:Array[Image]=[]
    if flora==null or flora.get_length()!=9*4194304:
        last_error="植物贴图缺失"
        return false
    for i in 9:
        var im=Image.create_from_data(1024,1024,false,Image.FORMAT_RGBA8,flora.get_buffer(4194304))
        im.generate_mipmaps()
        layers.append(im)
        await yield_draw()
    flora.close()
    plant_textures=Texture2DArray.new()
    if plant_textures.create_from_images(layers)!=OK:
        last_error="无法准备植物贴图"
        return false
    mats.sprig.set_shader_parameter("species",plant_textures)
    mats.stone.set_shader_parameter("norm_tiles",normalmap)
    mats.stone.set_shader_parameter("openings",img("openings.png"))
    mats.stone.set_shader_parameter("slope",waves)
    mats.hill.set_shader_parameter("hills",img("hills.png"))
    mats.bank.set_shader_parameter("hills",textures["hills.png"])
    mats.bank.set_shader_parameter("norm_tiles",normalmap)
    mats.silk.set_shader_parameter("red",img("ZzRed.jpg"))
    mats.silk.set_shader_parameter("blue",img("ZzBlue.jpg"))
    mats.grove.set_shader_parameter("front",img("canopy.png"))
    mats.grove.set_shader_parameter("top",img("crown_top.png"))
    mats.water.set_shader_parameter("waves",waves)
    mats.water.render_priority=-6
    mats.glass.render_priority=2
    mats.room=mats.stone.duplicate(false)
    sky_mat=ShaderMaterial.new()
    sky_mat.shader=load("res://sky.gdshader")
    print("PBR assets ready ",Time.get_ticks_msec())
    return true

func shared(key:String,value):
    for mat in mats.values():
        mat.set_shader_parameter(key,value)
    sky_mat.set_shader_parameter(key,value)

func read_array(f:FileAccess,expected:int):
    var size=f.get_32()
    var expanded=f.get_32()
    if expanded<8 or expanded>268435456 or size<=0 or size>expanded+1048576 or size>f.get_length()-f.get_position():
        last_error="数据块长度异常"
        return null
    var chunk=f.get_buffer(size).decompress(expanded,FileAccess.COMPRESSION_ZSTD)
    if chunk.size()!=expanded or chunk.decode_u32(0)!=expected:
        last_error="数据校验失败"
        return null
    return bytes_to_var(chunk)

func geom(f:FileAccess,entry:Dictionary,detail_file:FileAccess=null)->ArrayMesh:
    var ar=[]
    ar.resize(Mesh.ARRAY_MAX)
    ar[Mesh.ARRAY_VERTEX]=read_array(f,TYPE_PACKED_VECTOR3_ARRAY)
    ar[Mesh.ARRAY_NORMAL]=read_array(f,TYPE_PACKED_VECTOR3_ARRAY)
    ar[Mesh.ARRAY_TEX_UV]=read_array(f,TYPE_PACKED_VECTOR2_ARRAY)
    ar[Mesh.ARRAY_TEX_UV2]=read_array(f,TYPE_PACKED_VECTOR2_ARRAY)
    ar[Mesh.ARRAY_INDEX]=read_array(f,TYPE_PACKED_INT32_ARRAY)
    if last_error!="":return null
    var mesh=ArrayMesh.new()
    var lods={}
    if detail_file!=null:
        for lod in entry.get("lod",[]):
            detail_file.seek(int(lod[1]))
            var reduced=read_array(detail_file,TYPE_PACKED_INT32_ARRAY)
            if reduced==null or reduced.size()!=int(lod[2])*3:return null
            lods[float(lod[0])]=reduced
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar,[],lods)
    mesh.surface_set_material(0,mats.room if int(entry.layer)==16 and entry.shader=="stone" else mats[entry.shader])
    total_face_count+=int(entry.faces)
    return mesh

func setup(mi:GeometryInstance3D,entry:Dictionary,sector:Node3D,info:Dictionary={}) -> void:
    mi.layers=int(entry.layer)
    mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if entry.cast else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    mi.gi_mode=GeometryInstance3D.GI_MODE_STATIC if entry.shader in ["stone","hill","grove","bank"] else GeometryInstance3D.GI_MODE_DISABLED
    mi.visibility_range_end=entry.dist*lod_bias if info.get("dist")==null else info.dist*lod_bias
    mi.visibility_range_begin=entry.near if info.get("near")==null else info.near
    if mi.visibility_range_end>0:mi.visibility_range_end_margin=minf(12,mi.visibility_range_end*.075)
    mi.name=str(info.get("name",entry.label)).validate_node_name()
    if entry.shader=="water":
        var m=entry.meta
        var lo=Vector3(m.min[0],m.min[1],m.min[2])
        var hi=Vector3(m.max[0],m.max[1],m.max[2])
        var anchors=PackedVector3Array()
        for sample in m.get("samples",[]):anchors.append(Vector3(sample[0],m.height,sample[1]))
        waters.append({"anchors":anchors,"size":m.get("area",20.),"node":mi,"mid":(lo+hi)*.5,"radius":lo.distance_to(hi)*.5,"height":m.height,"key":entry.label,"box":AABB(lo-Vector3.UP*.18,hi-lo+Vector3.UP*.36)})
    geom_count+=1
    sector.add_child(mi)

func read_section(key:String,visible:bool=true)->Node3D:
    if sectors.has(key):
        sectors[key].visible=visible
        return sectors[key]
    var doc=json_file(key+".json")
    if doc==null or doc.nau!=3:
        last_error="地图索引缺失  "+key
        return null
    var f=FileAccess.open(path(key+".geo"),FileAccess.READ)
    if f==null or f.get_buffer(4).get_string_from_ascii()!="NAU3":
        last_error="地图数据缺失  "+key
        return null
    var detail_file:FileAccess
    if FileAccess.file_exists(path(key+".lod")):
        detail_file=FileAccess.open(path(key+".lod"),FileAccess.READ)
        if detail_file==null or detail_file.get_buffer(4).get_string_from_ascii()!="LOD1":
            last_error="模型细节文件无法读取  "+key
            return null
    var templates:Dictionary={}
    var section=Node3D.new()
    section.name=key
    section.visible=false
    host.add_child(section)
    for e in doc.meshes:
        var m=geom(f,e,detail_file)
        if m==null:return null
        if e.template:
            templates[int(e.id)]=m
        else:
            var mi=MeshInstance3D.new()
            mi.mesh=m
            setup(mi,e,section)
        await yield_draw()
    if detail_file!=null:detail_file.close()
    if key=="Botany":template_data[key]=templates
    for inst in doc.instances:
        var e=doc.meshes[int(inst.id)]
        var arr=read_array(f,TYPE_PACKED_FLOAT32_ARRAY)
        if arr==null:return null
        var mm=MultiMesh.new()
        mm.transform_format=MultiMesh.TRANSFORM_3D
        mm.mesh=templates[int(inst.id)]
        mm.instance_count=int(inst.count)
        mm.buffer=arr
        var view=MultiMeshInstance3D.new()
        view.multimesh=mm
        setup(view,e,section,inst)
        await yield_draw()
    if f.get_length()!=f.get_position():
        last_error="地图文件尾不符  "+key
        return null
    f.close()
    section.visible=visible
    sectors[key]=section
    print(key,"  ",section.get_child_count()," batches  ",Time.get_ticks_msec()," ms")
    return section

