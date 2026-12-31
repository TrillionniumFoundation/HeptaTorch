#!/usr/bin/env python3
"""Run a pure complete artifact audit with the unchanged original aggregate controls."""
import argparse,hashlib,json,os,re,sys,time,traceback,types
from pathlib import Path
MEMORY=4294967296;INNER=1500;OUTER=1800
OLD_MANIFEST={"bytes":3297,"sha256":"2bc02201f4a703b7fa74d3db30689c9951d9e18914a12570463b8d4e4f3f7bf2"}
OLD_PIPELINE={"bytes":20399,"sha256":"8d32ff7121d6a5a71b2c558604d1f72cc1399f94a5f3f6038909b8f322fac646"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 before=p.lstat();need(p.is_file()and not p.is_symlink()and before.st_nlink==1,"ordinary complete stage source");b=p.read_bytes();after=p.lstat();fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns");need(len(b)==before.st_size and tuple(getattr(before,k)for k in fields)==tuple(getattr(after,k)for k in fields),"whole stable stage input EOF")
 if want is not None:need(pin(b)==want,"whole fixed stage input "+str(p))
 return b,{"path":str(p),**pin(b),"current_physical":[getattr(before,k)for k in fields]}
def save(p,value):
 p.parent.mkdir(parents=True,exist_ok=True);b=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole create-only stage output inverse")
def module(p,name,want):
 b,_=read(p,want);m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def source_closure(package,basis,reader):
 raw,own_manifest=read(package/"AUDIT_INPUTS.json");manifest=json.loads(raw);need(manifest["schema"]=="heptatorch.scalar-result.fixed-readback-artifact-audit-source.v1","explicit complete new audit source");own={}
 for name,want in manifest["files"].items():need(not Path(name).is_absolute()and".."not in Path(name).parts,"contained audit source role");_,own[name]=read(package/name,want)
 need(pin(read(Path(__file__))[0])==manifest["files"]["RUN_AUDIT_PIPELINE.py"],"actual whole stage source declared")
 old,old_manifest=read(basis/"FIXED_READBACK_INPUTS.json",OLD_MANIFEST);original=json.loads(old);rows={}
 for name,want in original["files"].items():_,rows[name]=read(basis/name,want)
 pins=json.loads(read(basis/"LIVE_READER_PINS.json",original["files"]["LIVE_READER_PINS.json"])[0]);live={}
 for name,want in pins["files"].items():_,live[name]=read(reader/name,want)
 need(len(rows)==20 and len(live)==21,"unchanged full original source20 and reader21")
 return manifest,{"audit_manifest":own_manifest,"audit_sources":own,"original_manifest":old_manifest,"original_sources":rows,"original_live_sources":live}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in("package","basis","reader-basis","custody","repo","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--unit",required=True);p.add_argument("--head",required=True);p.add_argument("--run-id",type=int,required=True);p.add_argument("--run-attempt",type=int,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled stage")
 need(not a.output.exists()and re.fullmatch("[0-9a-f]{40}",a.head)and a.run_id>0 and a.run_attempt>0 and a.unit=="heptatorch-current110-scalar-runtime-readback-"+str(a.run_id)+"-"+str(a.run_attempt),"fresh same-head explicit artifact audit service")
 a.output.mkdir();start=time.monotonic();failure=None;limits=None;terminal=None;worker=None;memory_after=None
 try:
  manifest,before=source_closure(a.package,a.basis,a.reader_basis);save(a.output/"BEFORE_INPUTS.json",before)
  copied=a.output/"source";copied.mkdir()
  for name in("AUDIT_INPUTS.json",*manifest["files"]):
   b,_=read(a.package/name);target=copied/name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb")as f:f.write(b)
   need(read(target)[0]==b,"every executed complete audit source snapshot inverse")
  P=module(a.basis/"READBACK_PIPELINE.py","_unchanged_readback_pipeline_for_artifact_audit",OLD_PIPELINE);P.package_inputs(a.basis);R=P.resource_module(a.basis,a.output)
  limits=R.observe_limits(a.unit,19,memory_max=MEMORY,wall_seconds=OUTER);need(all(row["quota"]=="max"for row in limits["ancestor_CPU_limits"]),"all actual audit CPU ancestors remain without quota");save(a.output/"OBSERVED_LIMITS.json",limits)
  script=copied/"AUDIT_COMPLETE_READBACK_ARTIFACT.py";body,_=read(script,manifest["files"]["AUDIT_COMPLETE_READBACK_ARTIFACT.py"]);bootstrap=a.basis/"NO_NATIVE_PROCESS_BOOTSTRAP.py"
  argv=[sys.executable,"-I","-S","-B",str(bootstrap),"--script",str(script),"--bytes",str(len(body)),"--sha256",pin(body)["sha256"],"--","--custody",str(a.custody),"--basis",str(a.basis),"--reader-basis",str(a.reader_basis),"--output",str(a.output/"worker"),"--parent-pid",str(os.getpid()),"--cgroup",limits["cgroup"]]
  save(a.output/"REQUEST.json",{"new_run_id":a.run_id,"new_run_attempt":a.run_attempt,"new_head":a.head,"original_run_id":53015340656,"original_head":"84080c3b85bf70be2fa73ae957f016853b077487","actual_parent_pid":os.getpid(),"argv":argv,"child_seconds":INNER,"outer_seconds":OUTER,"aggregate_memory_max_bytes":MEMORY,"nice":19,"no_native_process_bootstrap":pin(read(bootstrap)[0])})
  code,stdout,stderr,terminal=R.child(argv,a.repo,a.output,limits["cgroup"]);need(code==0 and not stderr,"whole actual pure audit zero exit and empty stderr");worker=json.loads(read(a.output/"worker/REPORT.json")[0])
  need(json.loads(stdout)==worker and worker["status"]=="PASS_COMPLETE_READBACK_ARTIFACT_CUSTODY_AND_RESOURCE_REVIEW_ONLY"and worker["error"]is None,"complete pure audit stdout/report equality")
  need(source_closure(a.package,a.basis,a.reader_basis)==(manifest,before),"whole actual new and original source identities unchanged")
  for name in("AUDIT_INPUTS.json",*manifest["files"]):need(read(copied/name)[0]==read(a.package/name)[0],"entire executed audit source remains equal to declared source")
  cg=P.group(limits["cgroup"]);memory_after=(cg/"memory.events").read_text();events=lambda text:{r.split()[0]:int(r.split()[1])for r in text.splitlines()};old=events(limits["memory_events_before"]);new=events(memory_after);need(all(old[k]==new[k]for k in("oom","oom_kill","oom_group_kill")),"no aggregate audit OOM or descendant kill")
  save(a.output/"FINAL_INPUTS.json",{**before,"all_complete_sources_unchanged":True});need(time.monotonic()-start<OUTER,"actual complete outer1800 budget")
 except BaseException:failure=traceback.format_exc()
 report={"schema":"heptatorch.scalar-result.formal-readback-artifact-audit.v1","status":"FAIL_FIXED_COMPLETE_READBACK_ARTIFACT_AUDIT"if failure else"PASS_FIXED_COMPLETE_READBACK_ARTIFACT_AUDIT_ONLY","error":failure,"elapsed_seconds":time.monotonic()-start,"source_run":53015340656,"source_head":"84080c3b85bf70be2fa73ae957f016853b077487","current_audit_run":a.run_id,"current_audit_head":a.head,"observed_limits":limits,"memory_events_after":memory_after,"worker_process":terminal,"complete_worker":worker,"native_executed":False,"Torch_executed":False,"runtime_qualified":False,"whole_frontend_qualified":False,"production_registry_changed":False,"new_combined_image_admitted":False}
 save(a.output/"REPORT.json",report);print(json.dumps({"status":report["status"],"error":failure,"runtime_qualified":False},sort_keys=True),flush=True);return int(failure is not None)
if __name__=="__main__":raise SystemExit(main())
