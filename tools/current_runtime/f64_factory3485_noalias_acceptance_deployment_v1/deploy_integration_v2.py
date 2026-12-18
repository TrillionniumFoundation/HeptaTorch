#!/usr/bin/env python3
"""Deploy all original E48 inputs into a new tree with an explicit component-subset receipt."""
import argparse,gzip,hashlib,json,os,shutil,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=Path("/tmp/heptatorch-noalias-original35-integration-c10d-v1")
PARENT_REPORT=(3991427,"e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2")
PYTHON="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
PYTHON_PIN=(13363368,"ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
SOURCE="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
CODE_PINS={
 "basis/assemble.py":(15921,"a1026b95fffb1830d9b1cf13ed56c6c0f4fe5ed86bd62970caa79949018a7c63"),
 "basis/foundation.py":(18829,"b17952c0a8f8809d16d6cc1d623b7a026013587fbc0f61c4530db2ed76ed9fed"),
 "integration_plan.py":(7084,"9e781b73722f319ee67034ff6d6427e326e081cca920ec6d148b8be87b8e0d2e"),
 "integration_receipts.py":(7499,"fcb14612fa856fe61182593f97179c1c8cd6796635126c9b7ac4fab601781a12")}
INPUT_NAMES={"basis/assemble.py","basis/foundation.py","basis/foundation-manifest.json","basis/foundation-report.json",
 "basis/supplement-manifest.json","basis/components-manifest.json","basis/materializer-files.json",
 "integration_plan.py","integration_receipts.py","new-components-manifest.json","new-materializer-files.json",
 "replacement-files.json","update-plan.json"}
def need(ok,message):
 if not ok:raise ValueError("complete integration deployment: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def stable(path):
 path=Path(path).absolute();need(path.resolve(strict=True)==path,"canonical physical input")
 before={k:getattr(path.lstat(),k)for k in FIELDS}
 need(stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"single-link regular input")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  need({k:getattr(os.fstat(fd),k)for k in FIELDS}==before,"same opened physical input")
  with os.fdopen(fd,"rb",closefd=False)as stream:raw=stream.read()
  need({k:getattr(os.fstat(fd),k)for k in FIELDS}==before=={k:getattr(path.lstat(),k)for k in FIELDS}
   and len(raw)==before["st_size"],"stable complete input read")
 finally:os.close(fd)
 return raw,before
def record(path,raw,physical):
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),
  mode=stat.S_IMODE(physical["st_mode"]),physical_identity=physical)
def module(path,raw,name):
 value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def load(request_path,expected):
 bound={};raws={}
 def bind(name,path):
  raw,physical=stable(path);raws[name]=raw;bound[name]=record(path,raw,physical);return raw
 request_raw=bind("deployment-inputs.json",request_path)
 need(sha(request_raw)==expected,"entire explicitly bound deployment request")
 for name,pin in CODE_PINS.items():
  body=bind(name,HERE/name);need((len(body),sha(body))==pin,"complete immutable helper "+name)
 plan=module(HERE/"integration_plan.py",raws["integration_plan.py"],"complete_integration_plan")
 receipt=module(HERE/"integration_receipts.py",raws["integration_receipts.py"],"complete_integration_receipts")
 request=plan.parse(request_raw)
 need(request["schema"]=="heptatorch.noalias-acceptance.integration-deployment-inputs.v1"
  and request["source_sha256"]==SOURCE and set(request["files"])==INPUT_NAMES,"all exact complete deployment inputs")
 for name,pin in request["files"].items():
  plan.relative(name)
  raw=raws[name]if name in raws else bind(name,HERE/name)
  need(plan.pin(bound[name])==plan.pin(pin)and pin["mode"]==0o644,"whole bound input including original mode: "+name)
 f=module(HERE/"basis/foundation.py",raws["basis/foundation.py"],"original_foundation_helpers")
 old=module(HERE/"basis/assemble.py",raws["basis/assemble.py"],"original_assembly_inventory")
 old_f,data,old_records=old.load_inputs();groups,baseline,prior,overlap=old.inventory(old_f,data)
 for name,body in data.items():
  need(raws["basis/"+name]==body and bound["basis/"+name]["physical_identity"]==old_records[name]["physical"],
   "complete unchanged original inventory input")
 parent_raw=bind("actual-parent-report.json",PARENT/"report.json")
 need((len(parent_raw),sha(parent_raw))==PARENT_REPORT,"complete original actual 610b report")
 parent=plan.parse(parent_raw)
 need(parent["repository"]==str(PARENT/"repository")and parent["complete_census"]==dict(files=2907,directories=313),
  "original actual integration path and full census")
 selected=plan.construct(groups,parent,plan.parse(raws["new-components-manifest.json"]),
  plan.parse(raws["new-materializer-files.json"]),plan.parse(raws["replacement-files.json"]),plan.parse(raws["update-plan.json"]))
 need(selected["baseline"]==baseline,"same complete original assembler inventory")
 return f,plan,receipt,request,selected,parent,raws,bound
