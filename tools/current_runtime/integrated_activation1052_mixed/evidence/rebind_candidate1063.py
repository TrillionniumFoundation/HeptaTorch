#!/usr/bin/env python3
"""Explicit candidate identity rebinding with complete frozen mixed-gate byte inverse."""
import argparse,hashlib,json,re,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent
ROOT=ORIGINAL.parents[2]
FROZEN_CONTRACT="d010f8dc3ebc94f24bd29c5220e863126d4485a25123b15957e590b5ade1a918"
ORIGINAL_SOURCE="6abb11134d21eb8ebb688c8920d2daeda0df9259678d63b5acb8482e6c8c50bf"
ORIGINAL_NATIVE="4b82f963efe2ea5ce08475de080c940f1c7ede0a96edf29ec62b3718c373e768"
ORIGINAL_PROJECT="80f16272ee0e102b85104f637447f715e744647fa68dec3930f5785d9ad0c3aa"
ORIGINAL_CANDIDATE_CONTRACT="1cabec0300948c3b5cb91b2dd8b9e1349612a7179a8ec8707511e27caa9b23ec"
IMMUTABLE=("cases.py","gate.py","oracle-contract.json","probe_reference.py")
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 before=path.lstat();need(path.is_file() and not path.is_symlink() and before.st_nlink==1,"regular single-link complete source")
 raw=path.read_bytes();after=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(before)==key(after) and len(raw)==before.st_size,"source stable during complete read")
 need(expected is None or sha(raw)==expected,"complete fixed source SHA256: "+str(path))
 return raw
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def frozen():
 raw=read(ORIGINAL/"source-contract.json",FROZEN_CONTRACT);contract=json.loads(raw)
 return {name:read(ORIGINAL/name,digest) for name,digest in contract["inputs"].items()}
def identity(a):
 value={key:getattr(a,key) for key in ("candidate_directory","source_sha256","native_sha256","project_sha256","contract_sha256","functions")}
 candidate=Path(value["candidate_directory"]).resolve(strict=True)
 need(candidate.parent==ROOT/"tools/current_runtime" and (re.fullmatch(r"integrated_activation1052(?:_ownership[A-Za-z_0-9]*)?",candidate.name) or candidate.name == "integrated_activation1063"),"one explicit native ownership candidate directory")
 value["candidate_directory"]=str(candidate)
 for key in ("source_sha256","native_sha256","project_sha256","contract_sha256"):
  need(re.fullmatch("[0-9a-f]{64}",value[key]) is not None,"complete external candidate SHA")
 need(type(value["functions"]) is int and value["functions"]>=1052,"explicit complete candidate function count")
 read(candidate/"project.py",value["project_sha256"])
 contract=json.loads(read(candidate/"source-contract.json",value["contract_sha256"]))
 need(contract["source_sha256"]==value["source_sha256"] and contract["functions"]==value["functions"],"exact declared whole-source candidate")
 return value
def derive(inputs,value):
 count=str(value["functions"]);directory=Path(value["candidate_directory"]).name
 plans={
 "qualify.py":[
  ('SOURCE = "'+ORIGINAL_SOURCE+'"','SOURCE = "'+value["source_sha256"]+'"'),
  ("FUNCTIONS = 1052","FUNCTIONS = "+count),
  ('CANDIDATE_PROJECT = "'+ORIGINAL_PROJECT+'"','CANDIDATE_PROJECT = "'+value["project_sha256"]+'"'),
  ('CANDIDATE_CONTRACT = "'+ORIGINAL_CANDIDATE_CONTRACT+'"','CANDIDATE_CONTRACT = "'+value["contract_sha256"]+'"'),
  ('candidate_path = HERE.parent / "integrated_activation1052"','candidate_path = HERE.parent / "'+directory+'"')],
 "read_record.py":[
  ('SOURCE = "'+ORIGINAL_SOURCE+'"','SOURCE = "'+value["source_sha256"]+'"'),
  ('NATIVE = "'+ORIGINAL_NATIVE+'"','NATIVE = "'+value["native_sha256"]+'"'),
  ('and report["functions"] == 1052 and report["cases"] == 1092','and report["functions"] == '+count+' and report["cases"] == 1092'),
  ('and own["candidate_functions"] == 1052','and own["candidate_functions"] == '+count),
  ('candidate = HERE.parent / "integrated_activation1052"','candidate = HERE.parent / "'+directory+'"'),
  ('and profile["functions"] == 1052 and physical["profile"] == profile','and profile["functions"] == '+count+' and physical["profile"] == profile'),
  ('source_sha256=SOURCE, native_sha256=NATIVE, functions=1052,','source_sha256=SOURCE, native_sha256=NATIVE, functions='+count+',')],
 "seal.py":[
  ('"probe_reference.py", "seal.py", "oracle-contract.json")','"probe_reference.py", "seal.py", "oracle-contract.json", "candidate-derivation.json")'),
  ('candidate = HERE.parent / "integrated_activation1052"','candidate = HERE.parent / "'+directory+'"'),
  ('or count != 1052:','or count != '+count+':')]
 }
 output={};records={}
 for name,before_raw in sorted(inputs.items()):
  after=before_raw;edits=[]
  for old,new in plans.get(name,()):
   b,a=old.encode(),new.encode()
   need(after.count(b)==1,"one exact declared candidate identity site: "+name+" "+old)
   if a!=b:
    after=after.replace(b,a,1);edits.append(dict(before=old,after=new))
  restored=after
  for edit in reversed(edits):
   a,b=edit["after"].encode(),edit["before"].encode()
   need(restored.count(a)==1,"unambiguous complete inverse site")
   restored=restored.replace(a,b,1)
  need(restored==before_raw,"complete original file byte inverse: "+name)
  if name in IMMUTABLE:need(after==before_raw,"all cases/observer/native predicates/comparison contract byte-identical")
  if name.endswith(".py"):compile(after,str(ORIGINAL/name),"exec",dont_inherit=True,optimize=0)
  output[name]=after
  records[name]=dict(original_sha256=sha(before_raw),derived_sha256=sha(after),
   original_bytes=len(before_raw),derived_bytes=len(after),original_utf8=before_raw.decode(),identity_edits=edits)
 return output,records
