"""Repeatable release checks. Does not enter the addon."""
from audit import *
from areas import hall,north,stations,fieldgates,school,dining,wingtest,sports,extras,flighttest,fieldviews
from jstreetqa import coffee
from brookqa import brooktest
import bench
def generate(name):
 bench.populate(1.91)
 j=0
 tests=[]
 for fn in [outside,hall,school,sports,dining,wingtest,north,stations,extras,fieldviews,flighttest,fieldgates,coffee,brooktest]:
  fn()
  for t in traces[j:]:
   tests.append((fn.__name__+'_'+t[0],t[1:],exp[t[0]]))
  print(fn.__name__,len(traces)-j,len(views),flush=True)
  j=len(traces)
 picks=set('''road0 road1 road2 roadsky flag badge gate plaza field field2 court bridge qinyuan teaching zeyuan cul
  overview arc crown outside1 shade0 shade1 shade2 front doors lobby counter reading stairs landing balcony computers study5 desk5
  s0_rearview s2_hero s3_board s1_hero s0_teach s3_into s3_teach
  g_player g_sky g_hall g_upper g_front g_entry g_inside g_racket g_fit g_main g_show g_event g_ceremony g_stage
  f_inside f_stair f_face f_balcony f_seats f_hall f_third f_food f_back f_rearsteps
  ng_01 ng_08 ng_take ng_dorm ng_down ng_up ng_06 ng_11 ng_wide
  v_hall v_net v_mid e_centre e_logo z_side r_full r_open r_mid r_high
  y_gallery y_roof y_door y_turn y_reader y_post y_inside y_bricks
  m_frame m_front m_land m_three m_roofs m_entrance
  jr1-0-1_lecture jr1-0-2_photo jr1-0-2_teaching jr1-0-2_light jr1-0-2_podium jr1-0-2_plaque jr1-1-2_public jr-1-1-2_lab jr-1-0-5_studio jr-1-1-1_pcback
  jx_whole jx_street jx_cafe jx_cafein jx_door jx_sign jx_counter jx_under jx_upperlink jx_patio jx_arcade jx_courtyard jx_drink jx_linkhall
  js_south js_north js_approach js_bend js_lake js_whole js_boards0 js_boards1 js_sign js_rail js_link
  js_run_link0 js_run_link2 js_run_side1 js_run_back1 js_run_fromdeck js_run_todeck
  bk_car bk_view bk_walk bk_under bk_avenue bk_east bk_water bk_ahead bk_bridge bk_light bk_front bk_dorm bk_exit bk_run_ry10 bk_run_ryturn
  walk_into walk_next walk_up walk_room s3_enter s3_class g_walkdoor g_walkcourt f_walkin f_up f_tothird m_climb0 m_climb1 y_up1 y_lane1 y_collect
  '''.split())
 chosen={}
 for v in views+js(HERE/'side2.json')['views']:
  if v[0]in picks and v[0]not in chosen:chosen[v[0]]=v
 print('Missing views',sorted(picks-set(chosen)))
 for v in list(chosen.values()):
  if v[0] in ['road0','shade0','jx_street','field']:
   for i in range(1,3):
    v2=v.copy();v2[0]+='stat'+str(i);v2[4]=.41
    chosen[v2[0]]=v2
 for name0 in ['field','jx_street']:
  v=chosen[name0]
  theta=radians(v[3])
  right=V(sin(theta),-cos(theta),0.)
  for i in [1,2]:
   v2=v.copy();v2[0]=name0+'pan'+str(i);v2[1]=(np.array(v[1])+right*(i*.942)).tolist();v2[4]=.69
   chosen[v2[0]]=v2
 # Compare near-shore real-time rendering with the economical fallback.
 wet=js(HERE/'daycubesd.json')['points']['rz_cube'][1]
 for cost in ['on','off','back']:
  for i,angle in enumerate([0.,90.,205.]):
   k=f'reflect_{cost}_{i}'
   chosen[k]=[k,wet,8.15,angle,1.476,0]
 # Enter the lake road once with a vehicle from each direction, after walking.
 vehicles=js(HERE/'carpath1.json')['views']
 for v in vehicles:
  if len(v)>=7 and v[6]:chosen[v[0]]=v
 checks={}
 for k,a,e in tests:
  if k in checks:
   assert np.allclose(a[0],checks[k][0][0]) and e==checks[k][1],k
  checks[k]=[a,e]
 writejs(HERE/(name+'.json'),dict(width=1440,height=810,gameplay=True,lakeqa=True,views=list(chosen.values()),traces=[[k]+x[0]for k,x in checks.items()],expect={k:x[1]for k,x in checks.items()},health=bench.physical(),probe='bodies'))
 print(name,len(chosen),'views',len(checks),'traces',round(sum(v[4] for v in chosen.values()),1),'s base')
if __name__=='__main__':generate(sys.argv[1])
