import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
d=json.load(open('clubs_raw.json'));iso=json.load(open('iso.json'));cr=json.load(open('countries_raw.json'))
qiso={b['k']['value'].split('/')[-1]:b['iso']['value'] for b in cr if 'iso' in b}
qiso.update({'Q21':'gb','Q22':'gb','Q25':'gb','Q26':'gb'})
E={}
for b in d:
    q=b['x']['value'].split('/')[-1];lab=b['label']['value']
    e=E.setdefault(q,{'q':q,'name':lab,'sl':int(b['sl']['value']),'year':None,'cs':set()})
    if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',lab): e['name']=lab
    if 'inc' in b:
        m=re.match(r'(\d+)-',b['inc']['value'])
        if m: y=int(m.group(1));e['year']=y if e['year'] is None else min(e['year'],y)
    if 'country' in b: e['cs'].add(b['country']['value'].split('/')[-1])
UK=json.load(open('clubs_uk.json'))
for e in E.values():
    if 'Q145' in e['cs'] and e['q'] in UK: e['cs']={UK[e['q']]}
    elif 'Q145' in e['cs']: e['cs']=set()  # UK club we cannot place in England, Scotland, Wales or NI
es=[e for e in E.values() if e['year'] and e['cs'] and not re.match(r'^Q\d+$',e['name']) and 1850<e['year']<2026]
# women's and youth teams would duplicate club names
es=[e for e in es if not re.search(r"\b(Women|Ladies|Féminin|Femenino|Feminino|Frauen|Femminile|U-?\d\d|II|B|Juvenil|Castilla|Primavera)\b| C$|reserves",e['name'],re.I)]
byk=collections.defaultdict(list)
for e in es: byk[e['name']].append(e)
es=[sorted(l,key=lambda e:-e['sl'])[0] for l in byk.values()]
SUF=r'\s+(F\.?\s?C\.?|A\.?F\.?C\.?|S\.?C\.?|C\.?F\.?|S\.?K\.?|Club de Fútbol|Football Club|Futebol Clube|Fútbol Club|Calcio|J\.K\.|SAD)$'
for e in es:
    full=e['name'];short=re.sub(SUF,'',full).strip()
    if short!=full and len(short)>2: e['name']=short;e['full']=full
byk=collections.defaultdict(list)
for e in es: byk[e['name']].append(e)
es=[sorted(l,key=lambda e:-e['sl'])[0] for l in byk.values()]
for e in es:
    al=[e['full']] if e.get('full') else [];n=e['name']
    m=re.match(r'^(.*?)\s+(F\.?C\.?|A\.?F\.?C\.?|S\.?C\.?|C\.?F\.?|S\.?S\.?C\.?)$',n)
    if m: al.append(m.group(1))
    m=re.match(r'^(F\.?C\.?|A\.?C\.?|S\.?S\.?|U\.?S\.?|A\.?S\.?|S\.?V\.?|V\.?f\.?B\.?|1\. F\.?C\.?|R\.?C\.?D\.?|C\.?D\.?)\s+(.*)$',n)
    if m: al.append(m.group(2))
    e['alias']=al;e['iso']=next((qiso[c] for c in e['cs'] if c in qiso),None)
print('clubs',len(es))
ob=tiers([e['sl'] for e in es]);[e.__setitem__('ob',o) for e,o in zip(es,ob)]
S=lambda f:{e['name'] for e in es if f(e)}
C=lambda *qs:(lambda e:bool(e['cs']&set(qs)))
nm=lambda rx:(lambda e:bool(re.search(rx,e['name'])))
TH=[('eng','r',1,'English','Country',S(C('Q21'))),
 ('sco','r',2,'Scottish','Country',S(C('Q22'))),
 ('esp','r',1,'Spanish','Country',S(C('Q29'))),
 ('ita','r',1,'Italian','Country',S(C('Q38'))),
 ('ger','r',1,'German','Country',S(C('Q183'))),
 ('fra','r',1,'French','Country',S(C('Q142'))),
 ('ned','r',2,'Dutch','Country',S(C('Q55'))),
 ('por','r',2,'Portuguese','Country',S(C('Q45'))),
 ('bra','r',1,'Brazilian','Country',S(C('Q155'))),
 ('arg','r',2,'Argentine','Country',S(C('Q414'))),
 ('usa','r',2,'From the United States or Canada','Country',S(C('Q30','Q16'))),
 ('tur','r',2,'Turkish','Country',S(C('Q43'))),
 ('jpn','r',2,'Japanese','Country',S(C('Q17'))),
 ('pre1900','c',1,'Founded before 1900','Founded',S(lambda e:e['year']<1900)),
 ('f1900','c',1,'Founded 1900–1929','Founded',S(lambda e:1900<=e['year']<1930)),
 ('f1930','c',2,'Founded 1930–1979','Founded',S(lambda e:1930<=e['year']<1980)),
 ('f1980','c',2,'Founded in 1980 or later','Founded',S(lambda e:e['year']>=1980)),
 ('united','c',2,'Name includes "United" or "City"','Name',S(nm(r'\b(United|City)\b'))),
 ('real','c',2,'Name includes "Real", "Royal" or "Racing"','Name',S(nm(r'\b(Real|Royal|Racing|Reale|Royale)\b'))),
 ('athletic','c',2,'Name includes "Athletic" or "Atlético"','Name',S(nm(r'\b(Athletic|Atlético|Atletico|Athlétic|Athletico)\b'))),
 ('sport','c',2,'Name includes "Sporting" or "Sport"','Name',S(nm(r'\b(Sporting|Sport|Sports|Esporte|Spor)\b'))),
 ('number','c',2,'Name includes a number','Name',S(nm(r'\d')))]
for t in TH: print(t[0],len(t[5]))
open('clubs.js','w').write(emit('CLUB_DATA',es,TH))
print([e['name'] for e in sorted(es,key=lambda e:-e['sl'])[:30]])
