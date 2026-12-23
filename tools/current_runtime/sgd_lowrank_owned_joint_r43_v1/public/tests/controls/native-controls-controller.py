import concurrent.futures,hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 inputs[str(p)]=dict(path=str(p),**pin(b),physical=ph);return b
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));put(O/"OBSERVER_REBIND_DERIVATION.json",enc(q["observer_derivation"]))
cold=json.loads(read(q["cold_report"]["path"],q["cold_report"]));assert cold["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"
product=cold["products"]["cold1"];binary=Path(product["directory"])/"heptatorch";image=product["whole_products"]["heptatorch"];read(binary,image)
package=json.loads(read(q["package"]["path"],q["package"]));assert package["status"]=="PASS_EXACT_ORIGINAL_CONTROLS_MATERIALIZED_NOT_EXECUTED"
P=Path(q["package"]["path"]).parent;repo=Path(package["repository"]);client=Path(package["client"]);members=sorted(p for p in client.rglob("*")if p.is_file());assert len(members)==14
for p in sorted(P.rglob("*")):
 if p.is_file():read(p)
base=json.loads(read(P/"root52-basis/request.json"));base.pop("controller");base["controller"]=(P/"root52-controller.py").read_text()
old_binary=base["binary"];old_client=Path(base["client"]);old_observer=base["observer"];base["root"]=str(O/"root52");base["binary"]=str(binary);base["client"]=str(client);base["observer"]=q["observer"]
newpins={}
for p,expected in base["pins"].items():
 if p==old_binary:newpins[str(binary)]=image
 elif p==old_observer:
  assert expected==dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b");read(q["observer"],expected);newpins[q["observer"]]=expected
 elif str(p).startswith(str(old_client)+"/"):
  np=client/Path(p).relative_to(old_client);newpins[str(np)]=pin(read(np))
 else:read(p,expected);newpins[p]=expected
base["pins"]=newpins;base["input_directories"]=[str(client),str(binary.parent)]
base["fixed_torch_report"]=package["root52_reference"]["path"];base["fixed_torch_process"]=package["root52_process"];base["pins"][base["fixed_torch_report"]]={k:package["root52_reference"][k]for k in("bytes","sha256")}
assert base["worker"]==(P/"root52-basis/worker.py").read_text()and base["plan"]==json.loads((P/"root52-basis/plan.json").read_text())
put(O/"root52-request.json",enc(base))
python=base["native_python"]
jobs=[
 ("root52",[python,"-I","-S","-B",str(P/"root52-controller.py")],enc(base),O/"root52/REPORT.json"),
 ("protocol25",[python,"-I","-S","-B",package["protocol"]["path"],"--binary",str(binary),"--bindings",str(client),"--output",str(O/"protocol25")],b"",O/"protocol25/report.json"),
 ("f64_82",[python,"-I","-S","-B",str(repo/"tests/python_sgd_f64_v1/run.py"),"--mode","native","--reference",str(repo/"tests/python_sgd_f64_v1/reference.json"),"--binary",str(binary),"--expected-sha256",image["sha256"],"--output",str(O/"f64_82")],b"",O/"f64_82/report.json")]
def run(job):
 name,argv,data,rp=job;put(O/(name+"-invocation.json"),enc(dict(argv=argv,timeout=900)));started=time.monotonic()
 with(O/(name+".stdout")).open("xb")as so,(O/(name+".stderr")).open("xb")as se:
  proc=subprocess.run(argv,input=data,stdout=so,stderr=se,timeout=900);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 receipt=dict(exit_code=proc.returncode,seconds=time.monotonic()-started,stdout=pin((O/(name+".stdout")).read_bytes()),stderr=pin((O/(name+".stderr")).read_bytes()))
 put(O/(name+"-process.json"),enc(receipt));return name,receipt
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:processes=dict(pool.map(run,jobs))
reports={}
for name,_,_,rp in jobs:
 if rp.exists():
  raw=read(rp);parsed=json.loads(raw);reports[name]=dict(path=str(rp),**pin(raw),status=parsed["status"],passed=parsed.get("passed"),total=parsed.get("total",parsed.get("cases")),sgd_passed=parsed.get("sgd_passed"),frames=parsed.get("frames"))
for path,row in inputs.items():assert row["physical"]=={k:str(getattr(Path(path).lstat(),k))for k in F}and pin(Path(path).read_bytes())=={k:row[k]for k in("bytes","sha256")}
passed=len(reports)==3 and reports["root52"]["sgd_passed"]==6 and reports["protocol25"]["passed"]==25 and reports["protocol25"]["status"]=="PASS"and reports["f64_82"]["passed"]==82 and reports["f64_82"]["status"]=="PASS"and all(x["exit_code"]==0 for x in processes.values())
result=dict(status="PASS_SGD6_PROTOCOL25_AND_ORIGINAL_F64_82"if passed else"FAIL_PRESERVED",image=image,native_tests_executed=True,native_image=cold["products"]["cold1"]["directory"],client=str(client),processes=processes,reports=reports,inputs=inputs,all_input_bytes_and_nine_fields_unchanged=True,original52_other_failures_preserved=True,no_Torch_reference_rerun=True,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,reports=reports)),flush=True)
sys.exit(0 if passed else 2)
