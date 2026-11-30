import re
import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
raw=json.load(open('/tmp/wd/wonders_raw.json'));norm=json.load(open('/tmp/wd/wonders_norm.json'))
cr=json.load(open('/tmp/wd/countries_raw.json'));R=json.load(open('/tmp/wd/R.json'));iso=json.load(open('/tmp/wd/iso.json'))
inv={v:k for k,v in iso.items()};cont_of={n:c for c,ns in R.items() for n in ns}
cont_of.update({'Turkey':'asia','Russia':'europe','Kazakhstan':'asia','Georgia':'asia','Armenia':'asia','Azerbaijan':'asia','Cyprus':'europe','Egypt':'africa'})
qcont={}
for b in cr:
    if 'iso' in b:
        n=inv.get(b['iso']['value'])
        if n: qcont[b['k']['value'].split('/')[-1]]=cont_of.get(n)
qcont.update({'Q55':'europe','Q35':'europe','Q865':'asia'})
PC={'Q15':'africa','Q48':'asia','Q46':'europe','Q49':'namerica','Q18':'samerica','Q538':'oceania','Q55643':'oceania','Q3960':'oceania','Q27611':'namerica'}
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
E={}
for kind,rows in raw.items():
    for b in rows:
        q=b['x']['value'].split('/')[-1]
        e=E.setdefault(q,{'q':q,'name':b['label']['value'],'kinds':set(),'conts':set(),'countries':set(),'sl':int(b['sl']['value']),'img':None,'elev':None,'len':None})
        if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',b['label']['value']): e['name']=b['label']['value']
        e['kinds'].add(kind)
        if 'cont' in b and b['cont']['value'].split('/')[-1] in PC: e['conts'].add(PC[b['cont']['value'].split('/')[-1]])
        if 'country' in b:
            c=b['country']['value'].split('/')[-1];e['countries'].add(c)
            if qcont.get(c): e['ccont']=e.get('ccont',set())|{qcont[c]}
        if 'img' in b and not e['img']: e['img']=b['img']['value'].split('FilePath/')[1]
lon=json.load(open('/tmp/wd/wonders_lon.json'))
for e in E.values():
    if not e['conts']:
        e['conts']=set(e.get('ccont',set()))
        # Russia, Kazakhstan, Turkey and Egypt straddle continents: place by longitude
        if e['q'] in lon and e['countries']&{'Q159','Q232','Q43','Q79'}:
            l=lon[e['q']];e['conts']-={'europe','asia','africa'}
            if 'Q79' in e['countries']: e['conts'].add('asia' if l>32.3 and 'Q79' in e['countries'] and l>34 else 'africa')
            else: e['conts'].add('asia' if l>60 or ('Q43' in e['countries'] and l>29) else 'europe')
    for k in ('river','mountain','volcano'):
        v=norm.get(f"{k}|{e['q']}")
        if v is not None:
            if k=='river': e['len']=v
            else: e['elev']=max(e['elev'] or 0,v)
es=[e for e in E.values() if not re.match(r'^Q\d+$',e['name'])]
# a lake that is also a reservoir etc stays; something that is both a river and a lake keeps both
byk=collections.defaultdict(list)
for e in es: byk[key(e['name'])].append(e)
for k,l in byk.items():
    l.sort(key=lambda e:-e['sl'])
    for e in l[1:]:
        tag=next(iter(sorted(e['conts'])),'') ; e['name']=f"{e['name']} ({ {'europe':'Europe','asia':'Asia','africa':'Africa','namerica':'North America','samerica':'South America','oceania':'Oceania'}.get(tag,'other')})"
# hand-made names become aliases where they match, or stay as entries
old=json.load(open('/tmp/wd/old_w0.json'))
s=open('/home/claude/doubleagent.html').read();blk=s[s.index('const WONDERS=parseEntries(`'):];blk=blk[:blk.index('`',30)]
al={}
for l in blk.split('\n'):
    p=l.strip().split(':')
    if len(p)>=4: nm=':'.join(p[:-3]).split('|');al[nm[0]]=nm[1:]
