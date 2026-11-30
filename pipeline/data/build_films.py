import re
import json,re,sys,collections,unicodedata
sys.path.insert(0,'/tmp/wd');from emit import emit,tiers
rows=json.load(open('/tmp/wd/films_raw.json'));F=json.load(open('/tmp/wd/films_facts.json'))
def key(x):
    x=unicodedata.normalize('NFD',x.lower());return re.sub(r'[^a-z0-9]','',''.join(c for c in x if not unicodedata.combining(c)))
E={}
for g,rs in rows.items():
    for b in rs:
        q=b['f']['value'].split('/')[-1]
        e=E.setdefault(q,{'q':q,'name':b['label']['value'],'g':set(),'year':None,'sl':int(b['sl']['value']),'img':None})
        if b['label'].get('xml:lang')=='en' and not re.match(r'^Q\d+$',b['label']['value']): e['name']=b['label']['value']
        if re.match(r'^Q\d+$',e['name']) and not re.match(r'^Q\d+$',b['label']['value']): e['name']=b['label']['value']
        e['g'].add(g)
        if 'date' in b:
            y=int(b['date']['value'][:4]) if b['date']['value'][:4].isdigit() else None
            if y and (e['year'] is None or y<e['year']): e['year']=y
        if 'img' in b and not e['img']: e['img']=b['img']['value'].split('FilePath/')[1]
es=[e for e in E.values() if not re.match(r'^Q\d+$',e['name']) and (e['year'] or 0)<=2026]
AL=json.load(open('/tmp/wd/films_alias.json'))
for e in es: e['alias']=[a for a in AL.get(e['q'],[]) if 2<len(a)<80]
byk=collections.defaultdict(list)
for e in es: byk[key(e['name'])].append(e)
for k,l in byk.items():
    l.sort(key=lambda e:-e['sl'])
    for e in l[1:]: e['alias']=e.get('alias',[])+[e['name']+' '+str(e['year'] or '')];e['name']=f"{e['name']} ({e['year'] or 'film'})"
PIXAR=[("Toy Story",1995),("A Bug's Life",1998),("Toy Story 2",1999),("Monsters, Inc.",2001),("Finding Nemo",2003),("The Incredibles",2004),("Cars",2006),("Ratatouille",2007),("WALL-E",2008),("Up",2009),("Toy Story 3",2010),("Cars 2",2011),("Brave",2012),("Monsters University",2013),("Inside Out",2015),("The Good Dinosaur",2015),("Finding Dory",2016),("Cars 3",2017),("Coco",2017),("Incredibles 2",2018),("Toy Story 4",2019),("Onward",2020),("Soul",2020),("Luca",2021),("Turning Red",2022),("Lightyear",2022),("Elemental",2023),("Inside Out 2",2024),("Elio",2025)]
WDAS=[("Snow White and the Seven Dwarfs",1937),("Pinocchio",1940),("Fantasia",1940),("Dumbo",1941),("Bambi",1942),("Saludos Amigos",1942),("The Three Caballeros",1944),("Make Mine Music",1946),("Fun and Fancy Free",1947),("Melody Time",1948),("The Adventures of Ichabod and Mr. Toad",1949),("Cinderella",1950),("Alice in Wonderland",1951),("Peter Pan",1953),("Lady and the Tramp",1955),("Sleeping Beauty",1959),("One Hundred and One Dalmatians",1961),("The Sword in the Stone",1963),("The Jungle Book",1967),("The Aristocats",1970),("Robin Hood",1973),("The Many Adventures of Winnie the Pooh",1977),("The Rescuers",1977),("The Fox and the Hound",1981),("The Black Cauldron",1985),("The Great Mouse Detective",1986),("Oliver & Company",1988),("The Little Mermaid",1989),("The Rescuers Down Under",1990),("Beauty and the Beast",1991),("Aladdin",1992),("The Lion King",1994),("Pocahontas",1995),("The Hunchback of Notre Dame",1996),("Hercules",1997),("Mulan",1998),("Tarzan",1999),("Fantasia 2000",1999),("Dinosaur",2000),("The Emperor's New Groove",2000),("Atlantis: The Lost Empire",2001),("Lilo & Stitch",2002),("Treasure Planet",2002),("Brother Bear",2003),("Home on the Range",2004),("Chicken Little",2005),("Meet the Robinsons",2007),("Bolt",2008),("The Princess and the Frog",2009),("Tangled",2010),("Winnie the Pooh",2011),("Wreck-It Ralph",2012),("Frozen",2013),("Big Hero 6",2014),("Zootopia",2016),("Moana",2016),("Ralph Breaks the Internet",2018),("Frozen 2",2019),("Raya and the Last Dragon",2021),("Encanto",2021),("Strange World",2022),("Wish",2023),("Moana 2",2024),("Zootopia 2",2025)]
def pick(lst,label):
    out=set()
    for n,y in lst:
        m=[e for e in es if key(re.sub(r' \(\d{4}\)$','',e['name']))==key(n) and (e['year'] is None or abs(e['year']-y)<=1)]
        if not m: m=[e for e in es if key(re.sub(r' \(\d{4}\)$','',e['name'])).replace('wall e','walle')==key(n)]
        if m: out.add(max(m,key=lambda e:e['sl'])['name'])
        else: print(label,'missing',n,y)
    return out
