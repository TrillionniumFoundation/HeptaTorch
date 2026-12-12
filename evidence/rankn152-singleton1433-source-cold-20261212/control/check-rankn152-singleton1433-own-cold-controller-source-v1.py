#!/usr/bin/env python3
"""Read-only controller/source preflight; no compiler, native image or Torch."""
from pathlib import Path
import ast,hashlib,json,stat,sys,time,traceback
C=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs");B=C.parent
SCRIPT=C/"run-rankn152-singleton-copy1433-own-cold-v1.py"
SCRIPT_SHA="b4fa4a3e8b4f21571d1e3ad4db556656b5932638fbdf1d4f8c474be8d65a3b83"
DERIVATION=C/"run-rankn152-singleton-copy1433-own-cold-v1-derivation.json"
DERIVATION_SHA="fea9d9f064d67e6f8619b532dbb2de0ca4654a9d565c1f148a30daf4c5d20eba"
O=B/"rankn152-singleton-copy1433-draft-v1/cold-controller-source-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file")
 raw=path.read_bytes();b=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole source bytes")
 return raw
def dump(name,value):
 with(O/name).open("xb")as stream:stream.write((json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure interpreter")
 need(not O.exists(),"fresh source-only output");O.mkdir();start=time.monotonic()
 try:
  raw=read(SCRIPT,SCRIPT_SHA);derivation=json.loads(read(DERIVATION,DERIVATION_SHA));old=read(derivation["original_path"],derivation["original_sha256"])
  need(old==derivation["original_complete_text"].encode()and len(old)==derivation["original_bytes"],"entire actual predecessor controller")
  forward=old
  for e in derivation["edits"]:
   need(forward.count(e["before"].encode())==e["count"],"forward whole edit");forward=forward.replace(e["before"].encode(),e["after"].encode())
  need(forward==raw,"complete forward controller derivation")
  restored=raw
  for e in reversed(derivation["edits"]):
   need(restored.count(e["after"].encode())==e["count"],"inverse whole edit");restored=restored.replace(e["after"].encode(),e["before"].encode())
  need(restored==old,"whole predecessor inverse")
  prior_ast=ast.parse(old);new_ast=ast.parse(raw)
  prior={n.name:n for n in prior_ast.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
  current={n.name:n for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
  helpers=["need","sha","meta","read","encoded","write","load","tool","authority"]
  for name in helpers:need(ast.dump(prior[name],include_attributes=False)==ast.dump(current[name],include_attributes=False),"unchanged complete controller helper "+name)
  need(set(current)-set(prior)=={"source_admission"},"one explicit fresh composition admission")
  module=type(sys)("singleton1433_readonly_cold_preflight");module.__file__=str(SCRIPT);sys.modules[module.__name__]=module
  exec(compile(raw,str(SCRIPT),"exec",dont_inherit=True,optimize=0),module.__dict__)
  need(not module.O.exists()and not module.PD.exists()and not module.D.exists(),"cold outputs absent and not claimed started")
  report,proof,contract=module.source_admission()
  builder=module.load(module.T/"tensor_rankn_unified1396_v2/build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","singleton1433_cold_preflight_original_build")
  manifest=json.loads(module.read(module.S/"partition/manifest.json",module.MANIFEST_SHA))
  runtime,units,summary=builder.check_sources(manifest,module.S/"partition",module.read)
  need(sha(runtime)==module.SOURCE and summary["functions"]==summary["complete_core_bodies_matched"]==1433 and len(units)==27,"all1433 functions and27 actual units")
  need(builder.LIMITS==contract["unit_limits"]==report["fixed_limits"],"entire fixed compiler/link/stack limit dictionary")
  old_authority=json.loads(module.read(B/"rankn152-singleton-copy-draft-v1/own-cold-v3/actual-authority-raw-v1.json","c57228de64927a2f47b39c06484f477f939dbdfdc2169beea4fee0320ff90d33"))
  request=old_authority["launch_request"]
  need(request["timeout_seconds"]==3600 and request["cpu_quota_percent"]==200 and request["memory_max_bytes"]==4294967296,"actual predecessor outer budget")
  need(b"deadline=started+3600"in raw and b"timeout=remaining"in raw,"same aggregate deadline and child remaining budget")
  for path,row in list(module.WATCH.items()):module.read(path,row["sha256"])
  need(not module.O.exists()and not module.PD.exists()and not module.D.exists(),"no cold output created")
  dump("input-inventory.json",module.WATCH)
  result=dict(status="PASS_SINGLETON1433_OWN_COLD_CONTROLLER_SOURCE_ONLY",controller_sha256=SCRIPT_SHA,derivation_sha256=DERIVATION_SHA,whole_original_controller_inverse=True,complete_controller_edits=len(derivation["edits"]),unchanged_complete_helpers=helpers,actual_source_job=module.SOURCE_JOB,source_sha256=module.SOURCE,project_sha256=module.PROJECT_SHA,source_contract_sha256=module.CONTRACT_SHA,source_inputs=len(proof["inputs"]),complete_input_files=len(module.WATCH),functions=1433,units=27,source_only_refusals_preserved=report["source_identity_refusals"],outer_timeout_seconds=3600,cpu_quota_percent=200,memory_max_bytes=4294967296,tool_timeout_seconds=120,all_original_limits_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False,behavior_qualification_transferred=False,seconds=time.monotonic()-start)
  dump("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump("failure.json",dict(status="FAIL_SOURCE_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False));raise
if __name__=="__main__":main()
