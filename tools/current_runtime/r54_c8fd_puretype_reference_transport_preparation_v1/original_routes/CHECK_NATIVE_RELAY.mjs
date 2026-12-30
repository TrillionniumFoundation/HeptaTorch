import fs from "node:fs";
import crypto from "node:crypto";
import path from "node:path";
import {fileURLToPath} from "node:url";

const HERE=path.dirname(fileURLToPath(import.meta.url));
const source=fs.readFileSync(path.join(HERE,"TRANSPORT_REFERENCE.unbound.js"),"utf8");
const original=fs.readFileSync(path.join(HERE,"ORIGINAL_TRANSPORT.lossless.v2.js"),"utf8");
const inverse=JSON.parse(fs.readFileSync(path.join(HERE,"TRANSPORT_WHOLE_INVERSE.json"),"utf8"));
const hash=b=>crypto.createHash("sha256").update(b).digest("hex");
const pin=b=>({bytes:Buffer.byteLength(b),sha256:hash(b)});
const need=(ok,msg)=>{if(!ok)throw Error(msg);};
let replay=original;
for(const e of inverse.edits){
 need(JSON.stringify(pin(replay))===JSON.stringify(e.whole_before),"each whole inverse before");
 const a=Buffer.from(replay),old=Buffer.from(e.before),next=Buffer.from(e.after);
 need(a.subarray(e.offset,e.offset+old.length).equals(old),"complete original inverse span");
 replay=Buffer.concat([a.subarray(0,e.offset),next,a.subarray(e.offset+old.length)]).toString("utf8");
 need(JSON.stringify(pin(replay))===JSON.stringify(e.whole_after),"each whole inverse after");
}
need(replay===source,"all seven forward exact source edits");
for(const e of [...inverse.edits].reverse()){
 const a=Buffer.from(replay),old=Buffer.from(e.before),next=Buffer.from(e.after);
 need(a.subarray(e.offset,e.offset+next.length).equals(next),"complete after inverse span");
 replay=Buffer.concat([a.subarray(0,e.offset),old,a.subarray(e.offset+next.length)]).toString("utf8");
 need(JSON.stringify(pin(replay))===JSON.stringify(e.whole_before),"each reverse whole pin");
}
need(replay===original,"full original controller restored");
const declared=source.match(/^const PLAN=(.*);$/m);
need(declared,"fixed plan declaration");
const originalPlan=JSON.parse(declared[1]);
const AsyncFunction=Object.getPrototypeOf(async function(){}).constructor;
new AsyncFunction("tools","load","store","notify","text",source);
const data=Buffer.alloc(131123);for(let i=0;i<data.length;i++)data[i]=(i*37+(i>>>8))&255;
const RESULT=[];

