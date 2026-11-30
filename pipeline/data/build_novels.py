import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
d=json.load(open('novels_raw.json'));G=d['g']
SF={'Q24925','Q15062348','Q197949','Q224989','Q580850','Q1080374','Q9326077'}
FA={'Q132311','Q326439','Q794912','Q1637212','Q1080374'}
CR={'Q5937792','Q186424','Q182015','Q6585139','Q20664331','Q580850'}
HO={'Q16575965','Q20669641','Q111019576'}
HI={'Q1196408','Q908667','Q224989'}
YA={'Q111984153','Q56451354'}
RO={'Q19765983','Q738473'}
LANG={'Q1860':'en','Q7976':'en','Q7979':'en','Q150':'fr','Q188':'de','Q7737':'ru','Q5287':'ja','Q1321':'es','Q652':'it'}
E={}
for b in d['base']:
    q=b['x']['value'].split('/')[-1];lab=b['label']['value']
    e=E.setdefault(q,{'q':q,'name':lab,'sl':int(b['sl']['value']),'year':None,'langs':set(),'auth':set()})
    if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',lab): e['name']=lab
    if 'pub' in b:
        m=re.match(r'(-?\d+)-',b['pub']['value'])
        if m: y=int(m.group(1));e['year']=y if e['year'] is None else min(e['year'],y)
    if 'lang' in b: e['langs'].add(LANG.get(b['lang']['value'].split('/')[-1],'other'))
    if 'alabel' in b: e['auth'].add(b['alabel']['value'])
es=[]
for q,e in E.items():
    g=set(G.get(q,[]));nat={x[4:] for x in g if x.startswith('NAT:')}
    e['g']=g;e['nat']=nat
    if re.match(r'^Q\d+$',e['name']) or e['year'] is None or not e['langs'] or not (g-{'FILM','SERIES'}-{x for x in g if x.startswith('NAT')}): continue
    if e['year']<1600: continue
    es.append(e)
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
byk=collections.defaultdict(list)
for e in es: byk[key(e['name'])].append(e)
for l in byk.values():
    if len(l)>1:
        for e in l:
            a=sorted(e['auth'])
            if a: e['alias']=[e['name']];e['name']=f"{e['name']} ({a[0].split()[-1]})"
byk=collections.defaultdict(list)
for e in es: byk[e['name']].append(e)
es=[sorted(l,key=lambda e:-e['sl'])[0] for l in byk.values()]
for e in es:
    al=e.get('alias',[])
    m=re.match(r'^(The|A|An) (.+)$',e['name'].split(' (')[0])
    if m: al.append(m.group(2))
    e['alias']=al
print('novels',len(es))
ob=tiers([e['sl'] for e in es]);[e.__setitem__('ob',o) for e,o in zip(es,ob)]
S=lambda f:{e['name'] for e in es if f(e)}
gin=lambda e,s:bool(e['g']&s)
TH=[('us','r',1,'By an American author','Author',S(lambda e:'Q30' in e['nat'])),
 ('uk','r',1,'By a British or Irish author','Author',S(lambda e:e['nat']&{'Q145','Q174193','Q27','Q161885'})),
 ('fr','r',2,'Written in French','Language',S(lambda e:'fr' in e['langs'])),
 ('ru','r',2,'Written in Russian','Language',S(lambda e:'ru' in e['langs'])),
 ('de','r',2,'Written in German','Language',S(lambda e:'de' in e['langs'])),
 ('ja','r',2,'Written in Japanese','Language',S(lambda e:'ja' in e['langs'])),
 ('es','r',2,'Written in Spanish','Language',S(lambda e:'es' in e['langs'])),
 ('scifi','c',1,'Science fiction','Genre',S(lambda e:gin(e,SF))),
 ('fantasy','c',1,'Fantasy','Genre',S(lambda e:gin(e,FA))),
 ('crime','c',1,'Crime, mystery or thriller','Genre',S(lambda e:gin(e,CR))),
 ('horror','c',2,'Horror or Gothic','Genre',S(lambda e:gin(e,HO))),
 ('hist','c',2,'Historical or war fiction','Genre',S(lambda e:gin(e,HI))),
 ('young','c',2,"Written for children or teenagers",'Readers',S(lambda e:gin(e,YA))),
 ('c19','c',1,'Published in the 1800s','Date',S(lambda e:1800<=e['year']<1900)),
 ('pre1800','c',2,'Published before 1800','Date',S(lambda e:e['year']<1800)),
 ('c20a','c',2,'Published 1900–1949','Date',S(lambda e:1900<=e['year']<1950)),
 ('c20b','c',2,'Published 1950–1999','Date',S(lambda e:1950<=e['year']<2000)),
 ('c21','c',1,'Published since 2000','Date',S(lambda e:e['year']>=2000))]
for t in TH: print(t[0],len(t[5]))
open('novels.js','w').write(emit('NOVEL_DATA',es,TH))
print([e['name'] for e in sorted(es,key=lambda e:-e['sl'])[:40]])
