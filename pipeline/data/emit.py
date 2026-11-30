import json
def tiers(vals,cuts=None):
    # rarity by rank within the topic: best-known 3% common, then 7%, 15%, 25%, and the rest very rare
    order=sorted(range(len(vals)),key=lambda i:-vals[i]);n=len(vals);out=[5]*n
    for r,i in enumerate(order):
        p=r/n;out[i]=1 if p<.03 else 2 if p<.10 else 3 if p<.25 else 4 if p<.50 else 5
    return out
import os,re
_AL=json.load(open('/tmp/wd/aliases.json')) if os.path.exists('/tmp/wd/aliases.json') else {}
# familiar display names for well-known entries whose Wikidata label is formal; the formal name stays an accepted alias
RENAME={'Basilica and Expiatory Church of the Holy Family':'Sagrada Família','Frankenstein; or, The Modern Prometheus':'Frankenstein',
 'Strange Case of Dr Jekyll and Mr Hyde':'Dr Jekyll and Mr Hyde','Royal Monastery of San Lorenzo de El Escorial':'El Escorial',
 'Cathedral of Our Lady of Strasbourg':'Strasbourg Cathedral','Onze-Lieve-Vrouwekathedraal':'Antwerp Cathedral',
 'Cathedral Basilica of the Virgin of Incarnation':'Málaga Cathedral','Cathedral of the Savior in his Epiphany of Zaragoza':'La Seo, Zaragoza',
 'Clube de Regatas do Flamengo':'Flamengo','Sociedade Esportiva Palmeiras':'Palmeiras','Club Atlético Independiente':'Independiente',
 'Club Atlético Vélez Sarsfield':'Vélez Sarsfield','Club Atlético Rosario Central':'Rosario Central','Club Social y Deportivo Colo-Colo':'Colo-Colo',
 'Club Universitario de Deportes':'Universitario','Liga Deportiva Universitaria de Quito':'LDU Quito','Club de Gimnasia y Esgrima La Plata':'Gimnasia y Esgrima La Plata',
 'Associação Chapecoense de Futebol':'Chapecoense','Associação Portuguesa de Desportos':'Portuguesa','Real Madrid Club de Fútbol':'Real Madrid',
 'The History of Tom Jones, a Foundling':'Tom Jones','She: A History of Adventure':'She','Hard Times: For These Times':'Hard Times',
 'CSI: Crime Scene Investigation':'CSI','Tiger King: Murder, Mayhem and Madness':'Tiger King','Guardian: The Lonely and Great God':'Goblin'}
def emit(var,ents,themes,extra=None):
    taken={e['name'] for e in ents}
    for e in ents:
        new=RENAME.get(e['name'])
        if new and new not in taken:
            old=e['name'];e['name']=new;e['alias']=[old]+(e.get('alias') or [])
            for t in themes:
                if old in t[5]: t[5].discard(old) if isinstance(t[5],set) else None;t[5].add(new) if isinstance(t[5],set) else None
    """ents: list of dicts with name, ob, alias(list), iso(optional), img(optional)
       themes: list of (id,axis,d,label,dom,set_of_names)"""
    for e in ents:
        extra_al=[a for a in _AL.get(e.get('q') or '',[]) if 2<len(a)<70 and not re.match(r'^Q\d+$',a)]
        e['alias']=list(dict.fromkeys((e.get('alias') or [])+extra_al))
    names=[e['name'] for e in ents];ix={n:i for i,n in enumerate(names)}
    D={'n':names,'o':[e['ob'] for e in ents],
       'a':{e['name']:','.join(e['alias']) for e in ents if e.get('alias')},
       'c':{e['name']:e['iso'] for e in ents if e.get('iso')},
       't':[[i,a,d,l,dom,sorted(ix[x] for x in s if x in ix)] for i,a,d,l,dom,s in themes]}
    if extra: D.update(extra)
    return f'const {var}={json.dumps(D,ensure_ascii=False,separators=(",",":"))};'
