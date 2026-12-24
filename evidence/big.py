import json,subprocess,re
from concurrent.futures import ThreadPoolExecutor
R=[r for r in json.load(open('survey.json')) if r[2]=='toolarge']
def f(a):
    i,r=a; p=f'big/{i}.pdf'
    try:
        subprocess.run(['curl','-skL','-m','40','-A','Mozilla/5.0',r[1],'-o',p],timeout=45)
        n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',p],capture_output=True,text=True,errors='ignore',timeout=15).stdout).group(1))
        x=subprocess.run(['pdftotext','-l','5','-enc','UTF-8',p,'-'],capture_output=True,timeout=20).stdout.decode('utf-8','ignore')
        return r[0],'image' if len(re.sub(r'\s','',x))/min(n,5)<50 else 'text',n
    except Exception as e: return r[0],'err',0
with ThreadPoolExecutor(5) as e: print('LARGE',list(e.map(f,enumerate(R))))
