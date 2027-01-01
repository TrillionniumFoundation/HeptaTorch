#!/usr/bin/env python3
"""Linux pure source/CLI preparation and exact frozen proof readback.
No pair/private VM model, compiler, linker, HIA application or C++ runs here.
"""
import argparse,ast,base64,contextlib,hashlib,importlib.util,io,json,os,platform,resource,signal,subprocess,sys,tempfile,time,traceback,zipfile
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole create-only output")
def main():
 start=time.monotonic();resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(10,10))
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("15second pure preparation alarm")));signal.alarm(15)
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled interpreter")
 with Path(sys.argv[1]).open('rb')as input_file:raw=input_file.read(1048577)
 need(len(raw)<=1048576,"bounded complete frozen input bundle")
 request=json.loads(raw);actual_code=sys.orig_argv[sys.orig_argv.index("-c")+1].encode()
 need(pin(actual_code)==request["controller"],"entire actual executed controller equals frozen source")
 O=Path(tempfile.mkdtemp(prefix="heptatorch-private28-fixed-preparation-v1-",dir="/workspace")).resolve(strict=True)
 need(os.statvfs(O).f_bavail*os.statvfs(O).f_frsize>=67108864,"original64MiB preparation disk reserve")
 put(O/"EXECUTED_CONTROLLER.py",actual_code);put(O/"INPUT_BUNDLE.json",raw)
 S=O/"source";S.mkdir();rows=[]
 report=dict(schema="heptatorch.private28.fixed-parent-linux-pure-preparation.v1",status="FAIL_FIXED_PARENT_PURE_PRIVATE28_PREPARATION",actual_controller=pin(actual_code),actual_input_bundle=pin(raw),platform=platform.platform(),python_version=sys.version,executable_realpath=str(Path(sys.executable).resolve()),CPU_seconds=10,alarm_seconds=15,outer_seconds=30,nice=os.getpriority(os.PRIO_PROCESS,0),RLIMIT_AS_applied=True,address_space_bytes=268435456,Linux_aggregate_cgroup_qualification=False,parent_pair_model_executed=False,private27_VM_model_executed=False,HIA_native_compiler_executed=False,HIA_linker_executed=False,HIA_application_executed=False,Cpp_executed=False,runtime_qualified=False)
 try:
  need(platform.system()=="Linux"and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,"explicit Linux original bounded pure diagnostic role")
  for name,row in request["files"].items():
   p=Path(name);need(not p.is_absolute()and ".."not in p.parts and str(p)==name,"ordinary relative input role")
   b=row["utf8"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and git(b)==row["git_blob_sha"],"every whole frozen source and Git identity")
   put(S/p,b);rows.append(dict(name=name,**pin(b),git_blob_sha=git(b)))
  compiled=[]
  for p in sorted(S.rglob("*.py")):
   b=p.read_bytes();tree=ast.parse(b,filename=str(p));compile(tree,str(p),"exec",dont_inherit=True,optimize=0);compiled.append(dict(path=p.relative_to(S).as_posix(),**pin(b),complete_AST_and_compile=True))
  workflow=json.loads((S/"metadata/WORKFLOW.json").read_bytes());trigger=json.loads((S/"metadata/TRIGGER.json").read_bytes())
  need(len(workflow["jobs"])==1 and workflow["permissions"]=={"contents":"read","actions":"read"}and set(workflow["on"])=={"push"},"one explicit read-only push workflow without schedule or dispatch")
  job=next(iter(workflow["jobs"].values()));need(job["timeout-minutes"]==90 and len(job["steps"])==9 and all("parent-request"not in step.get("run","")for step in job["steps"]),"whole original-budget pipeline uses recovered proof without new parent run")
  bash_rows=[]
  for index,step in enumerate(job["steps"]):
   if "run"not in step:continue
   need(step["shell"]=="bash","explicit shell syntax")
   proc=subprocess.run(["/bin/bash","-n"],input=step["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=O,timeout=2,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
   put(O/("bash-%02d.stdout"%index),proc.stdout);put(O/("bash-%02d.stderr"%index),proc.stderr)
   need(proc.returncode==0 and not proc.stdout and not proc.stderr,"entire literal Bash syntax")
   bash_rows.append(dict(step=index,name=step["name"],source=pin(step["run"].encode()),returncode=proc.returncode,stdout=pin(proc.stdout),stderr=pin(proc.stderr),syntax_only=True))
  need(len(bash_rows)==7,"all7 literal shell programs")
  parser_rows=[]
  def parser(name):
   source=(S/name).read_bytes();tree=ast.parse(source);f=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main"];need(len(f)==1,"one real main")
   prefix=[]
   for node in f[0].body:
    if isinstance(node,ast.Assign)and isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Attribute)and node.value.func.attr=="parse_args":break
    prefix.append(node)
   else:raise AssertionError("real parse_args boundary")
   ns=dict(argparse=argparse,Path=Path);exec(compile(ast.Module(body=prefix,type_ignores=[]),"<actual-complete-CLI-declaration-prefix>","exec"),ns);need("ap"in ns,"actual declared parser");return ns["ap"]
  def case(name,args,accept,profile=None):
   ap=parser(name);stderr=io.StringIO();value=None;exit_code=0
   with contextlib.redirect_stderr(stderr):
    try:value=ap.parse_args(args)
    except SystemExit as e:exit_code=e.code
   need((exit_code==0)==accept,"actual real CLI acceptance/refusal")
   if profile is not None:need(value.parent_proof_profile==profile,"actual unchanged default or explicit proof profile")
   parser_rows.append(dict(controller=name,argv=args,accepted=accept,exit_code=exit_code,stderr_utf8=stderr.getvalue(),selected_profile=None if value is None else getattr(value,"parent_proof_profile",None)))
  simple=["--root","/source","--output","/out"]
  case("CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py",simple,True);case("CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py",simple+["--unknown"],False)
  case("parent-component/PARENT_MODEL_CONTROLLER.py",simple,True)
  native=[v for n in("root","parent-actual","diagnostic-model","diagnostic-process","compiler","linker","output")for v in("--"+n,"/"+n)]
  for name in("BUILD_PRIVATE_DIAGNOSTIC.py","RUN_PRIVATE_NATIVE_STAGE.py"):
   case(name,native,True,"original-v2")
   for profile in("original-v2","fresh-pair-proof-v3","live-ci-pair-v1"):case(name,native+["--parent-proof-profile",profile],True,profile)
   case(name,native+["--parent-proof-profile","unknown-profile"],False);case(name,native+["--unknown"],False)
  reader=[v for n in("root","parent-actual","diagnostic-model","diagnostic-process","native-stage","official","output")for v in("--"+n,"/"+n)]
  for name in("READ_PRIVATE_DIAGNOSTIC_MACHINE.py","RUN_PRIVATE_READBACK_STAGE.py"):
   case(name,reader,True,"fresh-pair-proof-v3")
   for profile in("fresh-pair-proof-v3","live-ci-pair-v1"):case(name,reader+["--parent-proof-profile",profile],True,profile)
   case(name,reader+["--parent-proof-profile","unknown-profile"],False);case(name,reader+["--unknown"],False)
  for mode in("download","prepare","model-request","preflight-request","capture"):case("metadata/RUN_PRIVATE_CI.py",["--mode",mode,"--repo","/repo","--output","/output"],True)
  case("metadata/RUN_PRIVATE_CI.py",["--mode","rerun","--repo","/repo","--output","/output"],False)
  case("metadata/RUN_PRIVATE_CI.py",["--mode","parent-request","--repo","/repo","--output","/output"],False)
  p=S/"COMMON.py";spec=importlib.util.spec_from_file_location("fixed_pure_preparation_common",p);C=importlib.util.module_from_spec(spec);exec(compile(p.read_bytes(),str(p),"exec"),C.__dict__)
  names=["DIAGNOSTIC_UNIT.hepta","ORIGINAL_OWNER_ABI_SOURCE.hepta","parent-component/ORIGINAL_BUILDER.py","parent-component/ORIGINAL_DECLARATIONS.py","parent-component/ORIGINAL_CFG.py","parent-component/ORIGINAL_SSA.py"]
  inputs={name:C.read(S/name,C.PINS[name])for name in names};n=S/"ADMIT_NATIVE_ENTRY_CLOSURE.py";N=C.module(n.read_bytes(),n,"original_close_full_source_admission")
  native_unit,native_report,native_names=N.admit(C,S,inputs);need(len(native_names)==28 and native_report["semantic_component_functions"]==27,"full original close native source population")
  put(O/"COMPLETE_NATIVE_ENTRY_SOURCE_ADMISSION.json",C.enc(native_report));put(O/"COMPLETE_CLI_CASES.json",enc(parser_rows))
  need(trigger["ci_controller"]==pin((S/"metadata/RUN_PRIVATE_CI.py").read_bytes())and trigger["workflow"]==pin((S/"metadata/WORKFLOW.json").read_bytes()),"whole workflow/controller/trigger joins")
  for name,row in trigger["controls"].items():need(pin((S/name).read_bytes())=={k:row[k]for k in("bytes","sha256")},"every complete fixed control row")
  frozen=S/"ADMIT_FRESH_PAIR_PROOF.py";A=C.module(frozen.read_bytes(),frozen,"unchanged_complete_frozen_parent_reader")
  parent_root=Path(request["fixed_parent_root"]).resolve(strict=True);parent_admission=A.admit(C,parent_root)
  put(O/"COMPLETE_FIXED_PARENT_ADMISSION.json",C.enc(parent_admission))
  ci_path=S/"metadata/RUN_PRIVATE_CI.py";CI=C.module(ci_path.read_bytes(),ci_path,"actual_fixed_parent_CI_entry")
  fixture=O/"entry-fixture";fixture.mkdir();fixture_new=fixture/CI.NEW
  put(fixture_new/"RUN_PRIVATE_CI.py",ci_path.read_bytes());put(fixture/".github/workflows/scalar-private-typemeta-once-v1.yml",(S/"metadata/WORKFLOW.json").read_bytes())
  trigger_path=fixture_new/"TRIGGER.json";original_trigger=(S/"metadata/TRIGGER.json").read_bytes();put(trigger_path,original_trigger)
  actual_entry=CI.checked_entry(fixture);need(actual_entry["binding"]["only_first_attempt"]is True,"actual complete fixed entry positive")
  entry_refusals=[]
  mutations=[("former-live-schema",["schema"],"heptatorch.private28.explicit-live-parent-one-shot.v1"),("cross-profile",["parent_source_profile"],"live-ci-pair-v1"),("proof-population",["complete_parent_proof_rows"],52828),("archive-length",["pair_archive","bytes"],3518208),("index-identity",["pair_index","sha256"],"0"*64),("reader-control",["controls","READ_PRIVATE_DIAGNOSTIC_MACHINE.py","bytes"],1),("duplicate-parent-run",["new_live_parent_observations_planned"],1),("missing-recovery",["old_local_v3_transport_recovery_claimed"],False),("CPU-budget",["source_model_limits","CPU_seconds"],91),("aggregate-budget",["native_and_reader_limits","aggregate_memory_bytes"],2147483648)]
  for label,path,value in mutations:
   mutant=json.loads(original_trigger);target=mutant
   for key in path[:-1]:target=target[key]
   target[path[-1]]=value;body=enc(mutant);trigger_path.write_bytes(body);caught=None
   try:CI.checked_entry(fixture)
   except AssertionError as e:caught=str(e)
   finally:trigger_path.write_bytes(original_trigger)
   need(caught is not None,"actual complete entry refusal "+label)
   entry_refusals.append(dict(name=label,field_path=path,mutant_trigger_utf8=body.decode(),mutant_trigger=pin(body),rejection=caught))
  need(trigger_path.read_bytes()==original_trigger,"fixture original complete trigger restored")
  put(O/"COMPLETE_ACTUAL_ENTRY_REFUSALS.json",enc(entry_refusals))
  for row in rows:
   b=(S/row["name"]).read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and git(b)==row["git_blob_sha"],"every input unchanged after actual pure checks")
  report.update(status="PASS_FIXED_PARENT_PURE_PRIVATE28_PREPARATION",fixed_parent_archive=parent_admission["archive"],complete_fixed_parent_rows=parent_admission["complete_proof"]["complete_rows"],complete_fixed_parent_admission=pin(C.enc(parent_admission)),actual_entry_refusals=len(entry_refusals),complete_entry_refusals=pin(enc(entry_refusals)),CI_actual_process_executed=False,complete_inputs=rows,Python_complete_syntax=compiled,Bash_complete_syntax=bash_rows,actual_CLI_positive_cases=sum(x["accepted"]for x in parser_rows),actual_CLI_refusals=sum(not x["accepted"]for x in parser_rows),full_native28_source_admission=pin(C.enc(native_report)),all_inputs_unchanged=True,all_original27_source_bodies_unchanged=True,original_close_exact=True)
 except BaseException as e:report["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report["elapsed_seconds"]=time.monotonic()-start;put(O/"REPORT.json",enc(report));signal.alarm(0)
 census=[]
 for p in sorted(O.rglob("*")):
  if p.is_dir():continue
  b=p.read_bytes();census.append(dict(path=p.relative_to(O).as_posix(),**pin(b),git_blob_sha=git(b),whole_EOF=True))
 put(O/"COMPLETE_MEMBER_CENSUS.json",enc(dict(files=census,file_count=len(census),all_complete=True)))
 archive=O/"complete.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted(O.rglob("*")):
   if p.is_file()and p!=archive:z.write(p,p.relative_to(O).as_posix())
 with zipfile.ZipFile(archive)as z:
  need(len(z.infolist())==len(census)+1,"complete source/check archive")
  for row in census:need(pin(z.read(row["path"]))=={k:row[k]for k in("bytes","sha256")},"whole archived CRC SHA EOF")
  need(z.read("COMPLETE_MEMBER_CENSUS.json")==(O/"COMPLETE_MEMBER_CENSUS.json").read_bytes(),"full archived census")
 archive_raw=archive.read_bytes();transport=dict(schema="heptatorch.private28.fixed-parent-pure-preparation-complete-transport.v1",archive=pin(archive_raw),data_base64=base64.b64encode(archive_raw).decode(),complete_members=len(census)+1,complete_CRC_SHA_EOF_readback=True)
 put(O/"CAPSULE_TRANSPORT.json",enc(transport))
 print(json.dumps(dict(status=report["status"],output=str(O),report=pin(enc(report)),archive=pin(archive_raw),transport=pin((O/"CAPSULE_TRANSPORT.json").read_bytes()),members=len(census)+1,elapsed_seconds=report["elapsed_seconds"],model_or_HIA_native_executed=False,Linux_resource_qualification=False),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_FIXED_PARENT_PURE_PRIVATE28_PREPARATION"else 1
if __name__=="__main__":raise SystemExit(main())