idx={key(e['name']):e for e in es}
added=0
for o in old:
    n=o['name'];hit=None
    for cand in [n,'Mount '+n,n+' River',n+' Falls','Lake '+n,n+' Desert',n.replace('Mount ',''),'Mont '+n]:
        if key(cand) in idx: hit=idx[key(cand)];break
    if hit:
        if key(hit['name'])!=key(n): hit.setdefault('alias',[]).append(n)
        hit.setdefault('alias',[]).extend(al.get(n,[]))
    else:
        t=set(o['tags']);kinds={k for k in ('river','mountain','lake','desert','waterfall') if k in t}
        if 'volcano' in t: kinds.add('volcano')
        es.append({'q':None,'name':n,'kinds':kinds,'conts':{c for c in ('africa','asia','europe','namerica','samerica','oceania') if c in t},'countries':{'a','b'} if 'multi' in t else {'a'},'sl':30,'img':None,'elev':None,'len':None,'alias':al.get(n,[])});added+=1
print('entities',len(es),'old kept',added)
sl=sorted(e['sl'] for e in es);n=len(sl);print('pct',[sl[int(n*p)] for p in (.5,.7,.85,.95,.99)])
ob=tiers([e['sl'] for e in es],[120,70,40,22]);[e.__setitem__('ob',o) for e,o in zip(es,ob)]
S=lambda f:{e['name'] for e in es if f(e)}
TH=[('river','r',1,'Rivers','Kind of landmark',S(lambda e:'river' in e['kinds'])),
 ('mountain','r',1,'Mountains and volcanoes','Kind of landmark',S(lambda e:'mountain' in e['kinds'] or 'volcano' in e['kinds'])),
 ('lake','r',1,'Lakes','Kind of landmark',S(lambda e:'lake' in e['kinds'])),
 ('desert','r',2,'Deserts','Kind of landmark',S(lambda e:'desert' in e['kinds'])),
 ('waterfall','r',2,'Waterfalls','Kind of landmark',S(lambda e:'waterfall' in e['kinds'])),
 ('island','r',1,'Islands','Kind of landmark',S(lambda e:'island' in e['kinds'])),
 ('cave','r',2,'Caves','Kind of landmark',S(lambda e:'cave' in e['kinds'])),
 ('glacier','r',2,'Glaciers','Kind of landmark',S(lambda e:'glacier' in e['kinds'])),
 ('canyon','r',2,'Canyons and gorges','Kind of landmark',S(lambda e:'canyon' in e['kinds'])),
 ('africa','c',1,'In Africa','Continent',S(lambda e:'africa' in e['conts'])),
 ('asia','c',1,'In Asia','Continent',S(lambda e:'asia' in e['conts'])),
 ('europe','c',1,'In Europe','Continent',S(lambda e:'europe' in e['conts'])),
 ('namerica','c',1,'In North or Central America','Continent',S(lambda e:'namerica' in e['conts'])),
 ('samerica','c',2,'In South America','Continent',S(lambda e:'samerica' in e['conts'])),
 ('oceania','c',2,'In Australia, New Zealand or the Pacific','Continent',S(lambda e:'oceania' in e['conts'])),
 ('multi','c',2,'Spreads across more than one country','Borders',S(lambda e:len(e['countries'])>1)),
 ('volcano','c',1,'Is a volcano','Geology',S(lambda e:'volcano' in e['kinds'])),
 ('high','c',2,'Over 4,000 metres high','Size',S(lambda e:(e['elev'] or 0)>=4000)),
 ('long','c',2,'Over 1,000 km long','Size',S(lambda e:(e['len'] or 0)>=1_000_000))]
for t in TH: print(t[0],len(t[5]))
open('/tmp/wd/wonders.js','w').write(emit('WONDER_DATA',es,TH))
json.dump({e['name']:e['img'] for e in es if e.get('img')},open('/tmp/wd/wonders_img.json','w'),ensure_ascii=False)
