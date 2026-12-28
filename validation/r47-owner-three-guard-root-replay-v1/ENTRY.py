"""Root finite independent reader and component replay; no SOURCE or native dispatch."""
import base64,hashlib,json,os,resource,signal,stat,subprocess,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(70)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary file");b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read")
 if e is not None:need(pin(b)==ident(e),"whole pinned input "+str(p))
 return b
traw=read(sys.argv[1]);need(pin(traw)["sha256"]==sys.argv[2],"transport SHA256");T=json.loads(traw)
D=Path(T["destination"]);D.mkdir();P=D/"package";P.mkdir()
def put(name,b):
 b=b if isinstance(b,bytes)else enc(b);p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"published full bytes");return dict(path=str(p),**pin(b))
started=time.monotonic();cpu=time.process_time();R=dict(schema="r47.owner-three-guard.root-independent-replay.v1",status="STARTING",host="desktop",pid=os.getpid(),python=sys.executable,python_version=sys.version,transport=dict(path=sys.argv[1],**pin(traw)),entry=pin(read(__file__)),limits=dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=70),Owner196_qualification=None,SOURCE_qualification=None,native_qualification=None,stages=[])
rc=1
try:
 files={}
 for e in T["files"]:
  rel=Path(e["path"]);need(not rel.is_absolute()and rel.parts and all(x not in(".","..")for x in rel.parts),"safe package relative path")
  raw=read(e["source_path"],e)if e["source_path"]else e["whole_utf8"].encode()
  need(pin(raw)==ident(e),"whole transferred original")
  need(hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()==e["git_blob"],"whole Git blob identity")
  files[e["path"]]=put("package/"+e["path"],raw)
 need(len(files)==60 and sum(e["bytes"]for e in files.values())==3114732,"complete60 original byte domain")
 put("MATERIALIZATION.json",dict(files=files,existing_source_files=44,Git_transport_files=16,source_ledger=T["source_ledger"]))
 request=dict(command=[sys.executable,"-I","-S","-B",str(P/"READ_PACKAGE.py")],cwd=str(P),environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},timeout_seconds=50)
 put("READER_REQUEST.json",request);a=time.monotonic();child=subprocess.Popen(request["command"],cwd=P,env=request["environment"],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 timed=False
 try:out,err=child.communicate(timeout=50)
 except subprocess.TimeoutExpired:timed=True;child.kill();out,err=child.communicate()
 actual=dict(pid=child.pid,exit_code=child.returncode,outer_timeout=timed,elapsed_seconds=time.monotonic()-a,stdout=put("reader.stdout.log",out),stderr=put("reader.stderr.log",err))
 R["reader_actual"]=actual;put("READER_ACTUAL.json",actual);need(not timed and child.returncode==0 and not err,"unchanged offline reader actual PASS")
 result=json.loads(out);need(result["status"]=="PASS_OFFLINE_COMPLETE_ORIGINAL_RECORDS_ONLY","reader result");R["reader_result"]=result
 I=json.loads(read(P/"records/proofs/INDEX.json"));E=I["members"]["guard_v2"];pieces=[]
 for e in E["parts"]:pieces.append(base64.b64decode(read(P/"records/proofs"/e["path"],e).strip(),validate=True))
 packed=b"".join(pieces);need(pin(packed)==ident(E["original"]["file"]),"complete proof compressed")
 d=zlib.decompressobj();pr=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(pr)==ident(E["original"]["decoded"]),"complete proof decoded")
 proof=json.loads(pr);S=json.loads(read(P/"source/PATCH_SPEC.json"));VM=read(P/"source/SOURCE_MODEL.original.py")
 def module(name,rel):
  raw=read(P/rel);m=types.ModuleType(name);exec(compile(raw,rel,"exec"),m.__dict__);return m
 V=module("_root_guard_relation","source/INDEPENDENT_VERIFY.py");G=module("_root_guard_original_HIA","source/FULL_HIA_MODEL.py")
 a=time.monotonic();c=time.process_time();symbolic=V.verify(S);neg=V.negative_controls(S)
 def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 need(canonical(symbolic)==canonical(proof["symbolic_relation"])and canonical(neg)==canonical(proof["symbolic_negative_controls"]),"fresh complete288 and6 exact original records")
 R["symbolic_replay"]=dict(assignments=symbolic["total_assignments"],negative_controls=len(neg),whole_original_records_equal=True,elapsed_seconds=time.monotonic()-a,CPU_seconds=time.process_time()-c)
 F=proof["construction_comparison"]["observations"][0]["whole_memory"];d=zlib.decompressobj();fixture=d.decompress(base64.b64decode(F["data"],validate=True))+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(fixture)==ident(F),"exact complete modeled Owner")
 a=time.monotonic();c=time.process_time();dynamic=G.verify(S,VM,fixture)
 need(canonical(dynamic)==canonical(proof["full_HIA_equivalence"]),"fresh complete255 and5 exact original records")
 R["full_HIA_replay"]=dict(controls=len(dynamic["controls"]),negative_controls=len(dynamic["negative_controls"]),whole_original_records_equal=True,fixture=pin(fixture),elapsed_seconds=time.monotonic()-a,CPU_seconds=time.process_time()-c,primitive_shortcut_calls=dynamic["primitive_shortcut_calls"])
 replay=dict(symbolic_relation=symbolic,symbolic_negative_controls=neg,full_HIA_equivalence=dynamic)
 replay_raw=enc(replay);R["complete_replay"]=dict(file=put("COMPLETE_REPLAY.json.zlib",zlib.compress(replay_raw,9)),decoded=pin(replay_raw))
 need(all(pin(read(P/name))==ident(e)for name,e in files.items()),"all60 package bytes unchanged")
 R["all60_inputs_unchanged"]=True;R["status"]="PASS_OFFLINE_READER_AND_FRESH_288_SYMBOLIC_255_FULL_HIA";rc=0
except Exception as e:R["error"]=dict(type=type(e).__name__,message=str(e))
R.update(exit_code=rc,elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu)
rp=put("REPORT.json",R);print(json.dumps(dict(report=rp,status=R["status"],exit_code=rc,elapsed_seconds=R["elapsed_seconds"],error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(rc)
