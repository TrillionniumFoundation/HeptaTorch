(function buildBroadcastNativePreview(){
 const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source")),pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))});
 const parent=load("singlemul_r157_native_final_packet"),linear=load("broadcast_r158_linear_v4_basis"),reference=load("broadcast_r158_reference_packet");
 const oldLedger=JSON.parse(parent.files["probe/whole-source-inverses.json"].text),ledger=JSON.parse(parent.files["probe/whole-source-inverses.json"].text);
 const files={},edits={};
 for(const [name,row] of Object.entries(parent.files)){
  if(["probe/runtime-config.json","probe/source-index.json","controller.py","controller-inverse.json"].includes(name))continue;
  files[name]={...row};
 }
 function set(name,text){files[name]={text,...pin(text)};}
 function M(name,before,after,count=1){
  const k="probe/"+name,s=files[k].text,n=s.split(before).length-1;
  if(n!==count||!before||before===after)throw Error(name+" exact edit count "+n+" wanted "+count+" for "+before.slice(0,100));
  (edits[name]??=[]).push({before,after,count});set(k,s.split(before).join(after));
 }
 function all(name,before,after){const n=files["probe/"+name].text.split(before).length-1;if(n)M(name,before,after,n);}
 function metadata(name){
  for(const [a,b] of [["multiplication","broadcast"],["singlemul80","broadcast168"],["SINGLEMUL80","BROADCAST168"],["r157","r158"],["all80","all168"],["derived80","derived168"],["actual80","actual168"],["F64_MULTIPLICATION","F64_BROADCAST"],["80_F64","168_F64"]])all(name,a,b);
  all(name,"==80","==168");all(name,"cases=80","cases=168");
 }
 const le=JSON.parse(linear.files["probe/whole-source-inverses.json"].text).files["engine.py"];
 if(JSON.stringify(le.edits.slice(0,8))!==JSON.stringify(oldLedger.files["engine.py"].edits))throw Error("whole original eight engine edits");
 for(const e of le.edits.slice(8))M("engine.py",e.before,e.after,e.count);
 if(files["probe/engine.py"].text!==linear.files["probe/engine.py"].text)throw Error("whole successful corrected160 engine");
 set("probe/basis-corrected-singlelinear160-engine.py",linear.files["probe/engine.py"].text);
 set("probe/corrected-singlelinear160-engine-inverse.json",JSON.stringify({schema:"heptatorch.broadcast168.corrected-engine-parent.v1",basis:"basis-singlemul-engine.py",original:pin(parent.files["probe/engine.py"].text),effective:pin(linear.files["probe/engine.py"].text),edits:le.edits.slice(8),whole_parent_inverse:true},null,2)+"\n");
 M("engine.py",'new_domain=sample["scope"] in ("both_grad_same_shape","single_grad_same_shape")','new_domain=sample["scope"] in ("both_grad_same_shape","single_grad_same_shape","positive_rank4_broadcast_distinct_leaf")');
 M("engine.py",'sample["scope"]=="single_grad_same_shape" and not sample["shared_parent"]','sample["scope"] in ("single_grad_same_shape","positive_rank4_broadcast_distinct_leaf") and not sample["shared_parent"]');
 for(const name of ["cold-reader.py","binding.py"]){
  all(name,"3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75","bb7ad3f6e78bdead333f53bef749f8abd8cc87353f47271b5989eeecb8822885");
  if(name==="cold-reader.py")all(name,"b753218da1294f561fe1f30659121ac32884c63bbe20d7a73185bbf3d0e3f05e","3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75");
  metadata(name);all(name,"==3400","==3405");all(name,"functions=3400","functions=3405");
  all(name,"PASS_IDENTICAL_SINGLEMUL3400_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS","PASS_IDENTICAL_BROADCAST3405_SOURCE_TWO_COLD_BUILDS_AND_ALL97_LOCAL_PRODUCTS");
 }
 for(const e of load("broadcast_r158_source_bridge_inverse").edits)M("source-bridge.py",e.before,e.after,e.count);
 if(files["probe/source-bridge.py"].text!==load("broadcast_r158_source_bridge"))throw Error("whole frozen bridge");
 set("probe/broadcast-source-bridge-parent-inverse.json",JSON.stringify(load("broadcast_r158_source_bridge_inverse"),null,2)+"\n");
 const refCases=reference.files["cases.py"].text;
 for(const [a,b]of [
  ["FIXTURE_BYTES=73001","FIXTURE_BYTES=169080"],
  ['FIXTURE_SHA256="669ad0a57e3b9b3582653ce359f92d7f7886d65adeb690e3305eb0385e6d76ad"','FIXTURE_SHA256="b5a924393ba863d07de20c90ba493384e9456212e4eb66e1235d0c17473f73ee"'],
  ['POPULATION_SHA256="bffcb667dd4357cd479953b079e1fc721988cd4bbfe0244013f0725aa30f6d38"','POPULATION_SHA256="93799b28d56ae5c667c1ca1d123ac019bae9db4762834b82759122c14c20fdc5"'],
  ["CASES=80","CASES=168"],["EVENTS=240","EVENTS=480"],["BACKWARDS=204","BACKWARDS=444"],["ERRORS=16","ERRORS=15"],
  ["whole literal derived80 single-gradient multiplication population","whole literal derived168 bounded broadcast population"],
  ['r["operation"] in ("mul",) and r["operation_selector"]=={"mul":3}[r["operation"]]','r["operation"] in ("add","sub","mul","div") and r["operation_selector"]=={"add":1,"sub":2,"mul":3,"div":4}[r["operation"]]'],
  ['  need(r["scope"]=="single_grad_same_shape" and r["requires_grad"] in ([True,False],[False,True]) and not r["shared_parent"] and r["tensors"][0]["shape"]==r["tensors"][1]["shape"],"explicit single-gradient same-shape distinct-leaf domain")',
   '  need(r["scope"]=="positive_rank4_broadcast_distinct_leaf" and r["requires_grad"] in ([True,False],[False,True],[True,True]) and not r["shared_parent"] and broadcast_domain(r["tensors"][0]["shape"],r["tensors"][1]["shape"]),"explicit positive bounded four-operation broadcast distinct-leaf domain")']
 ])M("cases.py",a,b);
 const domain=refCases.slice(refCases.indexOf("def broadcast_domain("),refCases.indexOf("def cases():"));
 M("cases.py","def cases():",domain+"def cases():");
 if(files["probe/cases.py"].text!==refCases)throw Error("whole reference/native literal case module");
 set("probe/cases.json",reference.files["cases.json"].text);set("probe/population-origin.json",reference.files["population-origin.json"].text);
 metadata("reader.py");
 M("reader.py",'"backward_freed_error","backward_after_unsaved_mutation") else','"backward_freed_error","backward_after_unsaved_mutation","backward_without_saved") else');
 M("reader.py",'"backward_freed_error","backward_after_unsaved_mutation","backward_free")','"backward_freed_error","backward_after_unsaved_mutation","backward_without_saved","backward_free")');
 M("reader.py","==(240,204,16,24)","==(480,444,15,24)");
 all("reader.py","executed46-file","executed48-file");
 const sourceGuard=' need(source_report["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES"\n  and source_report["all_literal_geometry_bits_and_original_lifetimes_preserved"] and source_report["only_declared_operation_and_unsaved_dependency_action_changed"]\n  and source_report["original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved"]\n  and not source_report["expected_numeric_values_Versions_or_layouts_generated"],"whole original reference source inverses and unchanged literal inputs")';
 const newGuard=' inherited=source_report["inherited_complete_source_report"]\n need(source_report["status"]=="PASS_COMPLETE_ORIGINAL46_SOURCES_AND_ALL168_LITERAL_CASES"\n  and source_report["original_parent_source_files"]==46\n  and inherited["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES"\n  and inherited["all_literal_geometry_bits_and_original_lifetimes_preserved"] and inherited["only_declared_operation_and_unsaved_dependency_action_changed"]\n  and source_report["original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved"]\n  and inherited["original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved"]\n  and not inherited["expected_numeric_values_Versions_or_layouts_generated"]\n  and [source_report[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[168,480,444,15,24,12]\n  and source_report["collector"]["complete_original_collect_inverse"]\n  and not source_report["expected_numeric_values_Versions_or_layouts_generated"],"whole original reference source inverses and complete new literal broadcast population")';
 M("reader.py",sourceGuard,newGuard);
 const fixed=reference.files["run.py"].text,oldFixed=JSON.parse(parent.files["probe/fixed215-validation-derivation.json"].text);
 const si=fixed.indexOf(oldFixed.start_marker),ei=fixed.indexOf(oldFixed.end_marker,si);
 if(si<0||ei<=si)throw Error("whole original fixed215 validation extent");
 const block=fixed.slice(si,ei).split("\n").map(x=>x.startsWith("        ")?x.slice(8):x).join("\n")+"\n";
 set("probe/basis-fixed215-broadcast168-run.py",fixed);
 set("probe/fixed215-validation-block.py",block);
 set("probe/fixed215-validation-derivation.json",JSON.stringify({...oldFixed,schema:"heptatorch.broadcast168.fixed215.complete-readonly-validation.v1",whole_original:pin(fixed),block:pin(block)},null,2)+"\n");
 metadata("preflight.py");
 const oldEngineGuard=' binding.need(len(engine_proof["edits"])==8 and engine_source.encode()==binding.read(HERE/"engine.py"),"one original division Saved classification plus seven explicit single-gradient/public-absence adaptations")';
 const newEngineGuard=' binding.need(len(engine_proof["edits"])==13 and engine_source.encode()==binding.read(HERE/"engine.py"),"eight original engine adaptations,three proven reference-lifetime additions,and two explicit broadcast-domain admissions")\n prior_single_engine,_=derive.apply(binding.read(HERE/"basis-sub36-engine.py"),[(e["before"],e["after"],e["count"]) for e in engine_proof["edits"][:8]],"whole original single-gradient engine")\n binding.need(prior_single_engine.encode()==binding.read(HERE/"basis-singlemul-engine.py"),"entire original14086-byte engine before lifetime correction")\n prior_linear_engine,_=derive.apply(binding.read(HERE/"basis-sub36-engine.py"),[(e["before"],e["after"],e["count"]) for e in engine_proof["edits"][:11]],"whole corrected160 engine before broadcast scope")\n binding.need(prior_linear_engine.encode()==binding.read(HERE/"basis-corrected-singlelinear160-engine.py"),"entire successful corrected160 engine before two domain additions")';
 M("preflight.py",oldEngineGuard,newEngineGuard);
 M("preflight.py",'r["scope"]=="single_grad_same_shape" and r["requires_grad"] in ([True,False],[False,True]) and not r["shared_parent"] and r["operation"]=="mul"','r["scope"]=="positive_rank4_broadcast_distinct_leaf" and r["requires_grad"] in ([True,False],[False,True],[True,True]) and not r["shared_parent"] and r["operation"] in ("add","sub","mul","div") and cases.broadcast_domain(r["tensors"][0]["shape"],r["tensors"][1]["shape"])');
 M("preflight.py","all168 single-gradient broadcast forward and Saved-lifecycle domain","all168 bounded broadcast forward and original Saved-lifecycle domain");
 M("preflight.py","PAIRED3400_COLD","PAIRED3405_COLD");
 M("preflight.py","events=240,backwards=204,genuine_saved_errors=16","events=480,backwards=444,genuine_saved_errors=15");
 metadata("run.py");
 M("run.py","else 204","else 444");M("run.py","else 16","else 15");M("run.py","else 188","else 429");
 M("run.py","reference_events=240,reference_backwards=204","reference_events=480,reference_backwards=444");
 M("run.py","new_same_shape_single_grad_cases=168,legacy_single_grad_numeric_cases=0","bounded_broadcast_leaf_cases=168,old_scope_control_cases=0");
 M("run.py",'["scope"]=="single_grad_same_shape"','["scope"]=="positive_rank4_broadcast_distinct_leaf"');
 M("run.py","==204","==444");M("run.py",'["genuine_saved_errors"] for r in results)==16','["genuine_saved_errors"] for r in results)==15');
 metadata("gate_stage.py");
 M("gate_stage.py",'["actual_backward_calls"]==204','["actual_backward_calls"]==444');
 M("gate_stage.py",'["genuine_Saved_errors"]==16','["genuine_Saved_errors"]==15');
 M("gate_stage.py",'["successful_backward_calls"]==188','["successful_backward_calls"]==429');
 const immediate={schema:"heptatorch.broadcast168.complete-immediate-observer-inverses.r158.v1",files:{}};
 for(const [name,changes] of Object.entries(edits)){
  const before=parent.files["probe/"+name].text,after=files["probe/"+name].text,basis="basis-singlemul-"+name;
  let forward=before;for(const e of changes){if(forward.split(e.before).length-1!==e.count)throw Error("forward "+name);forward=forward.split(e.before).join(e.after);}
  let back=after;for(const e of [...changes].reverse()){if(back.split(e.after).length-1!==e.count)throw Error("inverse "+name+" after-count "+(back.split(e.after).length-1)+" expected "+e.count+" text "+e.after.slice(0,100));back=back.split(e.after).join(e.before);}
  if(forward!==after||back!==before)throw Error("whole inverse "+name);
  set("probe/"+basis,before);
  immediate.files[name]={basis,original:pin(before),effective:pin(after),edits:changes,whole_parent_inverse:true};
  if(!ledger.files[name])throw Error("original complete ledger "+name);
  ledger.files[name].edits.push(...changes);ledger.files[name].effective=pin(after);
 }
 set("probe/basis-singlemul-whole-source-inverses.json",parent.files["probe/whole-source-inverses.json"].text);
 set("probe/basis-singlemul-whole-immediate-inverses.json",parent.files["probe/whole-immediate-inverses.json"].text);
 ledger.schema="heptatorch.broadcast168.complete-original-source-inverses.r158.v1";
 ledger.current_extension={population:"positive nonempty rank0-4 bounded broadcast distinct leaves",cases:168,events:480,backwards:444,genuine_saved_errors:15,mutations:24,releases:12,source_changed_functions:3,source_added_functions:5,unchanged_source_functions:3397,current_original80_engine_byte_identical:false,current_original80_engine_whole_inverse:true,current_corrected160_engine_whole_inverse:true,current_original80_model_byte_identical:true,current_original80_model_derivation_byte_identical:true,original277_complete_helpers_retained:true,all_historical_complete_source_inverses_retained:true,current_module_changes:Object.keys(edits),runtime_config_and_actual_reference_bindings_pending:true};
 set("probe/whole-source-inverses.json",JSON.stringify(ledger,null,2)+"\n");
 set("probe/whole-immediate-inverses.json",JSON.stringify(immediate,null,2)+"\n");
 const originalModel=parent.files["probe/model.py"];if(files["probe/model.py"].text!==originalModel.text||files["probe/model-derivation.json"].text!==parent.files["probe/model-derivation.json"].text)throw Error("whole old model unchanged");
 for(const [name,row]of Object.entries(ledger.files)){
  let x=files["probe/"+row.basis].text;
  if(JSON.stringify(pin(x))!==JSON.stringify(row.original))throw Error("historical original pin "+name);
  for(const e of row.edits){if(x.split(e.before).length-1!==e.count)throw Error("full historical edit count "+name+" "+e.before.slice(0,60));x=x.split(e.before).join(e.after);}
  if(x!==files["probe/"+name].text)throw Error("complete historical reconstruction "+name);
 }
 const sourceIndex={schema:"heptatorch.broadcast168.native-preview-source.r158.v1",files:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,pin(v.text)])),original277_helpers_preserved:true,original_model_byte_identical:true,original_engine_byte_identical:false,complete_original_engine_inverse:true,corrected160_lifetime_scope_preserved:true,source_bridge_whole_parent_inverse:true,runtime_config_pending:true,actual_fixed_reference_pending:true,native_executed:false,Torch_executed:false};
 return {schema:"heptatorch.broadcast168.native-preview.r158.v1",files,source_index:sourceIndex,immediate_files:Object.keys(edits).length,population:{cases:168,events:480,backwards:444,errors:15,mutations:24,releases:12},complete_current_parent:load("singlemul_r157_native_final_packet_frozen")||{blob:"39d40123629716f6031e421eac54e40285f59d78"},source_bridge:load("broadcast_r158_source_bridge_frozen"),runtime_config_pending:true,actual_fixed_reference_pending:true,native_executed:false,Torch_executed:false};
})