function fixture(kind="positive",memory=new Map()){
 const plan=structuredClone(originalPlan);
 plan.ready=true;plan.destination_parent_prepared_by_root=true;
 plan.source.bytes=plan.destination.bytes=data.length;
 plan.source.sha256=plan.destination.sha256=hash(data);
 const installed={schema:"r54.c8fd.puretype.complete-control-materialization.v1",status:"PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY",root:plan.installation_root,installed_fixed_files:128,paired_copies:2,python_AST_and_compile:Array.from({length:63},(_,i)=>i),files:Object.fromEntries(Array.from({length:133},(_,i)=>[String(i),{}])),all_launches_unbound:true,every_input_reread:true,native_executed:false,full_contract_qualified:false,registry_changed:false};
 if(kind==="bad-installation-status")installed.status="FAIL";
 const install=Buffer.from(JSON.stringify(installed).replace(/}$/,',"lossless_fixture_uint64":18446744073709551615}'));
 plan.installation_report={path:plan.installation_root+"/MATERIALIZATION_REPORT.json",...pin(install)};
 if(kind==="unbound")plan.ready=false;
 if(kind==="parent-not-ready")plan.destination_parent_prepared_by_root=false;
 if(kind==="missing-installation")plan.installation_report=null;
 if(kind==="bad-installation-pin")plan.installation_report.sha256="0".repeat(64);
 const program=source.replace(declared[0],"const PLAN="+JSON.stringify(plan)+";");
 need(program.replace(/^const PLAN=.*;$/m,declared[0])===source,"fixture only replaces declared data plan");
 const state={calls:[],uploads:new Map(),published:kind==="existing-target"?Buffer.from("foreign-existing-target"):null,active:0,maxActive:0,installationInfoCalls:0,commitCount:0,reports:[],failedUploadOnce:false};
 function response(value,isError=false){return {content:[{type:"text",text:JSON.stringify(value).replace(/}$/,',"raw_uint64_receipt":18446744073709551615}')}],isError};}
 async function call(name,args){
  state.active++;state.maxActive=Math.max(state.maxActive,state.active);state.calls.push({name,args:structuredClone(args)});
  await new Promise(resolve=>setImmediate(resolve));
  try{
   if(name==="file_info"){
    if(args.path===plan.installation_report?.path){
     state.installationInfoCalls++;
     return response({path:args.path,size:install.length,sha256:hash(install),version:kind==="installation-changed"&&state.installationInfoCalls>1?"installation-changed":"installation-fixed",mode:384});
    }
    if(args.path===plan.source.path)return response({path:args.path,size:data.length,sha256:hash(data),version:kind==="source-version"?"wrong-version":plan.source.version,mode:420},kind==="MCP-error");
    need(args.path===plan.destination.path,"exact destination info path");
    if(state.published===null)return response({error:"destination missing"},true);
    return response({path:args.path,size:state.published.length,sha256:kind==="destination-info-hash"?"0".repeat(64):hash(state.published),version:"destination-fixed",mode:384});
   }
   if(name==="binary_read"){
    let raw,version;
    if(args.path===plan.installation_report?.path){raw=install;version="installation-fixed";}
    else if(args.path===plan.source.path){raw=data;version=plan.source.version;}
    else{need(args.path===plan.destination.path&&state.published!==null,"exact existing destination read");raw=state.published;version="destination-fixed";}
    need(args.expected_version===version,"tool fixture enforces fixed version");
    const block=Buffer.from(raw.subarray(args.offset,Math.min(args.offset+args.limit,raw.length)));
    if(kind==="destination-bytes"&&args.path===plan.destination.path&&args.offset===0)block[0]^=1;
    if(kind==="source-whole-bytes"&&args.path===plan.source.path&&args.offset===0)block[0]^=1;
    const value={path:args.path,size:raw.length,version,offset:args.offset,next_offset:args.offset+block.length,data_base64:block.toString("base64"),chunk_sha256:hash(block),eof:args.offset+block.length===raw.length};
    if(args.path===plan.source.path&&args.offset===0){
     if(kind==="source-chunk-hash")value.chunk_sha256="0".repeat(64);
     if(kind==="source-interval")value.next_offset++;
     if(kind==="source-eof")value.eof=true;
     if(kind==="source-chunk-version")value.version="another-version";
    }
    return response(value);
   }
   need(name==="binary_upload","only supported binary upload used");
   need(args.host===plan.destination.host&&args.path===plan.destination.path&&args.expected_version==="absent"&&args.upload_id===plan.upload_id&&args.size===data.length&&args.sha256===hash(data),"exact create-only fixed upload arguments");
   if(args.action==="chunk"){
    if(kind==="resume-once"&&args.offset===65536&&!state.failedUploadOnce){state.failedUploadOnce=true;return response({error:"fixture transport interruption"},true);}
    const chunk=Buffer.from(args.data_base64,"base64");
    need(chunk.equals(data.subarray(args.offset,args.offset+chunk.length)),"all raw upload bytes equal original source");
    if(state.uploads.has(args.offset))need(state.uploads.get(args.offset).equals(chunk),"immutable upload replay");
    state.uploads.set(args.offset,chunk);
    return response({staged:true,offset:args.offset,bytes:chunk.length});
   }
   need(args.action==="commit","no abort, overwrite, directory mutation, or other action");
   if(kind==="existing-target")return response({error:"create-only destination exists"},true);
   const joined=Buffer.concat([...state.uploads.entries()].sort((a,b)=>a[0]-b[0]).map(x=>x[1]));
   need(joined.equals(data),"complete staged byte relation before commit");
   state.published=joined;state.commitCount++;
   return response({committed:true,reused:false,size:joined.length,sha256:hash(joined),version:"destination-fixed"});
  }finally{state.active--;}
 }
 const tools={mcp__codex_apps__h_file_info:a=>call("file_info",a),mcp__codex_apps__h_binary_read:a=>call("binary_read",a),mcp__codex_apps__h_binary_upload:a=>call("binary_upload",a)};
 const run=()=>new AsyncFunction("tools","load","store","notify","text",program)(tools,k=>memory.get(k),(k,v)=>memory.set(k,structuredClone(v)),()=>{},x=>state.reports.push(x));
 return {plan,state,run,memory};
}

