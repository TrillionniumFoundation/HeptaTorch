"""Physical input binding and real local child-process receipts for LayerNorm."""
import argparse,ast,copy,hashlib,json,os,pathlib,stat,subprocess,sys,time,traceback,types
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert p.is_absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==row,str(p);watch[str(p)]=row;return b
def put(p,b,mode=0o600):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def stable():
 for p,e in list(watch.items()):read(p,e)
def rel(n):
 p=pathlib.PurePosixPath(n);assert not p.is_absolute()and".."not in p.parts and all(x not in("","." )for x in p.parts);return p
def tree(root,expected,count):
 root=pathlib.Path(root);assert len(expected)==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected)
 return{n:read(root.joinpath(*rel(n).parts),e)for n,e in expected.items()}
def entry_pin(p):return dict(path=str(p),**pin(read(p)))
def package(root,sha):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 P=pathlib.Path(root).absolute();I=json.loads(read(P/"SOURCE_INPUTS.json",sha))
 for n,e in I["files"].items():read(P.joinpath(*rel(n).parts),e)
 return P,json.loads(read(P/"CONTRACT.json"))
def module(name,p):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def new_output(name,inputs):
 O=pathlib.Path(name).absolute();assert not O.exists()and not any(p.is_symlink()for p in O.parents)
 for p in inputs:
  p=pathlib.Path(p).absolute();assert O!=p and O not in p.parents and p not in O.parents
 O.mkdir(parents=True,mode=0o700);return O
def child(argv,O,stdin=None,env=None,timeout=3600):
 O=pathlib.Path(O);O.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 expired=False
 try:out,err=p.communicate(stdin,timeout=timeout)
 except subprocess.TimeoutExpired:expired=True;p.kill();out,err=p.communicate()
 r=dict(schema="heptatorch.real-os-child-process.r46.v1",process_kind="subprocess.Popen",pid=p.pid,argv=argv,environment=env,exit_code=p.returncode,timed_out=expired,stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-started,stdout=put(O/"stdout.bin",out),stderr=put(O/"stderr.bin",err),logs_written_fsynced_and_read_back=True,H_authority_claimed=False)
 if stdin is not None:r["stdin"]=put(O/"stdin.json",stdin)
 rp=put(O/"PROCESS.json",enc(r));return r,rp
def verify_receipt(p):
 r=json.loads(read(p["path"],p));assert r["schema"]=="heptatorch.real-os-child-process.r46.v1"and r["process_kind"]=="subprocess.Popen"and r["pid"]>0
 assert r["exit_code"]==0 and not r["timed_out"]and r["stdout_EOF"]and r["stderr_EOF"]and r["logs_written_fsynced_and_read_back"]and r["H_authority_claimed"]is False
 for k in("stdout","stderr"):read(r[k]["path"],r[k])
 return r
def source_state(G,C):
 G=pathlib.Path(G).absolute();S=json.loads(read(G/"SOURCE_PROOF.json"))
 assert S["schema"]=="heptatorch.layernorm-normal-api.native-source.r46.v1"and S["status"]=="PASS_SOURCE_ONLY"
 assert (S["functions"],S["unit_count"],S["source_count"],S["external_calls_after"])==(4234,53,71,22345)
 assert S["after"]==C["source71"]and S["client_after"]==C["client14"]and S["before"]==C["parent_source67"]and S["client_before"]==C["parent_client14"]and S["limits"]==C["limits"]
 assert set(S["changed_functions"])==set(C["changed16"])and set(S["new_functions"])==set(C["new39"])and not S["moved_functions"]
 for flag in("complete67_parent_inverse","complete14_client_inverse","all_existing_ABIs_preserved","all_original_owners_preserved","all14limits_unchanged"):assert S[flag]is True,flag
 assert pathlib.Path(S["candidate"])==G/"candidate"and pathlib.Path(S["client14"])==G/"client14"
 tree(G/"candidate",C["source71"],71);tree(G/"client14",C["client14"],14);tree(G/"reverse-parent67",C["parent_source67"],67);tree(G/"reverse-client-parent14",C["parent_client14"],14)
 return S
def done(O,r):
 stable();r["all_current_input_bytes_and_nine_fields_unchanged"]=True;r["inputs"]=put(O/"ALL_INPUTS.json",enc(watch));rp=put(O/"REPORT.json",enc(r))
 print(json.dumps(dict(status=r["status"],report=rp,source=r.get("source"),native=r.get("native"),passed=r.get("passed")),sort_keys=True),flush=True)
def failure(O,e):
 r=dict(status="FAIL_PRESERVED",type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),default_profile="HOLD",full_pytorch_rewrite_complete=False)
 if not(O/"REPORT.json").exists():put(O/"REPORT.json",enc(r))
 print(json.dumps(r,sort_keys=True),flush=True)
def asset(P,e,destination):
 import base64,lzma
 blocks=[]
 for part in e["parts"]:
  raw=read(P/part["file"],part);assert raw.endswith(b"\n");decoded=base64.b64decode(raw[:-1],validate=True);assert pin(decoded)==part["decoded"]and base64.b64encode(decoded)+b"\n"==raw;blocks.append(decoded)
 packed=b"".join(blocks);assert pin(packed)==e["compressed"]
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=536870912);raw=decoder.decompress(packed,max_length=e["plain"]["bytes"]+1)
 assert decoder.eof and not decoder.unused_data and pin(raw)==e["plain"]
 return put(destination,raw)
