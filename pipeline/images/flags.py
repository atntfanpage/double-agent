import sys,json,urllib.parse,urllib.request,hashlib,os,time;sys.path.insert(0,'/tmp/img');from sq import sq
from dl import thumb,UA
iso=json.load(open('/tmp/wd/iso.json'));inv={v:k for k,v in iso.items()}
b=sq('SELECT ?iso ?f WHERE { ?k wdt:P31 wd:Q3624078 ; wdt:P297 ?iso ; wdt:P41 ?f . }') or []
fl={}
for x in b:
    n=inv.get(x['iso']['value'])
    if n and n not in fl: fl[n]=urllib.parse.unquote(x['f']['value'].split('FilePath/')[1]).replace(' ','_')
print('flags',len(fl))
json.dump(fl,open('/tmp/img/flags.json','w'),ensure_ascii=False)
for rnd in range(5):
    for n,f in fl.items():
        p='/tmp/img/raw/'+hashlib.md5(f'countries|{n}'.encode()).hexdigest()
        if os.path.exists(p): continue
        try: d=urllib.request.urlopen(urllib.request.Request(thumb(f,250),headers={'User-Agent':UA}),timeout=25).read();open(p,'wb').write(d)
        except Exception: pass
        time.sleep(0.3)
print('have',sum(os.path.exists('/tmp/img/raw/'+hashlib.md5(f'countries|{n}'.encode()).hexdigest()) for n in fl))
