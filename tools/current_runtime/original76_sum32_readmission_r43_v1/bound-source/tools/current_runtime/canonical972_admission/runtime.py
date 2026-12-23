#!/usr/bin/env python3
"""Physically admit the actual972 build and separately prove its historical source ancestry."""
import argparse,hashlib,importlib.util,json,re,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
BUILD="15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768"
FUNCTIONS=972
UNITS=21
ORIGINAL_QUALIFICATION="435d63c7e951827c110df54d999d9ee03fc018948a24f0295392de265c3292b0"
ORIGINAL_RUNTIME="faada9b76a78d3425960b7efdaea73f5d1757774047b43dfd2b0bc25beee2233"
ANCESTOR933="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"

def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
class Inputs:
 def __init__(self):self.records={}
 def bind(self,path,expected=None):
  path=Path(path).absolute()
  need(path.resolve(strict=True)==path and not path.is_symlink(),"canonical physical input: "+str(path))
  a=path.lstat();need(stat.S_ISREG(a.st_mode),"regular input: "+str(path))
  raw=path.read_bytes();b=path.lstat()
  key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(key(a)==key(b),"input changed while reading: "+str(path))
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
  need(expected is None or row["sha256"]==expected,"expected input SHA256: "+str(path))
  need(str(path) not in self.records or self.records[str(path)]==row,"input changed within admission: "+str(path))
  self.records[str(path)]=row
  return raw
 def recheck(self):
  for path,row in list(self.records.items()):
   raw=self.bind(Path(path),row["sha256"])
   need(len(raw)==row["bytes"],"complete stable input bytes")
  return True
def load(path,name,bind,expected=None):
 raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m

def configuration(bind):
 need(not sys.flags.optimize,"source and build assertions remain enabled")
 raw=bind(HERE/"admission-contract.json");c=json.loads(raw)
 need(c["schema"]=="heptatorch.canonical972.actual-admission.v1"
  and (c["source_sha256"],c["native_sha256"],c["build_sha256"],c["functions"],c["units"])==
      (SOURCE,IMAGE,BUILD,FUNCTIONS,UNITS),"explicit actual972 source/image/build/21 objects")
 need(c["native_execution_performed_by_preparation"] is False
  and c["numerical_qualification_transferred"] is False,"source-only admission scope")
 for name,row in c["local_inputs"].items():
  need(Path(name).name==name,"ordinary admission filename")
  data=bind(HERE/name,row["sha256"]);need(len(data)==row["bytes"],"complete local admission source")
 need(c["original_qualification_sha256"]==ORIGINAL_QUALIFICATION
  and c["original_runtime_sha256"]==ORIGINAL_RUNTIME,"exact frozen C6 source readers")
 return c
def profile(bind):
 c=configuration(bind)
 value=json.loads(bind(HERE/"actual-profile.json",c["actual_profile_sha256"]))
 need((value["source_sha256"],value["native_sha256"],value["build_sha256"],value["functions"],value["units"])==
      (SOURCE,IMAGE,BUILD,FUNCTIONS,UNITS),"profile describes the actual972 build")
 return value
def verify_reader_derivation(bind):
 c=configuration(bind);p=profile(bind)
 original=bind(HERE/"qualification-original933.py",ORIGINAL_QUALIFICATION)
 derived=bind(HERE/"qualification.py",c["derived_qualification_sha256"])
 proof=json.loads(bind(HERE/"qualification-derivation.json",c["qualification_derivation_sha256"]))
 old_profile=json.loads(bind(Path(c["ancestor_profile"]),c["ancestor_profile_sha256"]))
 expected=[
 ("ROOT = Path(__file__).resolve().parents[2]","ROOT = Path(__file__).resolve().parents[3]"),
 ("PROFILE_PATH = Path("+repr(old_profile["source_manifest"])+")",
  "PROFILE_PATH = Path("+repr(p["source_manifest"])+")"),
 ("IMAGE = "+repr(old_profile["native_sha256"]),"IMAGE = "+repr(IMAGE)),
 (repr(dict(sorted(old_profile["object_sha256"].items()))),repr(dict(sorted(p["object_sha256"].items()))))]
 need(proof["schema"]=="heptatorch.canonical972.build-reader-derivation.v1"
  and proof["source_qualification_sha256"]==ORIGINAL_QUALIFICATION
  and proof["derived_qualification_sha256"]==sha(derived)
  and proof["unique_replacement_sites"]==4,"four explicit build identity sites")
 transformed=original
 for row,(before,after) in zip(proof["replacements"],expected):
  need(row==dict(before=before,after=after,expected_count=1),"only the declared actual build metadata replacements")
  a,b=before.encode(),after.encode()
  need(transformed.count(a)==1,"one original reader metadata anchor")
  transformed=transformed.replace(a,b,1)
 need(len(proof["replacements"])==4 and transformed==derived,"complete derived cold-build reader")
 restored=derived
 for before,after in reversed(expected):
  a,b=before.encode(),after.encode()
  need(restored.count(b)==1,"one inverse build reader anchor")
  restored=restored.replace(b,a,1)
 need(restored==original and proof["whole_file_inverse_exact"] is True,"whole original reader byte inverse")
 return proof

def bind_actual_build(directory,inputs):
 c=configuration(inputs.bind);p=profile(inputs.bind);derivation=verify_reader_derivation(inputs.bind)
 need(Path(directory).resolve(strict=True)==Path(p["build_directory"]),"the declared actual972 build directory")
 reader=load(HERE/"qualification.py","canonical972_actual_complete_cold_build",inputs.bind,c["derived_qualification_sha256"])
 need((reader.SOURCE,reader.IMAGE,reader.FUNCTIONS,reader.UNITS)==(SOURCE,IMAGE,FUNCTIONS,UNITS),
      "actual972 reader never adopts historical933 identity")
 built=reader.admit_build(Path(directory),inputs.bind,BUILD)
 need(len(built["units"])==UNITS and len(built["processes"])==UNITS+1,"complete21 objects and22 real tool processes")
 return built,derivation