pixar=pick(PIXAR,'pixar');disney=pick(WDAS,'disney')
for e in es:
    if e['name']=='Frozen 2': e['alias']=e.get('alias',[])+['Frozen II']
for e in es:
    if e['name'] in pixar|disney: e['g'].add('animated')
DD=json.load(open('/tmp/wd/films_dir.json'));DIR=DD['dir'];DN=DD['names']
cnt=collections.Counter(d for e in es for d in DIR.get(e['q'],[]))
fame=collections.Counter()
for e in es:
    for d in DIR.get(e['q'],[]): fame[d]+=e['sl']
top=[d for d,_ in fame.most_common(30) if cnt[d]>=6][:10]
print('directors',[(DN.get(d),cnt[d]) for d in top])
ob=tiers([e['sl'] for e in es],[100,65,40,25]);[e.__setitem__('ob',o) for e,o in zip(es,ob)]
S=lambda f:{e['name'] for e in es if f(e)}
dec=lambda a,b:S(lambda e:e['year'] is not None and a<=e['year']<b)
TH=[('animated','r',1,'Animated films','Genre',S(lambda e:'animated' in e['g'])),
 ('superhero','r',1,'Superhero films','Genre',S(lambda e:'superhero' in e['g'])),
 ('scifi','r',1,'Science-fiction films','Genre',S(lambda e:'scifi' in e['g'])),
 ('fantasy','r',1,'Fantasy films','Genre',S(lambda e:'fantasy' in e['g'])),
 ('old','c',2,'Released before 1980','Release date',S(lambda e:e['year'] is not None and e['year']<1980)),
 ('d80s','c',2,'Released in the 1980s','Release date',dec(1980,1990)),
 ('d90s','c',2,'Released in the 1990s','Release date',dec(1990,2000)),
 ('d00s','c',1,'Released in the 2000s','Release date',dec(2000,2010)),
 ('d10s','c',1,'Released in the 2010s','Release date',dec(2010,2020)),
 ('d20s','c',2,'Released in the 2020s','Release date',dec(2020,2030)),
 ('pixar','c',1,'Made by Pixar','Studio',pixar),
 ('disney','c',2,'Made by Walt Disney Animation Studios','Studio',disney),
 ]+[('dir'+d,'c',2,'Directed by '+DN.get(d,d),'Director',S(lambda e,d=d:d in DIR.get(e['q'],[]))) for d in top]
for t in TH: print(t[0],len(t[5]))
print('entities',len(es))
open('/tmp/wd/films.js','w').write(emit('FILM_DATA',es,TH))
