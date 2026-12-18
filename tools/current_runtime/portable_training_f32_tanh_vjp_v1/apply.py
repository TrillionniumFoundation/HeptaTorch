#!/usr/bin/env python3
"""Admit a complete one-function successor with the original structural checkers."""
import argparse,hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
PACKAGE=Path(__file__).resolve().parent
ROOT=PACKAGE.parents[2]
HERE=ROOT/"tools/current_runtime/rankn_f32_tanh_vjp_fma_v1"
OLD_ROOT=ROOT
PARENT_PROOF=dict(bytes=372997,sha256="50d1c86a8d00d136f4aa037692c21abd1b6fd8fd478a7bf8276a9320712dd929")
READONLY=("f64binaryad_node_valid","f64sgd3150_empty_leaf","f64sgd3150_layout_admitted",
 "f64opt3147_parameter_valid","f64clonejoin_parent_valid","f64elementary3112_input_valid","f64inplacead_node_valid")
CAPTURE={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
 identity=pin(raw);need(CAPTURE.setdefault(str(p),identity)==identity,"unchanged reread "+str(p));return raw
def module(path,name):
 raw=read(path);spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
 need(read(path)==raw,"complete loaded module unchanged");return m
def save(path,value):
 with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def compose(parent_path,parent_proof_path):
 lock_raw=read(HERE/"inputs-lock.json");lock=json.loads(lock_raw)
 need(lock["schema"]=="heptatorch.f32-tanh-vjp-fma.complete-inputs.v1","source lock")
 for name,want in lock["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"contained source input")
  need(pin(read(HERE/rel))==want,"whole own source "+name)
 original=read(parent_path);proof_raw=read(parent_proof_path)
 parent_admission=module(PACKAGE/"parent_admission.py","portable_fma_actual_parent_admission")
 portable_parent=parent_admission.admit(parent_path,parent_proof_path,proof_raw,read)
 proof=json.loads(proof_raw)
 need(proof["status"]=="PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY" and proof["functions"]==3395 and proof["source"]==pin(original)
  and proof["all_complete_inputs_unchanged"] and proof["all3395_function_SSA_checked"],"actual complete original source admission")
 for collection in ("inputs","parents"):
  for path,want in proof[collection].items():need(pin(read(path))==want,"every complete original producer and parent "+path)
 G=module(HERE/"graft.py","f32_tanh_vjp_fma_complete_graft")
 S=module(HERE/"basis-source-checker.py","f32_tanh_vjp_fma_original_ssa")
 C=module(HERE/"basis-call-checker.py","f32_tanh_vjp_fma_original_calls")
 V=module(HERE/"basis-ssa-slot-checker.py","f32_tanh_vjp_fma_original_slots")
 structure=module(OLD_ROOT/"tools/current_runtime/f64_training_joint3368_v2/structure.py","f32_tanh_vjp_fma_original_structure")
 P=module(OLD_ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py","f32_tanh_vjp_fma_original_parser")
 candidate,graft=G.generate(original);before,after=G.functions(original),G.functions(candidate)
 highest=0
 for name,body in after.items():
  S.check_function(name,body);slot=V.highest_slot(body);need(slot<=2047,"original native SSA slot ceiling "+name);highest=max(highest,slot)
 parsed=P.parse_source(candidate)
 need(parsed["definitions"]==after and not parsed["imports"] and not parsed["exports"],"whole strict standalone parse")
 abi=C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 structural=structure.structural(original,candidate)
 forbidden=(b'"function":"putw"',b'"function":"put4"',b'"function":"terror"',b'"function":"typed_store"',b'"function":"so_put"',
  b"buffer.store(",b"buffer.store_bytes(",b"buffer.try_new(",b"owner.drop(")
 readonly={}
 for name in READONLY:
  old_closure,old_ext=structure.closure(before,[name],set());closure,ext=structure.closure(after,[name],set())
  need(not ext and not old_ext and old_closure==closure,"whole inherited readonly selector closure unchanged "+name)
  need(all(not any(t in after[n] for t in forbidden) for n in closure),"original readonly purity "+name);readonly[name]=closure
 scalar_closure,external=structure.closure(after,["fmaf"],set())
 need(not external,"existing complete scalar FMA closure")
 complete_scalar={}
 for name,want in scalar_closure.items():
  body=after[name];need(body==before[name],"entire existing scalar function unchanged")
  signature=re.match(rb"^fn \w+\(([^)]*)\)",body)[1]
  need(all(x.split(b":")[1]==b"u64" for x in signature.split(b",") if x),"scalar FMA signature cannot carry Owner or buffers")
  instructions=b"\n".join(line for line in body.splitlines() if line.startswith(b"  "))
  need(not any(t in instructions for t in (b"buffer.",b"owner.",b"region.",b"memory.",b"trace.",b'"function":"terror"')),"FMA closure no memory or Owner operation")
  complete_scalar[name]=dict(identity=want,body=body.decode())
 controls=[]
 def reject(label,callback):
  try:callback()
  except (ValueError,KeyError) as error:controls.append(dict(name=label,status="PASS_EXPECTED_REJECTION",error=str(error)))
  else:raise ValueError("corruption accepted: "+label)
 old,new=G.bodies()
 for label,bad in (
  ("old-split-derivative",old),
  ("wrong-sign-mask",new.replace(b'"value":2147483648}',b'"value":0}',1)),
  ("wrong-fma-sign-argument",new.replace(b"call(tanh_negative,tanh_saved_output,tanh_one)",b"call(tanh_saved_output,tanh_saved_output,tanh_one)",1)),
  ("changed-outer-gradient-multiply",new.replace(b'call(tanh_gradient,tanh_derivative) {"function":"mulf"}',b'call(tanh_gradient,tanh_derivative) {"function":"addf"}',1)),
  ("changed-sigmoid",new.replace(b'call(sigmoid_left,sigmoid_saved_output) {"function":"mulf"}',b'call(sigmoid_left,sigmoid_saved_output) {"function":"addf"}',1))):
  need(bad!=new,"real whole-body mutation "+label);damaged=candidate.replace(new,bad,1)
  reject(label,lambda damaged=damaged:G.validate(original,damaged))
 missing_arg=new.replace(b"call(tanh_negative,tanh_saved_output,tanh_one)",b"call(tanh_negative,tanh_saved_output)",1)
 bad_map=dict(after);bad_map[G.NAME]=missing_arg
 reject("original-full-call-ABI",lambda:C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in bad_map.items()}))
 duplicate=new.replace(b"  tanh_sign:u64",b"  tanh_one:u64",1)
 reject("original-full-SSA-definition",lambda:S.check_function(G.NAME,duplicate))
 unrelated=candidate.replace(after["fmaf"],b"",1)
 reject("remove-existing-whole-fmaf",lambda:G.validate(original,unrelated))
 need(len(controls)==8,"all actual source corruptions rejected")
 for path,want in tuple(CAPTURE.items()):need(pin(read(path))==want,"all full inputs unchanged after checks")
 return candidate,dict(schema="heptatorch.f32-tanh-vjp-fma.source.v1",status="PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY",
  functions=3395,source=pin(candidate),parent=pin(original),graft=graft,parent_source_admission=pin(proof_raw),
  parent_source_path=str(parent_path),parent_source_report_path=str(parent_proof_path),
  parent_report=proof,portable_parent_admission=portable_parent,
  all_complete_inputs_unchanged=True,all3395_function_SSA_checked=True,
  actual_source_highest_SSA_slot=highest,original_native_highest_SSA_slot_limit=2047,
  complete_internal_call_ABI_and_DAG=abi,strict_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
  structure=structural,readonly_selection_closures=readonly,complete_existing_fmaf_closure=complete_scalar,
  corruption_controls=controls,inputs=dict(CAPTURE),parents={str(parent_path):pin(original)},
  parent_producer_reexecuted=False,native_built=False,native_executed=False,Torch_executed=False,
  numerical_qualification_transferred=False,runtime_qualified=False)
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 parser.add_argument("--parent",type=Path,required=True);parser.add_argument("--parent-proof",type=Path,required=True);parser.add_argument("--output",type=Path,required=True)
 a=parser.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated no-bytecode source execution")
 a.output.mkdir(parents=True,exist_ok=False)
 try:
  source,report=compose(a.parent,a.parent_proof)
  with (a.output/"aggregate.hepta").open("xb") as stream:stream.write(source)
  save(a.output/"source-admission.json",report)
  print(json.dumps({k:report[k] for k in ("status","source","functions","actual_source_highest_SSA_slot")}),flush=True)
  return 0
 except BaseException:
  save(a.output/"source-failure.json",dict(status="FAIL_SOURCE_RETAINED",error=traceback.format_exc(),inputs=CAPTURE));raise
if __name__=="__main__":raise SystemExit(main())

