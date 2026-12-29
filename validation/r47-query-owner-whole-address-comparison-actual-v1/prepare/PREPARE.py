import ast,hashlib,json,resource,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
p=Path(sys.argv[1]);b=p.read_bytes();assert len(b)==418597 and hashlib.sha256(b).hexdigest()=="89b6fd2878b87bc1e67284fcd1042064f31338224554fe3087dc45d6ca5b81c8"
q=json.loads(b);raw=q["controller_utf8"].encode();assert len(raw)==26187 and hashlib.sha256(raw).hexdigest()=="37d48a6e327547964bd387b8aa67fcd93c9cd2875233bae9b4b38217b5075d5c"
rows=[]
for name,text in [("COMPARE.py",q["controller_utf8"])]+[(k,v["whole_utf8"])for k,v in q["original_controls"].items()if k.endswith(".py")]:
 raw=text.encode();ast.parse(raw,filename=name);compile(raw,name,"exec");rows.append(dict(name=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
for name,e in q["original_controls"].items():
 raw=e["whole_utf8"].encode();assert len(raw)==e["bytes"] and hashlib.sha256(raw).hexdigest()==e["sha256"]
assert not Path(q["output"]).exists();assert p.read_bytes()==b
signal.alarm(0);print(json.dumps(dict(status="PASS_FROZEN_INPUT_AND_PYTHON_AST_ONLY",input=dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),compiled=rows,original_controls=len(q["original_controls"]),HIA_executed=False,native_executed=False,limits=dict(cpu_seconds=5,memory_bytes=536870912,alarm_seconds=30)),sort_keys=True),flush=True)
