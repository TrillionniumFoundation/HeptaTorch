"""Complete old private results under all original dtype/root/incarnation/scratch words."""
import json,sys,types,hashlib,ast,gzip
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError("complete audit private contract: "+m)
def module(path,name,read):
 raw=read(path);mod=types.ModuleType(name);mod.__file__=str(path);sys.modules[name]=mod
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__);return mod,raw
def prove(a,h,G,C,M,successor_here,source_sha256,canonical_sha256,bind=None):
 successor_here=Path(successor_here);input_rows={}
 def bound(path):
  path=Path(path);raw=path.read_bytes();pin=sha(raw)
  if bind is not None:
   verified=bind(path,pin);need(verified==raw,"complete externally bound source member "+str(path))
  input_rows[str(path)]=dict(bytes=len(raw),sha256=pin)
  return raw
 for path in sorted((successor_here/"constructor_joint_v1").rglob("*")):
  if path.is_file():bound(path)
 for relative in("constructor_domain.py","constructor-domain-pins.json","../successor_image16_v1/fe_partition.py","../successor_image16_v1/bounded_guard.py"):bound(successor_here/relative)
 ctor,raw=module(successor_here/"constructor_domain.py","_s4_audit_whole_constructor_private_domain",bound)
 need(sha(raw)=="a0d966cfaaebab39dc06cc75e540b04c030d36a834c56df80436581b1c093943","complete independently qualified constructor domain")
 pinraw=(ctor.HERE/"constructor-domain-pins.json").read_bytes();need(sha(pinraw)==ctor.PINS_SHA,"whole original pin set");pins=json.loads(pinraw)
 partition=ctor.load_partition(ctor.HERE.parent/"successor_image16_v1/fe_partition.py");guard=partition.load_guard(ctor.HERE.parent/"successor_image16_v1/bounded_guard.py")
 joint,payload=ctor.load_joint();previous=ctor.native_functions(gzip.decompress(payload["previous-runtime.hepta.gz"]));jp=json.loads(payload["joint-pins.json"])
 pins,delta=joint.geometry_delta(a,h,previous,guard,pins,jp);pins["leaf_closure"]=jp["leaf_closure"]
 for group in("private_chain","geometry","changed_and_aliases"):
  for name,want in pins[group].items():
   if group=="private_chain"and name=="private_tensor":
    need(sha(a[name])=="bf6ea5d0fcb91c64e125b1fdef53c60a15aa5827914048ed81672ebc958f8ea6","complete actual outer private wrapper")
    old=a["owned_rankn_adam_previous_private_tensor"].replace(b"fn owned_rankn_adam_previous_private_tensor(",b"fn private_tensor(",1);need(sha(old)==want,"complete previous private wrapper alias")
   else:need(sha(a[name])==want,"complete actual dependency "+name)
 alias=ctor.alias(a,h,"rankn_previous_private_tensor","private_tensor")
 ordinary={"getw","dptr","rankn_previous_private_tensor",ctor.GEOMETRY,"scanad3845_leaf_strict"}
 inlined=set(pins["private_chain"])|{"owned_rankn_adam_previous_private_tensor","private_tensor"}
 extra_names=sorted({name.decode()for root in inlined-ordinary for name in ctor.CALL.findall(a[root])}-inlined-ordinary)
 extras={name:M["lemmas"].readonly_closure(a,name,G)for name in extra_names}
 print(json.dumps(dict(stage="whole-additional-readonly-cutset",roots=extra_names,all_complete_closures=[v["complete_function_count"]for v in extras.values()])),flush=True)
 text=raw.decode();node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=="private_base_proof");before=ast.get_source_segment(text,node)+"\n";after=before
 edits=[
  ('def private_base_proof(actual, guard, partition, pins):','def private_tensor_proof(actual, guard, partition, pins):'),
  (' | {"owned_rankn_adam_previous_private_tensor"}',' | {"owned_rankn_adam_previous_private_tensor", "private_tensor"}'),
  ('576: 0, 32:', '576: CURRENT_DTYPE, 32:'),
  ('make_vm, "rankn_adview_common_private_base",','make_vm, TARGET_ROOT,'),
  ('rank_bounds=[0, 4], dtype=0,','rank_bounds=[0, 4], dtype=CURRENT_DTYPE,'),
  ('                                  64: node,','                                  64: guard.Symbol("all-original-root-word"),'),
  ('guard.Symbol("original-descriptor-incarnation", minimum=1)','guard.Symbol("original-descriptor-incarnation")'),
  ('                vm = guard.GuardVM(actual, readers=', '                def readonly_extra(name):\n                    def result(args):\n                        need(args and args[0] == state, "complete arbitrary-argument readonly callee owner")\n                        return guard.Symbol("all-u64-normal-returns-" + name + repr(args[1:]))\n                    return result\n                vm = guard.GuardVM(actual, readers='),
  ('                                              "scanad3845_leaf_strict": extension_result})','                                              "scanad3845_leaf_strict": extension_result,\n                                              **{name:readonly_extra(name) for name in EXTRA_READONLY}})')]
 for x,y in edits:need(after.count(x)==1,"unique whole proof extension "+x);after=after.replace(x,y,1)
 inverse=after
 for x,y in reversed(edits):need(inverse.count(y)==1,"unique entire proof inverse");inverse=inverse.replace(y,x,1)
 need(inverse==before,"entire independently qualified proof inverse")
 namespace=dict(ctor.__dict__);exec(compile(after,"<entire-derived-audit-private-contract>","exec",dont_inherit=True,optimize=0),namespace)
 rows=[]
 namespace["EXTRA_READONLY"]=extras
 for target in("private_tensor","rankn_adview_common_private_base"):
  for dtype in range(4):
   namespace["CURRENT_DTYPE"]=dtype;namespace["TARGET_ROOT"]=target;report=namespace["private_tensor_proof"](a,guard,partition,pins);rows.append(dict(root=target,dtype=dtype,proof=report));print(json.dumps(dict(stage="entire-private-original-dtype",root=target,dtype=dtype,completed_leaves=report["completed_leaves"],status="PASS")),flush=True)
 proof=dict(status="PASS_ALL_FOUR_ORIGINAL_DTYPES_COMPLETE_PRIVATE_TENSOR_SCRATCH_INDEPENDENCE",actual_source_sha256=source_sha256,canonical_source_sha256=canonical_sha256,full_actual_private_sha256=sha(a["private_tensor"]),full_original_private_alias=alias,original27_constructor_proof_source_sha256=sha(raw),derived_entire_function=dict(before=before,after=after,edits=[dict(before=x,after=y)for x,y in edits],whole_function_inverse_exact=True),whole_dependency_delta=delta,complete_additional_readonly_contracts=extras,whole_normal_return_domain_all_u64=True,actual_memory_trap_and_resource_observations_still_required=True,rows=rows,original_rank_domain=[0,4],all_descriptor_scratch616_values_unconstrained=True,all_descriptor_root64_words_unconstrained=True,all_descriptor_incarnation320_words_unconstrained=True,all_original_ViewInfo_flags_unconstrained=True,no_state_writes=True,all_historical_arguments_and_zero_or_arbitrary_pointer_returns_retained=True,actual_native_execution=False)
 for name,row in input_rows.items():
  raw=Path(name).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"entire dependency unchanged after whole proof "+name)
 proof["complete_bound_external_inputs"]=input_rows
 return json.loads(json.dumps(proof,default=repr))
