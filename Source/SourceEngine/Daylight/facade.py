"""Align the historic exterior with the actual study plan. All occupied storeys
are hollow and the radial entry canopy stops at the curved wall."""
from library import *
def polar(a,r,z=0):return V(r*cos(radians(a)),r*sin(radians(a)),z)
def crowns(g):
 # Re-use original diamond windows, shade palettes, eaves and PV caps.
 tdata=[]
 for r,(T,N,U,J,G,B)in legacy.yield_mesh('core'):
  tdata.append((T,U,J,G,B))
 T,U,J,I,B=(np.concatenate(x) for x in zip(*tdata))
 q=T.mean(1);x,y,z=q.T
 low=T[:,:,2].min(1)
 ext=np.zeros(len(T),bool)
 t=T.copy()
 for j,(a,b,w,d,h0,h1,sl) in enumerate([(37.51,-.02,12.93,13.82,29.14,35.70,31.70),(-36.58,-19.30,11.95,12.9,24.1,33.86,29.86),(-38.20,25.50,12.16,12.6,24.10,32.62,28.62),(-14.45,4.34,10.74,11.28,29.14,39.89,35.89)]):
  # Retain tower volumes only above the roofline. The fourth tower stands
  # on piers in the light well.
  mask=np.isin(I,[2*j,2*j+1])&(low>h0-.035)
  ext|=mask
  g.box(a,b,h0-.008,w,d,sl-.017-h0,'Deyi',solid='tower')
  g.box(a,b,sl-.178,w+.21,d+.22,h1-sl+.35,None,solid='tower')
  if j==3:
   for u in [-1.,1.]:
    for v in [-1.,1.]:
     g.box(a+u*4.84,b+v*4.94,F-1.14,.825,.781,h0-F+1.21,'Deyi',solid='tower')
   g.box(a,b,h0-.19,w+.22,d+.24,.192,'Lime',solid='tower')
   peak=boxpts(a,b,h1-.13,w+1.96,d+1.96,2.84)
   peak[4:,:2]=[a,b]+(peak[4:,:2]-[a,b])*.035
   g.hull(peak)
  if j in [1,2]:
   g.box(a,b,h0-.178,w,d,.168,'Lime',solid='tower')
 # Arc profiles and lid.
 for i,r,a,b,zr,top in [(8,43.85,7.6,130.5,29.14,29.94),(10,42.9,-145,-78,24.1,25.8)]:
  keep=(I==i)&(low>zr-.1)&(B!=MATS['RoofFelt'])
  ext|=keep
  # Continue the load-bearing masonry up to the eave and cap the parapet.
  g.arc(0,0,r-.187,zr-.032,.652,top-zr+.193,a,b,'Edge',37,'tower')
  g.arc(0,0,r,top-.698,3.74,.838,a,b,None,39,'tower')
  g.arc(0,0,r-1.89,top+.01,.249,1.16,a,b,None,35,'tower')
  # Sloped metallic roof in this interval is in the original mesh.
  for form,k,f in pieces(world().a,i):
   if k=='Slate':
    for poly in convex_shapes(form,k,f):g.hull(poly,'tower')
 for i in [12,15]:
  if i==12:mask=(I==12)&(((low>=29.176)&(y>-9.))|((low>=24.325)&(y<-20.9)))
  else:mask=(I==15)&(((low>=29.158)&(y>0))|((low>=24.511)&(y<-20.)))
  ext|=mask
  for form,k,f in pieces(world().a,i):
   m=f.mean(0);z0=f[:,2].min()
   if ((z0>=29.16 and m[1]>-9)or(z0>=24.51 and m[1]<-20.))and form=='block'and max(np.ptp(f,axis=0))>.356:g.hull(f,'tower')
 # Fan skylight with a glass canopy, rays pass through to the study atrium.
 mask=(I==13)&np.isin(B,[MATS['Skyglass'],MATS['Skyglass2']])
 J=J.astype('S38');J[mask]=b'cg_roof';ext|=mask
 for f in T[mask]:
  a=np.cross(f[1]-f[0],f[2]-f[0]);a*=.052/np.linalg.norm(a)
  g.hull(np.vstack([f-a,f+a]),'glass')
 ext|=(I==13)&(low>=24.044)&np.isin(B,[MATS[k]for k in ['Silver','Alu','Steel','Zinc']])
 # Perimeter fin shadows fall between, never across, the internal glass.
 fin=(I==13)&(low<24.044)&(np.hypot(x,y)>31.868)&np.isin(B,[MATS[k]for k in ['Silver','Snow','Nickel','Alu']])
 t[fin,:,:2]*=1.0054
 ext|=fin
 # Stone portal water trays, planters and lamps.
 a=T@rot(-P)
 u,v=a[:,:,:2].mean(1).T
 water=(I==14)&(np.abs(u)>8.9)&(z<6.39)
 ext|=water
 # Keep the two portal stone drums and their baked curvature. Move them
 # outward slightly to clear the interior/window seam.
 cols=(I==14)&(abs(abs(u)-3.27)<.63)&(abs(-v-31.52)<.589)&(z<18.97)&np.isin(B,[MATS['Deyi'],MATS['Cap']])&(np.ptp(a[:,:,0],axis=1)<1.09)
 t[cols]+=at(0,1.014,0)
 ext|=cols
 ext&=(J!=b'hidden')
 g.exact(t[ext],U[ext],J[ext])
 g.occluders.append(t[ext&~mask].astype('f'))
 # The paired basins shown on the water model are real shallow planters.
 for s in [-1.,1.]:
  for t0 in [-1,1]:
   g.box(*at(s*12.1,35.45+t0*2.52,5.89),6.18,.19,.106,None,P,True)
   g.box(*at(s*12.1+t0*3.05,35.45,5.89),.18,5.18,.106,None,P,True)
  g.box(*at(s*12.1,35.45,5.48),6.24,5.28,.42,None,P,True)
  g.box(*at(s*10.93,34.58,5.94),3.64,3.55,.43,None,P,True)
  for z in [F,F+6.43]:
   q=at(s*3.27,32.534,z)
   a=np.arange(16)*pi/8
   g.hull(extrusion(q[:2]+np.stack([np.cos(a),np.sin(a)],1)*.519,z,z+6.064))
