import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib
P=pathlib.Path;resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
q=json.loads("".join(sys.argv[1:]));root=P(q["root"]);code=root/"controls-v1";started=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)==ident(e);return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  assert read(p,pin(b))==b;return dict(path=str(p),**pin(b))
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p,pin(b))==b;return dict(path=str(p),**pin(b))
assert set(p.relative_to(code).as_posix()for p in code.rglob("*")if p.is_file())==set(q["files"])|{"PARENT_MODELS.json.zlib"}
for n,e in q["files"].items():read(code/n,e)
put(root/"preparation-v2/PREPARE.py",sys.orig_argv[5].encode())
put(root/"preparation-v2/INPUTS.raw.json","".join(sys.argv[1:]).encode())
transport=read(code/"PARENT_MODELS.json.zlib.b64",q["files"]["PARENT_MODELS.json.zlib.b64"])
assert transport.endswith(b"\n")and b"\n"not in transport[:-1]
models=base64.b64decode(transport[:-1],validate=True);assert pin(models)==q["models"]
put(code/"PARENT_MODELS.json.zlib",models)
ixraw=read(code/"PARENT_SOURCE_INDEX.json",q["files"]["PARENT_SOURCE_INDEX.json"]);I=json.loads(ixraw)
packed=read(q["inverse"]["file"]["path"],q["inverse"]["file"]);z=zlib.decompressobj();raw=z.decompress(packed)+z.flush()
assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==q["inverse"]["decoded"];inverse=json.loads(raw)
assert inverse["after_index"]==I and inverse["whole_forward_inverse"]is True
base=root/"parent110";assert base.is_dir()
rows={}
for group,directory,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
 assert len(I[group])==len(inverse["groups"][group])==count and set(I[group])==set(inverse["groups"][group]);rows[group]={}
 for n,e in I[group].items():
  p=P(n);assert str(p)==n and not p.is_absolute()and ".."not in p.parts
  row=inverse["groups"][group][n];b=row["after_utf8"].encode()
  assert pin(b)==row["after"]==ident(e)
  before=row["before_utf8"].encode();assert pin(before)==row["before"]
  rows[group][n]=put(base/directory/p,b)
assert sum(map(len,rows.values()))==110
for group,directory,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):assert {p.relative_to(base/directory).as_posix()for p in(base/directory).rglob("*")if p.is_file()}==set(I[group])
stage=dict(name="integral-leaf-diagnostics-graph-v1",unit="heptatorch-r47-c188-integral-leaf-diagnostics-graph-v1-followupv2.service",script="SOURCE.py",timeout_seconds=180,memory_max_bytes=2147483648,
 command=["/usr/bin/python3","-I","-S","-B",str(code/"SOURCE.py"),"--base-assembly",str(base),"--base-index",str(code/"PARENT_SOURCE_INDEX.json"),"--output",str(root/"proposal-v1")])
put(code/"RUN_SOURCE_INPUTS.json",dict(schema="r47.integral-leaf-diagnostics-source.cli.v1",actual_output=str(root/"actual-v1"),proposal_output=str(root/"proposal-v1"),stage=stage))
fixed={p.relative_to(code).as_posix():pin(p.read_bytes())for p in sorted(code.rglob("*"))if p.is_file()}
put(code/"FIXED_INPUTS.json",dict(schema="r47.integral-leaf-diagnostics-source.fixed-inputs.v1",files=fixed))
controls={p.relative_to(code).as_posix():pin(p.read_bytes())for p in sorted(code.rglob("*"))if p.is_file()}
cm=put(code/"CONTROL_MANIFEST.json",dict(schema="r47.integral-leaf-diagnostics-source.complete-controls.v1",files=controls))
for n,e in controls.items():
 b=read(code/n,e)
 if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
for group,entries in rows.items():
 for e in entries.values():read(e["path"],e)
r=dict(schema="r47.integral-leaf-diagnostics-source.preparation.v1",status="PASS_SELF_CONTAINED_ORIGINAL110_AND_CONTROLS",controls=cm,parent_source_index=dict(path=str(code/"PARENT_SOURCE_INDEX.json"),**pin(ixraw)),original_inverse=q["inverse"],copied_original110=rows,
 model_archive=q["models"],stage=stage,prior_preparation_exit_code=-14,existing_exact_members_preserved=True,elapsed_seconds=time.monotonic()-started,source_executed=False,native_executed=False,original_source_index_bytes_unchanged=True,all110_complete_bytes_verified=True)
e=put(root/"preparation-v2/REPORT.json",r);print(json.dumps(dict(status=r["status"],report=e,controls=cm,elapsed_seconds=r["elapsed_seconds"]),sort_keys=True),flush=True)
