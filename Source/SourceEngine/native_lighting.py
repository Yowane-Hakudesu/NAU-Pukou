"""Native Source material variant for evaluating VRAD static-prop radiance."""
from model_materials import *
def palettes():
 # Albedo only. Static props using this variant get vertex data from the BSP's VHV.
 table=np.zeros((SLOTS,32,3),'B')
 table[:len(RGB)]=np.clip(RGB[:,None,:],0,255)
 vtf(TEXTURES/'ramp',np.repeat(table,2,axis=0),compression=False,clamp=True,mip=False)
 def mat(name):
  vmt(TEXTURES/name,'VertexLitGeneric',{'$basetexture':'nau/'+name,'$nocull':1,'$model':1,'$surfaceprop':'concrete'})
 mat('ramp')
 for j,k in enumerate(['Deyi','Academy','College','Granite','OldGranite','Slate','Portal']):
  img=pbrbase(k).resize((1024,1024),Image.Resampling.LANCZOS)
  for q in range(3):
   name=WALL[j]+str(q)
   vtf(TEXTURES/name,img)
   mat(name)
if __name__=='__main__':init();palettes()
