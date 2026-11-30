import json,datetime,os,urllib.request
s=open('tpl.html',encoding='utf-8').read()
raw=json.load(open('data.json',encoding='utf-8'))
if isinstance(raw,list): raw={'asof':'2026-11-30','items':raw}  # first scrape (30 Nov 2026)
items=raw['items']
orgs=sorted({x['o'] for x in items}); oi={o:i for i,o in enumerate(orgs)}
d=[[x['id'],x['t'],oi[x['o']],x['n'],x['dl'],x['ex'],'n' if x['k']=='notice' else 'r'] for x in items]
asof=datetime.date.fromisoformat(raw['asof']).strftime('%d/%m/%Y')  # last SUCCESSFUL source fetch, not build time
j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
open('d.json','w',encoding='utf-8').write(j({'asof':asof,'o':orgs,'d':d}))
try:
    xml=urllib.request.urlopen('https://www.youtube.com/feeds/videos.xml?channel_id=UCE99mRFbrMZX2rrVfFr4ZbA',timeout=30).read().decode('utf-8')
    import xml.etree.ElementTree as ET
    ns={'a':'http://www.w3.org/2005/Atom','y':'http://www.youtube.com/xml/schemas/2015'}
    V=[{'id':e.find('y:videoId',ns).text,'t':e.find('a:title',ns).text,'d':e.find('a:published',ns).text[:10]} for e in ET.fromstring(xml).findall('a:entry',ns)][:6]
    json.dump(V,open('yt.json','w',encoding='utf-8'),ensure_ascii=False)
except Exception as ex:
    print('yt fetch failed, keeping old list',ex); V=json.load(open('yt.json',encoding='utf-8'))
open('index.html','w',encoding='utf-8').write(s.replace('__VIDS__',j(V)))
