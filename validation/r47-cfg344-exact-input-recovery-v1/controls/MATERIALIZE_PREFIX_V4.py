import ast,hashlib,json,os,pathlib,stat
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read();t=os.fstat(f.fileno())
 assert all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"));return b
p=P("/home/qq/HeptaTorch-work/r47-cfg344-prefix-v4-controls.json");b=read(p);assert pin(b)=={"bytes":39666,"sha256":"80bb0929605343ad2e764f7626188652abcb59c447c37f1f6aec03a3ccaef766"};Q=json.loads(b);root=P(Q["root"])
assert pin(read(root/"controls-v2/CHECK_COMPLETE_PREFIX.py"))=={"bytes":3828,"sha256":"79d3b6f0caca3773a1e2779540b4aeca6ed1f4294aad73960854bec02ad03816"}
rows={}
for n,e in Q["files"].items():
 r=P(n);assert not r.is_absolute()and ".."not in r.parts
 raw=e["whole_utf8"].encode();assert pin(raw)=={k:e[k]for k in("bytes","sha256")}
 if n.endswith(".py"):ast.parse(raw,n);compile(raw,n,"exec")
 q=root/r;assert not q.exists()and not any(x.is_symlink()for x in(q,*q.parents));q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert read(q)==raw;rows[str(q)]=pin(raw)
q=json.loads(read(root/"prefix-execution-v4/REQUEST.json"));assert q["stage"]["timeout_seconds"]==600 and q["stage"]["memory_max_bytes"]==4294967296
report=dict(status="PASS_PREFIX_V4_CONTROL_MATERIALIZATION_ONLY",files=rows,controller_unchanged=True,compiler_executed=False,native_executed=False,prefix_executed=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();out=root/"PREFIX_V4_CONTROL_MATERIALIZATION.json"
with out.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert read(out)==raw;print(json.dumps(dict(status=report["status"],report=dict(path=str(out),**pin(raw))),sort_keys=True),flush=True)
