"""Weathered grey garden limestone. Physical scale in metres, sRGB + raw data.
No photography or non-repeatable fragments are needed to produce this set.
"""
import math,json
from pathlib import Path
import numpy as np
NAME='ZzYan'
SPEC=dict(label='润泽置石 · 岩隙与雨蚀',scan='Procedural / karst.py',metres=2.56,pixels=2048,roughness=.79,tint=[141,139,133],relief_metres=.024)
def material(dest):
 import cv2 as cv
 cv.setNumThreads(1)
 p=dest/NAME
 p.mkdir(exist_ok=True)
 table=dest/'materials.json'
 sets=json.loads(table.read_bytes())
 sets[NAME]=SPEC
 table.write_text(json.dumps(sets,ensure_ascii=False,indent=2),encoding='utf8')
 rng=np.random.default_rng(13073)
 n=SPEC['pixels']
 y,x=np.mgrid[:n,:n].astype('f')/n
 def write(ch,pixels):
  a=pixels if pixels.ndim==2 else pixels[:,:,::-1]
  assert cv.imwrite(str(p/(NAME+'_'+ch+'.png')),a,[cv.IMWRITE_PNG_COMPRESSION,4])
 def rand(w,h=None):
  h=h or w
  return cv.remap(rng.standard_normal((h,w),'f'),x*w,y*h,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
 def fbm(q,ratio=1,k=4):
  return sum((.61**i)*rand(q<<i,max(2,(q<<i)//ratio)) for i in range(k))
 def sat(a):return np.clip(a,0,1)
 def cellular(s,t):
  # Signed distances to the two closest centres. Their separation vanishes
  # along a fracture. The modular indexing makes this continuous across UVs.
  a=x*s+.127*fbm(9,2,5)
  b=y*t+.079*fbm(8,2,5)
  u=np.floor(a).astype('i');v=np.floor(b).astype('i')
  cx=rng.uniform(.17,.83,(t,s)).astype('f');cy=rng.uniform(.13,.87,(t,s)).astype('f')
  first=np.full_like(x,1.e7)
  nxt=first.copy()
  for j in [-1,0,1]:
   for i in [-1,0,1]:
    c=(u+i)%s;r=(v+j)%t
    dx=cx[r,c]+i-(a-u.astype('f'))
    dy=cy[r,c]+j-(b-v.astype('f'))
    d=dx*dx+dy*dy
    nxt=np.minimum(nxt,np.maximum(first,d))
    first=np.minimum(first,d)
  return np.sqrt(nxt)-np.sqrt(first)
 cleft=cellular(7,4)
 fault=cellular(16,13)
 grit=fbm(349,1,3);sand=fbm(87,1,4)
 pools=fbm(5)
 mineral=fbm(16,1,6)
 run=fbm(57,11,5)+.42*fbm(121,9,4)
 rain=sat(.31*run+.24*pools-.059*mineral-.09)
 line=np.abs(np.sin(math.pi*(7*y+.046*fbm(8,4,5)+.113*rand(3))))
 wide=np.exp(-cleft*8.4)
 narrow=np.exp(-cleft*63.)
 small=np.exp(-fault*39.)*sat(.48+.21*mineral-.16*run)
 bed=np.exp(-line*17.)*sat(.55+.28*pools)
 stain=rain*sat(.6+.49*rand(11,4))
 height=sat(.601+.067*pools+.046*mineral-.219*wide-.197*narrow-.122*small+.029*sand+.017*grit-.101*bed-.042*rain)
 depth=np.clip(.41*wide+.49*narrow+.337*small+.361*bed-.064*grit-.021*sand,0.,1.)
 tint=148.+9.*pools+11.7*mineral+9.4*sand+9.14*grit-38.*rain-17.*stain-71.*depth
 iron=sat(.49*rand(14)+.19*sand-.55)
 rgb=np.stack((tint+4.+iron*12,tint+2.-iron*2,tint-1.3-iron*16.-5.*stain),2)
 write('BaseColor',np.clip(rgb,17,235).astype('B'))
 write('Height',np.uint16(height*65535+.5))
 dx=(np.roll(height,1,1)-np.roll(height,-1,1))*(.018*n/(2*SPEC['metres']))
 dy=(np.roll(height,-1,0)-np.roll(height,1,0))*(.018*n/(2*SPEC['metres']))
 rgb=np.stack((dx,dy,np.ones_like(dx)),2)
 rgb/=np.linalg.norm(rgb,axis=2,keepdims=True)
 write('NormalGL',np.uint8(127.5*(rgb+1.)+.5))
 write('ORM',np.uint8(np.stack((sat(.988-.44*depth),sat(.802-.093*stain+.046*mineral+.044*grit),np.zeros_like(x)),2)*255.))
 print(NAME,n,'limestone')
if __name__=='__main__':material(Path(__file__).resolve().parents[1]/'Textures')


# Width and height of a parametric strip. Equal-width cells allow the Source
# atlas to preserve continuous irradiance over every curved surface.
DX,DY=7.68,3.23
NU,NV=56,27
def boulders():
 # x,y at centre, radii, exposed height, and offset above the surrounding turf.
 return [
 (-3.99,.28,.99,1.16,2.05,0.),(-2.82,.15,1.34,1.01,2.12,0.),
 (-1.05,.18,.92,1.46,1.995,0.),(.11,0.,.814,1.225,2.19,0.),
 (1.374,.19,.88,1.35,2.36,0.),(2.766,.08,1.14,1.20,1.97,0.),
 (3.81,.17,1.01,1.13,1.97,0.),(4.683,-.23,.77,.98,1.61,0.),
 (-3.041,-1.18,.91,.82,1.527,0.),(-1.649,-1.11,.753,.76,1.626,0.),
 (-.48,-1.037,.69,.591,1.17,0.),(.762,-1.221,.55,.765,1.84,0.),
 (2.61,-1.116,.828,.71,1.685,0.),(4.18,-1.136,.74,.743,1.131,0.),
 (-.772,-1.691,.984,.66,.609,0.),(-1.249,.482,1.496,.58,.613,1.495)]
def strip(i):
 # Eroded, rounded cuboids. A solution slot runs down the front, with
 # narrower cleavages in the horizontal bedding planes.
 x,y,rx,ry,h,base=boulders()[i]
 g=np.random.default_rng(1821+i)
 c=np.cos;s=np.sin
 a=np.arange(NU)[None,:]*(2*np.pi/NU)+np.pi/2
 t=np.arange(NV+1)[:,None]*np.pi/NV
 phase=g.uniform(.1,6.23)
 v=(1.-c(t))*.5
 v=.677*v+.323*t/np.pi
 rad=np.power(.0018+s(t),.461)
 rad[[0,-1]]=0.
 yaw=g.uniform(-.276,.289)
 r=1./(np.abs(c(a))**5+np.abs(s(a))**5)**.2
 w=a+phase+.137*v+.056*s(5*v+phase)
 r=r*(1.+.044*c(w*5+phase)+.064*s(w*3-2.*v)+.027*c(w*13.0+4.*v)+.015*s(21*a-6*v))
 r=r*(1.+.038*c(27.*v+.637*s(w*6)+phase)-.09*np.exp(-((v-.717-.043*c(2*w))/.03)**2))
 crack=(.17+.11*np.cos(7*v+phase))*np.clip(s(6.*a+phase+.87*s(4*v)),.0,1.)**11
 notch=np.exp(-((np.sin(a-1.54+g.uniform(-.469,.451))+.108*c(9*v+phase))/.233)**2)
 cave=notch*np.exp(-((v-g.uniform(.29,.65))/.29)**4)
 r=rad*r*np.maximum(.21,1.-crack-.604*cave+.016*g.standard_normal((NV+1,NU)))
 u=r*rx*c(a)
 w=r*ry*s(a)
 px=x+u*c(yaw)-w*s(yaw)+g.uniform(-.22,.22)*(v-.5)
 py=y-232.74+u*s(yaw)+w*c(yaw)+g.uniform(-.13,.18)*(v-.5)
 z=1.376+base+h*v+rad*(.052*s(5*a+v*2.65+phase)+.037*s(2*a+phase)+.023*g.standard_normal(u.shape))
 # A single vertex caps each pole on the print, without a pinhole.
 return np.stack((px,py,z),-1)
def build(frame,group):
 from geom import Mesh
 with Mesh('润泽广场 · 灰岩叠石与溶沟',group,frame,smooth=True) as m:
  for i,info in enumerate(boulders()):
   root=len(m.v)
   p=strip(i)
   m.v.append(p[0,0]);m.v.extend(p[1:-1].reshape(-1,3));m.v.append(p[-1,0])
   def at(k,j):
    if j==0:return root
    if j==NV:return root+1+NU*(NV-1)
    return root+1+(j-1)*NU+k%NU
   for j in range(NV):
    for k in range(NU):
     q=[(k,j),(k+1,j),(k+1,j+1),(k,j+1)]
     if j==0:q=q[1:]
     elif j+1==NV:q=q[:3]
     uv=[(DX*(i%4+.004+.992*a/NU),DY*(i//4+.008+.984*b/NV))for a,b in q]
     m.idx(NAME,*(at(a,b) for a,b in q),uv=uv)

