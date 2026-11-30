import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
rows=json.load(open('/tmp/wd/films_raw.json'))
b=sq('''SELECT ?f ?label ?sl ?date ?img WHERE { ?f wdt:P31 wd:Q20650540 . ?f wikibase:sitelinks ?sl . FILTER(?sl >= 15) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{?f wdt:P577 ?date} OPTIONAL{?f wdt:P18 ?img} }''',tries=5) or []
rows['animated']+=b;print('anime',len(b));json.dump(rows,open('/tmp/wd/films_raw.json','w'))
out={}
for topic,f in [('films','/tmp/wd/films_raw.json')]:
    ids=sorted({r['f']['value'].split('/')[-1] for rs in json.load(open(f)).values() for r in rs if int(r['sl']['value'])>=25})
    for i in range(0,len(ids),800):
        vals=' '.join('wd:'+x for x in ids[i:i+800])
        bb=sq(f'SELECT ?f ?a WHERE {{ VALUES ?f {{ {vals} }} ?f skos:altLabel ?a FILTER(lang(?a) IN ("en","mul")) }}',tries=6) or []
        for x in bb: out.setdefault(x['f']['value'].split('/')[-1],[]).append(x['a']['value'])
json.dump(out,open('/tmp/wd/films_alias.json','w'),ensure_ascii=False);print('aliases for',len(out))
