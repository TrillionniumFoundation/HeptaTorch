import hashlib,importlib.util,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);inputs={}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 inputs[str(p)]=dict(**pin(b),physical=ph);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));put(O/"CONTROLLER_DERIVATION.json",enc(q["derivation"]))
cr=json.loads(read(q["cold"]["path"],q["cold"]));assert cr["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD";product=cr["products"]["cold1"];binary=Path(product["directory"])/"heptatorch";image=product["whole_products"]["heptatorch"];read(binary,image)
cp=json.loads(read(q["package"]["path"],q["package"]));client=Path(cp["client"]);members=sorted(p for p in client.rglob("*")if p.is_file());assert len(members)==14
for p in members:read(p)
rf=json.loads(read(q["reference"]["path"],q["reference"]));assert rf["status"]=="PASS_ACTUAL_TORCH_LOW_RANK_SELF_MUL48";reference=json.loads(read(rf["reference"]["path"],rf["reference"]));worker=Path(rf["worker"]["path"]);plan=Path(rf["plan"]["path"]);read(worker,rf["worker"]);read(plan,rf["plan"])
read(q["observer"],dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"))
physical_decoder=Path(q["physical_decoder"]);read(physical_decoder,dict(bytes=14175,sha256="663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"));read(physical_decoder.with_name("owner_client.py"),dict(bytes=9780,sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"))
original=Path(cp["repository"])/"tests/python_sgd_f64_v1/run.py";read(original,dict(bytes=15300,sha256="b6bd90d548492d7dc26b2b06073d3cd5050f52847e0d7d12ce485843cfe69a35"))
sp=importlib.util.spec_from_file_location("frozen_wire_replay",original);wire=importlib.util.module_from_spec(sp);sp.loader.exec_module(wire)
argv=[q["python"],"-I","-S","-B",str(worker),"--backend","native","--client",str(client),"--binary",str(binary),"--expected-image-sha256",image["sha256"],"--observer",q["observer"],"--physical-decoder",str(physical_decoder),"--plan",str(plan),"--output",str(O/"actual")]
put(O/"invocation.json",enc(dict(argv=argv,timeout=900)));started=time.monotonic()
with(O/"stdout").open("xb")as so,(O/"stderr").open("xb")as se:
 proc=subprocess.run(argv,stdout=so,stderr=se,timeout=900);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
process=dict(exit_code=proc.returncode,seconds=time.monotonic()-started,stdout=pin((O/"stdout").read_bytes()),stderr=pin((O/"stderr").read_bytes()));put(O/"process.json",enc(process))
raw=read(O/"actual/report.json");actual=json.loads(raw);assert actual["source"]==reference["source"]and actual["plan"]==reference["plan"]and actual["total"]==reference["total"]==48
def diff(a,b,p="$"):
 if type(a)!=type(b):return[dict(path=p,expected=a,actual=b)]
 if isinstance(a,dict):
  if set(a)!=set(b):return[dict(path=p,expected_keys=sorted(a),actual_keys=sorted(b))]
  return[d for k in a for d in diff(a[k],b[k],p+"."+k)]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=p,expected_length=len(a),actual_length=len(b))]
  return[d for i,(x,y)in enumerate(zip(a,b))for d in diff(x,y,p+"["+str(i)+"]")]
 return[]if a==b else[dict(path=p,expected=a,actual=b)]
comparisons=[];frames=0
for expected,observed in zip(reference["cases"],actual["cases"]):
 assert expected["id"]==observed["id"]and expected["status"]=="PASS"
 delta=diff(expected["observation"],observed.get("observation",observed.get("partial_observation")))
 D=O/"actual"/observed["id"];trace_error=None
 try:count=wire.check_trace(D/"wire",image)
 except BaseException:count=0;trace_error=traceback.format_exc()
 frames+=count
 comparisons.append(dict(id=expected["id"],status="PASS"if observed["status"]=="PASS"and not delta and trace_error is None else"FAIL",native_status=observed["status"],differences=delta,frames=count,trace_error=trace_error,native_error=observed.get("error"),actual_full_record_pin=pin((D/"report.json").read_bytes())))
for p,row in inputs.items():assert row["physical"]=={k:str(getattr(Path(p).lstat(),k))for k in F}and pin(Path(p).read_bytes())=={k:row[k]for k in("bytes","sha256")}
assert members==sorted(p for p in client.rglob("*")if p.is_file())
passed=sum(x["status"]=="PASS"for x in comparisons);report=dict(status="PASS_ACTUAL_TORCH_AND_NATIVE_LOW_RANK_SELF_MUL48"if passed==48 and proc.returncode==0 else"FAIL_PRESERVED",passed=passed,total=48,frames=frames,comparisons=comparisons,image=image,client=str(client),native_report=dict(path=str(O/"actual/report.json"),**pin(raw)),reference=rf["reference"],process=process,inputs=inputs,all_bytes_and_nine_fields_unchanged=True,source_identical_for_both_backends=True,all_original82_expectations_unchanged=True,all_native_frames_journal_integrity_verified=all(x["trace_error"]is None for x in comparisons),fresh_native_replay=False,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,passed=passed,total=48,frames=frames,failed=[x["id"]for x in comparisons if x["status"]!="PASS"])),flush=True);sys.exit(0 if report["status"].startswith("PASS")else 2)
