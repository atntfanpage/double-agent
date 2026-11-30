import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
raw=json.load(open('landmarks_raw.json'));cr=json.load(open('countries_raw.json'));R=json.load(open('R.json'));iso=json.load(open('iso.json'))
inv={v:k for k,v in iso.items()};cont_of={n:c for c,ns in R.items() for n in ns}
cont_of.update({'Turkey':'asia','Russia':'europe','Kazakhstan':'asia','Georgia':'asia','Armenia':'asia','Azerbaijan':'asia','Cyprus':'europe','Egypt':'africa'})
qcont={};qiso={}
for b in cr:
    if 'iso' in b:
        n=inv.get(b['iso']['value']);q=b['k']['value'].split('/')[-1]
        if n: qcont[q]=cont_of.get(n);qiso[q]=b['iso']['value']
qcont.update({'Q55':'europe','Q35':'europe','Q865':'asia','Q145':'europe','Q142':'europe','Q30':'namerica'})
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
GROUP={'castle':'castle','fortress':'castle','palace':'palace','cathedral':'church','church':'church','mosque':'mosque','temple':'templeg','hindu':'temple','buddhist':'temple',
 'skyscraper':'tall','tower':'tall','bridge':'bridge','lighthouse':'lighthouse','stadium':'stadium','museum':'museum','monument':'monument'}
E={}
for k,rows in raw.items():
    for b in rows:
        q=b['x']['value'].split('/')[-1];lab=b['label']['value']
        e=E.setdefault(q,{'q':q,'name':lab,'kinds':set(),'countries':set(),'sl':int(b['sl']['value']),'img':None,'year':None,'h':0,'whs':False,'lon':None})
        if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',lab): e['name']=lab
        e['kinds'].add(GROUP[k])
        if 'country' in b: e['countries'].add(b['country']['value'].split('/')[-1])
        if 'inc' in b:
            m=re.match(r'(-?\d+)-',b['inc']['value'])
            if m:
                y=int(m.group(1));e['year']=y if e['year'] is None else min(e['year'],y)
        if 'h' in b:
            try:e['h']=max(e['h'],float(b['h']['value']))
            except:pass
        if 'whs' in b: e['whs']=True
        if 'img' in b and not e['img']: e['img']=b['img']['value'].split('FilePath/')[1]
        if 'coord' in b and e['lon'] is None:
            m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',b['coord']['value'])
            if m: e['lon']=float(m.group(1))
es=[e for e in E.values() if not re.match(r'^Q\d+$',e['name']) and e['countries']]
for e in es:
    cs={qcont.get(c) for c in e['countries']}-{None}
    if e['countries']&{'Q159','Q43','Q79','Q232'} and e['lon'] is not None:
        l=e['lon'];cs-={'europe','asia','africa'}
        if 'Q79' in e['countries']: cs.add('asia' if l>34 else 'africa')
        elif 'Q43' in e['countries']: cs.add('asia' if l>29.1 else 'europe')
        else: cs.add('asia' if l>60 else 'europe')
    e['conts']=cs
    # a cathedral that is also a mosque (Hagia Sophia) keeps both kinds; a "tower" that is a skyscraper is just tall
es=[e for e in es if e['conts']]
for e in es:
    k=e['kinds']
    if 'templeg' in k:
        k.discard('templeg')
        # Wikidata files many European churches under "temple": keep only real temples
        if not k&{'church','mosque'} and ('asia' in e['conts'] or re.search(r'Temple|Wat |Pagoda|Shrine|Mandir|Kovil|Stupa|Parthenon|Pantheon',e['name'])): k.add('temple')
    if k&{'church','mosque'}: k-={'temple'}

    if len(k)>1: k-={'monument'}
    if k&{'castle','palace','church','mosque','temple'}: k-={'museum'}  # a castle that houses a museum is still a castle
es=[e for e in es if e['kinds']]
# sites of atrocities are not trivia answers
BAD=re.compile(r'concentration camp|extermination|Auschwitz|Gulag|Treblinka|Sobib[oó]r|Dachau|Buchenwald|Bergen-Belsen|Majdanek|Mauthausen|Sachsenhausen|Ravensbr|Che[lł]mno|Be[lł][zż]ec|Jasenovac|Theresienstadt|Tuol Sleng|Killing Fields|genocide|massacre|Ghetto',re.I)
es=[e for e in es if not BAD.search(e['name'])]
MUS=re.compile(r'Mus[eé]|Galler|Louvre|Prado|Hermitage|Uffizi|\bTate\b|Smithsonian|Guggenheim|Kunsthalle|Pinacoteca|Rijks|Orsay|Acropolis Museum|MoMA',re.I)
for e in es:
    if 'museum' in e['kinds'] and not MUS.search(e['name']): e['kinds'].discard('museum')