def wing(g,a,b,r,n,levels):
 # Vertical piers coincide with paired window bays, the cornice levels line
 # up with reachable floors. Keep the sill return visible from below.
 for j,ang in enumerate(np.linspace(a,b,n+1)):
  for z,w,d,h,k in [(5.593,.932,.417,4.658,'Deyi'),(10.493,1.14,.581,HEIGHTS[levels]-10.475,'Cap')]:
   if a<-60 and b>-22:
    if abs(ang+41.95)<13.7 and z<10:continue
    if z>10:continue
   if r>40 or z<10:g.box(*polar(ang,r+d*.5+.053,z),w,d,h,k,ang+90,'arch')
  if j%2==0 and r>35:
   z=HEIGHTS[levels]-2.746
   g.pole(*polar(ang,r+.26,z),.202,2.619,'Steel',12,'arch')
   g.box(*polar(ang,r+.75,z-.521),1.012,.074,.645,'Steel',ang+90,False)
   for s in [-1,1]:
    c=polar(ang,r+.82,z)
    g.beam(c+V(-.483*s,0,-.489)@rot(ang+90),c+V(.483*s,0,.103)@rot(ang+90),.054,.041,'Silver',False)
 for i in range(levels+1):
  z=HEIGHTS[i]
  z0,h=(z-.67,.714)if not i else (z-.487,.494)
  if a<-60 and b>-22:
   ranges=[(a,-55.25),(-28.65,b)]if i<4 else [(a,b)]
  else:ranges=[(a,b)]
  for m,v in ranges:
   g.arc(0,0,r+.101,z0,.431,h,m,v,'Edge'if i%3!=0 else 'Deyi',n*2,'arch')
   g.arc(0,0,r+.161,z0+h,.454,.085,m,v,'Cap',n*2,False)
   g.arc(0,0,r+.257,z0-.044,.147,.052,m,v,'Lime',n*2,False)
