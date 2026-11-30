import json,subprocess,re,glob,os
for f in glob.glob('/home/claude/da/img/*_*.webp'): os.remove(f)
subprocess.run(['python3','/tmp/img/build2.py'],check=True)
man=json.load(open('/tmp/img/manifest2.json'))
s=open('/home/claude/doubleagent.html').read()
s=re.sub(r'const PHOTO=/\*PHOTO\*/\{.*?\};','const PHOTO=/*PHOTO*/'+json.dumps(man,ensure_ascii=False,separators=(',',':'))+';',s,count=1,flags=re.S)
open('/home/claude/doubleagent.html','w').write(s);open('/home/claude/da/index.html','w').write(s);print('assembled',os.path.getsize('/home/claude/da/index.html')//1024,'KB')
