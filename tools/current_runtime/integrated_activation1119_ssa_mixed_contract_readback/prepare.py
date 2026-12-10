#!/usr/bin/env python3
"""Whole-file identity binding of original1092 producer and exact 70301d pure reader."""
import argparse,ast,hashlib,importlib.util,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"integrated_activation1052_mixed_ownership1119_ssa"
ORIGINAL_READER="b7084aaaf86b38a36cf3cb8448bee63fb3fcd5398b0b91f1f71a78ccb87aa608"
PRODUCER_CONTRACT="51f276ac802415dfef3f4849d8d99305279f497945ceb71b0ab90a571350ae41"
OLD_PRODUCER_CONTRACT="dcb354c0d9d408d03578251ee35922bf5feb2a22e49519fec54d96661b7a609c"
OLD_READER="70301df78bd98b0223d02710d33531253251205b751176aa35e5ea3e6c973372"
OLD_PREPARE="ba57ae652b42cd184aeaa0aaca3af642a1891df4013b93f6762615a83a637639"
OLD_CONTROLS="f42d69331f6844595b1baea483cf587660d0062e96577d6ceff2f35433f17338"
CURRENT_READER="5ed021815824ca40f973c330226a23fc3341f5f12839a351c3155cdfaaaedbd1"
CASES="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
ORACLE="09edaa790a89ba130c22751ffef0e1ffab836f1396780ede1e77f99171c8257d"
SOURCE="10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71"
NATIVE=None
CANDIDATE=json.loads("{\"candidate_directory\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/integrated_activation1119_ssa\",\"contract_sha256\":\"1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a\",\"functions\":1119,\"native_sha256\":null,\"project_sha256\":\"94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53\",\"source_sha256\":\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\"}")
BASE_EDITS=json.loads("{\"cases.py\":[],\"gate.py\":[],\"oracle-contract.json\":[],\"probe_reference.py\":[],\"qualify.py\":[[\"SOURCE = \\\"c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214\\\"\",\"SOURCE = \\\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\\\"\"],[\"CANDIDATE_PROJECT = \\\"427f2fe3d7ba54054a7f494e8fb1771efc460dd844edeab064b5556e6f7c211d\\\"\",\"CANDIDATE_PROJECT = \\\"94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53\\\"\"],[\"CANDIDATE_CONTRACT = \\\"611532efcd68f27a6234f69ff36cc9896f54b3e911293bbeb57acb6c233c469b\\\"\",\"CANDIDATE_CONTRACT = \\\"1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a\\\"\"],[\"FUNCTIONS = 1083\",\"FUNCTIONS = 1119\"],[\"candidate_path = HERE.parent / \\\"integrated_activation1083\\\"\",\"candidate_path = HERE.parent / \\\"integrated_activation1119_ssa\\\"\"]],\"read_record.py\":[[\"SOURCE = \\\"c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214\\\"\",\"SOURCE = \\\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\\\"\"],[\"NATIVE = \\\"672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289\\\"\",\"NATIVE = None\"],[\"def run(args):\\n\",\"def run(args):\\n    global NATIVE\\n    need(type(args.expected_native_sha256) is str and len(args.expected_native_sha256) == 64\\n         and set(args.expected_native_sha256) <= set(\\\"0123456789abcdef\\\"),\\n         \\\"independent exact native SHA256 is mandatory; no wildcard admission\\\")\\n    NATIVE = args.expected_native_sha256\\n\"],[\"and report[\\\"functions\\\"] == 1083 and report[\\\"cases\\\"] == 1092\",\"and report[\\\"functions\\\"] == 1119 and report[\\\"cases\\\"] == 1092\"],[\"and own[\\\"candidate_functions\\\"] == 1083\",\"and own[\\\"candidate_functions\\\"] == 1119\"],[\"candidate = HERE.parent / \\\"integrated_activation1083\\\"\",\"candidate = HERE.parent / \\\"integrated_activation1119_ssa\\\"\"],[\"and profile[\\\"functions\\\"] == 1083 and physical[\\\"profile\\\"] == profile\",\"and profile[\\\"functions\\\"] == 1119 and physical[\\\"profile\\\"] == profile\"],[\"source_sha256=SOURCE, native_sha256=NATIVE, functions=1083,\",\"source_sha256=SOURCE, native_sha256=NATIVE, functions=1119,\"],[\"    parser.add_argument(\\\"--expected-report-sha256\\\", required=True)\\n\",\"    parser.add_argument(\\\"--expected-report-sha256\\\", required=True)\\n    parser.add_argument(\\\"--expected-native-sha256\\\", required=True)\\n\"]],\"seal.py\":[[\"candidate = HERE.parent / \\\"integrated_activation1083\\\"\",\"candidate = HERE.parent / \\\"integrated_activation1119_ssa\\\"\"],[\"or count != 1083:\",\"or count != 1119:\"]]}")
REPLACEMENTS=json.loads("[[\"HERE = SUPPLEMENT.parent / \\\"integrated_activation1052_mixed_ownership1083\\\"\",\"HERE = SUPPLEMENT.parent / \\\"integrated_activation1052_mixed_ownership1119_ssa\\\"\"],[\"SOURCE = \\\"c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214\\\"\",\"SOURCE = \\\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\\\"\"],[\"NATIVE = \\\"672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289\\\"\",\"NATIVE = None\"],[\"def run(args):\\n\",\"def run(args):\\n    global NATIVE\\n    need(type(args.expected_native_sha256) is str and len(args.expected_native_sha256) == 64\\n         and set(args.expected_native_sha256) <= set(\\\"0123456789abcdef\\\"),\\n         \\\"independent exact native SHA256 is mandatory; no wildcard admission\\\")\\n    NATIVE = args.expected_native_sha256\\n\"],[\"supplement[\\\"schema\\\"] == \\\"heptatorch.integrated1083-mixed-contract-reader.source.v1\\\"\",\"supplement[\\\"schema\\\"] == \\\"heptatorch.integrated1119-ssa-mixed-contract-reader.source.v1\\\"\"],[\"supplement[\\\"original_reader_sha256\\\"] == \\\"daf6b7733e9d9854b4e00c0a6f3bfcf2c3fd5d953730fc31d8f11ee34b21cc8e\\\"\",\"supplement[\\\"original_reader_sha256\\\"] == \\\"b7084aaaf86b38a36cf3cb8448bee63fb3fcd5398b0b91f1f71a78ccb87aa608\\\"\"],[\"supplement[\\\"producer_source_contract_sha256\\\"] == \\\"dcb354c0d9d408d03578251ee35922bf5feb2a22e49519fec54d96661b7a609c\\\"\",\"supplement[\\\"producer_source_contract_sha256\\\"] == \\\"51f276ac802415dfef3f4849d8d99305279f497945ceb71b0ab90a571350ae41\\\"\"],[\"and supplement[\\\"source_sha256\\\"] == SOURCE and supplement[\\\"native_sha256\\\"] == NATIVE\",\"and supplement[\\\"source_sha256\\\"] == SOURCE and supplement[\\\"native_sha256\\\"] is None\\n             and supplement[\\\"external_native_sha256_required\\\"] is True\"],[\"and supplement[\\\"functions\\\"] == 1083 and supplement[\\\"cases\\\"] == 1092\",\"and supplement[\\\"functions\\\"] == 1119 and supplement[\\\"cases\\\"] == 1092\"],[\"and report[\\\"functions\\\"] == 1083 and report[\\\"cases\\\"] == 1092\",\"and report[\\\"functions\\\"] == 1119 and report[\\\"cases\\\"] == 1092\"],[\"and own[\\\"candidate_functions\\\"] == 1083\",\"and own[\\\"candidate_functions\\\"] == 1119\"],[\"candidate = HERE.parent / \\\"integrated_activation1083\\\"\",\"candidate = HERE.parent / \\\"integrated_activation1119_ssa\\\"\"],[\"and profile[\\\"functions\\\"] == 1083 and physical[\\\"profile\\\"] == profile\",\"and profile[\\\"functions\\\"] == 1119 and physical[\\\"profile\\\"] == profile\"],[\"result = dict(schema=\\\"heptatorch.integrated1083-mixed-contract-readback.v1\\\",\",\"result = dict(schema=\\\"heptatorch.integrated1119-mixed-contract-readback.v1\\\",\"],[\"source_sha256=SOURCE, native_sha256=NATIVE, functions=1083,\",\"source_sha256=SOURCE, native_sha256=NATIVE, functions=1119,\"],[\"    parser.add_argument(\\\"--expected-report-sha256\\\", required=True)\\n\",\"    parser.add_argument(\\\"--expected-report-sha256\\\", required=True)\\n    parser.add_argument(\\\"--expected-native-sha256\\\", required=True)\\n\"]]")
IMMEDIATE_BASE_EDITS=json.loads("{\"cases.py\":[],\"gate.py\":[],\"oracle-contract.json\":[],\"probe_reference.py\":[],\"qualify.py\":[[\"a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17\",\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\"],[\"133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0\",\"94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53\"],[\"027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a\",\"1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a\"],[\"\\\"integrated_activation1119\\\"\",\"\\\"integrated_activation1119_ssa\\\"\"]],\"read_record.py\":[[\"a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17\",\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\"],[\"\\\"integrated_activation1119\\\"\",\"\\\"integrated_activation1119_ssa\\\"\"]],\"seal.py\":[[\"\\\"integrated_activation1119\\\"\",\"\\\"integrated_activation1119_ssa\\\"\"]]}")
IMMEDIATE_READER_EDITS=json.loads("[[\"HERE = SUPPLEMENT.parent / \\\"integrated_activation1052_mixed_ownership1119\\\"\",\"HERE = SUPPLEMENT.parent / \\\"integrated_activation1052_mixed_ownership1119_ssa\\\"\"],[\"SOURCE = \\\"a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17\\\"\",\"SOURCE = \\\"10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71\\\"\"],[\"\\\"heptatorch.integrated1119-mixed-contract-reader.source.v1\\\"\",\"\\\"heptatorch.integrated1119-ssa-mixed-contract-reader.source.v1\\\"\"],[\"\\\"034ac7f4adb8b8119e453529c7794f2944f8c93ba021dd057f64f1d9515013b6\\\"\",\"\\\"b7084aaaf86b38a36cf3cb8448bee63fb3fcd5398b0b91f1f71a78ccb87aa608\\\"\"],[\"\\\"ac6d2e959b499c8f74ae23742db324598dc5cba14ad8afb942636ee88c393402\\\"\",\"\\\"51f276ac802415dfef3f4849d8d99305279f497945ceb71b0ab90a571350ae41\\\"\"],[\"candidate = HERE.parent / \\\"integrated_activation1119\\\"\",\"candidate = HERE.parent / \\\"integrated_activation1119_ssa\\\"\"]]")
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary canonical complete source")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"entire unchanged input: "+str(path))
 return raw