def verify(output,proof_sha=None):
 proof_raw=read(output/"candidate-derivation.json",proof_sha);proof=json.loads(proof_raw)
 need(proof["schema"]=="heptatorch.mixed1092.candidate-identity-derivative.v1"
  and proof["frozen_source_contract_sha256"]==FROZEN_CONTRACT,"fixed original qualification source contract")
 need(proof["generator_source_sha256"]==sha(read(Path(__file__).resolve())),"exact declared derivation program")
 current=identity(argparse.Namespace(**proof["candidate"]))
 need(current==proof["candidate"],"exact immutable current candidate identity")
 inputs=frozen();expected,records=derive(inputs,current)
 need(records==proof["source_inverse"],"all and only the explicit source-identity edits")
 for name,raw in expected.items():need(read(output/name,sha(raw))==raw,"complete derived source equality")
 contract=json.loads(read(output/"source-contract.json"))
 wanted={name:sha(raw) for name,raw in expected.items()};wanted["candidate-derivation.json"]=sha(proof_raw)
 need(contract["inputs"]==wanted and contract["cases"]==1092
  and contract["candidate_source_sha256"]==current["source_sha256"]
  and contract["candidate_functions"]==current["functions"]
  and contract["candidate_project_sha256"]==current["project_sha256"]
  and contract["candidate_contract_sha256"]==current["contract_sha256"],"actual sealer binds full derivation evidence and exact candidate")
 result=dict(status="PASS_SOURCE_IDENTITY_DERIVATION_ONLY",output=str(output),
  source_contract_sha256=sha(read(output/"source-contract.json")),derivation_sha256=sha(proof_raw),
  original_source_contract_sha256=FROZEN_CONTRACT,source_sha256=current["source_sha256"],
  native_sha256=current["native_sha256"],functions=current["functions"],cases=1092,
  all_frozen_cases_observer_native_predicates_and_oracle_comparison_contract_byte_identical=True,
  complete_producer_reader_and_sealer_byte_inverse=True,
  numerical_qualification_transferred=False,native_execution_performed=False,full_pytorch_rewrite_complete=False)
 return result
def main():
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
  and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and not sys.flags.optimize and "torch" not in sys.modules,"isolated source-only CPython3.12 -I -S -B")
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--verify",action="store_true")
 parser.add_argument("--output",type=Path,required=True)
 parser.add_argument("--expected-derivation-sha256")
 for name in ("candidate-directory","source-sha256","native-sha256","project-sha256","contract-sha256"):
  parser.add_argument("--"+name)
 parser.add_argument("--functions",type=int)
 args=parser.parse_args();output=args.output.absolute()
 need(output.resolve()==output and output.parent==ROOT/"tools/current_runtime"
  and re.fullmatch(r"integrated_activation1052_mixed_ownership[A-Za-z_0-9]*",output.name),
  "fresh canonical independent mixed ownership gate directory")
 if args.verify:
  need(output.is_dir(),"existing derivative directory")
  print(json.dumps(verify(output,args.expected_derivation_sha256),sort_keys=True));return
 value=identity(args);inputs=frozen();files,records=derive(inputs,value)
 need(not output.exists(),"never replace an existing frozen qualification")
 output.mkdir()
 proof=dict(schema="heptatorch.mixed1092.candidate-identity-derivative.v1",
  candidate=value,frozen_source_contract_sha256=FROZEN_CONTRACT,
  generator_source_sha256=sha(read(Path(__file__).resolve())),source_inverse=records,
  native_execution_performed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 for name,raw in files.items():
  with (output/name).open("xb") as f:f.write(raw)
 with (output/"candidate-derivation.json").open("xb") as f:f.write(data(proof))
 with (output/"README.md").open("w") as f:
  f.write("# Unchanged mixed1092 qualification on the ownership successor\n\n")
  f.write("This directory changes only the complete candidate identity, its physical image identity and the explicit derivation evidence admission. All 1,092 cases, all Torch observers, native graph predicates, numeric comparisons, alias relationships, release and rollback assertions remain byte-identical to the frozen mixed1052 gate.\n\n")
  f.write("Candidate source: "+value["source_sha256"]+"; functions: "+str(value["functions"])+".\n\n")
  f.write("The complete original producer, reader and sealer bytes and each reversible identity edit are embedded in candidate-derivation.json. The original failed execution remains in mixed1052/strict-v1 and its independently checked lossless archive. Source derivation alone grants no native qualification.\n")
 result=subprocess.run([sys.executable,"-I","-S","-B",str(output/"seal.py")],capture_output=True,text=True)
 with (output/"derivation-seal-process.json").open("xb") as f:f.write(data(dict(argv=result.args,exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr)))
 need(result.returncode==0,"actual source sealer must finish successfully")
 result=verify(output)
 with (output/"derivation-verification.json").open("xb") as f:f.write(data(result))
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
