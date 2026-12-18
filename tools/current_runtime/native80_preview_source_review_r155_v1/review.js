function verifyNative80Preview(raw, referenceCaseText, H) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 const pin=s=>({bytes:H.utf8(s).length,sha256:H.sha256(s)});
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const count=(s,x)=>s.split(x).length-1;
 const restore=(text,edits)=>{for(const e of [...edits].reverse()){need(e.after.length>0&&count(text,e.after)===e.count,"complete inverse occurrence");text=text.split(e.after).join(e.before);}return text;};
 const forward=(text,edits)=>{for(const e of edits){need(e.before.length>0&&count(text,e.before)===e.count,"complete forward occurrence");text=text.split(e.before).join(e.after);}return text;};
 need(eq(pin(raw),{bytes:609467,sha256:"1a9e640c6ae781a5c55062551a6393f9419690bfc564dbbec8c3628f6b69493d"}),"whole immutable preview");
 const p=JSON.parse(raw),files=p.files;
 need(Object.keys(files).length===52&&p.runtime_config_bound===false&&!("runtime-config.json" in files),"exact unbound preview census");
 for(const [name,row] of Object.entries(files))need(eq(pin(row.text),row.pin),"all52 complete source bytes "+name);
 const immediate=JSON.parse(files["whole-immediate-inverses.json"].text),whole=JSON.parse(files["whole-source-inverses.json"].text);
 need(Object.keys(immediate.files).length===9&&Object.keys(whole.files).length===9,"both whole9-source ledgers");
 const results=[];
 for(const [name,row]of Object.entries(immediate.files)){
  const before=files[row.basis].text,after=files[name].text;
  need(eq(pin(before),row.original)&&eq(pin(after),row.effective),"whole immediate endpoint "+name);
  need(restore(after,row.edits)===before&&forward(before,row.edits)===after,"whole immediate inverse and forward "+name);
  results.push({path:name,basis:row.basis,original:row.original,current:row.effective,edits:row.edits.length,whole_inverse_exact:true,whole_forward_exact:true});
 }
 const historical=[];
 for(const [name,row]of Object.entries(whole.files)){
  need(files[row.basis]!==undefined,"included whole original basis "+name);
  const before=files[row.basis].text,after=files[name].text;
  need(eq(pin(before),row.original)&&eq(pin(after),row.effective),"whole historical endpoint "+name);
  need(restore(after,row.edits)===before&&forward(before,row.edits)===after,"whole historical inverse and forward "+name);
  historical.push({path:name,basis:row.basis,original:row.original,current:row.effective,edits:row.edits.length,whole_inverse_exact:true,whole_forward_exact:true});
 }
 need(files["cases.json"].text===referenceCaseText,"all80 literal input bytes match independent fixed reference capsule");
 const model=JSON.parse(files["model-derivation.json"].text),old=JSON.parse(files["basis-div48-model-derivation.json"].text),original=files["basis-model105.py"].text;
 need(eq(pin(original),model.original)&&eq(model.original,old.original),"entire original105 model");
 need(model.edits.length===old.edits.length+1&&eq(model.edits.slice(0,-1),old.edits),"exactly one appended Saved condition");
 const parent=forward(original,old.edits),current=forward(original,model.edits);
 need(eq(pin(parent),old.effective)&&eq(pin(current),model.effective),"whole derived model endpoints");
 need(restore(current,model.edits)===original&&restore(current,[model.edits.at(-1)])===parent,"whole original and div48 model inverses");
 const engine=files["engine.py"].text,previousEngine=files["basis-div48-engine.py"].text;
 need(immediate.files["engine.py"].edits.length===7,"exact seven whole engine substitutions");
 const unchanged=[
  'def prefix(commands,label):',
  'controls.append(old.refusal(n,n.wire.packet([*commands,UNKNOWN]),4,label,True))',
  'old.public(n,token,expected,"entire created "+name);check("all fields after create "+name)',
  'state.bind("target",None)',
  'if not event["retain_graph"]:state.release_saved("target")',
  'controls.append(old.refusal(n,n.wire.packet([request]),code,"actual complete "+action,True))',
  'check("whole genuine Saved-error rollback, including all existing gradients")',
  'check("all private gradient bits,84words and eight tables before publication event%d"%index)',
  'complete_owner_contract=final',
  'expected_numerical_values_versions_or_layouts_calculated_by_host=False'
 ];
 for(const fragment of unchanged)need(count(previousEngine,fragment)>0&&count(engine,fragment)===count(previousEngine,fragment),"all complete original protected predicate occurrences");
 const reader=files["reader.py"].text;
 need(reader.includes('seed_index=1 if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation")')&&reader.includes('retain=action not in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_free") and seed_index<2'),"original seed1/retainFalse preserved for new action");
 need(reader.includes('if not sample["requires_grad"][side] and not public[side]:expected_after[label]=None')&&reader.includes('binding.need(event["after"]==expected_after'),"only actual no-grad public absence projected");
 need(engine.includes('reference_private_snapshot_observed=False')&&engine.includes('actual_public_reference_observation=None')&&engine.includes('native_internal_invariance_checked=True')&&engine.includes('return None\n for index,event in enumerate(actual["results"]):'),"released constants never receive fabricated private reference values");
 need(engine.includes('variables[side] is False and event["public_variables_"+phase][side] is False and item["public"] is False'),"all actual/public/state lifetime guards are retained");
 need(engine.includes('check("all complete internal constant fields equal the last actual reference snapshot")'),"full original internal-field observer handles a missing public reference");
 const bridge=files["source-bridge.py"].text;
 for(const fragment of ['len(original)==3399 and len(current)==3400','sum(current[n]==body for n,body in original.items())==3395','S.check_function(name,body)','P.parse_source(generated)','A.check_calls(','json.loads(provenance_raw)==provenance','all(pin(read(path))==want for path,want in inputs.items())'])need(bridge.includes(fragment),"complete original source bridge predicate "+fragment);
 return {
  schema:"heptatorch.independent-native80-preview-byte-review.r155.v1",
  status:"PASS_COMPLETE_PREVIEW_SOURCE_BYTE_INVERSES",
  input:pin(raw),source_files:52,all52_file_bytes_checked:true,
  immediate_full_inverse_and_forward:results,historical_full_inverse_and_forward:historical,
  model:{original:model.original,parent:old.effective,current:model.effective,one_appended_full_substitution:model.edits.at(-1),whole_original_inverse_exact:true,whole_div48_inverse_exact:true},
  protected_original_engine_fragments:unchanged,
  all80_literal_inputs_equal_actual_reference_source:true,
  retained_reference_None_and_actual_public_release_guards:true,
  new_unsaved_action_seed_index:1,new_unsaved_action_retain_graph:false,
  source_bridge_preserves_complete3400_original_gates:true,
  manual_semantic_review:"Saved left iff right requires gradients; Saved right for either division gradient. Missing public constant observations remain None. The existing complete physical model compares their native fields with the last actual reference snapshot and explicitly makes no new private-reference observation claim.",
  Python_AST_executed_here:false,Python_observer_executed_here:false,
  runtime_config_bound:false,native_executed:false,Torch_executed:false,
  actual_runtime_or_numeric_qualification_inferred:false
 };
}
return {verifyNative80Preview};
