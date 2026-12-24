import re,random,subprocess,json,time,os,ssl,urllib.request,urllib.parse,html
from concurrent.futures import ThreadPoolExecutor,as_completed
T0=time.time(); random.seed(20261223)
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
def get(u,t=9,cap=6_000_000):
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=t,context=ctx); return r.read(cap+1)
D="pune nashik nagpur jaipur udaipur kota lucknow varanasi agra patna gaya muzaffarpur ranchi dhanbad bhopal indore gwalior raipur bilaspur cuttack khordha ganjam mysuru dharwad belagavi chennai madurai coimbatore salem ernakulam kozhikode thrissur hyderabad warangal guntur krishna visakhapatnam dehradun haridwar shimla kangra ludhiana amritsar patiala gurugram hisar karnal kamrup cachar jorhat aizawl imphalwest southgoa northgoa rajkot surat vadodara".split()
random.shuffle(D); D=D[:44]
def lst(d):
    for p in ("/en/notice_category/announcements/","/notice_category/announcements/","/en/notices/","/notices/"):
        for h in (f"https://{d}.nic.in",f"https://{d}.gov.in"):
            if time.time()-T0>28: return d,[]
            try: t=get(h+p,6,1_500_000).decode('utf-8','ignore')
            except Exception: continue
            l=list(dict.fromkeys(urllib.parse.urljoin(h,html.unescape(x)) for x in re.findall(r'href=["\']([^"\']+?\.pdf)["\']',t,re.I)))
            if l: return d,l[:6]
    return d,[]
def chk(a):
    d,u=a
    if time.time()-T0>58: return d,u,'skipped',0,0
    f='sv/%08x.pdf'%(hash(u)&0xffffffff)
    try:
        b=get(u,12)
        if b[:5]!=b'%PDF-': return d,u,'notpdf',0,0
        if len(b)>6_000_000: return d,u,'toolarge',0,0
        open(f,'wb').write(b)
        n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',f],capture_output=True,text=True,errors='ignore',timeout=12).stdout).group(1))
        k=min(n,5)
        x=subprocess.run(['pdftotext','-l','5','-enc','UTF-8',f,'-'],capture_output=True,timeout=15).stdout.decode('utf-8','ignore')
        c=len(re.sub(r'\s','',x)); return d,u,('image' if c/k<50 else 'text'),n,c
    except Exception as e: return d,u,'err',0,0
with ThreadPoolExecutor(22) as ex: L=list(ex.map(lst,D))
J=[(d,u) for d,l in L for u in l]
print('sites tried',len(D),'with pdfs',sum(1 for _,l in L if l),'pdfs',len(J),round(time.time()-T0))
with ThreadPoolExecutor(10) as ex: R=list(ex.map(chk,J))
json.dump(R,open('survey.json','w'))
from collections import Counter,defaultdict
print(Counter(r[2] for r in R))
g=defaultdict(list)
for r in R:
    if r[2] in('image','text'): g[r[0]].append(r[2]=='image')
v=[x for l in g.values() for x in l]; n=len(v)
if n:
    bs=[]; ks=list(g)
    for _ in range(3000):
        s=[x for k in random.choices(ks,k=len(ks)) for x in g[k]]; bs.append(sum(s)/len(s))
    bs.sort(); print('image-only',sum(v),'of',n,'=',round(sum(v)/n*100,1),'% CI by site',round(bs[75]*100),round(bs[2925]*100),'sites',len(g))
print({k:f"{sum(l)}/{len(l)}" for k,l in g.items()}); print(round(time.time()-T0),'s')
