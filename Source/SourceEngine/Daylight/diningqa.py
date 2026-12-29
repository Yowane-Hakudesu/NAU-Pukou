from audit import *
from food import *
from schoolqa import clear,stairtest
def dining():
 g=Geo('',xyz(SITE),ANGLE)
 def P(x,y,z=0.):return g.where([x,y,z])
 def pic(k,v,t,d=.818):aim('f_'+k,g.where(v),g.where(t),d)
 def move(k,v,yaw,d,pitch=1.):view('f_'+k,g.where(v)+[0,0,67],pitch,g.yaw+yaw,d+1.15,d)
 pic('air',(17.,-71.613,45.3),(-2.741,.473,3.743),1.57)
 pic('gate',(1.371,-39.221,1.254),(5.802,-26.035,4.996))
 pic('face',(-7.734,-36.817,1.243),(6.917,-25.613,4.965))
 pic('above',(31.64,-27.038,15.271),(-6.148,-14.3,6.522))
 pic('door',(C+1.368,-32.083,1.24),(C+1.368,-24.,1.917))
 pic('inside',(2.836,-25.652,1.644),(4.317,-16.74,2.716),1.3)
 pic('stair',(-1.142,-23.906,1.633),(-6.964,-15.492,3.171))
 pic('below',(SX,SY-1.872,1.638),(SX+1.74,SY1,3.246))
 pic('viewback',(3.513,-14.271,1.632),(1.163,-26.084,3.836))
 pic('balcony',(3.421,-16.697,H+1.656),(-5.365,-19.876,HALF+.419))
 pic('farm',(6.127,-10.104,1.644),(16.147,-3.581,1.153))
 pic('seats',(4.119,-.38,1.628),(-1.8,5.316,.971))
 pic('hall',(4.136,-6.425,1.656),(3.391,22.035,1.871))
 pic('food',(-13.181,2.119,1.656),(-20.083,3.292,1.967))
 pic('teller',(1.681,20.461,1.616),(1.499,24.419,1.927))
 pic('back',(EXITX,34.114,1.342),(EXITX,26.927,2.798))
 pic('rearsteps',(19.686,13.871,1.654),(21.43,20.141,3.546))
 pic('third',(4.166,-8.014,2*H+1.649),(8.,17.834,2*H+1.16))
 move('walkin',(C+1.368,-31.334,-.387),90,2.447)
 move('up',(SX,SY-.965,.034),90,1.272)
 move('turn',(SX,SY1,HALF+.035),0,1.5)
 move('exitred',(SX1+1.293,SY1,H+.051),90,1.531)
 move('tothird',(BACKSTAIR.ascent,BACKSTAIR.y0-.903,H+.039),90,1.252)
 move('turnthird',(BACKSTAIR.descent,BACKSTAIR.y1+1.017,H+HALF+.023),-90,1.31)
 move('backexit',(EXITX,26.68,.032),90,1.225)
 for sgn in (-1.,1.):
  x=C+1.368*sgn
  clear('d_front'+str(sgn),P(x,-29.661,.073),P(x,-20.541,.073))
  for i in range(3):
   t=(1-i*.0)
   r=RADIUS+1.414-i*.388
   y=CY-math.sqrt((r-.169)**2-(x-C)**2)
   probe(f'd_entry{sgn}_{i}',P(x,y,-.001-.133*(2-i)),True,False)
  for x in [C+sgn*3.768,C+sgn*1.09]:
   line('d_glass'+str(x),P(x,-29.41,3.426),P(x,-25.041,3.426))
 stairtest('d_big',g,SX,SY,SY+RUN,0,HALF,14,3.43)
 clear('d_turn',P(SX,SY1,HALF+.069),P(SX+.978,SY1,HALF+.069))
 for i in range(14):
  x=SX+1.715+(i+.5)*TREAD
  z=HALF+(i+1)*HALF/N
  probe('d_secondfloor'+str(i),P(x,SY1,z),True,False)
  clear('d_secondhead'+str(i),P(x,SY1,z+min(2,N-1-i)*HALF/N+.068))
 clear('d_secondexit',P(SX1,SY1,H+.093),P(SX1+1.293,SY1,H+.093))
 clear('d_turnout',P(SX1+1.293,SY1,H+.093),P(SX1+1.293,SY1+5.973,H+.093))
 f=BACKSTAIR
 for j in range(2):
  stairtest('d_rise'+str(j),g,f.ascent,f.y0,f.y1,j*H,j*H+HALF,f.n,2)
  stairtest('d_drop'+str(j),g,f.descent,f.y1,f.y0,j*H+HALF,(j+1)*H,f.n,2)
 for j in range(3):
  z=j*H
  for k,(x,y,v)in enumerate(seating(j)):
   line(f'desk_{j}_{k}',P(x,y,v+1.24),P(x,y,v+.62))
   for xx in [-.428,.428]:
    for yy in [-.661,.661]:
     line(f'seat_{j}_{k}_{xx}_{yy}',P(x+xx,y+yy,v+.96),P(x+xx,y+yy,v+.24))
  for k in range(8):
   x=-16.726+4.556*k
   line(f'd_counter{j}_{k}',P(x,22.36,z+.62),P(x,23.732,z+.62))
  clear('d_aisle'+str(j),P(4.191,(-25.196 if not j else -10.347),z+.061),P(4.191,21.444,z+.061))
  clear('d_cross'+str(j),P(-17.711,20.779,z+.061),P(15.362,20.779,z+.061))
  clear('d_choice'+str(j),P(4.191,15.77,z+.061),P(21.011,15.77,z+.061))
  for l in range(10):probe(f'd_main{j}_{l}',P(4.211,-9.33+l*3.17,z))
 clear('d_out',P(EXITX,26.579,.074),P(EXITX,31.2,.074))

