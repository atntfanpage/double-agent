import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
rows={}
q='''SELECT ?f ?label ?sl ?start ?c WHERE { VALUES ?t { wd:Q215380 wd:Q5741069 wd:Q216337 wd:Q641066 wd:Q9212979 } ?f wdt:P31 ?t . FILTER EXISTS { { ?f wdt:P264 [] } UNION { ?f wdt:P136 [] } }
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 15) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{?f wdt:P2031 ?start} OPTIONAL{?f wdt:P495 ?c} }'''
b=sq(q,tries=6) or [];rows['band']=b;print('band',len(b),flush=True)
rows['solo']=[]
for occ in ['Q177220','Q2252262','Q488205']:
    q=f'''SELECT ?f ?label ?sl ?start ?c WHERE {{ ?f wdt:P106 wd:{occ} . ?f wdt:P31 wd:Q5 . FILTER EXISTS {{ ?f wdt:P264 [] }}
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 22) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{{?f wdt:P2031 ?start}} OPTIONAL{{?f wdt:P27 ?c}} }}'''
    b=sq(q,tries=6) or [];rows['solo']+=b;print('solo',occ,len(b),flush=True)
json.dump(rows,open('/tmp/wd/music_raw.json','w'))
ids=sorted({r['f']['value'].split('/')[-1] for rs in rows.values() for r in rs});print('acts',len(ids))
F={'grammy':set(),'rockhall':set()}
for i in range(0,len(ids),600):
    vals=' '.join('wd:'+x for x in ids[i:i+600])
    for k,q in [('grammy',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P166 ?a . ?a wdt:P31 ?gt . VALUES ?gt {{ wd:Q41254 wd:Q1542160 }} }}'),
                ('rockhall',f'SELECT DISTINCT ?f WHERE {{ VALUES ?f {{ {vals} }} ?f wdt:P166 wd:Q179191 }}')]:
        b=sq(q,tries=8)
        if b is None: print('FAILED',k,i)
        F[k]|={x['f']['value'].split('/')[-1] for x in (b or [])}
print({k:len(v) for k,v in F.items()})
json.dump({k:sorted(v) for k,v in F.items()},open('/tmp/wd/music_facts.json','w'))
