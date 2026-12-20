function createMain3908Fixed1071BoundedPublication(U,UTF8,tools,load,store,Original){
"use strict";
const prefix="N3908META:DURABLE:", journal="R1071:PUBLICATION_IO:", events=[];
function need(v,s){if(!v)throw Error("fixed1071 bounded publication: "+s);}
async function read(pin){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=16777216&&/^[0-9a-f]{64}$/.test(pin.sha256),"fixed whole bounded blob");
 const event={ordinal:events.length,operation:"complete_read",pin,status:"STARTED"};events.push(event);
 let result;try{result=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});}catch(error){event.status="FAILED";event.error=String(error);throw error;}
 try{
  const raw=result.structuredContent&&result.structuredContent.content;
  need(typeof raw==="string","entire original readback available");
  const identity=U.identity(raw);
  need(identity.bytes===pin.bytes&&identity.sha256===pin.sha256&&Original.gitBlobSha(raw)===pin.blob_sha,"entire raw SHA256 and Git blob SHA1");
  event.status="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES";return raw;
 }catch(error){
  event.status="FAILED_READBACK";event.error=String(error);
  event.complete_tool_response=result;
  throw error;
 }
}
async function publish(raw,label){
 need(typeof raw==="string"&&typeof label==="string"&&label.length>0&&label.length<=1024,"complete text and bounded role");
 const identity=U.identity(raw);
 need(identity.bytes<=16777216,"one complete bounded publication, never whole231MB");
 const expected=Original.gitBlobSha(raw),key=prefix+expected,previous=load(key);
 const event={ordinal:events.length,operation:"complete_publish",label,identity,expected_git_blob_sha:expected,status:"CAPTURED_BEFORE_PUBLICATION"};events.push(event);
 store(journal+expected,{label,identity,expected_git_blob_sha:expected,status:"CAPTURED_BEFORE_PUBLICATION",complete_raw_utf8:raw});
 if(previous&&previous.status==="COMPLETE_LOCATOR_ONLY"){
   const original=await read(previous.result);need(original===raw,"one immutable complete blob under repeated role");
   store(journal+expected,{label,identity,expected_git_blob_sha:expected,status:"COMPLETE_LOCATOR_ONLY",result:previous.result,complete_raw_utf8:null,reused_after_full_readback:true});
   event.status="PASS_REUSED_AFTER_ENTIRE_READBACK";event.result=previous.result;return previous.result;
 }
 if(previous&&previous.status!=="COMPLETE"){
   store(journal+expected,{label,identity,expected_git_blob_sha:expected,status:"PRIOR_UNKNOWN_READ_ONLY_PROBE_REQUIRED",complete_raw_utf8:raw,prior_status:previous.status});
   event.status="PRIOR_UNKNOWN_NO_MUTATION";throw Error("prior publication outcome unresolved; do not create or retry");
 }
 let pin;
 try { pin=await Original.publish(raw,label); }
 catch(error){
   const state=load(key);
   store(journal+expected,{label,identity,expected_git_blob_sha:expected,status:"UNKNOWN_OR_FAILED_READ_ONLY_PROBE_REQUIRED",complete_raw_utf8:raw,original_state:state,error:String(error)});
   event.status="UNKNOWN_OR_FAILED_STOP";event.error=String(error);throw error;
 }
 need(pin.bytes===identity.bytes&&pin.sha256===identity.sha256&&pin.blob_sha===expected&&pin.complete_remote_readback_verified===true,"complete publication and full remote byte readback");
 store(key,{label,identity,expected_git_blob_sha:expected,status:"COMPLETE_LOCATOR_ONLY",result:pin,complete_raw_utf8:null});
 store(journal+expected,{label,identity,expected_git_blob_sha:expected,status:"COMPLETE_LOCATOR_ONLY",result:pin,complete_raw_utf8:null});
 event.status="PASS_ENTIRE_REMOTE_READBACK";event.result=pin;return pin;
}
function snapshot(){return JSON.parse(JSON.stringify(events));}
return{publish,read,gitBlobSha:Original.gitBlobSha,snapshot};
}
