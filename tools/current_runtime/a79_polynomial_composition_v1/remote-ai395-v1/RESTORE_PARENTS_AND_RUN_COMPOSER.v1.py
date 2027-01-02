#!/usr/bin/env python3
"""Restore exact historical full inputs, then execute the unchanged frozen composer."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/polynomial-a79-integration-r68-v1")
PARENT=Path("/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1/installed")
F=ROOT/"frozen";RT="source82/tools/current_runtime/source/runtime.hepta";SR="source82/tools/current_runtime/source/"
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
started=time.monotonic();cpu_started=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def ident(b):return {k:pin(b)[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full exclusive write")
 os.chmod(p,mode);need(p.read_bytes()==b,"whole written readback");return pin(b)
def module(raw,p,name):
 n=types.ModuleType(name);n.__file__=str(p);exec(compile(raw,str(p),"exec"),n.__dict__);return n
report=dict(schema="heptatorch.a79-polynomial.remote-restoration-composition.v1",status="STARTED",original60494_replayed=False,root_parent_modified=False,all_old_failures_unchanged=True,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=2147483648,nice=19),original10_15_256_source_gate_executed=False,native_VM_Torch_executed=False,qualification_inherited=False)
exit_code=1
try:
 need(os.nice(0)==19,"original nice19")
 manifest_raw=(F/"FROZEN_INPUTS.json").read_bytes()
 need(pin(manifest_raw)=={"bytes":9401,"sha256":"340389d8d6f5e9920e10f17d5b20dc4f56644f3b05b0473d83137af5c2d1c760","git_blob_sha":"20d054181ba3f1693428d5811906b77795a9e595"},"fixed full frozen input index")
 manifest=json.loads(manifest_raw);need(len(manifest["files"])==35,"full35 input population")
 fields=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
 frozen={};versions={}
 for row in manifest["files"]:
  n=row["name"];p=F/n;need(all(not x.is_symlink()for x in(p,*p.parents)),"frozen symlink")
  with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
  need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and pin(b)==row["content"],"complete frozen input "+n)
  v=tuple(getattr(a,k)for k in fields);need(v==tuple(getattr(z,k)for k in fields)==tuple(getattr(p.lstat(),k)for k in fields),"frozen input changed")
  frozen[n]=b;versions[n]=v
 compose_raw=frozen["COMPOSE_COMPLETE113_CLIENT16.v1.py"]
 need(pin(compose_raw)=={"bytes":18007,"sha256":"532475f612f9b6c4e8c50304c39deb0cf1706070a3ae6f2f3f871dd1043bc0d4","git_blob_sha":"97acf728f6f4e710e4bb770d4ba975bd96f5cbfa"},"unchanged complete constructor")
 C=module(compose_raw,F/"COMPOSE_COMPLETE113_CLIENT16.v1.py","_frozen_original_composer")
 ep=PARENT/"ENTRY.py";entry=ep.read_bytes();need(ident(entry)==C.PINS["a79"]["entry"],"whole root a79 ENTRY")
 E=module(entry,ep,"_readonly_a79_entry");a79=E.load(PARENT/"package");need(ident(a79["data"][RT])==C.PINS["a79"]["runtime"],"whole root a79 runtime")
 need(not (ROOT/"parents").exists()and not(ROOT/"result").exists(),"fresh historical restoration and candidate")
 fs=C.defs(a79["data"][RT]);names=list(fs);need(len(names)==4693,"full original a79 functions")
 sum_names=names[4671:];need(len(sum_names)==22 and all(n.startswith("sum32_")for n in sum_names),"exact appended22")
 sum_tail=C.tail(a79["data"][RT],sum_names);base_runtime=a79["data"][RT][:-len(sum_tail)]
 for name,key in(("command","D7_COMMAND.hepta"),("reduce","D7_REDUCE.hepta")):
  base_runtime=C.one(base_runtime,fs[name],frozen[key],"full D7 restoration "+name)
 need(ident(base_runtime)==C.PINS["D7"]["runtime"],"exact full D7 runtime hash")
 roundtrip=base_runtime
 for name,key in(("command","D7_COMMAND.hepta"),("reduce","D7_REDUCE.hepta")):roundtrip=C.one(roundtrip,frozen[key],fs[name],"D7 forward "+name)
 need(roundtrip+sum_tail==a79["data"][RT],"entire D7-a79 inverse")
 base=dict(a79["data"]);base.update({RT:base_runtime,"PROFILE.json":frozen["D7_PROFILE.json"],SR+"manifest.json":frozen["D7_MANIFEST.json"],SR+"units/layernorm_interface_r46_v1.hepta":frozen["D7_UNIT_LAYER.hepta"],SR+"units/scan3920v1_28.hepta":frozen["D7_UNIT28.hepta"],SR+"units/scan3920v1_19.hepta":frozen["D7_UNIT19.hepta"]})
 delta=json.loads(frozen["POLY_DELTA.json"]);poly_runtime=base_runtime
 need(list(delta["changed"])==sorted(C.POLY_CHANGED)or set(delta["changed"])==set(C.POLY_CHANGED),"exact four tested polynomial edits")
 for name in C.POLY_CHANGED:
  d=delta["changed"][name];poly_runtime=C.one(poly_runtime,d["before"].encode(),d["after"].encode(),"restore tested Polynomial "+name)
 need(delta["added_names"]==C.POLY_ADDED,"original five private order")
 poly_tail="".join(delta["additions"][n]for n in C.POLY_ADDED).encode();poly_runtime+=poly_tail
 need(ident(poly_runtime)==C.PINS["poly"]["runtime"],"exact repaired8c complete runtime hash")
 back=poly_runtime[:-len(poly_tail)]
 for name in C.POLY_CHANGED:
  d=delta["changed"][name];back=C.one(back,d["after"].encode(),d["before"].encode(),"tested Polynomial full inverse "+name)
 need(back==base_runtime,"whole tested polynomial D7 inverse")
 poly=dict(base);poly.update({RT:poly_runtime,"PROFILE.json":frozen["POLY_PROFILE.json"],SR+"manifest.json":frozen["POLY_MANIFEST.json"],SR+"units/f64_normalization_math_r46_v1.hepta":frozen["POLY_MATH.hepta"],SR+"units/scan3920v1_26.hepta":frozen["POLY_UNIT26.hepta"]})
 restored=[]
 for label,data,key in(("D7",base,"D7_ENTRY.py"),("poly",poly,"POLY_ENTRY.py")):
  pr=ROOT/"parents"/label;need(len(data)==113,"exact113 restored population")
  for n,b in sorted(data.items()):put(pr/"package"/n,b,stat.S_IMODE((PARENT/"package"/n).stat().st_mode))
  put(pr/"ENTRY.py",frozen[key]);L=module(frozen[key],pr/"ENTRY.py","_restored_"+label)
  lc=L.load(pr/"package");need(lc["data"]==data and L.EXPECTED_PROFILE==C.PINS[label]["profile"],"all113 exact historical bytes "+label);L.recheck(lc)
  restored.append(dict(label=label,PROFILE=pin(data["PROFILE.json"]),runtime=pin(data[RT]),ENTRY=pin(frozen[key]),files=[dict(path=n,content=pin(b))for n,b in sorted(data.items())],fresh_physical_identity=True,historical_execution_replayed=False))
 cp=ROOT/"parents/poly/client/heptatorch";pm=json.loads(frozen["CLIENT_POLY_MANIFEST.json"])
 for n,p in pm.items():
  b=frozen["POLY_CLIENT_TENSOR.py"]if n=="_tensor.py"else frozen["POLY_CLIENT_SCHEDULER.py"]if n=="optim/lr_scheduler.py"else frozen["client-a79/"+n]
  need(pin(b)==p,"whole original polynomial client16 "+n);put(cp/n,b)
 need(len(pm)==16,"restored polynomial client16")
 E.recheck(a79);need(ep.read_bytes()==entry,"root original ENTRY unchanged")
 rr=dict(schema="heptatorch.exact-D7-and-polynomial113.from-a79.v1",status="PASS_TWO_FULL113_HISTORICAL_SOURCE_RESTORATIONS",restored=restored,complete_a79_inverse=True,complete_polynomial_inverse=True,original_root_parent_unchanged=True,source_gate_executed=False,native_or_model_executed=False)
 put(ROOT/"RESTORATION_REPORT.json",enc(rr))
 request=dict(parents={"D7":dict(package=str(ROOT/"parents/D7/package"),entry=str(ROOT/"parents/D7/ENTRY.py")),"a79":dict(package=str(PARENT/"package"),entry=str(PARENT/"ENTRY.py")),"poly":dict(package=str(ROOT/"parents/poly/package"),entry=str(ROOT/"parents/poly/ENTRY.py"))},clients={"a79":dict(root=str(F/"client-a79"),manifest=str(F/"CLIENT_A79_MANIFEST.json")),"poly":dict(root=str(cp),manifest=str(F/"CLIENT_POLY_MANIFEST.json"))})
 request_raw=enc(request);put(ROOT/"REQUEST.remote.v1.json",request_raw)
 sys.argv=[str(F/"COMPOSE_COMPLETE113_CLIENT16.v1.py"),"--request",str(ROOT/"REQUEST.remote.v1.json"),"--output",str(ROOT/"result")]
 status=C.main();need(status==0,"original frozen composition failed")
 candidate_report=(ROOT/"result/REPORT.json").read_bytes();jr=json.loads(candidate_report)
 need(jr["status"]=="PASS_DETERMINISTIC_COMPLETE113_CLIENT16_COMPOSITION_ONLY","actual new candidate complete composition")
 for n,raw in frozen.items():
  p=F/n;need(p.read_bytes()==raw and tuple(getattr(p.lstat(),k)for k in fields)==versions[n],"all frozen input physical identities unchanged")
 need((F/"FROZEN_INPUTS.json").read_bytes()==manifest_raw,"whole frozen manifest unchanged")
 used=time.process_time()-cpu_started;wall=time.monotonic()-started;need(used<=60 and wall<=90,"original full recovery-plus-construction budget")
 report.update(status="PASS_EXACT_HISTORICAL_RESTORATIONS_AND_UNCHANGED_COMPOSER",constructor=pin(compose_raw),restoration_report=pin(enc(rr)),candidate_report=pin(candidate_report),request=pin(request_raw),runtime=jr["runtime"],PROFILE=jr["PROFILE"],ENTRY=jr["ENTRY"],CLIENT16_MANIFEST=jr["CLIENT16_MANIFEST"],source_counts=jr["source_counts"],all_original_inputs_after_equal=True,CPU_seconds=used,wall_seconds=wall)
 exit_code=0
except BaseException:
 report.update(status="FAIL_REMOTE_RESTORATION_OR_COMPOSITION",error=traceback.format_exc(),CPU_seconds=time.process_time()-cpu_started,wall_seconds=time.monotonic()-started)
signal.alarm(0);put(ROOT/"REMOTE_COMPOSITION_REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);raise SystemExit(exit_code)
