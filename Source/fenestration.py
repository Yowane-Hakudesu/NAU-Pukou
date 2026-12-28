"""Procedural distant room shader data. R interior luminance, G luminaires,
B reflectance modulation. No photographed interiors are used.
"""
from pathlib import Path
import numpy as np,random,cv2
def bake(root):
 out=root/'Textures'/'Glass'
 out.mkdir(exist_ok=True)
 T=256
 a=np.zeros((8*T,8*T,3),'uint8')
 rng=random.Random(9208);U=rng.uniform
 y,x=np.mgrid[:T,:T].astype('f')/T
 for row in range(8):
  for col in range(8):
   # each tile includes different positions of the sunblind, inside partition,
   # monitor, bookshelf, and panel lights. A 5 pixel border prevents bleed.
   p=U(.1,.9);q=U(.41,.86);light=U(.59,.96)
   X=(x-p);Y=(y-q)
   R=np.full_like(x,.39+U(-.12,.12))
   G=np.zeros_like(x)
   B=.32+.26*y+.118*np.sin(5.7*x+p*4.)
   def rect(x0,y0,w,h):
    return (abs(x-x0)<w/2)&(abs(y-y0)<h/2)
   # side wall and ceiling
   depth=U(.34,.8)
   back=np.maximum(abs(X)/max(p,1-p),abs(Y)/max(q,1-q))
   ceil=(y>q+(1-q)*depth+np.abs(x-.5)*.086)
   R[ceil]=.619
   R+=.13*(1.-back)
   R[x<.28*depth*p]*=.68
   R[x>.87+depth*.11]*=.75
   R*=U(.78,1.12)
   # lit translucent partition, framed with a dark vertical and a top rail
   if U(0,1)<.67:
    base=U(.11,.38);width=U(.13,.76);u=U(.22,.85)
    R[rect(u,.5,width,.54)]=U(.19,.79)
    R[rect(u-width/2,.5,.014,.54)]=.129
    R[rect(u+width/2,.5,.012,.54)]=.142
    R[rect(u,.77,width,.022)]=.187
    R[rect(u,.627,width,.011)]=.328
   if U(0,1)<.65:
    centre=U(-.08,1.18);wd=U(.31,.88);hg=U(.25,.62)
    R[rect(centre,.18,wd,hg*1.52)]=.239
    for k in range(4):
     y0=.19+hg*.16*k
     R[rect(centre,y0,wd,.021)]=.112
     for j in range(19):
      u=centre-wd*.48+j*wd*.051
      R[rect(u,y0+.051,wd*.046,U(.067,.1))]=U(.112,.38)
   # lamps, rows of tables, uprights
   gap=U(.032,.128)
   for j in range(2):
    Y0=q+(1.-q)*(.59+.3*j)
    for X0 in [p-.361,p+.366]:
     u=X0+j*.115*(X0-p)
     T0=rect(u,Y0,U(.14,.285),U(.009,.019));G[T0]=U(.68,.94);R[T0]=.968
     R+=.073*np.exp(-((x-u)*4)**2-((y-Y0)*22)**2)
   for j in range(3):
    u=U(-.12,1.04);w=U(.19,.61);h=U(.051,.202)
    R[rect(u,h,w,.029)]=U(.083,.342)
    R[rect(u+.07,h*.5,.025,h)]=.173
    if U(0.,1.)<.79:
     R[rect(u-.04,h+.085,.163,.13)]=U(.059,.259)
   for x0 in [U(-.23,.27),U(.69,1.32)]:R[abs(x-x0)<.016]*=.31
   # some rolled blinds and pleated curtains at the glass plane
   if U(0,1)<.51:
    mask=(y>U(.36,1.02))&(x>U(-.36,.48))
    alb=U(.56,.85)
    val=alb+.12*np.sin(y*286.3)+.04*np.sin(y*136)
    R[mask]=.46*R[mask]+val[mask]*.39
    G[mask]*=.29
    B[mask]=val[mask]
   if U(0,1)<.67:
    fac=U(.0,.47)
    mask=(x<fac+.016*y) if rng.random()<.5 else (x>1-fac+.012*y)
    val=.56+.082*np.sin(99*x+2.2*y)+.143*np.cos(72*x+y+.16*np.sin(y*7.))
    R[mask]=.18*R[mask]+val[mask]*.72;B[mask]=val[mask];G[mask]=0
   R*=np.clip(1.12-.49*np.exp(-y*9)-.13*np.exp(-(1.-x)*15),0,1)
   G=cv2.GaussianBlur(G,(3,3),.64)
   B+=R*.19
   R*=U(.63,1.08)
   field=np.stack([R,G,B],axis=2)
   tile=np.rint(np.clip(field,0,1)*255).astype('uint8')
   tile=np.pad(tile[5:-5,5:-5],((5,5),(5,5),(0,0)),mode='edge')
   a[row*T:(row+1)*T,col*T:(col+1)*T]=tile
 cv2.imwrite(str(out/'Opening_LightData_2K.png'),a[::-1,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,7])
if __name__=='__main__':bake(Path(__file__).resolve().parents[1])
