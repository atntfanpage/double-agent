import sys,json,os;sys.path.insert(0,'/tmp/img');from sq import sq
ids=set()
def add(rows,k,minsl=20):
    for r in rows:
        if int(r['sl']['value'])>=minsl: ids.add(r[k]['value'].split('/')[-1])
for f in ['cities_raw.json','cities_raw2.json','cities_raw3.json']:
    add(json.load(open('/tmp/wd/'+f)),'c',40)
for rs in json.load(open('/tmp/wd/wonders_raw.json')).values(): add(rs,'x',25)
for rs in json.load(open('/tmp/wd/films_raw.json')).values(): add(rs,'f',25)
add(json.load(open('/tmp/wd/games_all.json')),'f',20)
if os.path.exists('/tmp/wd/music_raw.json'):
    for rs in json.load(open('/tmp/wd/music_raw.json')).values(): add(rs,'f',30)
ids=sorted(ids);print('ids',len(ids),flush=True)
out=json.load(open('/tmp/wd/aliases.json')) if os.path.exists('/tmp/wd/aliases.json') else {}
todo=[i for i in ids if i not in out]
for i in range(0,len(todo),900):
    vals=' '.join('wd:'+x for x in todo[i:i+900])
    b=sq(f'SELECT ?f ?a WHERE {{ VALUES ?f {{ {vals} }} ?f skos:altLabel ?a FILTER(lang(?a) IN ("en","mul")) }}',tries=6)
    if b is None: continue
    for x in todo[i:i+900]: out.setdefault(x,[])
    for x in b: out[x['f']['value'].split('/')[-1]].append(x['a']['value'])
    json.dump(out,open('/tmp/wd/aliases.json','w'),ensure_ascii=False)
print('with aliases',sum(1 for v in out.values() if v))
