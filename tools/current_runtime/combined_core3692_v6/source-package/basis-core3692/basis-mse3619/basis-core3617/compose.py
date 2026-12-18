#!/usr/bin/env python3
"""Generate and verify the complete MSE graph core using unchanged HIA source gates."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=11638206,sha256="99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b")
SOURCE=dict(bytes=11670633,sha256="e16b76e77da0d0c11f6b7452325da704a50c995fb5dc5b2805420beab651b707")
CHANGED={"mse3602_tensor","partial_apply_node","record_body"}
CHECKERS={
"basis-call-checker.py":dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"),
"basis-source-checker.py":dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
"basis-ssa-slot-checker.py":dict(bytes=3762,sha256="512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
"basis-dense-builder.py":dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71")}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b
def module(path,label):
 sp=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def compose(parent,out):
 locked=read(HERE/"source-lock.json");lock=json.loads(locked);inputs={"source-lock.json":locked}
 actual={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
 need(actual==set(lock["files"])|{"source-lock.json"},"entire exact source package")
 for name,want in lock["files"].items():
  p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"relative source name")
  inputs[name]=read(HERE/p);need(pin(inputs[name])==want,"whole locked source "+name)
 for name,want in CHECKERS.items():need(pin(inputs[name])==want,"complete original source checker")
 original=read(parent);need(pin(original)==PARENT,"whole original 3608 parent")
 inverse=json.loads(inputs["generator-inverse.json"]);old=inputs["basis-generate.py"];new=inputs["producer-source.py"]
 need(pin(old)==inverse["original"] and pin(new)==inverse["derived"],"whole original generator and producer")
 back=new.decode()
 for e in reversed(inverse["changes"]):
  need(back.count(e["after"])==e["count"],"exact complete producer inverse count")
  back=back.replace(e["after"],e["before"])
 need(back.encode()==old,"every original generator byte restored, including literal indentation")
 C=module(HERE/"basis-call-checker.py","mse_node_calls")
 S=module(HERE/"basis-source-checker.py","mse_node_source")
 A=module(HERE/"basis-ssa-slot-checker.py","mse_node_ssa")
 B=module(HERE/"basis-dense-builder.py","mse_node_dense")
 base=C.functions(original.decode());need(len(base)==3608,"whole parent function population")
 capacity=module(HERE/"capacity/derive.py","mse_capacity_source")
 capacity_source,capacity_proof=capacity.compose(parent)
 need(capacity_proof["status"]=="PASS_COMPLETE_SOURCE_ONLY" and capacity_proof["old_functions_unchanged"]==3608 and capacity_proof["whole_parent_byte_inverse"] and capacity_proof["all_inputs_unchanged"] and len(capacity_proof["negative_controls"])==4 and all(c["status"]=="REJECTED" for c in capacity_proof["negative_controls"]),"complete original allocation source gate")
 G=module(HERE/"producer.py","mse_complete_source_producer")
 candidate,generation=G.generate(parent,out)
 need(pin(candidate)==SOURCE and generation["whole_parent_byte_inverse"],"exact complete successor and parent inverse")
 current=C.functions(candidate.decode());need(len(current)==3617 and {n for n in base if current[n]!=base[n]}==CHANGED,"exact three guarded replacements")
 additions=set(current)-set(base);need(len(additions)==9 and additions==set(generation["added_functions"]),"all nine actual added functions")
 for name in additions|CHANGED:
  expected=C.functions(inputs["functions/"+name+".hepta"].decode())
  need(set(expected)=={name} and expected[name]==current[name],"every complete generated HIA function")
 cap=C.functions(capacity_source.decode())
 for name in ("mse3608_capacity_descriptor","mse3608_scalar_capacity"):need(current[name]==cap[name],"complete checked capacity constructor bytes")
 calls=C.check_calls(base,current);dense=B.parse_source(candidate)
 need(dense["functions"]==3617 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"all source bytes admitted by original strict parser")
 highest=0
 for name,body in current.items():
  S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"unchanged original SSA ceiling");highest=max(highest,slot)
 controls=[]
 def reject(name,fn):
  try:fn()
  except ValueError as e:controls.append(dict(name=name,status="REJECTED",error=str(e)))
  else:raise ValueError("bad source accepted "+name)
 reject("duplicate_MSE_gradient_function",lambda:B.parse_source(candidate+current["mse3608_gradient_word"].encode()))
 missing=dict(current);del missing["mse3608_backward"];reject("missing_MSE_VJP",lambda:C.check_calls(base,missing))
 wrong=dict(current);wrong["mse3608_backward"]=re.sub(r'call\(([^)]*),[^,)]*\) \{"function":"mse3608_gradient_word"\}',r'call(\1) {"function":"mse3608_gradient_word"}',wrong["mse3608_backward"],count=1)
 need(wrong!=current,"actual VJP call corruption");reject("wrong_MSE_VJP_call_ABI",lambda:C.check_calls(base,wrong))
 for name,b in inputs.items():need(read(HERE/name)==b,"all whole source files unchanged")
 need(read(parent)==original and read(out/"aggregate.hepta")==candidate,"whole parent and output unchanged")
 proof=dict(schema="heptatorch.mse-native-node3617.source.v2",status="PASS_COMPLETE_MSE_GRAPH_CORE_SOURCE_ONLY",
 parent=PARENT,source=SOURCE,functions=3617,added_functions=sorted(additions),changed_functions=sorted(CHANGED),
 unchanged_parent_functions=3605,whole_parent_byte_inverse=True,whole_producer_inverse=True,
 complete_cloned_helper_inverses=generation["complete_cloned_helper_inverses"],capacity_source_proof=capacity_proof,
 complete_call_ABI_and_DAG=calls,dense_envelope={k:dense[k] for k in ("functions","blocks","instructions")},
 highest_SSA_slot=highest,original_SSA_ceiling=2047,original_max_block_arguments=16,
 public_opcode=60121,graph_tags=[63280,63281,63282],reductions=dict(none=0,mean=1,sum=2),
 public_wire_and_original_numeric_helpers_unchanged=True,negative_controls=controls,
 incoming_owned_and_direct_hooks_required=True,all_inputs_unchanged=True,inputs={n:pin(b) for n,b in sorted(inputs.items())},
 native_compilation_executed=False,numerical_tests_executed=False,numerical_qualification_transferred=False,
 public_MSE_API_qualified=False,full_PyTorch_rewrite_complete=False)
 return candidate,proof
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked producer")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 raw,proof=compose(a.parent,a.output)
 with (a.output/"source-admission.json").open("x") as f:f.write(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:proof[k] for k in ("status","source","functions","whole_parent_byte_inverse","highest_SSA_slot")}),flush=True)
if __name__=="__main__":main()
