import ast,hashlib,json,os,resource,runpy,signal,sys,time,io,contextlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(20)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
started=time.monotonic();p=Path("/home/qq/HeptaTorch-work/r47-query96-dptr-inline-root-v1.package.json");raw=p.read_bytes()
assert pin(raw)==dict(bytes=388363,sha256="1dcb2deff410856655b2b5adbff8e049f56823b57d82b3a3eb1dcdf8415c601e")
T=json.loads(raw);D=Path("/home/qq/HeptaTorch-work/r47-query96-dptr-inline-root-v1/portable");D.mkdir(exist_ok=True)
for n,e in T["files"].items():
 q=Path(n);assert not q.is_absolute()and".."not in q.parts
 b=e["whole_utf8"].encode();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 f=D/q;f.parent.mkdir(parents=True,exist_ok=True)
 if f.exists():assert f.is_file()and not f.is_symlink()and f.read_bytes()==b
 else:
  with f.open("xb")as h:h.write(b);h.flush()
 assert f.read_bytes()==b
 if n.endswith(".py"):ast.parse(b,n)
stream=io.StringIO()
with contextlib.redirect_stdout(stream):runpy.run_path(str(D/"READ_PACKAGE.py"),run_name="__main__")
R=dict(schema="r47.query96.dptr-portable-reader-actual.v2",status="PASS_PORTABLE_READER_ACTUAL",exit_code=0,elapsed_seconds=time.monotonic()-started,package_files=len(T["files"]),package_transport=pin(raw),reader=pin((D/"READ_PACKAGE.py").read_bytes()),result=json.loads(stream.getvalue()),model_reexecuted=False,native_executed=False,compiler_executed=False,limits=dict(cpu_seconds=10,address_space_bytes=1073741824,alarm_seconds=20))
out=D.parent/"READER_ACTUAL_V2.json";b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode()
with out.open("xb")as h:h.write(b);h.flush()
assert out.read_bytes()==b
print(json.dumps(dict(status=R["status"],report=dict(path=str(out),**pin(b)),elapsed_seconds=R["elapsed_seconds"]),sort_keys=True),flush=True)
