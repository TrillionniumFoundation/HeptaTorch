import hashlib,json,os,stat,sys
from pathlib import Path
R=Path('/var/tmp/HeptaTorch-current35-complete-oracle-source-H-v1')
P=R/'package'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
payload=sys.stdin.buffer.read();bundle=json.loads(payload);lock=bundle['source-lock.json'].encode()
need(pin(lock)=={'bytes':3319,'sha256':"a72a59368d2622456b980af35b58fa09b315eccb954ae4c5976c8e055d9f543e"},'whole exact source-lock')
spec=json.loads(lock);need(set(bundle)==set(spec['files'])|{'source-lock.json'},'whole source closure')
R.mkdir(parents=True,exist_ok=False);P.mkdir()
(R/'received-source.json').write_bytes(payload);(R/'received-source.json').chmod(0o644)
for rel,text in bundle.items():
 q=Path(rel);need(not q.is_absolute()and '..'not in q.parts,'declared safe relative file')
 raw=text.encode()
 if rel!='source-lock.json':need(dict(**pin(raw),mode=420)==spec['files'][rel],'whole source pin')
 p=P/q;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as out:out.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw and p.stat().st_nlink==1 and stat.S_IMODE(p.stat().st_mode)==420,'exact independent materialization')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(P/'run.py'),'--expected-source-lock-sha256','a72a59368d2622456b980af35b58fa09b315eccb954ae4c5976c8e055d9f543e','--output',str(R/'actual-v1')])
