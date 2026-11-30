import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
raw=json.load(open('/tmp/wd/wonders_raw.json'))
q='''SELECT ?x ?label ?sl ?cont ?country ?img WHERE {
 VALUES ?k { wd:Q23397 wd:Q188025 wd:Q204324 wd:Q211302 wd:Q9019918 wd:Q1140845 } ?x wdt:P31 ?k . ?x wikibase:sitelinks ?sl . FILTER(?sl >= 12)
 FILTER NOT EXISTS { ?x wdt:P31 wd:Q165 }
 ?x rdfs:label ?label . FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL { ?x wdt:P30 ?cont } OPTIONAL { ?x wdt:P17 ?country } OPTIONAL { ?x wdt:P18 ?img } }'''
b=sq(q,tries=4);raw['lake']=b;print('lakes',len(b))
json.dump(raw,open('/tmp/wd/wonders_raw.json','w'))
ids=sorted({r['x']['value'].split('/')[-1] for rows in raw.values() for r in rows})
lon={}
for i in range(0,len(ids),2000):
    vals=' '.join('wd:'+x for x in ids[i:i+2000])
    bb=sq(f'SELECT ?x (SAMPLE(?lo) AS ?l) WHERE {{ VALUES ?x {{ {vals} }} ?x p:P625/psv:P625/wikibase:geoLongitude ?lo }} GROUP BY ?x',tries=4) or []
    for x in bb: lon[x['x']['value'].split('/')[-1]]=float(x['l']['value'])
json.dump(lon,open('/tmp/wd/wonders_lon.json','w'));print('lon',len(lon))
