import sys,json,os;sys.path.insert(0,'/tmp/img');from sq import sq
def fetch(qs):
    out=json.load(open('/tmp/wd/aliases.json')) if os.path.exists('/tmp/wd/aliases.json') else {}
    todo=sorted(set(q for q in qs if q and q not in out))
    for i in range(0,len(todo),800):
        part=todo[i:i+800];vals=' '.join('wd:'+x for x in part)
        b=sq(f'SELECT ?f ?a WHERE {{ VALUES ?f {{ {vals} }} ?f skos:altLabel ?a FILTER(lang(?a) IN ("en","mul")) }}',tries=6)
        if b is None: continue
        for x in part: out.setdefault(x,[])
        for x in b: out[x['f']['value'].split('/')[-1]].append(x['a']['value'])
        json.dump(out,open('/tmp/wd/aliases.json','w'),ensure_ascii=False)
    return out
if __name__=='__main__':
    raw=json.load(open(sys.argv[1]));k=sys.argv[2];m=int(sys.argv[3])
    rows=[r for v in (raw.values() if isinstance(raw,dict) else [raw]) for r in v]
    fetch([r[k]['value'].split('/')[-1] for r in rows if int(r['sl']['value'])>=m])
