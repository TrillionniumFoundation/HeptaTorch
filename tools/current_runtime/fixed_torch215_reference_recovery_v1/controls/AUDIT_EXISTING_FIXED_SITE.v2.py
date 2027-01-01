#!/usr/bin/env python3
"""New read-only admission of the existing fixed site, without reinstalling or importing Torch."""
import argparse,hashlib,importlib.util,json,os,resource,signal,time
from pathlib import Path
COMMON={"bytes":7030,"sha256":"c9d28acd47f3863e3aeeda9b32d784da008bad08c90d9ad83d0c47e8b4e193d6"}
AUDITOR={"bytes":20038,"sha256":"2d31461e7346eff82c912b2993ef3566019a2d98eaaf093adac0431e27d2c7f5"}
def module(path,expected,name):
 raw=path.read_bytes()
 if len(raw)!=expected["bytes"] or hashlib.sha256(raw).hexdigest()!=expected["sha256"]:raise ValueError("whole fixed control")
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec"),m.__dict__);return m,raw
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("site","manifest","frozen","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();here=Path(__file__).parent
 C,common=module(here/"REFERENCE_COMMON_FAST.v1.py",COMMON,"_readonly_reference_common")
 A,auditor=module(here/"INSTALL_AND_AUDIT_FIXED10.v3.py",AUDITOR,"_readonly_reference_auditor")
 out=C.plain_path(a.output);C.need(not out.exists(),"fresh readonly physical admission");out.mkdir(parents=True)
 start=time.monotonic();cpu=time.process_time()
 report={"schema":"heptatorch.fixed-torch215.existing-site-readonly-admission.v1","status":"FAIL",
         "limits":{"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"address_space_bytes":268435456,"nice":19},
         "Torch_executed":False,"new_install_performed":False,"fresh_wheel_member_audit":False,
         "old_physical_identity_inherited":False,"system_dynamic_library_closure_claimed":False,
         "reference_numerical_budget_used":False}
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
  signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("readonly admission15wall")));signal.alarm(15)
  C.need(os.getpriority(os.PRIO_PROCESS,0)>=19,"nice19")
  lock,lock_identity=C.load_lock(a.frozen);old_raw,old_identity=C.read(a.manifest,C.OLD_MANIFEST_PIN)
  old=C.parse(old_raw);site=C.plain_path(a.site)
  C.need(site.name=="site-v2" and site.parent.name=="reference-download","original fixed site role")
  current,relations=A.inspect_site(C,site,old,lock,site.parent,out)
  C.need(not relations["changed_paths"],"existing site's complete bytes still exactly frozen")
  manifest=C.canonical(current);C.put(out/"INSTALLED_SITE_MANIFEST.json",manifest)
  C.put(out/"COMPLETE_READONLY_RECORD_RELATION.json",C.canonical(relations))
  C.check_same_physical(site,current)
  _,again=C.read(a.manifest,C.OLD_MANIFEST_PIN);C.need(again==old_identity,"frozen inventory final read")
  _,again=C.load_lock(a.frozen);C.need(again==lock_identity,"fixed10 input final read")
  C.need((here/"REFERENCE_COMMON_FAST.v1.py").read_bytes()==common and (here/"INSTALL_AND_AUDIT_FIXED10.v3.py").read_bytes()==auditor,"controls final bytes")
  elapsed=time.monotonic()-start;used=time.process_time()-cpu
  C.need(used<=10 and elapsed<=15,"original readonly source10/15")
  report.update(status="PASS_READONLY_FIXED_EXISTING_SITE_CONTENT",site=str(site),
                source_profile="original-fixed-site-v2/read-only-new-physical-observation",
                new_site_manifest=C.pin(manifest),old_site_manifest=old_identity,
                all15400_frozen_bodies_equal=True,all15400_complete_physical_rereads=True,
                files=len(current),bytes=sum(x["bytes"] for x in current.values()),
                complete_record_relation=C.pin(C.canonical(relations)),
                observed_CPU_seconds=used,observed_wall_seconds=elapsed)
 except BaseException as ex:
  report.update(error_type=type(ex).__name__,error=str(ex),observed_CPU_seconds=time.process_time()-cpu,
                observed_wall_seconds=time.monotonic()-start)
  raise
 finally:
  C.put(out/"REPORT.json",C.canonical(report));print(json.dumps({"status":report["status"],"report":C.pin(C.canonical(report))}),flush=True)
if __name__=="__main__":main()
