async function invokeFixed1071RootOnce28(prepared,blobTools,C,U,G,state,scope,onProgress,CaptureFactory){
"use strict";
const ns="Fixed1071Collection28:"+scope.execution_id;
if(scope.execution_id==="fixed1071-preserved-collection-root-01"||typeof CaptureFactory!=="function")throw Error("New independent scope and pinned Root Error-aware capture required");
if(state.get(ns+":issued")!==undefined)throw Error("Prior collection attempt must be inspected; no automatic retry");
if(scope.authorization!=="ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1"||!/^([0-9a-f]{40})$/.test(scope.source_publication)||!/^([0-9a-f]{40})$/.test(scope.START_publication))throw Error("Exact published source and independent START required");
function rootDescriptor(object,key){if(object===null||(typeof object!=="object"&&typeof object!=="function"))return null;let current=object,depth=0;const seen=new Set();while(current!==null){if(seen.has(current))throw Error("Root descriptor prototype cycle");seen.add(current);const descriptor=Object.getOwnPropertyDescriptor(current,key);if(descriptor)return{descriptor,prototype_depth:depth};current=Object.getPrototypeOf(current);depth++;}return null;}
function rootFunctionSource(fn){return typeof fn==="function"?Function.prototype.toString.call(fn):null;}
function rootDescriptorSummary(object,key){const found=rootDescriptor(object,key);if(!found)return{found:false,kind:null,prototype_depth:null};const d=found.descriptor,data=Object.hasOwn(d,"value");return{found:true,kind:data?"data":"accessor",prototype_depth:found.prototype_depth,enumerable:d.enumerable,configurable:d.configurable,writable:data?d.writable:null,data_type:data?(d.value===null?"null":typeof d.value):null,get_source:rootFunctionSource(d.get),set_source:rootFunctionSource(d.set),accessor_read:false};}
function rootDataField(object,key){const found=rootDescriptor(object,key);return found&&Object.hasOwn(found.descriptor,"value")?found.descriptor.value:undefined;}
function rootDescriptorDescription(e){const r={value_type:e===null?"null":typeof e,complete_descriptor_summaries:{},intrinsic_stack_read_ordinal:null};for(const k of ["name","message","stack"]){const summary=rootDescriptorSummary(e,k);r.complete_descriptor_summaries[k]=summary;const value=summary.kind==="data"?rootDataField(e,k):undefined;r[k]=typeof value==="string"?value:null;}return r;}
const events=[],secondary=[];
const local={schema:"heptatorch.Root.fixed1071.invocation-local-capture.v2",scope,complete_original_metadata_tool_events:events,complete_secondary_observations:secondary,complete_primary_return:{present:false,value:undefined},complete_primary_throw:{present:false,value:undefined},complete_wrapper_return_raw:undefined,complete_wrapper_snapshot:undefined,complete_wrapper_original_throw:undefined,complete_original_packet:undefined,complete_portable_snapshot_before_rendering:undefined,complete_renderer_throw:{present:false,value:undefined},capture_instance:null};
invokeFixed1071RootOnce28.getLastInvocationCapture=()=>local;
state.set(ns+":issued",{scope,one_actual_call:true,automatic_retry:false});
async function readWholeMetadata(pin,role){
 if(!pin||!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||pin.bytes>16777216||!/^[0-9a-f]{64}$/.test(pin.sha256)||typeof role!=="string"||events.length>=4096||pin.blob_sha==="c9524ed3a622ea546ef6f0f1388fa8bdac17e171")throw Error("Bounded declared saved metadata only");
 const request={repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha};
 const event={ordinal:events.length,role,pin,complete_request:request,returned:false,thrown:false};events.push(event);
 let response;try{response=await blobTools.mcp__codex_apps__github_fetch_blob(request);event.returned=true;event.complete_original_return=response;}catch(e){event.thrown=true;event.complete_original_throw=e;throw e;}
 if(events.length%200===0&&typeof onProgress==="function")try{onProgress({phase:"READ_ONLY_COLLECTION_METADATA",metadata_tool_calls:events.length,role,native_or_Torch_executed:false});}catch(e){secondary.push({stage:"progress-notification",original_throw:e});}
 if(response?.isError||typeof response?.structuredContent?.content!=="string")throw Error("Complete immutable saved metadata body unavailable: "+role);
 return response.structuredContent.content;
}
let returned,thrown,returnedPresent=false,throwPresent=false;
try{returned=await prepared.runActual(scope.authorization,readWholeMetadata);returnedPresent=true;}catch(e){thrown=e;throwPresent=true;}
local.complete_primary_return={present:returnedPresent,value:returned};local.complete_primary_throw={present:throwPresent,value:thrown};
const originalReturnRaw=prepared.getCompleteReturnRaw();local.complete_wrapper_return_raw=originalReturnRaw;
state.set(ns+":OriginalReturnRaw",originalReturnRaw);
const primary={returned_present:returnedPresent,thrown_present:throwPresent,original_throw_type:throwPresent?(thrown===null?"null":typeof thrown):null,status:rootDataField(returned,"status")??null,original_Error_fields:null};
if(throwPresent&&thrown instanceof Error)primary.original_Error_fields=rootDescriptorDescription(thrown);
state.set(ns+":PrimaryStatusBeforeEncoding",primary);
const snapshot=prepared.snapshot(),originalThrow=prepared.getOriginalThrow();local.complete_wrapper_snapshot=snapshot;local.complete_wrapper_original_throw=originalThrow;
const full={schema:"heptatorch.Root.fixed1071.original-collection-capture.v1",scope,complete_prepared_source_receipt:prepared.source_receipt,complete_original_return:{present:returnedPresent,value:returned},complete_original_throw:{present:throwPresent,value:thrown},complete_wrapper_return_raw:originalReturnRaw,complete_wrapper_snapshot:snapshot,complete_wrapper_original_throw:originalThrow,complete_original_metadata_tool_events:events,complete_secondary_observations:secondary,old_W0_FAIL_W10_UNKNOWN_W13_FAIL_preserved:true,actual_original_window_or_log_calls:0,actual_payload_reads:0,actual_archive_or_stream_decodes:0,actual_Git_CREATES_inside_join:0,native_or_Torch_executed:false};
local.complete_original_packet=full;
const portable=CaptureFactory(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});local.capture_instance=portable;
const portableRecord=portable.record("Root.complete_original_collection_outcome",full);
const portableSnapshot=portable.snapshot();local.complete_portable_snapshot_before_rendering=portableSnapshot;
state.set(ns+":CompletePortableSnapshotBeforeRendering",portableSnapshot);
if(portableRecord.capture_failed||portableSnapshot.original_fallback_ordinals.length!==0){state.set(ns+":EncodingStatus",{status:"UNSUPPORTED_ORIGINAL_VALUE_CAPTURE_STOPPED",primary_status_saved:true,exact_return_raw_saved:typeof originalReturnRaw==="string",portable_snapshot_saved:true,fallback_ordinals:portableSnapshot.original_fallback_ordinals});throw Error("Unsupported original value; do not claim a complete portable capture");}
let captureRaw;try{captureRaw=C.render(C.pack(portableSnapshot));}catch(e){local.complete_renderer_throw={present:true,value:e};throw e;}
const capturePin={blob_sha:G(captureRaw),...U.identity(captureRaw)},parts=[];
for(let at=0;at<captureRaw.length;){let end=Math.min(at+600000,captureRaw.length);if(end<captureRaw.length&&captureRaw.charCodeAt(end-1)>=0xd800&&captureRaw.charCodeAt(end-1)<=0xdbff)end--;const raw=captureRaw.slice(at,end),pin={blob_sha:G(raw),...U.identity(raw)},ordinal=parts.length;state.set(ns+":capture-part:"+ordinal,raw);parts.push({ordinal,start_utf16:at,end_utf16:end,...pin});at=end;}
state.set(ns+":CaptureManifest",{complete_logical_capture:capturePin,complete_local_parts:parts,logical_aggregate_blob_created:false,encoding:"pinned Root Error-aware capture snapshot derived from unchanged Tensor source inside unchanged dptr envelope",primary_status_saved_before_encoding:true,portable_snapshot_saved_before_rendering:true});
if(typeof originalReturnRaw==="string")state.set(ns+":OriginalReturnRaw",originalReturnRaw);
const summary={status:returned?.status??snapshot?.terminal?.status??"NO_TERMINAL",returned_present:returnedPresent,thrown_present:throwPresent,complete_capture:capturePin,capture_parts:parts.length,complete_return:typeof originalReturnRaw==="string"?{blob_sha:G(originalReturnRaw),...U.identity(originalReturnRaw)}:null,metadata_tool_calls:events.length,tool_throws:events.filter(e=>e.thrown).length,tool_error_returns:events.filter(e=>e.returned&&e.complete_original_return?.isError).length,secondary_observations:secondary.length,part_index_checks:returned?.complete_part_index_checks??snapshot?.terminal?.completed_part_index_checks??null,whole_file_checks:returned?.complete_whole_file_checks??snapshot?.terminal?.completed_whole_file_checks??null,checks:returned?.checks??null,actual_Join_calls:returned?.actual_original_Join_calls??snapshot?.terminal?.original_Join_calls??null,source_publication:scope.source_publication,START_publication:scope.START_publication,numerical_qualification:false,native_or_Torch_executed:false,full_application_qualified:false,automatic_retry:false,complete_Error_aware_portable_capture:true,primary_status_saved_before_encoding:true,portable_snapshot_saved_before_rendering:true,prior_root01_outcome:"UNKNOWN"};
state.set(ns+":Summary",summary);return summary;
}
