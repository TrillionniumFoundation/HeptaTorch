#!/usr/bin/env python3
"""Pure full-body derivation of the checked MSE scalar-capacity constructor."""
import argparse, hashlib, importlib.util, json, pathlib, re, stat, sys
HERE=pathlib.Path(__file__).resolve().parent
ORIGINAL_NAME="scalar_previous_typed_descriptor"
NEW_NAME="mse3608_capacity_descriptor"
PUBLIC_HELPER="mse3608_scalar_capacity"
ORIGINAL={"bytes":14438,"sha256":"41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"}
PARENT={"bytes":11638206,"sha256":"99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b"}
CHECKERS={
 "basis-call-checker.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
 "basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
 "basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
 "basis-dense-builder.py":{"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"}}
HEADER=b"hia-asm.v1 hepta.hia.program.v8 mse_scalar_capacity_v1\n"
WRAPPER="fn mse3608_scalar_capacity(s:mutbuf,requires:u64,broadcast_numel:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,requires:u64,broadcast_numel:u64)\n  zero:u64 = const() {\"value\":0}\n  pending:u64 = call(s,zero) {\"function\":\"getw\"}\n  failed:bool = compare.ne(pending,zero)\n  branch failed none() check_requires(s,requires,broadcast_numel)\nblock check_requires(rs:mutbuf,rr:u64,rn:u64)\n  one_r:u64 = const() {\"value\":1}\n  bad_requires:bool = compare.gt(rr,one_r)\n  branch bad_requires invalid_requires(rs) check_capacity(rs,rr,rn)\nblock invalid_requires(irs:mutbuf)\n  argument_error:u64 = const() {\"value\":2}\n  argument_refused:u64 = call(irs,argument_error) {\"function\":\"terror\"}\n  ret(argument_refused)\nblock check_capacity(cs:mutbuf,cr:u64,cn:u64)\n  max_elements:u64 = const() {\"value\":16777216}\n  too_large:bool = compare.gt(cn,max_elements)\n  branch too_large invalid_capacity(cs) allocate(cs,cr,cn)\nblock invalid_capacity(ics:mutbuf)\n  allocation_error:u64 = const() {\"value\":3}\n  allocation_refused:u64 = call(ics,allocation_error) {\"function\":\"terror\"}\n  ret(allocation_refused)\nblock allocate(as:mutbuf,ar:u64,an:u64)\n  zero_a:u64 = const() {\"value\":0}\n  one_a:u64 = const() {\"value\":1}\n  empty:bool = compare.eq(an,zero_a)\n  capacity_elements:u64 = select(empty,one_a,an)\n  four_a:u64 = const() {\"value\":4}\n  capacity_bytes:u64 = int.mul.wrap(capacity_elements,four_a)\n  shape_address:u64 = const() {\"value\":128}\n  result:u64 = call(as,zero_a,shape_address,ar,one_a,zero_a,capacity_bytes) {\"function\":\"mse3608_capacity_descriptor\"}\n  ret(result)\nblock none()\n  no_result:u64 = const() {\"value\":0}\n  ret(no_result)\nend\n"
def need(ok,why):
 if not ok: raise ValueError(why)
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=pathlib.Path(path); a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary source")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable entire read")
 return raw
