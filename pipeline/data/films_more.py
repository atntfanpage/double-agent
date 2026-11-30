import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
rows=json.load(open('/tmp/wd/films_raw.json'))
ROOT={'animated':'wd:Q202866','superhero':'wd:Q1535153','scifi':'wd:Q471839','fantasy':'wd:Q157394'}
for g,root in ROOT.items():
    q=f'''SELECT ?f ?label ?sl ?date ?img WHERE {{ ?f wdt:P136/wdt:P279* {root} . ?f wdt:P31 ?t . VALUES ?t {{ wd:Q11424 wd:Q20650540 wd:Q29168811 wd:Q202866 wd:Q24869 wd:Q17013749 wd:Q1047299 wd:Q226730 }}
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 15) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{{?f wdt:P577 ?date}} OPTIONAL{{?f wdt:P18 ?img}} }}'''
    b=sq(q,tries=5) or [];rows[g]+=b;print(g,len(b),flush=True)
json.dump(rows,open('/tmp/wd/films_raw.json','w'))
ids=sorted({r['f']['value'].split('/')[-1] for rs in rows.values() for r in rs});print('films',len(ids))
D={}
for i in range(0,len(ids),700):
    vals=' '.join('wd:'+x for x in ids[i:i+700])
    b=sq(f'SELECT ?f ?d WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P57 ?d }}',tries=8) or []
    for x in b: D.setdefault(x['f']['value'].split('/')[-1],[]).append(x['d']['value'].split('/')[-1])
dirs=sorted({d for v in D.values() for d in v})
names={}
for i in range(0,len(dirs),800):
    vals=' '.join('wd:'+x for x in dirs[i:i+800])
    b=sq(f'SELECT ?d ?l WHERE {{ VALUES ?d {{ {vals} }} ?d rdfs:label ?l FILTER(lang(?l) IN ("en","mul")) }}',tries=8) or []
    for x in b:
        if x['l'].get('xml:lang')=='en' or x['d']['value'].split('/')[-1] not in names: names[x['d']['value'].split('/')[-1]]=x['l']['value']
json.dump({'dir':D,'names':names},open('/tmp/wd/films_dir.json','w'));print('directed',len(D))
