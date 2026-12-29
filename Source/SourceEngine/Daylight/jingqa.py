"""Garry's Mod QA for each listed room, the cafe street, alleys and halls."""
from audit import *
import jxplan as jp,jingxiu as jx,jaud,jclass,jlabs
FEET=[[-16,-16,0],[16,16,72]]
def jing():
 H=jp.H
 g=jp.base()
 def see(k,p,q,t=.894):aim('jx_'+k,g.where(p),g.where(q),t)
 def walk(k,p,a,t,pitch=1):view('jx_'+k,g.where(p)+V(0,0,67),pitch,A+a,t+1.141,t)
 see('whole',[-85.796,53.311,46.032],[-7.238,5.887,7.173],1.548)
 see('high',[45.844,-19.935,78.92],[-1.39,7.926,6.111])
 see('arcade',[-25.456,34.822,1.501],[-25.134,17.631,1.286])
 see('street',[-27.033,30.927,1.512],[-26.439,14.09,1.151])
 see('lake',[-24.968,22.319,1.519],[-36.426,9.781,1.986])
 see('cafe',[-25.463,20.509,1.517],[-19.932,18.996,1.684])
 see('door',[-22.778,20.111,1.559],[-18.477,18.676,1.542])
 see('cafein',[-18.137,17.825,1.661],[-15.773,21.57,1.587])
 see('counter',[-15.472,18.345,1.641],[-15.437,22.911,1.741])
 see('sign',[-24.921,15.559,1.623],[-23.334,12.228,2.641])
 see('courtyard',[-24.781,8.317,1.501],[-16.417,2.03,1.43])
 see('soffit',[-20.862,1.861,1.445],[-12.497,-7.826,2.467])
 see('rise',[-17.321,-7.926,1.411],[-13.825,-12.521,1.408])
 see('under',[-17.141,1.664,1.521],[19.811,1.899,1.627])
 see('east',[26.32,17.662,1.522],[19.009,34.621,6.888])
 see('junction',[25.982,31.371,1.673],[32.701,31.662,3.674])
 see('annex',[-29.913,50.279,2.734],[-14.956,56.581,4.986])
 see('upperlink',[-11.283,10.826,H+1.651],[-11.15,-5.014,6.169])
 see('upperend',[-9.165,11.117,H+1.657],[-11.746,6.052,H+1.618])
 see('patio',[10.994,-11.019,3*H+1.611],[-11.277,10.359,3*H+1.337])
 see('roof',[-17.467,47.887,28.123],[-.641,31.07,18.411])
 walk('arrive',[-25.463,36.,-.086],-90,4.997)
 walk('drink',[-26.901,jp.OFFSET+jp.L,-.089],0,2.191)
 walk('cross',[-25.223,1.851,-.076],0,10.459)
 walk('studio',[-13.842,-8.362,-.17],-90,1.655)
 walk('travel',[-11.007,10.696,H],-90,4.195)
 walk('linkhall',[-11.964,jaud.ENTRY,H],0,2.08)
 walk('courtn',[jp.AX-7.955,10.636,H],90,4.924)
 walk('annex2',[-9.211,49.237,2*H],90,.579)
 walk('annexturn',[-9.211,52.017,2*H],0,.635)
 walk('annexdoor',[-5.539,jp.HALLY-jaud.ENTRY,2*H],180,1.557)
 line('jx_link_north',g.where([jp.AX-7.955,10.631,H+.083]),g.where([jp.AX-7.955,36.073,H+.083]),'empty',FEET)
 line('jx_gymdoors',g.where([-13.851,-10.181,.141]),g.where([-13.851,-14.736,.141]),'empty',FEET)
 see('westdoor',[-15.327,-6.331,1.269],[-13.649,-12.064,1.532])
 for s in [-1.,1.]:
  for f in [1,2,3]:
   x=s*11.236;z=H*f
   line(f'jx_overwalk{f}_{s}',g.where([x,-11.01,z+.06]),g.where([x,10.912,z+.06]),'empty',FEET)
   for k in range(18):probe(f'jx_bridge{f}_{s}_{k}',g.where([x,-10.782+1.27*k,z]))
 line('jx_west',g.where([-25.383,2.017,.23]),g.where([26.42,2.017,.23]),'empty',FEET)
 for i,(x,y,sh)in enumerate(jx.brew.TABLES):
  h=y+jp.OFFSET-10.451
  line('jx_table'+str(i),g.where([x+.281,h+.331,.953]),g.where([x+.281,h+.331,.414]))
  for s in (-1,1):
   for t in (-1,1):
    x0=x+t*.329;v=h+s*.93
    line('jx_seat'+str((i,s,t)),g.where([x0,v,1.258]),g.where([x0,v,.112]))
 for w in (1,-1):
  u=jp.panel(w)
  nm='jc'+str(w)+'_'
  def look(k,p,q):aim(nm+k,u.where(p),u.where(q),.89)
  def test(k,p,a,d,angle=1.):view(nm+k,u.where(p)+V(0,0,67),angle,u.yaw+a,d+1.017,d)
  f=jx.ST
  for i in range(5):
   z=H*i
   for s in [-1,1]:
    x=s*7.948
    line(nm+'length'+str((i,s)),u.where([x,1.257,z+.082]),u.where([x,37.036,z+.082]),'empty',FEET)
    for y in [13.144,25.32]:
     line(nm+'cross'+str((i,s,y)),u.where([x,y,z+.072]),u.where([0.,y,z+.072]),'empty',FEET)
    for k in range(6):probe(nm+'area'+str((i,s,k)),u.where([x,1.836+6.861*k,z]))
   if i==4:continue
   for s in [-1,1]:
    for k in range(f.n):
     x=f.x+s*f.w*.25;y=f.y0+f.d*(k+.5)
     h=z+(k+1)*f.z
     if s>0:y=f.y1-f.d*(k+.5);h+=H*.5
     probe(nm+'step'+str((i,s,k)),u.where([x,y,h]),True,False)
     line(nm+'head'+str((i,s,k)),u.where([x,y,h+.414]),u.where([x,y,h+.442]),'empty',FEET)
   line(nm+'turn'+str(i),u.where([f.ascent,f.y1+1.046,z+H*.5+.073]),u.where([f.descent,f.y1+1.046,z+H*.5+.073]),'empty',FEET)
  look('foyer',[7.778,12.718,1.647],[1.179,17.615,1.987])
  look('lane',[-7.872,2.115,H+1.651],[-7.947,21.418,H+1.624])
  look('steps',[f.ascent,14.223,1.615],[f.ascent,21.832,3.278])
  look('stairs',[f.descent,21.601,H*1.5+1.617],[f.descent,15.39,H*2+1.64])
  look('fromtop',[-4.31,24.903,H*4+1.652],[-1.789,16.448,H*2.486])
  test('up',[f.ascent,f.y0-1.518,0],90,1.245,-9.)
  test('back',[f.descent,f.y1+1.091,H*.5],-90,1.223,-8.)
  test('down',[f.descent,f.y0-1.208,4*H],90,1.222,21.)
  test('return',[f.ascent,f.y1+1.192,3.5*H],-90,1.205,18.)
  test('span',[-7.956,1.03,H*2],90,6.927)
 for w,f,j,n,num,u in jp.rooms():
  tag='jr'+str(w)+'-'+str(f)+'-'+str(j)+'_'
  def snap(k,p,q):aim(tag+k,u.where(p),u.where(q),1.141)
  def move(k,p,a,d,pitch=1.):view(tag+k,u.where(p)+V(0,0,67),pitch,u.yaw+a,d+1.204,d)
  def moveable(k,p,b):line(tag+k,u.where(p),u.where(b),'empty',FEET)
  if n=='C':
   moveable('drink',[-6.319,0,.075],[6.977,0,.075]);continue
  lecture=isinstance(n,int)and n>0
  for s in (-1,1):
   y=(5.32 if s<0 else 5.067)*s
   h=.287 if lecture else .076
   moveable('entry'+str(s),[7.098,y,h],[4.177,y,h])
   # Window panes face into the hall. Test collision, not just opacity.
   x=jp.W*s
   line(tag+'window'+str(s),u.where([x-.656,0.,2.039]),u.where([x+.658,0.,2.039]))
   for xx in [-1.,1.]:probe(tag+'threshold'+str((s,xx)),u.where([jp.W+.833*xx,y,.158 if lecture and xx<0 and s<0 else 0]),False,False)
  if lecture:
   ixs=[-2.57,2.57]if num>=170 else [-2.102,2.096]
   for x in ixs:moveable('aisle'+str(x),[x,-5.27,.281],[x,5.011,.281])
   for idx,(i,k,ii,x,y,z,d) in enumerate(jclass.layout(num)):
    if idx%11!=0:continue
    z=jclass.rise(y)
    line(tag+'table'+str(idx),u.where([x,y,z+.853]),u.where([x,y,z+.59]))
    line(tag+'seat'+str(idx),u.where([x+.199,y-.396,z+.61]),u.where([x+.199,y-.396,z+.194]))
  elif isinstance(n,int):
   for x in [-1.964,1.964]:moveable('aisle'+str(x),[x,-5.27,.057],[x,5.011,.057])
   for k,(x,y,m,c) in enumerate(jlabs.labs(num)):
    if k%3:continue
    x+=(c*.5-.5)*m
    line(tag+'screen'+str(k),u.where([x,y-.124,1.032]),u.where([x,y+.323,1.032]))
    line(tag+'seat'+str(k),u.where([x,y-.414,.837]),u.where([x,y-.414,.214]))
  if n==101 and w==1:
   snap('photo',[-3.297,-4.483,1.542],[-1.496,5.648,1.318])
   snap('pencil',[-3.435,-4.511,1.399],[-3.481,-4.107,1.018])
   snap('teaching',[-2.069,-5.439,1.815],[-.926,5.538,1.536])
   snap('light',[2.096,-2.827,1.822],[.49,6.219,2.132])
   snap('podium',[1.55,5.197,1.625],[-.86,-4.206,1.177])
   snap('plaque',[7.451,3.11,1.641],[5.613,5.077,2.04])
   move('enter',[7.345,5.117,0],180,1.039)
   move('through',[-2.133,-5.342,.362],90,1.966)
  if n==104 and w==1:
   snap('lecture',[2.552,-5.516,1.793],[.379,4.799,1.438])
   move('rearentry',[7.221,-5.319,0],180,1.178)
   move('large',[2.568,-5.352,.362],90,2.022)
  if n in [-205,-206]:move('pcback',[7.383,-5.32,0],180,1.076)
  if n in [-206,-209,-401]:
   snap('lab',[-1.964,-5.381,1.639],[.324,5.551,1.568])
   move('labwalk',[1.97,-5.33,0],90,1.991)
  if n=='G':move('studio',[7.207,-5.311,0],180,.866)
  if n in ['T','G']or(n=='R'and f==2 and w==1):
   snap('public',[3.971,5.185,1.618],[.786,.097,1.266])
 for i,cap,u in jaud.halls():
  tag='jm'+str(i)+'_'
  for j in range(16):
   y=jaud.stripe(j);z=j*jaud.RISE
   for k,x in enumerate(jaud.seats(j,cap)):
    line(tag+'c'+str((j,k)),u.where([x,y,z+.729]),u.where([x,y,z+.208]))
   for x in [-8.117,-3.243,3.243,8.117]:
    probe(tag+'step'+str((j,x)),u.where([x,y,z]),True,False)
  for s in [-1,1]:
   line(tag+'door'+str(s),u.where([10.644*s,jaud.ENTRY,.072]),u.where([7.044*s,jaud.ENTRY,.072]),'empty',FEET)
  aim(tag+'front',u.where([4.261,7.27,2.039]),u.where([.046,-4.687,1.937]),1.142)
  aim(tag+'rear',u.where([-3.211,-8.782,3.787]),u.where([.412,7.067,2.639]),1.161)
  aim(tag+'entry',u.where([8.374,5.699,1.654]),u.where([1.611,3.987,1.42]),.965)
  view(tag+'climb',u.where([3.26,5.646,.063])+V(0,0,64),-6.,u.yaw-90,4.115,2.836)
  view(tag+'descent',u.where([-3.26,-8.603,.063+15*jaud.RISE])+V(0,0,64),8.,u.yaw+90,4.108,2.892)
def m2quick():
 from diningqa import wingtest
 from runqa import stations
 k=len(views)
 wingtest();stations()
 sample=['m_frame','m_run','m_land','m_side','m_front','m_slats','y_door','y_turn']
 views[k:]=[v for v in views[k:]if v[0]in sample or v[-1]]
