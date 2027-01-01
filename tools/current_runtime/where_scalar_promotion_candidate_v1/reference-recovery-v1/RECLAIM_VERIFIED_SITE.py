#!/usr/bin/env python3
"""Remove only the authorized, fully audited reproducible reference site; preserve every other path."""
import hashlib,json,os,shutil,stat,traceback
from pathlib import Path
ROOT=Path("/tmp/heptatorch-shared-torch-recovery-v1");SITE=ROOT/"site"
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def fp(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return{"bytes":n,"sha256":h.hexdigest()}
def resources():
 v=os.statvfs("/tmp");m=dict(line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())
 return{"tmp_available_bytes":v.f_bavail*v.f_frsize,"MemAvailable":m["MemAvailable"].strip(),"Shmem":m["Shmem"].strip()}
auditraw=(ROOT/"SITE_PREDELETION_COMPLETE_VERIFICATION.json").read_bytes();assert pin(auditraw)=={"bytes":5068432,"sha256":"48992f84d07fe17ad43d146e783343bb7452f422965fa7b580f5de6122b0b281"};audit=json.loads(auditraw)
assert audit["status"]=="PASS_ALL15566_ORIGINAL_INSTALLED_FILES_BEFORE_AUTHORIZED_REMOVAL"
carrier=(ROOT/"SITE_PREDELETION_COMPLETE_VERIFICATION.carrier.json").read_bytes();assert pin(carrier)=={"bytes":1378831,"sha256":"537fcb43ac48e096875f4990fd11a36cd2ed12dd52a028cee2da359d672a5998"}
assert SITE.resolve()==Path("/tmp/heptatorch-shared-torch-recovery-v1/site") and not SITE.is_symlink() and ident(SITE)==audit["site_identity"]
files={}
for p in sorted(SITE.rglob("*")):
 assert not p.is_symlink(),str(p)
 if p.is_file():files[p.relative_to(SITE).as_posix()]=p
assert set(files)==set(audit["verified_files"]) and len(files)==15566
for name,p in files.items():assert ident(p)==audit["verified_files"][name]["identity"],name
protected=[ROOT/"INSTALLED_SITE_MANIFEST.json",ROOT/"PIP_INSTALL_REPORT.json",ROOT/"REINSTALLATION_AND_CONSUMER_CLOSURE.json",ROOT/"SITE_PREDELETION_COMPLETE_VERIFICATION.json",ROOT/"SITE_PREDELETION_COMPLETE_VERIFICATION.carrier.json",Path("/tmp/heptatorch-where-scalar-promotion-recovery-v1/actual/oracle/REPORT.json"),Path("/tmp/heptatorch-where-scalar-promotion-recovery-v1/actual/process-recovery-case03/TERMINAL.json"),Path("/tmp/heptatorch-where-scalar-promotion-recovery-attempt2-v1/actual/process-recovery-case15/TERMINAL.json")]+sorted((ROOT/"wheels").glob("*.whl"))
before_files={str(p):fp(p) for p in protected};before=resources();error=None
try:shutil.rmtree(SITE)
except Exception as e:error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
try:SITE.lstat();absent=False
except FileNotFoundError:absent=True
after=resources();after_files={str(p):fp(p) for p in protected};assert before_files==after_files
report={"schema":"heptatorch.authorized-reference-site-reclamation.v1","status":"REMOVED_ONLY_FULLY_VERIFIED_REINSTALLABLE_SITE" if absent and error is None else "FAIL_INCOMPLETE_SITE_REMOVAL","site":str(SITE),"definite_lstat_absence":absent,"error":error,"logical_file_bytes_removed":audit["file_bytes"] if absent else None,"pre_audit_allocated_file_bytes":audit["allocated_file_bytes"],"verified_file_count":15566,"complete_predeletion_audit":pin(auditraw),"complete_audit_carrier":pin(carrier),"protected_files_before_and_after_equal":after_files,"only_site_directory_removed":True,"nine_dependency_wheels_retained":len(list((ROOT/"wheels").glob("*.whl")))==9,"all_model_failure_and_reference_files_retained":True,"before":before,"after":after,"global_resource_delta_not_exclusively_attributed_to_this_operation":True,"model_executed":False,"native_or_full_SOURCE_qualification":False,"program":pin(Path(__file__).read_bytes())}
raw=enc(report);(ROOT/"SITE_RECLAMATION.json").write_bytes(raw);print(json.dumps({"status":report["status"],"report":pin(raw),"logical_file_bytes_removed":report["logical_file_bytes_removed"],"pre_audit_allocated_file_bytes":report["pre_audit_allocated_file_bytes"],"before":before,"after":after}),flush=True)
raise SystemExit(0 if report["status"]=="REMOVED_ONLY_FULLY_VERIFIED_REINSTALLABLE_SITE" else 1)
