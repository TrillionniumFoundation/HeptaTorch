#!/usr/bin/env python3
"""Exact whole-file qualification derivation and fixed1119 identity; no numerical implementation."""
import ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
ORIGINAL=RUNTIME/"integrated_activation1083"
CANDIDATE=RUNTIME/"integrated_activation1154_prelu_handle"
SOURCE="2edc9813073ca1e4282028c7b8b06385619501fc1c028f70569be7e1989877f4"
PROJECT="8cf7397c021b15b5f259fb4eca6b94e1dbf795fb5e58bc96121c92244f1ac701"
CONTRACT="02dfa212f0ccfb0d763bf1c89fd6654724554239069a73fb2caa3a49adbdeca9"
PINS={"qualify_mish.py":"7b72079abce7c32516afeb38ef8ea9b41e03708fc6b2c2a41ced1ddde59e239c",
 "read_mish_record.py":"35cf81c523705597cbcd40d73ca9cafdf2fef07bcce2e8186a01ef1177410855"}
LOCAL=("binding.py","qualify_mish.py","read_mish_record.py","source_controls.py","seal.py","run.py","derivation.json","immediate1119-inverse.json","immediate1119-ssa-inverse.json")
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
 return dict(schema="heptatorch.integrated1154-prelu-handle.mish-qualification-derivation.v1",
  original_directory="integrated_activation1083",candidate_directory="integrated_activation1154_prelu_handle",
  candidate_source_sha256=SOURCE,candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,
  functions=1154,files=files,whole_original_byte_inverse=True,
  complete_original_comparison_functions_unchanged=True,all2632_cases_and26_lifecycle_and_resource_predicates_unchanged=True,
  historical_native_qualification_transferred=False)
IMMEDIATE_PINS=json.loads("{\"binding.py\":\"e21e51e570340869c8ce9107b7ec0b99fcf2405bc29aa5d27695820a2fd0d00f\",\"derivation.json\":\"a2fefc84026d43af1b4fbf84a912f6addd3d72116363320a8dc2cee6b2a4361f\",\"immediate1119-inverse.json\":\"1f756a2424fb5e43c696da273937fd6e36809d66c2645361b16fa5bad01169c4\",\"qualify_mish.py\":\"ac21877e1a25a46a23abc24a6e698509a90d3e66e7cf247ff74d3a4b2c3b3917\",\"read_mish_record.py\":\"37aaa22843f5353ae06dc125e8bbcfa04ba5cc0d335fb014d95a7154737956a9\",\"run.py\":\"08430034cdacffd3e67d448482566e555c94d21b9ad2c6c4b1c34b3d01397e69\",\"seal.py\":\"77e5523bfdf6d83d49a5da9bb4d6dc6cc8f53c5dd207d042b05a248d8cd89a4c\",\"source_controls.py\":\"01c72a147ce3bab771fe3263ce13273ce45f63c1b4a2b1cbc04517f60703b5b9\"}")
def verify_immediate(record=None):
 if record is None:record=json.loads(read(HERE/"immediate1119-ssa-inverse.json"))
 need(isinstance(record,dict) and set(record)=={"schema","original_directory","original_contract_sha256","files","whole_original_byte_inverse","numerical_predicates_unchanged"},"exact immediate qualification inverse schema")
 need(record["schema"]=="heptatorch.integrated1154-prelu-handle.mish-immediate-inverse.v1" and
  record["original_directory"]=="integrated_activation1119_ssa_mish" and
  record["original_contract_sha256"]=="8d44d39ff901669b85d2f58d4354b41fe07f82b8b0c9a241e6edec65ce0de140" and
  record["whole_original_byte_inverse"] is True and record["numerical_predicates_unchanged"] is True,
  "original immediate1119 qualification envelope")
 need(isinstance(record["files"],dict) and set(record["files"])==set(IMMEDIATE_PINS),"all eight complete immediate1119 SSA sources")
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
  and candidate["functions"]==candidate["candidate_functions"]==1154,"fixed complete1119 candidate identity")
 need(canonical(json.loads(read(HERE/"derivation.json")))==canonical(expected_derivation()),"entire exact derivation object")
 return dict(schema="heptatorch.integrated1154-prelu-handle.mish-qualification-contract.v1",
  candidate_directory="integrated_activation1154_prelu_handle",candidate_source_sha256=SOURCE,
  candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,candidate_functions=1154,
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
REPLACEMENTS=json.loads("{\"qualify_mish.py\":[[\"CANDIDATE = Path(__file__).resolve().parent\",\"QUALIFICATION = Path(__file__).resolve().parent\\nCANDIDATE = QUALIFICATION.parent / \\\"integrated_activation1154_prelu_handle\\\"\\nBINDING = \\\"__BINDING_SHA256__\\\"\"],[\"    global IMAGE\\n\",\"    global IMAGE\\n    binding = load(QUALIFICATION / \\\"binding.py\\\", \\\"mish1154_handle_complete_source_binding\\\", BINDING)\\n    qualification_inputs = binding.admit()\\n\"],[\"    for path, raw in project.verify_inputs().items():\",\"    for path, raw in qualification_inputs.items():\\n        project.need(bind(path, project.sha(raw)) == raw, \\\"complete frozen qualification source binding\\\")\\n    for path, raw in project.verify_inputs().items():\"],[\"profile[\\\"functions\\\"] == 1083\",\"profile[\\\"functions\\\"] == 1154\"],[\"\\\"actual1083 image, both complete cold builds and whole original800 inverse\\\"\",\"\\\"actual1154 image, both complete cold builds and whole original800 inverse\\\"\"],[\"cases=2632, functions=1083)\",\"cases=2632, functions=1154)\"],[\"\\\"heptatorch.integrated1083-mish-cpu-f32.strict-main-matrix.v1\\\"\",\"\\\"heptatorch.integrated1154-prelu-handle-mish-cpu-f32.strict-main-matrix.v1\\\"\"],[\"functions=1083,cases=2632\",\"functions=1154,cases=2632\"]],\"read_mish_record.py\":[[\"CANDIDATE = Path(__file__).resolve().parent\",\"QUALIFICATION = Path(__file__).resolve().parent\\nCANDIDATE = QUALIFICATION.parent / \\\"integrated_activation1154_prelu_handle\\\"\\nBINDING = \\\"__BINDING_SHA256__\\\"\"],[\"        this = lib.read(Path(__file__).resolve())\",\"        this = lib.read(Path(__file__).resolve())\\n        binding = load(QUALIFICATION / \\\"binding.py\\\", \\\"mish1154_handle_replayed_source_binding\\\", BINDING)\\n        for path, raw in binding.admit().items():\\n            need(lib.read(path, sha(raw)) == raw, \\\"all frozen qualification source inputs\\\")\"],[\"report[\\\"functions\\\"] == 1083\",\"report[\\\"functions\\\"] == 1154\"],[\"profile[\\\"functions\\\"] == 1083\",\"profile[\\\"functions\\\"] == 1154\"],[\"        path = CANDIDATE / \\\"qualify_mish.py\\\"\",\"        path = QUALIFICATION / \\\"qualify_mish.py\\\"\"],[\"\\\"heptatorch.integrated1083-mish-cpu-f32.readback.v1\\\"\",\"\\\"heptatorch.integrated1154-prelu-handle-mish-cpu-f32.readback.v1\\\"\"]]}")
