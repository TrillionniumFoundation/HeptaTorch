"""Execute every original AsStrided16, metadata10 and cat4 case on fixed common2019."""
import hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-original30-current2019-src-v1")
REPO=ROOT/"repository"
OUT=Path("/data/heptatorch-1b03-original30-current2019-run-v1")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
 assert expected is None or sha(b)==expected,str(p)
 return b
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(p),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
assert sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.dont_write_bytecode
assert not OUT.exists();OUT.mkdir()
(OUT/"driver.py").write_text(sys.argv[1])
authority=json.load(sys.stdin);dump(OUT/"prepare-authority.json",authority)
assert authority["status"]["state"]=="succeeded" and authority["status"]["exit_code"]==0 and authority["status"]["output_complete"]
assert authority["streams"]["stdout"]["eof"] and authority["streams"]["stderr"]["eof"] and not authority["streams"]["stderr"]["text"]
stage_raw=read(ROOT/"derivation.json");stage=json.loads(stage_raw);assert stage["status"]=="PREPARED_NOT_RUN" and stage["complete_inverse_of_all_six_files"]
dump(OUT/"derived-input-stage.json",dict(bytes=len(stage_raw),sha256=sha(stage_raw),files=len(stage["source_files"])))
def check_sources():
 for rel,pin in stage["source_files"].items():
  p=REPO/rel;b=read(p,pin["sha256"]);assert len(b)==pin["bytes"] and stat.S_IMODE(p.stat().st_mode)==pin["mode"],rel
 for row in stage["edits"]:
  p=ROOT/"adaptation-originals"/row["path"];b=read(p,row["before"]["sha256"]);assert len(b)==row["before"]["bytes"]
 assert read(ROOT/"derivation.json")==stage_raw
 return dict(source_files=len(stage["source_files"]),original_adaptation_files=len(stage["edits"]),all_bytes_and_modes_unchanged=True)
profile=load(REPO/"tools/current_runtime/qualification.py","original30_actual2019_profile")
process=load(REPO/"tests/current_runtime_process.py","original30_original_process_supervisor")
failures=[];executions={};gates={}
report=dict(schema="heptatorch.original30.complete2019.execution.v1",status="RUNNING",source_sha256=profile.SOURCE,native_sha256=profile.IMAGE,actual_build_sha256=BUILD_SHA,functions=2019,units=37,required_original_groups=dict(asstrided16=16,metadata10=10,cat4=4),required_original_cases=30,executions=executions,gates=gates,failures=failures,Torch_executed=False,compiler_executed=False,original_expectations_modified=False,original_Owner_predicates_modified=False,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0,project_status="HOLD")
def phase(label,argv,timeout):
 d=OUT/(label+"-execution");d.mkdir()
 receipt=process.execute(argv,d,timeout,cwd=REPO,mirror_stderr=False);executions[label]=receipt
 for channel in("stdout","stderr"):
  b=read(d/("runner."+channel),receipt[channel+"_sha256"]);assert len(b)==receipt[channel+"_bytes"]
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt.get("forced_cleanup"),label
 return receipt
try:
 report["source_before"]=check_sources()
 unused,before=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",before)
 for label in("cat4","metadata10","asstrided16"):
  try:
   common=[sys.executable,"-I","-S","-B"]
   opts=["--repository",str(REPO),"--build-directory",str(BUILD),"--expected-build-sha256",BUILD_SHA]
   if label=="cat4":
    phase(label,common+[str(REPO/"tests/current_runtime_cat4/run.py"),*opts,"--output",str(OUT/label)],2400)
    phase(label+"-readback",common+[str(REPO/"tests/current_runtime_cat4/qualify.py"),*opts,"--result-directory",str(OUT/label),"--output",str(OUT/"cat4-readback.json")],2400)
    v=json.loads(read(OUT/"cat4-readback.json"));assert v["status"]=="PASS_CAT4_INDEPENDENT_READBACK"
    gates[label]=v
   elif label=="metadata10":
    phase(label,common+[str(REPO/"tests/current_runtime_metadata10/worker.py"),*opts,"--output",str(OUT/label)],3600)
    phase(label+"-readback",common+[str(REPO/"tests/current_runtime_metadata10/qualify.py"),*opts,"--result-directory",str(OUT/label),"--execution-directory",str(OUT/(label+"-execution")),"--output",str(OUT/"metadata10-readback.json")],3600)
    v=json.loads(read(OUT/"metadata10-readback.json"));assert v["status"].startswith("PASS") and v.get("error") is None
    gates[label]=v
   else:
    phase(label,common+[str(REPO/"tests/current_runtime_asstrided/qualify.py"),*opts,"--output",str(OUT/label)],7200)
    v=json.loads(read(OUT/label/"report.json"))
    assert v["status"]=="PASS_CURRENT_ASSTRIDED16" and(v["cases"],v["frames"],v["checks"],v["exact_words"],v["rng_bytes"])==(16,1920,10272,21892,1860608)
    reader=load(REPO/"tests/current_runtime_asstrided/qualify.py","original30_independent_asstrided16")
    inputs=reader.common.Inputs();counts=reader.qualify_asstrided16(v,BUILD_SHA,OUT/label,inputs,repository=REPO);inputs.recheck()
    gates[label]=dict(status="PASS_INDEPENDENT_COMPLETE_ORIGINAL16_READBACK",counts=counts,readback_inputs=inputs.rows,native_executed_by_readback=False,Torch_executed_by_readback=False)
    dump(OUT/"asstrided16-readback.json",gates[label])
   dump(OUT/"driver-report.json",report)
  except BaseException as e:
   failures.append(dict(group=label,type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
   dump(OUT/"driver-report.json",report)
 unused,after=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",after)
 assert before==after
 report["complete117_and_all_ancestry_unchanged"]=True
 report["source_after"]=check_sources()
 assert report["source_before"]==report["source_after"]
 report["status"]="PASS_FULL_ORIGINAL30_ON_COMMON2019"if not failures and set(gates)=={"cat4","metadata10","asstrided16"}else"FAIL"
except BaseException as e:
 failures.append(dict(group="outer",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));report["status"]="FAIL"
finally:
 try:report["source_after"]=check_sources()
 except BaseException as e:report["status"]="FAIL";failures.append(dict(group="final-source",error=repr(e)))
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],groups=sorted(gates),failures=failures),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_FULL_ORIGINAL30_ON_COMMON2019"else 1)
