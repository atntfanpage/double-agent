import json,collections,re,sys,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
cs=json.load(open('/tmp/wd/cities.json'))
# the same place listed twice (e.g. 'New York' and 'New York City'): keep one, keep the other name as an alias
byq={}
for c in sorted(cs,key=lambda c:-c['sl']):
    if c.get('q') and c['q'] in byq: byq[c['q']].setdefault('extra',[]).append(c['name']);c['drop']=1
    elif c.get('q'): byq[c['q']]=c
cs=[c for c in cs if not c.get('drop') and not re.search(r'(metropolitan area|urban area|agglomeration|^Greater |metropolitan region|conurbation|District|Province|Prefecture|County|Region|Governorate)',c['name'],re.I)]
cr=json.load(open('/tmp/wd/countries_raw.json'))
caps=collections.defaultdict(set)   # by ISO code, so 'Netherlands' and 'Kingdom of the Netherlands' agree
for b in cr:
    if 'cap' in b and 'iso' in b: caps[b['iso']['value']].add(b['cap']['value'].split('/')[-1])
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
# same name: the best-known keeps the plain name, others get ", Country"
byk=collections.defaultdict(list)
for c in cs: byk[key(c['name'])].append(c)
for k,l in byk.items():
    l.sort(key=lambda c:-c['sl'])
    for c in l[1:]: c['name']=f"{c['name']}, {c['country']}"
# old hand-made entries that the data lacks (small Olympic towns etc.)
old=json.load(open('/tmp/wd/old_cities.json'))
have={key(c['name']) for c in cs}|{key(x) for c in cs for x in c.get('extra',[])}
for o in old:
    if key(o['name']) in have: continue
    cs.append({'q':None,'name':o['name'],'iso':o['iso'],'country':o['country'],'cont':o['cont'],'pop':0,'lat':o.get('lat'),'sl':60,'img':None,'cq':None,'oldcap':o['cap'],'alias':o['alias']})
olda={key(o['name']):o['alias'] for o in old}
olda.setdefault('newyorkcity',[]);olda['newyorkcity']+=['nyc','new york','big apple']
olda.setdefault('hochiminhcity',[]);olda['hochiminhcity']+=['ho chi minh','saigon','hcmc']
for c in cs:
    c['alias']=list(dict.fromkeys((c.get('alias') or [])+olda.get(key(c['name'].split(',')[0]),[])+c.get('extra',[])+[a for x in c.get('extra',[]) for a in olda.get(key(x),[])]))
    if ',' in c['name']: c['alias'].append(c['name'].split(',')[0]+' '+c['country'])
ob=tiers([c['sl'] for c in cs],[250,170,115,85]);[c.__setitem__('ob',o) for c,o in zip(cs,ob)]
S=lambda f:{c['name'] for c in cs if f(c)}
capital=S(lambda c:(c['q'] in caps.get(c['iso'],())) or c.get('oldcap'))
best={}
for c in cs:
    if c['pop'] and (c['country'] not in best or c['pop']>best[c['country']]['pop']): best[c['country']]=c
largest={c['name'] for c in best.values() if c['name'] not in capital}
def hosts(lst): 
    out=set()
    for n,iso in lst:
        m=[c for c in cs if key(c['name'].split(',')[0])==key(n) and c['iso']==iso]
        if m: out.add(m[0]['name'])
        else: print('host missing',n)
    return out
summer=hosts([('Athens','GR'),('Paris','FR'),('St. Louis','US'),('London','GB'),('Stockholm','SE'),('Antwerp','BE'),('Amsterdam','NL'),('Los Angeles','US'),('Berlin','DE'),('Helsinki','FI'),('Melbourne','AU'),('Rome','IT'),('Tokyo','JP'),('Mexico City','MX'),('Munich','DE'),('Montreal','CA'),('Moscow','RU'),('Seoul','KR'),('Barcelona','ES'),('Atlanta','US'),('Sydney','AU'),('Beijing','CN'),('Rio de Janeiro','BR')])
winter=hosts([('Chamonix','FR'),('St. Moritz','CH'),('Lake Placid','US'),('Garmisch-Partenkirchen','DE'),('Oslo','NO'),("Cortina d'Ampezzo",'IT'),('Innsbruck','AT'),('Grenoble','FR'),('Sapporo','JP'),('Sarajevo','BA'),('Calgary','CA'),('Albertville','FR'),('Lillehammer','NO'),('Nagano','JP'),('Salt Lake City','US'),('Turin','IT'),('Vancouver','CA'),('Sochi','RU'),('Pyeongchang','KR'),('Beijing','CN'),('Milan','IT')])
wc=hosts([('Montevideo','UY'),('Rome','IT'),('Paris','FR'),('Rio de Janeiro','BR'),('Stockholm','SE'),('Santiago','CL'),('London','GB'),('Mexico City','MX'),('Munich','DE'),('Buenos Aires','AR'),('Madrid','ES'),('Los Angeles','US'),('Berlin','DE'),('Moscow','RU'),('Johannesburg','ZA'),('Yokohama','JP')])
BIG={'China','India','United States','Indonesia','Pakistan','Nigeria','Brazil','Bangladesh','Russia','Ethiopia','Mexico','Japan','Egypt','Philippines','DR Congo','Vietnam'}
TH=[('europe','r',1,'Cities in Europe','Continent',S(lambda c:c['cont']=='europe')),
 ('asia','r',1,'Cities in Asia','Continent',S(lambda c:c['cont']=='asia')),
 ('africa','r',1,'Cities in Africa','Continent',S(lambda c:c['cont']=='africa')),
 ('namerica','r',1,'Cities in North or Central America and the Caribbean','Continent',S(lambda c:c['cont']=='namerica')),
 ('samerica','r',2,'Cities in South America','Continent',S(lambda c:c['cont']=='samerica')),
 ('oceania','r',2,'Cities in Australia and the Pacific','Continent',S(lambda c:c['cont']=='oceania')),
 ('capital','c',1,'A national capital','Status',capital),
 ('largest','c',2,'The biggest city in its country, but not the capital','Status',largest),
 ('south','c',1,'In the Southern Hemisphere','Hemisphere',S(lambda c:c['lat'] is not None and c['lat']<0)),
 ('million','c',1,'Population over one million','Size',S(lambda c:c['pop']>=1e6)),
 ('m5','c',2,'Population over five million','Size',S(lambda c:c['pop']>=5e6)),
 ('bigcountry','c',2,'In a country of over 100 million people','Country',S(lambda c:c['country'] in BIG)),
 ('olympics','c',2,'Has hosted the Summer Olympics','Big events',summer),
 ('winter','c',2,'Has hosted the Winter Olympics','Big events',winter),
 ('wcfinal','c',2,"Has hosted a men's football World Cup final",'Big events',wc)]
for t in TH: print(t[0],len(t[5]))
js=emit('CITY_DATA',cs,TH)
open('/tmp/wd/cities.js','w').write(js);print(len(cs),'entities',len(js)//1024,'KB')
json.dump({c['name']:c['img'] for c in cs if c.get('img')},open('/tmp/wd/cities_img.json','w'),ensure_ascii=False)
