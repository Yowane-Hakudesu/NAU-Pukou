"""Local VTF 7.2 encoder. Emits BGR-independent RGB(A) or BC1, power-of-two mip chain.
Uses the DDS block compressor already included with Pillow. No game artwork.
"""
from build_config import *
from io import BytesIO
from exchange import palette,glow,SPEC
VFLAGS_CLAMP=4|8
VFLAGS_ALPHA=0x2000
def blocks(pic):
 w,h=pic.size
 if w<4 or h<4:pic=pic.resize((max(4,w),max(4,h)),Image.Resampling.NEAREST)
 out=BytesIO()
 pic.save(out,format='DDS',pixel_format='DXT1')
 result=out.getvalue()
 assert result[84:88]==b'DXT1'
 assert len(result)==128+max(1,(w+3)//4)*max(1,(h+3)//4)*8
 return result[128:]
def vtf(path,im,compression=True,clamp=False,mip=True,extra=0):
 if not isinstance(im,Image.Image):im=Image.fromarray(im)
 if im.mode not in ('RGB','RGBA'):im=im.convert('RGB')
 w,h=im.size
 assert w>0 and h>0 and w&(w-1)==0 and h&(h-1)==0 and w<=4096 and h<=4096
 alpha=im.mode=='RGBA'
 fmt=0 if alpha else (13 if compression else 2)
 flags=extra|(VFLAGS_CLAMP if clamp else 0)|(VFLAGS_ALPHA if alpha else 0)|(0 if mip else 0x100|0x200)
 x=im
 data=[]
 ref=np.array(im.resize((1,1))).reshape(-1)[:3].astype('f')/255
 while True:
  data.append(blocks(x) if fmt==13 else x.tobytes())
  if x.size==(1,1) or not mip:break
  x=x.resize((max(1,x.width//2),max(1,x.height//2)),Image.Resampling.BOX)
 # Thumbnail uses BC1 even when the principal image is not compressed.
 lw,lh=w,h
 while max(lw,lh)>16:lw=max(1,lw//2);lh=max(1,lh//2)
 low=blocks(im.convert('RGB').resize((lw,lh),Image.Resampling.LANCZOS))
 header=struct.pack('<4sIIIHHIHH4x3f4xfIBIBBH',b'VTF\0',7,2,80,w,h,flags,1,0,*ref,1.,fmt,len(data),13,lw,lh,1)
 assert len(header)==65
 with Path(path).with_suffix('.vtf').open('wb')as file:
  file.write(header.ljust(80,b'\0'));file.write(low)
  for d in reversed(data):file.write(d)
def vmt(path,shader,params,proxies=''):
 text='"'+shader+'"\n{\n'
 for k,v in params.items():text+='    "'+k+'" "'+str(v)+'"\n'
 Path(path).with_suffix('.vmt').write_text(text+proxies+'}\n',encoding='ascii')
def vals():
 m={s:x[0] for s,x in glow.items()}
 m.update({s:x[0] for s,x in palette.items()})
 m.update({s:bytes(item['tint']).hex() for s,item in SPEC.items()})
 m.update({'PaperLamp':'e7c084','ColdWhite':'eaefed','Vine':'4f652b','PitchLine':'eeeadd','WoodSide':'6c4529','TreeWhite':'d7d5c3','Sky':'92bdde','Haze':'9cb8ce'})
 return m
COLORS=vals()
KEYS=sorted(COLORS)
def rgb(k):
 return tuple(bytes.fromhex(COLORS[k]))
if __name__=='__main__':
 init()
 pic=Image.new('RGB',(128,128),(180,75,21))
 vtf(TEXTURES/'smoke',pic)
 vmt(TEXTURES/'smoke','VertexLitGeneric',{'$basetexture':'nau/smoke','$model':'1','$nocull':'1'})
 print('VTF', (TEXTURES/'smoke.vtf').stat().st_size)

