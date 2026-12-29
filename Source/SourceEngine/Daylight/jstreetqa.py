"""The original lakeside lane, both sidewalks and the coffee entrance."""
from audit import *
import jingqa,jxplan as jp,jstreet as jsr
def coffee():
 a=len(views)
 jingqa.jing()
 views[a:]=[v for v in views[a:]if v[0].startswith(('jx_',))]
 g=jp.base()
 def pos(x,y):
  q=g.where([x,y,0])
  q[2]=terrain2.ground(q[:2])
  return q
 def route(name,q,p):
  w=p-q
  t=math.hypot(*w[:2])/200.+.082
  view('js_run_'+name,q+[0.,0.,68.46],3.,degrees(math.atan2(w[1],w[0])),t+1.014,t)
 ys=np.arange(-75.,76.,.315)
 for i,(x,y)in enumerate(zip(jsr.axis(ys),ys)):
  for n,d in enumerate([-1.456,0.,1.456]):
   k=f'js_{i}_{n}_'
   q=pos(x+d,y)
   probe(k+'floor',q,False,False)
   line(k+'walk',q+[0,0,12],q+[0,0,13],'empty',jingqa.FEET)
   if not n==1:continue
   line(k+'wide',q+[0,0,15],q+[0,0,16],'empty',[[-54,-54,0],[54,54,118]])
 knots=[-75.,-53.,-37.,-8.,15.8,35.,56.,75.96]
 for i,(y,t)in enumerate(zip(knots,knots[1:])):
  p=pos(jsr.axis(y),y);q=pos(jsr.axis(t),t)
  route(f'up{i}',p,q);route(f'down{i}',q,p)
 for i,(x,y,t)in enumerate([(-25.45,36,5),(-21.944,13.39,24.149)]):
  p=pos(x,y);q=pos(x,t)
  route(f'side{i}',p,q);route(f'back{i}',q,p)
 for i,(s,t,y)in enumerate([(-29.1,25.267,1.235),(-31.,-15.,jp.OFFSET+jp.L),(25.267,-29.1,1.235)]):
  route(f'link{i}',pos(s,y),pos(t,y))
 # The terrain below the boardwalk is submerged. Start on its deck.
 pa=g.where([-43.114,-2.185,-.217]);pb=pos(-28.766,3.909)
 route('fromdeck',pa,pb);route('todeck',pb,pa)
 for i,x0 in enumerate(np.arange(-43.5,-29.4,.234)):
  y0=-2.185+(x0+43.114)*.4247
  p=g.where([x0,y0,-.207])
  line(f'js_board{i}',p+[0,0,16],p-[0,0,12],'floor')
  line(f'js_post{i}',p+[0,0,12],p+[0,0,13],'empty',jingqa.FEET)
 for i,y0 in enumerate(np.arange(13.25,24.233,.192)):
  p=g.where([-21.944,y0,-.069])
  line(f'js_cover{i}',p+[0,0,7],p+[0,0,8],'empty',jingqa.FEET)
 for i,(x0,y0,dx,dy)in enumerate([(-37.138,.315,-30.117,3.665),(-30.22,4.236,-41.341,-1.222),(-32.962,7.784,-32.174,3.352)]):
  aim('js_boards'+str(i),g.where([x0,y0,1.447]),g.where([dx,dy,1.167]),1.)
 for k,p,q in [
  ('lake',[-33.16,3.255,1.571],[-21.84,18.44,2.945]),
  ('whole',[-50.,39.72,29.55],[-23.43,2.21,1.25]),
  ('south',[-27.66,-8.46,1.568],[-28.41,19.773,1.147]),
  ('north',[-30.74,35.781,1.567],[-27.87,12.56,1.156]),
  ('sign',[-25.011,10.152,1.61],[-22.672,15.48,2.132]),
  ('rail',[-27.363,14.11,1.503],[-31.643,2.531,1.093]),
  ('bend',[-24.922,-60.417,1.52],[-26.256,-30.881,1.1]),
  ('link',[-31.061,70.586,1.671],[-32.934,96.641,1.277]),
  ('approach',[-30.104,12.49,1.624],[-20.819,19.185,1.671])]:
  aim('js_'+k,g.where(p),g.where(q),.989)

def roadquick():
 from brookqa import brooktest
 start=len(views)
 coffee();brooktest()
 keep=['js_run_'+k for k in ['side1','back1','link0','link2','fromdeck','todeck']]
 keep+=['bk_run_'+k for k in ['ry10','ryturn','ryreturn','ryhome']]
 views[start:]=[v for v in views[start:] if not v[5] or v[0] in keep]
