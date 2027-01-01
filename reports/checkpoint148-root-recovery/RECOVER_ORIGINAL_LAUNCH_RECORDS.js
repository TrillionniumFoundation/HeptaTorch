function recoverOriginalLaunchRecords(raw) {
"use strict";
if(typeof JSON.rawJSON!=="function"||typeof JSON.isRawJSON!=="function")throw Error("lossless JSON numeric primitives required");
const parsed=JSON.parse(raw,(k,v,c)=>typeof v==="number"?JSON.rawJSON(c.source):v);
function ordered(v){if(JSON.isRawJSON(v)||v===null||typeof v!=="object")return v;if(Array.isArray(v))return v.map(ordered);const o={};for(const k of Object.keys(v).sort())o[k]=ordered(v[k]);return o;}
const enc=v=>JSON.stringify(ordered(v),null,2)+"\n";
if(enc(parsed)!==raw)throw Error("original complete JSON byte roundtrip");
const keys=["schema","status","execution_origin","aggregate_cgroup_admission","original_systemd_stage_admission","supervised65_gate_admission","machine64_gate_admission","runtime_qualified","full_pytorch_rewrite_complete","application_executed","original_H_or_GitHub_execution_claimed","error","actual_native_tool_process_count","resource_policy"];
const request={};for(const k of keys){if(!Object.hasOwn(parsed,k))throw Error("original request field missing "+k);request[k]=parsed[k];}
request.status="FAIL_LOCAL_DIAGNOSTIC";request.error=null;request.actual_native_tool_process_count=null;
const launch={...request};for(const k of["observed_local_limits","argv","environment","inputs"]){if(!Object.hasOwn(parsed,k))throw Error("original launch field missing "+k);launch[k]=parsed[k];}
return{request:enc(request),launch:enc(launch),original_roundtrip_equal:true,request_fields:keys.length,launch_fields:Object.keys(launch).length,numeric_tokens_copied_verbatim:true};
}
