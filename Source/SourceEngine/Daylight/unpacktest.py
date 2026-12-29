"""Test the actual archived game files through Valve's unpack utility, offline."""
from cfg import HERE
import pack,subprocess,sys,shutil
def unpack():
 report=pack.checked()
 dst=HERE/'pilot'
 assert dst.resolve()==HERE.resolve()/'pilot' and not dst.exists()
 with (HERE/'unpacktest.log').open('wb')as out:
  subprocess.run([pack.TOOL,'extract','-file',pack.GMA,'-out',dst],cwd=HERE,stdout=out,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
 assert (dst/'maps'/'gm_nau_pukou.bsp').is_file()
 assert report==pack.vg.verify(pack.GMA,dst)
 assert (dst/'maps'/'gm_nau_pukou.bsp').read_bytes()==(HERE/'gm_nau_pukou.bsp').read_bytes()
 (dst/'SOURCE_TEST_ONLY.txt').write_text('Gmad extracted mirror, local test only.',encoding='ascii')
 if len(sys.argv)==1:shutil.copyfile(HERE/'readyqa.json',HERE/'readyqb.json')
 else:assert (HERE/(sys.argv[1]+'.json')).is_file()
 print('Verified all packed bytes for local load test.')
if __name__=='__main__':unpack()
