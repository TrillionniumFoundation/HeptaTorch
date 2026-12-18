#!/usr/bin/env python3
"""Compose public CPU F32 MSE from the complete qualified L1 source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=11625678,sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
CHECKERS={
 "basis-call-checker.py":dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"),
 "basis-source-checker.py":dict(bytes=9493,sha256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
 "basis-ssa-slot-checker.py":dict(bytes=3762,sha256="512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"),
 "basis-dense-builder.py":dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71")}
NEW={"mse3602_tensor","mse3602_binary","mse3602_scalar_binary","mse3602_command","mse3602_emit","mse3602_previous_command"}
HELPERS={"tensor.hepta","binary.hepta","scalar-binary.hepta","wire.hepta","emit.hepta"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"unchanged complete read")
 return b
def module(name):
 s=importlib.util.spec_from_file_location("mse_source_"+name.replace("-","_"),HERE/name);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def compose(parent):
 lock_raw=read(HERE/"source-lock.json");lock=json.loads(lock_raw)
 expected=set(CHECKERS)|HELPERS|{"compose.py","command.hepta","helper-derivations.json","interface.json","official/Loss.cpp","official/LICENSE","official/source-index.json"}
 need(set(lock["files"])==expected,"all exact declared inputs")
 inputs={"source-lock.json":lock_raw}
 for name in sorted(expected):
  raw=read(HERE/name);need(pin(raw)==lock["files"][name],"whole locked source "+name)
  if name in CHECKERS:need(pin(raw)==CHECKERS[name],"original full source checker")
  inputs[name]=raw
 raw=read(parent);need(pin(raw)==PARENT,"whole original L1 parent")
 C=module("basis-call-checker.py");S=module("basis-source-checker.py");A=module("basis-ssa-slot-checker.py");B=module("basis-dense-builder.py")
 base=C.functions(raw.decode());need(len(base)==3602 and not NEW.intersection(base),"entire parent and new namespace")
 need('const() {"value":60121}' not in raw.decode(),"unused public MSE opcode")
 interface=json.loads(inputs["interface.json"]);need(interface["functions"]==3608 and interface["public_opcode"]==60121 and interface["input_dtype"]==interface["target_dtype"]=="F32" and interface["reductions"]==dict(none=0,mean=1,sum=2),"declared MSE interface")
 derivations=json.loads(inputs["helper-derivations.json"]);need(set(derivations)==HELPERS,"all five complete helper inverses")
 additions={};inverses={}
 for name in sorted(HELPERS):
  row=derivations[name];old=base[row["original_function"]];need(pin(old.encode())==row["original"],"whole original helper")
  body=old
  for step in row["steps"]:
   need(body.count(step["before"])==step["count"],"whole helper edit count");body=body.replace(step["before"],step["after"],step["count"])
  need((row["header"]+body).encode()==inputs[name] and pin(body.encode())==row["derived_body"] and pin(inputs[name])==row["file"],"complete derived helper")
  restored=body
  for step in reversed(row["steps"]):
   need(restored.count(step["after"])==step["count"],"whole inverse count");restored=restored.replace(step["after"],step["before"],step["count"])
  need(restored==old,"whole original helper inverse")
  bodies=C.functions(inputs[name].decode());need(set(bodies)=={row["new_function"]},"one complete helper")
  additions.update(bodies);inverses[row["new_function"]]=dict(original=row["original"],derived=row["derived_body"],complete_original_inverse=True)
 replacement=C.functions(inputs["command.hepta"].decode());need(set(replacement)=={"command"},"one public dispatcher")
 additions["mse3602_previous_command"]=base["command"].replace("fn command(","fn mse3602_previous_command(",1)
 need(set(additions)==NEW,"all six complete additions")
 need(raw.decode().count(base["command"])==1,"one original dispatcher")
 candidate=raw.decode().replace(base["command"],replacement["command"],1)+"".join(additions.values())
 current=C.functions(candidate);need(len(current)==3608 and set(current)==set(base)|NEW,"whole successor census")
 need(all(current[n]==b for n,b in base.items() if n!="command"),"all 3601 other original bodies unchanged")
 restored=candidate
 for body in additions.values():need(restored.count(body)==1,"unique full addition");restored=restored.replace(body,"",1)
 need(restored.count(replacement["command"])==1,"unique full dispatcher")
 restored=restored.replace(replacement["command"],base["command"],1).encode();need(restored==raw,"complete parent byte inverse")
 calls=C.check_calls(base,current);dense=B.parse_source(candidate.encode())
 need(dense["functions"]==3608 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"every source byte parsed")
 highest=0
 for name,body in current.items():
  S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"original SSA ceiling");highest=max(highest,slot)
 controls=[]
 def reject(name,f):
  try:f()
  except ValueError as e:controls.append(dict(name=name,status="REJECTED",error=str(e)))
  else:raise ValueError("invalid source admitted "+name)
 reject("duplicate_MSE_function",lambda:B.parse_source(candidate.encode()+current["mse3602_tensor"].encode()))
 missing=dict(current);del missing["mse3602_tensor"];reject("missing_MSE_helper",lambda:C.check_calls(base,missing))
 wrong=dict(current);wrong["mse3602_tensor"]=wrong["mse3602_tensor"].replace("call(as,square_operation,ad,ad)","call(as,square_operation,ad)",1)
 need(wrong!=current,"real square-call ABI corruption");reject("wrong_square_call_ABI",lambda:C.check_calls(base,wrong))
 need(len(controls)==3,"all original forms of negative controls")
 for name,before in inputs.items():need(read(HERE/name)==before,"all complete source inputs unchanged")
 need(read(parent)==raw,"complete parent unchanged")
 proof=dict(schema="heptatorch.mse-loss3608.source.v1",status="PASS_COMPLETE_MSE_SOURCE_ONLY",parent=PARENT,source=pin(candidate.encode()),functions=3608,added_functions=sorted(NEW),routed_functions=["command"],unchanged_parent_functions=3601,whole_parent_byte_inverse=True,whole_previous_command_inverse=additions["mse3602_previous_command"].replace("fn mse3602_previous_command(","fn command(",1)==base["command"],complete_helper_inverses=inverses,complete_call_ABI_and_DAG=calls,highest_SSA_slot=highest,original_SSA_ceiling=2047,original_max_block_arguments=16,dense_envelope={k:dense[k] for k in ("functions","blocks","instructions")},negative_controls=controls,inputs={n:pin(b) for n,b in sorted(inputs.items())},all_inputs_unchanged=True,all_prior_math_autograd_saved_and_lifetime_bodies_unchanged=True,public_opcode=60121,reductions=dict(none=0,mean=1,sum=2),native_compilation_executed=False,numerical_tests_executed=False,numerical_qualification_transferred=False,public_MSE_API_qualified=False,full_PyTorch_rewrite_complete=False)
 return candidate.encode(),proof
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked producer")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw,proof=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(raw);out=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode();(a.output/"source-admission.json").write_bytes(out)
 need(read(a.output/"aggregate.hepta")==raw and read(a.output/"source-admission.json")==out,"complete emitted source and proof")
 print(json.dumps({k:proof[k] for k in ("status","source","functions","whole_parent_byte_inverse")}),flush=True)
if __name__=="__main__":main()
