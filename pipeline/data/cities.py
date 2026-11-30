import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq,V
rows=[]
for lo,hi in [(150000,250000),(250000,500000),(500000,1000000),(1000000,100000000)]:
    q=f'''SELECT ?c ?label ?pop ?country ?lat ?sl ?img WHERE {{
  ?c wdt:P1082 ?pop . FILTER(?pop >= {lo} && ?pop < {hi})
  ?c wdt:P31 ?k . VALUES ?k {{ wd:Q515 wd:Q1549591 wd:Q1637706 wd:Q200250 wd:Q5119 wd:Q7930989 wd:Q1093829 wd:Q15284 wd:Q1066984 wd:Q22865 wd:Q174844 wd:Q1200957 wd:Q2264924 wd:Q50330360 wd:Q747074 wd:Q3957 wd:Q13218690 wd:Q3184121 wd:Q15078955 wd:Q1352230 }}
  ?c wdt:P17 ?country .
  ?c rdfs:label ?label . FILTER(lang(?label) IN ("en","mul"))
  OPTIONAL {{ ?c p:P625/psv:P625/wikibase:geoLatitude ?lat }}
  ?c wikibase:sitelinks ?sl .
  OPTIONAL {{ ?c wdt:P18 ?img }}
}}'''
    b=sq(q,tries=3)
    if b: rows+=b
    print(lo,len(b or []),flush=True)
json.dump(rows,open('/tmp/wd/cities_raw.json','w'))
