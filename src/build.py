import json,datetime,os,gzip,base64
s=open('tpl.html',encoding='utf-8').read()
D=json.load(open('data.json',encoding='utf-8'))
for x in D: x['k']='n' if x['k']=='notice' else 'r'
import urllib.request,re
try:
    xml=urllib.request.urlopen('https://www.youtube.com/feeds/videos.xml?channel_id=UCE99mRFbrMZX2rrVfFr4ZbA',timeout=30).read().decode('utf-8')
    import xml.etree.ElementTree as ET
    ns={'a':'http://www.w3.org/2005/Atom','y':'http://www.youtube.com/xml/schemas/2015'}
    V=[{'id':e.find('y:videoId',ns).text,'t':e.find('a:title',ns).text,'d':e.find('a:published',ns).text[:10]} for e in ET.fromstring(xml).findall('a:entry',ns)][:6]
    json.dump(V,open('yt.json','w',encoding='utf-8'),ensure_ascii=False)
except Exception as ex:
    print('yt fetch failed',ex); V=json.load(open('yt.json',encoding='utf-8'))
upd=datetime.date.fromtimestamp(os.path.getmtime('data.json')).strftime('%d/%m/%Y')
j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
s=s.replace('__DATA__',base64.b64encode(gzip.compress(j(D).encode('utf-8'),9)).decode()).replace('__VIDS__',j(V)).replace('__UPD__',upd)
open('index.html','w',encoding='utf-8').write(s)
