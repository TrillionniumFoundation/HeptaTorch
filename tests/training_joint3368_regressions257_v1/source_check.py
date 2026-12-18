#!/usr/bin/env python3
"""Check exact original257 sources and original physical fixtures/reference without native execution."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SHARED=ROOT/"tests/training_joint3368_shared_v1"
FIXTURES=Path("/data/heptatorch-root-unified257-inputs-r126-v1/fixtures")
REFERENCE=Path("/data/heptatorch-root-fixed257-profile-r123-v1/actual")
CONTROLLER=Path("/data/heptatorch-root-unified257-inputs-r126-v1/controller/run.py")
PAIRED=Path("/tmp/HeptaTorch-training-joint3368-paired-H-v1/build")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole source "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable entire source "+str(p))
 return raw
def load(path,name):
 raw=read(path);spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(value);need(read(path)==raw,"whole imported source unchanged")
 return value
def original_module():return load(HERE/"basis-run.py","training3368_complete_original257_runner")
def admission_module():return load(SHARED/"admission.py","training3368_complete_original_cold_admission")
def validate_successor_inverses():
 proof=json.loads(read(HERE/"successor-inverses.json"))
 for key,basis,current in (("controller","basis-controller3271.py","run.py"),("source_check","basis-source-check3271.py","source_check.py")):
  before,after=read(HERE/basis),read(HERE/current);row=proof[key]
  need(pin(before)==row["original"] and pin(after)==row["derived"],"both whole qualified3271 consumer source identities")
  recovered=after
  for e in reversed(row["edits"]):
   a,b=e["before"].encode(),e["after"].encode()
   need(recovered.count(b)==e["count"],"whole qualified3271 consumer inverse edit count")
   recovered=recovered.replace(b,a)
  need(recovered==before,"entire qualified3271 consumer source recovered")
 return True
def source_inputs():
 validate_successor_inverses()
 raw=read(HERE/"inputs-lock.json");lock=json.loads(raw)
 need(lock["schema"]=="heptatorch.training3368.original257.complete-consumer-sources.v1","fixed original257 source lock")
 ledger={str(HERE/"inputs-lock.json"):pin(raw)}
 for group,root in (("own_files",HERE),("shared_files",SHARED)):
  for name,want in lock[group].items():
   rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"contained source")
   path=root/rel;data=read(path);need(pin(data)==want,"every whole frozen source "+str(path));ledger[str(path)]=pin(data)
 original=read(HERE/"basis-controller.py");derived=read(HERE/"run.py");d=json.loads(read(HERE/"controller-inverse.json"))
 need(pin(original)==d["basis"] and pin(derived)==d["derived"],"complete original and derived controller")
 recovered=derived
 for edit in reversed(d["edits"]):
  before,after=edit["before"].encode(),edit["after"].encode()
  need(recovered.count(after)==edit["count"],"whole controller inverse edit count")
  recovered=recovered.replace(after,before)
 need(recovered==original,"whole original21600-second controller inverse")
 request=json.loads(read(HERE/"basis-request.json"))
 need(request["args"][-1].encode()==original and json.loads(request["stdin"])["controller_code"].encode()==original,"actual executed original controller; not an escaped guess")
 for key,value in (("host","desktop"),("cwd","/data"),("timeout_seconds",23000),("memory_max_bytes",3221225472),("cpu_quota_percent",200),("nice",10)):
  need(request[key]==value,"unchanged original actual external resource "+key)
 lock_fixture=json.loads(read(HERE/"fixture-lock.json"))
 need({k:v["cases"] for k,v in lock_fixture["groups"].items()}=={"numeric92":92,"boundaries153":153,"nonfinite12":12},"all257 original cases")
 need(pin(read(HERE/"basis-run.py"))==lock["original_generic_runner"],"entire unmodified generic runner")
 need(lock_fixture["suite_pin"]==lock["reference_suite"] and lock_fixture["reference_profile"]=="avx2_ha","same complete original reference")
 preservation=json.loads(read(HERE/"observer-preservation.json"))
 need(preservation["source_changes"]==[] and preservation["comparison_changes"]==[],"no original numerical observer modifications")
 shared_lock=json.loads(read(SHARED/"observer-source-lock.json"))
 for name,want in shared_lock["files"].items():need(pin(read(SHARED/name))==want,"entire shared original admission source "+name)
 admission_module().validate_inverse()
 for name,want in ledger.items():need(pin(read(name))==want,"whole consumer source inputs unchanged")
 need("torch" not in sys.modules,"source admission does not execute Torch")
 return ledger
def validate_configuration(cfg):
 required={"root","fixture_root","controller","reference_root","paired","profile_path","profile_sha256","runner","lock","controller_code"}
 need(set(cfg)==required,"exact explicit new configuration without predicted native identity")
 need(Path(cfg["fixture_root"])==FIXTURES and Path(cfg["reference_root"])==REFERENCE and Path(cfg["controller"])==CONTROLLER,"original actual fixture/reference/controller paths")
 need(Path(cfg["paired"])==PAIRED,"actual3368 paired-build root")
 need(cfg["runner"]==pin(read(HERE/"basis-run.py")) and cfg["lock"]==pin(read(HERE/"fixture-lock.json")),"complete original controller and fixture lock")
 need(read(CONTROLLER)==read(HERE/"basis-run.py") and read(CONTROLLER.parent/"fixture-lock.json")==read(HERE/"fixture-lock.json"),"entire original physical controller remains unchanged")
 need(Path(cfg["root"]).is_absolute() and Path(cfg["root"]).parent==Path("/tmp") and Path(cfg["root"]).name.startswith("HeptaTorch-training-joint3368-original257-"),"fresh task-specific native output")
 need(Path(cfg["profile_path"]).is_absolute() and isinstance(cfg["profile_sha256"],str) and len(cfg["profile_sha256"])==64 and all(c in "0123456789abcdef" for c in cfg["profile_sha256"]),"explicit complete observed profile identity")
def physical_reference():
 old=original_module();lock=json.loads(read(HERE/"fixture-lock.json"))
 need(read(CONTROLLER)==read(HERE/"basis-run.py") and read(CONTROLLER.parent/"fixture-lock.json")==read(HERE/"fixture-lock.json"),"whole original physical controller and lock")
 old.verify_fixtures(FIXTURES,lock)
 suite=old.verify_reference(REFERENCE,lock)
 for key in ("original_driver","original_observer"):
  row=json.loads(read(HERE/"observer-preservation.json"))[key];raw=read(FIXTURES/row["path"])
  need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"],"entire original numerical observer blob")
 return dict(complete_original_fixture_census=len(lock["files"]),groups={k:v["cases"] for k,v in lock["groups"].items()},reference_suite=pin(read(REFERENCE/"report.json")),fixed_reference_groups=lock["reference_pins"],private_files=suite["private_files"],official_members=suite["official_members"],entire_before_after_custody_equal=suite["entire_before_after_custody_equal"],all_original_reference_predicates_preserved=True,fixture_root=str(FIXTURES),reference_root=str(REFERENCE),controller=str(CONTROLLER))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized complete source check")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--physical",action="store_true");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 before=source_inputs();actual=physical_reference() if a.physical else None
 need(source_inputs()==before,"all exact sources unchanged after original reference checks")
 result=dict(schema="heptatorch.training3368.original257.source-preflight.v1",status="PASS_COMPLETE_ORIGINAL257_SOURCE_AND_PHYSICAL_REFERENCE_ONLY" if a.physical else "PASS_COMPLETE_ORIGINAL257_SOURCE_ONLY",source_inputs=before,complete_original_controller_inverse=True,entire_original_generic_runner_unchanged=True,shared_complete_admission_inverse=True,cases=257,groups={"numeric92":92,"boundaries153":153,"nonfinite12":12},physical=actual,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with (a.output/"report.json").open("xb") as f:f.write(raw)
 print(json.dumps(dict(status=result["status"],sources=len(before),cases=257,physical_reference_read=a.physical,report=pin(raw))),flush=True)
if __name__=="__main__":main()