def run(args):
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  "original active -I -S -B assertions")
 need(sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==PYTHON,
  "exact frozen independent CPython3.12.16")
 request_path=args.inputs.absolute()
 f,plan,receipt,request,selected,parent,raws,bound=load(request_path,args.expected_inputs_sha256)
 own=Path(__file__).resolve(strict=True);producer,producer_id=f.stable(own)
 python_raw,python_id=f.stable(Path(PYTHON));need((len(python_raw),sha(python_raw))==PYTHON_PIN,"entire frozen Python binary")
 bound["actual-producer.py"]=record(own,producer,producer_id);raws["actual-producer.py"]=producer
 bound["actual-python"]=record(Path(PYTHON),python_raw,python_id);raws["actual-python"]=python_raw
 output=args.output.absolute();parent_repository=PARENT/"repository"
 need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
  and not any(output.is_relative_to(p)or p.is_relative_to(output)for p in(PARENT,HERE,Path(PYTHON).parent.parent)),
  "fresh separate integration output")
 need(request["output"]==str(output),"entire explicitly selected new output path")
 need(shutil.disk_usage(output.parent).free>=21*(1<<30),"original initial21GiB free-space floor")
 old_umask=os.umask(0o022);os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});output.mkdir()
 started=time.monotonic()
 report=dict(schema="heptatorch.noalias-original35.complete-integration-update.v1",status="FAIL_COMPLETE_INTEGRATION_INPUT_DEPLOYMENT_ONLY",
  repository=str(output/"repository"),output=str(output),source_sha256=SOURCE,processes=[],inputs=bound,files={},
  original_parent_report_sha256=PARENT_REPORT[1],original_parent_repository=str(parent_repository),
  original_umask=old_umask,explicit_umask=0o022,original_populations_preserved=False,git_local_index_exact=False,
  compiler_executed=False,native_executed=False,Torch_executed=False,original33_executed=False,original35_executed=False,F64_executed=False,
  source_gates_executed=False,profile_admission_executed=False,numerical_qualification_transferred=False,
  remote_git_operations_requested=False,credential_values_read_or_printed=False)
 f.put(output/"executed.py",producer)
 for name,raw in raws.items():
  if name not in("actual-producer.py","actual-python"):f.put(output/"inputs"/name,raw)
 calls=0
 try:
  parent_census=f.census(parent_repository,selected["baseline"],allow_git=True)
  need(parent_census==parent["complete_census"],"entire actual parent population")
  parent_rows={r["relative"]:r for r in parent["files"]};parent_raws={};source_entities=set()
  for name,pin in sorted(selected["baseline"].items()):
   raw,physical=f.stable(parent_repository/f.relative(name));f.verify_payload(name,pin,raw)
   need(physical==parent_rows[name]["physical"]and stat.S_IMODE(physical["st_mode"])==pin["mode"],
    "every original parent physical identity and mode")
   parent_raws[name]=raw;source_entities.add((physical["st_dev"],physical["st_ino"]))
  need(len(source_entities)==2907,"entire original parent consists of independent ordinary files")
  print(json.dumps(dict(stage="complete-parent-read",files=len(parent_raws),bytes=sum(map(len,parent_raws.values())))),flush=True)
  repository=output/"repository";repository.mkdir();records={};entities=set()
  for name,pin in sorted(selected["desired"].items()):
   raw=selected["payloads"][name]if name in selected["payloads"]else parent_raws[name]
   f.verify_payload(name,pin,raw);target=repository/f.relative(name);physical=f.put(target,raw,pin["mode"])
   entity=(physical["st_dev"],physical["st_ino"])
   need(entity not in entities and entity not in source_entities,"every new file is an independent ordinary copy");entities.add(entity)
   records[name]=dict(record(target,raw,physical),origins=pin["origins"])
  before=f.census(repository,selected["desired"])
  need(before["files"]==selected["files_count"]and sum(r["bytes"]for r in records.values())==selected["files_bytes"],
   "entire complete new source population")
  git_program=shutil.which("git");need(git_program,"existing ordinary local Git")
  environment={k:v for k,v in os.environ.items()if not k.startswith("GIT_")}
  environment["GIT_TERMINAL_PROMPT"]="0"
  common=[git_program,"-c","core.autocrlf=false","-c","core.hooksPath=/dev/null","-c","core.attributesFile=/dev/null",
   "-c","core.excludesFile=/dev/null","-c","filter.lfs.process=","-c","filter.lfs.smudge=","-c","filter.lfs.required=false"]
  def command(label,arguments,limit):
   nonlocal calls
   directory=output/"processes"/label;directory.mkdir(parents=True,exist_ok=False);argv=[*common,*arguments]
   f.dump(directory/"request.json",dict(argv=argv,timeout_seconds=limit,stdin_bytes=0))
   print(json.dumps(dict(stage=label,state="starting")),flush=True);began=time.monotonic()
   child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,process_group=0)
   timed_out=False
   try:stdout,stderr=child.communicate(timeout=limit)
   except subprocess.TimeoutExpired:
    timed_out=True
    try:os.killpg(child.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    stdout,stderr=child.communicate()
   f.put(directory/"stdout",stdout);f.put(directory/"stderr",stderr)
   terminal=dict(argv=argv,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,
    stdout=dict(bytes=len(stdout),sha256=sha(stdout)),stderr=dict(bytes=len(stderr),sha256=sha(stderr)),elapsed_seconds=time.monotonic()-began)
   f.dump(directory/"terminal.json",terminal);report["processes"].append(dict(name=label,**terminal));calls+=1
   need(child.returncode==0 and not timed_out,"original complete local tracking stage "+label)
   print(json.dumps(dict(stage=label,state="terminal",exit_code=child.returncode,timed_out=timed_out)),flush=True);return stdout
  command("tracking-init",["init","--template=",str(repository)],120);local=["-C",str(repository)]
  command("tracking-all-inputs",[*local,"add","--force","--all"],300)
  listing=command("tracking-entire-index",[*local,"ls-files","--stage","-z"],120)
  need(listing.endswith(b"\0"),"complete local tracking index EOF");tracked={}
  for item in listing.split(b"\0"):
   if not item:continue
   metadata,name=item.split(b"\t",1);mode,oid,stage=metadata.decode("ascii").split();name=name.decode("ascii")
   need(stage=="0"and name not in tracked,"one ordinary tracked member");tracked[name]=dict(mode=mode,sha=oid)
  need(tracked=={name:dict(mode="100755"if pin["mode"]==0o755 else"100644",sha=pin["git_blob_sha1"])
   for name,pin in selected["desired"].items()},"exact complete new local Git index")
  for name,row in records.items():
   raw,physical=f.stable(Path(row["path"]));f.verify_payload(name,selected["desired"][name],raw)
   expected=selected["payloads"][name]if name in selected["payloads"]else parent_raws[name]
   need(raw==expected and physical==row["physical_identity"]and stat.S_IMODE(physical["st_mode"])==row["mode"],
    "every new whole byte, mode and physical identity unchanged")
  need(f.census(repository,selected["desired"],allow_git=True)==before,"exact final complete population after local tracking")
  for name,expected in parent_raws.items():
   raw,physical=f.stable(parent_repository/f.relative(name))
   need(raw==expected and physical==parent_rows[name]["physical"],"every original parent source remains entirely unchanged")
  need(f.census(parent_repository,selected["baseline"],allow_git=True)==parent_census,"original parent complete census unchanged")
  for name,row in bound.items():
   need(f.stable(Path(row["path"]))==(raws[name],row["physical_identity"]),"every entire deployment input physically unchanged: "+name)
  need(shutil.disk_usage(output).free>=20*(1<<30),"original final20GiB free-space floor")
  integration=dict(schema=receipt.MANIFEST_SCHEMA,repository=str(repository),source_sha256=SOURCE,
   files_count=len(records),files_bytes=sum(r["bytes"]for r in records.values()),census=before,files=records)
  receipt.validate_manifest(integration);integration_raw=f.encoded(integration)
  integration_path=output/"integration-manifest.json";integration_id=f.put(integration_path,integration_raw)
  integration_record=record(integration_path,integration_raw,integration_id)
  components_raw=raws["new-components-manifest.json"];components=plan.parse(components_raw)
  components_path=output/"components-manifest.json";components_id=f.put(components_path,components_raw)
  components_record=record(components_path,components_raw,components_id)
  component_records={name:receipt.file_record(records[name])for name in selected["groups"]["components"]}
  deployment=dict(schema=receipt.DEPLOYMENT_SCHEMA,status=receipt.DEPLOYMENT_STATUS,root=str(output),repository=str(repository),
   source_sha256=SOURCE,elapsed_seconds=time.monotonic()-started,files_count=len(component_records),
   files_bytes=sum(r["bytes"]for r in component_records.values()),complete_manifest_sha256=sha(components_raw),
   original_components=components,deployed_components=component_records,
   deployment_inputs=dict(request=bound["deployment-inputs.json"],components_manifest=components_record),
   actual_deployment_program=bound["actual-producer.py"],actual_python=bound["actual-python"],
   integration_manifest=integration_record,integration_repository_files=len(records),
   integration_repository_bytes=sum(r["bytes"]for r in records.values()),complete_integration_census=before,
   exact_component_membership=True,every_whole_file_rechecked=True,all_whole_git_blobs_matched=True,
   all_actual_physical_identities_rechecked=True,compiler_executed=False,native_execution_performed=False,Torch_executed=False,
   profile_admission_executed=False,original35_numerically_qualified=False,numerical_qualification_transferred=False,
   full_pytorch_rewrite_complete=False)
  receipt.validate_subset(deployment,components_raw,integration_raw,integration_record)
  deployment_raw=f.encoded(deployment);deployment_path=output/"deployment.json"
  deployment_id=f.put(deployment_path,deployment_raw);deployment_record=record(deployment_path,deployment_raw,deployment_id)
  for path,raw,physical in((integration_path,integration_raw,integration_id),(components_path,components_raw,components_id),
   (deployment_path,deployment_raw,deployment_id)):
   need(f.stable(path)==(raw,physical),"all complete published source receipts physically unchanged")
  report.update(status="PASS_COMPLETE_INTEGRATION_INPUT_DEPLOYMENT_ONLY",files=records,
   original_parent_records_preserved={name:parent_rows[name]for name in sorted(parent_rows)},
   complete_files=len(records),complete_bytes=sum(r["bytes"]for r in records.values()),complete_census=before,
   original_parent_census=parent_census,role_counts={role:len(group)for role,group in selected["groups"].items()},
   overlapping_origins=selected["overlapping_origins"],changed_paths=selected["changed_paths"],added_paths=selected["added_paths"],
   integration_manifest=integration_record,components_manifest=components_record,component_subset_deployment=deployment_record,
   every_complete_original_and_new_byte_mode_git_physical_and_census_rechecked=True,
   original_populations_preserved=True,independent_files=True,git_local_index_exact=True)
 except BaseException:report["error"]=traceback.format_exc()
 report["git_calls"]=calls;report["elapsed_seconds"]=time.monotonic()-started
 raw=f.encoded(report);f.put(output/"report.json",raw);packed=gzip.compress(raw,mtime=0)
 need(gzip.decompress(packed)==raw,"entire actual result gzip CRC and EOF");f.put(output/"report.json.gz",packed)
 summary=dict(status=report["status"],repository=str(output/"repository"),report_bytes=len(raw),report_sha256=sha(raw),
  gzip_bytes=len(packed),gzip_sha256=sha(packed),git_calls=calls,compiler_executed=False,native_executed=False,Torch_executed=False,
  original33_executed=False,original35_executed=False,F64_executed=False)
 for key in("complete_files","complete_bytes","integration_manifest","components_manifest","component_subset_deployment"):
  if key in report:summary[key]=report[key]
 f.dump(output/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_INTEGRATION_INPUT_DEPLOYMENT_ONLY"else 1
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--inputs",type=Path,required=True);p.add_argument("--expected-inputs-sha256",required=True)
 p.add_argument("--output",type=Path,required=True)
 return run(p.parse_args())
if __name__=="__main__":raise SystemExit(main())
