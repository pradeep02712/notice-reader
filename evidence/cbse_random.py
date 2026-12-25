import re,json,subprocess,random,time,html,urllib.parse
from concurrent.futures import ThreadPoolExecutor
T=time.time(); random.seed(11)
used={v['url'] for v in json.load(open('p10/sources.json')).values()}
t=open('cb/p1.html','rb').read().decode('utf-8','ignore')+open('cb/p0.html','rb').read().decode('utf-8','ignore')
L=sorted({urllib.parse.urljoin('https://www.cbse.gov.in/cbsenew/',html.unescape(x)).replace(' ','%20') for x in re.findall(r'href=["\']([^"\']+?\.pdf)["\']',t,re.I)}-used)
L=[u for u in L if re.search('202[3-6]',u)]; random.shuffle(L); print('candidates',len(L))
def k(a):
    i,u=a
    if time.time()-T>45: return u,'skip',0,i
    p=f'pool/{i}.pdf'
    try:
        subprocess.run(['curl','-skL','-m','12','-A','Mozilla/5.0','--max-filesize','8000000',u,'-o',p],timeout=15)
        n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',p],capture_output=True,text=True,errors='ignore',timeout=10).stdout).group(1))
        x=subprocess.run(['pdftotext','-l','5','-enc','UTF-8',p,'-'],capture_output=True,timeout=10).stdout.decode('utf-8','ignore')
        return u,('image' if len(re.sub(r'\s','',x))/min(n,5)<50 else 'text'),n,i
    except Exception: return u,'err',0,i
with ThreadPoolExecutor(6) as e: R=list(e.map(k,enumerate(L[:150])))
json.dump(R,open('pool.json','w')); from collections import Counter; print(Counter(r[1] for r in R),round(time.time()-T),'s')
