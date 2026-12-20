async function checkMain3908Fixed1071BoundedPersistence(input,U,UTF8){
"use strict";
const checks=[],results=[];function need(v,n){if(!v)throw Error("fixed1071 bounded persistence control: "+n);checks.push(n);}
const OriginalFactory=new Function(input.complete_original_publisher+";return createMain3908MetadataPublisher;")();
const BoundedFactory=new Function(input.complete_bounded_publication+";return createMain3908Fixed1071BoundedPublication;")();
const git=OriginalFactory(U,UTF8,{},()=>null,()=>{}).gitBlobSha;
function fixture(mode){
 const state=new Map(),data=new Map(),calls=[];
 const tools={mcp__codex_apps__github_create_blob:async(args)=>{
  calls.push({operation:"create",raw:args.content});if(mode==="create-unknown")throw Error("explicit controlled unknown create");
  const sha=git(args.content);data.set(sha,args.content);return{structuredContent:{sha}};
 },mcp__codex_apps__github_fetch_blob:async(args)=>{
  calls.push({operation:"read",sha:args.blob_sha});return{structuredContent:{content:mode==="wrong-readback"?"wrong bytes":data.get(args.blob_sha)}};
 }};
 const get=k=>state.get(k),put=(k,v)=>state.set(k,v),original=OriginalFactory(U,UTF8,tools,get,put),bounded=BoundedFactory(U,UTF8,tools,get,put,original);
 return{state,data,calls,bounded};
}
for(const raw of ["complete retained text\n",""]){
 const f=fixture("normal"),p=await f.bounded.publish(raw,"explicit-nonnative-control");
 need(p.blob_sha===git(raw)&&p.bytes===U.identity(raw).bytes&&p.sha256===U.identity(raw).sha256,"complete control byte and Git identities");
 need(f.calls.length===2&&f.calls[0].operation==="create"&&f.calls[1].operation==="read","whole remote read follows sole create");
 need(f.state.get("N3908META:DURABLE:"+p.blob_sha).complete_raw_utf8===null&&f.state.get("R1071:PUBLICATION_IO:"+p.blob_sha).complete_raw_utf8===null,"both complete raw caches released only after full readback");
 const again=await f.bounded.publish(raw,"same-immutable-control");
 need(again.blob_sha===p.blob_sha&&f.calls.length===3&&f.calls[2].operation==="read","repeat identical bytes are full-read only with no second create");
 need(f.bounded.snapshot().every(e=>!Object.hasOwn(e,"complete_raw_utf8")),"complete IO records keep locators rather than a cumulative raw array");
 results.push({control:raw===""?"complete-empty-original":"complete-nonempty-original",status:"PASS_EXPLICIT_NONNATIVE_STORAGE_CONTROL",calls:f.calls.map(c=>({operation:c.operation,sha:c.sha||git(c.raw)})),complete_IO:f.bounded.snapshot()});
}
{
 const f=fixture("normal"),raw="prior unknown source\n",sha=git(raw);
 f.state.set("N3908META:DURABLE:"+sha,{status:"UNKNOWN_CREATE",complete_raw_utf8:raw});
 let e=null;try{await f.bounded.publish(raw,"prior-unknown");}catch(x){e=String(x);}
 need(e&&e.includes("prior publication outcome unresolved")&&f.calls.length===0,"prior unknown publication never calls mutate or automatic read/create retry");
 need(f.state.get("R1071:PUBLICATION_IO:"+sha).complete_raw_utf8===raw,"complete unknown bytes remain captured");
 results.push({control:"prior-unknown-outcome",status:"PASS_EXPECTED_STOP",error:e});
}
for(const mode of ["create-unknown","wrong-readback"]){
 const f=fixture(mode),raw="retained on failure "+mode+"\n",sha=git(raw);
 let first=null;try{await f.bounded.publish(raw,mode);}catch(e){first=String(e);}
 need(first&&f.state.get("R1071:PUBLICATION_IO:"+sha).complete_raw_utf8===raw,"entire first failure bytes retained "+mode);
 need(f.state.get("N3908META:DURABLE:"+sha).status!=="COMPLETE_LOCATOR_ONLY","no success or premature release "+mode);
 const before=f.calls.length;let second=null;try{await f.bounded.publish(raw,"must-not-retry");}catch(e){second=String(e);}
 need(second&&f.calls.length===before,"unknown outcome stopped without blind second create "+mode);
 results.push({control:mode,status:"PASS_EXPECTED_STOP",first_error:first,second_error:second,original_IO:f.bounded.snapshot()});
}
return{schema:"heptatorch.main3908.fixed1071.bounded-persistence-controls.v1",status:"PASS_EXPLICIT_NONNATIVE_IO_CONTROLS_ONLY",checks:checks.length,complete_checks:checks,control_groups:results.length,complete_results:results,real_GitHub_mutations:0,original_binary_stream_decodes:0,original_log_reads:0,native_or_Torch_executed:false};
}
