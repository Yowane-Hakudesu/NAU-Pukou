"""Two screen-space simplifications for repeated items in distant halls.
Positions, UVs and normals on surviving faces are copied bit-for-bit.
The separate collision geometry is the same at all distances."""
from cfg import *
def rules(name,triangles):
 if name.startswith('lx_furn') and name.split('_')[1][-1] in '34567' and triangles>1800:return ((63,'stack'),)
 if name.startswith(('a2_bay','jn_bay','jn_labs','jn_common')) and triangles>2400:return ((94,'room'),(234,'envelope'))
 if name.startswith(('a2_desk','jn_desk','jn_pc','jn_bench')) and triangles>2400:return ((73,'desk'),(155,'deskfar'))
 if name.startswith(('a2_lec','jn_lec')) and triangles>2100:return ((85,'lectern'),)
 if name.startswith('n2_prop_streetpole_'):return ((150,'lamp'),)
 return ()
def filters(T,N,J,kind):
 t=T/M
 area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
 whd=np.ptp(t,axis=1)
 span=np.max(whd,axis=1)
 if kind in ('room','envelope'):
  # The grooves lie on a complete wood-panel surface. Drop these high
  # frequencies at a distance where a strip samples less than a pixel.
  alcove=(whd[:,2]>3.42)&(whd[:,0]<.036)&(whd[:,1]<.001)
  keep=((area>.0135)|((span>1.14)&(area>.007)))&~alcove
  if kind=='envelope':keep=keep&((area>.0875)|(span>1.378))
 elif kind=='stack':
  # Retain front and rear spines and frame. Hide the edges and tiny labels.
  spines=(np.abs(N[:,0,1])>.68)&(whd[:,2]>.125)
  keep=(area>.031)|(span>.415)|spines
 elif kind=='desk':
  keep=(area>.0062)|((whd[:,2]>.32)&(area>.0011))
 elif kind=='deskfar':keep=(area>.0109)|((whd[:,2]>.412)&(area>.005))
 elif kind=='lamp':keep=(area>.0075)|(span>.364)
 elif kind=='lectern':keep=(area>.0023)|(span>.61)
 else:raise KeyError(kind)
 return (J!=b'ramp')|keep
def generate(name,options,T,N,U,J,ids,order,mats):
 lines=[]
 for level,kind in options:
  keep=filters(T,N,J,kind)
  idx=order[keep[order]]
  assert len(idx)>8 and len(idx)<len(T),(name,kind,len(T),len(idx))
  file=name+'_lod'+str(level)+'.smd'
  writesmd(SMD/file,T[idx],N[idx],U[idx],ids[idx],[k.decode()for k in mats])
  lines.append(f'$lod {level}\n{{\n replacemodel "{name}.smd" "{file}"\n}}\n')
 return ''.join(lines)
