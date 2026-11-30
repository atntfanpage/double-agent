import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
g=json.load(open('/tmp/wd/games_raw.json'));ids=sorted({r['f']['value'].split('/')[-1] for rs in g.values() for r in rs})
P={}
for i in range(0,len(ids),700):
    vals=' '.join('wd:'+x for x in ids[i:i+700])
    b=sq(f'SELECT ?f ?p WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P400 ?p }}',tries=8) or []
    for x in b: P.setdefault(x['f']['value'].split('/')[-1],[]).append(x['p']['value'].split('/')[-1])
json.dump(P,open('/tmp/wd/games_plat.json','w'));print('platforms for',len(P))
m=json.load(open('/tmp/wd/music_raw.json'))
ids=sorted({r['f']['value'].split('/')[-1] for rs in m.values() for r in rs})
M={'inc':{},'born':{},'genre':{}}
for i in range(0,len(ids),600):
    vals=' '.join('wd:'+x for x in ids[i:i+600])
    for k,q in [('inc',f'SELECT ?f (MIN(?d) AS ?v) WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P571 ?d }} GROUP BY ?f'),('born',f'SELECT ?f (MIN(?d) AS ?v) WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P569 ?d }} GROUP BY ?f')]:
        b=sq(q,tries=8) or []
        for x in b: M[k][x['f']['value'].split('/')[-1]]=x['v']['value'][:4]
    b=sq(f'SELECT ?f ?g WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P136 ?g }}',tries=8) or []
    for x in b: M['genre'].setdefault(x['f']['value'].split('/')[-1],[]).append(x['g']['value'].split('/')[-1])
json.dump(M,open('/tmp/wd/music_extra.json','w'));print({k:len(v) for k,v in M.items()})
