#!/usr/bin/env python3
"""Exact whole-file qualification derivation and fixed1119 identity; no numerical implementation."""
import ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
ORIGINAL=RUNTIME/"integrated_activation1083"
CANDIDATE=RUNTIME/"integrated_activation1119_ssa"
SOURCE="10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71"
PROJECT="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
CONTRACT="1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a"
PINS={"qualify_mish.py":"7b72079abce7c32516afeb38ef8ea9b41e03708fc6b2c2a41ced1ddde59e239c",
 "read_mish_record.py":"35cf81c523705597cbcd40d73ca9cafdf2fef07bcce2e8186a01ef1177410855"}
LOCAL=("binding.py","qualify_mish.py","read_mish_record.py","source_controls.py","seal.py","run.py","derivation.json","immediate1119-inverse.json")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,
  "canonical complete single-link source: "+str(path))
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (pin is None or sha(raw)==pin),"whole stable source pin: "+str(path));return raw
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
def replace(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one explicitly declared whole source site")
 return raw.replace(before,after,1)
def function(raw,name):
 tree=ast.parse(raw.decode());nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name]
 need(len(nodes)==1,"one original complete numerical function")
 return ast.get_source_segment(raw.decode(),nodes[0]).encode()
def changes(name):
 binding_sha=sha(read(HERE/"binding.py"))
 return [(before.encode(),after.replace("__BINDING_SHA256__",binding_sha).encode()) for before,after in REPLACEMENTS[name]]
def derive(name,original):
 need(sha(original)==PINS[name],"whole actually qualified1083 numerical gate")
 actual=original
 for before,after in changes(name):actual=replace(actual,before,after)
 inverse=actual
 for before,after in reversed(changes(name)):inverse=replace(inverse,after,before)
 need(inverse==original,"whole original qualification source recovered")
 if name=="qualify_mish.py":
  for method in ("compare","observe","check_result","execute"):
   need(function(actual,method)==function(original,method),"unchanged complete numerical/metadata/Owner function: "+method)
 return actual
def verify_driver(name,raw):
 original=read(ORIGINAL/name,PINS[name]);expected=derive(name,original)
 need(raw==expected,"only declared source identity and binding edits are admitted")
 return dict(name=name,original_sha256=sha(original),derived_sha256=sha(raw),
  replacements=[dict(before=a.decode(),after=b.decode()) for a,b in changes(name)],
  complete_original_inverse=True)
def expected_derivation():
 files=[verify_driver(name,read(HERE/name)) for name in PINS]
 return dict(schema="heptatorch.integrated1119.mish-qualification-derivation.v1",
  original_directory="integrated_activation1083",candidate_directory="integrated_activation1119_ssa",
  candidate_source_sha256=SOURCE,candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,
  functions=1119,files=files,whole_original_byte_inverse=True,
  complete_original_comparison_functions_unchanged=True,all2632_cases_and26_lifecycle_and_resource_predicates_unchanged=True,
  historical_native_qualification_transferred=False)
IMMEDIATE_PINS=json.loads("{\"binding.py\":\"7da095bb6e28c79a24c790fd3facba2f072b6479952a70e8365b9c3638d3ed5d\",\"qualify_mish.py\":\"6b41677237bb2973955b1ddd7d03f1509fc06aeb00bbf4c66dfa2b2fffe968cc\",\"read_mish_record.py\":\"55a029af19931e7e6f6120b7d56b6dbaf062ea0e227938d8042799b63de59a15\",\"source_controls.py\":\"82965daf61159cdb8dba9dc756dd5a18a1ff3616e1e66e09a6a3f8a1b630240a\",\"seal.py\":\"817f1e453c380e483988640f250a16f0311ba0f5055ab0cca1b820d448e1b096\",\"run.py\":\"1a1ea207b7cb273b863f1624d1010bb85b7e5f7ce17f56977291b9fbf3e8568d\",\"derivation.json\":\"94a4d5f74a73e2469502c23a4984ea6ca338fa372b0be4996b023ab6ef5cee49\"}")
def verify_immediate(record=None):
 if record is None:record=json.loads(read(HERE/"immediate1119-inverse.json"))
 need(isinstance(record,dict) and set(record)=={"schema","original_directory","original_contract_sha256","files","whole_original_byte_inverse","numerical_predicates_unchanged"},"exact immediate qualification inverse schema")
 need(record["schema"]=="heptatorch.integrated1119-ssa.mish-immediate-inverse.v1" and
  record["original_directory"]=="integrated_activation1119_mish" and
  record["original_contract_sha256"]=="7c93a50f7b93ca951f3e4108ae58c734617cd69c47c6af1f565584bf4042ae94" and
  record["whole_original_byte_inverse"] is True and record["numerical_predicates_unchanged"] is True,
  "original immediate1119 qualification envelope")
 need(isinstance(record["files"],dict) and set(record["files"])==set(IMMEDIATE_PINS),"all seven complete immediate1119 sources")
 for name,pin in IMMEDIATE_PINS.items():
  row=record["files"][name]
  need(isinstance(row,dict) and set(row)=={"original_sha256","original_text","derived_sha256","replacements"},"exact complete-file inverse row")
  original=row["original_text"].encode()
  need(row["original_sha256"]==pin==sha(original),"entire frozen immediate1119 original source")
  actual=read(HERE/name);need(sha(actual)==row["derived_sha256"],"actual complete SSA qualification source")
  value=original
  for edit in row["replacements"]:
   need(set(edit)=={"label","before","after","count"} and isinstance(edit["label"],str),"exact declared source identity edit")
   before,after=edit["before"].encode(),edit["after"].encode();count=edit["count"]
   need(before and before!=after and type(count) is int and count>0 and value.count(before)==count,"all explicitly declared immediate source sites")
   value=value.replace(before,after)
  need(value==actual,"only declared complete-source identity/inverse binding edits")
  inverse=actual
  for edit in reversed(row["replacements"]):
   before,after=edit["before"].encode(),edit["after"].encode()
   need(inverse.count(after)==edit["count"],"unambiguous complete immediate inverse")
   inverse=inverse.replace(after,before)
  need(inverse==original,"whole immediate1119 original source restored")
 return record
