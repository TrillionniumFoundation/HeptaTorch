#!/usr/bin/env python3
"""Derive readers from the entire actual3700 producer files without rerunning processes."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BUILD={"bytes":15977,"sha256":"89a02c20fdbf8eb84499bbb0bd0a4e43ec2d9b19a3f7de75af0dadfbf3611baa"}
RESOURCE={"bytes":8694,"sha256":"9db43573e9fd17ed2c7660749682516070f14b2bc802cdc6870d25a12f0db9f3"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def inverse(candidate,proof):
 restored=candidate
 for e in reversed(proof["edits"]):
  a,b=e["before"].encode(),e["after"].encode();at=e["offset"]
  need(restored[at:at+len(b)]==b,"complete exact read-only inverse context")
  restored=restored[:at]+a+restored[at+len(b):]
 need(pin(restored)==proof["original"],"whole original producer bytes restored")
 return restored
def derive(raw,kind,package):
 need(kind in ("build","resource"),"explicit complete producer")
 need(pin(raw)==(BUILD if kind=="build" else RESOURCE),"whole actual immutable producer")
 original=raw;edits=[]
 def replace(name,before,after):
  nonlocal raw
  a,b=before.encode(),after.encode();need(raw.count(a)==1,"one full source context: "+name)
  at=raw.index(a);edits.append(dict(name=name,offset=at,before=before,after=after));raw=raw[:at]+b+raw[at+len(a):]
 replace("explicit_original_package_context","HERE=Path(__file__).resolve().parent","HERE=Path("+repr(str(package))+")")
 replace("read_original_outputs_instead_of_creating_directory",
  "os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)",
  "need(a.output.is_dir() and not a.output.is_symlink(),'existing original producer output')")
 replace("verify_every_original_serialized_receipt",
  "def save(path,value):\n    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\\n')",
  "def save(path,value):\n    expected=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\\n').encode()\n    need(read(path)==expected,'whole original serialized receipt remains byte exact: '+str(path))")
 if kind=="build":
  replace("bind_complete_original_dense_builder_copy",
   "raw=admit(a.builder/relative,want);target=builder/relative;target.parent.mkdir(parents=True,exist_ok=True)\n            with target.open('xb') as stream:stream.write(raw)\n            target.chmod(0o644);admit(target,want)",
   "raw=admit(a.builder/relative,want);target=builder/relative\n            need(target.parent.is_dir() and read(target)==raw and stat.S_IMODE(target.lstat().st_mode)==0o644,'complete original dense builder copy')\n            admit(target,want)")
  replace("bind_existing_phase_directory",
   "logs=a.output/'processes'/name;logs.mkdir(parents=True,exist_ok=False)",
   "logs=a.output/'processes'/name;need(logs.is_dir() and not logs.is_symlink(),'existing complete original phase directory')")
  replace("bind_original_process_interpreter",
   "argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]",
   "argv=[_ORIGINAL_INTERPRETER,'-I','-S','-B',str(script),*map(str,args)]")
  replace("consume_original_phase_receipt_without_execution",
   "terminal=P.execute(argv,logs,1200,cwd=a.output,mirror_stderr=True)",
   "terminal=json.loads(read(logs/'terminal.json'))\n            need(terminal['argv']==argv and terminal['timeout_seconds']==1200,'entire original phase argv and budget')")
 else:
  replace("bind_complete_original_sampler_copies",
   "target.parent.mkdir(parents=True,exist_ok=True)\n            with target.open('xb') as stream:stream.write(raw)\n            target.chmod(0o644);admit(target,pin(raw))",
   "need(target.parent.is_dir() and read(target)==raw and stat.S_IMODE(target.lstat().st_mode)==0o644,'whole original sampler and supervisor copies')\n            admit(target,pin(raw))")
  replace("bind_original_process_interpreter",
   "argv=[sys.executable,'-I','-S','-B',str(HERE/'build.py')]",
   "argv=[_ORIGINAL_INTERPRETER,'-I','-S','-B',str(HERE/'build.py')]")
  replace("consume_original_startup_observation",
   "initial=P.observation(a.repository,a.output)",
   "initial=json.loads(read(a.output/'resource-start.json'))['actual']")
  replace("consume_original_sampled_process_and_complete_derivation",
   "terminal=P.execute(argv,logs,3600,root=a.repository,group_output=a.output,limits=LIMITS)",
   "terminal=json.loads(read(logs/'terminal.json'))\n        need(terminal['argv']==argv and terminal['timeout_seconds']==3600,'entire original sampled process argv and budget')\n        derived,complete_inverse=P.derived_process()\n        need(read(logs/'complete-process-derived.py')==derived,'complete actual derived supervisor bytes')\n        need(read(logs/'complete-process-inverse.json')==(json.dumps(complete_inverse,sort_keys=True,indent=2)+'\\n').encode(),'whole actual supervisor source inverse')")
  replace("consume_original_final_observation",
   "final=P.observation(a.repository,a.output)",
   "final=json.loads(read(a.output/'report.json'))['final_resource']")
  replace("join_original_resource_derivation_without_synthetic_samples",
   "inverse=resources['complete_original_process_inverse']",
   "inverse=resources['complete_original_process_inverse']\n        need(inverse==complete_inverse,'entire sampled original supervisor inverse joins its source')\n        need(P.violation(resources['initial'],LIMITS) is None and P.violation(resources['final'],LIMITS) is None,'both original sampler boundary observations')")
 ast.parse(raw)
 proof=dict(schema="heptatorch.original35.complete3700.producer-to-reader-inverse.v1",kind=kind,
  original=pin(original),derived=pin(raw),edits=edits,complete_original_file_inverse=True,
  original_process_resource_source_and_product_predicates_preserved=True,
  every_execution_call_replaced_by_original_receipt_admission=True,
  source_compiler_and_linker_processes_not_started=True,complete_original_source_admission_reexecuted_by_reader=True,
  original_sampler_observations_replayed_from_original_records=True if kind=="resource" else None,
  original_fresh_build_qualification_not_reassigned=True,numerical_qualification_transferred=False)
 need(inverse(raw,proof)==original,"entire original producer recovered byte for byte")
 # The full original frozen source helper still runs; no process/sampler producer remains callable here.
 for node in ast.walk(ast.parse(raw)):
  if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute):
   need(not (isinstance(node.func.value,ast.Name) and node.func.value.id=="P" and node.func.attr in ("execute","observation")),
        "no process launch or new sampling in the read-only derived producer")
 return raw,proof
