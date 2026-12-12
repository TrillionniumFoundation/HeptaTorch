#!/usr/bin/env python3
"""Map actual grad_fn observations to explicit opcode13 mode1.
The original metadata-only observers and all comparison/expectation predicates
remain unchanged. Every generated reader has a complete byte inverse.
"""
import ast,copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={
 "support":("replay_direct_view14.py","52c3b3242a73fb412102c83c5ba47cf8d95a4eb3c01e56f41bfe593066506d05",2),
 "view14":("replay_direct_view14_profile.py","7899a691bfbb37ebded7e3472451a41a25b43ed0681ebb99dcaafa8c2569374a",2),
 "view26":("replay_shape26_epoch_r1.py","3d0a357ce1a123a68052ef29f39b222e9013276b2dcfc694fb1d9ad72cdf61eb",0),
 "scalar32":("replay_wrapped_scalar32_r1.py","9a0791baa8b50ee4f63a62a1fa7d0ba57bcd7cafeaf97a831ecdb33c7bb0ea2b",1),
 "input4":("replay_input_boundaries4.py","2ab03381c42b391818bc4b7bb53a413f7f7e87babe003c8381d9eb8a5b8471f9",0)}
BEFORE=b"self.n.one(13, token)"
AFTER=b"self.n.one(13, token, 1)"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError("explicit grad_fn observer: "+msg)
def restore(raw,edits):
 for e in reversed(edits):
  before=e["before"].encode();after=e["after"].encode()
  need(raw.count(after)==e["count"],"unique full inverse edit");raw=raw.replace(after,before,e["count"])
 return raw
