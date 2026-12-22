#!/usr/bin/env python3
"""Run unchanged fixed grad-mode populations against the new merged image."""
import hashlib,importlib.util,json,os,stat,sys,time
from pathlib import Path
PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);b=x if isinstance(x,bytes) else encode(x)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"output write mismatch");return pin(b)
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link file required")
 return [str(getattr(s,k)) for k in PHYSICAL]
def watch(p,watched,expected=None):
 p=p.resolve(strict=True);s=physical(p);b=p.read_bytes();need(physical(p)==s,"changed during read")
 value={**pin(b),"physical":s}
 if expected is not None:need(pin(b)=={k:expected[k] for k in ("bytes","sha256")},"fixed input differs")
 need(str(p) not in watched or watched[str(p)]==value,"accepted file changed")
 watched[str(p)]=value;return b
def load_module(name,path,watched,pin_expected=None):
 raw=watch(path,watched,pin_expected);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def names(root):
 out=[]
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"output symlink")
  if p.is_dir():continue
  need(stat.S_ISREG(p.lstat().st_mode),"nonregular output")
  out.append(p.relative_to(root).as_posix())
 return out
def accept_tree(root,watched,trees):
 rows=names(root)
 for r in rows:watch(root/r,watched)
 trees[str(root)]=rows
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized execution")
 need(sys.version_info[:2]==(3,12),"frozen Python minor")
 request=Path(sys.argv[1]);root=request.parent;out=root/"gradmode-qualification-v1";out.mkdir(exist_ok=False)
 watched={};trees={};req=json.loads(watch(request,watched));watch(Path(__file__),watched)
 source=Path(req["source"])
 for name,p in req["source_pins"].items():watch(source/name,watched,p)
 for name,p in req["module_pins"].items():watch(Path(req["client"])/"heptatorch"/name,watched,p)
 for p in req["products"].values():watch(Path(p["path"]),watched,p)
 watch(Path(req["build_report"]["path"]),watched,req["build_report"])
 for p in req["profiles"].values():
  profile=json.loads(watch(Path(p["path"]),watched,p));watch(Path(profile["reference"]["path"]),watched,profile["reference"])
  need("reference" in profile,"no oracle recapture permitted")
 for p in (root/"original").iterdir():
  if p.is_file():watch(p,watched)
 sup=load_module("fixed_owned_supervisor",source/"process_supervisor.py",watched,{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"})
 reader=load_module("fixed_grad_mode_records",source/"records.py",watched)
 save(out/"inputs-before.json",watched)
 reports=[];start=time.monotonic()
 for suite in ("controls24","view32"):
  dst=out/suite;phase=out/"phases"/suite;phase.mkdir(parents=True)
  argv=[sys.executable,"-I","-S","-B",str(source/"run_variant.py"),"--sources",str(source),"--profile",req["profiles"][suite]["path"],"--output",str(dst)]
  save(phase/"request.json",{"argv":argv,"timeout_seconds":600,"automatic_retry":False,"actual_Torch_execution_requested":False})
  with (phase/"stdout.bin").open("xb") as stdout,(phase/"stderr.bin").open("xb") as stderr:
   terminal=sup.supervise(argv,stdout,stderr,600)
  terminal["stdout"]=pin((phase/"stdout.bin").read_bytes());terminal["stderr"]=pin((phase/"stderr.bin").read_bytes())
  save(phase/"terminal.json",terminal)
  accept_tree(phase,watched,trees)
  need(terminal["started"] and not terminal["timed_out"] and not terminal["interrupted"] and terminal["supervisor_reaped"] and terminal["all_owned_children_reaped"] and terminal["cleanup_complete"] and terminal["remaining"]==[],"unclean captured phase")
  need(terminal["exit_code"] in (0,1) and terminal["stderr"]["bytes"]==0,"unexpected controller failure")
  accept_tree(dst,watched,trees)
  files={suite+"/"+name:watch(dst/name,watched) for name in trees[str(dst)]}
  fixed=reader.population(files,suite)
  comp=json.loads(files[suite+"/comparison/report.json"])
  capture=json.loads(files[suite+"/candidate/results.json"])
  ref=json.loads(files[suite+"/reference/results.json"])
  need(terminal["exit_code"]==int(fixed["compatibility_status"]=="FAIL"),"exit/qualification mismatch")
  per_dtype={}
  for dtype in ("float32","float64"):
   ids=[r["id"] for r in ref["results"] if r["id"].startswith(dtype+"/")]
   if ids:
    bad={r["id"] for r in comp["differences"]}
    per_dtype[dtype]={"cases":len(ids),"matching_observations":sum(x not in bad for x in ids),"lifecycle_failures":[x for x in fixed["lifecycle_failures"] if x in ids]}
  summary={"suite":suite,**fixed,"by_dtype":per_dtype,"all_original_observation_fields_compared":True,"original_comparer_unchanged":True,"new_native_executed":True,"new_Torch_executed":False,"controller_exit_code":terminal["exit_code"],"phase_receipt":pin((phase/"terminal.json").read_bytes())}
  reports.append(summary);save(out/(suite+"-summary.json"),summary)
  print(json.dumps({"suite":suite,"status":fixed["compatibility_status"],"matching_observations":fixed["matching_observations"],"cases":fixed["cases"],"by_dtype":per_dtype},sort_keys=True),flush=True)
 for p,s in list(watched.items()):watch(Path(p),watched,s)
 for p,ns in trees.items():need(names(Path(p))==ns,"accepted output membership changed")
 save(out/"inputs-and-results-after.json",watched);save(out/"accepted-output-trees.json",trees)
 passed=all(r["compatibility_status"]=="PASS" for r in reports)
 report={"schema":"heptatorch.merged35.grad-mode.frozen-qualification.r39.v1","status":"PASS" if passed else "FAIL_COMPATIBILITY_PRESERVED","groups":reports,"distinct_cases":56,"original_matrix_and_reference_changed":False,"observer_comparer_modified":False,"frontend":req["module_pins"],"products":req["products"],"all_input_and_accepted_result_bytes_nine_fields_and_tree_membership_unchanged":True,"accepted_files":len(watched),"accepted_trees":len(trees),"old_counterexample_0016_identity_recovered":False,"actual_native_executed":True,"actual_Torch_executed":False,"all17_full_rewrite_gates":"HOLD","full_pytorch_rewrite_complete":False,"seconds":time.monotonic()-start}
 save(out/"report.json",report)
 print(json.dumps({"status":report["status"],"report":{"path":str(out/"report.json"),**pin((out/"report.json").read_bytes())},"distinct_cases":56},sort_keys=True),flush=True)
 return 0 if passed else 1
if __name__=="__main__":raise SystemExit(main())
