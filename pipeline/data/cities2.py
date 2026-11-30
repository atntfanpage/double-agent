import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
q='''SELECT ?c ?label ?pop ?country ?lat ?sl ?img WHERE {
  ?c wikibase:sitelinks ?sl . FILTER(?sl >= 70)
  ?c wdt:P31 ?k . VALUES ?k { wd:Q515 wd:Q1549591 wd:Q5119 wd:Q7930989 wd:Q1093829 wd:Q15284 wd:Q484170 wd:Q747074 wd:Q3957 wd:Q13218690 wd:Q1115575 wd:Q262166 wd:Q2039348 wd:Q12813115 wd:Q1906268 wd:Q5153359 wd:Q15078955 wd:Q1352230 wd:Q1549591 wd:Q42744322 wd:Q2074737 wd:Q1637706 }
  ?c wdt:P17 ?country . OPTIONAL { ?c wdt:P1082 ?pop }
  ?c rdfs:label ?label . FILTER(lang(?label) IN ("en","mul"))
  OPTIONAL { ?c p:P625/psv:P625/wikibase:geoLatitude ?lat }
  OPTIONAL { ?c wdt:P18 ?img }
}'''
b=sq(q,tries=3);print(len(b or []));json.dump(b or [],open('/tmp/wd/cities_raw2.json','w'))
q='''SELECT ?k ?label ?cap ?iso WHERE { ?k wdt:P31 wd:Q3624078 . ?k rdfs:label ?label . FILTER(lang(?label) IN ("en","mul")) OPTIONAL{?k wdt:P36 ?cap} OPTIONAL{?k wdt:P297 ?iso} }'''
b=sq(q);json.dump(b,open('/tmp/wd/countries_raw.json','w'));print(len(b))
