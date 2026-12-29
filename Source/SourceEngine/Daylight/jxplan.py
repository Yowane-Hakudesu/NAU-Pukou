"""Jingxiu. Survey control is retained in ENU, dimensions in campus metres.
Room numbers and seat counts come from jwc.nau.edu.cn/RoomUseInfoSearch.aspx .
Wing order and positions are reconstructed for navigation, not a floor survey."""
from cfg import *
from jclass import H,PITCH,W,L,YDOOR
from kit import Geo
C=V(204.,6.,1.4)
OFFSET=12.26
INNER=9.493
OUTER=INNER+2*W
LEN=3*PITCH
SHELL=OFFSET+LEN
AX=-1.373
GAP=INNER-L
WIDTH=2*OUTER
HALLX=-17.386
HALLY=63.19
HALLW=9.432
HALLD=9.715
def base(tag='jn_core'):return Geo(tag,xyz(C),A)
def panel(w,tag='jn_court'):
 g=base()
 return Geo(tag,g.where([AX*w,OFFSET*w,0]),A+(180. if w<0 else 0.))
def cell(index):
 if index==6:return V(0.,W,0),90.
 if index==7:return V(0.,LEN-W,0),-90.
 if index<3:return V(-INNER-W,(index+.5)*PITCH,0.),0.
 return V(INNER+W,(5.5-index)*PITCH,0.),180.
def unit(w,i,j,tag='jn_test'):
 g=panel(w)
 u,a=cell(j)
 return Geo(tag,g.where(u+[0,0,i*H]),g.yaw+a)
def classroom(w,i,j):return STUDY[w][i][j]
# Positive numbers are lecture rooms. Negative numbers are computer labs.
# Non-numbered stations are common spaces for waiting, sports and study.
STUDY={1:[
 ['C',104,101,107,108,109,106,105],
 [203,204,'T','G',207,208,206,None],
 [301,303,304,305,306,'R',None,None],
 [401,402,403,404,405,406,408,407],
 [501,502,503,504,505,506,508,507]],
 -1:[
 [101,103,104,105,106,'G','T',None],
 [-204,-205,-206,-208,-209,'R',None,None],
 [-301,-302,-303,-304,-306,'R',None,None],
 [-401,-402,'R',-403,-404,'R',None,None],
 [-501,-502,'R',-503,-504,'R',None,None]]}
CAPS={
 1:{88:(105,106,204),96:(101,109,401,405,406,407,501,505,506,507),100:(208,306,402,403,404,408,502,503,504,508),170:(301,),174:(104,107,108,203,206,207,303,304,305)},
 -1:{96:(101,103,104,105,106),17:(208,209,306),33:(204,),99:(501,502),105:(303,304),106:(301,302,503,504),108:(401,402,403,404),110:(206,),112:(205,)}
}
def seats(w,n):
 if not isinstance(n,int):return 0
 return next(k for k,v in CAPS[w].items()if abs(n)in v)
def number(w,n):
 if not n:return '连廊'
 if isinstance(n,int):return ('N'if w>0 else'S')+str(abs(n))
 return dict(T='乒乓房',G='体操房',C='审咖',R='自习区')[n]
def rooms():
 for w in [1,-1]:
  ids=set()
  for f,ls in enumerate(STUDY[w]):
   for j,n in enumerate(ls):
    if isinstance(n,int):ids.add(abs(n))
    if n:yield w,f,j,n,seats(w,n),unit(w,f,j)
  assert ids=={v for rows in CAPS[w].values()for v in rows}
def spot(g):return (g.anchor,g.yaw)
if __name__=='__main__':
 print('Units',Counter('lab'if isinstance(n,int) and n<0 else 'class'if isinstance(n,int)else n for w,f,j,n,num,u in rooms()))
 for w in (1,-1):print('Seats',w,sum(num for w1,f,j,n,num,g in rooms()if w1==w))
