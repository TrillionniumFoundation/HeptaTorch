#!/usr/bin/env python3
"""Create-only installation of the independent axis36 qualifier and full inverse sources."""
import ast,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
N=T/"softmax_axis36_qualification_exact1247_v1";P=T/"softmin_f32_qualification_exact1247_v1"
O=B/"softmax-axis36-native-draft-v1/source-v1"
D=B/"continuation-inputs/softmax-axis36-native-source-draft-v2.json"
DPIN="1042e75304031f65ff54c00ef78fddfe5b6e382cabfb3e3328df8ea640b89936"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(0o600)
def dump(path,obj):write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
  "pure source installation only")
 O.mkdir(parents=True,exist_ok=False)
 try:
  raw=D.read_bytes();need(sha(raw)==DPIN,"whole checked draft identity")
  draft=json.loads(raw);files={name:body.encode()for name,body in draft["files"].items()}
  pcraw=(P/"source-contract.json").read_bytes()
  need(sha(pcraw)=="8bfad0829847cc58e0d2274faa1463fb728d317bcb6b3fe3756b9e21b0a58091","entire unchanged original17")
  parent=json.loads(pcraw)
  for name,pin in parent["local_inputs"].items():need(sha((P/name).read_bytes())==pin,"complete original17 byte identity")
  origins={"qualify.py":(P/"qualify.py","aca9f9eb64159322b25e0a4a5528a3bbdc0b32a265c0918d22cf0ad27a7e4056"),
   "read_record.py":(P/"read_record.py","01fa65f03c7ee502e13aba337e90a2303c328d5bd0c0f29861a3353c36941a53"),
   "common.py":(P/"common.py","555cd3bfce60f885b751c67f6e47582743e1b4f2f462b3de0f5edf1923c20bb0"),
   "native_session.py":(P/"native_session.py","c4f36a7f8cddeb3a80be7d3fb52b7b4c7fbab34d93abd8bbf888e02e7d190f6a"),
   "gate.py":(P/"gate.py","46817d733f2118de6ac0ea5336caa0b8ebfc4818cf755d15781f31283b84d9ff"),
   "axis-model.py":(B/"continuation-inputs/model-softmax-exact-fixed36-axis-v2.py","254a52d009679ea69c3668b69a7ad2aa7f84ce6f8c48f1ad8630c7bb189e0bf5")}
  for name,(path,pin)in origins.items():
   raw=path.read_bytes();need(sha(raw)==pin,"entire frozen framework origin "+name)
   files["framework-original/"+name]=raw
  for name,row in draft["derivations"].items():
   raw=files[name];need(sha(raw)==row["derived_sha256"],"complete derived framework")
   text=raw.decode()
   for edit in reversed(row["edits"]):
    need(text.count(edit["after"])==edit["count"],"complete inverse literal count")
    text=text.replace(edit["after"],edit["before"],edit["count"])
   original=Path(row["origin"]).read_bytes()
   need(text.encode()==original and sha(original)==row["original_sha256"],"entire original framework restored")
  for name in("common.py","native_session.py"):need(files[name]==files["framework-original/"+name],"whole original shared predicate copied")
  model=ast.parse(files["framework-original/axis-model.py"]);gate=ast.parse(files["gate.py"])
  original_graph=next(n for n in ast.walk(model)if isinstance(n,ast.FunctionDef)and n.name=="graph")
  actual_graph=next(n for n in gate.body if isinstance(n,ast.FunctionDef)and n.name=="graph")
  need(ast.dump(original_graph,include_attributes=False)==ast.dump(actual_graph,include_attributes=False),"whole original graph function AST")
  for name,raw in files.items():
   if name.endswith(".py"):compile(raw,str(N/name),"exec",dont_inherit=True,optimize=0)
  proof=dict(schema="heptatorch.softmax-axis36.complete-framework-inverse.v1",
   whole_file_changes=draft["derivations"],
   complete_copied_origins={name:dict(path=str(path),sha256=pin)for name,(path,pin)in origins.items()},
   original_graph_predicate_AST_unchanged=True,entire_original_native_Session_unchanged=True,
   original36_reference_unchanged=True,original1576_40_110_qualifier_unchanged=True,
   source_only=True,native_executed=False,compiler_executed=False)
  files["derivation.json"]=(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  need(not N.exists(),"one fresh independent module; no existing source edited")
  N.mkdir()
  for name,raw in files.items():write(N/name,raw)
  reference_inputs={};excluded=[]
  A=B/"softmax-normalization-axis-reference-v1"
  for path in sorted(A.rglob("*")):
   s=path.lstat()
   need(not path.is_symlink() and (stat.S_ISREG(s.st_mode)or stat.S_ISDIR(s.st_mode)),"regular reference capture")
   if not path.is_file():continue
   if path.name.startswith(".hepta-lock-"):
    need(s.st_size==0 and s.st_nlink==1 and not s.st_mode&0o111,"exact empty runtime lock metadata")
    excluded.append(str(path));continue
   raw=path.read_bytes();need(s.st_nlink==1,"complete ordinary reference snapshot")
   reference_inputs[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode))
  for name,pin in(("authoritative-terminal.json","4a5035a4ac86720737c071f7c9c95bf67ef269a18e6a210147707019c99c9343"),
   ("authoritative-output.json","7c23438a54370ac67be42cab0e4f4fc651dc89bb0ef5bb9ddba0e711a00ff34a")):
   path=B/"softmax-axis36-native-draft-v1/original-reference-authority-v1"/name
   raw=path.read_bytes();need(sha(raw)==pin,"whole actual original8db8 receipt")
   reference_inputs[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
  keys=("candidate_source_sha256","candidate_project_sha256","candidate_source_contract_sha256",
   "candidate_functions","bridge_directory","bridge_project_sha256","bridge_contract_sha256")
  contract={key:parent[key]for key in keys}
  contract.update(schema="heptatorch.softmax-axis36.native-and-pure-inputs.v1",
   local_inputs={name:sha(raw)for name,raw in sorted(files.items())},
   parent_contract_sha256=sha(pcraw),native_sha256=None,external_native_sha256_required=True,
   reference_inputs=reference_inputs,excluded_empty_reference_runtime_metadata=excluded,
   scope=dict(cases=36,softmax_cases=18,softmin_cases=18,differentiable_forwards=18,
    backward_cases=0,resource_cases=0,original_reference_job_id="1a264f5d2ec-10ced-8db8"),
   shared_sources=parent["shared_sources"],qualification_of_other_candidates_transferred=False,
   source_only=True)
  dump(N/"source-contract.json",contract);pin=sha((N/"source-contract.json").read_bytes())
  mpath=N/"source_controls.py";spec=importlib.util.spec_from_file_location("axis36_actual_source_controls",mpath)
  m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
  exec(compile(mpath.read_bytes(),str(mpath),"exec",dont_inherit=True,optimize=0),m.__dict__)
  from argparse import Namespace
  controls=m.run(Namespace(output=O/"controls",expected_contract_sha256=pin))
  report=dict(status="PASS_CREATED_AXIS36_SOURCE_AND_ORIGINAL_REFERENCE_ONLY",
   source_directory=str(N),source_sha256=contract["candidate_source_sha256"],functions=1247,
   source_contract_sha256=pin,local_files=len(files),
   files={name:dict(bytes=len(raw),sha256=sha(raw),physical_path=str(N/name))for name,raw in sorted(files.items())},
   controls_report_sha256=sha((O/"controls/report.json").read_bytes()),
   actual_source_refusals=controls["actual_source_refusals"],reference_files=len(reference_inputs),
   original17_unchanged=True,native_executed=False,Torch_executed=False,
   source800_not_rerun=True,source_only=True)
  dump(O/"report.json",report)
  print(json.dumps({key:report[key]for key in("status","source_contract_sha256","local_files","actual_source_refusals","reference_files")}),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_SOURCE_ONLY",traceback=traceback.format_exc(),native_executed=False))
  raise
if __name__=="__main__":main()
