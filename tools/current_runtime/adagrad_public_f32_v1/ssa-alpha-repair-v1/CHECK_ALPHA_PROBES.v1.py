#!/usr/bin/env python3
"""Exact block-local alpha proof plus two new bounded compiler probes."""
import hashlib,json,os,re,resource,signal,stat,subprocess,time,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
HERE=Path(__file__).resolve().parent
PACKAGE=B/"precision/adagrad-public-f32-v1/source-candidate-v1/package"
SOURCE=PACKAGE/"source82/tools/current_runtime/source/units/scan3920v1_26.hepta"
BUILDER=PACKAGE/"source82/tools/current_runtime/build.py"
INSPECTOR=PACKAGE/"tools/stack_budget/inspect_stack.py"
COMPILER=B/"source/adagrad9fa8-native65-machine64-v1/native9fa8aa77-adagrad-local-v1/cold/toolchain/stack-module-compiler"
OUT=HERE/"alpha-probes-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"ordinary input");return[s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
inputs={}
def read(p,expected=None):
 s=phys(p);b=p.read_bytes();need(phys(p)==s,"stable source")
 if expected:need((len(b),pin(b)["sha256"])==expected,"exact fixed "+str(p))
 inputs[str(p)]=(s,b);return b
def put(name,b):
 with(OUT/name).open("xb")as f:need(f.write(b)==len(b),"complete new output")
 need((OUT/name).read_bytes()==b,"whole output readback")
def module(name,p,raw):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def child_limits():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(30,30))
def declarations(body):
 names=[]
 for line in body.decode().splitlines()[1:]:
  if line.startswith("block "):names.extend(re.findall(r"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_0-9]+",line))
  elif " = "in line:names.extend(re.findall(r"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_0-9]+",line.split(" = ")[0]))
 return names
def main():
 start=time.monotonic();OUT.mkdir(exist_ok=False)
 relation=read(HERE/"COMPLETE_ALPHA_RELATION.json",(22167,"5b4f0829b11abbb0e57b83edb6ff3976870b84282318e81721d40a897fa7fb92"))
 r=json.loads(relation);old=r["before"]["text"].encode();new=r["after"]["text"].encode()
 need(pin(old)=={k:r["before"][k]for k in("bytes","sha256","git_blob_sha")}and pin(new)=={k:r["after"][k]for k in("bytes","sha256","git_blob_sha")},"complete body pins")
 ob,nb=(r[k].encode()for k in("complete_before_block","complete_after_block"))
 need(old.count(ob)==1 and new==old.replace(ob,nb,1)and new.replace(nb,ob,1)==old,"complete forward inverse")
 need(re.sub(rb"\bcs\b",b"complete_s",re.sub(rb"\bck\b",b"complete_key",ob))==nb,"exact two local names only")
 need(old.splitlines()[0]==new.splitlines()[0],"public function header unchanged")
 old_names,new_names=declarations(old),declarations(new)
 duplicated=sorted({x for x in old_names if old_names.count(x)>1})
 need(duplicated==["ck","cs"]and len(new_names)==len(set(new_names)),"two exact duplicate definitions and repaired global SSA uniqueness")
 source=read(SOURCE,(499523,"d719feaa54c3cd50e01918d2b1d96c0b09686e27badcc47265ee742419b5ea4b"))
 builder_raw=read(BUILDER,(18797,"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"))
 inspector_raw=read(INSPECTOR,(4962,"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"))
 tool=read(COMPILER,(716800,"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"))
 probe=read(HERE/"function-diagnostic-v1/case-02.hepta",(11206,"7597f52db9e1c059141ac151013cfcc1d7f79d4a8cc948cbd163d01466d60da3"))
 prior=json.loads(read(HERE/"function-diagnostic-v1/case-02.TERMINAL.json"))
 need(prior["exit_code"]==2 and prior["stdout"]["bytes"]==prior["stderr"]["bytes"]==0 and prior["stdout_EOF"]and prior["stderr_EOF"],"preserved exact isolated actual refusal")
 need(source.count(old)==probe.count(old)==1,"whole original body in full and isolated sources")
 builder=module("original_parser",BUILDER,builder_raw);inspector=module("original_inspector",INSPECTOR,inspector_raw)
 planned=[]
 for name,before in(("isolated",probe),("whole-unit26",source)):
  after=before.replace(old,new,1);need(after.replace(new,old,1)==before,"whole unit inverse")
  bp,ap=builder.parse_source(before,unit=True),builder.parse_source(after,unit=True)
  need(set(bp["definitions"])==set(ap["definitions"]),"same exact body names")
  for fn,body in bp["definitions"].items():need(ap["definitions"][fn]==(new if fn==r["function"]else body),"all other complete bodies unchanged")
  put(name+".hepta",after);planned.append(dict(name=name,before=pin(before),after=pin(after),body=after))
 put("PREDECLARED_PROBES.json",enc(dict(schema="heptatorch.adagrad.alpha.new-probes.v1",compiler=pin(tool),source_relation=pin(relation),cases=[{k:v for k,v in x.items()if k!="body"}for x in planned],per_tool=dict(CPU=30,wall=10,AS=4294967296),old_failed_identities_reexecuted=False,native_application_executed=False)))
 records=[]
 for case in planned:
  begin=time.monotonic();record=dict(name=case["name"],input=case["after"],retries=0)
  try:
   p=subprocess.run([str(COMPILER)],input=case["body"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=OUT,env={"PATH":""},timeout=10,preexec_fn=child_limits)
   stdout,stderr=p.stdout,p.stderr;record.update(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,reaped=True,timeout=False)
  except subprocess.TimeoutExpired as e:
   stdout,stderr=e.stdout or b"",e.stderr or b"";record.update(exit_code=None,stdout_EOF=False,stderr_EOF=False,reaped=False,timeout=True)
  put(case["name"]+".stdout",stdout);put(case["name"]+".stderr",stderr)
  record.update(stdout=pin(stdout),stderr=pin(stderr),elapsed_seconds=time.monotonic()-begin)
  put(case["name"]+".TERMINAL.json",enc(record))
  if record["exit_code"]==0:
   machine=inspector.inspect(case["body"],stdout);put(case["name"]+".MACHINE.json",enc(machine));record["independent_original_inspector"]=pin(enc(machine))
  records.append(record)
 for path,(s,b)in inputs.items():
  p=Path(path);need(phys(p)==s and p.read_bytes()==b and phys(p)==s,"all original fixed inputs fully reread")
 good=all(x["exit_code"]==0 and x["stderr"]["bytes"]==0 and x.get("independent_original_inspector")for x in records)
 report=dict(schema="heptatorch.adagrad.state-bind.alpha-new-native-probes.v1",status="PASS_TWO_ALPHA_PROBES_AND_ORIGINAL_INSPECTOR"if good else"FAIL_ALPHA_PROBES",records=records,source_relation=pin(relation),original_duplicates=duplicated,all_original_operations_and_edges_preserved_under_block_local_renaming=True,all_other_source_bytes_unchanged=True,inputs=[dict(path=p,physical=s,content=pin(b))for p,(s,b)in inputs.items()],old_actual_failure_preserved=True,whole64_compilation=False,linking=False,whole_machine_qualification=False,native_application_executed=False,aggregate_cgroup_qualification=False,elapsed_seconds=time.monotonic()-start)
 put("REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","elapsed_seconds","records")}),flush=True)
 return 0 if good else 1
if __name__=="__main__":raise SystemExit(main())
