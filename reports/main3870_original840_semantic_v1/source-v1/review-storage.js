async function reviewWide840CapturedStorageBoundary(inputRaw,inputPin,executorRaw){
"use strict";
const input=JSON.parse(inputRaw),U=new Function(input.complete_utilities.identity.raw)(),UTF8=new Function(input.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+input.complete_utilities.git_identity.raw+");")()(UTF8);
const execute=new Function(executorRaw+"\nreturn executeWide840StoredSemanticAdmission;")(),mem=new Map(),remote=new Map(),operations=[],checks=[];
function ok(v,m){if(!v)throw Error("synthetic persistence-only boundary: "+m);checks.push(m);}
function clone(x){return x===undefined?undefined:JSON.parse(JSON.stringify(x));}
const prefix=input.session_prefix,begin='{"scope":"SYNTHETIC_STORAGE_ONLY","x":"',raw=begin+"a".repeat(674999-U.identity(begin).bytes)+"😀中"+'"}\n',identity=U.identity(raw),blob=Git.gitBlob(U.utf8(raw));
ok(identity.bytes===675009,"one exact UTF8 split boundary fixture, no actual source file");
const report={ordinal:0,path:"checks/synthetic-storage-only.json",identity,expected_git_blob_sha:blob,storage:null};
mem.set(prefix+"STATE",{schema:"SYNTHETIC_CAPTURED_PERSISTENCE_STATE_ONLY",input:inputPin,authorization:input.required_authorization,output_namespace:input.output_namespace,stage:"SYNTHETIC_COMPLETE_RETURN",decoder_calls:1,complete_reports:[report],captured_total_bytes:identity.bytes,pending_raw_bytes:identity.bytes,maximum_pending_raw_bytes:identity.bytes,writes:{},IO:[],complete_storage_errors:[],progress_errors:[],output_blocked:false,complete_return:{status:"SYNTHETIC_STORAGE_FIXTURE_NO_SEMANTIC_QUALIFICATION"},START:{scope:"SYNTHETIC_NO_ACTUAL_START"}});
mem.set(prefix+"captured/0",raw);
let first=true,unknown=null;
const args={inputRaw,inputPin,loadState:k=>clone(mem.get(k)),saveState:(k,v)=>{mem.set(k,clone(v));},readBlobRaw:async sha=>{operations.push({operation:"MEMORY_READ",sha});if(!remote.has(sha)){const e=Error("synthetic pending object not yet observable");e.stack="SYNTHETIC_MEMORY_READ_NOT_OBSERVABLE";throw e;}return remote.get(sha);},createBlobRaw:async text=>{const sha=Git.gitBlob(U.utf8(text));operations.push({operation:"MEMORY_CREATE",sha,identity:U.identity(text)});if(first){first=false;unknown={sha,raw:text};const e=Error("synthetic create response lost before completion status known");e.stack="SYNTHETIC_MEMORY_CREATE_RESPONSE_UNKNOWN";throw e;}remote.set(sha,text);return {structuredContent:{sha}};}};
const firstResult=await execute(args,input.required_authorization,"persist-captured-only"),afterFirst=clone(mem.get(prefix+"STATE")),count1=operations.filter(x=>x.operation==="MEMORY_CREATE").length;
ok(firstResult.status==="SEMANTIC_RETURN_CAPTURED_OUTPUT_IO_PENDING"&&afterFirst.output_blocked===true&&count1===1,"unknown first write stops further creates");
ok(mem.get(prefix+"captured/0")===raw&&afterFirst.pending_raw_bytes===identity.bytes,"full captured report survives output failure");
const secondResult=await execute(args,input.required_authorization,"persist-captured-only"),afterSecond=clone(mem.get(prefix+"STATE"));
ok(secondResult.status==="SEMANTIC_RETURN_CAPTURED_OUTPUT_IO_PENDING"&&operations.filter(x=>x.operation==="MEMORY_CREATE").length===count1,"explicit unresolved recovery performs only expectedSHA readonly, never another create");
remote.set(unknown.sha,unknown.raw);
const finalResult=await execute(args,input.required_authorization,"persist-captured-only"),state=clone(mem.get(prefix+"STATE"));
ok(finalResult.status==="COMPLETE_ALL_SEMANTIC_OUTPUTS_DURABLE"&&state.complete_reports[0].storage,"completed pending object recovers without a decoder invocation");
ok(operations.filter(x=>x.operation==="MEMORY_CREATE"&&x.sha===unknown.sha).length===1,"same unknown content was never re-created");
const stored=state.complete_reports[0].storage;
ok(stored.parts.length===2&&stored.parts[0].bytes===674999&&stored.parts[1].bytes===10,"two complete UTF8 pieces preserve exact675k bound");
let restored="";for(const p of stored.parts){const piece=remote.get(p.blob_sha);ok(typeof piece==="string"&&U.identity(piece).bytes===p.bytes&&U.identity(piece).sha256===p.sha256,"complete synthetic part readback "+p.index);restored+=piece;}
ok(restored===raw&&UTF8.decode(U.utf8(restored))===raw,"whole original synthetic string restored byte-exact");
ok(mem.get(prefix+"captured/0")===null&&state.pending_raw_bytes===0,"confirmed durable result releases pending body");
ok(state.complete_return.status==="SYNTHETIC_STORAGE_FIXTURE_NO_SEMANTIC_QUALIFICATION","storage cannot create a semantic PASS");
const beforeReadonly=operations.filter(x=>x.operation==="MEMORY_CREATE").length,again=await execute(args,input.required_authorization,"persist-captured-only");
ok(again.status==="COMPLETE_ALL_SEMANTIC_OUTPUTS_DURABLE"&&operations.filter(x=>x.operation==="MEMORY_CREATE").length===beforeReadonly,"explicit already-complete terminal recovery is read-only and reuses captured terminal");
return{schema:"heptatorch.main3870.original840.synthetic-capture-persistence-review.v1",status:"PASS_MEMORY_ONLY_CAPTURE_UTF8_AND_UNKNOWN_IO_BOUNDARY",checks:checks.length,complete_checks:checks,complete_operations:operations,complete_first_result:firstResult,complete_unresolved_result:secondResult,complete_final_result:finalResult,fixture_identity:identity,complete_fixture_code:U.identity(raw),unknown_first_blob:unknown.sha,complete_storage:stored,complete_storage_errors:state.complete_storage_errors,real_Git_reads:0,real_Git_creates:0,actual_original_file_reads:0,actual_STARTs:0,actual_decoder_calls:0,mocked_prior_decoder_counter_not_execution:true,native_executed:false,Torch_executed:false};
}
