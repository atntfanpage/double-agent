import re
p='/home/claude/doubleagent.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a));s=s.replace(a,b)
# 1. data: replace wonders, add/replace new topics after WONDER_THEMES_DATA
lines=s.split('\n')
def setline(prefix,new):
    for i,l in enumerate(lines):
        if l.startswith(prefix): lines[i]=new;return True
    return False
setline('const WONDER_DATA=',open('/tmp/wd/wonders.js').read().strip())
NEW=[('LANDMARK','landmarks'),('NOVEL','novels'),('TV','tv'),('CLUB','clubs')]
at=next(i for i,l in enumerate(lines) if l.startswith('const WONDER_THEMES_DATA='))
for v,f in NEW:
    js=open(f'/tmp/wd/{f}.js').read().strip()
    if not setline(f'const {v}_DATA=',js):
        lines[at+1:at+1]=[js,f'const {v}_THEMES_DATA=fromData({v}_DATA);'];at+=2
s='\n'.join(lines)
if 'landmarks:{name:' not in s:
    rep(" wonders:{name:'Natural wonders',noun:'river, mountain, lake, desert or waterfall',",
     """ landmarks:{name:'Landmarks',noun:'building or monument',ph:'Type a landmark',rowField:'Kind of building',themes:LANDMARK_THEMES_DATA,find:lexicon(LANDMARK_THEMES_DATA,LANDMARK_DATA.a),show:a=>a},
 novels:{name:'Novels',noun:'novel',ph:'Type a novel',rowField:'Author or language',themes:NOVEL_THEMES_DATA,find:lexicon(NOVEL_THEMES_DATA,NOVEL_DATA.a),show:a=>a},
 tv:{name:'TV series',noun:'TV series',ph:'Type a TV series',rowField:'Country',themes:TV_THEMES_DATA,find:lexicon(TV_THEMES_DATA,TV_DATA.a),show:a=>a},
 clubs:{name:'Football clubs',noun:'football club',ph:'Type a football club',rowField:'Country',themes:CLUB_THEMES_DATA,find:lexicon(CLUB_THEMES_DATA,CLUB_DATA.a),show:a=>a},
 wonders:{name:'Natural wonders',noun:'river, mountain, lake, island, glacier or other natural feature',""")
    rep("const ORDER=['animals','food','countries','sports','instruments','elements','languages','cities','wonders','films','games','music'];",
        "const ORDER=['animals','food','countries','sports','instruments','elements','languages','cities','wonders','films','games','music','landmarks','novels','tv','clubs'];")
    rep(" wonders:INK(",""" landmarks:INK(`<path d="M6 42 h36"/><path d="M10 42 v-22 h6 v-4 h4 v4 h8 v-4 h4 v4 h6 v22z" fill="#fff"/><path d="M20 42 v-9 a4 4 0 0 1 8 0 v9"/><path d="M24 16 v-10 l7 3 l-7 3" fill="#ffe94d"/>`),
 novels:INK(`<path d="M24 12 C18 8 10 8 5 10 v28 c5 -2 13 -2 19 2 c6 -4 14 -4 19 -2 v-28 c-5 -2 -13 -2 -19 2z" fill="#fff"/><path d="M24 12 v28"/><path d="M30 6 v14 l3 -2 l3 2 v-14" fill="#ffe94d"/>`),
 tv:INK(`<rect x="5" y="14" width="38" height="25" rx="3" fill="#fff"/><rect x="10" y="19" width="28" height="15" fill="#ffe94d"/><path d="M17 14 L12 5 M31 14 L36 5 M16 43 h16"/>`),
 clubs:INK(`<circle cx="24" cy="24" r="17" fill="#fff"/><path d="M24 15 l8 6 -3 9 h-10 l-3 -9z" fill="#ffe94d"/><path d="M24 15 v-8 M32 21 l7 -3 M29 30 l5 6 M19 30 l-5 6 M16 21 l-7 -3"/>`),
 wonders:INK(""")
    rep("const KINDEM={wonders:{river:'🏞️',mountain:'🏔️',lake:'🛶',desert:'🏜️',waterfall:'💦'},",
        "const KINDEM={wonders:{river:'🏞️',mountain:'🏔️',lake:'🛶',desert:'🏜️',waterfall:'💦',island:'🏝️',cave:'🦇',glacier:'🧊',canyon:'⛰️'},landmarks:{castle:'🏰',palace:'👑',church:'⛪',mosque:'🕌',temple:'🛕',tall:'🏙️',bridge:'🌉',lighthouse:'🚨',stadium:'🏟️',museum:'🏛️',monument:'🗽'},")
    rep("from a pool of twelve","from a pool of ${ORDER.length}")
open(p,'w').write(s)
print('ok',len(s))
