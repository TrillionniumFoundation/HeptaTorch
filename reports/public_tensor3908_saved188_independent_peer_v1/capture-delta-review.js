async function reviewTensor3908Saved188CaptureDelta(packet,raws,U,T,G){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("saved188 capture delta peer: "+s);checks.push(s);};
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));}
const id=p=>({bytes:p.bytes,sha256:p.sha256}),pin=p=>({blob_sha:p.blob_sha,...id(p)});
need(packet.schema==="heptatorch.public.tensor3908.saved188-independent-capture-delta-input.v1"&&packet.NON_NATIVE_ONLY===true,"explicit independent SOURCE delta");
need(eq(Object.keys(packet.sources).sort(),Object.keys(raws).sort()),"entire declared source input set");
for(const[k,p]of Object.entries(packet.sources))need(eq(U.identity(raws[k]),id(p))&&G(raws[k])===p.blob_sha,"entire source identity "+k);
const delta=JSON.parse(raws.delta),oldInput=JSON.parse(raws.metadata_input);
need(delta.complete_changed_files.length===2&&eq(delta.complete_independent_counterexample,packet.counterexample),"exact two changed sources and preserved independent failure");
let edits=0;for(const row of delta.complete_changed_files){
const role=row.path.endsWith("/receive.js")?"receive":row.path.endsWith("/load.js")?"loader":null;need(role!==null&&row.complete_before===raws[role+"_before"]&&row.complete_after===raws[role+"_after"]&&eq(row.before,packet.sources[role+"_before"])&&eq(row.after,packet.sources[role+"_after"]),"entire actual old/new source "+role);
let f=row.complete_before;
for(const[e,i]of row.complete_edits.map((e,i)=>[e,i])){need(e.before.length>0&&f.split(e.before).length===2,"one full before "+role+"/"+i);f=f.replace(e.before,e.after);edits++;}
need(f===row.complete_after,"complete forward source "+role);
for(let i=row.complete_edits.length-1;i>=0;i--){const e=row.complete_edits[i];need(f.split(e.after).length===2,"one full inverse "+role+"/"+i);f=f.replace(e.after,e.before);}
need(f===row.complete_before,"complete source inverse "+role);
}
need(edits===9,"exact nine complete edits");
for(const[k,p]of Object.entries(delta.complete_unchanged_sources)){const role=k==="plan"?"complete_plan":k;need(eq(p,oldInput.sources[role]),"unchanged full metadata/codec/IO source "+k);}
const extract=s=>JSON.parse(s.split("const inputs=")[1].split(";\nconst U=")[0]),before=extract(raws.loader_before),after=extract(raws.loader_after);
need(eq(before,{...after,saved188_receive:packet.sources.receive_before})&&eq(after.saved188_receive,packet.sources.receive_after),"only receiver pin changed in full loader input map");
const block=(s,a,b)=>{const x=s.indexOf(a),y=s.indexOf(b,x);need(x>=0&&y>x,"unique complete block boundaries");return s.slice(x,y);};
need(block(raws.receive_before,"  const sourceRaw=d.planRaw;","  const terminal={").replaceAll("store(key,","saveState(key,")===block(raws.receive_after,"  const sourceRaw=d.planRaw;","  const terminal={"),"entire eight-part/188-member data plane unchanged except independent state wrapper");
need(block(raws.receive_before,"async function execute(request){",'  store(key,{...base,status:"STARTED"')===block(raws.receive_after,"async function execute(request){",'  saveState(key,{...base,status:"STARTED"'),"whole original mode/guard/GO/START predicates unchanged");
need(block(raws.receive_before,"  const terminal={",'  store(key,{...terminal,status:')===block(raws.receive_after,"  const terminal={","  localCapture.terminal(raw);"),"entire original terminal and budget predicates unchanged");
const required=[
["receive_after","function saveState(key,value){return store(key,localCapture.state(key,value));}","local full serialization before external callback"],
["receive_after","function state(key,value){const raw=JSON.stringify(value,null,2)+\"\\n\";stateKey=key;stateRaw=raw;return JSON.parse(raw);}","independent callback value"],
["receive_after","localCapture.primary(e);","primary captured before failure helpers"],
["receive_after","if(stateCaptured){","state-failed publication blocked"],
["receive_after","failure_publication_skipped_after_state_error:!stateCaptured","explicit stopped publication record"],
["receive_after","localCapture.terminal(raw);","terminal capture before callback"],
["receive_after","localCapture.returned(outer);","return capture before final callback"],
["receive_after","snapshot:localCapture.snapshot","receiver snapshot exposed"],
["receive_after","  throw e;","exact primary is rethrown"],
["loader_after",'Object.defineProperty(loadTensor3908Saved188OriginalFiles,"get_last_execution_capture",{value:receiver.snapshot});',"loader retains primitive-failure snapshot handle"]
];for(const[k,s,label]of required)need(raws[k].includes(s),label);
need(raws.loader_after.indexOf('Object.defineProperty(loadTensor3908Saved188OriginalFiles,"get_last_execution_capture"')<raws.loader_after.indexOf("return await receiver.execute(request)"),"snapshot handle installed before sole call");
need((raws.receive_after.match(/return store\(/g)||[]).length===1&&(raws.receive_after.match(/(?<!saveState)\bstore\(key,/g)||[]).length===1,"one isolated external store site");

const Receive=new Function(raws.receive_after+";return createTensor3908Saved188Receiver;")(),scenarios=[];
function fakeError(label){const e=new Error("NON_NATIVE_"+label);e.stack="NON_NATIVE constructed exact exception fixture: "+label;return e;}
for(const [name,primary,secondary]of [["original-counterexample",fakeError("PRIMARY"),fakeError("SECONDARY")],["undefined-primary-null-secondary",undefined,null]]){
const fakePin={blob_sha:"1".repeat(40),bytes:1,sha256:"2".repeat(64)},whole={bytes:1,sha256:"3".repeat(64)},d={profile:{fixed_original_ZIP:whole,fixed_publications:{scope:"NON_NATIVE"},required_inputs:{"saved/join_result":fakePin}},plan:{whole_ZIP:whole},planPin:fakePin};
const B={data:()=>d,equal:eq,pin,profilePin:fakePin},calls={read:0,publish:0,state:0,codec:0},attempts=[];
const mockIOEvents=[{scope:"NON_NATIVE",operation:"mock-read",complete_tool_response:{raw_body:'{"st_mtime_ns":1797740651873491614}\n',meaning:"constructed exact raw response fixture, not an actual tool response"}}];
const IO={async read(){calls.read++;throw primary;},async publish(){calls.publish++;throw Error("NON_NATIVE publication must be skipped after state failure");},snapshot(){return mockIOEvents;},gitBlobSha:()=>"1".repeat(40)};
const deny=new Proxy({}, {get(){calls.codec++;throw Error("NON_NATIVE no codec access");}});
const receiver=Receive({B,token:{NON_NATIVE:true},U,UTF8:T,codec:deny,zipReader:deny,streamingSHA256:null,IO,hostSourcePins:{NON_NATIVE:true}},()=>undefined,(key,value)=>{calls.state++;attempts.push({key,complete_raw_before_callback:JSON.stringify(value,null,2)+"\n"});value.complete_original_error.message="EXTERNAL_MUTATION";value.complete_members_before_failure.push({NON_NATIVE:"EXTERNAL_MUTATION"});value.complete_IO_before_failure_publication[0].complete_tool_response.raw_body="EXTERNAL_MUTATION";throw secondary;});
let threw=false,observed;try{await receiver.execute({mode:"receive-fixed188-original-members-once",execution_id:"NON_NATIVE-peer-"+name,root_go:fakePin,start:fakePin,root_go_publication:"4".repeat(40)});}catch(e){threw=true;observed=e;}
const snap=receiver.snapshot(),first=JSON.parse(snap.complete_first_failure_raw),last=JSON.parse(snap.complete_final_failure_raw);
need(threw&&Object.is(observed,primary)&&snap.original_primary_present&&Object.hasOwn(snap,"original_primary_value")&&Object.is(snap.original_primary_value,primary),"same exact primary value returned and locally retained "+name);
need(calls.read===1&&calls.state===1&&calls.publish===0&&calls.codec===0,"only mock read and failed state; no publication or codec "+name);
need(first.durable_START_entered===false&&last.durable_START_entered===false&&first.complete_members_before_failure.length===0&&last.complete_members_before_failure.length===0&&last.failure_publication_skipped_after_state_error===true&&last.failure_publication_attempted===false,"failure before START and no extra publication "+name);
need(snap.complete_secondary_values.length===1&&snap.complete_secondary_values[0].stage==="initial_failure_state_callback"&&Object.is(snap.complete_secondary_values[0].value,secondary),"separate exact secondary retained "+name);
need(first.complete_original_error.message!=="EXTERNAL_MUTATION"&&last.complete_original_error.message!=="EXTERNAL_MUTATION"&&first.complete_IO_before_failure_publication[0].complete_tool_response.raw_body===mockIOEvents[0].complete_tool_response.raw_body&&mockIOEvents[0].complete_tool_response.raw_body.includes("1797740651873491614"),"independent full raw capture immune to callback mutation "+name);
const expectedPrimaryType=primary===undefined?"undefined":"object",expectedSecondaryType=secondary===null?"null":"object";
need(snap.complete_original_primary_error.value_type===expectedPrimaryType&&snap.complete_secondary_errors[0].complete_error.value_type===expectedSecondaryType,"null/undefined exact typed descriptors "+name);
const copied=JSON.parse(JSON.stringify(snap));delete copied.original_primary_value;delete copied.complete_secondary_values;
scenarios.push({name,scope:"NON_NATIVE constructed exceptions and mock IO only",complete_calls:calls,primary_type:expectedPrimaryType,secondary_type:expectedSecondaryType,exact_primary_identity_preserved:true,exact_secondary_identity_preserved:true,complete_snapshot_without_JS_identity_references:copied,complete_state_callback_inputs:attempts,complete_mock_IO_events:mockIOEvents,actual_payload_reads:0,actual_GO_or_START_created:false,actual_codec_calls:0,actual_tools:0});
}
return{schema:"heptatorch.public.tensor3908.saved188-independent-capture-delta-review.v1",status:"PASS_COMPLETE_NARROW_CAPTURE_REPAIR_SOURCE_ONLY",source_checks:checks.length,complete_checks:checks,full_reversible_edits:edits,complete_input_pins:packet.sources,preserved_original_counterexample:packet.counterexample,complete_NON_NATIVE_scenarios:scenarios,author_10_scenario_suite_not_reexecuted:true,original_metadata2495_stage_unchanged:true,initial_original_candidate_not_reclassified_as_pass:true,actual_original_job_log_reads:0,actual_ZIP_payload_reads:0,actual_member_decodes:0,actual_GO_or_START_created:false,production_sources_modified_by_peer:false,refs_written:false};
}
