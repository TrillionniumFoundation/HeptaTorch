#!/usr/bin/env python3
"""Fresh bounded F64 Oracle capture between two complete unchanged P8 readbacks."""
import argparse,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORACLE=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8/environment/bin/python")
P8=Path("/tmp/HeptaTorch-common2778-P8-readback-source-v2/complete_readback.py")
P8_SHA="4895d17e2b1ecdb093ff63e36f4dc02f2232878480ca93cc0f012826d3f5193e"
P8_OLD='OUT=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1")'
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"whole ordinary file")
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"whole immutable input")
 return dict(bytes=b.st_size,sha256=h)
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write(chr(10))
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True);a=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated original assertions")
 group=a.output.absolute();group.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 lock=json.loads((HERE/"inputs-lock.json").read_bytes())
 paths={ROOT/p for p in lock["inherited_sources"]}|{HERE/p for p in ("cases.py","cases.json","reference.py","collect_reference.py","inputs-lock.json","reference_stage.py","reference_preflight.py")}
 paths|={P8,ROOT/"tools/ci/common2699_original_groups_v1/resource.py",ROOT/"tests/current_runtime_process.py"}
 before={str(p):identity(p) for p in sorted(paths)}
 for p,h in lock["inherited_sources"].items():need(before[str(ROOT/p)]["sha256"]==h,"all original fixed reference helpers")
 need(before[str(P8)]==dict(bytes=13180,sha256=P8_SHA),"complete original 12567-member P8 reader")
 need(before[str(ROOT/"tools/ci/common2699_original_groups_v1/resource.py")]==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"whole original resource supervisor")
 need(before[str(ROOT/"tests/current_runtime_process.py")]==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole exact-PID supervisor")
 save(group/"inputs-before.json",before)
 for p in paths:
  target=group/"producers"/("external-P8-complete-readback.py" if p==P8 else str(p.relative_to(ROOT)))
  target.parent.mkdir(parents=True,exist_ok=True);raw=p.read_bytes();need(identity(p)==before[str(p)],"source remained exact")
  with target.open("xb") as f:f.write(raw)
 raw=P8.read_bytes();source=raw.decode();need(source.count(P8_OLD)==1,"one literal original P8 output")
 derivatives={}
 for label in ("before","after"):
  out=group/("oracle-"+label);line="OUT=Path("+repr(str(out))+")"
  text=source.replace(P8_OLD,line);need(text.count(line)==1 and text.replace(line,P8_OLD).encode()==raw,"whole original P8 inverse, only create-only output differs")
  path=group/"producers"/("oracle-"+label+".py")
  with path.open("xb") as f:f.write(text.encode())
  derivatives[label]=dict(path=str(path),sha256=identity(path)["sha256"],original_sha256=P8_SHA,entire_original_source_inverse=True,sole_original_output_path_replacement=True)
 save(group/"whole-P8-derivations.json",derivatives)
 resource=module(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","f64_saved_reference_original_resource")
 limits=dict(schema="heptatorch.f64-binary-ad-reference-resource.v1",startup_disk_bytes=2<<30,disk_reserve_bytes=512<<20,startup_memory_bytes=2<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=64<<20,stop_before_group_bytes=60<<20,sample_interval_seconds=2)
 initial=resource.observation(group,group);save(group/"resource-start.json",dict(profile=limits,actual=initial));need(resource.violation(initial,limits,startup=True) is None,"complete original-sized startup reserves")
 plan=[
 ("oracle-before",[sys.executable,"-I","-S","-B",derivatives["before"]["path"]],300),
 ("actual-reference",[sys.executable,"-I","-S","-B",str(HERE/"collect_reference.py"),"--python",str(ORACLE),"--output",str(group/"reference"),"--timeout","600"],660),
 ("oracle-after",[sys.executable,"-I","-S","-B",derivatives["after"]["path"]],300)]
 save(group/"plan.json",[dict(name=n,argv=v,timeout=t) for n,v,t in plan])
 processes={};result=dict(schema="heptatorch.f64-binary-ad-reference-capture.v1",status="RUNNING",native_executed=False)
 try:
  for name,argv,deadline in plan:
   now=resource.observation(group,group);need(resource.violation(now,limits,startup=True) is None,"each fresh stage startup remains guarded")
   process=resource.execute(argv,group/"processes"/name,deadline,group,group,limits);processes[name]=process
   need(process.get("exit_code")==0 and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("resource_violation") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"entire actual exact-PID process result")
   need((group/"processes"/name/"runner.stderr").read_bytes()==b"","complete original strict empty stderr")
   now=resource.observation(group,group);need(resource.violation(now,limits) is None,"whole output and runtime reserves")
  checks=[json.loads((group/("oracle-"+label)/"report.json").read_bytes()) for label in ("before","after")]
  for check in checks:
   need(check["status"]=="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY" and check["complete_installed_members"]==12567 and check["original_wheel_members"]==13337 and check["all_inputs_unchanged"] and check["Torch_imports"]==0,"complete original actual Oracle physical readback")
  for key in ("loaded_members","whole_wheel","inputs","original_eleven_checks","original_installation_report","actual_dependency_metadata_effects"):
   need(checks[0][key]==checks[1][key],"every physical Oracle input unchanged across actual F64 work: "+key)
  actual=json.loads((group/"reference/report.json").read_bytes());capture=json.loads((group/"reference/process.json").read_bytes())
  need(actual["status"]=="PASS_ACTUAL_PINNED_TORCH_REFERENCE" and [actual[k] for k in ("cases","calls","success_calls","error_calls")]==[96,294,282,12],"whole fixed actual reference population")
  need(actual["loaded_members_before"]==actual["loaded_members_after"]==checks[0]["loaded_members"],"same actual Oracle members used, not a relocated identity")
  need(Path(capture["argv"][0])==ORACLE and Path(capture["argv"][0]).resolve()==Path(actual["interpreter"]),"actual selected fresh interpreter")
  after={str(p):identity(p) for p in sorted(paths)};save(group/"inputs-after.json",after);need(after==before,"complete all before/after producers")
  result.update(status="PASS_FRESH96_BINARY_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY",actual_reference=identity(group/"reference/report.json"),actual_cases=96,actual_events=294,actual_backwards=270,actual_errors=12,
   complete_installed_members=12567,complete_wheel_members=13337,complete_original_Oracle_inputs_unchanged=True,all_producers_unchanged=True,processes=processes,source_derivations=derivatives,native_qualification=False,final_resource=resource.observation(group,group))
 except BaseException:
  result.update(status="FAIL_FRESH_REFERENCE_RETAINED",traceback=traceback.format_exc(),processes=processes);raise
 finally:
  result["elapsed_seconds"]=time.monotonic()-started;save(group/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","actual_cases","actual_events","actual_backwards","actual_errors","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
