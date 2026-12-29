"""Normal continuity, self-occlusion and locally sourced reflection probes."""
from kit import *
import model_materials as ramp
def glazing():
 # Probe photo sets are authored after a first pass in-game.
 # Keep the bootstrap reflection until all six faces are valid.
 for name,src in [('scene_jx','scene_2'),('scene_lane','scene_5'),('scene_hall','scene_3')]:
  out=ASSET/(name+'.vtf')
  if not out.exists():shutil.copy2(ASSET/(src+'.vtf'),out)
 for zone,probe in [('', 'scene_0'),('_jx','scene_jx')]:
  for k,alpha,gloss in [('window',.355,.275),('inner',.176,.087),('door',.22,.209),('roof',.43,.38)]:
   f='cg_'+k
   opt={'$basetexture':'nau/'+f,'$model':1,'$nocull':1,'$surfaceprop':'glass','$translucent':1,'$envmap':'nau/'+('scene_hall' if k=='inner' else probe),'$envmaptint':f'[{gloss*.926:.4f} {gloss:.4f} {gloss*1.034:.4f}]','$envmapsaturation':'[.79 .83 .88]'}
   # Base opacity remains in the original texture alpha.
   opt['$alpha']=round(alpha/{'window':.488,'inner':.202,'door':.255,'roof':.47}[k],4)
   vmt(ASSET/(f+zone),'UnlitGeneric',opt)
 for name,factor in [('n2_vglass',.212),('n2_vpaint',.042),('n2_vchrome',.146)]:
  vmt(ASSET/name,'UnlitGeneric',{'$basetexture':'nau/ramp','$nocull':1,'$model':1,'$surfaceprop':'metal' if name!='n2_vglass' else 'glass','$envmap':'nau/scene_lane','$envmaptint':f'[{factor*.925:.4f} {factor*.977:.4f} {factor:.4f}]','$envmapsaturation':'[.76 .79 .86]'})
def jx_glazing(m):
 m=m.astype('S46')
 for k in [b'cg_roof',b'cg_door',b'cg_inner',b'cg_window']:m[m==k]=k+b'_jx'
 return m
def normals(q,n,key,mask):
 # Smooth the rolled parts of the body; preserve the crease at the sill
 # and all boundaries with the rubber seals and plastic lamp mouldings.
 tri=q[mask]
 if not len(tri):return n
 src=n[mask].reshape(-1,3).copy()
 keys=np.column_stack([np.rint(tri.reshape(-1,3)*3424).astype('i'),np.repeat(key[mask],3)])
 groups=np.unique(keys,axis=0,return_inverse=True)[1].reshape(-1)
 order=np.argsort(groups)
 dest=src.copy()
 a=tri[:,[1,2,0]]-tri;b=tri[:,[2,0,1]]-tri
 w=np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1)).ravel().clip(.01,3.11)
 for ids in np.split(order,np.flatnonzero(np.diff(groups[order]))+1):
  if len(ids)<2:continue
  nb=src[ids];h=(nb@nb.T>.812)*w[ids][None,:]
  avg=h@nb;avg/=np.maximum(1.e-6,np.linalg.norm(avg,axis=1,keepdims=True))
  dest[ids]=avg
 out=n.copy()
 out[mask]=dest.reshape(-1,3,3)
 return out
def car(T,N,U,J):
 pos=T/16.;key=np.rint((1.-U[:,0,1])*ramp.SLOTS-.5).astype('i')
 assert key.min()>=0 and key.max()<len(KEYS)
 def use(s):return np.isin(key,[MATS[k]for k in s.split()])
 paint=use('CarRed CarWhite CarGold CarSilver CarBlack BusBlue')
 glass=use('CarScreen CarGlass ClearStudy GlazeAtrium DarkLens')
 chrome=use('Nickel WheelAlloy Headlight Zinc BrakeLens Alu LightWall')
 wheel=use('Tyre Sidewall WheelArch Grille Seal')
 J=J.astype('S46');J[paint]=b'n2_vpaint';J[glass]=b'n2_vglass';J[chrome]=b'n2_vchrome'
 n=normals(pos,N,key,paint|glass|chrome|wheel)
 # The fleet is instanced at different orientations. Keep diffuse fill
 # rotationally invariant, while allowing the reflection to turn in world space.
 tr=Shade(pos,V(.612,.313,.723))
 delta=pos.mean(1)[:,None,:]-pos
 x=pos+np.minimum(.211,.021/np.maximum(.01,np.linalg.norm(delta,axis=-1,keepdims=True)))*delta+N*.009
 ao=tr.ambient(x.reshape(-1,3),N.reshape(-1,3),steps=36,reach=1.383).reshape(-1,3)
 sky=np.sqrt(np.clip(.693+.441*n[:,:,2]+.137*np.clip(pos[:,:,2]-.38,-.4,1.),.209,1.2))
 shade=sky*(.58+.48*ao)*(.837+.163*np.clip(pos[:,:,2]*3.06,0.,1.))
 shade[glass]*=.795
 shade[use('ClearStudy GlazeAtrium')]*=.579
 shade[wheel]*=1.14
 shade[chrome]*=.931
 shade[use('RedLEDCar BrakeLens BlueSign EVPlate')]=.92+shade[use('RedLEDCar BrakeLens BlueSign EVPlate')]*.18
 assert np.isfinite(n).all() and np.isfinite(shade).all()
 return n,ramp.ramp_uv(key,shade),J
if __name__=='__main__':glazing()
