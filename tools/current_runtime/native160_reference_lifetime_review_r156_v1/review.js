function reviewReferenceIdentity(inputs, requestText, approvedText, S) {
 const {need,pin,same,canonical,exactJSON,byteString,base64,shaByteString,inflateBoundGzip,ExactNumber}=S;
 const request=exactJSON(requestText),approved=exactJSON(approvedText);
 const details={input_pins:{},whole_packet_files:[],source_index_files:[],whole_inverse_chains:[],immediate_module_inverses:[],cases:[],retirements:[],collisions:[],findings:[],controls:[]};
 for(const [name,record] of Object.entries(request.inputs)) {
  need(typeof inputs[name]==="string","complete named input "+name);
  const actual=pin(inputs[name]);need(same(actual,record.pin),"whole immutable input "+name);details.input_pins[name]=actual;
 }
 const old=exactJSON(inputs.old_packet),current=exactJSON(inputs.current_packet),delta=exactJSON(inputs.module_inverse);
 const packetNames=Object.keys(current.files).sort();need(packetNames.length===74&&same(packetNames,Object.keys(old.files).sort()),"same complete74 packet population");
 const get=(p,name)=>{need(p.files[name]&&typeof p.files[name].text==="string","whole file "+name);return p.files[name].text;};
 for(const [label,p] of [["old",old],["current",current]])for(const name of packetNames) {
  const row=p.files[name],actual=pin(row.text);need(actual.bytes===row.bytes&&actual.sha256===row.sha256,"full packet file "+label+" "+name);
  details.whole_packet_files.push({packet:label,path:name,...actual});
 }
 const changed=packetNames.filter(name=>get(old,name)!==get(current,name));
 const wanted=["probe/engine.py","probe/preflight.py","probe/source-index.json","probe/whole-immediate-inverses.json","probe/whole-source-inverses.json"].sort();
 need(same(changed,wanted),"exact five changed files,69 whole files retained");
 const index=exactJSON(get(current,"probe/source-index.json"));
 need(same(current.source_manifest,pin(get(current,"probe/source-index.json"))),"packet binds complete actual source index");
 need(Object.keys(index.files).length===65,"complete65 source index population");
 for(const [name,wantedPin] of Object.entries(index.files)) {
  const actual=pin(get(current,"probe/"+name));need(same(actual,wantedPin),"every actual indexed source "+name);
  details.source_index_files.push({path:"probe/"+name,...actual});
 }
 function count(s,x){need(typeof x==="string"&&x.length>0,"nonempty inverse fragment");return s.split(x).length-1;}
 function replace(s,a,b,n,label){need(Number.isSafeInteger(n)&&n>0&&count(s,a)===n,"whole inverse occurrence "+label);return s.split(a).join(b);}
 function editsForward(raw,edits,label){let text=raw;for(let i=0;i<edits.length;i++){const e=edits[i];text=replace(text,e.before,e.after,e.count,label+"/"+i);}return text;}
 function editsReverse(raw,edits,label){let text=raw;for(let i=edits.length-1;i>=0;i--){const e=edits[i];text=replace(text,e.after,e.before,e.count,label+"/"+i);}return text;}
 function proveChain(basis,effective,row,label) {
  need(same(pin(basis),row.original)&&same(pin(effective),row.effective),"complete chain endpoints "+label);
  need(editsForward(basis,row.edits,label)===effective,"complete forward chain "+label);
  need(editsReverse(effective,row.edits,label)===basis,"complete reverse chain "+label);
  return {name:label,basis:pin(basis),effective:pin(effective),edits:row.edits.length,whole_forward_and_reverse:true};
 }
 for(const name of ["whole-source-inverses.json","whole-immediate-inverses.json"]) {
  const ledger=exactJSON(get(current,"probe/"+name));need(Object.keys(ledger.files).length===9,"all nine ledger rows "+name);
  for(const [file,row] of Object.entries(ledger.files))details.whole_inverse_chains.push(proveChain(get(current,"probe/"+row.basis),get(current,"probe/"+file),row,name+":"+file));
 }
 need(same(delta.parent_packet.pin,request.inputs.old_packet.pin)&&same(delta.effective_packet,request.inputs.current_packet.pin),"standalone correction binds both whole packets");
 need(same(delta.source_and_native_unchanged,request.expected.source)&&same(delta.reference_unchanged,request.numeric.raw),"declared whole source and original actual reference");
 need(delta.failed_first_native_job===request.expected.failed_job&&delta.first_failure_preserved===true,"original real failed execution preserved");
 need(same(delta.files,approved.files),"independently reviewed exact two-module deltas");
 for(const [name,row] of Object.entries(delta.files))details.immediate_module_inverses.push(proveChain(get(old,"probe/"+name),get(current,"probe/"+name),row,"new-correction:"+name));
 need(delta.files["engine.py"].edits.length===3&&delta.files["preflight.py"].edits.length===1,"exact3 engine insertions and one preflight source replacement");
 for(const e of delta.files["engine.py"].edits)need(e.after.startsWith(e.before),"all original engine fragments retained before append");
 const currentHistorical=exactJSON(get(current,"probe/whole-source-inverses.json"));
 const oldHistorical=exactJSON(get(old,"probe/whole-source-inverses.json"));
 const currentImmediate=exactJSON(get(current,"probe/whole-immediate-inverses.json"));
 const oldImmediate=exactJSON(get(old,"probe/whole-immediate-inverses.json"));
 for(const name of Object.keys(currentHistorical.files)) {
  const a=currentHistorical.files[name],b=oldHistorical.files[name];
  if(name==="engine.py"||name==="preflight.py") {
   need(same(a.edits.slice(0,b.edits.length),b.edits)&&same(a.edits.slice(b.edits.length),delta.files[name].edits),"all historical edits retained,exact correction append "+name);
   const ai=currentImmediate.files[name],bi=oldImmediate.files[name];
   need(same(ai.edits.slice(0,bi.edits.length),bi.edits)&&same(ai.edits.slice(bi.edits.length),delta.files[name].edits),"all immediate edits retained,exact correction append "+name);
  }else need(same(a,b)&&same(currentImmediate.files[name],oldImmediate.files[name]),"all other whole source inverse rows unchanged "+name);
 }
 const priorEngine=editsForward(get(current,"probe/basis-sub36-engine.py"),currentHistorical.files["engine.py"].edits.slice(0,8),"first-eight-engine-edits");
 need(priorEngine===get(current,"probe/basis-singlediv80-engine.py")&&priorEngine===get(old,"probe/engine.py"),"entire original80/first160 engine recovered by first eight historical edits");
 const engine=get(current,"probe/engine.py"),oldEngine=get(old,"probe/engine.py");
 const unchangedCode={
  original_engine_complete_recovered:editsReverse(engine,delta.files["engine.py"].edits,"whole-original-engine")===oldEngine,
  model_byte_identical:get(current,"probe/model.py")===get(old,"probe/model.py"),
  runtime_config_byte_identical:get(current,"probe/runtime-config.json")===get(old,"probe/runtime-config.json"),
  reader_byte_identical:get(current,"probe/reader.py")===get(old,"probe/reader.py"),
  complete_old_engine_predicates_preserved:true
 };
 const C=exactJSON(get(current,"probe/runtime-config.json"));
 need(same(C.source,request.expected.source)&&same(C.native,request.expected.native),"original exact source/native identities unchanged");
 need(same(C.reference_files["actual/actual-provenance/native-reference.json"],request.numeric.raw),"same complete fixed numeric reference");
 if(index.original80_engine_and_model_byte_identical===true&&engine!==get(current,"probe/basis-singlediv80-engine.py")) {
  details.findings.push({id:"STALE_ENGINE_BYTE_IDENTITY_IN_SOURCE_INDEX",path:"probe/source-index.json",field:"original80_engine_and_model_byte_identical",actual_declared:true,actual_engine_byte_identical:false,actual_model_byte_identical:true,
   current_engine:pin(engine),original_engine:pin(priorEngine),source_predicates_affected:false,
   required_correction:"Retain old capsule; derive a new exact source index separating unchanged model bytes from complete inverse recovery of the changed engine, then update packet.source_manifest."});
 }
 need(currentHistorical.current_extension.original_engine_and_model_byte_identical===false&&currentHistorical.current_extension.original_model_byte_identical===true&&currentHistorical.current_extension.complete_original_engine_inverse===true,"whole source ledger distinguishes changed engine and unchanged model");
 const originalRelease='   check("both full graph slots retain all released source descriptors")\n';
 const insertion=delta.files["engine.py"].edits[1].after.slice(originalRelease.length);
 need(delta.files["engine.py"].edits[1].before===originalRelease&&insertion.includes('del by_actual[identity]')&&insertion.includes('item=state.known[name]'),"exact retirement insertion at original complete graph observation");
 need(!/\b(?:state\.(?:drop|register|update|bind|release_saved)|n\.(?:one|issue)|old\.public)\s*\(/.test(insertion),"new block performs no native operation or native model mutation");
 need(insertion.includes('n.check("retired reference constant has no actual gradient binding",state.bindings.get(name),None)')
  &&insertion.includes('and item["public"] is False')
  &&insertion.includes('name not in held and name not in state.bindings.values()'),"all independent native premises remain mandatory assertions");
 const sourceChecks=oldEngine.split("\n").filter(line=>/\b(?:binding\.need|n\.check|check)\(/.test(line));
 for(const line of sourceChecks)need(engine.includes(line),"all old source assertion lines retained");
 details.source_constraints={changed,unchanged_files:74-changed.length,unchanged_code:unchangedCode,old_assertion_lines_retained:sourceChecks.length,
  new_native_calls:false,new_native_model_mutations:false,retirement_output_record:true,actual_runtime_premises:request.native_owner_premises_not_proved_by_projection};
 const packed=base64(inputs.reference_base64),packedRaw=byteString(packed);
 need(same({bytes:packed.length,sha256:shaByteString(packedRaw)},request.numeric.gzip),"whole compressed numeric reference");
 const rawBytes=inflateBoundGzip(packed,request.numeric.raw.bytes);
 const numericRaw=byteString(rawBytes);
 need(same({bytes:rawBytes.length,sha256:shaByteString(numericRaw)},request.numeric.raw),"whole complete actual numeric JSON");
 for(let i=0;i<rawBytes.length;i++)need(rawBytes[i]<128,"original ensure_ascii numeric JSON");
 const numeric=exactJSON(numericRaw);
 need(numeric.schema==="heptatorch.f64-singlelinear160.actual-fixed-reference.r156.v1"&&numeric.status==="PASS"&&numeric.cases===160&&numeric.events===480&&numeric.backwards===408,"unchanged actual reference scope");
 const samples=exactJSON(get(current,"probe/cases.json")),rows=numeric.rows;
 need(samples.length===160&&rows.length===160&&get(current,"probe/cases.json")===get(old,"probe/cases.json"),"same complete160 cases and recorded rows");
 const safeId=(v,label)=>{need(Number.isSafeInteger(v)&&v>0,label+" exact safe integer");return v;};
 const idOf=(value,label)=>{need(value&&value.identity,label+" has identity");return safeId(value.identity.tensor_impl,label+" TensorImpl");};
 const roles=["left","right"];
 const collisionCases=new Set();let totalEvents=0,totalBackwards=0,totalRelease=0,totalMutations=0,totalRetirements=0;
 let eligibleExample=null;
 function retirementAllowed(x) {
  return (x.operation==="add"||x.operation==="sub")&&x.scope==="single_grad_same_shape"&&x.shared_parent===false
   &&(same(x.requires_grad,[true,false])||same(x.requires_grad,[false,true]))&&x.saved_count===0
   &&x.requires_grad[x.side]===false&&x.expected_requires_grad===false&&x.variable_after===false&&x.recorded_public_after===false
   &&x.recorded_after_none===true&&x.map_name===x.role&&x.name_held===false&&x.name_gradient_bound===false&&x.native_public===false&&x.native_gradient_binding===null;
 }
 for(let i=0;i<samples.length;i++) {
  const sample=samples[i],row=rows[i];
  need(sample.id===i&&row.id===i&&sample.scope==="single_grad_same_shape"&&sample.shared_parent===false
   &&(same(sample.requires_grad,[true,false])||same(sample.requires_grad,[false,true]))&&(sample.operation==="add"||sample.operation==="sub"),"full admitted recorded case domain "+i);
  need(row.results.length===sample.actions.length&&same(row.results.map(e=>e.action),sample.actions),"complete recorded event population "+i);
  const originalMap=new Map(),proposedMap=new Map(),initialSources=new Map(),births=new Map(),retiredRoles=new Set(),variables=[true,true];
  function initial(name,value){const identity=idOf(value,"initial "+i+"/"+name);need(!originalMap.has(identity),"whole original distinct source/seed ids "+i);originalMap.set(identity,{kind:"initial",name});proposedMap.set(identity,{kind:"initial",name});if(roles.includes(name))initialSources.set(identity,{name,value});}
  initial("left",row.initial.left);initial("right",row.initial.right);
  need(row.held_seeds_before.length===3,"all three unchanged held seeds");row.held_seeds_before.forEach((v,n)=>initial("seed"+n,v));
  for(const created of row.held_gradient_creation) {
   const identity=idOf(created.first,"held birth "+i);need(!births.has(identity),"held reference gradient remains distinct by captured identity "+i);
   need(Number.isSafeInteger(created.event)&&created.event>=0&&created.event<row.results.length,"actual held birth index");
   births.set(identity,created);
  }
  const caseData={id:i,operation:sample.operation,requires_grad:sample.requires_grad,actions:sample.actions,retirements:[],old_first_source_collision:null,proposed_first_source_collision:null,held_gradient_births:births.size};
  for(let j=0;j<row.results.length;j++) {
   const event=row.results[j];totalEvents++;
   need(same(event.public_variables_before,variables),"complete recorded public-variable lifetime before "+i+"/"+j);
   if(event.action.startsWith("release_")) {
    totalRelease++;const sides=event.action==="release_both"?[0,1]:event.action==="release_left"?[0]:event.action==="release_right"?[1]:null;need(sides,"only declared release action");
    for(const side of sides)variables[side]=false;
    for(const side of sides)if(sample.requires_grad[side]===false) {
     const role=roles[side],value=event.before[role];need(value!==null,"first actual no-gradient source release retains original before snapshot");
     const identity=idOf(value,"retired source "+i+"/"+j),entry=proposedMap.get(identity);
     // The four native state fields below are explicit symbolic premises for this conditional projection, not physical observations.
     const fact={operation:sample.operation,scope:sample.scope,shared_parent:sample.shared_parent,requires_grad:sample.requires_grad,
      saved_count:0,side,role,expected_requires_grad:value.identity.requires_grad,variable_after:variables[side],
      recorded_public_after:event.public_variables_after[side],recorded_after_none:event.after[role]===null,
      map_name:entry&&entry.name,name_held:false,name_gradient_bound:false,native_public:false,native_gradient_binding:null};
     need(retirementAllowed(fact),"recorded reference retirement facts plus explicitly conditional original native assertions "+i+"/"+j);
     need(!retiredRoles.has(role)&&entry.kind==="initial"&&initialSources.has(identity),"retire exactly one original released constant reference mapping");
     retiredRoles.add(role);proposedMap.delete(identity);totalRetirements++;
     const record={case:i,event:j,action:event.action,role,tensor_impl:identity,recorded_reference_after:null,original_requires_grad:false,
      no_saved_by_unchanged_add_sub_source_classification:true,native_owner_premises_verified_here:false,conditional_on_unchanged_runtime_assertions:true};
     caseData.retirements.push(record);details.retirements.push(record);if(!eligibleExample)eligibleExample=fact;
    }
   }else if(event.action.startsWith("mutate_"))totalMutations++;
   else {
    need(event.action.startsWith("backward"),"only original declared backward action");totalBackwards++;
    need(event.status==="success","fixed160 recorded successful backward");
    for(const role of ["left","right","target"]) {
     const key=role+"_gradient",value=event.after[key];if(value===null)continue;
     const identity=idOf(value,"observed gradient "+i+"/"+j+"/"+role),prior=originalMap.get(identity),proposed=proposedMap.get(identity);
     if(prior&&prior.kind==="initial"&&caseData.old_first_source_collision===null) {
      const source=initialSources.get(identity);need(source,"no seed identity collision in full recorded domain");
      const born=births.get(identity);need(born&&born.event===j&&same(born.first,value),"complete actual held birth matches collision event");
      const sourceRole=source.name,side=roles.indexOf(sourceRole);
      need(sample.requires_grad[side]===false&&event.before[sourceRole]===null&&event.after[sourceRole]===null&&event.public_variables_before[side]===false&&event.public_variables_after[side]===false,"collision only with released absent no-gradient reference");
      const oldIdentity=source.value.identity,newIdentity=value.identity;
      need(oldIdentity.storage_impl!==newIdentity.storage_impl&&oldIdentity.tensor_data_ptr!==newIdentity.tensor_data_ptr&&oldIdentity.storage_data_ptr!==newIdentity.storage_data_ptr,"same numerical TensorImpl identifies recorded distinct storage/data lifetimes");
      const collision={case:i,event:j,gradient:key,source_role:sourceRole,tensor_impl:identity,source_identity:oldIdentity,gradient_identity:newIdentity,
       source_version:source.value.raw_version_before_snapshot,gradient_version:value.raw_version_before_snapshot,
       source_before_and_after_absent:true,source_public_before_and_after_false:true,
       native_error_expected_label:"same actual private accumulated TensorImpl "+role};
      if(caseData.old_first_source_collision===null){caseData.old_first_source_collision=collision;details.collisions.push(collision);collisionCases.add(i);}
     }
     if(proposed&&proposed.kind==="initial") {
      if(caseData.proposed_first_source_collision===null)caseData.proposed_first_source_collision={case:i,event:j,gradient:key,initial:proposed.name};
     }
     if(!prior)originalMap.set(identity,{kind:"gradient",name:role+"-gradient-event"+j});
     if(!proposed)proposedMap.set(identity,{kind:"gradient",name:role+"-gradient-event"+j});
    }
   }
   need(same(event.public_variables_after,variables),"complete recorded public-variable lifetime after "+i+"/"+j);
   for(const role of retiredRoles)need(event.after[role]===null,"retired constant stays absent from actual public reference observations");
  }
  need(caseData.proposed_first_source_collision===null,"proposed conditional dictionary projection has no stale source selection "+i);
  for(const [identity,created] of births) {
   need(proposedMap.get(identity)&&proposedMap.get(identity).kind==="gradient","each complete held gradient has its own projected native-gradient mapping "+i);
   const event=row.results[created.event];need(["left_gradient","right_gradient","target_gradient"].some(k=>event.after[k]!==null&&idOf(event.after[k],"birth check")===identity),"each held birth occurs in full original event");
  }
  details.cases.push(caseData);
 }
 need(totalEvents===480&&totalBackwards===408&&totalRelease===24&&totalMutations===48,"whole160 ordinary recorded event census");
 need(same([...collisionCases].sort((a,b)=>a-b),request.expected.failed_cases)&&details.collisions.length===4,"exact original four failed cases and no other recorded source/gradient collision");
 need(totalRetirements===16,"all16 recorded released constant mappings in the fixed160 domain");
 const receiptEnvelope=exactJSON(inputs.failure_receipt);let receipt=null;
 for(const c of receiptEnvelope.content||[])if(c.type==="text"){let v;try{v=exactJSON(c.text);}catch{}if(v&&v.stdout&&typeof v.stdout.text==="string"){need(receipt===null,"one complete extraction read record");receipt=v;}}
 need(receipt&&receipt.audit_recorded===true&&receipt.job_id===request.expected.failure_extract_job,"original extraction read receipt");
 const out=receipt.stdout,err=receipt.stderr;
 need(out.offset===0&&out.eof===true&&out.next_offset===out.size&&pin(out.text).bytes===out.size&&err.offset===0&&err.eof===true&&err.size===0&&err.text==="","complete original extracted stdout and empty stderr");
 const hex=byteString(base64("AA=="));need(hex.length===1&&hex.charCodeAt(0)===0,"bounded byte codec zero sanity");
 need(out.bytes_hex===Array.from(out.text).map(c=>c.charCodeAt(0).toString(16).padStart(2,"0")).join(""),"complete exact stdout bytes/text agreement");
 const failure=exactJSON(out.text);
 need(failure.status==="COMPLETE_ORIGINAL_FAILING_RUN_PRESERVED"&&same(failure.failures.map(f=>f.id),request.expected.failed_cases),"whole original failure population preserved");
 for(const f of failure.failures) {
  const collision=details.collisions.find(c=>c.case===f.id);need(collision&&f.error===collision.native_error_expected_label,"actual original error corresponds to stale mapping "+f.id);
  need(f.traceback.includes("/engine.py")&&f.traceback.includes("synchronize")&&f.traceback.includes('descriptor[48],descriptor[49]'),"actual original assertion location and full index/incarnation comparison "+f.id);
 }
 const guards=[
  ["not_add_sub",x=>{x.operation="mul";}],
  ["not_single_gradient_scope",x=>{x.scope="both_grad_same_shape";}],
  ["shared_parent",x=>{x.shared_parent=true;}],
  ["both_requires_gradient",x=>{x.requires_grad=[true,true];}],
  ["saved_parent_present",x=>{x.saved_count=1;}],
  ["constant_public_still_live",x=>{x.recorded_public_after=true;}],
  ["constant_still_observed",x=>{x.recorded_after_none=false;}],
  ["id_already_maps_gradient",x=>{x.map_name="left-gradient-event1";}],
  ["native_constant_still_public",x=>{x.native_public=true;}],
  ["native_constant_bound_gradient",x=>{x.native_gradient_binding="existing-gradient";}],
  ["retired_name_held",x=>{x.name_held=true;}],
  ["retired_name_is_gradient_binding",x=>{x.name_gradient_bound=true;}]
 ];
 need(eligibleExample&&retirementAllowed(eligibleExample),"actual reference metadata guard example conditional on unchanged native premises");
 for(const [name,mutate] of guards){const x=JSON.parse(JSON.stringify(eligibleExample));mutate(x);need(!retirementAllowed(x),"retirement predicate control "+name);details.controls.push({kind:"finite_metadata_predicate",name,ineligible_for_new_retirement:true,native_request_executed:false});}
 const precision=exactJSON('{"small":42,"large":9007199254740993,"decimal":1.234567890123456789,"negativeZero":-0.0,"exponent":1e-9999,"unicode":"\\u4e2d\\ud83d\\ude00"}');
 need(precision.small===42&&precision.large instanceof ExactNumber&&precision.large.number_token==="9007199254740993"
  &&precision.decimal.number_token==="1.234567890123456789"&&precision.negativeZero.number_token==="-0.0"&&precision.exponent.number_token==="1e-9999"&&precision.unicode==="中😀","exact JSON preserves all numeric tokens without float conversion");
 for(const raw of ['{"a":1,"a":2}','{"a":1,"\\u0061":2}','NaN','Infinity','-Infinity','01','[1,]','{"a":1} trailing']) {
  let rejected=false;try{exactJSON(raw);}catch{rejected=true;}need(rejected,"reject invalid exact JSON control");details.controls.push({kind:"exact_json",input:raw,rejected:true});
 }
 details.reference={complete_base64:pin(inputs.reference_base64),complete_gzip:request.numeric.gzip,complete_raw:request.numeric.raw,gzip_crc32_eof_size_and_raw_sha256_verified:true,
  cases:160,events:totalEvents,backwards:totalBackwards,release_events:totalRelease,mutations:totalMutations,conditional_retirements:totalRetirements,
  old_recorded_source_collisions:4,conditional_proposed_source_collisions:0,decimal_and_unsafe_integer_tokens_never_converted_to_float:true,tensor_values_recomputed:false};
 details.original_failure={job:request.expected.failed_job,receipt_job:receipt.job_id,complete_stdout:{bytes:out.size,sha256:pin(out.text).sha256},failed_cases:failure.failures,aggregate:failure.aggregate,original_archive:failure.failure_archive,archive_decoded_here:false};
 const report={schema:"heptatorch.audit.singlelinear160.reference-identity-lifetime.r156.v1",
  status:details.findings.length?"PASS_PURE_SOURCE_AND_RECORDED_LIFETIME_REVIEW_WITH_METADATA_FINDING":"PASS_PURE_SOURCE_AND_RECORDED_LIFETIME_REVIEW",
  packets:details.input_pins,whole_files_per_packet:74,whole_index_files:65,unchanged_files:69,changed_paths:changed,
  whole_historical_chains:9,whole_immediate_chains:9,new_module_whole_inverses:2,old_engine_assertion_lines_retained:sourceChecks.length,
  recorded_reference:details.reference,metadata_findings:details.findings,finite_retirement_controls:guards.length,exact_json_negative_controls:8,
  correction_engine:pin(engine),correction_preflight:pin(get(current,"probe/preflight.py")),original_failure_preserved:true,
  scope:{ordinary_source_and_recorded_metadata_only:true,subject_modules_imported:false,subject_observer_executed:false,controller_executed:false,
   native_executed:false,Torch_executed:false,runtime_replay_executed:false,debugger_or_frame_trace_executed:false,
   native_physical_owner_premises_proved_here:false,whole_four_failure_tar_decoded_here:false,
   tensor_numeric_or_Version_outputs_computed:false,old_numeric_qualification_transferred:false,default_runtime_or_family_qualification_granted:false},
  remaining_conditions:request.native_owner_premises_not_proved_by_projection};
 return {report,details};
}