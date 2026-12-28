"""HDR panorama normalization and a band-limited wind-driven lake spectrum."""
from campus_io import *
import cv2 as cv
cv.setNumThreads(1)
def atmos():
 # ID, source, sky multiplier, direct sun azimuth from +X towards +Z, elevation,
 # sun radiance (a separate directional light), RGB in sRGB, night fraction.
 catalog=[
 ('day','kloofendal_38d_partly',1.48,82,37.9,3.78,[1,.931,.831],0.0),
 ('dusk','qwantani_sunset',.36,173,6.2,1.72,[1,.633,.346],.47),
 ('night','qwantani_moon_noon',.145,-122,60.7,.124,[.586,.741,1.],1.0),
 ('rain','kloofendal_overcast',.30,101,23.2,.127,[.899,.936,1.],.27),
 ('clear','kloofendal_43d_clear',1.35,130,43.,4.31,[1.,.939,.843],0.0),
 ('blue','qwantani_dusk_2',.141,167,15.9,.19,[1.,.693,.534],.842)]
 doc={}
 for name,p,e,az,alt,energy,rgb,night in catalog:
  path=next((TEX/'Sky').glob(p+'*.hdr'))
  f=cv.imread(str(path),cv.IMREAD_UNCHANGED)[:,:,::-1].copy()
  assert f.shape==(2048,4096,3)
  y,x=np.unravel_index(np.argmax(f.mean(axis=2)),f.shape[:2])
  sun_u=float(x/4096)
  if name=='night':
   f*=np.array([.63,.824,1.],'f')
  peak=f.max(axis=-1)
  # Separate sun energy from the radiance cache to avoid double lighting.
  # Soft shoulder preserves unbounded sky values up to a linear value of 30.
  f*=np.minimum(1.,(8.+22.*(1.-np.exp(-np.maximum(peak-8.,0.)/22.)))/np.maximum(peak,.001))[:,:,None]
  # Ground hemisphere has lower luminance. Feather the horizon over 8 degrees.
  blend=np.clip(np.linspace(-1024,1024,2048,dtype='f')/94.-.07,0.,1.)[:,None,None]
  f=f*(1.-blend)+np.array([.094,.11,.111],'f')*(.42 if name=='night' else 1.)*blend
  file='sky_'+name+'.half'
  f.astype('<f2').tofile(OUT/file)
  doc[name]=dict(file=file,energy=e,az=az,alt=alt,sun=energy,color=rgb,night=night,u=sun_u,src=path.name)
  print(name,sun_u)
 put_data('skies.json',doc)
def wave(n=1024):
 # Periodic, directional spectrum in lake coordinates. Slopes retain capillary
 # detail at grazing angles. Different wavelengths are advected in the shader.
 rng=np.random.default_rng(5701)
 def band(center,spread,angle,power):
  X,Y=np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)
  R=np.hypot(X,Y)
  wind=(X*np.cos(angle)+Y*np.sin(angle))/np.maximum(1.,R)
  spectrum=np.exp(-.5*(np.log((R+.001)/center)/spread)**2)
  amplitude=spectrum*(.116+.884*np.abs(wind)**power)/np.maximum(1.,R*R)
  F=np.fft.fft2(rng.normal(size=(n,n)))*amplitude
  x=np.fft.ifft2(F*1j*X).real
  y=np.fft.ifft2(F*1j*Y).real
  return np.dstack([x,y])/np.sqrt(np.mean(x*x+y*y))
 a=band(16,.73,.37,2.)+band(41,.63,-.525,3.)*.38+band(118,.51,.18,2.)*.148
 b=band(28,.67,-.51,3.6)+band(95,.42,.87,3.)*.31
 data=(np.clip(np.dstack((a,b))*.18+.5,0.,1.)*255+.5).astype('u1')
 Image.fromarray(data).save(OUT/'waves.png')
 # De-correlated surface modulation at metre and regional scales.
 mats=[]
 for freq in (5,13,59,177):
  m=rng.random((freq,freq))
  m=np.tile(m,(3,3))
  m=cv.resize(m,(3*n,3*n),interpolation=cv.INTER_CUBIC)[n:2*n,n:2*n]
  mats.append((np.clip(m,0.,1.)*255+.5).astype('u1'))
 Image.fromarray(np.stack(mats,axis=2)).save(OUT/'detail.png')
if __name__=='__main__':
 if not sys.argv[1:] or 'sky'in sys.argv:atmos()
 if not sys.argv[1:] or 'wave'in sys.argv:wave()

