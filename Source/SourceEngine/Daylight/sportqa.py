from gymfront import *
from audit import *
from schoolqa import clear
def sports():
 g,b,e=context()
 def pic(q,k,v,t,d=.805):aim('g_'+k,q.where(v),q.where(t),d)
 def move(q,k,v,yaw,d,pitch=1.):view('g_'+k,q.where(v)+[0,0,67],pitch,q.yaw+yaw,d+1.18,d)
 def ck(q,key,x,y,u,v,z=.075):clear('g_'+key,q.where([x,y,z]),q.where([u,v,z]))
 pic(g,'sky',(31.26,-64.21,109.446),(1.055,-1.707,5.701),1.25)
 pic(g,'front',(48.781,-1.326,2.634),(37.81,3.876,7.619))
 pic(g,'south',(-3.31,-66.82,3.151),(-3.584,-56.081,5.011))
 pic(g,'entry',(43.11,EN+1.641,1.368),(35.51,EN+.381,2.422))
 pic(g,'inside',(34.216,EN-.448,1.623),(23.17,EN+1.483,2.696))
 pic(g,'east',(25.447,-19.886,1.635),(28.469,-8.712,2.747))
 pic(g,'racket',(TC-2.13,12.34,1.65),(TC,21.687,1.362))
 pic(g,'bench',(TC-2.886,-3.933,1.653),(TC+1.23,-10.731,.873))
 pic(g,'fit',(TC-1.277,-30.778,1.668),(TC+1.,-38.747,1.239))
 pic(g,'hall',(18.645,-17.527,1.618),(-4.116,-15.326,2.141))
 pic(b,'door',(30.713,-ENTRY,1.647),(19.505,-ENTRY+.37,1.541))
 pic(b,'tunnel',(22.243,-ENTRY,1.466),(19.7,-ENTRY+1.42,1.804))
 pic(b,'player',(17.617,-8.703,1.638),(6.449,-2.678,3.719),1.1)
 pic(b,'main',(-4.671,-7.913,1.641),(4.172,1.691,4.366))
 pic(b,'wood',(7.31,2.146,1.568),(10.901,.116,.379))
 pic(b,'score',(-15.161,-4.783,1.598),(-24.818,-.07,10.784))
 pic(b,'upper',(-18.68,26.213,10.466),(3.423,-.456,2.161))
 pic(b,'top',(0,-16.231,16.765),(0,-1.844,1.981))
 pic(b,'chair',(-9.815,9.185,1.638),(-10.31,13.873,2.432))
 pic(b,'step',(10.31,13.704,3.325),(10.31,19.131,4.492))
 pic(b,'turn',(10.31,17.487,5.046),(6.386,19.704,5.926))
 pic(b,'hoop',(8.924,-.911,1.652),(12.425,0,3.116))
 pic(e,'ceremony',(-21.683,-.13,1.643),(11.017,.225,4.498))
 pic(e,'event',(-21.181,-13.629,11.162),(3.542,.277,3.161))
 pic(e,'stage',(6.801,11.672,1.669),(13.943,.834,3.173))
 pic(e,'show',(10.959,4.518,2.509),(-10.882,-3.224,6.783))
 for side in [-1,1]:
  x=side*1.646
  ck(g,'east'+str(side),W+3.13,EN+x,25.381,EN+x)
  ck(g,'west'+str(side),-W-3.13,WN+x,-33.67,WN+x)
  ck(g,'north'+str(side),GX+x,D+3.19,GX+x,53.47)
  ck(g,'south'+str(side),GX+x,-D-3.19,GX+x,-56.061)
  for j,y in enumerate([EN,WN,AY-13.104,AY+13.104]):
   x=25.19 if side==1 else -34.114
   end=GX+side*(19.78 if j<2 else 20.196)
   ck(g,f'corner{side}_{j}',x,y,end,y)
   if j<2:
    ck(g,f'intogame{side}_{j}',end,y,end,GY+np.sign(y-GY)*9.655)
    ck(g,f'court{side}_{j}',end,GY+np.sign(y-GY)*9.655,GX,GY+np.sign(y-GY)*9.655)
   else:ck(g,f'intoassembly{side}_{j}',end,y,end,AY)
  x=side*12.425
  line('g_middle'+str(side),b.where([x,0,3.724]),b.where([x,0,2.113]),'empty',[[-3,-3,-3],[3,3,3]])
  for j in range(36):
   ang=2*pi*j/36
   o=b.where([x+.233*cos(ang),.233*sin(ang),3.05])
   line(f'g_ring{side}_{j}',o+[0,0,8],o-[0,0,11])
  line('g_board'+str(side),b.where([x,0,3.226]),b.where([x+side*.569,0,3.226]))
  for x in [-10.31,10.31]:
   for j in range(16):
    y=(10.834+.35225*(j+.5))*side;z=.27+(j//2)*.385-(.135 if j==0 else .1925)*(1-j%2)
    key=f'g_lower{x}_{side}_{j}'
    probe(key,b.where([x,y,z]),True,False)
    clear(key+'_head',b.where([x,y,z+.466]))
  for x in [-18.673,-6.386,6.386,18.673]:
   for j in range(30):
    y=(18.424+.3565*(j+.5))*side;z=3.812+(j//2)*.431-.2155*(1-j%2)
    key=f'g_upper{x}_{side}_{j}'
    probe(key,b.where([x,y,z]),True,False)
    clear(key+'_head',b.where([x,y,z+.496]))
  ck(b,f'bleachers{side}',-19.18,17.51*side,19.17,17.51*side,3.469)
  ck(e,'frontstage'+str(side),7.133,9.18*side,7.133,side*12.965)
  ck(e,'rows'+str(side),-20.947,side*.051,7.178,side*.051)
 for j,(x,y,u,v) in enumerate([(-34.38,-55.837,-34.38,54.311),(25.331,-55.78,25.331,54.328),(-34.41,54.099,25.444,54.099),(-34.246,-55.786,25.392,-55.786),(-34.418,-16.277,25.351,-16.277)]):
  ck(g,'concourse'+str(j),x,y,u,v)
 for j,y in enumerate([17.513,-11.,-37.89]):ck(g,'wing'+str(j),25.451,y,29.677,y)
 for j,y in enumerate([-16.045,-11.,-5.955]):
  x=TC+.354
  line('g_ping'+str(j),g.where([x+.5,y,1.238]),g.where([x+.5,y,.31]))
 line('g_net',g.where([TC,18.,1.433]),g.where([TC,21.,1.433]))
 w=art('arena')
 for i in range(5):
  q=b if i<3 else e
  for j,r in enumerate(chairs(w,i)):
   x,y,z=r[:3]
   line('g_chair%d_%d'%(i,j),q.where([x,y,z+.83]),q.where([x,y,z+.261]))
 move(g,'walkdoor',(W+4.691,EN+1.646,-.288),180,2.477)
 move(b,'walkcorner',(29.317,-ENTRY,.014),180,1.847)
 move(b,'walkcourt',(19.78,-ENTRY,.022),90,2.133)
 move(b,'walklow',(10.31,9.838,.022),90,1.528,3.1)
 move(b,'walkupper',(6.386,17.344,3.396),90,2.512,4.1)
 move(e,'walkstage',(7.078,-9.182,.07),0,1.052,0.)
 move(e,'walkrows',(-20.913,0,.042),0,3.084,1.5)
def quickfood():
 from diningqa import dining
 n=len(views)
 dining()
 views[n:]=[v for v in views[n:]if v[0]in ['f_gate','f_face','f_exitred','f_turn']]
