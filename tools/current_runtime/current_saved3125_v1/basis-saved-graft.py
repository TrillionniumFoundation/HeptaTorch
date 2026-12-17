#!/usr/bin/env python3
"""Apply the bounded Saved105 accumulation correction inside the exact unified3056 loop."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

PARENT = dict(bytes=9998305, sha256="7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397")
DONOR = dict(bytes=9219023, sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b")
TARGET = "unifiedinplace_canonical_f64ad_backward"
TARGET_IDENTITY = dict(bytes=7846, sha256="da8b2d11f0af292ab816a9c952d457dbac5b64719f74bb21018a06a34ed8b426")
DONOR_PACKAGE = "tools/current_runtime/rankn_f64_saved_fix_v1"
BASE_PACKAGE = "tools/current_runtime/typed_training_unified_inplace_v1"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
PARSER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
PREFIX = "f64savedjoin_"
NEW_LOOP = PREFIX + "canonical_backward"
OLD_ALIAS = PREFIX + "previous_canonical_backward"
REUSE = ("f64savedfix_accumulate", "f64savedfix_accumulate_body", "f64savedfix_retained_sum")
PROTECTED = (
 "f64ad_backward", "tensor_row_release", "typedclone2711_previous_tensor_row_release",
 "f64ad_node_valid", "f64ad_chain_check", "f64ad_accumulate", "f64ad_retained_sum",
 "f64ad_seed", "f64ad_step", "f64inplacead_previous_f64ad_accumulate",
 "f64inplacead_node_valid", "f64inplacead_saved_check", "f64mmad2806_backward",
 "f64mmad2806_leaf_accumulate", "partial_command", "command", "command_argument",
 "release_backward_saved", "graph_node_release", "graph_collect_since",
 "half_addsub_tensor", "half_addsub_f64")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}')
START_BEFORE = b"  branch v3 requires(start_s,start_node,start_seed,start_retain) unsupported(start_s)\n"
START_AFTER = b'''  branch v3 saved_join_select(start_s,start_node,start_seed,start_retain) unsupported(start_s)
block saved_join_select(select_s:mutbuf,select_node:u64,select_seed:u64,select_retain:u64)
  select_p:u64 = call(select_s,select_node) {"function":"dptr"}
  select_off:u64 = const() {"value":40}
  select_at:u64 = int.add.wrap(select_p,select_off)
  select_op:u64 = call(select_s,select_at) {"function":"getw"}
  select_mul_tag:u64 = const() {"value":3}
  select_neg_tag:u64 = const() {"value":6}
  select_square_tag:u64 = const() {"value":51}
  select_mul:bool = compare.eq(select_op,select_mul_tag)
  select_neg:bool = compare.eq(select_op,select_neg_tag)
  select_square:bool = compare.eq(select_op,select_square_tag)
  select_first:bool = bool.or(select_mul,select_neg)
  select_new:bool = bool.or(select_first,select_square)
  branch select_new saved_join_execute(select_s,select_node,select_seed,select_retain) requires(select_s,select_node,select_seed,select_retain)
block saved_join_execute(execute_s:mutbuf,execute_node:u64,execute_seed:u64,execute_retain:u64)
  execute_result:u64 = call(execute_s,execute_node,execute_seed,execute_retain) {"function":"f64savedjoin_canonical_backward"}
  ret(execute_result)
'''
def need(value, message):
 if not value: raise ValueError(message)
def identity(raw):
 return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def read(path, expected=None):
 p=Path(path).absolute(); a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink(), "ordinary complete source "+str(p))
 raw=p.read_bytes(); z=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in
  ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")), "stable whole source "+str(p))
 need(expected is None or identity(raw)==expected, "exact whole source "+str(p))
 return raw
def module(path,name):
 before=read(path); spec=importlib.util.spec_from_file_location(name,path)
 result=importlib.util.module_from_spec(spec); sys.modules[name]=result; spec.loader.exec_module(result)
 need(read(path)==before,"whole imported module unchanged"); return result
def functions(raw,count=None):
 rows=list(FUNCTION.finditer(raw)); result={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M)), "complete unique function census")
 need(count is None or len(result)==count,"exact complete function count")
 return result
def rename(body,old,new):
 before=("fn "+old+"(").encode(); after=("fn "+new+"(").encode()
 need(body.startswith(before) and body.count(before)==1 and after not in body,"single whole declaration")
 return body.replace(before,after,1)
def derive_body(body,edits):
 current=body
 for before,after,count in edits:
  need(before!=after and current.count(before)==count and after not in current,"exact whole-body replacement")
  current=current.replace(before,after)
 reverse=current
 for before,after,count in reversed(edits):
  need(reverse.count(after)==count,"exact whole-body inverse occurrence")
  reverse=reverse.replace(after,before)
 need(reverse==body,"all original body bytes recovered")
 return current
def closure(bodies,roots,external):
 pending=list(roots); result={}; imported=set()
 while pending:
  name=pending.pop()
  if name in result: continue
  if name not in bodies:
   need(name in external,"declared external ABI "+name); imported.add(name); continue
  body=bodies[name]; result[name]=identity(body)
  pending.extend(m[1].decode() for m in CALL.finditer(body))
 return dict(sorted(result.items())),sorted(imported)
def compose_parts(parent,donor):
 old=functions(parent,3056); correction=functions(donor,2812)
 need(identity(old[TARGET])==TARGET_IDENTITY,"whole actual canonical edge loop")
 need(not any(n.startswith(PREFIX) or n.startswith("f64savedfix_") for n in old),
  "fresh private correction namespace")
 for name in ("f64ad_accumulate","f64inplacead_previous_f64ad_accumulate","half_addsub_tensor","half_addsub_f64"):
  need(old[name]==correction[name],"complete unchanged source of the numerical derivation "+name)
 added={n:correction[n] for n in REUSE}
 loop=rename(old[TARGET],TARGET,NEW_LOOP)
 loop=derive_body(loop,[(b'{"function":"f64ad_accumulate"}',b'{"function":"f64savedfix_accumulate"}',2)])
 added[NEW_LOOP]=loop; added[OLD_ALIAS]=rename(old[TARGET],TARGET,OLD_ALIAS)
 replacement=derive_body(old[TARGET],[(START_BEFORE,START_AFTER,1)])
 need(old[TARGET].count(b'{"function":"f64mmad2806_backward"}')==1
  and loop.count(b'{"function":"f64mmad2806_backward"}')==1,"complete canonical matmul edge dispatch retained")
 need(set(added)==set(REUSE)|{NEW_LOOP,OLD_ALIAS},"all five declared additions")
 return old,correction,added,replacement
def check(parent,donor,candidate,root,common):
 old,correction,added,replacement=compose_parts(parent,donor); current=functions(candidate,3061)
 need(set(current)==set(old)|set(added),"all and only five complete helpers")
 need(current[TARGET]==replacement and all(current[n]==body for n,body in added.items()),
  "every complete replacement and added function matches its derivation")
 need(all(current[n]==body for n,body in old.items() if n!=TARGET),"every other original whole body unchanged")
 suffix=b"".join(added[n] for n in sorted(added))
 need(candidate.endswith(suffix),"complete ordered helper suffix")
 inverse=candidate[:-len(suffix)]
 need(inverse.count(current[TARGET])==1,"single complete target")
 restored=rename(current[OLD_ALIAS],OLD_ALIAS,TARGET)
 need(restored==old[TARGET],"whole declaration-only canonical alias")
 inverse=inverse.replace(current[TARGET],restored,1)
 need(inverse==parent,"every byte of the complete3056 parent restored")
 need(FUNCTION.sub(b"",candidate)==FUNCTION.sub(b"",parent),"complete nonfunction envelope unchanged")
 need(all(current[n]==old[n] for n in PROTECTED),"all public, lifecycle, Saved and canonical matmul bodies protected")
 commands={n:identity(b) for n,b in old.items() if n=="command" or n.endswith("_command")}
 need(all(current[n]==old[n] for n in commands),"all public command bodies and full u64 routes unchanged")
 parser=module(root/PARSER,"f64savedjoin_original_strict_parser")
 previous,parsed=parser.parse_source(parent),parser.parse_source(candidate)
 need(previous["definitions"]==old and parsed["definitions"]==current and
  not previous["imports"] and not previous["exports"] and not parsed["imports"] and not parsed["exports"],
  "strict complete source envelope with original limits")
 structure=common.structural(parent,candidate)
 checker=module(root/common.CHECKER,"f64savedjoin_original_function_checker")
 actual,externals=closure(current,[TARGET,*added],checker.external(old))
 selection_inverse=derive_body(current[TARGET],[(START_AFTER,START_BEFORE,1)])
 need(selection_inverse==old[TARGET],"whole original selected entry restored")
 loop_inverse=derive_body(current[NEW_LOOP],[
  (b'{"function":"f64savedfix_accumulate"}',b'{"function":"f64ad_accumulate"}',2)])
 loop_inverse=rename(loop_inverse,NEW_LOOP,TARGET)
 need(loop_inverse==old[TARGET],"whole original canonical loop including matmul edge dispatch restored")
 return dict(complete_parent_inverse=True,all_other_original_bodies_unchanged=True,
  changed_functions=[TARGET],added_functions=sorted(added),
  original_target=identity(old[TARGET]),replacement=identity(replacement),
  protected_original_bodies={n:identity(old[n]) for n in PROTECTED},
  complete_original_commands=commands,complete_canonical_loop_inverse=True,
  complete_selection_inverse=True,complete_structural_checker=structure,
  strict_parser={label:{k:v[k] for k in ("functions","blocks","instructions")}
   for label,v in (("parent",previous),("source",parsed))},
  complete_actual_dependency_closure=actual,complete_external_dependency_closure=externals)
def generate(parent,donor,repository,parent_package):
 root=Path(repository).resolve(strict=True); parent_package=Path(parent_package).resolve(strict=True)
 need(identity(parent)==PARENT and identity(donor)==DONOR,"two complete exact source identities")
 lock_path=Path(__file__).resolve().parent/"inputs-lock.json"; lock_raw=read(lock_path)
 lock=json.loads(lock_raw); need(lock["schema"]=="heptatorch.f64-saved-unified.source-inputs.v1","explicit immutable input lock")
 before={str(root/p):read(root/p,v) for p,v in lock["files"].items()}
 for name,expected in lock["parent_package_files"].items():
  path=parent_package/name; before[str(path)]=read(path,expected)
 donor_composer=module(root/DONOR_PACKAGE/"compose.py","f64savedjoin_whole_donor_composer")
 donor_lock=json.loads(read(root/DONOR_PACKAGE/"source-lock.json"))
 donor_parent=donor_composer.inverse(donor,donor_lock)
 rebuilt,donor_admission=donor_composer.compose_bytes(donor_parent,root)
 need(rebuilt==donor,"entire actual correction donor regenerated and whole parent inverse")
 old,correction,added,replacement=compose_parts(parent,donor)
 need(parent.count(old[TARGET])==1,"single target in whole fixed parent")
 source=parent.replace(old[TARGET],replacement,1)+b"".join(added[n] for n in sorted(added))
 common=module(root/COMMON,"f64savedjoin_original_common_structure")
 proof=check(parent,donor,source,root,common)
 controls=[]
 bad_cases=[
  ("private-addend-priority",source.replace(added["f64savedfix_accumulate_body"],
   added["f64savedfix_accumulate_body"].replace(b'  v32:u64 = const() {"value":1}\n',b'  v32:u64 = const() {"value":0}\n',1),1)),
  ("changed-selected-root",source.replace(b'  select_square_tag:u64 = const() {"value":51}\n',b'  select_square_tag:u64 = const() {"value":52}\n',1)),
  ("missing-complete-canonical-alias",source.replace(added[OLD_ALIAS],b"",1)),
  ("changed-canonical-matmul-edge",source.replace(added[NEW_LOOP],
   added[NEW_LOOP].replace(b'{"function":"f64mmad2806_backward"}',b'{"function":"f64savedfix_accumulate"}',1),1)),
  ("changed-existing-private-constant-retain",source.replace(old["typedclone2711_previous_tensor_row_release"],
   old["typedclone2711_previous_tensor_row_release"].replace(b'  constant_zero:u64 = const() {"value":0}\n',
    b'  constant_zero:u64 = const() {"value":1}\n',1),1))]
 for name,bad in bad_cases:
  need(bad!=source,"real changed control "+name)
  try: check(parent,donor,bad,root,common)
  except (ValueError,KeyError) as exc: controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(exc)))
  else: raise ValueError("corrupted whole source accepted "+name)
 need(read(lock_path)==lock_raw and all(read(p)==raw for p,raw in before.items()),"all complete locked physical inputs unchanged")
 return source,dict(schema="heptatorch.f64-saved-unified.source-admission.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent=PARENT,donor=DONOR,source=identity(source),functions=3061,complete_source_proof=proof,
  complete_original_correction_donor_admission=donor_admission,corruption_controls=controls,
  inputs={p:identity(raw) for p,raw in sorted(before.items())},all_inputs_unchanged=True,
  scope=dict(root_operations=[3,6,51],public_backward_unchanged=True,
   outer_typed_row_release_unchanged=True,canonical_inner_constant_retention_unchanged=True,
   canonical_matmul_edge_dispatch_preserved=True,other_roots_complete_original_body=True,
   broader_matmul_root_internal_accumulation_qualified=False),
  native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ("parent","donor","repository","parent-package","output"): parser.add_argument("--"+name,type=Path,required=True)
 args=parser.parse_args(); original=read(args.parent,PARENT); donor=read(args.donor,DONOR)
 source,report=generate(original,donor,args.repository,args.parent_package)
 need(read(args.parent)==original and read(args.donor)==donor,"whole actual source programs unchanged")
 args.output.mkdir(parents=True,exist_ok=False)
 (args.output/"aggregate.hepta").write_bytes(source)
 (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10))
 print(json.dumps({k:report[k] for k in ("status","source","functions")}),flush=True)
if __name__=="__main__": main()
