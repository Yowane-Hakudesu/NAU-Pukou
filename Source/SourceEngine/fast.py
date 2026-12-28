"""Local rasterization helper. Prebuilt libraries are not required."""
from build_config import *
import ctypes as C
from functools import lru_cache
@lru_cache(None)
def lib():
 src=SRC/'pipeline.cpp';out=DEV/('pipeline.dll' if os.name=='nt' else 'pipeline.so')
 if not out.exists() or out.stat().st_mtime<src.stat().st_mtime:
  zig=DEV/'compiler'/'ziglang'/'zig.exe'
  if os.name=='nt' and zig.exists():
   subprocess.run([str(zig),'cc','-fno-exceptions','-fno-rtti','-std=c++17','-O3','-shared','-o',str(out),str(src),'-lc'],check=True,cwd=DEV,creationflags=subprocess.CREATE_NO_WINDOW)
  elif os.name=='nt':
   vs=Path(os.getenv('ProgramFiles(x86)'))/'Microsoft Visual Studio/Installer/vswhere.exe'
   bat=subprocess.check_output([str(vs),'-all','-prerelease','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-find',r'VC\Auxiliary\Build\vcvars64.bat'],text=True).strip()
   bat=next((s.strip() for s in bat.splitlines() if Path(s.strip()).is_file()),'')
   assert Path(bat).is_file(), 'MSVC x64 build tools are required'
   # Only the local program is compiled. No in-game binary plug-in.
   script=DEV/'build_pipeline.cmd'
   script.write_text('@echo off\ncall "'+bat+'" >nul\nif errorlevel 1 exit /b 1\ncl /nologo /LD /EHsc /O2 /fp:precise /std:c++17 /D_CRT_SECURE_NO_WARNINGS "'+str(src)+'" /Fe:pipeline.dll\n',encoding='mbcs')
   subprocess.run([str(script)],cwd=DEV,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  else:subprocess.run(['c++','-O3','-shared','-fPIC','-std=c++17',src,'-o',out],check=True)
 dll=C.CDLL(str(out))
 p=C.c_void_p;i=C.c_int;f=C.c_float
 dll.smd.argtypes=[C.c_char_p,i,p,p,p,p,p];dll.smd.restype=i
 dll.zmap.argtypes=[i,p,p,i,i,p,p,f,f,f,f,f];dll.zmap.restype=None
 dll.groundtex.argtypes=[i,i,p,p,p,i,p,p,f,f,f,p,p];dll.groundtex.restype=None
 dll.shades.argtypes=[p,i,i,f,f,f,p,i,f,f,f,f,f,p];dll.shades.restype=None
 return dll
def ptr(a):
 if a is None:return None
 assert a.flags['C_CONTIGUOUS']
 return a.ctypes.data
def draw(T,K,z,m,x,y,s,dx=0.,dy=0.):
 if not len(T):return
 T=np.ascontiguousarray(T,'f')
 if K is not None:K=np.ascontiguousarray(K,'u2')
 assert T.shape==(len(T),3,3)
 assert z.dtype=='f' and z.ndim==2
 if m is not None:
  assert m.dtype=='uint16' and m.shape==z.shape and len(K)==len(T)
 lib().zmap(len(T),ptr(T),ptr(K),z.shape[1],z.shape[0],ptr(z),ptr(m),x,y,s,dx,dy)
def writesmd(path,T,N,U,I,K):
 T,N,U=[np.ascontiguousarray(k,'f') for k in (T,N,U)]
 I=np.ascontiguousarray(I,'i')
 assert T.shape==N.shape==(len(I),3,3) and U.shape==(len(I),3,2) and int(I.max())<len(K) and int(I.min())>=0
 assert all(np.isfinite(q).all() for q in (T,N,U))
 keys=(C.c_char_p*len(K))(*[m.encode('ascii') for m in K])
 r=lib().smd(os.fsencode(path),len(T),ptr(T),ptr(N),ptr(U),ptr(I),keys)
 if r!=1:raise OSError(path)
if __name__=='__main__':
 init();print(lib())

