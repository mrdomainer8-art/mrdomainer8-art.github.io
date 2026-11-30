import re,json,html,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
B='https://www.emploi-public.ma'
M={'Janvier':1,'Février':2,'Mars':3,'Avril':4,'Mai':5,'Juin':6,'Juillet':7,'Août':8,'Septembre':9,'Octobre':10,'Novembre':11,'Décembre':12}
def get(u):
    for _ in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (concours-index bot)'}),timeout=30).read().decode('utf8','ignore')
        except Exception: time.sleep(2)
    return ''
def dt(s):
    m=re.search(r'(\d+) (\w+) (\d{4})',s)
    return f"{m.group(3)}-{M[m.group(2)]:02d}-{int(m.group(1)):02d}" if m and m.group(2) in M else None
cl=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
first=get(B+'/fr/concours-liste')
pg=re.findall(r'concours-liste\?page=(\d+)',first)
if not pg: raise SystemExit('VALIDATION FAILED: portal unreachable or page layout changed, keeping previous data')
last=max(int(x) for x in pg)
pages=list(range(1,last+1))
with ThreadPoolExecutor(8) as ex: res=list(ex.map(lambda p: first if p==1 else get(B+f'/fr/concours-liste?page={p}'),pages))
items={}
for h in res:
    for b in h.split('<a href="/fr/concours/details/')[1:]:
        i=b[:36]; b=b[36:].split('</a>')[0]
        t=re.search(r'card-title">(.*?)</h[23]>',b,re.S); o=re.search(r'card-text">(.*?)</div>',b,re.S)
        f=cl(b.split('card-footer')[-1]) if 'card-footer' in b else ''
        p=re.search(r'(\d+) postes?',f); dl=re.search(r'Limite de dépôt : (\d+ \w+ \d{4})',f); e=re.search(r'Date du concours : (\d+ \w+ \d{4})',f)
        title=cl(t.group(1)) if t else ''
        items[i]=dict(id=i,t=title,o=cl(o.group(1)) if o else '',n=int(p.group(1)) if p else None,dl=dt(dl.group(1)) if dl else None,ex=dt(e.group(1)) if e else None,k='results' if re.search('résultat',title,re.I) else 'notice')
v=list(items.values())
per=[sum(1 for _ in h.split('<a href="/fr/concours/details/')[1:]) for h in res]
bad=[p+1 for p,n in enumerate(per) if n==0]
ok=sum(1 for x in v if x['t'] and x['o'])
print('pages',len(per),'empty pages',bad,'items',len(v),'with title+org',ok,'results',sum(x['k']=='results' for x in v),'no deadline',sum(1 for x in v if not x['dl']))
if bad or len(per)!=last or len(v)<0.9*sum(per) or ok<0.95*len(v): raise SystemExit('VALIDATION FAILED: keeping previous data')
import datetime
json.dump({'asof':datetime.date.today().isoformat(),'items':v},open('data.json','w'),ensure_ascii=False)
