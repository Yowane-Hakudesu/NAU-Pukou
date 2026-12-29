"""Internal overhead inspection of the final ground textures in survey space."""
from cfg import *
from terrain2 import *
from PIL import ImageDraw
def view(x1,y1,x2,y2,f=3,grid=20):
 X,Y=np.meshgrid(np.arange(x1,x2,1/f),np.arange(y2,y1,-1/f));P=np.stack([X,Y],-1)
 u,v=xy(P).transpose(2,0,1)
 img=np.zeros((len(X),len(X[0]),3),'B')
 for i,j,n,sz,name in choices():
  a=(u+R-i*672)/672/n;b=1.-(v+R-j*672)/672/n
  m=(a>=0)&(a<1)&(b>=0)&(b<1)
  if not m.any() or not(TMP/(name+'.jpg')).is_file():continue
  pic=Image.open(TMP/(name+'.jpg'))
  img[m]=np.asarray(pic)[(b[m]*pic.height).astype(int),(a[m]*pic.width).astype(int)]
 out=Image.fromarray(img);d=ImageDraw.Draw(out,'RGBA')
 for v in range(x1,x2,grid):
  a=(v-x1)*f;d.line((a,0,a,img.shape[0]),fill=(255,250,180,53))
  for y in range(0,img.shape[0],grid*5*f):d.text((a+1,y+14),str(v),fill='white',stroke_width=1,stroke_fill=(0,0,0,185))
 for v in range(y1,y2+1,grid):
  b=(y2-v)*f;d.line((0,b,img.shape[1],b),fill=(255,250,180,53)); 
  for x in range(0,img.shape[1],grid*5*f):d.text((x,b),str(v),fill='white',stroke_width=1,stroke_fill=(0,0,0,185))
 out.save(TMP/'route.jpg',quality=95)
if __name__=='__main__':view(*map(int,sys.argv[1:]))