def module(name):
 spec=importlib.util.spec_from_file_location("mse_capacity_"+name.replace("-","_"),HERE/name)
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def derive_descriptor(original):
 need(type(original) is bytes and pin(original)==ORIGINAL,"whole exact original scalar constructor")
 text=original.decode(); lines=text.splitlines(keepends=True)
 blocks=re.findall(r"^block ([A-Za-z_]\w*)\(([^)]*)\)$",text,re.M)
 need(len(blocks)==47 and max(len(p.split(",")) if p else 0 for _,p in blocks)==11,"all original blocks and limits")
 names={n for n,_ in blocks}; need("mse_capacity_" not in text,"fresh SSA namespace")
 steps=[];current=None;transformed=[]
 for line in lines:
  changed=line
  if line.startswith("fn "):
   need(line.startswith("fn "+ORIGINAL_NAME+"(") and line.count(") -> (u64)")==1,"whole original declaration")
   changed=line.replace("fn "+ORIGINAL_NAME+"(","fn "+NEW_NAME+"(",1).replace(") -> (u64)",",mse_capacity_b0:u64) -> (u64)",1)
  else:
   match=re.fullmatch(r"block ([A-Za-z_]\w*)\(([^)]*)\)\n",line)
   if match:
    current=match[1]
    changed="block "+current+"("+match[2]+",mse_capacity_"+current+":u64)\n"
   elif line.startswith("  branch ") or line.startswith("  jump "):
    need(current is not None,"terminator within original block")
    cap="mse_capacity_"+current
    def edge(m):
     need(m[1] in names,"original branch target")
     return m[1]+"("+m[2]+("," if m[2] else "")+cap+")"
    changed,count=re.subn(r"\b([A-Za-z_]\w*)\(([^)]*)\)",edge,line)
    need(count==(2 if line.startswith("  branch ") else 1),"complete original terminator")
   elif line=='  v597:u64 = call(v566,v596) {"function":"alloc"}\n':
    need(current=="b41","unique original data allocation block")
    changed='  v597:u64 = call(v566,mse_capacity_b41) {"function":"alloc"}\n'
  if changed!=line: steps.append({"before":line,"after":changed,"count":1})
  transformed.append(changed)
 result="".join(transformed)
 need(len(steps)==81,"all 1 declaration +47 block +32 terminator +1 allocation edits")
 forward=text
 for step in steps:
  need(forward.count(step["before"])==1,"unique complete forward edit")
  forward=forward.replace(step["before"],step["after"],1)
 need(forward==result,"whole forward reconstruction")
 inverse=result
 for step in reversed(steps):
  need(inverse.count(step["after"])==1,"unique complete inverse edit")
  inverse=inverse.replace(step["after"],step["before"],1)
 need(inverse.encode()==original,"entire old constructor inverse")
 need(result.count('call(v566,mse_capacity_b41) {"function":"alloc"}')==1,"only actual data allocation consumes capacity")
 need('v654:u64 = int.mul.wrap(v626,v623)' in result and 'v713:u64 = int.mul.wrap(v691,v712)' in result,"original logical span and gradient scratch arithmetic")
 need('v714:u64 = call(v682,v713) {"function":"alloc"}' in result,"original gradient scratch allocation")
 record={"schema":"heptatorch.mse-scalar-capacity.constructor-inverse.v1","original_function":ORIGINAL_NAME,"derived_function":NEW_NAME,
 "original":ORIGINAL,"derived":pin(result.encode()),"steps":steps,"complete_forward_and_inverse":True,
 "changed_allocation":"b41/v597 only: alloc(capacity_bytes); original numel*width computation retained",
 "logical_span_expression_unchanged":"b44/v654 = numel * width",
 "gradient_scratch_expression_unchanged":"b46/v713 = numel * 4",
 "old_max_block_parameters":11,"new_max_block_parameters":12,"original_limit":16}
 return result.encode(),record
def generate(original):
 derived,inverse=derive_descriptor(original)
 return HEADER+derived+WRAPPER.encode(),inverse
