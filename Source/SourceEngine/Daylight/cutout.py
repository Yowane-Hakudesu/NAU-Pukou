"""Package high-resolution cutout signs at BC3. Preserve source-pixel
alpha tests even at small mip levels. Full RGBA originals stay in staging."""
from cfg import *
from io import BytesIO
from hashlib import sha256
import re
OUT=TMP/'cutout'
OUT.mkdir(exist_ok=True)
def paths(p):return (OUT/p.name,OUT/(p.stem+'.json'))
def convert(p):
 dst,meta=paths(p)
 data=p.read_bytes()
 digest=sha256(data).hexdigest()
 if dst.is_file()and meta.is_file()and js(meta)['input']==digest and '--force'not in sys.argv:
  return js(meta)
 cut=re.search(rb'\$alphatestreference"\s+"([.0-9]+)"',p.with_suffix('.vmt').read_bytes())
 assert cut,p
 level=255.*float(cut.group(1))
 w,h=struct.unpack_from('<HH',data,16)
 fmt,mips,lowfmt,a,b=struct.unpack_from('<iBiBB',data,52)
 assert fmt==0 and lowfmt==13 and data[:12]==b'VTF\x00\x07\x00\x00\x00\x02\x00\x00\x00'
 pos=80+8*((a+3)//4)*((b+3)//4)
 header=bytearray(data[:pos]);struct.pack_into('<i',header,52,15)
 result=BytesIO(header);result.seek(pos)
 # Explicit alpha endpoints yield exact opaque / transparent texels. The
 # palette choice on near-threshold antialiasing obeys the original VMT.
 vals=np.array([255,0,219,182,146,109,73,36])
 v=np.arange(256)[:,None]
 ids=np.argmin(abs(vals-v)+((vals>level)!=(v>level))*500,axis=1).astype('<u8')
 shifts=(np.arange(16,dtype='<u8')*3+16)
 err_sum=0.;visible=0;peak=0;changed=0
 for j in reversed(range(mips)):
  W=max(w>>j,1);H=max(h>>j,1)
  size=W*H*4
  pix=np.frombuffer(data,offset=pos,count=size,dtype='B').reshape(H,W,4)
  pos+=size
  for k in range(0,H,128):
   src=pix[k:k+128];l=len(src)
   a=np.pad(src,((0,max(0,4-l)),(0,max(0,4-W)),(0,0)),mode='edge')
   th,tw=a.shape[:2]
   block=a.reshape(th//4,4,tw//4,4,4).transpose(0,2,1,3,4).reshape(-1,16,4)
   rgb=block[:,:,:3];alpha=block[:,:,3]
   # Propagate the local type colour into the clear gutter of a 4x4 block.
   # This avoids black or white fringes around lettering in reduced mips.
   weight=alpha[:,:,None].astype('f')
   fill=(np.sum(weight*rgb,axis=1,keepdims=True)/np.maximum(1.,weight.sum(axis=1,keepdims=True))+.5).astype('B')
   rgb[:]=np.where(weight<6,fill,rgb)
   a=block.reshape(th//4,tw//4,4,4,4).transpose(0,2,1,3,4).reshape(th,tw,4)
   tmp=BytesIO();Image.fromarray(a).save(tmp,format='DDS',pixel_format='DXT5')
   stream=tmp.getvalue()
   assert stream[84:88]==b'DXT5' and len(stream)==128+tw*th
   raw=np.frombuffer(stream,offset=128,dtype='<u8').copy().reshape(-1,2)
   raw[:,0]=np.bitwise_or.reduce(ids[alpha]<<shifts,axis=1)|np.uint64(255)
   buf=raw.tobytes()
   result.write(buf)
   decoded=np.asarray(Image.frombytes('RGBA',(tw,th),buf,'bcn',3))[:l,:W]
   fail=(decoded[:,:,3]>level)!=(src[:,:,3]>level)
   changed+=int(fail.sum())
   ok=src[:,:,3]>level
   if ok.any():
    diff=abs(decoded[ok,:3].astype('i2')-src[ok,:3])
    err_sum+=float(diff.sum())
    visible+=diff.size
    peak=max(peak,int(diff.max()))
 assert changed==0 and pos==len(data),(p,changed,pos,len(data))
 s=result.getvalue()
 error=round(err_sum/max(1,visible),3)
 report=dict(name=p.name,mips=mips,dimensions=[w,h],bytes0=len(data),bytes1=len(s),error=error,peak=peak,cutoff_changes=changed,input=digest,output=sha256(s).hexdigest(),use=error<4.5)
 dst.write_bytes(s)
 writejs(meta,report)
 return report
def package(files):
 replaced=[]
 for name,p in files.items():
  if p.suffix!='.vtf' or not p.stem.startswith('tx2_'):continue
  dst,meta=paths(p)
  if not meta.is_file():continue
  data=js(meta)
  if not data['use']:continue
  if sha256(p.read_bytes()).hexdigest()!=data['input']:continue
  assert data['cutoff_changes']==0 and sha256(dst.read_bytes()).hexdigest()==data['output']
  files[name]=dst
  replaced.append(data)
 print('BC3 signs',len(replaced),'saved',round(sum(r['bytes0']-r['bytes1']for r in replaced)/1048576,2),'MiB')
if __name__=='__main__':
 numbers=[]
 for f in sorted(ASSET.glob('tx2_*.vtf')):
  if '--only'in sys.argv and f.stem not in sys.argv:continue
  rep=convert(f)
  numbers.append(rep)
  print(rep['name'],rep['error'],rep['peak'],rep['cutoff_changes'],rep['use'],flush=True)
 print('Total saved',round(sum(r['bytes0']-r['bytes1']for r in numbers if r['use'])/1048576,2),'MiB')
