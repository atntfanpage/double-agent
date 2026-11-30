import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
G={'animated':'wd:Q202866 wd:Q29168811 wd:Q20650540','superhero':'wd:Q1535153','scifi':'wd:Q471839','fantasy':'wd:Q157394'}
rows={}
for g,vals in G.items():
    q=f'''SELECT ?f ?label ?sl ?date ?img WHERE {{ VALUES ?g {{ {vals} }} ?f wdt:P136 ?g . ?f wdt:P31 ?t . VALUES ?t {{ wd:Q11424 wd:Q202866 wd:Q24869 wd:Q29168811 wd:Q20650540 wd:Q226730 }}
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 12) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{{?f wdt:P577 ?date}} OPTIONAL{{?f wdt:P18 ?img}} }}'''
    rows[g]=sq(q,tries=6) or [];print(g,len(rows[g]),flush=True)
q='''SELECT ?f ?label ?sl ?date ?img WHERE { VALUES ?t { wd:Q29168811 wd:Q202866 wd:Q20650540 } ?f wdt:P31 ?t .
 ?f wikibase:sitelinks ?sl . FILTER(?sl >= 12) ?f rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) OPTIONAL{?f wdt:P577 ?date} OPTIONAL{?f wdt:P18 ?img} }'''
b=sq(q,tries=6) or [];rows['animated']+=b;print('animated by type',len(b))
json.dump(rows,open('/tmp/wd/films_raw.json','w'))
