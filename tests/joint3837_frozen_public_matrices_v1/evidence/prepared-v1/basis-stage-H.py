import hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
R=Path("/tmp/HeptaTorch-joint3836-retain800-five-matrices-H-v1");R.mkdir(exist_ok=False)
payload=json.load(sys.stdin)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
package=R/"source";package.mkdir()
try:
 assert len(payload["files"])==9
 seen=set()
 for row in payload["files"]:
  name=Path(row["name"]);assert not name.is_absolute()and ".."not in name.parts and str(name)not in seen
  seen.add(str(name));raw=row["content"].encode();assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
  p=package/name
  with p.open("xb")as f:f.write(raw)
  p.chmod(0o644);assert p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==0o644
  if p.suffix==".py":compile(raw,str(p),"exec")
 for script,basis,inverse in(("run_all.py","basis-run-all.py","run-all-inverse.json"),("boundary_pure.py","basis-boundary-pure.py","boundary-reader-inverse.json")):
  v=json.loads((package/inverse).read_bytes());text=(package/script).read_text()
  assert pin(text.encode())==v["after"]
  for edit in reversed(v["edits"]):
   assert text.count(edit["after"])==edit["count"];text=text.replace(edit["after"],edit["before"])
  assert text.encode()==(package/basis).read_bytes()and pin(text.encode())==v["before"]
 inputs=Path("/tmp/HeptaTorch-joint3836-retain800-five-matrices-inputs-v1")
 legacy=inputs/"legacy";f32=inputs/"f32";refs=inputs/"references"
 basis=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/build-basis")
 oldroot=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/step67")
 parent=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/parent3811/source-v2/aggregate.hepta")
 source_root=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source")
 source_package=Path("/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/package")
 build_root=Path("/tmp/HeptaTorch-joint3836-retain800-native-H-v1/native/build")
 admission=Path("/tmp/HeptaTorch-joint3836-retain800-readonly-admission-H-v2/package/admission.py")
 config=json.loads((package/"candidate.json").read_bytes())
 assert pin(admission.read_bytes())==config["admission"]
 supervisor=legacy/"basis-process.py";assert pin(supervisor.read_bytes())==config["supervisor"]
 spec=importlib.util.spec_from_file_location("root_joint3836_original_supervisor",supervisor);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 argv=[sys.executable,"-I","-S","-B",str(package/"run_all.py"),
 "--legacy-package",str(legacy),"--f32-package",str(f32),
 "--legacy-root",str(oldroot),"--legacy-basis",str(basis),"--parent",str(parent),
 "--admission",str(admission),"--source-package",str(source_package),"--source-root",str(source_root),
 "--build-root",str(build_root),"--basis",str(basis),
 "--reference48",str(refs/"public48.json"),"--reference8",str(refs/"wide8.json"),
 "--reference-beta27",str(refs/"beta27.json"),"--reference-f32",str(refs/"f32step16.json"),
 "--output",str(R/"actual")]
 control=R/"run-control";control.mkdir()
 save(control/"request-intent.json",dict(argv=argv,cwd=str(R),timeout_seconds=15000,original_phase_timeout_seconds=1200))
 t=P.execute(argv,control,15000,cwd=R,mirror_stderr=False);save(control/"terminal.json",t)
 assert t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
 assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 raw=(R/"actual/report.json").read_bytes();report=json.loads(raw)
 assert report["status"]=="PASS_ALL_FIVE_COMPLETE_FROZEN_PUBLIC_MATRICES"and len(report["components"])==5 and len(report["phases"])==11
 assert report["source"]==config["source"]and report["native"]==config["native"]
 save(R/"report.json",dict(status="PASS_ALL_FIVE_ACTUAL_NATIVE_AND_PURE_MATRICES",complete_report=pin(raw),source=config["source"],native=config["native"],components=report["components"],process=t,original35_qualified=False,full_PyTorch_rewrite_complete=False))
 print(json.dumps(dict(status="PASS_ALL_FIVE_ACTUAL_NATIVE_AND_PURE_MATRICES",source=config["source"],native=config["native"],complete_report=pin(raw),components=5,phases=11)),flush=True)
except BaseException:
 save(R/"failure.json",dict(status="FAIL_ALL_FIVE_ACTUAL_MATRICES",error=traceback.format_exc()));raise