def replace(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete declared reader replacement")
 return raw.replace(before,after,1)
def canonical_contract(value):
 need(type(value) is dict,"complete contract object")
 return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def expected_oracle_contract(cases_module,cases_source):
 need(sha(cases_source)==CASES,"actual captured complete cases.py source")
 expected=cases_module.contract()
 need(type(expected) is dict and "cases_sha256" not in expected,"original generated contract has no source-member anchor")
 expected=dict(expected,cases_sha256=sha(cases_source))
 return expected
def require_original_cases(contract,cases_raw,cases_module):
 expected=cases_module.cases();expected_raw=data(expected)
 need(contract["generated_cases_sha256"]==sha(expected_raw)==sha(cases_raw),"complete ordered original case byte identity")
 need(json.loads(cases_raw)==expected and len(expected)==1092,"all exact original case values and order")
 return True
def load_cases(raw):
 path=ORIGINAL/"cases.py";need(sha(raw)==CASES,"frozen original cases module")
 spec=importlib.util.spec_from_file_location("mixed1083_contract_original_cases",path)
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
CONTROL_REPLACEMENTS=json.loads("[[\" p.need(all(p.read(path)==raw for path,raw in watched.items()),\",\" identity_controls(p,reader,records,current)\\n p.need(all(p.read(path)==raw for path,raw in watched.items()),\"],[\"schema=\\\"heptatorch.integrated1083-mixed-contract-reader.source-controls.v1\\\"\",\"schema=\\\"heptatorch.integrated1119-mixed-contract-reader.source-controls.v1\\\"\"],[\"  production_refusals=len(records),controls=records,original_assertion_expressions_executed_unmodified=True,\",\"  production_refusals=len(records),controls=records,original_assertion_expressions_executed_unmodified=True,\\n  original31_source_controls_preserved=True,identity_native_controls=26,\"],[\"if __name__==\\\"__main__\\\":main()\\n\",\"def identity_controls(p,reader,records,current):\\n import types\\n def reject(name,action,kind):\\n  try:action()\\n  except (AssertionError,ValueError,KeyError,AttributeError) as exc:records.append(dict(name=name,kind=kind,refused=True,exception=type(exc).__name__))\\n  else:raise AssertionError(\\\"identity control accepted damaged source or native anchor: \\\"+name)\\n p.verify_base()\\n for name,edits in p.BASE_EDITS.items():\\n  actual=p.read(p.ORIGINAL/name)\\n  for index,(before,after) in enumerate(edits):\\n   damaged=p.replace(actual,after.encode(),before.encode())\\n   reject(\\\"original1092-\\\"+name+\\\"-revert-binding-\\\"+str(index),lambda n=name,b=damaged:p.verify_base({n:b}),\\\"complete-producer-identity-inverse\\\")\\n messages=(\\\"independent exact native SHA256 is mandatory; no wildcard admission\\\",\\n           \\\"complete recorded source inverse and both independent physical cold builds\\\")\\n nodes={}\\n for node in ast.walk(ast.parse(current)):\\n  if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id==\\\"need\\\":\\n   call=node.value\\n   if len(call.args)==2 and isinstance(call.args[1],ast.Constant) and call.args[1].value in messages:\\n    key=call.args[1].value;p.need(key not in nodes,\\\"one actual native anchor predicate\\\");nodes[key]=node\\n p.need(set(nodes)==set(messages),\\\"both actual reader native-binding assertions\\\")\\n codes={key:compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)],type_ignores=[])),\\\"actual1119-reader:\\\"+key,\\\"exec\\\",dont_inherit=True,optimize=0) for key,node in nodes.items()}\\n def format_check(value):\\n  exec(codes[messages[0]],dict(need=reader.need,args=types.SimpleNamespace(expected_native_sha256=value)))\\n format_check(\\\"1\\\"*64)\\n for index,value in enumerate((None,\\\"\\\",\\\"1\\\"*63,\\\"A\\\"*64,\\\"g\\\"*64)):\\n  reject(\\\"mandatory-native-hash-format-\\\"+str(index),lambda v=value:format_check(v),\\\"actual-native-binding-predicate\\\")\\n profile=dict(source_sha256=p.SOURCE,native_sha256=\\\"1\\\"*64,functions=1119)\\n physical=dict(profile=profile,status=\\\"PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY\\\",\\n  source_inverse=dict(whole_actual_to_original800_source_chain_verified=True),compiler_executed=False,native_execution_performed=False,Torch_executed=False)\\n def native_check(value,physical_value=physical,profile_value=profile):\\n  exec(codes[messages[1]],dict(need=reader.need,profile=profile_value,physical=physical_value,SOURCE=p.SOURCE,NATIVE=value))\\n native_check(\\\"1\\\"*64)\\n for index,value in enumerate((None,\\\"2\\\"*64,\\\"672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289\\\")):\\n  reject(\\\"actual-profile-wrong-native-\\\"+str(index),lambda v=value:native_check(v),\\\"actual-two-cold-native-equality\\\")\\n damaged=copy.deepcopy(physical);damaged[\\\"source_inverse\\\"][\\\"whole_actual_to_original800_source_chain_verified\\\"]=False\\n reject(\\\"actual-profile-missing-whole800-proof\\\",lambda:native_check(\\\"1\\\"*64,damaged),\\\"actual-two-cold-native-equality\\\")\\n p.need(sum(row[\\\"kind\\\"]==\\\"complete-producer-identity-inverse\\\" for row in records)==16,\\\"all sixteen producer identity edits individually required\\\")\\n import contextlib,io\\n parser_nodes=[n for n in ast.walk(ast.parse(current)) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)\\n  and isinstance(n.value.func,ast.Attribute) and n.value.func.attr==\\\"add_argument\\\"\\n  and n.value.args and isinstance(n.value.args[0],ast.Constant) and n.value.args[0].value==\\\"--expected-native-sha256\\\"]\\n p.need(len(parser_nodes)==1,\\\"one actual required native CLI declaration\\\")\\n parser=argparse.ArgumentParser(add_help=False)\\n exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(parser_nodes[0])],type_ignores=[])),\\\"actual1119-native-CLI\\\",\\\"exec\\\",dont_inherit=True,optimize=0),dict(parser=parser))\\n with contextlib.redirect_stderr(io.StringIO()):\\n  try:parser.parse_args([])\\n  except SystemExit as exc:\\n   p.need(exc.code==2,\\\"missing native CLI refuses at original parser\\\")\\n   records.append(dict(name=\\\"missing-required-native-command-line-argument\\\",kind=\\\"actual-native-CLI\\\",refused=True,exception=\\\"SystemExit2\\\"))\\n  else:raise AssertionError(\\\"required native CLI accepted missing identity\\\")\\n p.need(parser.parse_args([\\\"--expected-native-sha256\\\",\\\"1\\\"*64]).expected_native_sha256==\\\"1\\\"*64,\\\"exact positive native command line\\\")\\n p.need(len(records)==57,\\\"all original31 and26 new identity/native controls\\\")\\nif __name__==\\\"__main__\\\":main()\\n\"]]")
def apply(original,edits):
 result=original
 for before,after in edits:result=replace(result,before.encode(),after.encode())
 return result
def inverse(actual,edits):
 result=actual
 for before,after in reversed(edits):result=replace(result,after.encode(),before.encode())
 return result
def verify_base(overrides=None):
 der=json.loads(read(ORIGINAL/"candidate-derivation.json"))
 need(der["candidate"]==CANDIDATE and der["external_native_sha256_required_by_reader"] is True,"exact source-only candidate; physical native admission stays external")
 oldraw=der["original_source_contract_utf8"].encode()
 need(sha(oldraw)==der["frozen_source_contract_sha256"]==OLD_PRODUCER_CONTRACT,"entire original1083 producer contract")
 old=json.loads(oldraw);upraw=der["upstream_derivation_utf8"].encode()
 need(sha(upraw)==der["upstream_derivation_sha256"]==old["inputs"]["candidate-derivation.json"],"entire original1052-to1083 source derivation")
 upstream=json.loads(upraw)
 need(set(der["source_inverse"])==set(BASE_EDITS)==set(upstream["source_inverse"]),"all seven complete original file roles")
 actuals={};rows=[]
 for name,row in der["source_inverse"].items():
  origin=row["original_utf8"].encode();need(sha(origin)==row["original_sha256"]==old["inputs"][name] and len(origin)==row["original_bytes"],"entire original1083 source bytes")
  prior=upstream["source_inverse"][name];first=prior["original_utf8"].encode()
  need(sha(first)==prior["original_sha256"] and len(first)==prior["original_bytes"],"complete first1052 file")
  oldedits=[(x["before"],x["after"]) for x in prior["identity_edits"]]
  need(apply(first,oldedits)==origin and inverse(origin,oldedits)==first and sha(origin)==prior["derived_sha256"],"complete prior1052-to1083 file inverse")
  edits=[(x["before"],x["after"]) for x in row["identity_edits"]]
  need(edits==[tuple(x) for x in BASE_EDITS[name]],"all and only static1119 identity bindings")
  actual=overrides[name] if overrides is not None and name in overrides else read(ORIGINAL/name)
  need(actual==apply(origin,edits) and inverse(actual,edits)==origin and sha(actual)==row["derived_sha256"] and len(actual)==row["derived_bytes"],"entire original producer file restored")
  if name in ("cases.py","gate.py","oracle-contract.json","probe_reference.py"):need(actual==origin==first,"no case or numerical/lifecycle predicate change")
  actuals[name]=actual;rows.append(dict(name=name,original_sha256=sha(origin),derived_sha256=sha(actual),replacements=len(edits)))
 immediate=der["immediate_parent"];old1119raw=immediate["source_contract_utf8"].encode()
 need(sha(old1119raw)==immediate["source_contract_sha256"]=="ac6d2e959b499c8f74ae23742db324598dc5cba14ad8afb942636ee88c393402",
      "entire immediate actual1119 producer contract")
 old1119=json.loads(old1119raw);prior_derivation=immediate["candidate_derivation_utf8"].encode()
 need(sha(prior_derivation)==immediate["candidate_derivation_sha256"]==old1119["inputs"]["candidate-derivation.json"],
      "entire previous actual1119 source derivation")
 need(set(immediate["files"])==set(IMMEDIATE_BASE_EDITS)==set(BASE_EDITS),"all seven immediate parent roles")
 for name,row in immediate["files"].items():
  before=row["original_utf8"].encode();edits=[(x["before"],x["after"]) for x in row["identity_edits"]]
  need(sha(before)==row["original_sha256"]==old1119["inputs"][name] and edits==[tuple(x) for x in IMMEDIATE_BASE_EDITS[name]],
       "whole original1119 bytes and exact seven identity changes")
  need(apply(before,edits)==actuals[name] and inverse(actuals[name],edits)==before and sha(actuals[name])==row["derived_sha256"],
       "complete actual1119 to SSA producer file inverse")
 expected=dict(old);expected.update(candidate_source_sha256=SOURCE,candidate_functions=1119,candidate_project_sha256=CANDIDATE["project_sha256"],candidate_contract_sha256=CANDIDATE["contract_sha256"])
 actuals["candidate-derivation.json"]=read(ORIGINAL/"candidate-derivation.json")
 expected["inputs"]={name:sha(raw) for name,raw in actuals.items()}
 contract=read(ORIGINAL/"source-contract.json",PRODUCER_CONTRACT)
 need(contract==data(expected),"whole original source contract with only declared identity/input rebinding")
 return dict(status="PASS_WHOLE_ORIGINAL1092_PRODUCER_IDENTITY_INVERSE_ONLY",files=rows,original_cases_and_gate_unchanged=True,producer_source_contract_sha256=sha(contract),native_execution_performed=False)
def original_framework(der):
 raw=der["original_prepare_utf8"].encode()
 need(sha(raw)==OLD_PREPARE,"complete original70301d prepare module")
 module=types.ModuleType("mixed1119_whole_original703_prepare")
 module.__file__=str(HERE.parent/"integrated_activation1083_mixed_contract_readback/prepare.py")
 exec(compile(raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module
def function_source(raw,name):
 nodes=[x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef) and x.name==name]
 need(len(nodes)==1,"one complete original helper function")
 return ast.get_source_segment(raw.decode(),nodes[0]).encode()
def verify_source(original,derived):
 der=json.loads(read(HERE/"reader-derivation.json"))
 need(sha(original)==ORIGINAL_READER and original==read(ORIGINAL/"read_record.py",ORIGINAL_READER),"entire new producer's retained reader")
 prior=der["original_reader_utf8"].encode()
 need(sha(prior)==der["original_reader_sha256"]==OLD_READER,"entire actual70301d reader")
 need(der["identity_replacements"]==[dict(before=a,after=b) for a,b in REPLACEMENTS],"complete declared reader identity replacement list")
 need(sha(derived)==CURRENT_READER and apply(prior,REPLACEMENTS)==derived and inverse(derived,REPLACEMENTS)==prior,"whole70301d pure-reader inverse")
 immediate_reader=der["immediate_parent_reader_utf8"].encode()
 need(sha(immediate_reader)==der["immediate_parent_reader_sha256"]=="709a0208cf36fbe094d82aff60e606b0d3fb9ab74c72aaebbc0f172814c08301",
      "entire actual1119 pure reader before SSA identity binding")
 need(der["immediate_reader_replacements"]==[dict(before=a,after=b) for a,b in IMMEDIATE_READER_EDITS] and
      apply(immediate_reader,IMMEDIATE_READER_EDITS)==derived and inverse(derived,IMMEDIATE_READER_EDITS)==immediate_reader,
      "complete six-edit immediate pure reader inverse")
 base=verify_base()
 bd=json.loads(read(ORIGINAL/"candidate-derivation.json"))
 oldbase=bd["source_inverse"]["read_record.py"]["original_utf8"].encode()
 framework=original_framework(der)
 legacy=framework.verify_source(oldbase,prior)
 actual_prepare=read(HERE/"prepare.py")
 immediate_prepare=der["immediate_parent_prepare_utf8"].encode()
 need(sha(immediate_prepare)==der["immediate_parent_prepare_sha256"]=="3f6f256620f9dd88e803a43535c5c39c53d64980b1c773a74112b764c1f27e5c",
      "entire original1119 source bridge")
 immediate_edits=[(row["before"],row["after"]) for row in der["immediate_prepare_replacements"]]
 need(apply(immediate_prepare,immediate_edits)==actual_prepare and inverse(actual_prepare,immediate_edits)==immediate_prepare,
      "complete explicit source bridge inverse to actual1119")
 for name in ("canonical_contract","expected_oracle_contract","require_original_cases"):
  need(function_source(actual_prepare,name)==function_source(der["original_prepare_utf8"].encode(),name),"complete unchanged original oracle/case assertion helper")
 controls=read(HERE/"source_controls.py")
 oldcontrols=der["original_source_controls_utf8"].encode()
 need(sha(oldcontrols)==OLD_CONTROLS and der["control_replacements"]==[dict(before=a,after=b) for a,b in CONTROL_REPLACEMENTS],"entire original31 controls and explicit additions")
 need(controls==apply(oldcontrols,CONTROL_REPLACEMENTS) and inverse(controls,CONTROL_REPLACEMENTS)==oldcontrols,"all original source controls preserved by whole-file inverse")
 return dict(status="PASS_WHOLE_ORIGINAL1092_AND703_READER_IDENTITY_INVERSES_ONLY",
  original_reader_sha256=OLD_READER,derived_reader_sha256=sha(derived),original703_reader_inverse=True,
  complete_immediate1119_reader_inverse=True,complete_immediate1119_producer_inverse=True,complete_immediate1119_prepare_inverse=True,
  complete_original_reader_byte_inverse=True,declared_replacements=len(REPLACEMENTS),base_producer_inverse=base,
  original_reader_contract_fix_inverse=legacy,original31_source_controls_preserved=True,
  original1092_case_and_all_numeric_owner_custody_predicates_preserved=True,
  independent_exact_native_sha256_mandatory=True,no_null_native_admission=True,
  original_producer_contract_unchanged=True,derived_reader_inside_original_producer_contract=False,
  native_executed=False,Torch_executed=False,qualification_transferred=False)
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated unoptimized source-only CPython3.12")
 args.output.mkdir(parents=True,exist_ok=False)
 original=read(ORIGINAL/"read_record.py",ORIGINAL_READER);current=read(HERE/"read_record.py",CURRENT_READER)
 proof=verify_source(original,current)
 cases=read(ORIGINAL/"cases.py",CASES);module=load_cases(cases)
 oracle=json.loads(read(ORIGINAL/"oracle-contract.json",ORACLE))
 need(canonical_contract(oracle)==canonical_contract(expected_oracle_contract(module,cases)),"all original oracle fields, including provenance")
 require_original_cases(oracle,data(module.cases()),module)
 inputs={name:sha(read(HERE/name)) for name in ("prepare.py","source_controls.py","read_record.py","reader-derivation.json")}
 contract=dict(schema="heptatorch.integrated1119-ssa-mixed-contract-reader.source.v1",inputs=inputs,
  original_reader_sha256=ORIGINAL_READER,producer_source_contract_sha256=PRODUCER_CONTRACT,
  original_cases_source_sha256=CASES,original_oracle_contract_sha256=ORACLE,
  source_sha256=SOURCE,native_sha256=None,external_native_sha256_required=True,functions=1119,cases=1092,
  original703_reader_sha256=OLD_READER,original_producer_contract_unchanged=True,
  derived_reader_inside_original_producer_contract=False,numerical_predicates_changed=False,
  unknown_oracle_fields_accepted=False,native_executed=False,Torch_executed=False,qualification_transferred=False)
 with (HERE/"source-contract.json").open("xb") as f:f.write(data(contract))
 result=dict(status="PASS_COMPLETE_SOURCE_IDENTITY_BINDING_ONLY",source_contract_sha256=sha(data(contract)),
  derived_reader_sha256=sha(current),whole_source_inverse=proof,full_oracle_object_recomputed_from_frozen_module_and_source=True,
  unknown_fields_ignored=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 with (args.output/"report.json").open("xb") as f:f.write(data(result))
 print(json.dumps({k:result[k] for k in ("status","source_contract_sha256","derived_reader_sha256")}),flush=True)
if __name__=="__main__":main()
