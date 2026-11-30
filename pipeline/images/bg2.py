import json,os,time,hashlib,urllib.request,urllib.parse,sys,itertools,collections
UA2='DoubleAgentPuzzle/1.1 (https://github.com/atntfanpage/double-agent; daily puzzle photos) python-urllib/3'
sys.path.insert(0,'/tmp/img');from dl import thumb,UA
T=json.load(open('/tmp/img/targets.json'))
by=collections.defaultdict(list)
for t,n,f,o in T: by[t].append((o,n,f))
for t in by: by[t].sort()
# interleave topics so every topic fills its best-known answers first
order=[x for grp in itertools.zip_longest(*[[(t,)+e for e in by[t]] for t in by]) for x in grp if x]
# a brand-new topic with no photos goes first, best-known answers first
order=[x for x in order if x[0]=='landmarks' and x[1]<=4]+[x for x in order if not (x[0]=='landmarks' and x[1]<=4)]
P=lambda t,n:'/tmp/img/raw/'+hashlib.md5(f'{t}|{n}'.encode()).hexdigest()
log=open('/tmp/img/bg2.log','a')
for rnd in range(6):
    todo=[x for x in order if not os.path.exists(P(x[0],x[2]))]
    print('round',rnd,len(todo),file=log,flush=True)
    for t,o,n,f in todo:
        try:
            d=urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/wiki/Special:FilePath/'+urllib.parse.quote(f)+'?width=250',headers={'User-Agent':UA2}),timeout=25).read()
            open(P(t,n),'wb').write(d)
        except Exception: pass
        time.sleep(1.0)
print('end',file=log,flush=True)
