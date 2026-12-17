#!/usr/bin/env python3
"""Pure independent readback of all fixed32 actual observations and original11 provenance."""
import sys
AUDIT={"process_attempts":0,"Torch_imports":0,"original_path_reads":0}
FORBIDDEN=set()
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError(event)
 if event=="import" and args[0].split(".")[0]=="torch":
  AUDIT["Torch_imports"]+=1;raise RuntimeError("Torch forbidden")
 if event=="open" and isinstance(args[0],str) and args[0] in FORBIDDEN:
  AUDIT["original_path_reads"]+=1;raise RuntimeError("original paths forbidden")
sys.addaudithook(audit)
import argparse,ast,copy,email.parser,gzip,hashlib,json,pathlib,stat,traceback
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular complete input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable input");return b
FIELDS={"dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--package",type=pathlib.Path,required=True);p.add_argument("--restored",type=pathlib.Path,required=True);p.add_argument("--historical",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True);a=p.parse_args()
 a.output.mkdir();report=dict(status="FAIL",error=None,native_executed=False,Torch_executed=False,physical_installation_reread=False,native_raw_qualification=False)
 try:
  need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"real isolated no-process pure reader")
  mr=read(a.package/"manifest.json");need(pin(mr)==dict(bytes=69613,sha256="8e4b17529abd39e81c2283fccb51b9165fc1d41508b19ee05f28a277114ee7e9"),"whole fixed119 manifest")
  m=json.loads(mr);rows=m["files"];need(len(rows)==119 and sum(r["bytes"] for r in rows)==36704994 and len(set(r["member"] for r in rows))==len(set(r["path"] for r in rows))==119,"whole119 exact population")
  mapping={r["path"]:r for r in rows};FORBIDDEN.update(mapping)
  need({p.relative_to(a.restored).as_posix() for p in a.restored.rglob("*") if p.is_file()}=={r["member"] for r in rows},"all-and-only restored119")
  for r in rows:
   b=read(a.restored/r["member"]);need(pin(b)=={k:r[k] for k in ("bytes","sha256")} and stat.S_IMODE((a.restored/r["member"]).stat().st_mode)==r["mode"],"all119 complete bytes/modes")
  for rel,mode in m["directories"].items():need((a.restored/rel).is_dir() and stat.S_IMODE((a.restored/rel).stat().st_mode)==mode,"all94 original directory modes")
  def original(path,w=None):
   r=mapping[str(path)];b=read(a.restored/r["member"])
   if w:need(pin(b)=={k:w[k] for k in ("bytes","sha256")},"whole observed input pin")
   return b
  R="/data/heptatorch-f64-sgd32-fixed-reference-r59-v2"
  suite=json.loads(original(R+"/actual32/report.json",dict(bytes=13578,sha256="24cdbeb7824185b5a3f70bf87f0fb1078596b992f3003c52adbd29b7c762bce3")))
  eleven=json.loads(original(R+"/actual32/actual-provenance/report.json",suite["actual_eleven_report"]))
  data=json.loads(original(R+"/actual32/actual-provenance/sgd-report.json",suite["actual_sgd_report"]))
  normalized_raw=original(R+"/actual32/actual-provenance/native-reference.json",suite["actual_native_reference"]);norm=json.loads(normalized_raw)
  need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH32_SGD_AND_FULL_CUSTODY" and suite["error"] is None and suite["cases"]==32,"actual suite")
  need(data["status"]=="OBSERVED_ALL32_ACTUAL_FIXED_TORCH_SGD" and data["error"] is None and norm["status"]=="PASS" and data["cases"]==norm["cases"]==32,"actual32 complete")
  need(data["rows"]==norm["rows"] and data["source_manifest"]==norm["source_manifest"]==suite["source_manifest"],"whole actual rows/source normalized without computed expectations")
  need(data["host_expected_numeric_values_computed"] is False and data["native_executed"] is False and data["Torch_executed"] is True,"actual independent oracle scope")
  for group in (suite["inputs"],suite["fixed_sources"],eleven["inputs"],data["inputs"]):
   for path,w in group.items():original(path,w)
  env_path=eleven["environment_path"];env_raw=original(env_path,suite["environment"]);env=json.loads(env_raw)
  need(pin(env_raw)==dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"),"fixed physical215 environment")
  prefix=env["private_prefix"];repo=env["reference_repository"];package=str(pathlib.PurePosixPath(env["root"]).parent/"fixed_torch_ci_v2")
  index_raw=original(R+"/source/source-index.json",suite["source_manifest"]);index=json.loads(index_raw)
  need(len(index["files"])==7 and {r["member"].removeprefix("reference/source/") for r in rows if r["member"].startswith("reference/source/")}==set(index["files"])|{"source-index.json"},"unchanged original eight source census")
  for name,w in index["files"].items():original(R+"/source/"+name,w)
  fixed_index=json.loads(original(package+"/source-manifest.json"))
  fixed_rows=suite["fixed_sources"];need(len(fixed_rows)==11,"complete fixed source11")
  need(eleven["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and eleven["mathematical_cases"]==0,"same actual original11 phase")
  need(data["actual_process"]==norm["actual_process"],"normalized actual process identity")
  proc=suite["process"];intent=suite["request_intent"]
  need(json.loads(original(R+"/actual32/process/runner.json"))==proc and json.loads(original(R+"/actual32/process/request-intent.json"))==intent,"whole original actual receipt and request")
  expected=[prefix+"/bin/python3.12","-B",R+"/source/worker.py","--environment",env_path,"--environment-sha256",pin(env_raw)["sha256"],"--output",R+"/actual32/actual-provenance"]
  need(proc["argv"]==intent["argv"]==expected and intent["cwd"]==repo and proc["timeout_seconds"]==intent["timeout_seconds"]==1200,"real actual command and cwd")
  need(proc["started"] is True and proc["exit_code"]==0 and proc["stdout_EOF"] and proc["stderr_EOF"] and not proc["forced_cleanup"] and not proc.get("error") and not proc.get("execution_error") and not proc.get("terminated_process_groups") and not proc.get("cleanup_errors") and not proc.get("running_descendants_after_cleanup"),"complete authoritative child terminal")
  for channel in ("stdout","stderr"):need(pin(original(R+"/actual32/process/runner."+channel))==dict(bytes=proc[channel+"_bytes"],sha256=proc[channel+"_sha256"]),"all actual process streams")
  for actual in (eleven["actual_process"],data["actual_process"]):
   need(actual["pid"]==proc["pid"] and actual["argv"]==expected and actual["cwd"]==repo and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),"actual same PID/argv/cwd/flags unmodified")
  need(data["actual_process"]["entry_argv"]==expected[2:],"actual entry argv")
  original(eleven["actual_process"]["python"]["path"],eleven["actual_process"]["python"]);original(eleven["actual_torch_module"]["path"],eleven["actual_torch_module"])
  need(eleven["actual_sys_prefix"]==prefix and eleven["actual_torch_module"]["path"].startswith(prefix+"/lib/python3.12/site-packages/torch/"),"actual physical imports")
  before=original(R+"/actual32/complete-private-before.json",suite["before"]);after=original(R+"/actual32/complete-private-after.json",suite["after"])
  need(before==after and pin(before)==dict(bytes=12636109,sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"),"entire actual before-after custody")
  custody=json.loads(before);private=custody["whole_private_installation"];official=custody["whole_official_member_comparisons"]
  need(custody["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX" and custody["files"]==len(private)==17467 and custody["official_members"]==len(official)==12567,"whole original inventory/member census")
  need(custody["logical_bytes"]==sum(r["bytes"] for r in private.values())==1143467578 and custody["private_prefix"]==prefix and custody["reference_repository"]==repo and custody["config_sha256"]==pin(env_raw)["sha256"],"complete installation identity and bytes")
  need(custody["original_metadata"]==env["manifests"] and custody["original_restoration_report"]==env["restoration_report"] and custody["processes_started"]==0 and custody["historical_physical_prefix_impersonated"] is False and custody["all_complete_inputs_unchanged"],"complete historical custody lineage")
  for name,r in private.items():
   rel=pathlib.PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts and r["path"]==prefix+"/"+name and r["nlink"]==1 and len(r["sha256"])==64 and r["mode"]==stat.S_IMODE(r["identity"][3]) and r["bytes"]==r["identity"][2],"every private row, physical path, bytes and mode")
  for name,r in official.items():
   x=private["lib/python3.12/site-packages/"+name]
   need({k:x[k] for k in ("bytes","sha256")}=={k:r[k] for k in ("bytes","sha256")} and x["mode"]==r["installed_original_CI_mode"],"every independently observed official member equals installation")
  oracle=original(repo+"/tests/pytorch_oracle.py",dict(bytes=61783,sha256="ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"))
  lock_raw=original(repo+"/compatibility/pytorch-oracle-lock.json");lock=json.loads(lock_raw);inventory=json.loads(original(repo+"/compatibility/upstream-lock.json"));prov=eleven["oracle_provenance"]
  PIN="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
  need(lock["format"]=="heptatorch.pytorch-oracle-lock.v1" and lock["inventory_commit"]==inventory["commit"]==PIN and lock["inventory_tag"]=="v2.15.0" and lock["release_source_equivalence"]["inventory_commit"]==PIN and lock["release_source_equivalence"]["wheel_build_commit"]==lock["oracle"]["git_commit"],"whole original lock prerequisities")
  need(prov["expected"]==lock["oracle"] and prov["release_source_equivalence"]==lock["release_source_equivalence"] and prov["lock_sha256"]==pin(lock_raw)["sha256"] and prov["metadata_error"] is None,"whole original lock/provenance equality")
  observed=prov["observed"];direct=json.loads(read(a.restored/"torch-distribution/direct_url.json"));metadata=email.parser.Parser().parsestr(read(a.restored/"torch-distribution/METADATA").decode())
  install=json.loads(original(repo+"/"+lock["oracle"]["install_report"]));records=[r for r in install["install"] if r.get("metadata",{}).get("name","").lower()=="torch"];need(len(records)==1,"one whole actual pip Torch record")
  record=records[0];need(observed["direct_url"]==direct and observed["distribution_version"]==metadata["Version"],"actual PEP610 and distribution whole files")
  need(observed["install_report"]==dict(path=lock["oracle"]["install_report"],pip_version=install.get("pip_version"),download_info=record["download_info"],metadata_name=record["metadata"]["name"],metadata_version=record["metadata"]["version"],requested=record.get("requested")),"whole observed pip record recomputed")
  module=ast.parse(oracle);assign=[n for n in module.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="CHECKS"];need(len(assign)==1 and isinstance(assign[0].value,ast.Dict) and len(assign[0].value.keys)==11,"all original11 AST")
  env_eval=dict(OBSERVED=observed,EXPECTED=lock["oracle"],DIRECT=direct,DOWNLOAD=record["download_info"])
  need({n.id for n in ast.walk(assign[0].value) if isinstance(n,ast.Name)}<=set(env_eval),"closed exact original expressions")
  checks=eval(compile(ast.Expression(assign[0].value),"original-pytorch-oracle-CHECKS","eval"),{"__builtins__":{}},env_eval)
  need(checks==prov["checks"] and len(checks)==11 and all(v is True for v in checks.values()),"all eleven original expressions independently recomputed")
  need(norm["provenance"]==prov and data["original_eleven_report"]==norm["original_eleven_report"]==suite["actual_eleven_report"],"entire same-process original11 joins")
  need(data["audit"]==data["original_audit"]==eleven["audit"]==dict(process_attempts=0) and data["actual_cpu_capability"]==eleven["actual_cpu_capability"]=="AVX2" and data["torch_threads"]==eleven["torch_threads"]==1,"actual earliest audits/capability/thread")
  need(data["rng_before_hex"]==data["rng_after_hex"] and len(bytes.fromhex(data["rng_before_hex"]))>0 and data["rng_unchanged"],"complete actual RNG bytes")
  historical_raw=read(a.historical);need(pin(historical_raw)==dict(bytes=610241,sha256="b5f93bdf2df4e4aaa0b81daca0f6d90eb54cc0229a518d4be4e2cdb3e4efe0a0"),"whole historical32")
  old=json.loads(historical_raw);plan=json.loads(original(R+"/source/cases.json",data["case_source"]));need(len(plan["cases"])==len(old["rows"])==len(norm["rows"])==32 and plan["steps"]==3,"complete original32 literals")
  copied=copy.deepcopy(norm["rows"]);snapshots=0;fields=0;differences=[]
  def tensors(v):
   nonlocal snapshots,fields
   if isinstance(v,dict):
    if set(v)==FIELDS:
     snapshots+=1;fields+=14;need(v["dtype"]==4 and v["element_size"]==8 and len(bytes.fromhex(v["logical_hex"]))==v["numel"]*8 and len(bytes.fromhex(v["storage_hex"]))==v["storage_bytes"],"complete actual tensor words")
    else:
     for w in v.values():tensors(w)
   elif isinstance(v,list):
    for w in v:tensors(w)
  def compare(x,y,path):
   if type(x)!=type(y):differences.append(dict(path=path,actual=x,historical=y));return
   if isinstance(x,dict):
    if set(x)!=set(y):differences.append(dict(path=path,actual_keys=sorted(x),historical_keys=sorted(y)));return
    for k in sorted(x):compare(x[k],y[k],path+"/"+k)
   elif isinstance(x,list):
    if len(x)!=len(y):differences.append(dict(path=path,actual_length=len(x),historical_length=len(y)));return
    for i,(u,v) in enumerate(zip(x,y)):compare(u,v,path+"/"+str(i))
   elif x!=y:differences.append(dict(path=path,actual=x,historical=y))
  for i,(row,spec) in enumerate(zip(copied,plan["cases"])):
   need(row.pop("index")==i and row.pop("actual_pid")==proc["pid"],"only actual PID/index metadata removed for historical join")
   need(row["name"]==spec["name"] and row["status"]=="PASS" and len(row["steps"])==len(row["held"])==3 and all(s["authority_unchanged"] and s["gradient_object_unchanged"] for s in row["steps"]),"all original complete tensor and alias observations")
   tensors(row)
  compare(copied,old["rows"],"rows")
  need(snapshots==804 and fields==11256,"all32 complete tensor census")
  gz=gzip.compress(normalized_raw,mtime=0)
  with (a.output/"native-reference.json.gz").open("xb") as f:f.write(gz)
  report.update(status="PASS_FIXED32_ORIGINAL11_FULL_CUSTODY_AND_HISTORICAL_ALL_FIELDS" if not differences else "FAIL_FIXED32_HISTORICAL_OBSERVATION_DIFFERENCES",cases=32,backward=96,sgd=96,held=96,sgd_without_gradient=32,snapshots=snapshots,fields=fields,differences=differences,original11=checks,complete_reference_originals=119,private_records=17467,official_member_records=12567,actual_pid=proc["pid"],actual_argv=expected,native_reference=pin(normalized_raw),native_reference_gzip=pin(gz),historical_reference=pin(historical_raw),manifest=pin(mr),audit=AUDIT,source=dict(bytes=pathlib.Path(__file__).stat().st_size,sha256=hashlib.sha256(read(__file__)).hexdigest()),scope="Original actual provenance and full historical custody records independently reread; no current private installation, HIA or Torch execution; this does not qualify missing native raw frames.")
 except BaseException:report["error"]=traceback.format_exc()
 with (a.output/"report.json").open("xb") as f:f.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps({k:report.get(k) for k in ("status","error","cases","snapshots","fields","private_records","official_member_records","actual_pid","differences","native_reference","native_reference_gzip","audit")}),flush=True)
 return int(report["status"]!="PASS_FIXED32_ORIGINAL11_FULL_CUSTODY_AND_HISTORICAL_ALL_FIELDS")
if __name__=="__main__":raise SystemExit(main())
