import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
rows=json.load(open('/tmp/wd/films_raw.json'))
ids=sorted({r['f']['value'].split('/')[-1] for rs in rows.values() for r in rs})
facts={'oscar':set(),'pixar':set(),'disney':set(),'book':set(),'series':{}}
B=600
for i in range(0,len(ids),B):
    vals=' '.join('wd:'+x for x in ids[i:i+B])
    for k,q in [('oscar',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P166 ?a . ?a wdt:P31 wd:Q19020 . }}'),
                ('pixar',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P272 wd:Q127552 }}'),
                ('disney',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P272 wd:Q1047410 }}'),
                ('book',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P144 ?w . ?w wdt:P31/wdt:P279* wd:Q7725634 . }}')]:
        b=sq(q,tries=8)
        if b is None: print('FAILED',k,i)
        facts[k]|={x['f']['value'].split('/')[-1] for x in (b or [])}
    b=sq(f'SELECT ?f ?s WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P179 ?s }}',tries=8) or []
    for x in b: facts['series'][x['f']['value'].split('/')[-1]]=x['s']['value'].split('/')[-1]
print({k:len(v) for k,v in facts.items()},flush=True)
ss=sorted(set(facts['series'].values()));size={}
for i in range(0,len(ss),400):
    vals=' '.join('wd:'+x for x in ss[i:i+400])
    b=sq(f'SELECT ?s (COUNT(DISTINCT ?f) AS ?n) WHERE {{ VALUES ?s {{ {vals} }} ?f wdt:P179 ?s . }} GROUP BY ?s',tries=8) or []
    for x in b: size[x['s']['value'].split('/')[-1]]=int(x['n']['value'])
facts={k:(sorted(v) if isinstance(v,set) else v) for k,v in facts.items()};facts['size']=size
json.dump(facts,open('/tmp/wd/films_facts.json','w'));print('sizes',len(size))
