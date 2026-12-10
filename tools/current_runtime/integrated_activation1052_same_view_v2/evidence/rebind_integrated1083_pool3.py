#!/usr/bin/env python3
"""Explicit same-view24 identity derivative for one fixed integrated1083 native pair."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent
ROOT=ORIGINAL.parents[2]
ORIGINAL_CONTRACT="1e030785922d4b3543e9bf7d7146aa69b1bea1738764af0b5f393d2e736d5ce3"
GATE="9f840e6d83da571f25c7625dc7564809ae1fe92e6ac4dcd885dbba42c5cf18b0"
PLANS=json.loads("{\"qualify.py\":[{\"before\":\"    main_gate = load(candidate / \\\"qualify_main.py\\\", \\\"same_view_actual_component_admission\\\", entry[\\\"qualifier_sha256\\\"])\",\"after\":\"    admission = ROOT / entry[\\\"admission_directory\\\"]\\n    need(admission.parent == HERE.parent and admission.name == \\\"integrated_activation1052_mixed_ownership1083\\\",\\n         \\\"one exact unchanged mixed1092 admission derivative for the shared1083 native\\\")\\n    need(sha((admission / \\\"source-contract.json\\\").read_bytes()) == entry[\\\"admission_contract_sha256\\\"],\\n         \\\"complete explicit mixed1092 admission source contract\\\")\\n    main_gate = load(admission / \\\"qualify.py\\\", \\\"same_view_actual_component_admission\\\", entry[\\\"qualifier_sha256\\\"])\",\"count\":1},{\"before\":\"    state = main_gate.admit(args)\",\"after\":\"    admission_args = argparse.Namespace(**vars(args))\\n    admission_args.expected_source_contract_sha256 = entry[\\\"admission_contract_sha256\\\"]\\n    state = main_gate.admit(admission_args)\",\"count\":1}],\"seal.py\":[{\"before\":\"INPUTS=(\\\"gate.py\\\",\\\"qualify.py\\\",\\\"registry.json\\\",\\\"seal.py\\\",\\\"run.py\\\",\\\"source-derivation.json\\\")\",\"after\":\"INPUTS=(\\\"gate.py\\\",\\\"qualify.py\\\",\\\"registry.json\\\",\\\"seal.py\\\",\\\"run.py\\\",\\\"source-derivation.json\\\",\\\"parent-source-derivation.json\\\",\\\"identity-adapter.py\\\")\",\"count\":1},{\"before\":\"proof[\\\"original_contract_sha256\\\"]==\\\"b6ff413c3034373fe36998be673ab915208efd1e15a06f61ef078d0d69e0fc82\\\"\",\"after\":\"proof[\\\"original_contract_sha256\\\"]==\\\"1e030785922d4b3543e9bf7d7146aa69b1bea1738764af0b5f393d2e736d5ce3\\\"\",\"count\":1},{\"before\":\"original=HERE.with_name(\\\"integrated_activation1052_same_view\\\")\",\"after\":\"original=HERE.with_name(\\\"integrated_activation1052_same_view_v2\\\")\",\"count\":1},{\"before\":\" for name,row in proof[\\\"members\\\"].items():\",\"after\":\" need((HERE/\\\"parent-source-derivation.json\\\").read_bytes()==(original/\\\"source-derivation.json\\\").read_bytes(),\\\"unchanged complete original observer-fix inverse\\\")\\n need(sha((HERE/\\\"identity-adapter.py\\\").read_bytes())==proof[\\\"generator_source_sha256\\\"],\\\"complete declared same-view identity adapter\\\")\\n for name,row in proof[\\\"members\\\"].items():\",\"count\":1},{\"before\":\"  for filename,key in ((\\\"source-contract.json\\\",\\\"contract_sha256\\\"),(\\\"project.py\\\",\\\"project_sha256\\\"),(\\\"qualify_main.py\\\",\\\"qualifier_sha256\\\")):\",\"after\":\"  for filename,key in ((\\\"source-contract.json\\\",\\\"contract_sha256\\\"),(\\\"project.py\\\",\\\"project_sha256\\\")):\",\"count\":1},{\"before\":\"  contract=json.loads((source/\\\"source-contract.json\\\").read_bytes())\",\"after\":\"  admission=ROOT/row[\\\"admission_directory\\\"]\\n  need(admission.parent==HERE.parent and admission.name==\\\"integrated_activation1052_mixed_ownership1083\\\",\\\"exact unchanged mixed1092 admission\\\")\\n  need(sha((admission/\\\"source-contract.json\\\").read_bytes())==row[\\\"admission_contract_sha256\\\"]\\n       and sha((admission/\\\"qualify.py\\\").read_bytes())==row[\\\"qualifier_sha256\\\"],\\\"complete shared-candidate admission inputs\\\")\\n  mixed=json.loads((admission/\\\"source-contract.json\\\").read_bytes())\\n  need(mixed[\\\"candidate_source_sha256\\\"]==row[\\\"source_sha256\\\"]\\n       and mixed[\\\"candidate_functions\\\"]==row[\\\"functions\\\"]\\n       and mixed[\\\"candidate_project_sha256\\\"]==row[\\\"project_sha256\\\"]\\n       and mixed[\\\"candidate_contract_sha256\\\"]==row[\\\"contract_sha256\\\"],\\\"full same candidate identity\\\")\\n  contract=json.loads((source/\\\"source-contract.json\\\").read_bytes())\",\"count\":1},{\"before\":\" for name,row in registry[\\\"candidates\\\"].items():\",\"after\":\" need(len({json.dumps(row,sort_keys=True) for row in registry[\\\"candidates\\\"].values()})==1\\n      and next(iter(registry[\\\"candidates\\\"].values()))[\\\"directory\\\"]==\\\"tools/current_runtime/integrated_activation1083\\\",\\n      \\\"all four operators target the same fixed1083 source and image pair\\\")\\n for name,row in registry[\\\"candidates\\\"].items():\",\"count\":1}],\"run.py\":[{\"before\":\"POOL=ROOT.parent/\\\"native-activation-oracle-v1\\\"\",\"after\":\"POOL=ROOT.parent/\\\"parallel-v3\\\"\",\"count\":1}]}")
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link declared source")
 raw=path.read_bytes();b=path.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
      and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable declared bytes")
 return raw
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated
      and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
      and "torch" not in sys.modules,"source-only fresh isolated CPython3.12")
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("candidate-directory","mixed-directory","build","second-build","output"):
  parser.add_argument("--"+name,required=True,type=lambda x:Path(x).absolute())
 for name in ("source-sha256","native-sha256","project-sha256","contract-sha256",
              "mixed-contract-sha256","first-build-sha256","second-build-sha256","expected-generator-sha256"):
  parser.add_argument("--"+name,required=True)
 args=parser.parse_args()
 this=read(Path(__file__).resolve(),args.expected_generator_sha256)
 need(args.candidate_directory==ROOT/"tools/current_runtime/integrated_activation1083"
      and args.mixed_directory==ROOT/"tools/current_runtime/integrated_activation1052_mixed_ownership1083"
      and args.output==ROOT/"tools/current_runtime/integrated_activation1083_same_view",
      "only the exact declared integrated1083 candidate, mixed admission and fresh same-view derivative")
 need(not args.output.exists(),"never overwrite a frozen same-view derivative")
 for path in (args.candidate_directory,args.mixed_directory,args.build,args.second_build):
  need(path.resolve(strict=True)==path and path.is_dir(),"canonical exact actual candidate/build directory")
 read(args.candidate_directory/"project.py",args.project_sha256)
 candidate=json.loads(read(args.candidate_directory/"source-contract.json",args.contract_sha256))
 need(candidate["source_sha256"]==args.source_sha256 and candidate["functions"]==1083,"exact native1083 candidate")
 mixed=json.loads(read(args.mixed_directory/"source-contract.json",args.mixed_contract_sha256))
 need(mixed["candidate_source_sha256"]==args.source_sha256 and mixed["candidate_functions"]==1083
      and mixed["candidate_project_sha256"]==args.project_sha256
      and mixed["candidate_contract_sha256"]==args.contract_sha256,"complete same native identity in the unchanged mixed admission")
 for name,pin in mixed["inputs"].items():read(args.mixed_directory/name,pin)
 for path,pin in ((args.build,args.first_build_sha256),(args.second_build,args.second_build_sha256)):
  read(path/"build.json",pin);read(path/"heptatorch",args.native_sha256);read(path/"runtime.hepta",args.source_sha256)
 original_contract_raw=read(ORIGINAL/"source-contract.json",ORIGINAL_CONTRACT)
 own=json.loads(original_contract_raw)
 original={name:read(ORIGINAL/name,pin) for name,pin in own["inputs"].items()}
 need(sha(original["gate.py"])==GATE,"entire original24 observer and native predicates frozen")
 entry=dict(directory="tools/current_runtime/integrated_activation1083",source_sha256=args.source_sha256,
 native_sha256=args.native_sha256,project_sha256=args.project_sha256,contract_sha256=args.contract_sha256,
 functions=1083,build=str(args.build),second_build=str(args.second_build),
 first_build_sha256=args.first_build_sha256,second_build_sha256=args.second_build_sha256,
 admission_directory="tools/current_runtime/integrated_activation1052_mixed_ownership1083",
 admission_contract_sha256=args.mixed_contract_sha256,qualifier_sha256=mixed["inputs"]["qualify.py"])
 registry=json.loads(original["registry.json"])
 need(set(registry["candidates"])=={"mish","softsign","tanhshrink","logsigmoid"},"all four original operators")
 registry["candidates"]={name:dict(entry) for name in registry["candidates"]}
 files={};members={}
 for name in ("gate.py","qualify.py","registry.json","seal.py","run.py"):
  before=original[name].decode()
  changes=PLANS.get(name,[])
  if name=="registry.json":changes=[dict(before=before,after=data(registry).decode(),count=1)]
  text=before
  for change in changes:
   need(text.count(change["before"])==change["count"],"one exact declared identity/admission site")
   text=text.replace(change["before"],change["after"])
  restored=text
  for change in reversed(changes):
   need(restored.count(change["after"])==change["count"],"unique complete original source inverse")
   restored=restored.replace(change["after"],change["before"])
  need(restored==before,"complete original same-view source bytes restored")
  if name=="gate.py":need(text==before,"whole original gate, observers and cases unchanged")
  if name.endswith(".py"):compile(text,str(args.output/name),"exec",dont_inherit=True,optimize=0)
  files[name]=text.encode()
  members[name]=dict(original_sha256=sha(original[name]),derived_sha256=sha(files[name]),
                    original_utf8=before,changes=changes)
 proof=dict(schema="heptatorch.same-view24.single-integrated1083-identity-derivation.v1",
  original_contract_sha256=ORIGINAL_CONTRACT,original_contract_utf8=original_contract_raw.decode(),
  generator_source_sha256=sha(this),members=members,single_candidate=entry,
  all_original24_observers_numeric_metadata_alias_and_Owner_predicates_byte_identical=True,
  complete_original_producer_sealer_registry_byte_inverse=True,
  native_executed=False,Torch_executed=False,native_qualification_transferred=False)
 files["source-derivation.json"]=data(proof)
 files["parent-source-derivation.json"]=original["source-derivation.json"]
 files["identity-adapter.py"]=this
 files["README.md"]=("# Same-view24 on one integrated1083 native\n\nAll four original operators use the same source, two cold-build receipts and native image. The entire original24 gate and observer bytes are unchanged. This derivative changes candidate identity and reuses the unchanged mixed1092 producer admission to check the complete source inverse, both physical cold builds and original strict reference custody. Full source inverses preserve both earlier diagnostics and the explicit Owner-bytes observer fix. Source binding alone grants no numerical or lifecycle qualification.\n").encode()
 args.output.mkdir()
 for name,raw in files.items():
  with (args.output/name).open("xb") as stream:stream.write(raw)
 result=subprocess.run([sys.executable,"-I","-S","-B",str(args.output/"seal.py")],capture_output=True,text=True)
 (args.output/"identity-seal-process.json").write_bytes(data(dict(argv=result.args,exit_code=result.returncode,
   stdout=result.stdout,stderr=result.stderr)))
 need(result.returncode==0,"actual explicit shared-candidate same-view source sealer")
 sealed=json.loads(read(args.output/"source-contract.json"))
 need(sealed["generated_cases_sha256"]==own["generated_cases_sha256"] and sealed["total_cases"]==24
      and sealed["inputs"]["gate.py"]==GATE,"all original24 fixtures and entire predicate source byte-identical")
 need(set(sealed["inputs"])==set(files)-{"README.md"},"all explicit same-view input files bound")
 report=dict(status="PASS_SHARED1083_SAME_VIEW_SOURCE_BINDING_ONLY",output=str(args.output),
 source_contract_sha256=sha(read(args.output/"source-contract.json")),candidate=entry,
 gate_sha256=GATE,complete_original_source_byte_inverse=True,cases=24,
 native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 (args.output/"identity-derivation-verification.json").write_bytes(data(report))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