def portico(g):
 # Single geometrically trimmed stone platform on the exterior side.
 pg=sh.Polygon([at(x,y,0)[:2]for x,y in [(-8.878,29.4),(8.878,29.4),(8.878,36.24),(-8.878,36.24)]])
 floor=room_polys()[0]
 g.poly(pg.difference(floor),F-.931,.927,'Paver',solid='stairs')
 a,b,c,d=pg.bounds
 g.floorlight('lx_portico',F-.004,(a-.35,b-.35,c+.35,d+.35),'paving',1024,1024,density=8,tone=1.,key='Paver')
 for j in range(5):
  # Full height stone return, treads clear of the lower plaza.
  h=F-.166*j-.012
  g.box(*at(0,36.432+.384*j,5.43),17.754,.384,h-5.43,'Granite',P,'stairs')
  g.box(*at(0,36.602+.384*j,h-.048),17.763,.051,.051,'Edge',P,False)
 # The fifth tread ends one riser above the graded path.
 for s in [-1.,1.]:
  for x,d,z,w,wid,h,k in [(7.15,32.23,6.299,.796,2.41,13.636,'Deyi'),(7.49,33.37,6.46,.218,.347,13.51,'Edge'),(7.421,31.296,6.52,.151,.227,12.421,'Deyi')]:
   g.box(*at(x*s,d,z),w,wid,h,k,P,True)
 for z,h,w,k in [(12.216,.136,13.84,'Cap'),(12.35,.547,14.049,'Deyi'),(12.899,.092,13.963,'Zinc'),(19,.096,13.652,'Lime'),(19.092,.878,15.133,'Deyi')]:
  g.box(*at(0,32.504,z),w,2.278,h,k,P,'arch')
 # Slender glazing fins in the recessed storeys.
 for u in np.arange(-6.499,6.501,1.302):
  u=float(u)
  d=sqrt(31.9**2-u**2)+.139
  g.box(*at(u,d,10.564),.082,.161,8.511,'Zinc',P,'metal')
 for z in [11.042,13.997,14.794,15.219,17.263,18.539]:
  for u in np.arange(-6.5,6.461,1.3):
   d=sqrt(31.9**2-u**2)+.147;e=sqrt(31.9**2-(u+1.3)**2)+.147
   g.beam(at(u,d,z),at(u+1.3,e,z),.128,.072,'Silver','metal')
 for x in [-5.63,-1.184,0,1.184,5.63]:
  g.box(*at(x,32.827,12.166),.254,.254,.055,'ColdWhite',P,False)
 # Planting failsafe: make sure these two terrace shrubs use the real basin
 # centre notwithstanding different landscape scaling at the edge of the lake.
 g.pin('得一楼门廊',at(0,34.5,F),P+90)
def museum(g):
 # North-west wing seen over the tree line in the supplied reference.
 g.box(-46.44,53.806,19.548,35.938,46.87,2.97,'Lime',solid='annex')
 for z,w,d,h,k in [(22.5,36.36,47.436,.173,'Cap'),(22.67,36.72,47.52,.428,'Lime'),(23.089,36.719,47.515,.104,'Zinc'),(23.19,35.5,46.5,.16,'RoofGarden')]:
  g.box(-46.46,53.774,z,w,d,h,k,solid='annex')
 for s in [-1,1]:
  for u in np.linspace(-60.68,-32.13,6):
   g.box(u,53.646+s*23.501,19.55,4.658,.167,2.322,'Skyglass',solid='annex')
   g.box(u,53.646+s*23.602,19.61,4.85,.066,.061,'Alu',solid=False)
   for t in [-1.864,-.61,.61,1.864]:
    g.box(u+t,53.646+s*23.594,19.546,.048,.088,2.4,'Nickel',solid=False)
 for i,z in enumerate([6.42,10.65,15.05,19.55]):
  g.box(-46.69,77.2,z-.417,35.64,.487,.521,'Lime',solid='annex')
  g.box(-64.423,53.53,z-.382,.439,46.86,.429,'Lime',solid='annex')
  g.box(-28.398,55.67,z-.382,.469,43.17,.433,'Lime',solid='annex')
 # Inscription faces the lake drive, no overprint on the real windows.
 g.box(-27.959,59.12,11.336,.843,22.804,9.96,'Lime',solid='annex')
 for i in range(3):g.box(-27.523,59.12,18.557+i*.974,.023,22.8,.029,'Edge',solid=False)
 g.sign((-27.492,58.161,19.983),'审计文化与教育研究院',9.754,.996,90,'Ink',font='serif',size=120)
 g.sign((-27.49,58.161,19.085),'INSTITUTE OF AUDITING CULTURE AND EDUCATION',9.78,.291,90,'Ink',font='latin',size=53)
 g.box(-27.486,63.832,19.341,.06,1.079,1.068,'Sienna',solid=False)
 g.sign((-27.438,63.832,19.884),'审',.793,.791,90,'Snow',font='kai')
 for j in range(7):
  g.box(-64.44,33.55+j*6.792,6.375,.343,.371,13.333,'Lime',solid='annex')
def build():
 p=Pack('deyi');g=Geo('lx_faces',SITE)
 crowns(g);portico(g)
 wing(g,7.6,130.5,43.85,25,5)
 wing(g,-145,-78,42.9,12,4)
 wing(g,-73.56,-10.35,31.9,14,4)
 museum(g)
 g.light(*at(0,33.16,10.214),77)
 g.finish(p,ao=12,step=3640)
 p.save()
if __name__=='__main__':build()
