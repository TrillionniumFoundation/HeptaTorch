function review3434Ordinary110Actual(raw,identity){
"use strict";let checks=0;
function need(ok,label){checks++;if(!ok)throw Error("3434 actual evidence: "+label);}
function same(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
function pin(text,n,sha,label){const id=identity(text);same(id,{bytes:n,sha256:sha},label);return id;}
function hex(s,label){need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),label+" hex");const b=new Uint8Array(s.length/2);for(let i=0;i<b.length;i++)b[i]=parseInt(s.slice(i*2,i*2+2),16);return b;}
function word(b,p,label){need(p>=0&&p+8<=b.length,label+" word bounds");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(b[p+i]);return n.toString();}
function state(r,id,label){const s=r.complete_states[id.sha256];need(!!s,label+" complete state exists");same(s.identity,id,label+" identity");same(s.complete_delta_from_initial.base,r.original_initial,label+" original delta base");same(s.complete_delta_from_initial.result,id,label+" result");need(s.complete_delta_from_initial.result_length===id.bytes,label+" length");}
const oldID=pin(raw.oldRaw,1739837,"1448ba20f8b3690897c48d1b69d95c96d68672259fe1477dee6cbb19a8a3fb7b","whole original failure");
const currentID=pin(raw.currentRaw,4952203,"9260a0fab04145f20336fb63ef3242a97223459f3f2ddb0f37cd3cbade504620","whole actual result");
const inputID=pin(raw.inputRaw,241003,"5af73203b6e03d334695d7444401175590d3c559c8e60ca25f45d457e1fc67f2","whole actual input");
const old=JSON.parse(raw.oldRaw),r=JSON.parse(raw.currentRaw),input=JSON.parse(raw.inputRaw),hs=r.public_source_histories,es=r.complete_original_entry_attempts,ts=r.complete_tensor_observations;
need(old.status==="FAIL_COMPLETE_FINITE_CURRENT3424_NONRETAINING_PUBLIC_SOURCE_MODEL"&&old.failed_stage==="input-final-before-release:a:query","original failure retained");
need(r.status==="PASS_COMPLETE_FINITE_CURRENT3434_NONRETAINING_PUBLIC_SOURCE_MODEL","actual source PASS");
same(r.source,{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},"whole3434 identity");
same(r.case,input.complete_case,"case bound to input");same(r.case,old.case,"original case unchanged");
same(r.expected_finite_reference,input.complete_reference,"original reference unchanged");
same(r.original_initial,old.original_initial,"original initial identity unchanged");
same(r.complete_original_initial_state_hex,old.complete_original_initial_state_hex,"whole original initial bytes unchanged");
same(identity(hex(r.complete_original_initial_state_hex,"initial")),r.original_initial,"whole initial hash");
need(hs.length===110&&es.length===111&&Object.keys(r.complete_states).length===58&&ts.length===23,"110/111/58/23 counts");
need(r.phases.length===110&&r.complete_native_replay_frames.length===110,"complete phases/replay");
need(old.public_source_histories.length===76&&old.complete_tensor_observations.length===20,"original failure counts");
const fields=["label","request_words","request","request_hex","before","after","status","response","response_hex","value","error","family"];
for(let i=0;i<75;i++)for(const f of fields)same(hs[i][f],old.public_source_histories[i][f],"unchanged original command "+(i+1)+" "+f);
same(ts.slice(0,20),old.complete_tensor_observations,"complete first20 capture objects unchanged");
const failureOld=old.public_source_histories[75],fixed=hs[75];
for(const f of ["label","request_words","request_hex","before","after"])same(fixed[f],failureOld[f],"same failure query "+f);
need(failureOld.status==="9"&&fixed.status==="0","original9 to actual0");
const events=[],refusals=[],releases=[],retry=[],readonly=[];let cursor=0;
for(let i=0;i<hs.length;i++){
 const h=hs[i],label=(i+1)+":"+h.label,q=hex(h.request_hex,label+" request"),o=hex(h.response_hex,label+" response");
 same(identity(q),h.request,label+" whole request hash");same(identity(o),h.response,label+" whole response hash");
 need(h.request_hex.startsWith("48544f5243483033"),label+" request magic");
 need(word(q,8,label)==="1"&&word(q,16,label)===String(q.length)&&word(q,24,label)==="0",label+" one complete original frame");
 need(h.request_words.length===1&&h.request_words[0].length===8,label+" eight words");
 for(let w=0;w<8;w++)same(word(q,32+8*w,label),h.request_words[0][w],label+" raw command word "+w);
 need(h.response_hex.startsWith("48544f5253503033")&&word(o,8,label)==="3"&&word(o,24,label)===h.status,label+" complete response header");
 same(h.before,i?hs[i-1].after:r.original_initial,label+" committed chain");state(r,h.before,label+" before");state(r,h.after,label+" after");
 same(r.phases[i],{label:h.label,before:h.before,after:h.after,history_index:i},label+" phase");
 same(r.complete_native_replay_frames[i],{label:h.label,request_hex:h.request_hex,expected_response_hex:h.response_hex,expected_status:h.status,expected_committed_state:h.after},label+" exact replay frame");
 const unchanged=JSON.stringify(h.before)===JSON.stringify(h.after);
 if(h.status!=="0"){need(unchanged,label+" refusal keeps Owner");refusals.push({command:i+1,label:h.label,status:h.status,Owner:h.before});}
 if(/:(query|read)$/.test(h.label)||h.request_words[0][0]==="53"){need(unchanged,label+" readonly");readonly.push(i+1);}
 need(h.attempts.length>0&&h.attempts.length<=8,label+" original attempt bound");
 for(const a of h.attempts){
  const e=es[cursor++];need(!!e&&e.entry==="entry",label+" original entry present");
  for(const [k,v] of Object.entries({stage:h.label,source:r.source,request:h.request,request_hex:h.request_hex,complete_cloned_state:a.cloned,complete_trial_state:a.complete_trial_state,entry_return:a.entry_returned,complete_entry_response:a.entry_response,complete_entry_response_hex:a.entry_response_hex,source_instructions:a.entry_source_instructions}))same(e[k],v,label+" entry "+k);
  same(identity(hex(a.entry_response_hex,label+" internal response")),a.entry_response,label+" whole internal response hash");
  state(r,a.cloned,label+" clone");state(r,a.complete_trial_state,label+" trial");
  if(a.discarded_trial_retry_from_original_committed)retry.push({command:i+1,label:h.label,ordinal:a.ordinal,status:a.entry_status,cloned:a.cloned,trial:a.complete_trial_state});
 }
 if(h.label.startsWith("release-public:")){need(h.status==="0",label+" successful release");releases.push({command:i+1,label:h.label,words:h.request_words[0]});}
 events.push({command:i+1,label:h.label,request:h.request,response:h.response,status:h.status,before:h.before,after:h.after,attempts:h.attempts.length});
}
need(cursor===111,"111 entries consumed exactly once");
need(retry.length===1&&retry[0].command===2&&retry[0].status==="3","only original first-create retry");
need(releases.length===14&&refusals.length===16,"14 releases and16 original refusals");
same(refusals.slice(0,2).map(x=>[x.command,x.label,x.status]),[[31,"wrong-seed-atomic-refusal","2"],[73,"after-freed-ordinary57","10"]],"original wrongseed2/freed10 preserved");
need(refusals.slice(2).every(x=>x.label.startsWith("released-public-handle-refusal:")&&x.status==="1"),"14 stale-handle refusals");
for(let i=75;i<81;i++){const h=hs[i];same(h.request_words[0].slice(0,3),["202","1",String(i%2?2:3)],"final input202 query/read "+(i+1));need(h.status==="0","final input query/read success");same(h.before,h.after,"each complete input query/read readonly");}

