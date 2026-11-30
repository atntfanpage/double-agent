import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
raw=json.load(open('/tmp/wd/wonders_raw.json'))
qs={kind:sorted({b['x']['value'].split('/')[-1] for b in rows}) for kind,rows in raw.items()}
norm={}
for kind,prop in [('river','P2043'),('mountain','P2044'),('volcano','P2044')]:
    ids=qs[kind]
    for i in range(0,len(ids),1500):
        vals=' '.join('wd:'+x for x in ids[i:i+1500])
        b=sq(f'SELECT ?x (MAX(?v) AS ?m) WHERE {{ VALUES ?x {{ {vals} }} ?x p:{prop}/psn:{prop}/wikibase:quantityAmount ?v . }} GROUP BY ?x',tries=4) or []
        for x in b: norm[(kind,x['x']['value'].split('/')[-1])]=float(x['m']['value'])
    print(kind,sum(1 for k in norm if k[0]==kind),flush=True)
json.dump({f'{k}|{q}':v for (k,q),v in norm.items()},open('/tmp/wd/wonders_norm.json','w'))
