"""Recompose single-gradient multiplication all3400 and preserve complete parent/source contracts."""
import hashlib,importlib.util,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def blocks(raw):
 matches=list(re.finditer(rb"^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n.*?(?=^block |^end\n)",raw,re.M|re.S))
 need(matches and raw.endswith(b"end\n"),"whole backward block extent")
 offset=raw.index(b"\n")+1;result={}
 for match in matches:
  name=match[1].decode();need(match.start()==offset and name not in result,"contiguous unique full backward blocks")
  result[name]=match[0];offset=match.end()
 need(offset==len(raw)-4 and raw[:raw.index(b"\n")+1]+b"".join(result.values())+b"end\n"==raw,"all whole backward source bytes")
 return result
def compose(parent_source):
 C=json.loads((HERE/"runtime-config.json").read_bytes());R=Path(C["cold_root"])
 stable=load(R/"cold/original-cold.py","broadcast168_original_complete_stable_reader");read=stable.read
 proof_raw=read(R/"source-out/source-admission.json");proof=json.loads(proof_raw)
 need(pin(proof_raw)==C["cold_files"]["source-out/source-admission.json"],"entire actual broadcast source admission")
 inputs={}
 for path,want in proof["inputs"].items():
  need(pin(read(path))==want,"every complete original source input");inputs[path]=want
 producer=load(R/"source/compose.py","broadcast168_entire_frozen_HIA_producer")
 raw=read(parent_source);need(pin(raw)==producer.PARENT==C["parent"],"whole immediate3f534 parent")
 original=producer.functions(raw)
 config=json.loads(read(R/"source/config.json"));self_raw=read(R/"source/compose.py");basis=read(R/"source/basis-parent-producer.py")
 for name in ("need","pin","read","write","save","functions","module","audit"):
  need(producer.exact_function(basis,name)==producer.exact_function(self_raw,name),"complete original admission utility unchanged "+name)
 need(config["oracle_provenance"]["version"]=="2.15.0+cpu" and config["oracle_provenance"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","exact existing fixed215 wheel source")
 derivation=load(R/"source/derive.py","broadcast168_complete_frozen_source_derivation")
 derivation.need=producer.need;derivation.pin=producer.pin;derivation.CHANGED=producer.CHANGED;derivation.ADDED=producer.ADDED
 derivation.CHANGES=json.loads(read(R/"source/changes.json"))
 current,inverse=derivation.derive(original)
 generated=producer.HEADER+b"".join(current.values())
 need(len(original)==3400 and len(current)==3405 and list(current)==list(original)+list(producer.ADDED)
      and producer.CHANGED==("binary","f64binaryad_node_valid","f64binaryad_backward")
      and producer.ADDED==("f64broadcastad_axis","f64broadcastad_shape","f64broadcastad_sum_to","f64broadcastad_add_leaf","f64broadcastad_computed_leaf"),
      "entire ordered3400 parent plus five complete broadcast helpers and only three replacements")
 need(pin(generated)==C["source"] and generated==read(R/"source-out/aggregate.hepta"),"all candidate source bytes actually recomposed")
 inverse_raw=read(R/"source-out/whole-function-inverses.json")
 need(pin(inverse_raw)==proof["whole_function_inverses"] and json.loads(inverse_raw)==inverse,"all complete changed/additional function inverses")
 restored=producer.HEADER+b"".join(inverse[n]["original_text"].encode() if n in producer.CHANGED else current[n] for n in original)
 need(restored==raw and sum(current[n]==body for n,body in original.items())==3397,"all parent bytes and3397 unchanged bodies")
 S=load(R/"source/gates/basis-source-checker.py","broadcast168_original_complete_SSA")
 A=load(R/"source/gates/basis-call-checker.py","broadcast168_original_complete_calls")
 P=load(R/"source/gates/basis-dense-parser.py","broadcast168_original_complete_parser")
 V=load(R/"source/gates/basis-ssa-slot-checker.py","broadcast168_original_complete_slots")
 provenance=[]
 for name,body in current.items():
  S.check_function(name,body);highest=V.highest_slot(body);need(highest<=2047,"every original slot bound")
  provenance.append(dict(function=name,before=pin(original[name]) if name in original else None,after=pin(body),changed=name not in original or body!=original[name],highest_ssa_slot=highest))
 parsed=P.parse_source(generated);need(parsed["definitions"]==current and not parsed["imports"] and not parsed["exports"],"complete original dense grammar")
 calls=A.check_calls({n:b.decode() for n,b in original.items()},{n:b.decode() for n,b in current.items()})
 old=original;CHANGED=producer.CHANGED;ADDED=producer.ADDED
 old_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',old[name]))
 new_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
 replaced_leaf={"f64binaryad_add_leaf","f64binaryad_computed_leaf"}
 new_leaf={"f64broadcastad_shape","f64broadcastad_add_leaf","f64broadcastad_computed_leaf"}
 need(new_calls==((old_calls-replaced_leaf)|new_leaf),"only declared broadcast guards and reduction wrappers replace direct leaf calls")
 helper_calls=set(x.decode() for name in ADDED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
 need(all(current[n]==old[n] for n in old_calls|new_calls|helper_calls if n in old and n not in CHANGED),"all complete existing primitive, layout, geometry and leaf helper bodies unchanged")
 normalized=current["f64binaryad_backward"].replace(b'{"function":"f64broadcastad_add_leaf"}',b'{"function":"f64binaryad_add_leaf"}').replace(b'{"function":"f64broadcastad_computed_leaf"}',b'{"function":"f64binaryad_computed_leaf"}')
 need(normalized==old["f64binaryad_backward"],"entire old backward algebra, Saved checks, order and failure propagation unchanged")
 for name in ("f64broadcastad_axis","f64broadcastad_shape"):
     helpers=set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
     need(helpers <= {"dptr","getw","f64broadcastad_axis"},"new whole shape predicates perform reads only")
 need(current["f64broadcastad_sum_to"].count(b'{"function":"typed_store"}')==2 and current["f64broadcastad_sum_to"].count(b'{"function":"f64_scalar_binary"}')==1,"bounded zero initialization and original F64 addition only")
 retained=("record_body","f64inplacead_record","f64binaryad_computed_leaf","f64binaryad_sum_computed","f64subad_negate_seed","f64divad_divide_tensor","f64inplacead_leaf_valid","f64inplacead_constant_valid","f64divad_constant_leaf_valid","f64binaryad_add_leaf","release_backward_saved","ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release")
 for name in retained:need(current[name]==old[name],"complete original Saved/Version/leaf/release implementation unchanged "+name)
 need(current["f64binaryad_backward"].count(b'{"function":"f64divad_divide_tensor"}')==3,"original fixed215 grad/right and (left/right)/right order")
 need(current["f64binaryad_backward"].count(b'{"function":"f64subad_negate_seed"}')==3,"unchanged both-gradient subtraction/division plus the explicit right-only subtraction seed")
 need(len([x for x in provenance if x["changed"]])==8 and len(old)-len(CHANGED)==3397,"complete unchanged parent population")
 historical_multiplication=multiplication_parent_contract(R,read,producer,original,S,A,P,V)
 provenance_raw=read(R/"source-out/function-provenance.json")
 need(pin(provenance_raw)==proof["function_provenance"] and json.loads(provenance_raw)==provenance,"every complete original function provenance row")
 need({k:parsed[k] for k in ("functions","blocks","instructions")}==proof["strict_original_parser"] and calls==proof["original_call_ABI_and_DAG"] and max(r["highest_ssa_slot"] for r in provenance)==1504,"all complete previously executed source controls repeated")
 need(all(pin(read(path))==want for path,want in inputs.items()),"all source inputs reread unchanged")
 return generated,dict(status="PASS_RECOMPOSED_ALL3405_WITH_COMPLETE_PARENT_INVERSE_AND_ORIGINAL_SOURCE_GATES",
  source=C["source"],parent=C["parent"],actual_source_admission=pin(proof_raw),functions=3405,unchanged_parent_functions=3397,
  changed_functions=list(CHANGED),new_HIA_helpers=list(ADDED),entire_original_constant_leaf_helper_retained=True,
  historical_multiplication_parent_contract=historical_multiplication,
  complete_original_backward_algebra_Saved_order_and_failures_unchanged=True,
  shape_guards_readonly=True,whole_function_inverses=pin(inverse_raw),function_provenance=pin(provenance_raw),strict_parser=proof["strict_original_parser"],
  original_call_ABI_and_DAG=calls,complete_inputs=inputs,all_inputs_unchanged=True,native_executed=False,Torch_executed=False)

def multiplication_parent_contract(R,read,outer_producer,current,S,A,P,V):
 """Replay every predecessor multiplication and linear source predicate on whole parents."""
 prior_raw=read(R/"source/parent-capsule/compose.py")
 prior_basis=read(R/"source/parent-capsule/basis-parent-producer.py")
 for name in ("need","pin","read","write","save","functions","module","audit"):
  need(outer_producer.exact_function(prior_basis,name)==outer_producer.exact_function(prior_raw,name),
       "complete historical multiplication admission helper "+name)
 producer=load(R/"source/parent-capsule/compose.py","broadcast168_original_singlemul_producer")
 config=json.loads(read(R/"source/parent-capsule/original-local-config.json"))
 need(config["oracle_provenance"]["version"]=="2.15.0+cpu" and config["oracle_provenance"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
      "whole historical multiplication fixed215 provenance")
 changes=json.loads(read(R/"source/parent-capsule/changes.json"))
 need(producer.CHANGED==("binary","f64binaryad_node_valid","f64binaryad_backward","f64binaryad_saved_check") and producer.ADDED==()
      and changes["changed"]==list(producer.CHANGED) and changes["added"]==[],
      "exact four original multiplication replacements")
 source=producer.HEADER+b"".join(current.values())
 need(pin(source)==outer_producer.PARENT,"historical multiplication contract binds entire3f534 parent")
 original=dict(current)
 for e in reversed(changes["edits"]):
  name=e["name"];before=e["before"].encode();after=e["after"].encode()
  need(name in producer.CHANGED and original[name].count(after)==e["count"],"whole original multiplication reverse edit count")
  original[name]=original[name].replace(after,before)
 restored=producer.HEADER+b"".join(original.values())
 need(pin(restored)==producer.PARENT==dict(bytes=11157158,sha256="b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e"),"whole immediate historical b753 inverse")
 forward=dict(original)
 for e in changes["edits"]:
  name=e["name"];before=e["before"].encode();after=e["after"].encode()
  need(forward[name].count(before)==e["count"],"whole original multiplication forward edit count");forward[name]=forward[name].replace(before,after)
 need(forward==current and list(forward)==list(current)==list(original) and len(current)==len(original)==3400,"whole ordered3400 multiplication roundtrip")
 provenance=[]
 for name,body in current.items():
  S.check_function(name,body);highest=V.highest_slot(body);need(highest<=2047,"every original parent slot bound")
  provenance.append(dict(function=name,before=pin(original[name]),after=pin(body),changed=body!=original[name],highest_ssa_slot=highest))
 parsed=P.parse_source(source);need(parsed["definitions"]==current and not parsed["imports"] and not parsed["exports"],"complete original parent dense grammar")
 calls=A.check_calls({n:b.decode() for n,b in original.items()},{n:b.decode() for n,b in current.items()})
 old=original;ADDED="f64divad_constant_leaf_valid";CHANGED=producer.CHANGED
 need(producer.ADDED==() and current[ADDED]==old[ADDED],"no added HIA helper and entire original constant-leaf helper unchanged")
 new_calls=set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[ADDED]))
 need(new_calls<=set(old) and all(current[n]==old[n] for n in new_calls),"every complete new arithmetic helper callee unchanged")
 old_changed_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',old[name]))
 current_changed_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
 need(current_changed_calls==old_changed_calls and all(current[n]==old[n] for n in current_changed_calls if n not in CHANGED),"all original changed-function callees and complete unchanged helper bodies retained")
 retained=("record_body","f64inplacead_record","f64binaryad_computed_leaf","f64binaryad_sum_computed","f64subad_negate_seed","f64divad_divide_tensor","f64inplacead_leaf_valid","f64inplacead_constant_valid","f64divad_constant_leaf_valid","f64binaryad_add_leaf","release_backward_saved","ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release")
 for name in retained:need(current[name]==old[name],"complete original Saved/Version/leaf/release implementation unchanged "+name)
 need(current["f64binaryad_backward"].count(b'{"function":"f64divad_divide_tensor"}')==3,"original fixed215 grad/right and (left/right)/right order")
 old_backward=blocks(old["f64binaryad_backward"]);new_backward=blocks(current["f64binaryad_backward"])
 added_blocks=("mul_flags","mul_single")
 need([n for n in new_backward if n in old_backward]==list(old_backward)
      and [n for n in new_backward if n not in old_backward]==list(added_blocks),"all original backward blocks in order and exactly two added multiplication routing blocks")
 need([n for n in old_backward if old_backward[n]!=new_backward[n]]==["mul_or_divide"],"only the original nondivision route redirects")
 retained_backward={n:pin(body) for n,body in old_backward.items() if n != "mul_or_divide"}
 need(all(new_backward[n]==old_backward[n] for n in retained_backward),"complete old add/sub/multiply/division/zero/release/Saved blocks unchanged")
 negative_call=b'{"function":"f64subad_negate_seed"}'
 need(old["f64binaryad_backward"].count(negative_call)==3
      and current["f64binaryad_backward"].count(negative_call)==3
      and all(negative_call not in new_backward[n] for n in added_blocks),
      "all three original subtraction/division negate calls unchanged")
 old_saved=blocks(old["f64binaryad_saved_check"]);new_saved=blocks(current["f64binaryad_saved_check"])
 need([n for n in new_saved if n in old_saved]==list(old_saved)
      and [n for n in new_saved if n not in old_saved]==["right_present"]
      and [n for n in old_saved if old_saved[n]!=new_saved[n]]==["right"],
      "original complete Saved-check blocks retained with only the explicit missing-right-Saved route")
 need(new_saved["start"]==old_saved["start"] and new_saved["freed"]==old_saved["freed"],
      "complete node validation and original freed error precede optional Saved skipping")
 historical_linear=linear_parent_contract(R,read,producer,original)
 need(len([x for x in provenance if x["changed"]])==4 and len(old)-len(CHANGED)==3396,"complete unchanged parent population")
 return dict(source=pin(source),parent=pin(restored),functions=3400,unchanged_parent_functions=3396,
  changed_functions=list(CHANGED),whole_parent_inverse_exact=True,whole_forward_exact=True,
  original_backward_blocks_unchanged=retained_backward,added_routing_blocks={n:pin(new_backward[n]) for n in added_blocks},
  historical_linear_parent_contract=historical_linear,strict_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
  original_call_ABI_and_DAG=calls,all_complete_parent_source_predicates_preserved=True,native_executed=False,Torch_executed=False)

def linear_parent_contract(R,read,producer,current):
 """Replay the full predecessor three-function body contract on the exact b753 parent."""
 prior_raw=read(R/"source/parent-capsule/basis-parent-producer.py")
 prior_basis=read(R/"source/parent-capsule/basis-parent-before-linear-producer.py")
 for name in ("need","pin","read","write","save","functions","module","audit"):
  need(producer.exact_function(prior_basis,name)==producer.exact_function(prior_raw,name),
       "complete historical admission utility unchanged "+name)
 prior=load(R/"source/parent-capsule/basis-parent-producer.py","singlemul_complete_b753_parent_producer")
 prior_config=json.loads(read(R/"source/parent-capsule/basis-parent-config.json"))
 need(prior_config["oracle_provenance"]["version"]=="2.15.0+cpu"
      and prior_config["oracle_provenance"]["git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
      "unchanged historical fixed215 provenance guards")
 changes=json.loads(read(R/"source/parent-capsule/basis-parent-changes.json"))
 CHANGED=("binary","f64binaryad_node_valid","f64binaryad_backward")
 need(prior.CHANGED==CHANGED and prior.ADDED==() and changes["changed"]==list(CHANGED) and changes["added"]==[]
      and changes["schema"]=="heptatorch.f64-single-gradient-linear.source-edits.r156.v1",
      "whole historical three-function single-gradient add/sub change contract")
 need(pin(producer.HEADER+b"".join(current.values()))==producer.PARENT,
      "historical contract is evaluated on the entire actual b753 parent")
 old=dict(current)
 for e in reversed(changes["edits"]):
  name=e["name"];before=e["before"].encode();after=e["after"].encode()
  need(name in CHANGED and e["count"]==1 and old[name].count(after)==1,"one whole historical reverse edit")
  old[name]=old[name].replace(after,before)
 restored=producer.HEADER+b"".join(old.values())
 need(pin(restored)==prior.PARENT==dict(bytes=11152676,sha256="fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4"),
      "every complete fe365 ancestor byte restored")
 forward=dict(old)
 for e in changes["edits"]:
  name=e["name"];before=e["before"].encode();after=e["after"].encode()
  need(forward[name].count(before)==e["count"]==1,"one whole historical forward edit")
  forward[name]=forward[name].replace(before,after)
 need(forward==current and list(forward)==list(current) and len(old)==len(current)==3400,
      "whole historical ordered3400 forward reconstruction")
 ADDED="f64divad_constant_leaf_valid"
 need(producer.ADDED==() and current[ADDED]==old[ADDED],"no added HIA helper and entire original constant-leaf helper unchanged")
 new_calls=set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[ADDED]))
 need(new_calls<=set(old) and all(current[n]==old[n] for n in new_calls),"every complete new arithmetic helper callee unchanged")
 old_changed_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',old[name]))
 current_changed_calls=set(x.decode() for name in CHANGED for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',current[name]))
 need(current_changed_calls==old_changed_calls and all(current[n]==old[n] for n in current_changed_calls if n not in CHANGED),"all original changed-function callees and complete unchanged helper bodies retained")
 retained=("record_body","f64inplacead_record","f64binaryad_computed_leaf","f64binaryad_sum_computed","f64subad_negate_seed","f64divad_divide_tensor","f64inplacead_leaf_valid","f64inplacead_constant_valid","f64divad_constant_leaf_valid","f64binaryad_add_leaf","f64binaryad_saved_check","release_backward_saved","ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release")
 for name in retained:need(current[name]==old[name],"complete original Saved/Version/leaf/release implementation unchanged "+name)
 need(current["f64binaryad_backward"].count(b'{"function":"f64divad_divide_tensor"}')==3,"original fixed215 grad/right and (left/right)/right order")
 old_backward=blocks(old["f64binaryad_backward"]);new_backward=blocks(current["f64binaryad_backward"])
 added_blocks=("linear_add_flags","linear_add_single","linear_sub_flags","linear_sub_single","linear_sub_right_negate")
 need([n for n in new_backward if n in old_backward]==list(old_backward)
      and [n for n in new_backward if n not in old_backward]==list(added_blocks),"all original backward blocks in order and exactly five added routing blocks")
 need([n for n in old_backward if old_backward[n]!=new_backward[n]]==["operation","sub_or_multiply"],"only two original operation dispatch blocks redirect")
 retained_backward={n:pin(body) for n,body in old_backward.items() if n not in ("operation","sub_or_multiply")}
 need(all(new_backward[n]==old_backward[n] for n in retained_backward),"complete old add/sub/multiply/division/zero/release/Saved blocks unchanged")
 negative_call=b'{"function":"f64subad_negate_seed"}'
 need(old["f64binaryad_backward"].count(negative_call)==2
      and current["f64binaryad_backward"].count(negative_call)==3
      and new_backward["linear_sub_right_negate"].count(negative_call)==1
      and all(negative_call not in old_backward[n] and negative_call not in new_backward[n] for n in ("operation","sub_or_multiply")),
      "both whole old subtraction/division negate calls retained plus exactly the new right-only subtraction seed")
 need(sum(current[n]!=old[n] for n in old)==3 and len(old)-len(CHANGED)==3397,
      "complete predecessor population with exactly three changes")
 return dict(parent=pin(restored),source=pin(producer.HEADER+b"".join(current.values())),
  functions=3400,unchanged_parent_functions=3397,changed_functions=list(CHANGED),
  whole_parent_inverse_exact=True,whole_forward_exact=True,
  original_backward_blocks_unchanged=retained_backward,added_routing_blocks={n:pin(new_backward[n]) for n in added_blocks},
  complete_original_Saved_checker_retained=True,native_executed=False,Torch_executed=False)