const byLabel=Object.fromEntries(ts.map(t=>[t.label,t]));need(Object.keys(byLabel).length===23,"unique capture labels");
const actualBorn=[];
for(const name of ["a","b","c"]){
 const before=byLabel["input:"+name],after=byLabel["input-final-before-release:"+name],spec=r.case.inputs[name];
 need(before&&after,"both input captures "+name);same(after.tensor.handle,before.tensor.handle,"same complete input handle "+name);
 same(after.tensor.physical_hex,spec.physical_hex,"complete input physical bytes "+name);same(after.tensor.logical_hex,before.tensor.logical_hex,"logical input bytes "+name);
 for(const f of ["rank","dtype","width","numel","shape","strides","offset_bytes","requires_grad","complete_tensor_row","complete_storage_row","complete_Version_row"])same(after.tensor[f],before.tensor[f],"input "+name+" "+f);
 need(after.public_protocol_opcode===202,"actual202 capture "+name);
 const words=after.tensor.complete_descriptor_words;need(words.length===84&&words[21]!=="0"&&words[45]==="0"&&words[48]==="0"&&words[49]==="0","actual completed epoch / empty own-gradient "+name);
 for(const prefix of ["first-gradient:","second-gradient:","held-first-after-clear:","held-first-after-second:"])same(byLabel[prefix+name].tensor.logical_hex,r.expected_finite_reference.leaf_gradients[name].logical_hex,"original gradient reference "+prefix+name);
 same(r.cycles[0].held_after_clear[name],r.cycles[1].first_held_after_second[name],"complete old held tensor unchanged after second backward "+name);
 const rel=hs.find(h=>h.label==="release-public:"+after.tensor.handle);need(!!rel&&rel.status==="0","actual born-input release "+name);
 same(rel.request_words[0].slice(0,4),["202","1","4",after.tensor.handle],"original202 method4 "+name);
 actualBorn.push({name,handle:after.tensor.handle,Owner:after.state,descriptor_offset:after.tensor.descriptor_offset,actual_fields:{incoming88:words[11],completed_epoch168:words[21],total_refs208:words[26],own_grad360:words[45],own_grad384:words[48],own_grad392:words[49]},query_and_read_each_complete_Owner_unchanged:true,original202_action4_release_completed:true});
}
for(const name of ["m","y","third"])same(byLabel["forward-result:"+name].tensor.logical_hex,r.expected_finite_reference.forward[name].logical_hex,"original forward reference "+name);
same(byLabel["seed-before"].tensor,byLabel["seed-after-all-graph-actions"].tensor,"complete seed capture unchanged");
same(r.cycles.map(c=>[c.retain_graph,c.backward_status]),[[1,"0"],[0,"0"]],"two original backward rounds");
need(r.cycles[1].freed_graph_status==="10"&&r.cycles[1].freed_graph_complete_Owner_unchanged===true,"original freed10 atomic");
need(r.wrong_seed_refusal.status==="2"&&r.wrong_seed_refusal.whole_rollback===true,"original wrongseed2 atomic");
const last=hs[109];need(last.label==="final-complete-Owner-audit"&&last.status==="0"&&last.value==="1","final originalpublic53 success");same(last.after,r.final,"final state identity");
const empty=r.complete_final_empty_Owner;need(empty.live_nodes.length===0,"original final reader no live descriptors");
for(const k of ["1","3","4","5","7","8"])need(Object.keys(empty.complete_eight_tables[k]).length===0,"original empty table "+k);
need(empty.complete_page_pairs.length===1&&Object.keys(empty.complete_eight_tables["2"]).length===1&&Object.keys(empty.complete_eight_tables["6"]).length===1,"only original descriptor-page allocator Storage/Hold remains");
for(const [key,a]of Object.entries(r.coverage))need(Array.isArray(a)&&new Set(a).size===a.length,"unique whole coverage "+key);
const prefix="ranknlegacy202_",blocks=r.coverage.blocks.filter(x=>x.startsWith(prefix)),edges=r.coverage.edges.filter(x=>x.startsWith(prefix)),calls=r.coverage.calls.filter(x=>x.includes(prefix));
const names=["storage_rows","private_span","page_disjoint","layout","work_zero","table_count","parent_refs","leaf_lifecycle","leaf_state_valid","query_lookup"].map(x=>prefix+x);
const functions=names.map(name=>({name,executed:blocks.some(x=>x.startsWith(name+".")),blocks:blocks.filter(x=>x.startsWith(name+"."))}));
need(functions.filter(x=>x.executed).length===9&&!functions.find(x=>x.name===prefix+"table_count").executed,"9 of10 helpers actually executed");
for(const b of ["query_lookup.legacy_audit","query_lookup.legacy_restored","query_lookup.done","leaf_lifecycle.empty_ok"])need(blocks.includes(prefix+b),"actual fallback "+b);
need(!blocks.includes(prefix+"leaf_lifecycle.nonempty"),"nonempty binding not executed");
same(functions.find(x=>x.name===prefix+"page_disjoint").blocks,["ranknlegacy202_page_disjoint.done","ranknlegacy202_page_disjoint.loop","ranknlegacy202_page_disjoint.start"],"single-page disjoint path only");
need(!blocks.some(x=>x.endsWith(".bad")),"no new guard rejection executed");
need(r.scope.actual_python===false&&r.scope.actual_native===false&&r.scope.actual_Torch===false&&r.scope.production_qualification==="HOLD","source-only boundary");
return {schema:"heptatorch.legacy2023434.ordinary110.actual-differential-review.v1",status:"PASS_EXACT_ORIGINAL_LEGAL110_SOURCE_REGRESSION_EVIDENCE",checks,
 inputs:{original_failure:{blob:"7928de87a4eb531139ffa8c2fcb7007f6b551df4",...oldID},actual_report_index:{blob:"b429f12c927aa059eb95620807078d89b4afb38a",bytes:1867,sha256:"34ea676c7ab829c8a33705d83643bc0b3df49d2a030b19c3b0fafe6465c65e92"},actual_report:currentID,actual_input:{blob:"e13b0d24a18ae59ed531725d023c83961337cdfc",...inputID}},
 source:r.source,counts:{commands:110,entry_trials:111,complete_states:58,captures:23,public_request_response_pairs_hashed:110,internal_responses_hashed:111,public_readonly_commands:readonly.length,refusals:16,releases:14},
 unchanged_prefix:{commands:75,per_command_fields:fields,complete_first20_capture_objects_equal:true},
 fixed_original_failure:{command:76,label:fixed.label,request:fixed.request,whole_Owner:fixed.before,old_status:failureOld.status,new_status:fixed.status,new_response:fixed.response},
 actual_born_inputs:actualBorn,complete_event_receipts:events,complete_refusal_receipts:refusals,complete_release_commands:releases,original_capacity_retry:retry,
 coverage:{functions,complete_new_blocks:blocks,complete_new_edges:edges,complete_new_calls:calls},
 final:{state:r.final,original_complete_empty_Owner:empty},
 scope:{actual_HIA_source_execution:true,actual_Python:false,actual_native:false,actual_Torch:false,full_state_delta_redecode_in_this_review:false,all_report_bytes_and_wire_bytes_hashed:true,complete_state_presence_and_identity_linkage_checked:true,old_failure_prefix_Owner_identities_and_full_capture_objects_equal:true,unexecuted:["nonempty own-gradient binding branch","op37/op38 variable-parent table validation","two-or-more descriptor page disjoint comparisons","new guard rejection paths","rank0/rank1/rank3/rank4 compatibility trajectories","native compiler and native execution"],qualification:"HOLD pending independent complete state data review and source/native qualification",no_new_HIA_execution_in_this_reader:true,no_corrupted_Owner_fixture:true}};
}