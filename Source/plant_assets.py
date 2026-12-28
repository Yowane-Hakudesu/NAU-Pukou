"""Optional rebake of Poly Haven CC0 plant prototypes, with simple leaf shaders.
Input is a local cache populated by download_assets.py. The completed project and
the provided plants.blend need no online resources and no external add-ons.
"""
from pathlib import Path
import sys,os,bpy,shutil
from mathutils import Matrix,Vector
SRC=Path(__file__).resolve().parent
root=SRC.parent
dest=root/'Textures'/'Flora';dest.mkdir(exist_ok=True)
cache=Path(os.getenv('NAU_ASSETS','assets')).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
materials={};used=[]
def shade(src,key):
 if key in materials:return materials[key]
 base=src if key.endswith('_trunk') else key
 if src=='tree_small_02' and key.endswith('_branches'):base=key[:-2]
 isleaf='_leaves' in key or key.startswith('shrub')
 m=bpy.data.materials.new('PH | '+key)
 m.use_nodes=True;m.diffuse_color=(.055,.134,.035,1) if isleaf else (.155,.096,.047,1)
 t=m.node_tree;n=t.nodes;ln=t.links.new;p=n.get('Principled BSDF')
 p.location=(60,60);out=n.get('Material Output');out.location=(666,64)
 def image(ch,y,srgb=False):
  res=list((cache/src).glob('**/'+base+'_'+ch+'_1k.*'))
  if not res:return
  srcfile=res[0];path=dest/srcfile.name
  if not path.is_file():shutil.copyfile(srcfile,path)
  im=bpy.data.images.load(str(path))
  if not srgb:im.colorspace_settings.name='Non-Color'
  tex=n.new('ShaderNodeTexImage');tex.image=im;tex.location=(-900,y);tex.label=ch
  im.filepath_raw='//../Textures/Flora/'+path.name
  return tex.outputs[0]
 diff=image('diff',420,True);assert diff is not None,(src,key,base)
 ln(diff,p.inputs['Base Color'])
 rough=image('rough',-210)
 if rough:ln(rough,p.inputs['Roughness'])
 normal=image('nor_gl',-580)
 if normal:
  nrm=n.new('ShaderNodeNormalMap');nrm.location=(-448,-513);nrm.inputs['Strength'].default_value=.48
  ln(normal,nrm.inputs['Color']);ln(nrm.outputs[0],p.inputs['Normal'])
 if isleaf:
  p.inputs['Specular IOR Level'].default_value=.22
  tr=n.new('ShaderNodeBsdfTranslucent');tr.location=(70,398);ln(diff,tr.inputs['Color'])
  mixed=n.new('ShaderNodeMixShader');mixed.location=(320,212);mixed.inputs[0].default_value=.23
  ln(p.outputs[0],mixed.inputs[1]);ln(tr.outputs[0],mixed.inputs[2])
  alpha=image('alpha',25)
  if alpha:
   bw=n.new('ShaderNodeMath');bw.operation='GREATER_THAN';bw.location=(-389,-37);bw.inputs[1].default_value=.39
   ln(alpha,bw.inputs[0])
   see=n.new('ShaderNodeBsdfTransparent');see.location=(270,517)
   s=n.new('ShaderNodeMixShader');s.location=(493,354)
   ln(bw.outputs[0],s.inputs[0]);ln(see.outputs[0],s.inputs[1]);ln(mixed.outputs[0],s.inputs[2]);ln(s.outputs[0],out.inputs[0])
  else:ln(mixed.outputs[0],out.inputs[0])
 materials[key]=m
 return m
for src,what in [
 ('island_tree_01',{'_LOD1':'tree_A'}),
 ('tree_small_02',{'_LOD1':'tree_B'}),
 ('shrub_02',{'_b_LOD1':'shrubB','_c_LOD1':'shrubC'}),
 ('shrub_01',{'_i_LOD1':'shrubL'})]:
 path=cache/src/(src+'.blend')
 with bpy.data.libraries.load(str(path),link=False) as (a,b):b.objects=[src+s for s in what]
 for ob in b.objects:
  bpy.context.scene.collection.objects.link(ob)
  key=what[ob.name[len(src):]]
  ms=ob.data.materials
  for j in range(len(ms)):ms[j]=shade(src,ms[j].name.split('.')[0])
  ob.name=key;ob.data.name=key;ob['source_url']='https://polyhaven.com/a/'+src
  ob['licence']='CC0'
  me=ob.data
  mx=ob.matrix_world.to_3x3().to_4x4()
  me.transform(mx);ob.matrix_world=Matrix.Identity(4)
  bpy.context.view_layer.update()
  minz=min(p[2] for p in ob.bound_box);maxz=max(p[2] for p in ob.bound_box)
  print(key,len(me.polygons),minz,maxz,flush=True)
  me.transform(Matrix.Scale(1/(maxz-minz),4)@Matrix.Translation((0,0,-minz-.021*(maxz-minz))))
  me.update();used.append(ob)
  ob.animation_data_clear();me.animation_data_clear()
bpy.data.orphans_purge(do_recursive=True)
print('Flora',len(used),len(bpy.data.images),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SRC/'plants.blend'),compress=True,relative_remap=False)

