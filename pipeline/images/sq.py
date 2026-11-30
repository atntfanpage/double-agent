import json,urllib.request,urllib.parse,time,sys
UA="DoubleAgentPuzzle/1.0 (https://claude.ai/artifact/42eQFmKWhQ5qXiKB1xutzv)"
def sq(q,tries=6,timeout=170):
    for a in range(tries):
        try:
            r=urllib.request.Request("https://query.wikidata.org/sparql",data=urllib.parse.urlencode({'query':q,'format':'json'}).encode(),headers={'User-Agent':UA,'Accept':'application/sparql-results+json'})
            t=time.time();b=json.load(urllib.request.urlopen(r,timeout=timeout))['results']['bindings'];print(f'  ok {len(b)} rows {time.time()-t:.0f}s',file=sys.stderr);return b
        except urllib.error.HTTPError as e:
            print('  http',e.code,e.read()[:120],file=sys.stderr);time.sleep(30 if e.code==429 else 15)
        except Exception as e:
            print('  err',str(e)[:80],file=sys.stderr);time.sleep(15)
    return None
def V(b,k):
    x=b.get(k);return x['value'] if x else None
