async function testTensorBoundedCaller48(source,D){
"use strict";
const{U,T,G,J,C,CF}=D,Call=new Function(source+";return executeTensor188BoundedSegmentRoot48;")(),full=raw=>({blob_sha:G(raw),...U.identity(raw)}),render=x=>JSON.stringify(x,null,2)+"\n";
const cases=[],assertions=[],need=(x,label)=>{if(!x)throw Error(label);assertions.push(label);};
const capture=CF(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
const fakePrepare=String.raw`async function prepareTensor188FiniteCoordinator(input,readWhole){
 const f=JSON.parse(await readWhole({fixture:true}));
 return{source:{actual_tools:0,actual_member_decodes:0,actual_payload_reads:0,ref_writes:0},
 template:()=>f.template,START:()=>f.start,open:(request,parentRaw,env)=>{
 let s={complete_member_ordinals:[]};
 return{run:async()=>{
 s={complete_member_ordinals:request.ordered_members.slice()};
 env.state.set("dev_head",f.fake_member_head);
 return{status:"PASS_EXPLICIT_FINITE_MEMBER_SEQUENCE_CHECKPOINTS_AND_DRIVER_CAPTURES_COMMITTED",complete_completed_members:request.ordered_members.slice(),complete_next_parent:{explicit_NON_NATIVE:true,next:request.ordered_members.at(-1)+1},complete_final_control_frontier:f.frontier};
 },status:()=>s,captureLastInvocation:()=>({complete_raw:f.invocation.raw,complete_identity:f.invocation.pin}),getLastInvocationCapture:()=>null};
 }};
}`;
const definitions=[
 {name:"four-members3-through6",members:[3,4,5,6],success:true},
 {name:"terminal187-only",members:[187],success:true},
 {name:"empty",members:[],success:false},
 {name:"five-members-exceed-finite-bound",members:[3,4,5,6,7],success:false},
 {name:"gap",members:[3,5],success:false},
 {name:"duplicate",members:[3,3],success:false},
 {name:"before-confirmed-range",members:[2],success:false},
 {name:"terminal-overflow",members:[187,188],success:false},
 {name:"foreign-scope",members:[3,4],success:false,badScope:true},
 {name:"mismatched-confirmed-parent",members:[3],success:false,badParent:true}
];
for(const def of definitions){
 const members=def.members,first=members[0],last=members.at(-1),scope="tensor3908-segment-"+String(first).padStart(3,"0")+"-"+String(last).padStart(3,"0")+"-v1";
 const request={schema:"heptatorch.public.tensor3908.finite-ordered-request.v1",coordinator_scope:def.badScope?"foreign-scope":scope,ordered_members:members,starting_parent:{checkpoint:{explicit_NON_NATIVE:true},member_index:{explicit_NON_NATIVE:true},post_ref_proof:{explicit_NON_NATIVE:true}},old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false};
 const goValue={schema:"explicit-NON_NATIVE-go",members},goRaw=render(goValue),startRaw=render({schema:"explicit-NON_NATIVE-start",members}),frontierRaw=render({schema:"explicit-NON_NATIVE-frontier",members}),invocationRaw=render({schema:"explicit-NON_NATIVE-invocation",members});
 const fixture={template:{status:"SOURCE_TEMPLATE_REQUIRES_ROOT_PUBLISHED_GO_AND_START",complete_starting_parent:{next_member:def.badParent?first+1:first},complete_GO:{raw:goRaw,pin:full(goRaw),value:goValue}},start:{raw:startRaw,pin:full(startRaw)},frontier:{raw:frontierRaw,pin:full(frontierRaw)},invocation:{raw:invocationRaw,pin:full(invocationRaw)},fake_member_head:"3".repeat(40)};
 const saved=[],pubs=[],sourceReads=[],progress=[],m=new Map([["dev_head","1".repeat(40)],["dev_tree","2".repeat(40)],["branch","hia/continuation-20261215"]]),retained=Object.create(null);
 const state={get:k=>m.get(k),set:(k,v)=>m.set(k,v)};
 let value,original,hasReturn=false,hasThrow=false;
 const fakeDeps={U,T,G,J,C,CF,tools:Object.freeze({}),state,retained,
 freeze:async(raw,path)=>{const item={raw,path,...full(raw)};saved.push(item);return{files:[{path,...full(raw)}]};},
 makeIO:()=>({audit:()=>({schema:"explicit-NON_NATIVE-IO",actual_tools:0})}),
 publish:async p=>{pubs.push(p);const commit=(10+pubs.length).toString(16).padStart(40,"0"),tree=(100+pubs.length).toString(16).padStart(40,"0");state.set("dev_head",commit);state.set("dev_tree",tree);return{commit,tree,parent:p.parent};},
 readSource:async p=>{sourceReads.push(p);return p.fixture?JSON.stringify(fixture):"{}";},
 prepareSource:fakePrepare,sourceInput:{source_publications:{single_member:"7842f6d47fdead0dc8f6e68013882df32895a703"}},orderedRequest:request,sourcePublication:"4".repeat(40),callerPin:full(source),progress:v=>progress.push(v)};
 try{value=await Call(fakeDeps);hasReturn=true;}catch(e){original=e;hasThrow=true;}
 need(hasReturn===def.success&&hasThrow!==def.success,def.name+": exact return/throw outcome");
 if(def.success){
  need(value.status==="PASS_COMPLETE_AUTHORIZED_BOUNDED_MEMBER_SEQUENCE_AND_FINAL_CAPTURES",def.name+": bounded success label");
  need(value.new_members_confirmed===members.length&&value.cumulative_members_confirmed===last+1,def.name+": exact finite and cumulative counts");
  need(JSON.stringify(value.complete_ordered_members)===JSON.stringify(members)&&value.authorized_first===first&&value.authorized_last===last,def.name+": entire authorized sequence retained");
  need(pubs.length===3&&pubs.every(p=>p.require_all_paths_new===true&&p.capture_namespace.includes(scope)),def.name+": three bounded outer publications and unique scope");
  need(saved.some(x=>x.path.endsWith("/complete-final-control-frontier.capture.json"))&&saved.some(x=>x.path.endsWith("/complete-coordinator-invocation.capture.json")),def.name+": complete final frontier and same-handle invocation saved");
  need(progress.some(p=>p.stage==="FINITE_GO_PUBLISHED"&&p.members===members.length&&p.first===first&&p.last===last),def.name+": progress does not claim remaining185");
  need(saved.every(x=>x.path.includes("/actual-segments-v1/"+scope+"/")),def.name+": all outputs in exact segment namespace");
 }else{
  need(pubs.length===0,def.name+": refused before any fake publication");
  need(retained.complete_original_Root_throw.present&&retained.complete_original_Root_throw.value===original,def.name+": exact original throw retained");
  need(sourceReads.length===(def.badParent?4:0),def.name+": scope and sequence rejected before source work");
 }
 const data={name:def.name,classification:"EXPLICIT_NON_NATIVE_CALLER_ROUTING_MODEL",request,return_present:hasReturn,throw_present:hasThrow,complete_return:value,complete_original_throw:original,complete_local:retained.complete_local,complete_secondary:retained.complete_local.secondary,complete_fake_source_reads:sourceReads,complete_fake_publications:pubs,complete_fake_saved_bodies:saved,complete_progress:progress,actual_original_core_calls:0,actual_member_calls:0,actual_GitHub_calls:0};
 capture.required(def.name,data);cases.push({name:def.name,expected_success:def.success,observed_success:hasReturn,fake_publications:pubs.length,actual_original_calls:0});
}
const report={schema:"heptatorch.Root.Tensor188.bounded-caller-controls.v1",status:"PASS_TEN_EXPLICIT_NON_NATIVE_BOUNDED_CALLER_CONTROLS",cases,assertions,assertion_count:assertions.length,actual_original_core_calls:0,actual_member_or_payload_or_ref_calls:0,native_executed:false,source_caller:full(source)};
capture.required("complete-control-report",report);
const complete=C.render(C.pack(capture.snapshot()));
return{report,complete_capture:complete,complete_capture_identity:full(complete),fake_prepare_source:fakePrepare};
}