#!/usr/bin/env python3
"""Compose the complete public MSE graph and its two explicit incoming edges."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=11625678,sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
CORE=dict(bytes=11670633,sha256="e16b76e77da0d0c11f6b7452325da704a50c995fb5dc5b2805420beab651b707")
HOOKED=dict(bytes=11677305,sha256="e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195")
SOURCE=dict(bytes=11677336,sha256="6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return raw
def module(path,label):
 sp=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def save(path,doc):
 with path.open("x") as f:f.write(json.dumps(doc,sort_keys=True,indent=2,allow_nan=False)+"\n")
def compose(parent,out):
 inputs={"source-lock.json":read(HERE/"source-lock.json")};lock=json.loads(inputs["source-lock.json"])
 need({str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}==set(lock["files"])|{"source-lock.json"},"complete exact source package")
 for name,want in lock["files"].items():
  path=Path(name);need(not path.is_absolute() and ".." not in path.parts,"ordinary relative source name")
  inputs[name]=read(HERE/name);need(pin(inputs[name])==want,"entire source input "+name)
 original=read(parent);need(pin(original)==PARENT,"whole admitted 3602 source parent")
 out.mkdir(parents=True,exist_ok=False)
 legacy=module(HERE/"basis-mse3608/compose.py","mse3619_legacy")
 old,oldproof=legacy.compose(parent)
 need(oldproof["status"]=="PASS_COMPLETE_MSE_SOURCE_ONLY" and oldproof["functions"]==3608 and oldproof["whole_parent_byte_inverse"] and oldproof["whole_previous_command_inverse"] and oldproof["unchanged_parent_functions"]==3601 and oldproof["all_prior_math_autograd_saved_and_lifetime_bodies_unchanged"] and oldproof["all_inputs_unchanged"] and len(oldproof["added_functions"])==6 and len(oldproof["complete_helper_inverses"])==5 and all(r["complete_original_inverse"] for r in oldproof["complete_helper_inverses"].values()) and len(oldproof["negative_controls"])==3 and all(r["status"]=="REJECTED" for r in oldproof["negative_controls"]),"complete original 3608 source gate")
 oldout=out/"basis3608";oldout.mkdir();(oldout/"aggregate.hepta").write_bytes(old);save(oldout/"source-admission.json",oldproof)
 core=module(HERE/"basis-core3617/compose.py","mse3619_core")
 body,coreproof=core.compose(oldout/"aggregate.hepta",out/"core3617")
 need(pin(body)==CORE and coreproof["status"]=="PASS_COMPLETE_MSE_GRAPH_CORE_SOURCE_ONLY" and coreproof["whole_parent_byte_inverse"] and coreproof["whole_producer_inverse"] and coreproof["all_inputs_unchanged"] and len(coreproof["negative_controls"])==3 and all(r["status"]=="REJECTED" for r in coreproof["negative_controls"]),"complete dedicated-node core source gate")
 save(out/"core3617/source-admission.json",coreproof)
 hooks=module(HERE/"basis-hooks/compose.py","mse3619_hooks")
 hooked,hookproof=hooks.compose(out/"core3617/aggregate.hepta")
 need(pin(hooked)==HOOKED and hookproof["status"]=="PASS_COMPLETE_SOURCE_ONLY" and hookproof["functions"]==3619 and hookproof["whole_parent_byte_inverse"] and hookproof["original_functions_unchanged"]==3615 and hookproof["all_inputs_unchanged"] and len(hookproof["negative_controls"])==5 and all(r["status"]=="REJECTED" for r in hookproof["negative_controls"]),"complete original contribution hooks")
 hookout=out/"hooked3619";hookout.mkdir();(hookout/"aggregate.hepta").write_bytes(hooked);save(hookout/"source-admission.json",hookproof)
 inverse=json.loads(inputs["edge/whole-inverse.json"]);before=inputs["edge/basis-mse3608_backward.hepta"];after=inputs["edge/mse3608_backward.hepta"]
 need(pin(before)==inverse["original"] and pin(after)==inverse["derived"] and inverse["source"]==HOOKED and inverse["candidate"]==SOURCE and len(inverse["edits"])==2,"complete actual edge caller identities")
 forward=before.decode()
 for e in inverse["edits"]:
  need(forward.count(e["before"])==e["count"]==1,"one exact edge call line")
  forward=forward.replace(e["before"],e["after"])
 need(forward.encode()==after,"complete edge body derivation")
 back=after.decode()
 for e in reversed(inverse["edits"]):
  need(back.count(e["after"])==e["count"],"exact full edge inverse");back=back.replace(e["after"],e["before"])
 need(back.encode()==before and hooked.count(before)==1,"whole original edge body inverse")
 candidate=hooked.replace(before,after,1)
 need(pin(candidate)==SOURCE and candidate.count(after)==1 and candidate.replace(after,before,1)==hooked,"whole final source and exact previous aggregate inverse")
 C=module(HERE/"basis-core3617/basis-call-checker.py","mse3619_calls")
 S=module(HERE/"basis-core3617/basis-source-checker.py","mse3619_source")
 A=module(HERE/"basis-core3617/basis-ssa-slot-checker.py","mse3619_ssa")
 B=module(HERE/"basis-core3617/basis-dense-builder.py","mse3619_dense")
 prior=C.functions(hooked.decode());current=C.functions(candidate.decode())
 need(len(current)==3619 and {n for n in prior if prior[n]!=current[n]}=={"mse3608_backward"},"complete 3618 other bodies unchanged")
 calls=C.check_calls(prior,current);dense=B.parse_source(candidate)
 need(dense["functions"]==3619 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"complete original strict parser")
 highest=0
 for name,body in current.items():
  S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"unchanged original SSA ceiling");highest=max(highest,slot)
 controls=[]
 def reject(name,fn):
  try:fn()
  except ValueError as e:controls.append(dict(name=name,status="REJECTED",error=str(e)))
  else:raise ValueError("corruption admitted "+name)
 reject("duplicate_explicit_edge_VJP",lambda:B.parse_source(candidate+after))
 wrong=dict(current);wrong["mse3608_backward"]=wrong["mse3608_backward"].replace("call(element_s,element_b,m26,m38)","call(element_s,element_b,m26)",1)
 need(wrong!=current,"real edge ABI mutation");reject("second_edge_missing_operand",lambda:C.check_calls(prior,wrong))
 def exact_edge_contract(body):
  need(body==after,"entire explicit-edge caller body")
 corrupt=after.replace(b'{"function":"incoming_gadd_second"}',b'{"function":"incoming_gadd_first"}',1)
 need(corrupt!=after,"real duplicate-edge mutation");reject("same_parent_second_edge_misdirected",lambda:exact_edge_contract(corrupt))
 for name,raw in inputs.items():need(read(HERE/name)==raw,"all complete source inputs unchanged")
 need(read(parent)==original,"entire original public parent unchanged")
 (out/"aggregate.hepta").write_bytes(candidate);need(read(out/"aggregate.hepta")==candidate,"complete aggregate output readback")
 proof=dict(schema="heptatorch.mse-native-node3619.source.v4",status="PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY",
 source=SOURCE,parent=PARENT,functions=3619,public_opcode=60121,graph_tags=[63280,63281,63282],
 reductions=dict(none=0,mean=1,sum=2),whole_source_chain_byte_inverses=True,
 source_chain=dict(original3608=oldproof,core3617=coreproof,contribution_hooks3619=hookproof,explicit_two_edges=inverse),
 explicit_edge_slots=[0,1],same_parent_edges_preserved=True,actual_reduced_scalar_data_capacity=True,
 original_public_wire_and_numeric_rules_unchanged=True,original_SSA_ceiling=2047,original_max_block_arguments=16,
 highest_SSA_slot=highest,complete_call_ABI_and_DAG=calls,dense_envelope={k:dense[k] for k in ("functions","blocks","instructions")},
 negative_controls=controls,all_inputs_unchanged=True,inputs={n:pin(b) for n,b in sorted(inputs.items())},
 numerical_qualification_transferred=False,native_compilation_executed=False,numerical_tests_executed=False,
 public_MSE_API_qualified=False,full_PyTorch_rewrite_complete=False)
 return candidate,proof
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B required")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 _,proof=compose(a.parent,a.output);save(a.output/"source-admission.json",proof)
 print(json.dumps({k:proof[k] for k in ("status","source","functions","whole_source_chain_byte_inverses","highest_SSA_slot")}),flush=True)
if __name__=="__main__":main()