def contract_payload():
 verify_immediate()
 read(CANDIDATE/"project.py",PROJECT);candidate=json.loads(read(CANDIDATE/"source-contract.json",CONTRACT))
 need(candidate["source_sha256"]==candidate["candidate_source_sha256"]==SOURCE
  and candidate["functions"]==candidate["candidate_functions"]==1119,"fixed complete1119 candidate identity")
 need(canonical(json.loads(read(HERE/"derivation.json")))==canonical(expected_derivation()),"entire exact derivation object")
 return dict(schema="heptatorch.integrated1119.mish-qualification-contract.v1",
  candidate_directory="integrated_activation1119_ssa",candidate_source_sha256=SOURCE,
  candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,candidate_functions=1119,
  original_directory="integrated_activation1083",original_files=PINS,
  local_inputs={name:sha(read(HERE/name)) for name in LOCAL},
  cases=2632,first_backwards=1320,direct_leaves=1184,lifecycle_cases=26,native_processes=167,
  original_forward_resource_gate_unchanged=True,numerical_comparators_unchanged=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def validate_contract(actual):
 expected=contract_payload()
 need(canonical(actual)==canonical(expected),"all exact qualification contract fields; unknown fields rejected")
 return expected
def admit():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12 qualification binding")
 contract=validate_contract(json.loads(read(HERE/"source-contract.json")))
 watched={HERE/"source-contract.json":read(HERE/"source-contract.json")}
 for name,pin in contract["local_inputs"].items():watched[HERE/name]=read(HERE/name,pin)
 for name,pin in PINS.items():watched[ORIGINAL/name]=read(ORIGINAL/name,pin)
 watched[CANDIDATE/"project.py"]=read(CANDIDATE/"project.py",PROJECT)
 watched[CANDIDATE/"source-contract.json"]=read(CANDIDATE/"source-contract.json",CONTRACT)
 return watched
REPLACEMENTS=json.loads("{\"qualify_mish.py\":[[\"CANDIDATE = Path(__file__).resolve().parent\",\"QUALIFICATION = Path(__file__).resolve().parent\\nCANDIDATE = QUALIFICATION.parent / \\\"integrated_activation1119_ssa\\\"\\nBINDING = \\\"__BINDING_SHA256__\\\"\"],[\"    global IMAGE\\n\",\"    global IMAGE\\n    binding = load(QUALIFICATION / \\\"binding.py\\\", \\\"mish1119_complete_source_binding\\\", BINDING)\\n    qualification_inputs = binding.admit()\\n\"],[\"    for path, raw in project.verify_inputs().items():\",\"    for path, raw in qualification_inputs.items():\\n        project.need(bind(path, project.sha(raw)) == raw, \\\"complete frozen qualification source binding\\\")\\n    for path, raw in project.verify_inputs().items():\"],[\"profile[\\\"functions\\\"] == 1083\",\"profile[\\\"functions\\\"] == 1119\"],[\"\\\"actual1083 image, both complete cold builds and whole original800 inverse\\\"\",\"\\\"actual1119 image, both complete cold builds and whole original800 inverse\\\"\"],[\"cases=2632, functions=1083)\",\"cases=2632, functions=1119)\"],[\"\\\"heptatorch.integrated1083-mish-cpu-f32.strict-main-matrix.v1\\\"\",\"\\\"heptatorch.integrated1119-mish-cpu-f32.strict-main-matrix.v1\\\"\"],[\"functions=1083,cases=2632\",\"functions=1119,cases=2632\"]],\"read_mish_record.py\":[[\"CANDIDATE = Path(__file__).resolve().parent\",\"QUALIFICATION = Path(__file__).resolve().parent\\nCANDIDATE = QUALIFICATION.parent / \\\"integrated_activation1119_ssa\\\"\\nBINDING = \\\"__BINDING_SHA256__\\\"\"],[\"        this = lib.read(Path(__file__).resolve())\",\"        this = lib.read(Path(__file__).resolve())\\n        binding = load(QUALIFICATION / \\\"binding.py\\\", \\\"mish1119_replayed_source_binding\\\", BINDING)\\n        for path, raw in binding.admit().items():\\n            need(lib.read(path, sha(raw)) == raw, \\\"all frozen qualification source inputs\\\")\"],[\"report[\\\"functions\\\"] == 1083\",\"report[\\\"functions\\\"] == 1119\"],[\"profile[\\\"functions\\\"] == 1083\",\"profile[\\\"functions\\\"] == 1119\"],[\"        path = CANDIDATE / \\\"qualify_mish.py\\\"\",\"        path = QUALIFICATION / \\\"qualify_mish.py\\\"\"],[\"\\\"heptatorch.integrated1083-mish-cpu-f32.readback.v1\\\"\",\"\\\"heptatorch.integrated1119-mish-cpu-f32.readback.v1\\\"\"]]}")