const pos=fixture();await pos.run();
need(pos.state.reports.length===1&&pos.state.reports[0].all_source_and_destination_bytes_equal===true&&pos.state.published.equals(data)&&pos.state.maxActive<=2,"complete native relay fixture positive");
need(pos.state.reports[0].full_contract_qualified===false&&pos.state.reports[0].processes_started===0,"transport-only exact scope");
need([...pos.memory.values()].some(v=>v?.result?.content?.[0]?.text.includes("18446744073709551615")),"raw unsafe integer receipt preserved");
RESULT.push({name:"complete source + create-only commit + full destination + final installation",passed:true,fixture_bytes:data.length,chunks:3,commit_count:pos.state.commitCount,max_parallel_calls:pos.state.maxActive,raw_u64_receipt_preserved:true});

for(const kind of ["unbound","parent-not-ready","missing-installation","bad-installation-pin","bad-installation-status","installation-changed","source-version","MCP-error","source-chunk-hash","source-interval","source-eof","source-chunk-version","source-whole-bytes","existing-target","destination-bytes","destination-info-hash"]){
 const f=fixture(kind);let error;
 try{await f.run();}catch(e){error=String(e.message);}
 need(error,"native relay negative must reject: "+kind);
 need(f.state.reports.length===0&&f.state.maxActive<=2,"no PASS on rejected relay");
 if(["unbound","parent-not-ready","missing-installation"].includes(kind))need(f.state.calls.length===0,"unbound before any H call");
 if(!["destination-bytes","destination-info-hash"].includes(kind))need(f.state.commitCount===0,"reject before publication");
 if(kind==="existing-target")need(f.state.published.toString()==="foreign-existing-target","existing target preserved");
 RESULT.push({name:kind,rejected:true,error,H_fixture_calls:f.state.calls.length,commit_count:f.state.commitCount});
}
const resumed=fixture("resume-once");let interrupted=false;
try{await resumed.run();}catch(e){interrupted=true;}
need(interrupted&&resumed.state.commitCount===0,"original interruption retained without commit");
await resumed.run();
need(resumed.state.commitCount===1&&resumed.state.published.equals(data)&&resumed.state.reports.length===1,"exact immutable retry resumes same upload");
RESULT.push({name:"immutable same-key retry after transport interruption",passed:true,commit_count:1,complete_bytes_equal:true});

const result={schema:"r54.c8fd.puretype.native-relay-local-controls.v1",status:"PASS_LOCAL_NATIVE_RELAY_CONTROLS_ONLY",source:pin(source),original_controller:pin(original),whole_inverse_steps:inverse.edits.length,whole_forward_reverse_equal:true,positive:RESULT.filter(x=>x.passed).length,negative:RESULT.filter(x=>x.rejected).length,results:RESULT,actual_H_calls:0,actual_H_processes:0,actual_source_ZIP_downloaded:false,actual_destination_created:false,oracle_or_native_executed:false,full_contract_qualified:false};
fs.writeFileSync(path.join(HERE,"NATIVE_RELAY_LOCAL_CHECKS.json"),JSON.stringify(result,null,2)+"\n");
console.log(JSON.stringify({status:result.status,positive:result.positive,negative:result.negative,whole_inverse_steps:result.whole_inverse_steps}));
