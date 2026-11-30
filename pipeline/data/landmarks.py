import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
K={'castle':('Q23413',12),'fortress':('Q57831',12),'palace':('Q16560',12),'cathedral':('Q2977',12),'church':('Q16970',22),'mosque':('Q32815',10),
 'temple':('Q44539',10),'hindu':('Q842402',8),'buddhist':('Q5393308',8),'skyscraper':('Q11303',12),'tower':('Q12518',12),'bridge':('Q12280',12),
 'lighthouse':('Q39715',8),'stadium':('Q483110',18),'museum':('Q33506',20),'monument':('Q4989906',15)}
out={}
for k,(q,m) in K.items():
    b=sq(f"""SELECT ?x ?label ?sl ?country ?inc ?h ?img ?whs ?coord WHERE{{
 ?x wdt:P31/wdt:P279? wd:{q}; wikibase:sitelinks ?sl. FILTER(?sl>={m})
 ?x rdfs:label ?label FILTER(lang(?label) IN ("en","mul"))
 OPTIONAL{{?x wdt:P17 ?country}} OPTIONAL{{?x wdt:P571 ?inc}} OPTIONAL{{?x wdt:P2048 ?h}} OPTIONAL{{?x wdt:P18 ?img}}
 OPTIONAL{{?x wdt:P1435 ?whs FILTER(?whs=wd:Q9259)}} OPTIONAL{{?x wdt:P625 ?coord}} }}""")
    out[k]=b or [];print(k,len(out[k]),flush=True)
json.dump(out,open('/tmp/wd/landmarks_raw.json','w'))
