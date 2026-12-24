import re,time,json,urllib.parse,html,subprocess
from concurrent.futures import ThreadPoolExecutor
S=["https://www.ugc.gov.in/Notices","https://www.ugc.gov.in/","https://www.aicte.gov.in/","https://www.cbse.gov.in/cbsenew/cbse.html","https://dsel.education.gov.in/","https://www.nta.ac.in/","https://dst.gov.in/","https://www.csir.res.in/","https://depwd.gov.in/en/circulars/","https://depwd.gov.in/en/","https://socialjustice.gov.in/","https://labour.gov.in/","https://rural.gov.in/en/","https://www.icmr.gov.in/","https://scholarships.gov.in/","https://nbtindia.gov.in/","https://www.du.ac.in/","https://www.jnu.ac.in/","https://www.uohyd.ac.in/","https://www.bhu.ac.in/","https://www.pondiuni.edu.in/","https://www.ncert.nic.in/","https://tribal.nic.in/","https://wcd.gov.in/","https://www.ignou.ac.in/"]
def c(u,o,t): subprocess.run(['curl','-skL','-m',str(t),'-A','Mozilla/5.0','--max-filesize','25000000',u,'-o',o],timeout=t+4)
def l(a):
    i,u=a; o=f'cen/p{i}.html'
    try: c(u,o,12); t=open(o,'rb').read().decode('utf-8','ignore')
    except Exception: return u,[]
    return u,list(dict.fromkeys(urllib.parse.urljoin(u,html.unescape(x)).replace(' ','%20') for x in re.findall(r'href=["\']([^"\']+?\.pdf)["\']',t,re.I)))[:7]
with ThreadPoolExecutor(25) as e: L=list(e.map(l,enumerate(S)))
J=[(urllib.parse.urlparse(u).netloc,x) for u,z in L for x in z]
def k(a):
    i,(h,u)=a; p=f'cen/{i}.pdf'
    try:
        c(u,p,14)
        if open(p,'rb').read(5)!=b'%PDF-': return h,u,'bad',0
        n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',p],capture_output=True,text=True,errors='ignore',timeout=12).stdout).group(1))
        x=subprocess.run(['pdftotext','-l','5','-enc','UTF-8',p,'-'],capture_output=True,timeout=15).stdout.decode('utf-8','ignore')
        return h,u,('image' if len(re.sub(r'\s','',x))/min(n,5)<50 else 'text'),i
    except Exception: return h,u,'err',0
with ThreadPoolExecutor(14) as e: R=list(e.map(k,enumerate(J)))
json.dump(R,open('cen.json','w'))
from collections import Counter,defaultdict
print('CENTRAL',Counter(r[2] for r in R)); g=defaultdict(Counter)
for r in R: g[r[0]][r[2]]+=1
print({a:dict(b) for a,b in g.items()})
