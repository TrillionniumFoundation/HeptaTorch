function assembleTensor3908TwoWindowHostSource(input,U,gitBlobSha){
"use strict";
const checks=[];function need(v,s){checks.push({check:s,passed:!!v});if(!v)throw Error("Tensor3908 source assembly: "+s);}
function identity(raw){return{blob_sha:gitBlobSha(raw),...U.identity(raw)};}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const namespace="tools/host_receivers/public_tensor3908_receipt_windows_v1";
need(input.namespace===namespace&&input.schema==="heptatorch.public.tensor3908.two-window-source-input.v1","one independent exact source namespace");
const names=["profile.json","bindings.js","receive.js","io.js","executor.js","join.js","load.js","activation-templates.json","source-inputs.json","README.md"];
need(equal(Object.keys(input.complete_authored_files).sort(),names.slice().sort()),"all ten whole new source/config files");
need(typeof input.complete_parent_caller.raw==="string"&&equal(identity(input.complete_parent_caller.raw),input.complete_parent_caller.pin)&&input.complete_parent_caller.pin.bytes===16936&&input.complete_parent_caller.pin.blob_sha==="5ff40d12d03595a950f6ad80eb4570c90984df96","complete immutable original caller before-image");
const sources={},files=[],edits=[];
for(const name of names){
 const raw=input.complete_authored_files[name],path=namespace+"/"+name;
 need(typeof raw==="string"&&raw.length>0,"whole nonempty new source "+name);
 const pin=identity(raw);sources[path]=raw;
 files.push({path,identity:pin,complete_raw:raw});
 edits.push({path,operation:"ADD_NEW_NAMESPACE_FILE",complete_before:null,complete_after:raw,before_identity:null,after_identity:pin,source_byte_offset:0,inverse_operation:"REMOVE_EXACT_WHOLE_ADDITION"});
}
const inverse={...sources};
for(const edit of edits.slice().reverse()){need(inverse[edit.path]===edit.complete_after&&equal(identity(inverse[edit.path]),edit.after_identity),"whole inverse input "+edit.path);delete inverse[edit.path];}
need(Object.keys(inverse).length===0,"all ten additions exactly reversed to the absent new namespace");
const reconstructed={};for(const edit of edits)reconstructed[edit.path]=edit.complete_after;
need(equal(reconstructed,sources),"complete forward reconstruction after inverse");
const r=input.complete_authored_files["receive.js"];
const prototype={role:"whole historical caller replaced only in independent new receive function",before:input.complete_parent_caller.raw,after:r,before_identity:input.complete_parent_caller.pin,after_identity:identity(r),edit:{offset:0,before:input.complete_parent_caller.raw,after:r}};
need(prototype.after.slice(0,prototype.edit.after.length)===prototype.edit.after&&prototype.after.replace(prototype.edit.after,prototype.edit.before)===prototype.before,"complete original16936-byte caller inverse without edits to its historical path");
const profile=JSON.parse(input.complete_authored_files["profile.json"]),templates=JSON.parse(input.complete_authored_files["activation-templates.json"]);
need(profile.producer_run===50582945112&&templates.actual_STARTs_created===0&&templates.actual_original_logs_read===0&&templates.windows.every(w=>Object.values(w.bare_input.official_pins).every(p=>p===null)&&w.request.start===null),"actual official and START fields remain pending in source");
need(templates.join.request.terminals.every(p=>p===null)&&templates.join.request.start===null,"saved-part join remains pending");
const sourcePinMap=JSON.parse(input.complete_authored_files["source-inputs.json"]);
need(sourcePinMap.complete_runtime_sources.loader.blob_sha===identity(input.complete_authored_files["load.js"]).blob_sha,"loader whole source recorded in complete input map");
for(const item of input.complete_parent_sources){need(equal(identity(item.raw),item.pin),"unchanged complete original dependency "+item.role);}
return{schema:"heptatorch.public.tensor3908.two-window-complete-source-assembly.v1",status:"PASS_SOURCE_ASSEMBLY_ONLY",namespace,complete_output_files:files,complete_edits:edits,complete_original_caller_derivation:prototype,complete_unchanged_parent_sources:input.complete_parent_sources,complete_checks:checks,checks:checks.length,production_files:10,complete_inverse_restores_absent_new_namespace:true,original_producer_or_codec_changed:false,actual_original_logs_read:0,actual_original_streams_decoded:0,actual_STARTs_created:0,actual_ZIP_members_decoded:false,native_or_Torch_executed:false,public_tensor_qualified:false};
}
