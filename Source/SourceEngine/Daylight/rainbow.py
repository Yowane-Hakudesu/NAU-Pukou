"""Broad two-way terrace on the climb from Jingxiu to Qinyuan."""
from kit import *
from amenities import tree
import terrain2
import siteplans
BASE=xyz(siteplans.STAIR1); END=xyz(siteplans.STAIR2)
ANGLE=degrees(math.atan2((END-BASE)[1],(END-BASE)[0]))-90
RUN=np.linalg.norm((END-BASE)[:2])/M
R=4.278; MID=.984; LAND=1.058
NSTEP=16; NF=5; TN=82
RISE=(END[2]-BASE[2])/M/TN
DEPTH=(RUN-4*LAND)/TN
LANE=R-MID
def stair():return Geo('sup_rain',BASE,ANGLE)
def shape(j):
 return j*DEPTH+min(4,j//NSTEP)*LAND,(j+1)*RISE
def colourmap():
 im=Image.new('RGB',(2048,2048))
 # First portion of each half is the tread, second portion is the riser. Each
 # group carries a complete word, sliced across its own stair faces.
 colors=[(199,68,60),(237,143,83),(227,191,85),(177,199,89),(118,197,201),(101,175,223)]
 banner=Image.new('RGB',(2048,2624)); d=ImageDraw.Draw(banner)
 for j in range(2624):
  a=min(4,j//512); t=(j/512.-a)*.91
  col=np.rint((1.-t)*np.array(colors[a])+t*np.array(colors[a+1])).astype('i')
  d.line((0,2623-j,2047,2623-j),fill=tuple(col))
 txt=[('',''),('笃学','致公'),('诚信','求是'),('I ♥','NAU'),('','')]
 for j,(a,b) in enumerate(txt):
  for i,t in enumerate([a,b]):
   if not t:continue
   font=ImageFont.truetype(str(FONTS/('msyhbd.ttc'if not t.isascii() else 'arialbd.ttf')),min(296,int(862/len(t))))
   if '♥'in t:
    d.text((281,2620-j*512-256),'I',fill='#fffce4',font=font,anchor='mm',stroke_width=1)
    heart=[]
    for a in np.linspace(0.,2*pi,129):
     x=16*sin(a)**3;y=13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)
     heart.append((641+9*x,2620-j*512-267-8*y))
    d.polygon(heart,fill='#d9322a',outline='#fff4de',width=7)
   else:d.text((512+1024*i,2620-j*512-256),t,fill='#fffce4',font=font,anchor='mm',stroke_width=1)
 for j in range(TN):
  i=TN-1-j
  seg=banner.crop((0,i*32,2048,i*32+32)).resize((2048,24),Image.Resampling.LANCZOS)
  im.paste(seg,(0,i*24))
 for j in range(TN):
  seg=banner.crop((0,j*32,2048,j*32+32)); col=np.array(seg)[25,6].astype('f')
  ImageDraw.Draw(im).rectangle((j*24,1968,j*24+23,2047),fill=tuple(np.clip(col*.93+20,0,255).astype('i')))
 vtf(ASSET/'n2_terrace',im,True,True)
 vmt(ASSET/'n2_terrace','UnlitGeneric',{'$model':1,'$nocull':1,'$basetexture':'nau/n2_terrace','$detail':'nau/grain','$detailblendmode':0,'$detailscale':6,'$detailblendfactor':'.17','$surfaceprop':'concrete'})
def shrub(g,x,y,z,w,d,h,rng,tint='Moss'):
 # Rounded densely clipped foliage on soil, with lower masonry remaining solid.
 pts=np.array([[x+w*.5*cos(v),y+d*.5*sin(v),z]for v in np.arange(10)*pi/5])
 pts=np.concatenate([pts,(pts-[x,y,z])*[.963,.963,1.]+[x,y,z+.67*h],(pts-[x,y,z])*.6+[x,y,z+.93*h],[[x,y,z+h]]])
 from scipy.spatial import ConvexHull
 mesh=pts[ConvexHull(pts).simplices]
 n=np.cross(mesh[:,1]-mesh[:,0],mesh[:,2]-mesh[:,0]);choose=np.sum(n*(mesh.mean(1)-pts.mean(0)),axis=1)<0
 mesh[choose]=mesh[choose,::-1]
 g.add(mesh,tint,1.13)
 g.hull(pts[:20],'wood')
 for j in range(14):
  a=rng.uniform(0,2*pi);r=rng.uniform(.32,.96)
  o=V(x+.5*w*cos(a)*r,y+.5*d*sin(a)*r,z+h*(1.103-.36*r*r))
  s=.067+rng.uniform(.0,.062)
  A=V(cos(a),sin(a),.67)*s;B=V(-sin(a),cos(a),.03)*s
  g.face([o-A,o-B,o+A,o+B],'Leaf'+str(rng.integers(0,7)))
def climb(p):
 colourmap()
 g=stair();rng=np.random.default_rng(71272)
 g.box(0,-.832,-.736,R*2,1.668,.729,'Portal',solid='stairs')
 g.box(0,RUN+1.346,TN*RISE-.703,R*2,2.694,.7,'Portal',solid='stairs')
 # Use unique front and tread geometry rather than decals on top of the step.
 for j in range(TN):
  y,z=shape(j);row=TN-j-1
  for i,s in enumerate([-1,1]):
   x=s*(MID+LANE*.5)
   q=boxpts(x,y+DEPTH*.5,z-.912,LANE,DEPTH,.912)
   g.hull(q,'stairs')
   g.add(q[TRI[[0,1,6,7,8,9,10,11]]],'Granite')
   U,VV=(i*.5+.001,1-(row*24+23.4)/2048)
   ft=np.array([.498,22.7/2048])
   face=q[[0,1,5,4]].copy()
   face[:2,2]=z-RISE-.003
   g.exact(T4(face),UV4*ft+[U,VV],'n2_terrace')
   g.exact(T4(q[[4,5,6,7]]),UV4*[.009,.026]+[(row*24+3)/2048,.006],'n2_terrace')
   g.box(x,y+.042,z-.003,LANE-.007,.018,.005,'MenuIvory',solid=False)
  if j%NSTEP==NSTEP-1 and j<(NF-1)*NSTEP:
   g.box(0,y+DEPTH+LAND*.5,z-.917,R*2,LAND,.917,'Portal',solid='stairs')
  if j%4==0:
   for x,w in [(0.,MID*2),(-R-.373,.727),(R+.373,.727)]:
    h=z+.577
    d=DEPTH*min(4,TN-j);y1=y+d*.5
    g.box(x,y1,h-1.418,w,d-.006,1.418,'Portal')
    g.box(x,y1,h-.007,w-.117,d-.114,.023,'Soil',solid='wood')
    g.box(x,y+.042,h-.018,w+.023,.084,.066,'Lime',solid='arch')
    if x==0:
     for off in [-.636,0.,.636]:shrub(g,x+off,y1,h+.012,.72,.976,.342+rng.random()*.097,rng,'Moss'if j%4 else'MossPale')
    else:shrub(g,x,y1,h+.023,.762,.969,.556+rng.random()*.192,rng,'Moss' if j%6 else 'PetalCrimson')
  for s in [-1,1]:
   if j%16==5:
    x=s*(R+.64)
    g.pole(x,y,z+.119,.031,1.048,'Bronze',7,'metal')
    g.pole(x,y,z+1.153,.14,.153,'GlowSign',10,'metal',.117)
    g.pole(x,y,z+1.291,.134,.095,'Bronze',10,'metal',.015)
   if j%11==3:
    x=(R+rng.uniform(1.091,2.343))*s
    h=terrain2.ground(g.where([x,y,0])[:2])/M-1.742
    tree(g,x,y,h-.057,rng.uniform(4.316,7.721),'tree_A' if (j+int(s))%3 else 'tree_B',rng.random()*360,.72)
 for a in [-1.,1.]:
  x=2.706*a
  g.pin('竞秀楼东·彩虹阶梯',[x,-.577,.05],90.)
 g.finish(p,ao=9,step=1325)
if __name__=='__main__':
 p=Pack('rain')
 climb(p)
 p.save()