def compose(parent):
 lock_raw=read(HERE/"source-lock.json");lock=json.loads(lock_raw)
 files=lock["files"]
 expected=set(CHECKERS)|{"derive.py","basis-scalar-previous-typed-descriptor.hepta","scalar-capacity.hepta","descriptor-inverse.json","interface.json"}
 need(set(files)==expected,"complete exact source package")
 inputs={"source-lock.json":lock_raw}
 for name in sorted(files):
  raw=read(HERE/name);need(pin(raw)==files[name],"whole locked input "+name);inputs[name]=raw
  if name in CHECKERS:need(pin(raw)==CHECKERS[name],"whole original checker "+name)
 raw=read(parent);need(pin(raw)==PARENT,"whole exact actual MSE3608 source")
 C=module("basis-call-checker.py");S=module("basis-source-checker.py");A=module("basis-ssa-slot-checker.py");B=module("basis-dense-builder.py")
 base=C.functions(raw.decode());need(len(base)==3608 and ORIGINAL_NAME in base,"complete parent census")
 need(not {NEW_NAME,PUBLIC_HELPER}.intersection(base),"private namespace collision")
 need(base[ORIGINAL_NAME].encode()==inputs["basis-scalar-previous-typed-descriptor.hepta"],"actual complete old allocation body")
 kernels,inverse=generate(base[ORIGINAL_NAME].encode())
 need(kernels==inputs["scalar-capacity.hepta"] and inverse==json.loads(inputs["descriptor-inverse.json"]),"whole frozen generated package")
 definitions=B.parse_source(kernels)["definitions"]
 need(set(definitions)=={NEW_NAME,PUBLIC_HELPER},"exact two helper bodies")
 candidate=raw+b"".join(definitions.values());current=C.functions(candidate.decode())
 need(len(current)==3610 and all(current[n]==v for n,v in base.items()),"all 3608 original functions unchanged")
 need(candidate[:-sum(map(len,definitions.values()))]==raw,"entire parent byte inverse")
 calls=C.check_calls(base,current);dense=B.parse_source(candidate)
 need(dense["functions"]==3610 and {n:b.decode() for n,b in dense["definitions"].items()}==current,"complete original strict parser")
 max_slot=0
 for name,body in current.items():
  S.check_function(name,body.encode());slot=A.highest_slot(body.encode());need(slot<=2047,"original SSA ceiling");max_slot=max(max_slot,slot)
 controls=[]
 def reject(name,f):
  try:f()
  except ValueError as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
  else:raise ValueError("bad source admitted "+name)
 reject("duplicate_private_constructor",lambda:B.parse_source(candidate+definitions[NEW_NAME]))
 bad=dict(current);bad[PUBLIC_HELPER]=bad[PUBLIC_HELPER].replace("ar,one_a,zero_a,capacity_bytes)","ar,one_a,zero_a)",1)
 need(bad!=current,"real ABI corruption");reject("omitted_capacity_call_argument",lambda:C.check_calls(base,bad))
 corrupt=dict(current);corrupt[NEW_NAME]=corrupt[NEW_NAME].replace("call(v566,mse_capacity_b41)","call(v566,v596)",1)
 need(corrupt!=current,"real data allocation corruption")
 reject("discarded_data_capacity",lambda:need(corrupt[NEW_NAME].encode()==definitions[NEW_NAME],"whole constructor derivation changed"))
 corrupt=dict(current);corrupt[NEW_NAME]=corrupt[NEW_NAME].replace("call(v682,v713)","call(v682,mse_capacity_b46)",1)
 need(corrupt!=current,"real gradient allocation corruption")
 reject("capacity_wrongly_applied_to_gradient",lambda:need(corrupt[NEW_NAME].encode()==definitions[NEW_NAME],"whole gradient scratch derivation changed"))
 for name,before in inputs.items():need(read(HERE/name)==before,"all input bytes unchanged")
 need(read(parent)==raw,"parent whole bytes unchanged")
 proof={"schema":"heptatorch.mse-scalar-capacity.source.v1","status":"PASS_COMPLETE_SOURCE_ONLY","parent":PARENT,
 "source":pin(candidate),"kernels":pin(kernels),"functions":3610,"old_functions_unchanged":3608,"new_functions":sorted(definitions),
 "whole_parent_byte_inverse":True,"whole_constructor_inverse":inverse,"maximum_SSA_slot":max_slot,
 "new_constructor_SSA_slot":A.highest_slot(definitions[NEW_NAME]),"original_SSA_ceiling":2047,
 "original_max_block_parameters":16,"new_max_block_parameters":12,"complete_call_ABI_and_DAG":calls,
 "dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},
 "negative_controls":controls,"all_inputs_unchanged":True,"inputs":{n:pin(b) for n,b in inputs.items()},
 "public_MSE_dispatch_unchanged":True,"constructor_not_yet_called_by_public_MSE":True,"native_compilation_executed":False,
 "Torch_executed":False,"numerical_tests_executed":False,"numerical_qualification_transferred":False}
 return candidate,proof
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 raw,proof=compose(a.parent);out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=False)
 (out/"aggregate.hepta").write_bytes(raw);pr=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode();(out/"source-admission.json").write_bytes(pr)
 need(read(out/"aggregate.hepta")==raw and read(out/"source-admission.json")==pr,"whole generated output readback")
 print(json.dumps({k:proof[k] for k in ("status","source","functions","old_functions_unchanged","maximum_SSA_slot","new_constructor_SSA_slot")}),flush=True)
if __name__=="__main__":main()

