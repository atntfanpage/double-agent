import sys,json,re,unicodedata;sys.path.insert(0,'/tmp/img');from sq import sq
cs=json.load(open('/tmp/wd/cities.json'));old=json.load(open('/tmp/wd/old_cities.json'))
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
have={key(c['name']) for c in cs}
miss=[o for o in old if key(o['name']) not in have]
LBL={'New York':'New York City','Monaco City':'Monaco','Odesa':'Odesa','Zurich':'Zürich','Marrakesh':'Marrakesh','Cebu':'Cebu City','Penang':'George Town','Oaxaca':'Oaxaca de Juárez','St. Moritz':'St. Moritz','Halifax':'Halifax','Queenstown':'Queenstown'}
vals=' '.join('"%s"@en'%LBL.get(o['name'],o['name']).replace('"','') for o in miss)
b=sq(f'''SELECT ?l ?c ?pop ?lat ?sl ?img ?country WHERE {{ VALUES ?l {{ {vals} }} ?c rdfs:label ?l . ?c wdt:P625 ?co . ?c wikibase:sitelinks ?sl . ?c wdt:P17 ?country .
 OPTIONAL{{?c wdt:P1082 ?pop}} OPTIONAL {{ ?c p:P625/psv:P625/wikibase:geoLatitude ?lat }} OPTIONAL{{?c wdt:P18 ?img}} }}''',tries=4) or []
best={}
for x in b:
    l=x['l']['value'];sl=int(x['sl']['value'])
    if l not in best or sl>best[l]['sl']: best[l]={'q':x['c']['value'].split('/')[-1],'sl':sl,'pop':float(x['pop']['value']) if 'pop' in x else 0,'lat':float(x['lat']['value']) if 'lat' in x else None,'img':x['img']['value'].split('FilePath/')[1] if 'img' in x else None,'cq':x['country']['value'].split('/')[-1]}
for o in miss:
    w=best.get(LBL.get(o['name'],o['name']))
    if not w: print('none',o['name']);continue
    cs.append({'q':w['q'],'name':o['name'],'iso':o['iso'],'country':o['country'],'cont':o['cont'],'pop':w['pop'],'lat':w['lat'],'sl':w['sl'],'img':w['img'],'cq':w['cq']})
    print(o['name'],int(w['pop']),w['sl'])
json.dump(cs,open('/tmp/wd/cities.json','w'),ensure_ascii=False)
