#!/usr/bin/env python3
"""Explicit diagnostic execution between complete unchanged original P8 readbacks."""
import argparse,hashlib,importlib.util,json,shutil,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
D=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
ORACLE=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8/environment/bin/python")
P8=Path("/tmp/HeptaTorch-common2778-P8-readback-source-v2/complete_readback.py")
P8_SHA="4895d17e2b1ecdb093ff63e36f4dc02f2232878480ca93cc0f012826d3f5193e"
P8_OLD='OUT=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1")'
RESOURCE=D/"tools/ci/common2699_original_groups_v1/resource.py"
PROCESS=D/"tests/current_runtime_process.py"
PROFILE=dict(schema="heptatorch.f64-nan-diagnostic.resource.v1",startup_disk_bytes=2<<30,disk_reserve_bytes=512<<20,startup_memory_bytes=2<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=64<<20,stop_before_group_bytes=60<<20,sample_interval_seconds=2)
def need(x,m):
 if not x:raise ValueError(m)
def identity(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular immutable input")
 with p.open("rb") as stream:h=hashlib.file_digest(stream,"sha256").hexdigest()
 b=p.lstat();need(tuple(getattr(a,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))==tuple(getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"unchanged complete input")
 return dict(bytes=a.st_size,sha256=h,device=a.st_dev,inode=a.st_ino,mode=stat.S_IMODE(a.st_mode),mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write(chr(10))
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"whole strict Python source execution")
 group=args.output.absolute();group.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 processes={};report=dict(status="RUNNING",native_executed=False,numerical_qualification_granted=False)
 try:
  lock=json.loads((HERE/"source-lock.json").read_bytes())
  paths={HERE/name for name in lock["files"]}|{HERE/"source-lock.json",P8,RESOURCE,PROCESS}
  before={str(p):identity(p) for p in sorted(paths)}
  for name,pin in lock["files"].items():need({k:before[str(HERE/name)][k] for k in ("bytes","sha256")}==pin,"whole pinned diagnostic producer "+name)
  for path,size,sha in ((P8,13180,P8_SHA),(RESOURCE,7709,"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),(PROCESS,9586,"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")):
   need({k:before[str(path)][k] for k in ("bytes","sha256")}==dict(bytes=size,sha256=sha),"entire unchanged original helper")
  original=(HERE/"original-P8-reader.py").read_bytes()
  need(P8.read_bytes()==original and hashlib.sha256(original).hexdigest()==P8_SHA,"real original P8 reader equals published full bytes")
  save(group/"inputs-before.json",before)
  for path in sorted(paths):
   name=path.name if path.is_relative_to(HERE) else "external-"+path.name
   dest=group/"producers"/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
   need(dest.read_bytes()==path.read_bytes() and stat.S_IMODE(dest.stat().st_mode)==stat.S_IMODE(path.stat().st_mode),"full original sources and modes captured")
  derivations={}
  for label in ("before","after"):
   text=original.decode();need(text.count(P8_OLD)==1,"unique original output path")
   new="OUT=Path("+repr(str(group/("oracle-"+label)))+")"
   derived=text.replace(P8_OLD,new);need(derived.count(new)==1 and derived.replace(new,P8_OLD).encode()==original,"whole original 13180B reader inverse; only new output")
   path=group/"producers"/("oracle-"+label+".py");path.write_text(derived)
   derivations[label]=dict(path=str(path),original_sha256=P8_SHA,derived=identity(path),entire_original_inverse=True,only_output_path_changed=True)
  save(group/"P8-derivations.json",derivations)
  resources=module(RESOURCE,"f64_nan_original_bounded_process_resource")
  initial=resources.observation(group,group);save(group/"resource-before.json",dict(profile=PROFILE,observation=initial))
  need(resources.violation(initial,PROFILE,startup=True) is None,"original-sized disk/memory/output startup")
  plan=[dict(name="oracle-before",argv=[sys.executable,"-I","-S","-B",derivations["before"]["path"]],timeout_seconds=300),
        dict(name="actual-raw-diagnostic",argv=[str(ORACLE),"-I","-B",str(HERE/"probe.py"),"--output",str(group/"diagnostic")],timeout_seconds=120),
        dict(name="oracle-after",argv=[sys.executable,"-I","-S","-B",derivations["after"]["path"]],timeout_seconds=300)]
  save(group/"plan.json",plan)
  for stage in plan:
   need(resources.violation(resources.observation(group,group),PROFILE,startup=True) is None,"same complete original-sized startup for every actual phase")
   directory=group/"processes"/stage["name"];save(group/"requests"/(stage["name"]+".json"),stage)
   print(json.dumps(dict(stage=stage["name"],state="started")),flush=True)
   receipt=resources.execute(stage["argv"],directory,stage["timeout_seconds"],group,group,PROFILE)
   processes[stage["name"]]=receipt
   save(directory/"process.json",receipt)
   need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and not any(receipt.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error")),"every actual original process/EOF/cleanup predicate")
   need((directory/"runner.stderr").read_bytes()==b"","strict complete empty stderr")
   resource=json.loads((directory/"resource-report.json").read_bytes())
   need(resource["profile"]==PROFILE and resource["actual_process_resource_violation"] is None and resource["final_resource_violation"] is None,"all original sampled resource predicates")
   need(resources.violation(resources.observation(group,group),PROFILE) is None,"complete runtime resource reserve")
   print(json.dumps(dict(stage=stage["name"],state="passed")),flush=True)
  checks=[json.loads((group/("oracle-"+label)/"report.json").read_bytes()) for label in ("before","after")]
  for value in checks:
   need(value["status"]=="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY" and value["complete_installed_members"]==12567 and value["original_wheel_members"]==13337 and value["all_inputs_unchanged"] is True and value["Torch_imports"]==0,"entire original eleven plus physical12567/full13337 reader")
  for name in ("loaded_members","whole_wheel","inputs","original_eleven_checks","original_installation_report","actual_dependency_metadata_effects"):
   need(checks[0][name]==checks[1][name],"every full original physical Oracle identity unchanged "+name)
  actual=json.loads((group/"diagnostic/report.json").read_bytes())
  need(actual["status"]=="PASS_COMPLETE_RAW_TORCH_DIAGNOSTIC_CAPTURE" and (actual["rows"],actual["primitive_calls"],actual["actual_backward_calls"])==(287,672,63),"entire fixed primitive/gradient diagnostic population")
  need(actual["loaded_members_before"]==actual["loaded_members_after"]==checks[0]["loaded_members"],"same actual physical Oracle used by real diagnostic")
  after={str(p):identity(p) for p in sorted(paths)};save(group/"inputs-after.json",after);need(after==before,"all complete producers unchanged")
  report.update(status="PASS_DIAGNOSTIC_CAPTURE_WITH_COMPLETE_ORIGINAL_P8_BEFORE_AFTER",diagnostic=identity(group/"diagnostic/report.json"),observations=identity(group/"diagnostic/observations.jsonl"),complete_Oracle_installed_members=12567,complete_Oracle_wheel_members=13337,actual_backward_calls=63,primitive_calls=672,raw_rows=287,all_original_Oracle_identities_unchanged=True,all_producers_unchanged=True,whole_original_reader_inverse=derivations,source_inputs=before,actual_Torch_executed=True,old_expected_values_modified=False)
 except BaseException:
  report.update(status="FAIL_DIAGNOSTIC_ATTEMPT_RETAINED",traceback=traceback.format_exc())
  raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,processes=processes);save(group/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","raw_rows","primitive_calls","actual_backward_calls","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