es=[e for e in es if e['kinds']]
# names that collide: add country in brackets
cname={b['k']['value'].split('/')[-1]:inv.get(b['iso']['value']) for b in cr if 'iso' in b}
byk=collections.defaultdict(list)
for e in es: byk[key(e['name'])].append(e)
for k,l in byk.items():
    if len(l)>1:
        l.sort(key=lambda e:-e['sl'])
        for e in l[1:]:
            c=next((cname.get(c) for c in e['countries'] if cname.get(c)),None)
            e['name']=f"{e['name']} ({c})" if c else e['name']
byk=collections.defaultdict(list)
for e in es: byk[e['name']].append(e)
es=[l[0] for l in byk.values()]
for e in es:
    # common shortened forms as aliases: "Tower of London" stays, "Château de X" -> "X Castle" not attempted
    al=[]
    m=re.match(r'^(.*?) (Castle|Palace|Cathedral|Bridge|Tower|Mosque|Temple|Stadium|Museum|Lighthouse)$',e['name'])
    if m and len(m.group(1))>3: al.append(m.group(1))
    e['alias']=al;e['iso']=next((qiso[c] for c in e['countries'] if c in qiso),None)
print('entities',len(es))
ob=tiers([e['sl'] for e in es]);[e.__setitem__('ob',o) for e,o in zip(es,ob)]
S=lambda f:{e['name'] for e in es if f(e)}
Y=lambda e:e['year']
TH=[('castle','r',1,'Castles and fortresses','Kind of building',S(lambda e:'castle' in e['kinds'])),
 ('palace','r',1,'Palaces','Kind of building',S(lambda e:'palace' in e['kinds'])),
 ('church','r',1,'Churches and cathedrals','Kind of building',S(lambda e:'church' in e['kinds'])),
 ('mosque','r',2,'Mosques','Kind of building',S(lambda e:'mosque' in e['kinds'])),
 ('temple','r',2,'Temples','Kind of building',S(lambda e:'temple' in e['kinds'])),
 ('tall','r',1,'Towers and skyscrapers','Kind of building',S(lambda e:'tall' in e['kinds'])),
 ('bridge','r',1,'Bridges','Kind of building',S(lambda e:'bridge' in e['kinds'])),
 ('lighthouse','r',2,'Lighthouses','Kind of building',S(lambda e:'lighthouse' in e['kinds'])),
 ('stadium','r',2,'Stadiums','Kind of building',S(lambda e:'stadium' in e['kinds'])),
 ('museum','r',1,'Museums','Kind of building',S(lambda e:'museum' in e['kinds'])),
 ('monument','r',2,'Monuments and memorials','Kind of building',S(lambda e:'monument' in e['kinds'])),
 ('africa','c',1,'In Africa','Continent',S(lambda e:'africa' in e['conts'])),
 ('asia','c',1,'In Asia','Continent',S(lambda e:'asia' in e['conts'])),
 ('europe','c',1,'In Europe','Continent',S(lambda e:'europe' in e['conts'])),
 ('namerica','c',1,'In North or Central America','Continent',S(lambda e:'namerica' in e['conts'])),
 ('samerica','c',2,'In South America','Continent',S(lambda e:'samerica' in e['conts'])),
 ('oceania','c',2,'In Australia, New Zealand or the Pacific','Continent',S(lambda e:'oceania' in e['conts'])),
 ('whs','c',2,'A UNESCO World Heritage Site','Status',S(lambda e:e['whs'])),
 ('medieval','c',2,'Built before 1500','Age',S(lambda e:Y(e) is not None and Y(e)<1500)),
 ('c19','c',2,'Built in the 1800s','Age',S(lambda e:Y(e) is not None and 1800<=Y(e)<1900)),
 ('modern','c',2,'Built since 2000','Age',S(lambda e:Y(e) is not None and Y(e)>=2000)),
 ('h200','c',2,'Over 200 metres tall','Size',S(lambda e:e['h']>=200))]
for t in TH: print(t[0],len(t[5]))
open('landmarks.js','w').write(emit('LANDMARK_DATA',es,TH))
json.dump({e['name']:e['img'] for e in es if e.get('img')},open('landmarks_img.json','w'),ensure_ascii=False)
import random;random.seed(1);print(random.sample([(e['name'],sorted(e['kinds']),sorted(e['conts']),e['year'],e['ob']) for e in es],12))
print([e['name'] for e in sorted(es,key=lambda e:-e['sl'])[:30]])
