#!/usr/bin/env python3
"""Whole same-commit checkout inventory and syntax preflight; no source model or native tool."""
import argparse,ast,hashlib,json,os,resource,signal,sys,types,time
from pathlib import Path
p=Path(__file__).with_name("AF72_CI_COMMON.py");b=p.read_bytes()
if(len(b),hashlib.sha256(b).hexdigest())!=(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"):raise ValueError("whole common")
C=types.ModuleType("_fixed_checkout_common");C.__file__=str(p);exec(compile(b,str(p),"exec"),C.__dict__)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--manifest-bytes",type=int,required=True);ap.add_argument("--manifest-sha256",required=True);a=ap.parse_args()
 C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated fixed preflight")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
 def alarm(*_):raise TimeoutError("fixed15-second complete checkout preflight")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(15);start=time.monotonic();cpu=time.process_time()
 repo=C.clean(a.repo);out=C.clean(a.output);C.need(not out.exists(),"fresh preflight evidence");out.mkdir(parents=True)
 report={"schema":"heptatorch.af72.whole-fixed-checkout-preflight.v1","status":"FAIL","head":a.head,"HIA_native_executed":False,"source_VM_executed":False,"resource_qualification":False};rows=[]
 try:
  raw,m=C.committed(repo,a.head,C.PREFIX+"/BUNDLE_INPUTS.v2.json",{"bytes":a.manifest_bytes,"sha256":a.manifest_sha256});spec=C.parse(raw);rows.append(m)
  C.need(spec["schema"]=="heptatorch.af72.complete-prepared-CI-input-manifest.v1"and spec["original14_caps"]==C.CAPS,"whole fixed source-independent bundle")
  C.need(len({x["path"]for x in spec["files"]})==len(spec["files"]),"unique complete source-independent input paths")
  count=0
  for wanted in spec["files"]:
   b,row=C.committed(repo,a.head,wanted["path"],wanted);rows.append(row)
   if wanted["path"].endswith(".py"):ast.parse(b,filename=wanted["path"]);count+=1
  workflow,w=C.committed(repo,a.head,spec["workflow"]);rows.append(w);doc=C.parse(workflow)
  C.need(doc["concurrency"]=={"group":"heptatorch-af72-original65-native22-once-v2","cancel-in-progress":False},"dedicated non-cancelling workflow")
  C.need(doc["on"]=={"push":{"branches":["main"],"paths":[C.PREFIX+"/TRIGGER.v2.json"]}},"one exact push-trigger path")
  C.need(doc["jobs"]["cold-build"]["if"]=="\u0024{{ github.repository == 'TrillionniumFoundation/HeptaTorch' && github.event_name == 'push' && github.run_attempt == 1 }}","one authorized new attempt only")
  for row in rows:C.same(row)
  C.need(time.monotonic()-start<=15 and time.process_time()-cpu<=10,"complete small preflight resource bounds")
  report.update(status="PASS_WHOLE_FIXED_CHECKOUT_AND_ALL_AST_ONLY",files=len(spec["files"]),complete_AST_files=count,whole_inputs=rows,all_original14_caps=C.CAPS,workflow=C.ident(w))
 except BaseException as e:report["error"]={"type":type(e).__name__,"message":str(e)}
 finally:
  signal.alarm(0);report["wall_seconds"]=time.monotonic()-start;report["CPU_seconds"]=time.process_time()-cpu
  r=C.dump(out/"REPORT.json",report);print(json.dumps({"status":report["status"],"report":C.ident(r),"error":report.get("error")},sort_keys=True),flush=True)
 return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
