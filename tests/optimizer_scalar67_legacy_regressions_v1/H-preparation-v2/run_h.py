#!/usr/bin/env python3
"""Fresh H physical execution of unchanged published legacy consumers; no old job is resumed."""
from pathlib import Path
import hashlib,importlib.util,json,shutil,sys,traceback
R=Path("/tmp/HeptaTorch-scalar67-legacy-H-v2")
REPO=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/repository")
SHARED=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared")
SOURCE_COMMIT="8fff6c7466e17771966cc6a1e71027f759919959"
INTEGRATED_COMMIT="3c7a5d765bc6ae572996274c42a71faf6ba62a18"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12)
 origin=REPO/"tests/optimizer_scalar67_legacy_regressions_v1/prepared-v1/package"
 package=R/"package";package.mkdir(exist_ok=False)
 lockraw=(origin/"source-lock.json").read_bytes()
 assert pin(lockraw)==dict(bytes=21561,sha256="83194315269801bed2401451d4f475c19025d53ffaec8f8dd784f873525c8d9b")
 rows=json.loads(lockraw)["files"]+[dict(path="source-lock.json",**pin(lockraw))]
 assert len(rows)==132 and len({r["path"]for r in rows})==132
 assert {str(p.relative_to(origin))for p in origin.rglob("*")if p.is_file()}=={r["path"]for r in rows}
 materialized=[]
 for row in rows:
  relative=Path(row["path"]);assert not relative.is_absolute()and ".."not in relative.parts
  source=origin/relative;assert source.is_file()and not source.is_symlink()and source.stat().st_nlink==1
  raw=source.read_bytes();assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
  destination=package/relative;destination.parent.mkdir(parents=True,exist_ok=True)
  with destination.open("xb")as f:f.write(raw)
  destination.chmod(0o644)
  assert destination.read_bytes()==raw and destination.stat().st_mode&0o7777==0o644 and destination.stat().st_nlink==1
  materialized.append(dict(path=row["path"],**pin(raw),source_mode=source.stat().st_mode&0o7777,restored_mode=0o644))
 save(R/"source-materialization.json",dict(status="PASS_ALL132_PUBLISHED_FILES_RESTORED_WITH_ORIGINAL0644_MODE",files=materialized,shared_repository_modified=False,original_0644_predicate_unchanged=True))
 config=json.loads((package/"candidate.json").read_bytes())
 root=SHARED/"step67";basis=SHARED/"build-basis";parent=SHARED/"parent3811/source-v2/aggregate.hepta"
 for path,want in [(root/"source-v3/aggregate.hepta",config["source"]),(root/"native-v2/build/native-first/heptatorch",config["native"]),(parent,config["parent"]),(package/"basis-process.py",config["supervisor"])]:
  assert path.is_file()and not path.is_symlink()and pin(path.read_bytes())==want
 spec=importlib.util.spec_from_file_location("scalar67legacy_H_original_supervisor",package/"basis-process.py");P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 phases=[]
 def phase(name,args):
  folder=R/(name+"-control");folder.mkdir(exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  save(folder/"request-intent.json",dict(argv=argv,cwd=str(R),timeout_seconds=1200,source_commit=SOURCE_COMMIT,integrated_commit=INTEGRATED_COMMIT))
  t=P.execute(argv,folder,1200,cwd=R);save(folder/"terminal.json",t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get("exit_code"),seconds=t.get("elapsed_seconds"))),flush=True)
  assert t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
  assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 try:
  restoration=REPO/"tests/optimizer_joint3815_regressions_v1/actual-v1/restore.py"
  assert pin(restoration.read_bytes())==dict(bytes=3360,sha256="5b64f7e1f4915dd4b6f4b391b664e6bebd52ae2b0b3b51a0f5c29c15a97194b5")
  phase("restore-frozen-reference-copies",[restoration,"--output",R/"reference3815","--report",R/"reference-restoration.json"])
  refs=R/"reference3815/frozen-references"
  for n,path in[("public48",refs/"public48.json"),("wide8",refs/"wide8.json"),("beta27",refs/"beta27.json")]:assert pin(path.read_bytes())==config["references"][n]
  shared=["--root",root,"--build-basis",basis,"--parent",parent]
  phase("source-admission",[package/"check_source.py",*shared,"--output",R/"source-admission-report.json"])
  phase("eight-old-matrix-stages",[package/"run_all.py",*shared,"--reference48",refs/"public48.json","--reference8",refs/"wide8.json","--reference-beta27",refs/"beta27.json","--output",R/"actual-v1"])
  actual=json.loads((R/"actual-v1/report.json").read_bytes());assert actual["status"]=="PASS_ALL_COMPLETE_FROZEN_MATRICES"
  report=dict(status="PASS_FRESH_H_PHYSICAL_SOURCE_ADMISSION_AND_ALL_OLD_MATRICES",source_commit=SOURCE_COMMIT,integrated_commit=INTEGRATED_COMMIT,source=config["source"],native=config["native"],phases=phases,complete_matrices_report=pin((R/"actual-v1/report.json").read_bytes()),complete_source_admission_report=pin((R/"source-admission-report.json").read_bytes()),reference_restoration=pin((R/"reference-restoration.json").read_bytes()),components=actual["components"],old_primary_job_resumed=False,existing_image_recompiled=False,Torch_resampled=False,original14_qualification_inherited=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
  save(R/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k not in("phases","components")},sort_keys=True),flush=True)
 except BaseException:
  save(R/"failure.json",dict(status="FAIL_FRESH_H_EXECUTION",error=traceback.format_exc(),phases=phases,old_primary_job_resumed=False));raise
if __name__=="__main__":main()
