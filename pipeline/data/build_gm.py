import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
def collect(rows,idk='f'):
    E={}
    for g,rs in rows.items():
        for b in rs:
            q=b[idk]['value'].split('/')[-1];lab=b['label']['value'];en=b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',lab)
            e=E.setdefault(q,{'q':q,'name':lab,'g':set(),'year':None,'sl':int(b['sl']['value']),'c':set()})
            if en or re.match(r'^Q\d+$',e['name']): e['name']=lab
            e['g'].add(g)
            if 'date' in b and b['date']['value'][:4].isdigit():
                y=int(b['date']['value'][:4]);e['year']=y if e['year'] is None else min(e['year'],y)
            if 'c' in b: e['c'].add(b['c']['value'].split('/')[-1])
    es=[e for e in E.values() if not re.match(r'^Q\d+$',e['name'])]
    byk=collections.defaultdict(list)
    for e in es: byk[key(e['name'])].append(e)
    for l in byk.values():
        l.sort(key=lambda e:-e['sl'])
        for e in l[1:]: e['name']=f"{e['name']} ({e['year'] or 'other'})"
    return es
# ---------- games
ga=json.load(open('/tmp/wd/games_all.json'));gmap=json.load(open('/tmp/wd/games_gmap.json'))
grows={}
for b in ga:
    ks=gmap.get(b['g']['value'].split('/')[-1],[]) if 'g' in b else []
    for k in (ks or ['none']): grows.setdefault(k,[]).append(b)
G=collect(grows);GF=json.load(open('/tmp/wd/games_facts.json'));PL=json.load(open('/tmp/wd/games_plat.json'))
for e in G: e['alias']=[]
ob=tiers([e['sl'] for e in G],[90,60,38,22]);[e.__setitem__('ob',o) for e,o in zip(G,ob)]
S=lambda es,f:{e['name'] for e in es if f(e)}
pl=lambda e,ids:bool(set(PL.get(e['q'],[]))&set(ids))
dec=lambda es,a,b:S(es,lambda e:e['year'] is not None and a<=e['year']<b)
ROWS=[('platformer','Platform games',1),('racing','Racing games',1),('shooter','Shooting games',1),('sports','Sports games',2),('rpg','Role-playing games',1),('sim','Simulation and building games',2),('puzzle','Puzzle games',2),('fighting','Fighting and beat-\'em-up games',2),('action','Action-adventure games',1),('strategy','Strategy games',2)]
TH=[(i,'r',d,l,'Kind of game',S(G,lambda e,i=i:i in e['g'])) for i,l,d in ROWS]+[
 ('d80s','c',2,'First released before 1990','Release date',S(G,lambda e:e['year'] is not None and e['year']<1990)),
 ('d90s','c',1,'First released in the 1990s','Release date',dec(G,1990,2000)),
 ('d00s','c',1,'First released in the 2000s','Release date',dec(G,2000,2010)),
 ('d10s','c',1,'First released in the 2010s','Release date',dec(G,2010,2020)),
 ('d20s','c',2,'First released in the 2020s','Release date',dec(G,2020,2030)),
 ('nintendo','c',1,'Made or published by Nintendo','Company',S(G,lambda e:e['q'] in set(GF['nintendo']))),
 ('switch','c',1,'Released on Nintendo Switch','Platform',S(G,lambda e:pl(e,['Q19610114','Q122761124']))),
 ('playstation','c',1,'Released on a PlayStation console','Platform',S(G,lambda e:pl(e,['Q10677','Q10680','Q10683','Q5014725','Q63184502','Q170325','Q188808']))),
 ('xbox','c',2,'Released on an Xbox console','Platform',S(G,lambda e:pl(e,['Q132020','Q48263','Q13361286','Q98973368']))),
 ('handheld','c',2,'Released on a Nintendo handheld (Game Boy, DS or 3DS)','Platform',S(G,lambda e:pl(e,['Q186437','Q188642','Q170323','Q203597']))),
 ('mobile','c',2,'Released on phones (iOS or Android)','Platform',S(G,lambda e:pl(e,['Q48493','Q94']))),
 ('arcade','c',2,'Released in arcades','Platform',S(G,lambda e:pl(e,['Q192851'])))]
for t in TH: print('games',t[0],len(t[5]))
open('/tmp/wd/games.js','w').write(emit('GAME_DATA',G,TH));print('games',len(G))
# ---------- music
MR=json.load(open('/tmp/wd/music_raw.json'));MF=json.load(open('/tmp/wd/music_extra.json'))
for g,rs in MR.items():
    for b in rs: b.pop('date',None)
M=collect(MR)
for e in M:
    e['alias']=[]
    if 'band' in e['g'] and 'solo' in e['g']: e['g']={'band'}
    y=MF['inc'].get(e['q']) if 'band' in e['g'] else MF['born'].get(e['q'])
    e['year']=int(y) if y and y.lstrip('-').isdigit() else None
