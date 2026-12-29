"""Create-only fixed C32 control transport; no product/controller execution."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True);raw=sys.stdin.buffer.read();rows=[]
if sys.argv[2]=="raw":items=[dict(name=sys.argv[3],bytes=int(sys.argv[4]),sha256=sys.argv[5],whole_utf8=raw.decode())]
else:items=json.loads(raw)["files"]
for x in items:
 n=PurePosixPath(x["name"]);assert not n.is_absolute()and".."not in n.parts and str(n)==x["name"]and"\\"not in str(n)
 b=x["whole_utf8"].encode();assert pin(b)=={k:x[k]for k in("bytes","sha256")}
 if str(n).endswith(".py"):ast.parse(b,filename=str(n))
 p=D/str(n);p.parent.mkdir(parents=True,exist_ok=True);created=False
 if p.exists():
  a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and p.read_bytes()==b
 else:
  with p.open("xb")as f:f.write(b);f.flush()
  created=True
 assert p.read_bytes()==b
 rows.append(dict(path=str(p),created=created,**pin(b)))
print(json.dumps(dict(status="PASS_EXACT_CONTROL_TRANSPORT_AND_AST",files=rows,cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=30,cgroup_claimed=False,product_executed=False),sort_keys=True),flush=True)
