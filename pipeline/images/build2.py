# Builds the photo sheets: one set per topic, 1,000 tiles a sheet, 16 across.
import json,os,hashlib,urllib.parse
from PIL import Image,ImageOps
OUT='/home/claude/da/img';os.makedirs(OUT,exist_ok=True)
def data_names(js):
    s=open(js).read();d=json.loads(s[s.index('=')+1:-1]);return d['n'],dict(zip(d['n'],d['o']))
names=json.load(open('/tmp/p/names.json'))
names['cities'],_=data_names('/tmp/wd/cities.js');names['landmarks'],_=data_names('/tmp/wd/landmarks.js');names['wonders'],_=data_names('/tmp/wd/wonders.js')
iso=json.load(open('/tmp/wd/iso.json'));names['countries']=sorted(iso)
pick=json.load(open('/tmp/img/pick.json'));inat=json.load(open('/tmp/img/inat_ok.json'))
meal=json.load(open('/tmp/img/meal.json')) if os.path.exists('/tmp/img/meal.json') else {}
ovp=json.load(open('/tmp/img/ovpick.json')) if os.path.exists('/tmp/img/ovpick.json') else {}
allow=set(json.load(open('/tmp/img/ov_allow.json')))
T=json.load(open('/tmp/img/targets.json'));tf={f'{t}|{n}':f for t,n,f,o in T}
flags=json.load(open('/tmp/img/flags.json')) if os.path.exists('/tmp/img/flags.json') else {}
skip=set(json.load(open('/tmp/img/skip.json')))
import re as _re
def _k(x):return _re.sub(r'[^a-z0-9 ]','',x.lower()).strip()
def meal_ok(n):
    if n in ('Dumplings','Pizza','Tacos','Crepe','Sticky rice','Red curry','Tzatziki','Feta','Ricotta','Chorizo','Croissant','Greek salad','Teriyaki','Paneer','Empanada'):return False
    m=_k(meal[n]['meal']);return m==_k(n) or m.endswith(' '+_k(n))
P=lambda d,k:f'/tmp/img/{d}/'+hashlib.md5(k.encode()).hexdigest()
T_=96;COLS=16;PER=1000
man={};cred={}
for topic,ns in names.items():
    if topic in ('films','games','music','sports','languages'): continue
    tiles=[];idx={}
    for n in ns:
        k=f'{topic}|{n}'
        if k in skip: continue
        im=c=None
        try:
            grp=bool(inat.get(n) and inat[n].get('common') and (' and ' in inat[n]['common'] or ',' in inat[n]['common']))
            if topic=='animals' and inat.get(n) and not (grp and os.path.exists(P('raw',k))) and os.path.exists(P('inat_raw',n)):
                v=inat[n];im=Image.open(P('inat_raw',n));c=[v['attr'],v['lic'].upper().replace('CC-','CC '),v['src']]
            elif os.path.exists(P('raw',k)):
                f=tf.get(k) or (pick.get(k) or {}).get('file') or flags.get(n)
                im=Image.open(P('raw',k));c=['Wikimedia Commons',None,'https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(f or '')]
            elif topic=='food' and n in meal and meal_ok(n) and os.path.exists(P('meal_raw',n)):
                im=Image.open(P('meal_raw',n));c=['TheMealDB',None,meal[n]['src']]
            elif k in allow and ovp.get(k) and os.path.exists(P('ov_raw',k)):
                v=ovp[k];im=Image.open(P('ov_raw',k));c=[v['by'],v['lic'],v['src']]
            if im is None: continue
            im=ImageOps.exif_transpose(im).convert('RGBA')
            bg=Image.new('RGBA',im.size,(255,255,255,255));bg.alpha_composite(im);im=bg.convert('RGB')
            # flags keep their shape on a white square; photos are cropped to fill it
            if topic=='countries': im=ImageOps.pad(im,(T_,T_),Image.LANCZOS,color='white')
            else: im=ImageOps.fit(im,(T_,T_),Image.LANCZOS,centering=(0.5,0.45))
        except Exception: continue
        idx[n]=len(tiles);tiles.append(im);cred[k]=c
    if not tiles: continue
    rows=[]
    for sh in range(0,len(tiles),PER):
        part=tiles[sh:sh+PER];r=(len(part)+COLS-1)//COLS;rows.append(r)
        sheet=Image.new('RGB',(COLS*T_,r*T_),'white')
        for j,t in enumerate(part): sheet.paste(t,((j%COLS)*T_,(j//COLS)*T_))
        sheet.save(f'{OUT}/{topic}_{sh//PER}.webp','WEBP',quality=70,method=6)
    man[topic]={'r':rows,'i':idx};print(topic,len(tiles),'sheets',len(rows),flush=True)
# rule pictures unchanged
old=json.load(open('/tmp/img/manifest.json'));man['rules']=old['rules']
c0=json.load(open(f'{OUT}/credits.json'));cred.update({k:v for k,v in c0.items() if k.startswith('rule|')})
json.dump(man,open('/tmp/img/manifest2.json','w'),ensure_ascii=False)
json.dump(cred,open(f'{OUT}/credits.json','w'),ensure_ascii=False)
