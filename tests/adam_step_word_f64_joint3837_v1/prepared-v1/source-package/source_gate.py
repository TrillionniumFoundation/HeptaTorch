"""Complete parent consumer and new native admission; source-only CLI preserves both original gates."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
PARENT_INDEX=dict(bytes=12145,sha256="fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2")
REFERENCE=dict(bytes=2431594,sha256="58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc")
SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
PROJECTED=dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899")
NATIVE=dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")
PLAN=dict(bytes=59298,sha256="052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check(root,expected_sha):
 root=Path(root).resolve(strict=True);inputs={};identities={}
 def read(p,want=None):
  s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"regular single-link0644 source")
  b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,"whole stable source");q=pin(b)
  if want is not None:need(q=={k:want[k]for k in("bytes","sha256")},"whole frozen source pin "+str(p))
  key=p.relative_to(root).as_posix()
  if key in inputs:need(inputs[key]==q and identities[key]==identity(s),"same source throughout")
  inputs[key]=q;identities[key]=identity(s);return b
 raw=read(root/"source-lock.json");need(pin(raw)["sha256"]==expected_sha,"explicit immutable complete source index")
 lock=json.loads(raw);rows=lock["files"]
 need(len({r["path"]for r in rows})==len(rows),"unique complete source members")
 need(not any(p.is_symlink()for p in root.rglob("*"))and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}=={r["path"]for r in rows}|{"source-lock.json"},"closed whole source population")
 for row in rows:
  b=read(root/row["path"],row)
  if row["path"].endswith(".py"):ast.parse(b)
 contract=json.loads(read(root/"frozen-contract.json"))
 fixed=dict(parent_index=PARENT_INDEX,reference=REFERENCE,source=SOURCE,projected_source=PROJECTED,native=NATIVE,plan=PLAN,units=31,external_call_sites=31560,products_per_side=66,processes=64,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600)
 for name,want in fixed.items():need(contract[name]==want,"exact new source/native and original scope "+name)
 packages=contract["closed_packages"]
 need(set(packages)=={"basis-consumer","admission"}and len(packages["basis-consumer"])==72 and len(packages["admission"])==16,"complete72 parent and16 new admission")
 for prefix,wants in packages.items():
  folder=root/prefix
  need({p.relative_to(folder).as_posix()for p in folder.rglob("*")if p.is_file()}==set(wants),"entire fixed subpackage")
  for name,want in wants.items():read(folder/name,want)
 parent=root/"basis-consumer";need(pin(read(parent/"source-lock.json"))==PARENT_INDEX,"entire original72 source index")
 B=load(parent/"source_gate.py","unchanged_complete_joint3836_consumer_gate")
 before=B.check(parent,PARENT_INDEX["sha256"])
 need(before["files"]==72 and before["reference"]==REFERENCE and before["original_native_files"]==22 and before["original_pure_files"]==25,"entire original consumer source check")
 for name,want in before["source_inputs"].items():read(parent/name,want)
 changes={}
 for name in("run_native.py","run_pure.py","native_guard.py","pure_guard.py"):
  changes[name]=B.inverse(read(parent/name),read(root/name),json.loads(read(root/"inverses"/(name+".json"))))
 A=load(root/"admission/source_check.py","complete_new_joint3837_admission_source_check")
 admission=A.validate(root/"admission")
 need(admission["status"]=="PASS_COMPLETE_SOURCE_PACKAGE_AND_WHOLE_INVERSES_ONLY"and admission["files"]==16 and admission["original_limits_and_bad_predicates_unchanged"]and len(admission["negative_controls"])==4 and all(r["rejected"]for r in admission["negative_controls"]),"entire new admission inverse and all original resource predicates")
 need(pin(read(root/"admission/admission.py"))==admission["admission"],"whole actual admission source")
 for name,want in packages["admission"].items():read(root/"admission"/name,want)
 need(pin(read(parent/"original-native/cases.json"))==PLAN,"complete original fixed16 plan")
 plan=json.loads(read(parent/"original-native/cases.json"))
 need(plan["expected_case_count"]==len(plan["cases"])==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3168 and len(plan["native_tensor_fields"])==12,"all original case/snapshot fields")
 for name,want in list(inputs.items()):read(root/name,want)
 return dict(schema="heptatorch.f64-step16-joint3837.consumer-source.v1",status="PASS_UNCHANGED_F64_STEP16_JOINT3837_CONSUMER_SOURCE_ONLY",files=len(inputs),source_index=pin(raw),source_inputs=inputs,cases=16,cycles=128,planned_snapshots=3168,planned_frames=12744,fields=38016,original_native_files=22,original_pure_files=25,original_observer_function=before["original_observer_function"],complete_parent_source_gate=before,complete_new_admission_source_gate=admission,whole_outer_inverse_changes=changes,reference=REFERENCE,source=SOURCE,projected_source=PROJECTED,native=NATIVE,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--package",type=Path,required=True);p.add_argument("--source-lock-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only execution")
 a.output.mkdir(parents=True,exist_ok=False);root=a.package.resolve();report=check(root,a.source_lock_sha256)
 parent=root/"basis-consumer";B=load(parent/"source_gate.py","unchanged_parent_source_gate_actual_execution");old=sys.argv[:]
 try:
  sys.argv=[str(parent/"source_gate.py"),"--package",str(parent),"--source-lock-sha256",PARENT_INDEX["sha256"],"--output",str(a.output/"complete-parent")]
  B.main()
 finally:sys.argv=old
 parent_raw=(a.output/"complete-parent/report.json").read_bytes();parent_report=json.loads(parent_raw)
 need(parent_report["audit"]==dict(process_attempts=0,Torch_import_attempts=0)and parent_report["all_original_source_checks_actually_executed"],"entire original22/25 source gates actually ran")
 need({k:parent_report[k]for k in report["complete_parent_source_gate"]}==report["complete_parent_source_gate"],"whole original source report joins exact check")
 need(check(root,a.source_lock_sha256)==report,"all original and new closed sources unchanged")
 report.update(original_native_gate=parent_report["original_native_gate"],original_pure_gate=parent_report["original_pure_gate"],complete_original_native_gate=parent_report["complete_original_native_gate"],complete_original_pure_gate=parent_report["complete_original_pure_gate"],complete_parent_actual_source_gate=parent_report,complete_parent_actual_source_gate_pin=pin(parent_raw),audit=parent_report["audit"],all_original_source_checks_actually_executed=True)
 with(a.output/"report.json").open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 (a.output/"report.json").chmod(0o644)
 print(json.dumps({k:report[k]for k in("status","files","cases","cycles","planned_snapshots","planned_frames","audit")},sort_keys=True))
if __name__=="__main__":main()
