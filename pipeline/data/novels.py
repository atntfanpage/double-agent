import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
# novels: items that are novels (P31 novel, or literary work with form "novel")
base=sq("""SELECT ?x ?label ?sl ?pub ?lang ?auth ?alabel WHERE{
 {?x wdt:P31 wd:Q8261} UNION {VALUES ?form{wd:Q8261 wd:Q149537 wd:Q7797293} ?x wdt:P31 wd:Q7725634; wdt:P7937 ?form}
 ?x wikibase:sitelinks ?sl FILTER(?sl>=10)
 ?x rdfs:label ?label FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL{?x wdt:P577 ?pub} OPTIONAL{?x wdt:P407 ?lang}
 OPTIONAL{?x wdt:P50 ?auth. ?auth rdfs:label ?alabel FILTER(lang(?alabel) IN ("en","mul"))} }""",timeout=250)
print('base',len(base or []))
qs=sorted({b['x']['value'].split('/')[-1] for b in base})
G={}
for i in range(0,len(qs),1500):
    vals=' '.join('wd:'+q for q in qs[i:i+1500])
    g=sq(f"SELECT ?x ?g WHERE{{VALUES ?x{{{vals}}} ?x wdt:P136 ?g}}") or []
    for b in g: G.setdefault(b['x']['value'].split('/')[-1],[]).append(b['g']['value'].split('/')[-1])
    f=sq(f"SELECT ?x WHERE{{VALUES ?x{{{vals}}} ?film wdt:P144 ?x; wdt:P31/wdt:P279? wd:Q11424}}") or []
    for b in f: G.setdefault(b['x']['value'].split('/')[-1],[]).append('FILM')
    s=sq(f"SELECT ?x WHERE{{VALUES ?x{{{vals}}} ?x wdt:P179 ?s}}") or []
    for b in s: G.setdefault(b['x']['value'].split('/')[-1],[]).append('SERIES')
    # author's nationality
    n=sq(f"SELECT ?x ?c WHERE{{VALUES ?x{{{vals}}} ?x wdt:P50 ?a. ?a wdt:P27 ?c}}") or []
    for b in n: G.setdefault(b['x']['value'].split('/')[-1],[]).append('NAT:'+b['c']['value'].split('/')[-1])
json.dump({'base':base,'g':G},open('novels_raw.json','w'))
