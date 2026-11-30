import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
rows=[]
for lo,hi in [(15,25),(25,45),(45,10000)]:
    q=f'''SELECT ?f ?label ?sl ?date ?g WHERE {{ ?f wdt:P31 wd:Q7889 . ?f wikibase:sitelinks ?sl . FILTER(?sl >= {lo} && ?sl < {hi})
 ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{{?f wdt:P577 ?date}} OPTIONAL{{?f wdt:P136 ?g}} }}'''
    b=sq(q,tries=6) or [];rows+=b;print(lo,len(b),flush=True)
json.dump(rows,open('/tmp/wd/games_all.json','w'))
gs=sorted({r['g']['value'].split('/')[-1] for r in rows if 'g' in r});print('genres',len(gs))
ROOT={'platformer':['Q828322'],'racing':['Q860750'],'shooter':['Q4282636','Q185029','Q380266','Q1044478','Q30607131'],'sports':['Q868217'],'rpg':['Q744038'],
 'sim':['Q1610017','Q25397095','Q21030988'],'puzzle':['Q54767'],'fighting':['Q846224','Q401831'],'action':['Q343568','Q270948'],'strategy':['Q472055','Q1189206']}
gmap={}
for k,roots in ROOT.items():
    vals=' '.join('wd:'+x for x in gs);rv=' '.join('wd:'+x for x in roots)
    b=sq(f'SELECT DISTINCT ?g WHERE {{ VALUES ?g {{ {vals} }} VALUES ?r {{ {rv} }} ?g wdt:P279* ?r }}',tries=6) or []
    for x in b: gmap.setdefault(x['g']['value'].split('/')[-1],[]).append(k)
json.dump(gmap,open('/tmp/wd/games_gmap.json','w'));print('mapped genres',len(gmap))
ids=sorted({r['f']['value'].split('/')[-1] for r in rows});print('games',len(ids))
F={'nintendo':set()};P={}
for i in range(0,len(ids),700):
    vals=' '.join('wd:'+x for x in ids[i:i+700])
    for x in (sq(f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} {{?f wdt:P123 wd:Q8093}} UNION {{?f wdt:P178 wd:Q8093}} }}',tries=8) or []): F['nintendo'].add(x['f']['value'].split('/')[-1])
    for x in (sq(f'SELECT ?f ?p WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P400 ?p }}',tries=8) or []): P.setdefault(x['f']['value'].split('/')[-1],[]).append(x['p']['value'].split('/')[-1])
json.dump({'nintendo':sorted(F['nintendo'])},open('/tmp/wd/games_facts.json','w'));json.dump(P,open('/tmp/wd/games_plat.json','w'));print('nintendo',len(F['nintendo']),'plat',len(P))