def wingtest():
 import meihua as mh
 g=Geo('c',xyz(SITE),ANGLE);loc=g.where
 def see(k,p,q):aim('m_'+k,loc(p),loc(q),1.)
 def walk(k,p,d,a=90,pitch=-4):view('m_'+k,loc(p)+V(0,0,67),pitch,ANGLE+a,d+1.,d)
 X=mh.XX
 Y=mh.START
 mid=(mh.Y1+mh.Y2)*.5
 see('frame',[-12.261,-49.624,1.392],[6.414,-26.218,4.469])
 see('front',[-4.338,-48.311,1.268],[9.848,-26.73,4.116])
 see('slats',[7.187,-38.001,1.252],[15.214,-25.018,6.199])
 see('side',[7.451,-40.142,1.257],[23.851,-32.682,5.601])
 see('run',[X-.026,Y-3.94,1.266],[X,Y+5.,3.644])
 see('two',[X+.006,mid,6.22],[24.06,mid,6.074])
 see('land',[X-.136,mid-.522,H+1.645],[X,mh.YEND,10.066])
 see('lookdown',[X,mh.Y2+2.301,H+3.166],[X,Y-.129,1.217])
 see('three',[X,mh.YEND+.101,2*H+1.632],[X,-14.832,2*H+1.553])
 see('roofs',[-1.74,-68.,35.621],[2.21,-20.,6.1])
 for j,(a,b,z,w) in enumerate(mh.spans()):
  for k in range(mh.RISE):
   i=X+(.483 if k%2 else -.483)
   y=a+(k+.5)*mh.D;h=z+(k+1)*(w-z)/mh.RISE
   probe(f'm_tread{j}_{k}',loc([i,y,h]),True,False)
   line(f'm_head{j}_{k}',loc([i,y,h+.412]),loc([i,y,h+.44]),'empty',[[-16,-16,0],[16,16,72]])
   for s in [-1,1]:
    if k%4==1:line(f'm_glass{j}_{k}_{s}',loc([i,y,h+1.337]),loc([X+s*1.748,y,h+1.337]))
  walk('climb'+str(j),[X,a-1.393,z],2.068)
  walk('down'+str(j),[X,b+.917,w],2.019,-90,19)
 for j,h in enumerate([mh.LOW,H,H*2]):
  y=[Y-.939,mid,mh.YEND+.887][j]
  for k in [-.484,0.,.484]:probe(f'm_depth{j}_{k}',loc([X+k,y,h]))
 line('m_exit2',loc([X,mid,H+.077]),loc([24.438,mid,H+.077]),'empty',[[-16,-16,0],[16,16,72]])
 line('m_exit3',loc([X,mh.YEND+.511,2*H+.063]),loc([X,-19.811,2*H+.063]),'empty',[[-16,-16,0],[16,16,72]])
 line('m_link2',loc([23.52,mid,H+.083]),loc([23.52,-19.041,H+.083]),'empty',[[-16,-16,0],[16,16,72]])
 walk('landing2',[X,mid,H],.857,0,0)
 walk('landing3',[X,mh.YEND+.057,H*2],1.184)
 walk('link',[23.21,mid,H],2.985)
 walk('entrance',[X,Y-3.988,-.393],1.217)
 walk('whole',[X,Y-3.45,-.392],4.893,90,-17)
 walk('wholeback',[X,mh.YEND+2.88,2*H],4.953,-90,19)
 for s in [-1,1]:
  walk('outside'+str(s),[X+.448*s,Y-3.24,-.392],4.891,90,-13)
  walk('inside'+str(s),[X+.448*s,mh.YEND+2.66,2*H],4.903,-90,17)
 for i in range(17):
  if 5<=i<=9:continue
  x=-11.697;y=-25.898-i*1.077
  line('m_pillar'+str(i),loc([x+.62,y,-.141]),loc([x-.61,y,-.141]))
 for i,y in enumerate(np.arange(-43.53,-30.,.277)):
  for s in [-1,1]:probe('m_entrycarpet'+str((i,s)),loc([C+1.368*s,y,-.4]),False)