def derive(role,original,support_sha=None):
 name,pin,count=PINS[role];need(sha(original)==pin,"whole frozen original "+role);raw=original;edits=[]
 if count:
  tree=ast.parse(original);parents={child:node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
  calls=[]
  for node in ast.walk(tree):
   if not isinstance(node,ast.Call) or ast.get_source_segment(original.decode(),node)!=BEFORE.decode():continue
   parent=node
   while parent in parents and not isinstance(parent,(ast.FunctionDef,ast.AsyncFunctionDef)):parent=parents[parent]
   need(isinstance(parent,ast.FunctionDef) and parent.name=="snapshot","only explicit grad_fn observation calls")
   segment=ast.get_source_segment(original.decode(),parent)
   need("grad_fn" in segment and "compare_node" in segment,"real recorded gradient-edge comparison is retained")
   calls.append(node.lineno)
  need(len(calls)==count and raw.count(BEFORE)==count,"all and only declared original getter callsites")
  raw=raw.replace(BEFORE,AFTER,count);edits.append(dict(before=BEFORE.decode(),after=AFTER.decode(),count=count,reason="actual recorded grad_fn getter",original_lines=calls))
 if role in ("view26","scalar32","input4"):
  need(support_sha is not None and len(support_sha)==64,"actual derived complete support pin")
  before=("SUPPORT_READER = '"+PINS["support"][1]+"'").encode()
  after=("SUPPORT_READER = '"+support_sha+"'").encode()
  need(raw.count(before)==1 and after not in raw,"one complete support source identity")
  raw=raw.replace(before,after,1);edits.append(dict(before=before.decode(),after=after.decode(),count=1,reason="actual derived support source SHA"))
 need(restore(raw,edits)==original,"whole original reader byte inverse")
 compile(raw,name,"exec",dont_inherit=True,optimize=0)
 return raw,dict(role=role,name=name,original_sha256=pin,derived_sha256=sha(raw),
  original_bytes=len(original),derived_bytes=len(raw),edits=edits,whole_file_byte_inverse=True,
  assertions_or_expectations_modified=False,raw_metadata_observer_modified=False,
  native_call_order_and_case_denominators_unchanged=True)
def verify_generated(role,original,derived,proof,support_sha=None):
 expected,expected_proof=derive(role,original,support_sha)
 need(derived==expected and proof==expected_proof,"complete mechanically derived reader and exact proof")
 need(restore(derived,proof["edits"])==original,"full generated reader inverse")
 return True
def prepare(originals,output):
 output=Path(output);output.mkdir(parents=True,exist_ok=False);(output/"original").mkdir()
 need(set(originals)==set(PINS),"all five complete reader inputs")
 result={};proof={}
 for role in ("support","view14","view26","scalar32","input4"):
  raw,report=derive(role,originals[role],proof.get("support",{}).get("derived_sha256"))
  verify_generated(role,originals[role],raw,report,proof.get("support",{}).get("derived_sha256"))
  (output/PINS[role][0]).write_bytes(raw);(output/"original"/PINS[role][0]).write_bytes(originals[role])
  result[role]=output/PINS[role][0];proof[role]=report
 report=dict(schema="heptatorch.original76.explicit-gradfn-observer.v1",suite_order=["view26","scalar32","view14","input4"],
  original_case_denominators=[26,32,14,4],opcode=13,mode_word_index=2,metadata_mode=0,grad_fn_mode=1,
  readers=proof,comparisons_and_expectations_byte_unchanged=True,complete_original_file_inverse=True,
  metadata804_gate_modified=False,native_executed=False,original76_requires_fresh_execution=True)
 (output/"derivation.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 return result,report
def apply(configuration,frozen,dependencies,observer,out,bind):
 """Call after the unchanged legacy frozen_sources admission, before execution."""
 need([x["name"] for x in configuration["suites"]]==["view26","scalar32","view14","input4"],"exact four original suites")
 need([x["cases"] for x in configuration["suites"]]==[26,32,14,4],"all original 76 cases")
 originals={role:bind(dependencies["replay_direct_view14.py"] if role=="support" else frozen/name,pin)
  for role,(name,pin,_) in PINS.items()}
 destination=Path(out)/"explicit-gradfn-observers";paths,proof=prepare(originals,destination)
 target=destination/"frozen";target.mkdir()
 changed={PINS[k][0]:paths[k].read_bytes() for k in PINS if k!="support"}
 for role in PINS:
  verify_generated(role,originals[role],paths[role].read_bytes(),proof["readers"][role],proof["readers"]["support"]["derived_sha256"])
 for path in frozen.iterdir():
  need(path.is_file() and not path.is_symlink(),"complete original frozen regular files")
  raw=bind(path);(target/path.name).write_bytes(changed.get(path.name,raw))
 deps=dict(dependencies);deps["replay_direct_view14.py"]=paths["support"]
 cfg=copy.deepcopy(configuration)
 need(cfg["fixed_dependencies"]["replay_direct_view14.py"]["sha256"]==PINS["support"][1],"original dependency contract")
 cfg["fixed_dependencies"]["replay_direct_view14.py"]["sha256"]=proof["readers"]["support"]["derived_sha256"]
 if "bytes" in cfg["fixed_dependencies"]["replay_direct_view14.py"]:cfg["fixed_dependencies"]["replay_direct_view14.py"]["bytes"]=paths["support"].stat().st_size
 (target/"configuration.json").write_text(json.dumps(cfg,sort_keys=True,indent=2)+"\n")
 originals_manifest=bind(frozen/"source-manifest.json");(target/"original-source-manifest.json").write_bytes(originals_manifest)
 actual_manifest=dict(schema="heptatorch.original76.explicit-gradfn-generated-inputs.v1",
  original_manifest_sha256=sha(originals_manifest),derivation_sha256=sha((destination/"derivation.json").read_bytes()),
  files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in target.iterdir() if p.name!="source-manifest.json"})
 (target/"source-manifest.json").write_text(json.dumps(actual_manifest,sort_keys=True,indent=2)+"\n")
 for path in destination.rglob("*"):
  if path.is_file():bind(path)
 # The legacy source-bindings.json remains an immutable statement about the
 # original admitted payload. This new statement identifies the executed files.
 (Path(out)/"explicit-gradfn-source-bindings.json").write_text(json.dumps(dict(proof,
  actual_support=str(paths["support"]),actual_frozen=str(target),original_frozen=str(frozen),
  comparison_reader_transport_calls_modified=True,assertions_or_expectations_modified=False),sort_keys=True,indent=2)+"\n")
 bind(Path(out)/"explicit-gradfn-source-bindings.json");return cfg,target,deps,observer
