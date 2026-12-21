async function reviewTensor188Member4ColdInvoke(E){
"use strict";
const{U,G,loaderSource,input,sourceInput,readCache}=E,checks=[],cases=[],guards=[];
function need(v,label){checks.push({ordinal:checks.length,label,passed:!!v});if(!v)throw Error("NON_NATIVE member4 cold interface: "+label);}
const begin=loaderSource.indexOf("async function invoke(authority){"),end=loaderSource.indexOf("return Object.freeze({source,invoke,invoked:",begin);
need(begin>=0&&end>begin,"exact actual invoke body span");
const body=loaderSource.slice(begin,end),sourcePin={blob_sha:G(loaderSource),...U.identity(loaderSource)};
need(body.includes('authorization==="ROOT_EXPLICIT_ONE_NEW_MEMBER4_CAPTURE_V2"')&&body.includes("invoked=true;"),"explicit Root authorization and single-use guard unchanged");
const fakeCaller="async function executeTensor188BoundedCaptureV2Root(D){return D;}";
function harness(){
 const own=JSON.parse(JSON.stringify(input)),saved={...sourceInput,source_publications:{single_member:null,coordinator:null}},cache=new Map(readCache.map(x=>[x.blob_sha,{raw:x.raw,pin:{blob_sha:x.blob_sha,...U.identity(x.raw)}}]));
 const check=(raw,p)=>{need(G(raw)===p.blob_sha&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256,"complete fake-cache source identity");return raw;},pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const guardNeed=(v,label)=>{guards.push({ordinal:guards.length,label,accepted:!!v});if(!v)throw Error("NON_NATIVE original cold guard: "+label);};
 const context={input:own,sourceInput:saved,cache,check,pin,same,U,G,need:guardNeed,T:{},J:null,C:{},makeIO:null,publish:null,prepareSource:"FIXTURE_ONLY_NOT_EXECUTED",captureSource:"FIXTURE_ONLY_NOT_EXECUTED",callerSource:fakeCaller,fixedScope:input.scope};
 const make=new Function("x",'"use strict";const{input,sourceInput,cache,check,pin,same,U,G,need,T,J,C,makeIO,publish,prepareSource,captureSource,callerSource,fixedScope}=x;let invoked=false;'+body+';return{invoke,invoked:()=>invoked};');
 return{handle:make(context),sourceInput:saved};
}
function authority(){const map=new Map([["branch",input.branch],["dev_head","1".repeat(40)],["dev_tree","2".repeat(40)]]);return{authorization:"ROOT_EXPLICIT_ONE_NEW_MEMBER4_CAPTURE_V2",source_publication:"3".repeat(40),expected_head:"1".repeat(40),expected_tree:"2".repeat(40),state:{get:k=>map.get(k),set:(k,v)=>map.set(k,v)},tools:{explicit_NON_NATIVE:true},retained:Object.create(null),map};}
async function rejected(label,change){const x=harness(),a=authority();change(a);let error=null;try{await x.handle.invoke(a);}catch(e){error=e;}need(error instanceof Error&&!x.handle.invoked(),label+" rejected before fake caller");cases.push({label,status:"PASS_EXPLICIT_NON_NATIVE_REJECTION",message:error.message});}
await rejected("missing explicit authority",a=>{a.authorization="other";});
await rejected("unpublished source",a=>{a.source_publication=null;});
await rejected("wrong branch",a=>{a.map.set("branch","main");});
await rejected("stale exact head",a=>{a.map.set("dev_head","4".repeat(40));});
await rejected("nonfresh retention",a=>{a.retained.previous=true;});
const x=harness(),a=authority(),D=await x.handle.invoke(a);
need(x.handle.invoked()&&D.orderedRequest.ordered_members.length===1&&D.orderedRequest.ordered_members[0]===4&&D.orderedRequest.coordinator_scope===input.scope,"one new member4 exact scope passed to fake caller");
need(D.sourceInput.source_publications.single_member===a.source_publication&&D.sourceInput.source_publications.coordinator===a.source_publication&&x.sourceInput.source_publications.single_member===null,"only runtime copy gains both real publication fields");
let again=null;try{await x.handle.invoke(a);}catch(e){again=e;}need(again instanceof Error,"same handle second invoke refused");
cases.push({label:"valid one-member SOURCE assembly with fake caller",status:"PASS_EXPLICIT_NON_NATIVE_NO_REAL_CALLER_EXECUTED"});
const raw="COMPLETE NON_NATIVE METADATA\n",path="reports/public_tensor_main3908_finite_member_coordinator_v1/actual-segments-v2/"+input.scope+"/control.json";let puts=[];
const io={publish:async(label,text,p)=>{puts.push({label,text,p});return{...p,complete_remote_readback_verified:true};}};
const saved=await D.freeze(raw,path,io);
need(puts.length===1&&puts[0].text===raw&&saved.files.length===1&&saved.files[0].path===path&&saved.files[0].blob_sha===G(raw),"small whole metadata exact original IO interface/readback shape");
let wrong=null;try{await D.freeze(raw,"reports/old-scope/control.json",io);}catch(e){wrong=e;}need(wrong instanceof Error&&puts.length===1,"foreign scope refused before fake IO");
let large=null;try{await D.freeze("x".repeat(675001),path,io);}catch(e){large=e;}need(large instanceof Error&&puts.length===1,"unchanged675000 physical bound refused before fake IO");
cases.push({label:"whole metadata adapter exact path/bound/readback",status:"PASS_EXPLICIT_NON_NATIVE_IN_MEMORY_IO"});
let unknownCalls=0,got={present:false,value:null};
try{await D.freeze(raw,path,{publish:async()=>{unknownCalls++;throw undefined;}});}catch(e){got={present:true,value:e};}
need(got.present&&got.value===undefined&&unknownCalls===1,"original undefined storage throw preserved without retry/read");
cases.push({label:"metadata fake UNKNOWN throw",status:"PASS_EXPLICIT_NON_NATIVE_ORIGINAL_THROW_RETAINED"});
return{schema:"heptatorch.tensor188.capture-v2.member4-cold-interface-review.v1",classification:"SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",complete_loader:sourcePin,exact_extracted_invoke_body:body,complete_cases:cases,case_count:cases.length,complete_checks:checks,check_count:checks.length,complete_original_guard_observations:guards,expected_refusals_are_recorded_as_accepted_false_in_guard_observations:true,fake_Root_caller_body:fakeCaller,actual_Root_caller_invocations:0,actual_member_payload_GO_START_refs:0,original_actual_failure_restarted:false};
}
