import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
base=sq("""SELECT ?x ?label ?sl ?start ?end ?country WHERE{
 ?x wdt:P31/wdt:P279? wd:Q5398426; wikibase:sitelinks ?sl FILTER(?sl>=12)
 ?x rdfs:label ?label FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL{?x wdt:P580 ?start} OPTIONAL{?x wdt:P582 ?end} OPTIONAL{?x wdt:P495 ?country} }""",timeout=250)
print('base',len(base or []))
qs=sorted({b['x']['value'].split('/')[-1] for b in base})
G={}
for i in range(0,len(qs),1500):
    vals=' '.join('wd:'+q for q in qs[i:i+1500])
    for prop,tag in [('P136','G:'),('P449','N:'),('P31','T:')]:
        g=sq(f"SELECT ?x ?g WHERE{{VALUES ?x{{{vals}}} ?x wdt:{prop} ?g}}") or []
        for b in g: G.setdefault(b['x']['value'].split('/')[-1],[]).append(tag+b['g']['value'].split('/')[-1])
json.dump({'base':base,'g':G},open('tv_raw.json','w'))
