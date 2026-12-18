(function buildBroadcastBridge(){
const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source")),pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))});
const parent=load("singlemul_r157_native_final_packet").files["probe/source-bridge.py"].text;
const producer=load("broadcast_r158_producer");
const start=parent.indexOf("def compose(parent_source):"),end=parent.indexOf("\ndef linear_parent_contract(");
if(start<0||end<start)throw Error("whole parent compose boundaries");
const originalCompose=parent.slice(start,end);
let structural=originalCompose.slice(originalCompose.indexOf(' old=original;ADDED='),originalCompose.indexOf(' provenance_raw='));
if(!structural.includes('historical_linear=linear_parent_contract(R,read,producer,original)')||!structural.endsWith('\n'))throw Error("whole old multiplication structural contract");
let semantics=producer.slice(producer.indexOf('    old_calls=set('),producer.indexOf('    out=a.output.absolute()'));
if(!semantics.startsWith('    old_calls=set(')||!semantics.includes('len(old)-len(CHANGED)==3397'))throw Error("complete new producer contract extent");
semantics=semantics.split('\n').map(x=>x.startsWith('    ')?x.slice(3):x).join('\n');
const compose=String.raw`def compose(parent_source):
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
`+semantics+String.raw` historical_multiplication=multiplication_parent_contract(R,read,producer,original,S,A,P,V)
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
`+structural+String.raw` return dict(source=pin(source),parent=pin(restored),functions=3400,unchanged_parent_functions=3396,
  changed_functions=list(CHANGED),whole_parent_inverse_exact=True,whole_forward_exact=True,
  original_backward_blocks_unchanged=retained_backward,added_routing_blocks={n:pin(new_backward[n]) for n in added_blocks},
  historical_linear_parent_contract=historical_linear,strict_parser={k:parsed[k] for k in ("functions","blocks","instructions")},
  original_call_ABI_and_DAG=calls,all_complete_parent_source_predicates_preserved=True,native_executed=False,Torch_executed=False)
`;
let result=parent.slice(0,start)+compose+parent.slice(end);
const linearStart=result.indexOf("\ndef linear_parent_contract(");
const linearBefore=result.slice(linearStart),linearAfter=linearBefore.replaceAll('R/"source/','R/"source/parent-capsule/');
if(linearBefore.split('R/"source/').length-1!==5)throw Error("five historical path literals");
result=result.slice(0,linearStart)+linearAfter;
const edits=[{before:originalCompose,after:compose,count:1},{before:linearBefore,after:linearAfter,count:1}];
let restored=result;for(const e of [...edits].reverse()){if(restored.split(e.after).length-1!==e.count)throw Error("inverse count");restored=restored.replace(e.after,e.before);}if(restored!==parent)throw Error("whole source bridge inverse");
return {source:result,inverse:{schema:"heptatorch.broadcast3405.source-bridge-whole-inverse.r158.v1",original:pin(parent),effective:pin(result),basis:"basis-singlemul-source-bridge.py",edits,whole_parent_inverse:true,complete_parent_multiplication_structural_block_byte_identical:true,complete_parent_linear_predicates_unchanged_except_five_path_literals:true,whole_new_source_semantic_block_byte_identical_to_producer:true},parent_contract_pin:pin(structural),producer_contract_pin:pin(semantics)};
})