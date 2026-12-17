#!/usr/bin/env python3
"""Admit native F64 Saved105 corrections and the complete unchanged2805 inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT="a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"
PARENT_BYTES=9197173
PREFIX="f64savedfix_"
BASE="tools/current_runtime/rankn_f64_inplace_ad_support_v1"
BASE_COMPOSER=dict(bytes=14742,sha256="8e02c9875c0040a36d03a1c8c97b5f9c7fd899e2fbd8b49816171f8319b29c1f")
OWN=("compose.py","emit.py","build.py","build-origin.json","build-derivation.json","kernels.hepta","emission.json","source-lock.json")
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}')
READONLY_ROOTS=("f64savedfix_constant_retain",)
UNCHANGED_CORE=("command","command_argument","record","record_body","mixed_original_record",
 "history_original_record","binary_saved_bind","f64ad_accumulate","f64inplacead_previous_f64ad_accumulate",
 "f64ad_node_valid","f64ad_chain_check","f64ad_step","f64ad_seed","f64ad_empty_like","f64ad_assign",
 "f64ad_retained_sum","f64inplacead_constant_valid","f64inplacead_node_valid",
 "f64inplacead_record","f64inplacead_step","release_backward_saved","graph_node_release",
 "graph_collect_since","half_addsub_tensor","half_addsub_element","half_addsub_f64",
 "half_mul_tensor","rankn_inplace_not_command")

def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,expected=None):
 path=Path(path).absolute();before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"ordinary complete source: "+str(path))
 raw=path.read_bytes();after=path.lstat()
 fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
 need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),"stable entire input: "+str(path))
 need(expected is None or identity(raw)==expected,"whole exact input: "+str(path))
 return raw
def module(path,name):
 before=read(path);spec=importlib.util.spec_from_file_location(name,path)
 result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
 need(read(path)==before,"entire imported source unchanged");return result
def functions(raw):
 rows=list(FUNCTION.finditer(raw));result={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"whole unique function inventory")
 return result
def closure(bodies,roots,allowed):
 pending,result,external=list(roots),{},set()
 while pending:
  name=pending.pop()
  if name in result:continue
  if name not in bodies:
   need(name in allowed,"explicit external native callee: "+name);external.add(name);continue
  body=bodies[name];result[name]=identity(body);pending.extend(m[1].decode() for m in CALL.finditer(body))
 return dict(sorted(result.items())),sorted(external)
def source_paths(repository=None):
 root=ROOT if repository is None else Path(repository).resolve(strict=True)
 lock=json.loads(read(HERE/"source-lock.json"))
 return tuple(sorted({HERE/n for n in OWN}|{root/p for p in lock["producer_files"]}))
def inverse(source,lock):
 bodies=functions(source);suffix=b"".join(bodies[n] for n in lock["added_functions"])
 need(suffix and source.endswith(suffix),"entire ordered helper/alias suffix")
 restored=source[:-len(suffix)]
 for name in reversed(lock["changed_functions"]):
  alias=PREFIX+"previous_"+name
  original=bodies[alias].replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)
  need(identity(original)==lock["original_bodies"][name],"entire old function in declaration-only alias")
  need(restored.count(bodies[name])==1,"one complete changed body")
  restored=restored.replace(bodies[name],original,1)
 need(identity(restored)==dict(bytes=PARENT_BYTES,sha256=PARENT)==lock["parent_source"],
      "entire actual2805 parent including every byte separator")
 return restored
def builder_origin(root):
 proof=json.loads(read(HERE/"build-origin.json"))
 original=read(root/proof["original_path"],proof["original"])
 source=read(HERE/"build.py",proof["effective"]);inverse=source.decode()
 for row in reversed(proof["edits"]):
  need(inverse.count(row["after"])==row["occurrences"],"entire previous builder inverse occurrence")
  inverse=inverse.replace(row["after"],row["before"])
 need(inverse.encode()==original and proof["complete_original_file_inverse"] is True,
      "whole original support builder restored")
 return proof
def check(parent,source,kernels,lock,root,base,common):
 before,after,authored=functions(parent),functions(source),functions(kernels)
 need(identity(parent)==dict(bytes=PARENT_BYTES,sha256=PARENT),"exact complete2805 parent")
 need(len(before)==2805 and len(after)==lock["functions"],"complete actual function counts")
 need(set(after)==set(before)|set(lock["added_functions"]),"all and only declared new functions")
 changed=sorted(n for n in before if before[n]!=after[n])
 need(changed==sorted(lock["changed_functions"])==["f64ad_backward","tensor_row_release"],
      "only exact root routing and scalar lifecycle replacements")
 need(set(authored)==set(changed)|set(lock["added_functions"]),"complete authored function set")
 need(all(after[n]==b for n,b in authored.items()),"every entire authored body is the frozen kernel")
 need(inverse(source,lock)==parent,"full parent inverse")
 need(identity(source)==lock["source"] and identity(kernels)==lock["kernels"],"entire source and kernel identity")
 need(all(after[n]==before[n] for n in UNCHANGED_CORE),"all entire original numerical/Saved/ownership cores unchanged")
 parser=module(root/base.STRICT_PARSER,"f64savedfix_complete_original_strict_parser")
 read(root/base.STRICT_PARSER,base.STRICT_PARSER_IDENTITY)
 parsed_parent,parsed=parser.parse_source(parent),parser.parse_source(source)
 need(parsed_parent["definitions"]==before and parsed["definitions"]==after and not parsed_parent["imports"]
      and not parsed_parent["exports"] and not parsed["imports"] and not parsed["exports"],
      "complete original strict aggregate envelopes with unchanged parser limits")
 structural=common.structural(parent,source)
 checker=module(root/common.CHECKER,"f64savedfix_complete_original_function_checker")
 allowed=checker.external(before)
 current,external=closure(after,authored,allowed)
 previous,old_external=closure(before,lock["parent_dependency_roots"],allowed)
 need(current==lock["actual_dependency_closure"] and external==lock["actual_external_closure"],
      "all complete actual transitive native dependencies")
 need(previous==lock["parent_dependency_closure"] and old_external==lock["parent_external_closure"],
      "all complete parent dependency bodies")
 commands={n:identity(b) for n,b in before.items() if n=="command" or n.endswith("_command")}
 need(all(after[n]==before[n] for n in commands),"all complete old public commands and routes unchanged")
 readonly=module(root/common.READONLY,"f64savedfix_complete_original_readonly")
 contract=json.loads(read(root/common.CONTRACT))
 allowed_opcodes=contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
 extra=readonly.readonly_closures(after,{"readonly_closures":{
  n:{"opcodes":allowed_opcodes} for n in READONLY_ROOTS}},types.SimpleNamespace(need=need))
 return dict(complete_parent_inverse=True,complete_original_fallbacks=True,
  changed_functions=changed,added_functions=lock["added_functions"],
  complete_structural_checker=structural,
  complete_strict_native_envelope={k:{f:p[f] for f in ("functions","blocks","instructions")}
      for k,p in (("parent",parsed_parent),("source",parsed))},
  actual_dependency_closure=current,actual_external_closure=external,
  parent_dependency_closure=previous,parent_external_closure=old_external,
  original_complete_commands=commands,unchanged_original_core_bodies={n:identity(after[n]) for n in UNCHANGED_CORE},
  new_complete_readonly_closures=extra,no_new_descriptor_fields=True,no_new_public_opcode=True)

def compose_bytes(parent,repository=None):
 root=ROOT if repository is None else Path(repository).resolve(strict=True)
 need(isinstance(parent,bytes) and identity(parent)==dict(bytes=PARENT_BYTES,sha256=PARENT),"exact original2805 bytes")
 captured={}
 def capture(path,expected=None):
  path=Path(path).absolute();raw=read(path,expected)
  need(captured.setdefault(str(path),raw)==raw,"one actual entire input identity");return raw
 lock=json.loads(capture(HERE/"source-lock.json"))
 need(lock["schema"]=="heptatorch.f64-saved-fix.source-lock.v1","explicit successor source schema")
 for name in OWN:
  if name!="source-lock.json":capture(HERE/name)
 for relative,pin in lock["producer_files"].items():capture(root/relative,pin)
 for name,key in (("compose.py","composer"),("emit.py","emitter"),("build.py","builder"),("emission.json","emission")):
  need(identity(captured[str(HERE/name)])==lock[key],"entire frozen producer: "+name)
 capture(root/BASE/"compose.py",BASE_COMPOSER)
 base=module(root/BASE/"compose.py","f64savedfix_whole_original2805_composer")
 base_lock=json.loads(read(root/BASE/"source-lock.json"))
 ancestor=base.inverse(parent,base_lock)
 regenerated,complete_parent_admission=base.compose_bytes(ancestor,root)
 need(regenerated==parent,"entire actual2805 parent regenerated with all old source predicates")
 common=module(root/base.COMMON,"f64savedfix_whole_original_structural")
 read(root/base.COMMON,base.COMMON_IDENTITY)
 em=module(HERE/"emit.py","f64savedfix_frozen_emitter")
 source,kernels,emission=em.generate(parent,root)
 need(kernels==captured[str(HERE/"kernels.hepta")] and emission==json.loads(captured[str(HERE/"emission.json")]),
      "entire frozen native kernels/emission regenerated")
 origin=builder_origin(root)
 builder=module(HERE/"build.py","f64savedfix_frozen_builder")
 effective,build_proof=builder.derive(root)
 need(build_proof==json.loads(captured[str(HERE/"build-derivation.json")]),"entire original native driver inverse")
 proof=check(parent,source,kernels,lock,root,base,common)
 bodies=functions(source)
 corruptions=[
  ("remove-complete-backward-fallback",source.replace(bodies[PREFIX+"previous_f64ad_backward"],b"",1)),
  ("revert-private-addend-priority",source.replace(bodies[PREFIX+"accumulate_body"],
    bodies[PREFIX+"accumulate_body"].replace(b'  v32:u64 = const() {"value":1}\n',b'  v32:u64 = const() {"value":0}\n',1),1)),
  ("change-complete-old-gradient-add",source.replace(bodies["half_addsub_f64"],
    bodies["half_addsub_f64"].replace(b'"value":2251799813685248}',b'"value":0}',1),1)),
  ("remove-private-constant-census",source.replace(bodies[PREFIX+"constant_retain"],b"",1)),
  ("remove-current-retained-clone",source.replace(bodies[PREFIX+"accumulate"],
    bodies[PREFIX+"accumulate"].replace(b'"value":2}',b'"value":0}',1),1)),
 ]
 controls=[]
 for name,candidate in corruptions:
  need(candidate!=source,"actual whole-source corruption: "+name)
  rebound=dict(lock,source=identity(candidate))
  try:check(parent,candidate,kernels,rebound,root,base,common)
  except (ValueError,KeyError) as exc:
   controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(exc),complete_candidate_identity_rebound=True))
  else:raise ValueError("corrupted source accepted: "+name)
 for path,raw in captured.items():need(read(path)==raw,"all complete physical sources unchanged")
 report=dict(schema="heptatorch.f64-saved-fix.source-admission.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent_source=identity(parent),source_sha256=identity(source)["sha256"],source=identity(source),functions=len(bodies),
  complete_emission=emission,complete_source_proof=proof,complete_actual_parent_admission=complete_parent_admission,
  complete_previous_builder_inverse=origin,complete_original_native_driver=build_proof,corruption_controls=controls,
  inputs={p:identity(r) for p,r in sorted(captured.items())},all_inputs_unchanged=True,
  native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 return source,report
def compose(parent_path,expected_parent_sha256=PARENT,repository=None):
 need(expected_parent_sha256==PARENT,"explicit exact actual2805 parent")
 path=Path(parent_path).absolute();parent=read(path,dict(bytes=PARENT_BYTES,sha256=PARENT))
 source,report=compose_bytes(parent,repository)
 need(read(path)==parent,"entire original parent physical bytes unchanged")
 report["inputs"][str(path)]=identity(parent);report["inputs"]=dict(sorted(report["inputs"].items()))
 return source,report
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--parent",type=Path,required=True);p.add_argument("--expected-parent-sha256",default=PARENT)
 p.add_argument("--repository",type=Path,default=ROOT);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,report=compose(a.parent,a.expected_parent_sha256,a.repository)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+chr(10))
 print(json.dumps({k:report[k] for k in ("status","source","functions")}),flush=True)
if __name__=="__main__":main()
