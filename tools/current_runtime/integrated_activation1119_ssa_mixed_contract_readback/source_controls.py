#!/usr/bin/env python3
"""Exercise actual supplemental-reader contract predicates and whole-source inverse refusals."""
import argparse,ast,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)):raise AssertionError("isolated unoptimized CPython3.12")
 p=load(HERE/"prepare.py","mixed1083_contract_actual_derivation_controls")
 own=json.loads(p.read(HERE/"source-contract.json"));watched={HERE/name:p.read(HERE/name,pin) for name,pin in own["inputs"].items()}
 watched[HERE/"source-contract.json"]=p.read(HERE/"source-contract.json")
 original=p.read(p.ORIGINAL/"read_record.py",p.ORIGINAL_READER);current=watched[HERE/"read_record.py"]
 proof=p.verify_source(original,current);reader=load(HERE/"read_record.py","mixed1083_contract_actual_predicates")
 cases_raw=p.read(p.ORIGINAL/"cases.py",p.CASES);m=p.load_cases(cases_raw)
 oracle_raw=p.read(p.ORIGINAL/"oracle-contract.json",p.ORACLE);oracle=json.loads(oracle_raw)
 expected=p.expected_oracle_contract(m,cases_raw)
 tree=ast.parse(current);actual={}
 for node in ast.walk(tree):
  if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call):
   call=node.value
   if isinstance(call.func,ast.Name) and call.func.id=="need" and len(call.args)==2 and isinstance(call.args[1],ast.Constant):
    message=call.args[1].value
    if message in ("complete premeasurement input and comparison contract","all frozen case bytes, families and exact order"):
     p.need(message not in actual,"one actual production predicate");actual[message]=node
 p.need(len(actual)==2,"both complete original reader assertion expressions located")
 compiled={key:compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)],type_ignores=[])),
  str(HERE/"read_record.py")+":"+key,"exec",dont_inherit=True,optimize=0) for key,node in actual.items()}
 def oracle_check(value):
  scope=dict(need=reader.need,reader_bridge=p,contract=value,expected_contract=expected,FAMILIES=reader.FAMILIES)
  exec(compiled["complete premeasurement input and comparison contract"],scope)
 def cases_check(raw,value=oracle):
  p.require_original_cases(value,raw,m)
  scope=dict(need=reader.need,cases=json.loads(raw),cases_module=m,Counter=reader.Counter,FAMILIES=reader.FAMILIES)
  exec(compiled["all frozen case bytes, families and exact order"],scope)
 oracle_check(oracle);all_cases=m.cases();raw_cases=p.data(all_cases);cases_check(raw_cases)
 records=[]
 def rejected(name,action,kind):
  try:action()
  except (AssertionError,ValueError,KeyError) as exc:records.append(dict(name=name,kind=kind,refused=True,exception=type(exc).__name__))
  else:raise AssertionError("actual production predicate accepted damaged input: "+name)
 mutants=[]
 def mutate(name,fn):
  x=copy.deepcopy(oracle);fn(x);mutants.append((name,x))
 mutate("changed-case-source-anchor",lambda x:x.__setitem__("cases_sha256","0"*64))
 mutate("deleted-case-source-anchor",lambda x:x.pop("cases_sha256"))
 mutate("unknown-top-level-field",lambda x:x.__setitem__("unreviewed_field",False))
 mutate("changed-source-identity",lambda x:x.__setitem__("candidate_source_sha256","0"*64))
 mutate("changed-function-domain",lambda x:x.__setitem__("expected_functions",1053))
 mutate("changed-backward-count",lambda x:x.__setitem__("expected_total_backward_successes",1847))
 mutate("deleted-comparison-object",lambda x:x.pop("comparison"))
 mutate("changed-zero-sign-predicate",lambda x:x["comparison"].__setitem__("zero_sign_exact",False))
 mutate("changed-tolerance",lambda x:x["comparison"].__setitem__("finite_relative_tolerance",0.1))
 mutate("unknown-nested-comparison-field",lambda x:x["comparison"].__setitem__("unreviewed_predicate",True))
 mutate("changed-family-count",lambda x:x["families"].__setitem__("matrix",731))
 mutate("changed-native-wire",lambda x:x["operators"]["softsign"].__setitem__("wire",65550))
 mutate("changed-case-order-digest",lambda x:x.__setitem__("generated_cases_sha256","0"*64))
 mutate("changed-saved-refusal-count",lambda x:x.__setitem__("expected_saved_version_refusals",153))
 for name,x in mutants:rejected(name,lambda x=x:oracle_check(x),"complete-oracle-object")
 case_mutants=[]
 x=copy.deepcopy(all_cases);x[0],x[1]=x[1],x[0];case_mutants.append(("case-sequence-adjacent-swap",x))
 case_mutants.append(("case-sequence-reversed",list(reversed(all_cases))))
 case_mutants.append(("case-row-removed",copy.deepcopy(all_cases[:-1])))
 x=copy.deepcopy(all_cases);x[1]=copy.deepcopy(x[0]);case_mutants.append(("case-row-duplicated",x))
 x=copy.deepcopy(all_cases);x[0]["index"]=9999;case_mutants.append(("case-row-value-changed",x))
 for name,x in case_mutants:
  raw=p.data(x);rejected(name,lambda raw=raw:cases_check(raw),"complete-ordered-case-corpus")
  forged=copy.deepcopy(oracle);forged["generated_cases_sha256"]=p.sha(raw)
  rejected(name+"-with-recomputed-digest",lambda raw=raw,forged=forged:cases_check(raw,forged),"complete-ordered-case-corpus")
 source_mutants=[
  ("truncated-reader",current[:-1]),("extra-reader-byte",current+b"\n"),
  ("missing-external-reader-pin",p.replace(current,b'this = lib.read(Path(__file__).resolve(), args.expected_reader_sha256)',b'this = lib.read(Path(__file__).resolve())')),
  ("restored-incomplete-contract-comparison",p.replace(current,
    b'reader_bridge.canonical_contract(contract) == reader_bridge.canonical_contract(expected_contract)',
    b'contract == cases_module.contract()')),
  ("unknown-contract-fields-ignored",p.replace(current,
    b'reader_bridge.canonical_contract(contract) == reader_bridge.canonical_contract(expected_contract)',b'True')),
  ("whole-counters-comparison-removed",p.replace(current,b'need(counters == report["numerical_checks"],',b'need(True,')),
  ("case-order-admission-removed",p.replace(current,b'        reader_bridge.require_original_cases(contract, cases_raw, cases_module)\n',b''))]
 for name,x in source_mutants:rejected(name,lambda x=x:p.verify_source(original,x),"complete-reader-source-inverse")
 identity_controls(p,reader,records,current)
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"every supplemental source remains unchanged")
 p.need(p.read(p.ORIGINAL/"read_record.py",p.ORIGINAL_READER)==original and p.read(p.ORIGINAL/"cases.py",p.CASES)==cases_raw and p.read(p.ORIGINAL/"oracle-contract.json",p.ORACLE)==oracle_raw,"all original producer source bytes untouched")
 result=dict(schema="heptatorch.integrated1119-mixed-contract-reader.source-controls.v1",status="PASS_SOURCE_AND_ACTUAL_CONTRACT_PREDICATE_CONTROLS_ONLY",
  source_contract_sha256=p.sha(watched[HERE/"source-contract.json"]),reader_sha256=p.sha(current),complete_original_reader_inverse=proof,
  positive_original_oracle_full_object=True,positive_all_original1092_cases=True,
  oracle_object_mutants=len(mutants),ordered_case_mutants=2*len(case_mutants),reader_source_mutants=len(source_mutants),
  production_refusals=len(records),controls=records,original_assertion_expressions_executed_unmodified=True,
  original31_source_controls_preserved=True,identity_native_controls=26,
  unknown_fields_ignored=False,original_producer_contract_unchanged=True,all_inputs_unchanged=True,
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("xb") as f:f.write(p.data(result))
 print(json.dumps({key:result[key] for key in ("status","source_contract_sha256","reader_sha256","production_refusals")},sort_keys=True),flush=True)
def identity_controls(p,reader,records,current):
 import types
 def reject(name,action,kind):
  try:action()
  except (AssertionError,ValueError,KeyError,AttributeError) as exc:records.append(dict(name=name,kind=kind,refused=True,exception=type(exc).__name__))
  else:raise AssertionError("identity control accepted damaged source or native anchor: "+name)
 p.verify_base()
 for name,edits in p.BASE_EDITS.items():
  actual=p.read(p.ORIGINAL/name)
  for index,(before,after) in enumerate(edits):
   damaged=p.replace(actual,after.encode(),before.encode())
   reject("original1092-"+name+"-revert-binding-"+str(index),lambda n=name,b=damaged:p.verify_base({n:b}),"complete-producer-identity-inverse")
 messages=("independent exact native SHA256 is mandatory; no wildcard admission",
           "complete recorded source inverse and both independent physical cold builds")
 nodes={}
 for node in ast.walk(ast.parse(current)):
  if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=="need":
   call=node.value
   if len(call.args)==2 and isinstance(call.args[1],ast.Constant) and call.args[1].value in messages:
    key=call.args[1].value;p.need(key not in nodes,"one actual native anchor predicate");nodes[key]=node
 p.need(set(nodes)==set(messages),"both actual reader native-binding assertions")
 codes={key:compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)],type_ignores=[])),"actual1119-reader:"+key,"exec",dont_inherit=True,optimize=0) for key,node in nodes.items()}
 def format_check(value):
  exec(codes[messages[0]],dict(need=reader.need,args=types.SimpleNamespace(expected_native_sha256=value)))
 format_check("1"*64)
 for index,value in enumerate((None,"","1"*63,"A"*64,"g"*64)):
  reject("mandatory-native-hash-format-"+str(index),lambda v=value:format_check(v),"actual-native-binding-predicate")
 profile=dict(source_sha256=p.SOURCE,native_sha256="1"*64,functions=1119)
 physical=dict(profile=profile,status="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY",
  source_inverse=dict(whole_actual_to_original800_source_chain_verified=True),compiler_executed=False,native_execution_performed=False,Torch_executed=False)
 def native_check(value,physical_value=physical,profile_value=profile):
  exec(codes[messages[1]],dict(need=reader.need,profile=profile_value,physical=physical_value,SOURCE=p.SOURCE,NATIVE=value))
 native_check("1"*64)
 for index,value in enumerate((None,"2"*64,"672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289")):
  reject("actual-profile-wrong-native-"+str(index),lambda v=value:native_check(v),"actual-two-cold-native-equality")
 damaged=copy.deepcopy(physical);damaged["source_inverse"]["whole_actual_to_original800_source_chain_verified"]=False
 reject("actual-profile-missing-whole800-proof",lambda:native_check("1"*64,damaged),"actual-two-cold-native-equality")
 p.need(sum(row["kind"]=="complete-producer-identity-inverse" for row in records)==16,"all sixteen producer identity edits individually required")
 import contextlib,io
 parser_nodes=[n for n in ast.walk(ast.parse(current)) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
  and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=="add_argument"
  and n.value.args and isinstance(n.value.args[0],ast.Constant) and n.value.args[0].value=="--expected-native-sha256"]
 p.need(len(parser_nodes)==1,"one actual required native CLI declaration")
 parser=argparse.ArgumentParser(add_help=False)
 exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(parser_nodes[0])],type_ignores=[])),"actual1119-native-CLI","exec",dont_inherit=True,optimize=0),dict(parser=parser))
 with contextlib.redirect_stderr(io.StringIO()):
  try:parser.parse_args([])
  except SystemExit as exc:
   p.need(exc.code==2,"missing native CLI refuses at original parser")
   records.append(dict(name="missing-required-native-command-line-argument",kind="actual-native-CLI",refused=True,exception="SystemExit2"))
  else:raise AssertionError("required native CLI accepted missing identity")
 p.need(parser.parse_args(["--expected-native-sha256","1"*64]).expected_native_sha256=="1"*64,"exact positive native command line")
 p.need(len(records)==57,"all original31 and26 new identity/native controls")
if __name__=="__main__":main()
