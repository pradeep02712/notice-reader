import re,json,urllib.parse,html,subprocess,random,time
from concurrent.futures import ThreadPoolExecutor
T=time.time(); random.seed(7); B="https://www.cbse.gov.in/cbsenew/"
def c(u,o,t): subprocess.run(['curl','-skL','-m',str(t),'-A','Mozilla/5.0','--max-filesize','20000000',u,'-o',o],timeout=t+4)
P=[B+x for x in("cbse.html","examination_Circular.html","examination_circular.html","circulars.html","Circulars.html","whatsnew.html","affiliation_circular.html","training_circular.html","index.html")]+["https://cbseacademic.nic.in/circulars.html","https://cbseacademic.nic.in/"]
def pg(a):
    i,u=a;o=f'cb/p{i}.html'
    try: c(u,o,12);t=open(o,'rb').read().decode('utf-8','ignore')
    except Exception:return u,[]
    return u,[urllib.parse.urljoin(u,html.unescape(x)).replace(' ','%20') for x in re.findall(r'href=["\']([^"\']+?\.pdf)["\']',t,re.I)]
with ThreadPoolExecutor(11) as e: L=list(e.map(pg,enumerate(P)))
for u,l in L: print(len(l),u)
A=sorted({x for _,l in L for x in l if '2026' in x}); print('2026 links',len(A)); random.shuffle(A)
def k(a):
    i,u=a;p=f'cb/{i}.pdf'
    if time.time()-T>50:return u,'skip',0
    try:
        c(u,p,14)
        if open(p,'rb').read(5)!=b'%PDF-':return u,'bad',i
        n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',p],capture_output=True,text=True,errors='ignore',timeout=10).stdout).group(1))
        x=subprocess.run(['pdftotext','-l','5','-enc','UTF-8',p,'-'],capture_output=True,timeout=12).stdout.decode('utf-8','ignore')
        return u,('image' if len(re.sub(r'\s','',x))/min(n,5)<50 else 'text'),i
    except Exception:return u,'err',i
with ThreadPoolExecutor(8) as e: R=list(e.map(k,enumerate(A[:80])))
json.dump(R,open('cbse.json','w'))
from collections import Counter,defaultdict
print(Counter(r[1] for r in R)); g=defaultdict(Counter)
for r in R: g[urllib.parse.urlparse(r[0]).netloc][r[1]]+=1
print({a:dict(b) for a,b in g.items()},round(time.time()-T))
