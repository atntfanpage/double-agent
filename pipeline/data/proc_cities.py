import re
import json,collections,re,unicodedata
iso=json.load(open('/tmp/wd/iso.json'));R=json.load(open('/tmp/wd/R.json'))
name_of_iso={v:k for k,v in iso.items()}
cont={}
for c,ns in R.items():
    for n in ns: cont.setdefault(n,c)
cont.update({'Turkey':'asia','Russia':'europe','Kazakhstan':'asia','Georgia':'asia','Armenia':'asia','Azerbaijan':'asia','Cyprus':'europe','Egypt':'africa'})
cr=json.load(open('/tmp/wd/countries_raw.json'))
qiso={};caps=collections.defaultdict(set)
for b in cr:
    q=b['k']['value'].split('/')[-1]
    if 'iso' in b: qiso[q]=b['iso']['value']
    if 'cap' in b: caps[q].add(b['cap']['value'].split('/')[-1])
qiso.update({'Q865':'TW','Q8646':'HK','Q14773':'MO'})
extra_cont={'TW':'asia','HK':'asia','MO':'asia'}
cl=json.load(open('/tmp/wd/city_classes.json'));OK=set(cl['ok'])
r3=json.load(open('/tmp/wd/cities_raw3.json'))
good=collections.defaultdict(bool)
for b in r3: good[b['c']['value']]|=b['k']['value'].split('/')[-1] in OK
rows=[b for b in r3 if good[b['c']['value']]]+json.load(open('/tmp/wd/cities_raw.json'))+json.load(open('/tmp/wd/cities_raw2.json'))
C={}
for b in rows:
    q=b['c']['value'].split('/')[-1];k=b['country']['value'].split('/')[-1]
    if k not in qiso: continue
    i=qiso[k];cn=name_of_iso.get(i);ct=cont.get(cn) or extra_cont.get(i)
    if not ct: continue
    pop=float(b['pop']['value']) if 'pop' in b else 0
    e=C.setdefault(q,{'q':q,'name':b['label']['value'],'iso':i,'country':cn or i,'cont':ct,'pop':0,'lat':None,'sl':int(b['sl']['value']),'img':None,'cq':k})
    if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',b['label']['value']): e['name']=b['label']['value']
    e['pop']=max(e['pop'],pop)
    if 'lat' in b and e['lat'] is None: e['lat']=float(b['lat']['value'])
    if 'img' in b and not e['img']: e['img']=b['img']['value'].split('FilePath/')[1]
cs=list(C.values())
# drop obvious non-cities
cs=[c for c in cs if not re.search(r'(District|Prefecture|Province|County|Municipality|Region|Governorate|Metropolitan|Oblast|Department)\b',c['name'])]
print(len(cs))
sl=sorted(c['sl'] for c in cs);n=len(sl)
print('sitelinks pct',[sl[int(n*p)] for p in (0.5,0.7,0.85,0.95,0.99)])
json.dump(cs,open('/tmp/wd/cities.json','w'),ensure_ascii=False)
for t in ['Los Angeles','Lisbon','Buenos Aires','Amsterdam','Riyadh','Chennai','Paris','London','Bruges','Salzburg','Cannes','Kyoto','Venice','Taipei','Hong Kong','Portland','San Jose','Male','Washington, D.C.','New York City']:
    m=[ (c['name'],c['country'],int(c['pop']),c['sl']) for c in cs if c['name']==t];print(t,m[:3])
