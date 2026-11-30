import json,hashlib,urllib.parse,urllib.request,time,os,sys,concurrent.futures as cf
UA="DoubleAgentPuzzle/1.0 (https://claude.ai/artifact/42eQFmKWhQ5qXiKB1xutzv; classroom puzzle game) python-urllib/3"
V=json.load(open('/tmp/img/variants.json'));S=json.load(open('/tmp/img/sitelinks.json'))
pick={}
for k,vs in V.items():
    for v in vs:
        if v in S: pick[k]={'title':v,'item':S[v][0],'file':urllib.parse.unquote(S[v][1].split('Special:FilePath/')[1]).replace(' ','_')};break
json.dump(pick,open('/tmp/img/pick.json','w'),ensure_ascii=False)
by={}
for k in V: by.setdefault(k.split('|')[0],[0,0]);by[k.split('|')[0]][0]+=1;by[k.split('|')[0]][1]+=k in pick
print(by)
def thumb(f,w=330):
    h=hashlib.md5(f.encode()).hexdigest();q=urllib.parse.quote(f)
    ext=f.rsplit('.',1)[-1].lower();suf='.png' if ext in('svg',) else '.jpg' if ext in('tif','tiff') else ''
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}{suf}"
os.makedirs('/tmp/img/raw',exist_ok=True)
def get(k):
    f=pick[k]['file'];out='/tmp/img/raw/'+hashlib.md5(k.encode()).hexdigest()
    if os.path.exists(out):return k,'have'
    for t in range(5):
        try:
            r=urllib.request.Request(thumb(f),headers={'User-Agent':UA})
            d=urllib.request.urlopen(r,timeout=60).read();open(out,'wb').write(d);return k,'ok'
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(10*(t+1));continue
            if e.code in(400,404,500) and t==0:
                # small originals can't be scaled up; take the original
                try:
                    h=hashlib.md5(f.encode()).hexdigest();u=f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(f)}"
                    d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60).read()
                    if len(d)<6_000_000: open(out,'wb').write(d);return k,'orig'
                except Exception: pass
                return k,f'http{e.code}'
            time.sleep(3)
        except Exception as e: time.sleep(3)
    return k,'fail'
if len(sys.argv)>1:
    res={}
    with cf.ThreadPoolExecutor(4) as ex:
        for k,s in ex.map(get,list(pick)):res[s]=res.get(s,0)+1
    print(res)
