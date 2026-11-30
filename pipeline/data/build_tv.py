import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
d=json.load(open('tv_raw.json'));G=d['g']
COM={'Q9335576','Q170238','Q17113138','Q859369','Q860626','Q157443','Q2593679','Q1407248'}
CRI={'Q9335577','Q2321734','Q101898470','Q67175872'}
SFF={'Q98526245','Q140472311','Q141622854','Q275934'}
KID={'Q1273568','Q1711400'}
ANI={'Q117467246','Q581714','Q63952888','Q1107'}
NET={'netflix':{'Q907311'},'bbc':{'Q191472','Q216108','Q1066200','Q9531','Q1192350'},'hbo':{'Q23633','Q24850128','Q65022493'}}
E={}
for b in d['base']:
    q=b['x']['value'].split('/')[-1];lab=b['label']['value']
    e=E.setdefault(q,{'q':q,'name':lab,'sl':int(b['sl']['value']),'start':None,'end':None,'cs':set()})
    if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',lab): e['name']=lab
    for k in ('start','end'):
        if k in b:
            m=re.match(r'(-?\d+)-',b[k]['value'])
            if m:
                y=int(m.group(1));e[k]=y if e[k] is None or (k=='start' and y<e[k]) or (k=='end' and y>e[k]) else e[k]
    if 'country' in b: e['cs'].add(b['country']['value'].split('/')[-1])
es=[]
for q,e in E.items():
    v=set(G.get(q,[]));e['gen']={x[2:] for x in v if x.startswith('G:')};e['net']={x[2:] for x in v if x.startswith('N:')};e['typ']={x[2:] for x in v if x.startswith('T:')}
    if re.match(r'^Q\d+$',e['name']) or e['start'] is None or not e['cs'] or not e['gen']: continue
    # leave out news, contests, wrestling and other non-fiction formats
    if e['typ']&{'Q1358344','Q35769','Q106594041','Q15275719','Q868557','Q1555508','Q2927074','Q3464665','Q11424','Q506240'}: continue
    es.append(e)
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
byk=collections.defaultdict(list)
for e in es: byk[key(e['name'])].append(e)
for l in byk.values():
    if len(l)>1:
        l.sort(key=lambda e:-e['sl'])
        for e in l[1:]: e['alias']=[e['name']];e['name']=f"{e['name']} ({e['start']})"
byk=collections.defaultdict(list)
for e in es: byk[e['name']].append(e)
es=[sorted(l,key=lambda e:-e['sl'])[0] for l in byk.values()]
for e in es:
    al=e.get('alias',[]);m=re.match(r'^(.+?) \((?:TV series|American TV series|British TV series|\d{4} TV series)\)$',e['name'])
    if m: al.append(m.group(1))
    e['alias']=al
print('series',len(es))
ob=tiers([e['sl'] for e in es]);[e.__setitem__('ob',o) for e,o in zip(es,ob)]
S=lambda f:{e['name'] for e in es if f(e)}
ani=lambda e:bool((e['typ']|e['gen'])&ANI)
TH=[('us','r',1,'American','Country',S(lambda e:'Q30' in e['cs'])),
 ('uk','r',1,'British','Country',S(lambda e:'Q145' in e['cs'])),
 ('kr','r',2,'South Korean','Country',S(lambda e:'Q884' in e['cs'])),
 ('jp','r',2,'Japanese','Country',S(lambda e:'Q17' in e['cs'])),
 ('ca','r',2,'Canadian','Country',S(lambda e:'Q16' in e['cs'])),
 ('latam','r',2,'Mexican, Brazilian or Colombian','Country',S(lambda e:e['cs']&{'Q96','Q155','Q739'})),
 ('anim','c',1,'Animated','Format',S(ani)),
 ('comedy','c',1,'A comedy or sitcom','Genre',S(lambda e:bool(e['gen']&COM))),
 ('crime','c',1,'Crime, mystery or thriller','Genre',S(lambda e:bool(e['gen']&CRI))),
 ('sff','c',1,'Science fiction, fantasy or superheroes','Genre',S(lambda e:bool(e['gen']&SFF))),
 ('kids','c',2,"Made for children",'Audience',S(lambda e:bool(e['gen']&KID))),
 ('pre90','c',2,'First aired before 1990','First aired',S(lambda e:e['start']<1990)),
 ('s90','c',2,'First aired in the 1990s','First aired',S(lambda e:1990<=e['start']<2000)),
 ('s00','c',2,'First aired in the 2000s','First aired',S(lambda e:2000<=e['start']<2010)),
 ('s10','c',1,'First aired in 2010 or later','First aired',S(lambda e:e['start']>=2010)),
 ('netflix','c',1,'First shown on Netflix','Network',S(lambda e:bool(e['net']&NET['netflix']))),
 ('bbc','c',2,'First shown on the BBC','Network',S(lambda e:bool(e['net']&NET['bbc']))),
 ('hbo','c',2,'First shown on HBO','Network',S(lambda e:bool(e['net']&NET['hbo'])))]
for t in TH: print(t[0],len(t[5]))
open('tv.js','w').write(emit('TV_DATA',es,TH))
print([e['name'] for e in sorted(es,key=lambda e:-e['sl'])[:40]])
