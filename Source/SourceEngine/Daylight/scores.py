"""Generate one CSV row per matched GMod camera, including the focus flag."""
import math,statistics,re,json,csv,sys
from pathlib import Path
d=Path(__file__).resolve().parent
def score(run):
 folder=d/('qa'+run)
 if not (folder/'client.txt').exists():folder=Path(__import__('os').environ['GMOD'])/'garrysmod/data/nau_temp_check_1229'
 data=(folder/'client.txt').read_text()
 a={k:(int(n),float(f),float(m),float(p))for k,n,f,m,p in re.findall(r'timing (\S+) (\d+) frames ([\d.]+) fps ([\d.]+) mid ([\d.]+) p90',data)}
 fg=dict(re.findall(r'focus (\S+) (\w+)',data))
 print(run,re.findall('viewport .*',data),[k for k,v in fg.items()if v!='true'])
 return a,fg,json.loads((folder/'views.txt').read_text())['views'][:20]
def compare(n,m):
 a,f,v=score(n);b,g,w=score(m)
 assert v==w
 rows=[]
 for k,*_ in v:
  if k in b:rows.append([k,*a[k],*b[k],f.get(k),g.get(k)])
 with (d/('compare-'+m+'.csv')).open('w',newline='')as h:
  s=csv.writer(h);s.writerow(['camera','before_frames','before_fps','before_median_ms','before_p90_ms','after_frames','after_fps','after_median_ms','after_p90_ms','before_focus_end','after_focus_end']);s.writerows(rows)
 print(' '.join(f"{r[0]}={r[2]:.0f}/{r[6]:.0f}" for r in rows))
 for q in [rows,[r for r in rows if r[-1]==r[-2]=='true']]:
  if not q:continue
  print('n',len(q),'median fps, geometric, mean p90 ms',[(round(statistics.median(r[i] for r in q),1),round(statistics.geometric_mean(r[i]for r in q),1), round(statistics.mean(r[i+2]for r in q),2))for i in (2,6)])
if __name__=='__main__': compare(*sys.argv[1:])