def source_ancestry(actual_source,inputs):
 c=configuration(inputs.bind);p=profile(inputs.bind)
 need(sha(actual_source)==SOURCE,"actual972 aggregate")
 integration_path=ROOT/"tools/current_runtime/canonical972_integration/project.py"
 integration=load(integration_path,"canonical972_complete_component_source",inputs.bind,c["integration_project_sha256"])
 inputs.bind(integration_path.parent/"source-contract.json",c["integration_contract_sha256"])
 closure=integration.input_inventory()
 for path,digest in closure.items():inputs.bind(Path(path),digest)
 parent=inputs.bind(Path(c["fixed858_source"]),c["fixed858_sha256"])
 source_proof=integration.verify(parent,actual_source)
 need(source_proof["source_sha256"]==SOURCE and source_proof["functions"]==FUNCTIONS
  and source_proof["complete_fixed858_to972_source_chain_verified"] is True,"whole actual972 component source chain")
 ancestor=inputs.bind(Path(c["ancestor933_source"]),ANCESTOR933)
 need(integration.recover_933(ancestor,actual_source)==ancestor,"exact972-to933 source inverse")
 original_runtime=load(Path(c["ancestor_runtime"]),"canonical972_explicit_historical933_runtime",
                       inputs.bind,ORIGINAL_RUNTIME)
 inputs.bind(Path(c["ancestor_run_config"]),c["ancestor_run_config_sha256"])
 canonical,old_proof=original_runtime.restore_canonical(ancestor,inputs.bind)
 need(sha(canonical)==c["canonical800_sha256"],"complete original canonical800 source")
 need(closure==integration.input_inventory(),"all393 integration inputs remain exact")
 return canonical,dict(
  schema="heptatorch.canonical972.explicit-source-ancestry.v1",
  status="PASS_SOURCE_ANCESTRY_ONLY",actual_source_sha256=SOURCE,actual_functions=FUNCTIONS,
  actual_native_sha256=IMAGE,actual_build_sha256=BUILD,actual_units=UNITS,
  ancestor933_source_sha256=ANCESTOR933,canonical800_source_sha256=sha(canonical),
  actual972_component_inverse=source_proof,historical933_to800_inverse=old_proof,
  historical_proof_subject="recovered original933 source bytes only; never the actual972 build",
  whole_actual972_to_original800_source_chain_verified=True,
  historical_native_PASS_transferred=False,numerical_qualification_transferred=False)
def unchanged_native_functions(names,bind):
 inputs=Inputs()
 # A caller's actual input reader is also exercised for every physical input.
 original_bind=inputs.bind
 def both(path,expected=None):
  actual=original_bind(path,expected);need(bind(path,expected)==actual,"caller and actual input reader agree")
  return actual
 inputs.bind=both
 p=profile(inputs.bind);actual=inputs.bind(Path(p["build_directory"])/"runtime.hepta",SOURCE)
 canonical,inverse=source_ancestry(actual,inputs)
 pattern=rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n"
 old={m[1].decode():m[0] for m in re.finditer(pattern,canonical,re.M|re.S)}
 new={m[1].decode():m[0] for m in re.finditer(pattern,actual,re.M|re.S)}
 names=sorted(set(names))
 need(names and all(n in old and n in new and old[n]==new[n] for n in names),
      "every requested body must remain exact in the actual972 image")
 return dict(actual972_source_inverse=inverse,unchanged_actual_body_sha256={n:sha(new[n]) for n in names},
 actual_source_sha256=SOURCE,canonical_source_sha256=sha(canonical),numerical_qualification_transferred=False)

def preflight(directory,output):
 inputs=Inputs();report=dict(schema="heptatorch.canonical972.actual-build-source-preflight.v1",
 status="FAIL",native_execution_performed=False,Torch_execution_performed=False,
 numerical_qualification_transferred=False,original_all35_source_gates_executed=False,
 original_all35_numerically_qualified=False,full_pytorch_rewrite_complete=False)
 try:
  built,reader_proof=bind_actual_build(directory,inputs)
  actual=inputs.bind(Path(directory)/"runtime.hepta",SOURCE)
  canonical,ancestry=source_ancestry(actual,inputs)
  need(inputs.recheck(),"all actual and historical physical input bytes unchanged")
  report.update(status="PASS_ACTUAL_BUILD_AND_SOURCE_ADMISSION_ONLY",source_sha256=SOURCE,
   native_sha256=IMAGE,actual_build_sha256=BUILD,functions=FUNCTIONS,units=UNITS,
   native_tool_processes=UNITS+1,build_reader_derivation=reader_proof,source_ancestry=ancestry,
   all_inputs_unchanged=True,actual21_objects_and22_tool_processes_rechecked=True,
   actual_link_request_and_stack_recomputed=True,canonical800_source_sha256=sha(canonical))
 except BaseException:
  import traceback
  report["error"]=traceback.format_exc()
 report["inputs"]=inputs.records
 output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
 with output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report.get(k) for k in ("status","source_sha256","native_sha256","functions","units","error")}),flush=True)
 return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--build-directory",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 report=preflight(a.build_directory,a.output)
 raise SystemExit(0 if report["status"]=="PASS_ACTUAL_BUILD_AND_SOURCE_ADMISSION_ONLY" else 1)
if __name__=="__main__":main()