ob=tiers([e['sl'] for e in M],[140,95,70,50]);[e.__setitem__('ob',o) for e,o in zip(M,ob)]
GEN={'rock':['Q11399','Q11366','Q484641','Q83270','Q49451','Q183504','Q3071','Q206159','Q186472','Q193355','Q217191','Q217467','Q7749','Q598929','Q487914'],
 'pop':['Q37073','Q211756','Q1298934','Q842324','Q188450','Q373342'],'hiphop':['Q11401','Q2572585'],'rnb':['Q850412','Q45981','Q131272','Q164444'],
 'metal':['Q38848','Q20378','Q263734'],'kpop':['Q213665'],'country':['Q83440'],'jazz':['Q8341'],'electronic':['Q9778','Q851213','Q316930']}
MG=json.load(open('/tmp/wd/music_gmap.json'))
gen=lambda e,k:any(k in MG.get(g,[]) or g in GEN[k] for g in MF['genre'].get(e['q'],[]))
C=lambda e,ids:bool(e['c']&set(ids))
LAT=['Q414','Q155','Q298','Q739','Q96','Q717','Q419','Q750','Q77','Q733','Q736','Q241','Q786','Q790','Q783','Q811','Q792','Q774','Q800','Q804','Q1183','Q29']
TH=[('band','r',1,'Bands and groups','Kind of act',S(M,lambda e:'band' in e['g'])),('solo','r',1,'Solo singers and rappers','Kind of act',S(M,lambda e:'solo' in e['g'])),
 ('uk','c',1,'From the UK','Where they are from',S(M,lambda e:C(e,['Q145']))),('us','c',1,'From the US','Where they are from',S(M,lambda e:C(e,['Q30']))),
 ('canada','c',2,'From Canada','Where they are from',S(M,lambda e:C(e,['Q16']))),('korea','c',1,'From South Korea','Where they are from',S(M,lambda e:C(e,['Q884']))),
 ('japan','c',2,'From Japan','Where they are from',S(M,lambda e:C(e,['Q17']))),('latin','c',2,'From Latin America or Spain','Where they are from',S(M,lambda e:C(e,LAT))),
 ('australia','c',2,'From Australia or New Zealand','Where they are from',S(M,lambda e:C(e,['Q408','Q664']))),('sweden','c',2,'From Sweden','Where they are from',S(M,lambda e:C(e,['Q34']))),
 ('y60','c',2,'Formed, or born, before 1950 (bands: formed before 1965)','Era',set()),
 ('rock','c',1,'Plays rock music','Genre',S(M,lambda e:gen(e,'rock'))),('pop','c',1,'Plays pop music','Genre',S(M,lambda e:gen(e,'pop'))),
 ('hiphop','c',1,'Plays hip-hop','Genre',S(M,lambda e:gen(e,'hiphop'))),('rnb','c',2,'Plays R&B, soul or funk','Genre',S(M,lambda e:gen(e,'rnb'))),
 ('metal','c',2,'Plays heavy metal','Genre',S(M,lambda e:gen(e,'metal'))),('kpop','c',1,'Plays K-pop','Genre',S(M,lambda e:gen(e,'kpop'))),
 ('countrym','c',2,'Plays country music','Genre',S(M,lambda e:gen(e,'country'))),('jazz','c',2,'Plays jazz','Genre',S(M,lambda e:gen(e,'jazz'))),
 ('electronic','c',2,'Plays electronic or dance music','Genre',S(M,lambda e:gen(e,'electronic')))]
TH=[t for t in TH if t[0]!='y60']
for a,b,lab in [(1950,1970,'1950s or 1960s'),(1970,1980,'1970s'),(1980,1990,'1980s'),(1990,2000,'1990s'),(2000,2010,'2000s'),(2010,2030,'2010s or 2020s')]:
    TH.append((f'f{a}','c',2,f'A band formed in the {lab}','Era',S(M,lambda e,a=a,b=b:'band' in e['g'] and e['year'] is not None and a<=e['year']<b)))
for a,b,lab in [(1900,1950,'before 1950'),(1950,1960,'in the 1950s'),(1960,1970,'in the 1960s'),(1970,1980,'in the 1970s'),(1980,1990,'in the 1980s'),(1990,2010,'in 1990 or later')]:
    TH.append((f'b{a}','c',2,f'A singer born {lab}','Era',S(M,lambda e,a=a,b=b:'solo' in e['g'] and e['year'] is not None and a<=e['year']<b)))
for t in TH: print('music',t[0],len(t[5]))
open('/tmp/wd/music.js','w').write(emit('ARTIST_DATA',M,TH));print('music',len(M))
