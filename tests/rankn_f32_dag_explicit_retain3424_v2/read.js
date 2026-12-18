function reviewExplicitRetain3424Report(raw,expected,packet,fixtureIndex){
 "use strict";
 const U=new Function(packet.complete_identity_utility)(),id=U.identity,need=(v,m)=>{if(!v)throw Error("retained data: "+m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x,same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const assertSame=(a,b,m)=>need(same(a,b),m),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const publicCount=function decodeOriginalPublicCount(raw){
 if(typeof raw!=="string"||!/^(0|[1-9][0-9]*)$/.test(raw))throw Error("original public-count codec requires a canonical u64 word");
 const word=BigInt(raw);if(word>18446744073709551615n)throw Error("original public-count codec requires a u64 word");
 if(word===1n)return 1n;
 const low=word&4294967295n;
 return (word>>32n)===1n&&low>=2n?low:0n;
};
 for(const[k,pin]of Object.entries(packet.fixed_code_identities))assertSame(id(packet[k]),pin,"fixed complete code "+k);
 const base=eval("("+packet.complete_state_decoder+")")(id,U.digest),baseReport=base.audit(raw,expected),r=base.strictJSON(raw),fixture=packet.complete_fixtures.cases[fixtureIndex];
 need(fixture&&fixture.index===fixtureIndex,"exact fixture index");
 const regenerated=eval("("+packet.complete_fixture_generator+")")(packet.complete_parent_cases,packet.complete_reverse_reference,id);
 assertSame(regenerated,packet.complete_fixtures,"complete finite fixture and reference reconstruction");
 const c=fixture.case,reference=fixture.reference,expectedCycles=fixture.expected_gradient_cycles;
 assertSame(r.case,c,"complete exact retained fixture");assertSame(r.expected_finite_reference,reference,"complete finite reference");assertSame(r.expected_gradient_cycles,expectedCycles,"all exact three-cycle expectations");
 const capture=eval("("+packet.complete_tensor_capture+")"),emptyOwner=eval("("+packet.complete_original_final_empty_Owner_reader+")"),queryPlan=eval("("+packet.complete_query_plan+")");
 const initial=base.hex(r.complete_original_initial_state_hex,"whole initial"),cache=new Map();
 function state(pin){if(pin.sha256===r.original_initial.sha256){assertSame(pin,r.original_initial,"initial identity");return initial;}
  if(cache.has(pin.sha256))return cache.get(pin.sha256);
  const row=r.complete_states[pin.sha256];need(row,"whole state exists");assertSame(pin,row.identity,"whole state pin");
  const b=base.decodeRow(initial,r.original_initial,pin.sha256,row).bytes;cache.set(pin.sha256,b);while(cache.size>2)cache.delete(cache.keys().next().value);return b;
 }
 const observationMap=new Map;for(let i=0;i<r.complete_tensor_observations.length;i++){const o=r.complete_tensor_observations[i];need(!observationMap.has(o.label),"unique complete observation label");observationMap.set(o.label,{...o,index:i});}
 let cursor=0,current=r.original_initial;const used=new Set,flags={},tokens={},live=[],captures=[],bindings=[],clears=[],heldChecks=[],held=[],duplicates=[],defaults=[],enables=[],cycles=[],releases=[],graphSavedSnapshots=[],gradientStorageVersionChecks=[];
 const projection=t=>({dtype:t.dtype,shape:t.shape,strides:t.strides,offset_bytes:t.offset_bytes,physical_hex:t.physical_hex,logical_hex:t.logical_hex,storage:t.complete_descriptor_words[27],version_handle:t.complete_descriptor_words[28],version:t.complete_Version_row[2]});
 function take(label,words,status=0,value=undefined,payload=null){
  need(cursor<r.public_source_histories.length,"next complete frame "+label);const h=r.public_source_histories[cursor],at=cursor++;
  need(h.label===label,"exact ordered public label "+label);assertSame(h.request_words,[[...words,...Array(8-words.length).fill(0)].map(String)],"entire request words "+label);
  need(h.status===String(status),"exact public status "+label);if(value!==undefined)need(h.value===String(value),"exact public value "+label);
  assertSame(h.before,current,"whole previous commit "+label);if(payload===null)need(h.request.bytes===96,"no unadmitted request payload "+label);else need(h.request_hex===payload,"complete fixed payload "+label);
  current=h.after;return {h,index:at};
 }
 function observe(label,handle,expectedValue){
  const o=observationMap.get(label);need(o&&!used.has(o.index),"one exact complete observation "+label);used.add(o.index);assertSame(o.state,current,"exact observation state "+label);
  const bytes=state(o.state),t=capture(bytes,handle,flags[String(handle)]??0);assertSame(t,o.tensor,"every captured descriptor/row/geometry/data byte "+label);
  if(expectedValue){need(t.dtype===c.dtype,"fixed dtype");assertSame(t.shape,expectedValue.shape,"whole shape "+label);need(t.logical_hex===expectedValue.logical_hex,"every expected logical bit "+label);}
  captures.push({index:o.index,label,state:o.state,handle:String(handle),retained_enabled:t.retained_enabled,all_complete_capture_fields_reexecuted:true});return {tensor:t,index:o.index};
 }
 function tensor(handle,label,expectedValue){
  const before=current,o=observe(label,handle,expectedValue),plan=queryPlan(o.tensor);
  const q=take(label+":query",plan.query_words(handle)),read=take(label+":read",plan.read_words(handle));
  assertSame(q.h.before,q.h.after,"individual complete public query leaves Owner unchanged");
  assertSame(read.h.before,read.h.after,"individual complete public read leaves Owner unchanged");
  assertSame(current,before,"complete public tensor reads leave Owner unchanged");
  const qb=base.hex(q.h.response_hex,label+" query"),rb=base.hex(read.h.response_hex,label+" read");
  need(qb.length===64+8*plan.query_fields.length,"entire public query extent");assertSame(Array.from({length:plan.query_fields.length},(_,i)=>String(base.get(qb,64+8*i,"query"))),plan.query_fields,"all original public query fields");
  need(rb.length===64+o.tensor.logical_hex.length/2&&hex(rb.slice(64))===o.tensor.logical_hex,"complete original public logical read");
  return o;
 }
 function audit(label){take(label,[53],0,1);}
 function create(name,row){
  const geometry=[row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides],body=base.hex(row.physical_hex,"whole physical fixture"),geoBytes=geometry.length*8,request=new Uint8Array(96+geoBytes+body.length),view=new DataView(request.buffer);
  const words=[147,1,1,96,geoBytes,96+geoBytes,body.length,0],header=[3688527548797375560n,1n,BigInt(request.length),0n,...words.map(BigInt),...geometry.map(BigInt)];
  header.forEach((n,i)=>view.setBigUint64(8*i,n,true));request.set(body,96+geoBytes);
  const result=take("create:"+name,words,0,undefined,hex(request));need(result.h.value&&result.h.value!=="0","created nonzero public handle");tokens[name]=result.h.value;live.push(result.h.value);
  if(row.requires)take("enable-required:"+name,[202,1,1,result.h.value],0,result.h.value);
  return result.h.value;
 }
 function binding(name,gradient,label){
  const o=observe(label+":target:"+name,tokens[name]),d=o.tensor.complete_descriptor_words;
  if(gradient)need(d[45]==="1"&&d[48]===gradient.node&&d[49]===gradient.complete_descriptor_words[40]&&BigInt(gradient.complete_descriptor_words[50])>=1n,"full binding relation");
  else need(d[45]==="0"&&d[48]==="0"&&d[49]==="0","all empty binding words");
  bindings.push({label,name,state:current,target_handle:tokens[name],target_observation_index:o.index,gradient_handle:gradient?gradient.handle:null,gradient_node:gradient?gradient.node:null,gradient_uid:gradient?gradient.complete_descriptor_words[40]:null});
 }
 const leafNames=Object.keys(c.inputs).filter(n=>c.inputs[n].requires),nonleafNames=c.retain_nonleaf_names,targets=[...leafNames,...nonleafNames];
 function graphSavedBoundary(phase){
  const rows=[];
  for(const name of nonleafNames){
   const o=observe("Saved-"+phase+":"+name,tokens[name]),t=o.tensor,d=t.complete_descriptor_words;
   need(t.retained_enabled===1,"retained flag remains1 at exact backward boundary");
   if(phase==="third.after")need(d[35]==="0"&&d[36]==="0"&&d[41]==="1","third freeing backward clears both Saved identities and sets freed");
   else{
    need(BigInt(d[35])>0n&&BigInt(d[36])>0n&&d[41]==="0","both Saved identities retained and graph not freed");
    if(phase!=="first.before"){const before=graphSavedSnapshots[0].complete_targets.find(x=>x.name===name).tensor.complete_descriptor_words;need(d[35]===before[35]&&d[36]===before[36],"exact unchanged original two Saved identities");}
   }
   rows.push({name,handle:tokens[name],observation_index:o.index,tensor:t});
  }
  graphSavedSnapshots.push({phase,state:current,complete_targets:rows});
 }
 function publish(cycle){
  const captured={};
  for(const name of targets){
   const got=take("cycle"+cycle+"-get-gradient:"+name,[91,tokens[name]]),handle=got.h.value;need(handle&&handle!=="0"&&!held.some(x=>x.handle===handle),"fresh held gradient identity");
   live.push(handle);const o=tensor(handle,"cycle"+cycle+"-gradient:"+name,expectedCycles[cycle-1][name]),t=o.tensor;
   need(t.requires_grad==="0"&&t.retained_enabled===0,"gradient has no history/retention");
   for(const previous of held.filter(x=>x.name===name)){
    need(t.complete_descriptor_words[27]!==previous.tensor.complete_descriptor_words[27]&&t.complete_descriptor_words[28]!==previous.tensor.complete_descriptor_words[28],"both Storage and Version differ from every held earlier round");
    gradientStorageVersionChecks.push({name,previous_cycle:previous.cycle,cycle,previous_observation_index:previous.observation_index,current_observation_index:o.index,previous_storage:previous.tensor.complete_descriptor_words[27],current_storage:t.complete_descriptor_words[27],previous_version:previous.tensor.complete_descriptor_words[28],current_version:t.complete_descriptor_words[28],both_distinct:true});
   }
   const row={cycle,name,handle,observation_index:o.index,tensor:t};held.push(row);captured[name]=t;binding(name,t,"cycle"+cycle+"-binding");
   if(cycle===1&&name===c.duplicate_public_gradient_target){
    take("cycle1-duplicate-public-gradient:"+name,[91,tokens[name]],0,handle);live.push(handle);
    const after=observe("cycle1-duplicate-public-owner:"+name,handle);
    need(publicCount(t.complete_descriptor_words[25])>0n&&publicCount(after.tensor.complete_descriptor_words[25])===publicCount(t.complete_descriptor_words[25])+1n,"actual duplicate public acquisition");
    assertSame(projection(t),projection(after.tensor),"duplicate public hold value/Version stable");
    duplicates.push({cycle,name,handle,first_observation_index:o.index,after_observation_index:after.index,public_references_added:1});
   }
  }return captured;
 }
 function checkHeld(label){
  for(const h of held){const o=tensor(h.handle,label+":cycle"+h.cycle+":"+h.name,expectedCycles[h.cycle-1][h.name]);
   assertSame(projection(h.tensor),projection(o.tensor),"entire held data/geometry/Version stable");
   heldChecks.push({label,cycle:h.cycle,name:h.name,handle:h.handle,original_observation_index:h.observation_index,current_observation_index:o.index,all_value_geometry_and_version_fields_equal:true});
  }
 }
 function clear(names,label){
  for(const name of names){const row=take(label+":clear:"+name,[92,tokens[name],0],0,1);take(label+":query-empty:"+name,[91,tokens[name]],0,0);binding(name,null,label);
   if(nonleafNames.includes(name)){const before=current;take(label+":retain-still-enabled:"+name,[94,tokens[name]],0,1);assertSame(current,before,"clear keeps enabled flag and query is read-only");}
   clears.push({label,name,clear_history_index:row.index,state:current});
  }audit(label+":complete-Owner-audit");
 }
 audit("initial-complete-Owner-audit");
 const inputs={};
 for(const[name,row]of Object.entries(c.inputs)){
  const handle=create(name,row),o=tensor(handle,"input:"+name),t=o.tensor;
  need(t.requires_grad===String(row.requires)&&same(t.shape,row.shape)&&same(t.strides,row.strides)&&t.offset_bytes===String(row.offset*t.width)&&t.physical_hex===row.physical_hex,"all original input fields");
  inputs[name]=t;
 }
 const seed=create("seed",c.seed),seedBefore=tensor(seed,"seed-before",reference.seed).tensor;
 for(const op of c.operations){
  const result=take("forward:"+op.name,[32,tokens[op.a],tokens[op.b]]),h=result.h.value;need(h&&h!=="0","real whole forward handle");
  tokens[op.name]=h;live.push(h);const o=tensor(h,"forward-result:"+op.name,reference.forward[op.name]);need(o.tensor.requires_grad==="1","forward graph requires grad");
  audit("Owner-after-forward:"+op.name);
 }
 const root=tokens[c.operations.at(-1).name];
 for(const name of nonleafNames){
  const h=tokens[name],before=current,q=take("retain-default:"+name,[94,h],0,0);assertSame(current,before,"initial retention query read-only");
  defaults.push({name,history_index:q.index,status:q.h.status,value:q.h.value,before:q.h.before,after:q.h.after});
  take("retain-initial-gradient-empty:"+name,[91,h],0,0);binding(name,null,"retain-before-enable");
  const enabled=take("retain-enable:"+name,[93,h],0,1);flags[String(h)]=1;
  const after=observe("retain-enabled-descriptor:"+name,h),queryBefore=current;take("retain-enabled-query:"+name,[94,h],0,1);assertSame(current,queryBefore,"public enabled query read-only");
  need(after.tensor.retained_enabled===1,"strict complete retained capture");
  const repeatedBefore=current,again=take("retain-enable-again:"+name,[93,h],0,1);assertSame(current,repeatedBefore,"whole-state repeated enable idempotent");
  enables.push({name,handle:h,first_status:enabled.h.status,first_value:enabled.h.value,repeated_status:again.h.status,repeated_value:again.h.value,repeat_whole_Owner_unchanged:true});
 }
 audit("retention-enabled-complete-Owner-audit");
 const wrong=create("wrong-seed",c.wrong_seed),wrongBefore=current,wrongRow=take("wrong-seed-atomic-refusal",[57,root,wrong,1],2);assertSame(current,wrongBefore,"wrong seed complete rollback");
 for(const name of targets){take("wrong-seed-empty-gradient:"+name,[91,tokens[name]],0,0);binding(name,null,"wrong-seed-empty");}
 graphSavedBoundary("first.before");
 const first=take("backward-first-retained",[57,root,seed,1],0,1);
 graphSavedBoundary("first.after");
 const g1=publish(1);
 cycles.push({cycle:1,retain_graph:1,backward_status:first.h.status,gradients:g1});audit("cycle1-complete-Owner-audit");
 clear(leafNames,"after-cycle1-leaves-only");checkHeld("held-after-cycle1-leaf-clear");
 for(const name of nonleafNames)binding(name,g1[name],"after-cycle1-nonleaf-binding-retained");
 const second=take("backward-second-retained",[57,root,seed,1],0,1);
 graphSavedBoundary("second.after");
 const g2=publish(2);
 cycles.push({cycle:2,retain_graph:1,backward_status:second.h.status,gradients:g2,leaf_scale:1,nonleaf_scale:2});audit("cycle2-complete-Owner-audit");checkHeld("held-after-cycle2");
 clear(targets,"after-cycle2-all-bindings");checkHeld("held-after-cycle2-all-clear");
 const third=take("backward-third-freeing",[57,root,seed,0],0,1);
 graphSavedBoundary("third.after");
 const g3=publish(3);
 cycles.push({cycle:3,retain_graph:0,backward_status:third.h.status,gradients:g3,leaf_scale:1,nonleaf_scale:1});audit("cycle3-complete-Owner-audit");checkHeld("held-after-cycle3");
 const freedBefore=current,freed=take("after-freed-ordinary57",[57,root,seed,0],7);assertSame(current,freedBefore,"all retained bindings/held gradients survive failed freed backward unchanged");
 cycles[2].freed_graph_status="7";cycles[2].freed_graph_complete_Owner_unchanged=true;
 clear(targets,"after-cycle3-final-bindings");checkHeld("held-after-final-clear");
 const seedAfter=tensor(seed,"seed-after-all-graph-actions",reference.seed).tensor;assertSame(projection(seedBefore),projection(seedAfter),"all seed data/geometry/Version stable");
 for(const[name,before]of Object.entries(inputs)){const after=tensor(tokens[name],"input-final-before-release:"+name).tensor;assertSame(projection(before),projection(after),"original input bytes/geometry/Version unchanged");}
 for(const h of [...live].reverse()){
  const n=live.filter(x=>x===h).length;need(n>0,"real acquired public reference");
  need(publicCount(capture(state(current),h,flags[String(h)]??0).complete_descriptor_words[25])===BigInt(n),"complete decoded public count before each actual release");
  const result=take("release-public:"+h+":reference:"+n,[202,1,4,h]);live.splice(live.lastIndexOf(h),1);
  const remaining=live.filter(x=>x===h).length;
  if(remaining){const original=held.find(x=>x.handle===h);need(original,"known duplicated held gradient");const t=tensor(h,"remaining-held-public-reference:"+h+":"+remaining,expectedCycles[original.cycle-1][original.name]).tensor;
   assertSame(projection(t),projection(original.tensor),"remaining public holder values preserved");need(publicCount(t.complete_descriptor_words[25])===BigInt(remaining),"exact remaining public references");
  }else take("released-public-handle-refusal:"+h,[147,1,2,h],1);
  releases.push({handle:h,before_references:n,remaining_references:remaining,release_status:result.h.status,stale_public_query_expected:remaining===0});
 }
 need(live.length===0,"all acquired references consumed");audit("final-complete-Owner-audit");
 need(cursor===r.public_source_histories.length&&used.size===r.complete_tensor_observations.length&&captures.every((x,i)=>x.index===i),"every ordered frame and full tensor observation consumed once");
 assertSame(r.final,current,"whole final committed state");
 const finalOwner=emptyOwner(state(current),[]);assertSame(finalOwner,r.complete_final_empty_Owner,"original complete eight-table/page/empty-node observer independently reexecuted");
 assertSame(r.nonleaf_retention_default_queries,defaults,"all initial retention-query records");assertSame(r.nonleaf_retention_enable_records,enables,"all actual93/94 records");
 assertSame(r.complete_graph_Saved_lifecycle,graphSavedSnapshots,"all four complete Saved lifecycle captures");
 assertSame(r.complete_gradient_storage_version_checks,gradientStorageVersionChecks,"all complete prior/new Storage and Version comparisons");
 assertSame(r.complete_binding_checks,bindings,"every full binding relation record");assertSame(r.complete_binding_clears,clears,"all clear records");
 assertSame(r.complete_held_gradients,held,"all held gradient snapshots");assertSame(r.complete_held_gradient_checks,heldChecks,"all held-gradient preservation comparisons");assertSame(r.complete_duplicate_public_holds,duplicates,"all duplicate public holders");
 assertSame(r.cycles,cycles,"all three complete backward cycle records");assertSame(r.public_reference_release_records,releases,"every released public reference");
 assertSame(r.wrong_seed_refusal,{status:"2",whole_rollback:true},"wrong-seed2 summary");assertSame(r.freed_graph_refusal,{status:"7",whole_rollback:true},"freed7 summary");
 need(r.forward_completed===true&&r.actual_forward_refusals.length===0&&r.actual_Version_mutation===null,"no hidden forward refusal or mutation");
 need(r.scope.active_nonleaf_retention_enabled_in_this_case===true&&r.scope.retention_setter93_attempted===true&&r.scope.production_qualification==="HOLD","exact enabled source-only scope");
 for(const k of ["actual_python","actual_native","actual_Torch"])need(r.scope[k]===false,"no transferred native/Torch claim");
 const requiredCalls=["retained_enable","retained_query","ranknretain_v1_capture","ranknretain_v1_copy_seed","ranknretain_v1_accumulate","ranknretain_v1_sum_fresh","ranknretain_v1_grad_clear","ranknretain_v1_grad_get"],coverage=[];
 for(const name of requiredCalls){const calls=r.coverage.calls.filter(x=>x.endsWith(":"+name));need(calls.length>0,"actual explicit-retain source coverage "+name);coverage.push({name,complete_unique_callsites:calls});}
 return {schema:"heptatorch3424.explicit-retain-independent-evidence-review.v1",status:"PASS_COMPLETE_EXPLICIT_RETAIN_SOURCE_DATA_ONLY",fixture_index:fixtureIndex,source_report:id(raw),source:r.source,complete_original_data_decode:baseReport,complete_semantic_frame_count:cursor,complete_tensor_capture_reexecutions:captures,complete_graph_Saved_lifecycle:graphSavedSnapshots,complete_gradient_storage_version_checks:gradientStorageVersionChecks,complete_retained_bindings:bindings,complete_binding_clear_records:clears,complete_held_gradient_preservation_checks:heldChecks,complete_duplicate_public_holds:duplicates,complete_release_records:releases,complete_required_callsite_coverage:coverage,all_three_cycles_and_wrongseed2_freed7_bound:true,all_original_empty_Owner_fields_reexecuted:true,root_data_decoder_original_helpers_unchanged:true,original_runner_changed:false,original_six_cases_changed:false,HIA_VM_reexecuted_by_reader:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD; complete finite explicit-retain hosted-source evidence only."};
}