import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
rows=[]
for lo,hi in [(150000,220000),(220000,350000),(350000,700000),(700000,2000000),(2000000,1e9)]:
    q=f'''SELECT ?c ?label ?pop ?country ?k ?lat ?sl ?img WHERE {{
  ?c wdt:P1082 ?pop . FILTER(?pop >= {lo} && ?pop < {hi})
  ?c wdt:P17 ?country . ?c wdt:P31 ?k . ?c wikibase:sitelinks ?sl .
  ?c rdfs:label ?label . FILTER(lang(?label) IN ("en","mul"))
  OPTIONAL {{ ?c p:P625/psv:P625/wikibase:geoLatitude ?lat }}
  OPTIONAL {{ ?c wdt:P18 ?img }} }}'''
    b=sq(q,tries=3);rows+=b or [];print(lo,len(b or []),flush=True)
json.dump(rows,open('/tmp/wd/cities_raw3.json','w'))
ks=sorted({r['k']['value'].split('/')[-1] for r in rows});print('classes',len(ks))
ok=set()
for i in range(0,len(ks),400):
    vals=' '.join('wd:'+k for k in ks[i:i+400])
    b=sq(f'SELECT DISTINCT ?k WHERE {{ VALUES ?k {{ {vals} }} ?k wdt:P279* wd:Q486972 . }}',tries=3) or []
    ok|={x['k']['value'].split('/')[-1] for x in b}
# but not if the item is also a region/province type
bad=set()
for i in range(0,len(ks),400):
    vals=' '.join('wd:'+k for k in ks[i:i+400])
    b=sq(f'SELECT DISTINCT ?k WHERE {{ VALUES ?k {{ {vals} }} {{ ?k wdt:P279* wd:Q10864048 }} UNION {{ ?k wdt:P279* wd:Q13220204 }} UNION {{ ?k wdt:P279* wd:Q6256 }} }}',tries=3) or []
    bad|={x['k']['value'].split('/')[-1] for x in b}
json.dump({'ok':sorted(ok),'bad':sorted(bad)},open('/tmp/wd/city_classes.json','w'));print('ok',len(ok),'bad',len(bad))
