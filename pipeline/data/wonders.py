import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
CL={'river':'wd:Q4022 wd:Q573344 wd:Q47521','mountain':'wd:Q8502 wd:Q207326 wd:Q1437459 wd:Q46831 wd:Q11762356 wd:Q1595289','volcano':'wd:Q8072 wd:Q169358 wd:Q212057 wd:Q190869 wd:Q159954 wd:Q2972486','lake':'wd:Q23397 wd:Q188025 wd:Q204324 wd:Q211302 wd:Q9019918 wd:Q1140845 wd:Q165','desert':'wd:Q8514 wd:Q2280192','waterfall':'wd:Q34038 wd:Q2306047'}
out={}
for kind,vals in CL.items():
    q=f'''SELECT ?x ?label ?sl ?cont ?country ?elev ?len ?area ?img WHERE {{
 VALUES ?k {{ {vals} }} ?x wdt:P31 ?k . ?x wikibase:sitelinks ?sl . FILTER(?sl >= 12)
 ?x rdfs:label ?label . FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL {{ ?x wdt:P30 ?cont }} OPTIONAL {{ ?x wdt:P17 ?country }}
 OPTIONAL {{ ?x wdt:P2044 ?elev }} OPTIONAL {{ ?x wdt:P2043 ?len }} OPTIONAL {{ ?x wdt:P2046 ?area }} OPTIONAL {{ ?x wdt:P18 ?img }} }}'''
    b=sq(q,tries=4) or [];out[kind]=b;print(kind,len(b),flush=True)
json.dump(out,open('/tmp/wd/wonders_raw.json','w'))
q='''SELECT ?x ?label WHERE { VALUES ?x { wd:Q15 wd:Q48 wd:Q46 wd:Q49 wd:Q18 wd:Q538 wd:Q55643 wd:Q51 wd:Q3960 wd:Q27611 wd:Q828 } ?x rdfs:label ?label FILTER(lang(?label) IN ("en","mul")) }'''
print(sq(q))
