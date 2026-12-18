import gzip,hashlib,json,os,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary file");b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable whole file");return b,stat.S_IMODE(a.st_mode)
def put(p,b):
 with p.open("xb") as f:f.write(b)
 need(read(p)[0]==b,"whole output readback")
def dump(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();put(p,b);return pin(b)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data reader")
R=Path("/data/heptatorch-ng6-singlemul3400-h-cold-r157-v1");O=Path("/data/heptatorch-ng6-singlemul3400-cold-metadata-r157-v1")
source=dict(bytes=11161855,sha256="3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75");native=dict(bytes=12562432,sha256="58d343ff754922e686f373787328235d9e330bfcbc4e6fb6e3c4630cbda5d2b8")
names=["cold-config-inverse.json","cold/config.json","paired/inputs.json","paired/native-first-products.json","paired/native-first/build.json","paired/native-second-products.json","paired/native-second/build.json","paired/partition/manifest.json","paired/partition/partition.json","paired/processes/native-first/request.json","paired/processes/native-first/runner.stderr","paired/processes/native-first/runner.stdout","paired/processes/native-first/terminal.json","paired/processes/native-second/request.json","paired/processes/native-second/runner.stderr","paired/processes/native-second/runner.stdout","paired/processes/native-second/terminal.json","paired/processes/partition/request.json","paired/processes/partition/runner.stderr","paired/processes/partition/runner.stdout","paired/processes/partition/terminal.json","paired/report.json","processes/paired-cold/receipt.json","processes/paired-cold/request.json","processes/paired-cold/runner.stderr","processes/paired-cold/runner.stdout","processes/source/receipt.json","processes/source/request.json","processes/source/runner.stderr","processes/source/runner.stdout","report.json","source-config-inverse.json","source-out/function-provenance.json","source-out/source-admission.json","source-out/whole-function-inverses.json","source/config.json","upload-binding.json"]
files={}
for n in names:
 b,m=read(R/n);files[n]=dict(text=b.decode(),pin=pin(b),mode=m)
outer=json.loads(files["report.json"]["text"]);paired=json.loads(files["paired/report.json"]["text"])
need(outer["status"]=="PASS_IDENTICAL_SINGLEMUL3400_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS" and outer["source"]==source and outer["native"]==native,"complete actual remote outer")
need(paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and paired["source"]==source and paired["native"]==native and paired["partition_units"]==30 and paired["product_count"]==97,"complete actual paired build")
need(outer["paired_report"]==files["paired/report.json"]["pin"] and outer["source_report"]==files["source-out/source-admission.json"]["pin"],"whole nested reports")
need(all(paired[k] for k in ("complete_products_identical","complete_products_and_reports_reread_after_both_builds","all_inputs_unchanged","whole_original_native_block_inverse","all_original_semantic_predicates_preserved")),"original full predicates")
need(not any(outer[k] for k in ("native_application_executed","Torch_executed","default_runtime_promoted","previous_numerical_qualification_transferred")),"original scope")
expected=json.loads(read(R/"expected-local-products.json")[0]);need(len(expected)==97,"all actual local products")
for label in ("native-first","native-second"):
 root=R/"paired"/label;inv=json.loads(files["paired/"+label+"-products.json"]["text"]);need(inv==expected,"exact cross-host census")
 need({str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and p.name!="build.json"}==set(expected),"complete product paths")
 for n,w in expected.items():
  b,m=read(root/n);need(dict(**pin(b),mode=m)==w,"complete actual product "+label+"/"+n)
  if label=="native-second":need(b==read(R/"paired/native-first"/n)[0],"whole two-build byte equality")
 need(files["paired/"+label+"/build.json"]["pin"]==paired["builds"][label]["build"],"entire build report")
inputs={}
for report in (outer,paired):
 for p,w in report["inputs"].items():
  b,m=read(p);need(pin(b)==w,"full original input");need(p not in inputs or inputs[p]["pin"]==w,"consistent input census");inputs[p]=dict(pin=w,mode=m)
for phase,t in outer["processes"].items():
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and not any(t.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups","execution_error","resource_violation")),"complete original child")
 for channel in ("stdout","stderr"):
  row=files["processes/"+phase+"/runner."+channel];need(row["pin"]==dict(bytes=t[channel+"_bytes"],sha256=t[channel+"_sha256"]),"entire original stream")
for n,row in files.items():
 b,m=read(R/n);need(pin(b)==row["pin"] and b.decode()==row["text"] and m==row["mode"],"metadata reread")
for p,w in inputs.items():
 b,m=read(p);need(pin(b)==w["pin"] and m==w["mode"],"input reread")
os.umask(0o022);O.mkdir(parents=True,exist_ok=False)
meta=dict(schema="heptatorch.singlemul3400.complete-remote-cold-metadata.r157.v1",root=str(R),all97_actual_products_and_modes_reread=True,files=files)
raw=(json.dumps(meta,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();g=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(g)==raw,"complete transport inverse")
put(O/"metadata.json",raw);put(O/"metadata.json.gz",g)
report=dict(schema="heptatorch.singlemul3400.cold-data-transport.r157.v1",status="PASS_WHOLE37_METADATA_ALL194_PRODUCTS_AND_ALL_INPUTS",source=source,native=native,metadata_files=len(files),metadata=pin(raw),gzip=pin(g),units=30,products_per_build=97,physical_products_reread=194,inputs=inputs,all_inputs_reread=True,metadata_rows={n:dict(pin=v["pin"],mode=v["mode"]) for n,v in files.items()},native_executed=False,Torch_executed=False,compiler_executed=False,linker_executed=False,numerical_qualification_transferred=False)
rp=dump(O/"report.json",report);print(json.dumps(dict(status=report["status"],metadata=pin(raw),gzip=pin(g),report=rp)),flush=True)
