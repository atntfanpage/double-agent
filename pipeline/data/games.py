import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
G={'platformer':['Q828322'],'racing':['Q860750','Q18759108'],'shooter':['Q185029','Q380266','Q4282636','Q1044478'],'sports':['Q868217'],
   'rpg':['Q744038','Q1422746','Q175173','Q1529437'],'sim':['Q1610017','Q1199309','Q588289','Q1036289','Q1198141','Q578868'],'puzzle':['Q54767'],
   'fighting':['Q846224','Q401831'],'action':['Q343568','Q333967','Q858523','Q1163960'],'strategy':['Q472055','Q208189']}
rows={}
for g,ids in G.items():
    vals=' '.join('wd:'+x for x in ids)
    q=f'''SELECT ?f ?label ?sl ?date WHERE {{ VALUES ?g {{ {vals} }} ?f wdt:P136 ?g . ?f wdt:P31 wd:Q7889 .
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 10) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{{?f wdt:P577 ?date}} }}'''
    b=sq(q,tries=6) or [];rows[g]=b;print(g,len(b),flush=True)
json.dump(rows,open('/tmp/wd/games_raw.json','w'))
ids=sorted({r['f']['value'].split('/')[-1] for rs in rows.values() for r in rs});print('games',len(ids))
F={'nintendo':set(),'arcade':set(),'open':set(),'film':set()}
for i in range(0,len(ids),600):
    vals=' '.join('wd:'+x for x in ids[i:i+600])
    for k,q in [('nintendo',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} {{?f wdt:P123 wd:Q8093}} UNION {{?f wdt:P178 wd:Q8093}} }}'),
                ('arcade',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P400 ?p . ?p wdt:P31*/wdt:P279* wd:Q192851 }}'),
                ('open',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} {{?f wdt:P136 wd:Q867123}} UNION {{?f wdt:P4151 wd:Q867123}} }}'),
                ('film',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?m wdt:P144 ?f . ?m wdt:P31/wdt:P279? wd:Q11424 }}')]:
        b=sq(q,tries=8);
        if b is None: print('FAILED',k,i)
        F[k]|={x['f']['value'].split('/')[-1] for x in (b or [])}
print({k:len(v) for k,v in F.items()})
json.dump({k:sorted(v) for k,v in F.items()},open('/tmp/wd/games_facts.json','w'))
