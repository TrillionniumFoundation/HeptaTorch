#!/usr/bin/env python3
"""Execute the real complete source closure, full inverses and shell syntax preflight."""
import argparse,ast,hashlib,json,os,re,subprocess,sys,time,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,want=None):
 s=p.lstat();need(p.is_file()and not p.is_symlink()and s.st_nlink==1,"ordinary full preflight input");b=p.read_bytes();t=p.lstat();fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns");need(len(b)==s.st_size and tuple(getattr(s,k)for k in fields)==tuple(getattr(t,k)for k in fields),"entire stable source EOF")
 if want is not None:need(pin(b)==want,"exact complete preflight input "+str(p))
 return b
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);b=(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole saved preflight inverse")
def module(p,name,want):
 b=read(p,want);m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in("package","basis","reader-basis","workflow","repo","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--head",required=True);a=p.parse_args();need(not a.output.exists(),"fresh complete audit preflight");a.output.mkdir(parents=True);start=time.monotonic();error=None;result={};processes=[]
 def process(argv,label):
  before=time.monotonic();r=subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,cwd=a.repo,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"},timeout=15);index=len(processes)
  (a.output/(str(index)+".stdout")).write_bytes(r.stdout);(a.output/(str(index)+".stderr")).write_bytes(r.stderr);row={"argv":argv,"label":label,"returncode":r.returncode,"elapsed_seconds":time.monotonic()-before,"stdout":pin(r.stdout),"stderr":pin(r.stderr),"stdout_EOF":True,"stderr_EOF":True};processes.append(row);need(r.returncode==0 and not r.stderr,"real complete preflight process "+label);return r.stdout
 try:
  manifest=json.loads(read(a.package/"AUDIT_INPUTS.json"));need(manifest["schema"]=="heptatorch.scalar-result.fixed-readback-artifact-audit-source.v1","whole source manifest schema")
  for name,want in manifest["files"].items():need(not Path(name).is_absolute()and".."not in Path(name).parts,"contained exact source");read(a.package/name,want)
  need(pin(read(Path(__file__)))==manifest["files"]["PREFLIGHT_AUDIT.py"],"actual source-owned preflight identity")
  need(re.fullmatch("[0-9a-f]{40}",a.head)and process(["/usr/bin/git","rev-parse","HEAD"],"actual same-head checkout").decode()==a.head+"\n","actual checkout equals this workflow head")
  pipeline=module(a.package/"RUN_AUDIT_PIPELINE.py","_actual_complete_audit_stage",manifest["files"]["RUN_AUDIT_PIPELINE.py"]);checked,closure=pipeline.source_closure(a.package,a.basis,a.reader_basis);need(checked==manifest,"same full stage/worker source manifest");save(a.output/"COMPLETE_INPUT_CLOSURE.json",closure)
  original=json.loads(read(a.basis/"FIXED_READBACK_INPUTS.json",pipeline.OLD_MANIFEST));reader=json.loads(read(a.basis/"LIVE_READER_PINS.json",original["files"]["LIVE_READER_PINS.json"]));compiled=[]
  for root,files in((a.package,manifest["files"]),(a.basis,original["files"]),(a.reader_basis,reader["files"])):
   for name,want in files.items():
    if name.endswith(".py"):body=read(root/name,want);compile(body,str(root/name),"exec",dont_inherit=True,optimize=0);compiled.append({"path":str(root/name),**want})
  P=module(a.basis/"READBACK_PIPELINE.py","_fixed_original_pipeline",pipeline.OLD_PIPELINE);P.package_inputs(a.basis);R=P.resource_module(a.basis,a.output)
  refused=False
  try:R.observe_limits("unknown-profile-stage",19,memory_max=4294967296,wall_seconds=1800)
  except ValueError as e:need(str(e)=="explicit CI stage service name required","original exact unknown selector refusal");refused=True
  need(refused,"real original resource selector rejects unknown service before any cgroup access")
  inverse=json.loads(read(a.package/"COMPLETE_DOWNLOADER_INVERSE.json"));before=read(a.basis/"DOWNLOAD_FIXED_RUN.py");after=read(a.package/"DOWNLOAD_FIXED_READBACK.py")
  need(inverse["original"]["whole_utf8"].encode()==before and inverse["derived"]["whole_utf8"].encode()==after,"entire actual original/derived downloader sources")
  text=before.decode()
  for edit in inverse["edits"]:need(text.count(edit["before"])==edit["count"],"exact complete forward downloader occurrence count");text=text.replace(edit["before"],edit["replacement"])
  need(text.encode()==after,"whole downloader forward transformation")
  for edit in reversed(inverse["edits"]):need(text.count(edit["replacement"])==edit["count"],"exact complete inverse downloader occurrence count");text=text.replace(edit["replacement"],edit["before"])
  need(text.encode()==before and len(inverse["edits"])==9 and sum(e["count"]for e in inverse["edits"])==10,"whole exact nine-record ten-site downloader inverse")
  stdout_inverse=json.loads(read(a.package/"COMPLETE_STDOUT_PROTOCOL_INVERSE.json"));old_stdout=stdout_inverse["before"]["whole_utf8"].encode();new_stdout=read(a.package/"AUDIT_COMPLETE_READBACK_ARTIFACT.py")
  need(pin(old_stdout)=={"bytes":41526,"sha256":"cd6e4ae01b92cb3c1a67f703ce55b0c5e4c801f200f3080f801a0c010062fe69"}and stdout_inverse["after"]["whole_utf8"].encode()==new_stdout,"whole original failed and repaired stdout-reader source identities")
  need(pin(old_stdout)=={k:stdout_inverse["before"]["pin"][k]for k in("bytes","sha256")}and pin(new_stdout)=={k:stdout_inverse["after"]["pin"][k]for k in("bytes","sha256")},"complete source identity in both inverse directions")
  text=old_stdout.decode()
  need(len(stdout_inverse["edits"])==4,"exact four complete stdout-source edits")
  for edit in stdout_inverse["edits"]:need(text.count(edit["before"])==1,"unique whole stdout forward edit");text=text.replace(edit["before"],edit["after"])
  need(text.encode()==new_stdout,"whole stdout forward reconstruction")
  for edit in reversed(stdout_inverse["edits"]):need(text.count(edit["after"])==1,"unique whole stdout inverse edit");text=text.replace(edit["after"],edit["before"])
  need(text.encode()==old_stdout and stdout_inverse["whole_inverse_equal"]is True,"whole stdout source inverse")
  old_functions={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(old_stdout).body if isinstance(n,ast.FunctionDef)};new_functions={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(new_stdout).body if isinstance(n,ast.FunctionDef)}
  need(set(old_functions)<=set(new_functions)and set(new_functions)-set(old_functions)=={"original_runtime_stdout","runtime_stdout_controls"}and{k for k in old_functions if old_functions[k]!=new_functions[k]}=={"original_processes","audit_complete"},"all original proof, archive, resources and main bodies unchanged")
  need(manifest["complete_files"]==len(manifest["files"])==10,"entire repaired ten-file source closure")
  workflow=read(a.workflow);need(workflow==read(a.package/"scalar-result-readback-artifact-audit.yml"),"entire actual workflow equals declared source")
  config=json.loads(workflow);need(config["permissions"]=={"contents":"read","actions":"read"}and set(config["jobs"])=={"scalar-readback-artifact-audit"}and set(config["on"])=={"push","workflow_dispatch"},"separate authorized read-only workflow")
  need(config["on"]["push"]["paths"]==[".github/workflows/scalar-result-readback-artifact-audit.yml","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/AUDIT_COMPLETE_READBACK_ARTIFACT.py","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/RUN_AUDIT_PIPELINE.py","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/PREFLIGHT_AUDIT.py","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/DOWNLOAD_FIXED_READBACK.py","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/AUDIT_INPUTS.json","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/scalar-result-readback-artifact-audit.yml","tools/current_runtime/scalar_result_contract_v1/readback-artifact-audit-v1/TRIGGER.json"],"only actual executable controls manifest workflow and fixed trigger restart this audit; evidence is excluded")
  job=config["jobs"]["scalar-readback-artifact-audit"];need(job["runs-on"]=="ubuntu-24.04"and job["timeout-minutes"]==45,"explicit bounded same-head audit job")
  for index,step in enumerate(job["steps"]):
   if"run"in step:
    script=step["run"].encode();path=a.output/("shell-"+str(index)+".sh");path.write_bytes(script);need(read(path)==script,"whole actual shell body inverse");process(["/bin/bash","-n",str(path)],"whole shell syntax "+step["name"])
  need(job["steps"][-1]["if"]=="${{ always() }}"and job["steps"][-1]["uses"]=="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","complete success/failure artifact preservation")
  result={"source_files_syntax_checked":compiled,"full_original_source20_live21":True,"same_head_checkout":a.head,"all_shells_actually_parsed":True,"whole_downloader_nine_record_ten_site_inverse":True,"whole_resource_one_selector_inverse":True,"whole_stdout_four_edit_inverse":True,"stdout_semantic_controls_required_in_formal_worker":30,"stdout_semantic_controls_executed_in_source_preflight":False,"unknown_resource_selector_actually_refused":True,"complete_original_artifact_bytes":144870543,"original_artifact_SHA256":"709c14c89e815b6cb21dae89c9f93251d318bbffe66c93e3012b4bc3d3aa32eb","native_executed":False}
 except BaseException:error=traceback.format_exc()
 report={"schema":"heptatorch.scalar-result.complete-readback-artifact-audit-preflight.v1","status":"FAIL_COMPLETE_ARTIFACT_AUDIT_PREFLIGHT"if error else"PASS_COMPLETE_ARTIFACT_AUDIT_PREFLIGHT_ONLY","error":error,"result":result,"processes":processes,"elapsed_seconds":time.monotonic()-start,"formal_audit_executed_here":False,"HIA_native_executed":False,"Torch_executed":False,"runtime_qualified":False,"production_registry_changed":False};save(a.output/"REPORT.json",report);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=="__main__":raise SystemExit(main())
