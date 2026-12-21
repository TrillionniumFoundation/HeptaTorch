import ast,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
P=Path(sys.argv[1]);p=json.loads(P.read_bytes());R=Path(p["root"]);F=Path(p["frozen"]);O=R/"tests/ieee640-v1";O.mkdir(parents=True,exist_ok=False);ledger={};contents={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(f):
 s=f.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not f.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(f,expected=None):
 q=phy(f);b=f.read_bytes();assert q==phy(f)
 if expected:assert pin(b)==expected,(f,pin(b),expected)
 ledger[str(f)]=dict(**pin(b),physical=q);contents[str(f)]=b;return b
def save(f,b):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open("xb")as s:s.write(b);s.flush();os.fsync(s.fileno())
def derivation(old,new,changes):
 t=new.decode()
 for c in reversed(changes):
  assert t.count(c["after"])==c["count"];t=t.replace(c["after"],c["before"])
 assert t.encode()==old
 ast.parse(new)
 return dict(before=pin(old),after=pin(new),replacements=changes,whole_file_inverse=True)
read(Path(__file__).resolve());read(P)
fixture=read(F/"cases-v1.json",dict(bytes=293268,sha256="312271e8c2c7b3e612bee493c13d1566947c8be6d68f5c3479ff50bc5782b353"));spec=json.loads(fixture)
worker=read(F/"run_ieee.py",dict(bytes=11018,sha256="d09e9137d049c1c230d84bad762e8821cc500624a6b259669670a902b2f47617"))
comparer=read(F/"verify_ieee.py",dict(bytes=16029,sha256="5fe659fa59da7f1497cd7a12e1c2e022ddc804031dd332d11c9f84cd1ecb1964"))
plan=read(F/"frozen-plan.json",dict(bytes=558,sha256="a0fe0bfe335dae16de9d3fc4edc19b5a833bd8cffb0edceced76d052100e0674"))
w=p["worker"].encode();v=p["comparer"].encode();inverses=dict(worker=derivation(worker,w,p["worker_inverse"]),comparer=derivation(comparer,v,p["comparer_inverse"]))
def functions(raw):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
oldwf=functions(worker);newwf=functions(w);oldvf=functions(comparer);newvf=functions(v)
assert oldwf.keys()==newwf.keys()and oldvf.keys()==newvf.keys()
for name in oldwf:
 if name!="main":assert oldwf[name]==newwf[name],name
for name in oldvf:
 if name!="main":assert oldvf[name]==newvf[name],name
sr=json.loads(read(R/"materialized-v1/source-report.json"));br=read(R/"cold-v1/native/build.json");build=json.loads(br);nr=json.loads(read(R/"cold-readback-v1/report.json"))
assert nr["status"]=="PASS_COMPLETE_SEMANTIC_COLD_READBACK"and build["status"]=="PASS_NATIVE_BUILD_ONLY"and sr["source_sha256"]==build["source_sha256"]==nr["source_sha256"]
image=R/"cold-v1/native/heptatorch";image_id=pin(read(image));assert image_id==dict(bytes=build["native_bytes"],sha256=build["native_sha256"])
for name,b in [("run_ieee.py",worker),("verify_ieee.py",comparer),("cases-v1.json",fixture),("frozen-plan.json",plan),("run_native_subject.py",w),("verify_new_subject.py",v)]:save(O/name,b)
binding=dict(schema="heptatorch.complex-ieee640.new-subject.v1",fixture=pin(fixture),parent_source_sha256=spec["source_sha256"],parent_native_image=spec["native_image"],source_sha256=sr["source_sha256"],manifest_sha256=sr["manifest_sha256"],native_image=image_id,build=pin(br),worker=pin(w),comparer=pin(v),bindings=spec["bindings"],frozen_cases_and_policy_unchanged=True,reference_recaptured=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
save(O/"subject-binding.json",enc(binding));save(O/"whole-file-inverses.json",enc(inverses))
for name,expected in spec["bindings"].items():save(O/"bindings/python/heptatorch"/name,read(F/"native-capacity-v1/executed-source/bindings"/name,expected))
save(O/"preparation-report.json",enc(dict(status="PASS_EXPLICIT_NEW_SUBJECT_PREPARATION",binding=binding,whole_file_inverses=True,all_numerical_helper_function_AST_unchanged=True,frozen_fixture_whole_bytes_unchanged=True,native_executed=False,torch_executed=False)))
commands=[("native640",["/usr/bin/python3","-I","-S","-B",str(O/"run_native_subject.py"),"--backend","native","--fixture-sha256",pin(fixture)["sha256"],"--bindings",str(O/"bindings/python"),"--image",str(image),"--subject-binding",str(O/"subject-binding.json"),"--output",str(R/"native640-v1")],300),("comparison640",["/usr/bin/python3","-I","-S","-B",str(O/"verify_new_subject.py"),"--torch",str(F/"torch-v2"),"--native",str(R/"native640-v1"),"--output",str(R/"comparison640-v1")],300)]
for group,oldroot,refpath in [("forward32","/var/tmp/HeptaTorch-complex-binary-frontend-root-v2","reference-torch-cases.json"),("reverse32","/var/tmp/HeptaTorch-complex-reverse32-root-v1","torch-v1/cases-result.json")]:
 B=Path(oldroot);T=R/"tests"/group;T.mkdir(parents=True,exist_ok=False)
 before=json.loads(read(B/"actual-native-v1/inputs-before.json"));reg={Path(x["path"]).name:{k:x[k]for k in("bytes","sha256")}for x in before}
 for src,dest in [(B/"run_native_v1.py",T/"run_native_v1.py"),(B/"cases-v1.json",T/"cases-v1.json"),(B/refpath,T/"reference.json")]:save(dest,read(src,reg[src.name]))
 names=sorted((B/"actual-native-v1/executed-source/bindings").glob("*.py"));assert len(names)==10
 for src in names:save(T/"bindings/python/heptatorch"/src.name,read(src,reg[src.name]))
 commands.append((group,["/usr/bin/python3","-I","-S","-B",str(T/"run_native_v1.py"),"--bindings",str(T/"bindings/python"),"--image",str(image),"--expected-image-sha256",image_id["sha256"],"--reference",str(T/"reference.json"),"--output",str(R/(group+"-v1"))],210))
save(O/"all-preparation-inputs.json",enc(ledger));terminals=[];control=R/"actual640-and64-control-v1";control.mkdir(exist_ok=False)
for label,argv,timeout in commands:
 save(control/(label+".request.json"),enc(dict(argv=argv,timeout_seconds=timeout)))
 started=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=timeout);save(control/(label+".stdout.bin"),r.stdout);save(control/(label+".stderr.bin"),r.stderr)
 row=dict(label=label,argv=argv,timeout_seconds=timeout,exit_code=r.returncode,elapsed_seconds=time.monotonic()-started,stdout_EOF=True,stderr_EOF=True,stdout=pin(r.stdout),stderr=pin(r.stderr));terminals.append(row);save(control/(label+".terminal.json"),enc(row));sys.stdout.buffer.write(r.stdout);sys.stderr.buffer.write(r.stderr);sys.stdout.flush();sys.stderr.flush()
for path,row in ledger.items():assert phy(Path(path))==row["physical"]and Path(path).read_bytes()==contents[path]
report=dict(status="PASS_NEW_SUBJECT_640_AND_PUBLISHED64"if all(x["exit_code"]==0 for x in terminals)else"FAIL_NEW_SUBJECT_FINITE_TESTS",commands=terminals,all_preparation_inputs_physically_unchanged=True,source_sha256=sr["source_sha256"],native_image=image_id,source33_qualified=False,original35_qualified=False,default_promoted=False)
save(control/"report.json",enc(report));print(json.dumps(dict(status=report["status"],codes=[x["exit_code"]for x in terminals]),sort_keys=True),flush=True)
raise SystemExit(int(any(x["exit_code"]!=0 for x in terminals)))
