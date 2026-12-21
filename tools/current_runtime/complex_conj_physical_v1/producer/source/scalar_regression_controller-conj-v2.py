import ast,copy,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
W=Path("/var/tmp/HeptaTorch-complex-tensor-elementwise-v1");P=Path("/var/tmp/HeptaTorch-complex-construction-root-recovery-v1/public/originals/construction/new-bindings-regression-inputs");F=Path("/var/tmp/HeptaTorch-complex-ieee640-root-v2")
request=json.load(sys.stdin)
C=Path("/var/tmp/HeptaTorch-complex-conj-physical-v1/regression704-v2");C.mkdir(exist_ok=False);M=Path("/var/tmp/HeptaTorch-complex-conj-physical-v1/transport-v1");N=Path(request["native"]);S=Path(request["source_root"]);ledger={}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(p):
 a=phys(p);b=p.read_bytes();assert phys(p)==a;v=dict(**pin(b),physical=a);assert str(p)not in ledger or ledger[str(p)]==v;ledger[str(p)]=v;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
save(C/"controller.py",read(Path(__file__)));save(C/"controller-request.json",enc(request))
image=N/"heptatorch";imagepin=pin(read(image));assert imagepin==request["image"]
source=read(S/"runtime.hepta");sourcepin=pin(source);assert sourcepin["sha256"]=="cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764"
binding_bytes={p.name:read(p)for p in sorted((M/"bindings/python/heptatorch").glob("*.py"))};assert len(binding_bytes)==11;bindings={n:pin(b)for n,b in binding_bytes.items()};assert bindings["_tensor.py"]["sha256"]=="3b7e931dace4ddf47351fbb2fe73c476d58b0de546fe30643332fc9f492ca361"
T=C/"inputs/ieee640"
for name in("run_ieee.py","verify_ieee.py","cases-v1.json","frozen-plan.json","run_native_subject.py"):save(T/name,read(P/"ieee640"/name))
assert pin(read(T/"cases-v1.json"))==dict(bytes=293268,sha256="312271e8c2c7b3e612bee493c13d1566947c8be6d68f5c3479ff50bc5782b353")
before=read(P/"ieee640/verify_new_subject.py");after=before.decode();changes=[
("902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65",sourcepin["sha256"]),
("ff86bbe333432d374c66caf54db42d7d85a9a8f0e4a91e40d179979ffec8636d",imagepin["sha256"])]
changes.append(("len(before)==15","len(before)==16"))
for old,new in changes:assert after.count(old)==1;after=after.replace(old,new)
back=after
for old,new in reversed(changes):assert back.count(new)==1;back=back.replace(new,old)
assert back.encode()==before
a,b=ast.parse(before),ast.parse(after)
for old,new in zip(a.body,b.body,strict=True):
 if isinstance(old,(ast.FunctionDef,ast.ClassDef))and old.name!="main":assert ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False)
save(T/"verify_new_subject.py",after.encode());save(T/"verify_new_subject.before.py",before);save(T/"verify_new_subject.inverse.json",enc(dict(before=pin(before),after=pin(after.encode()),changes=changes,whole_inverse=True,all_comparison_functions_unchanged=True)))
oldraw=read(P/"ieee640/subject-binding.json");subject=json.loads(oldraw);oldsubject=copy.deepcopy(subject)
subject.update(source_sha256=sourcepin["sha256"],native_image=imagepin,manifest_sha256=pin(read(S/"manifest.json"))["sha256"],build=pin(read(N/"build.json")),bindings=bindings,worker=pin(read(T/"run_native_subject.py")),comparer=pin(after.encode()),tensor_pair_protocol_bias=256)
save(T/"subject-binding.json",enc(subject));save(T/"subject-binding.before.json",oldraw);save(T/"subject-binding.inverse.json",enc(dict(before=pin(oldraw),after=pin(enc(subject)),before_value=oldsubject,after_value=subject,whole_before_bytes_preserved=True)))
for name,raw in binding_bytes.items():save(T/"bindings/python/heptatorch"/name,raw)
py=["/usr/bin/python3","-I","-S","-B"];commands=[
("native640",py+[str(T/"run_native_subject.py"),"--backend","native","--fixture-sha256",subject["fixture"]["sha256"],"--output",str(C/"native640"),"--bindings",str(T/"bindings/python"),"--image",str(image),"--subject-binding",str(T/"subject-binding.json")],240),
("comparison640",py+[str(T/"verify_new_subject.py"),"--torch",str(F/"torch-v2"),"--native",str(C/"native640"),"--output",str(C/"comparison640")],120)]
for group in("forward32","reverse32"):
 target=C/"inputs"/group
 for name in("cases-v1.json","reference.json","run_native_v1.py"):
  original=read(P/group/name);raw=original
  if name=="run_native_v1.py":
   old=b"assert len(paths)==15";new=b"assert len(paths)==16";assert original.count(old)==1
   raw=original.replace(old,new);assert raw.count(new)==1 and raw.replace(new,old)==original
   save(target/"run_native_v1.before.py",original);save(target/"run_native_v1.inverse.json",enc(dict(before=pin(original),after=pin(raw),old=old.decode(),new=new.decode(),whole_inverse=True,change="complete input population: 11 bindings plus 5 fixed inputs")))
  save(target/name,raw)
 for name,raw in binding_bytes.items():save(target/"bindings/python/heptatorch"/name,raw)
 commands.append((group,py+[str(target/"run_native_v1.py"),"--bindings",str(target/"bindings/python"),"--image",str(image),"--expected-image-sha256",imagepin["sha256"],"--reference",str(target/"reference.json"),"--output",str(C/group)],180))
save(C/"inputs-before.json",enc(ledger));stages=[]
for name,argv,budget in commands:
 save(C/(name+"-request.json"),enc(dict(argv=argv,timeout_seconds=budget)));t=time.monotonic()
 with(C/(name+"-stdout.bin")).open("xb")as o,(C/(name+"-stderr.bin")).open("xb")as e:p=subprocess.run(argv,stdout=o,stderr=e,timeout=budget)
 row=dict(name=name,exit_code=p.returncode,seconds=time.monotonic()-t,stdout=pin((C/(name+"-stdout.bin")).read_bytes()),stderr=pin((C/(name+"-stderr.bin")).read_bytes()),stdout_EOF=True,stderr_EOF=True);stages.append(row);save(C/(name+"-terminal.json"),enc(row));print(json.dumps(row,sort_keys=True),flush=True)
for p,row in ledger.items():
 q=Path(p);assert phys(q)==row["physical"]and pin(q.read_bytes())=={k:row[k]for k in("bytes","sha256")}
save(C/"inputs-after.json",enc(ledger));report=dict(status="PASS_SCALAR640_AND64_NEW_PAIR_BINDINGS"if all(x["exit_code"]==0 for x in stages)else"FAIL_SCALAR_REGRESSIONS",stages=stages,image=imagepin,source=sourcepin,bindings=bindings,all_inputs_physically_unchanged=True,fixtures_and_policy_unchanged=True,torch_recaptured=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
save(C/"report.json",enc(report));print(json.dumps(dict(status=report["status"],codes=[x["exit_code"]for x in stages]),sort_keys=True));raise SystemExit(int(any(x["exit_code"]for x in stages)))
