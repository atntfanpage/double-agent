import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
base=sq("""SELECT ?x ?label ?sl ?country ?inc ?league ?city WHERE{
 ?x wdt:P31 wd:Q476028; wikibase:sitelinks ?sl FILTER(?sl>=10)
 ?x rdfs:label ?label FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL{?x wdt:P17 ?country} OPTIONAL{?x wdt:P571 ?inc} OPTIONAL{?x wdt:P118 ?league} OPTIONAL{?x wdt:P159 ?city} }""",timeout=250)
print('base',len(base or []))
json.dump(base,open('clubs_raw.json','w'))
