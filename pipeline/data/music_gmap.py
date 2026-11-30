import sys,json;sys.path.insert(0,'/tmp/img');from sq import sq
M=json.load(open('/tmp/wd/music_extra.json'));gs=sorted({g for v in M['genre'].values() for g in v})
ROOT={'rock':['Q11399'],'pop':['Q37073'],'hiphop':['Q11401'],'rnb':['Q45981','Q131272','Q164444'],'metal':['Q38848'],'kpop':['Q213665'],'country':['Q83440'],'jazz':['Q8341'],'electronic':['Q9778','Q316930']}
gmap={}
for k,roots in ROOT.items():
    for i in range(0,len(gs),1500):
        vals=' '.join('wd:'+x for x in gs[i:i+1500]);rv=' '.join('wd:'+x for x in roots)
        for x in (sq(f'SELECT DISTINCT ?g WHERE {{ VALUES ?g {{ {vals} }} VALUES ?r {{ {rv} }} ?g wdt:P279* ?r }}',tries=6) or []): gmap.setdefault(x['g']['value'].split('/')[-1],[]).append(k)
json.dump(gmap,open('/tmp/wd/music_gmap.json','w'));print(len(gs),'genres',len(gmap),'mapped')
