import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
G={'animated':'wd:Q202866 wd:Q581714 wd:Q29168811 wd:Q17013749 wd:Q1047299','superhero':'wd:Q1535153','scifi':'wd:Q471839 wd:Q2973181 wd:Q1268687','fantasy':'wd:Q157394 wd:Q1484209 wd:Q2973202 wd:Q20442589'}
rows={}
for g,vals in G.items():
    q=f'''SELECT ?f ?label ?sl ?date ?img WHERE {{ VALUES ?g {{ {vals} }} ?f wdt:P136 ?g . ?f wdt:P31 ?t . VALUES ?t {{ wd:Q11424 wd:Q202866 wd:Q24869 wd:Q29168811 }}
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 12) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{{?f wdt:P577 ?date}} OPTIONAL{{?f wdt:P18 ?img}} }}'''
    b=sq(q,tries=4) or [];rows[g]=b;print(g,len(b),flush=True)
q='''SELECT ?f ?label ?sl ?date ?img WHERE { VALUES ?t { wd:Q29168811 wd:Q202866 wd:Q17013749 wd:Q1047299 } ?f wdt:P31 ?t .
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 12) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{?f wdt:P577 ?date} OPTIONAL{?f wdt:P18 ?img} }'''
b=sq(q,tries=4) or [];rows['animated']+=b;print('animated by type',len(b),flush=True)
json.dump(rows,open('/tmp/wd/films_raw.json','w'))
ids=sorted({r['f']['value'].split('/')[-1] for rs in rows.values() for r in rs});print('films',len(ids))
facts={'oscar':set(),'pixar':set(),'disney':set(),'book':set(),'series':{}}
for i in range(0,len(ids),1500):
    vals=' '.join('wd:'+x for x in ids[i:i+1500])
    for k,q in [('oscar',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f p:P166 ?st . ?st ps:P166 ?a . ?a wdt:P31 wd:Q19020 . }}'),
                ('pixar',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P272 wd:Q127552 }}'),
                ('disney',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P272 wd:Q1047410 }}'),
                ('book',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P144 ?w . ?w wdt:P31/wdt:P279* wd:Q7725634 . }}')]:
        b=sq(q,tries=4) or [];facts[k]|={x['f']['value'].split('/')[-1] for x in b}
    b=sq(f'SELECT ?f ?s WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P179 ?s }}',tries=4) or []
    for x in b: facts['series'][x['f']['value'].split('/')[-1]]=x['s']['value'].split('/')[-1]
print({k:len(v) for k,v in facts.items()})
# how many films each series has (all films, not only ours)
ss=sorted(set(facts['series'].values()));size={}
for i in range(0,len(ss),1000):
    vals=' '.join('wd:'+x for x in ss[i:i+1000])
    b=sq(f'SELECT ?s (COUNT(DISTINCT ?f) AS ?n) WHERE {{ VALUES ?s {{ {vals} }} ?f wdt:P179 ?s . ?f wdt:P31/wdt:P279? wd:Q11424 . }} GROUP BY ?s',tries=4) or []
    for x in b: size[x['s']['value'].split('/')[-1]]=int(x['n']['value'])
facts={k:(sorted(v) if isinstance(v,set) else v) for k,v in facts.items()};facts['size']=size
json.dump(facts,open('/tmp/wd/films_facts.json','w'));print('series sizes',len(size))
