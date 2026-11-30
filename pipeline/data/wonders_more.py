import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
K={'island':('Q23442',15),'cave':('Q35509',8),'glacier':('Q35666',8),'canyon':('Q150784',8)}
raw=json.load(open('wonders_raw.json'))
for kind,(q,m) in K.items():
    b=sq(f'''SELECT ?x ?label ?sl ?cont ?country ?elev ?len ?area ?img WHERE {{
 ?x wdt:P31 wd:{q} . ?x wikibase:sitelinks ?sl . FILTER(?sl >= {m})
 ?x rdfs:label ?label . FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL {{ ?x wdt:P30 ?cont }} OPTIONAL {{ ?x wdt:P17 ?country }}
 OPTIONAL {{ ?x wdt:P2044 ?elev }} OPTIONAL {{ ?x wdt:P2043 ?len }} OPTIONAL {{ ?x wdt:P2046 ?area }} OPTIONAL {{ ?x wdt:P18 ?img }} }}''',tries=4) or []
    raw[kind]=b;print(kind,len(b),flush=True)
json.dump(raw,open('wonders_raw.json','w'))
