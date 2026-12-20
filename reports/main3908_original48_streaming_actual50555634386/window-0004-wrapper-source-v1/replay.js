async function replayFixed1071Window4WrapperReady(ready,readBlobRaw){
"use strict";
const U=new Function(ready.complete_identity_source)(),gitFunction=new Function("return ("+ready.complete_git_blob_identity_source+");")(),gitBlobSha=raw=>gitFunction(raw,U);
const checks=[],rows=[],cache=new Map(),need=(v,s)=>{if(!v)throw Error("W4 wrapper full source replay: "+s);checks.push(s);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),identity=(raw,p)=>typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&gitBlobSha(raw)===p.blob_sha;
need(ready.schema==="heptatorch.main3908.fixed1071.window4-wrapper-ready.v1"&&ready.actual_execution_authorized===false,"fixed W4 source Ready remains HOLD");
async function read(pin,label){
 if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);need(identity(raw,pin),"cached entire identity "+label);return raw;}
 const raw=await readBlobRaw(pin);need(identity(raw,pin),"fresh entire immutable source "+label);cache.set(pin.blob_sha,raw);rows.push({ordinal:rows.length,label,pin});return raw;
}
const raw={};
for(const name of ["input","generator","derivation","wrapper","future_bare","reviewer","controls","history","authorization_template","readme"])raw[name]=await read(ready.complete_sources[name],name);
const input=JSON.parse(raw.input),expected=JSON.parse(raw.derivation),preparation=JSON.parse(await read(ready.complete_preparation_ready,"published W4 preparation Ready"));
for(const [name,row]of Object.entries(input.complete_inputs)){
 const fresh=await read(row.pin,"complete original "+name);need(fresh===row.complete_raw,"complete embedded original equals fresh body "+name);
}
need(preparation.complete_future_input_without_START.blob_sha===input.complete_inputs.future_input.pin.blob_sha&&preparation.complete_prior_part853_index.blob_sha===input.complete_inputs.prior853_index.pin.blob_sha,"published W4 preparation future input and prior index");
need(preparation.expected_parts===14&&preparation.finishing_files===3&&same(preparation.deferred_current_parts,[862,863,864,865,866,867]),"published W4 finite populations");
const generated=new Function("return ("+raw.generator+");")()(input,U,gitBlobSha),generatedRaw=JSON.stringify(generated,null,2)+"\n";
need(generatedRaw===raw.derivation,"complete generator output exactly matches frozen derivation");
need(generated.complete_after===raw.wrapper&&generated.complete_future_bare_input_raw===raw.future_bare,"complete wrapper and future bare input outputs exact");
const controls=await new Function("return ("+raw.reviewer+");")()(input,generated,U,gitBlobSha);
need(JSON.stringify(controls,null,2)+"\n"===raw.controls,"all finite SOURCE control outputs exactly reproduced");
const history=JSON.parse(raw.history),edit=history.complete_edit;
need(history.complete_after===raw.generator&&history.complete_before.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"full recorded initial source-reader failure and before image");
const corrected=history.complete_before.slice(0,edit.offset)+edit.after+history.complete_before.slice(edit.offset+edit.before.length);
need(corrected===raw.generator&&corrected.slice(0,edit.offset)+edit.before+corrected.slice(edit.offset+edit.after.length)===history.complete_before,"single source-reader correction full forward and reverse");
const parameters=JSON.parse(raw.authorization_template),bundle=parameters.complete_actual_bundle_template;
need(parameters.status==="HOLD_SEPARATE_ROOT_GO_DURABLE_START_AND_FROZEN_ACTUAL_INPUT"&&parameters.W4_preparation_publication==="6f6bb7336162bb0780ab9c98ad28741ae61576ed"&&parameters.previous_window_complete_publication==="945ab586b2bca634e1797bc73a44e71f1b7cbd53","genuine completed preparations and separate Root GO boundary");
need(parameters.complete_root_authorization===null&&parameters.W4_wrapper_publication===null&&bundle.complete_START===null&&bundle.complete_actual_input===null&&bundle.complete_root_authorization===null,"no authorization, START or actual input fabricated");
need(same(bundle.complete_wrapper,ready.complete_sources.wrapper)&&same(bundle.complete_prior_part853_index,input.complete_inputs.prior853_index.pin)&&same(bundle.complete_loader,input.complete_inputs.loader.pin)&&same(bundle.complete_profile,input.complete_inputs.profile.pin),"exact future bundle source and prior pins");
need(same(parameters.complete_bare_input,ready.complete_sources.future_bare)&&same(parameters.complete_prepared_input_without_START,input.complete_inputs.future_input.pin),"exact future input identities in Root parameters");
need(same(parameters.required_finishing_file_ordinals,[814,815,816])&&same(parameters.next_window_required_prior_part_ordinals,[862,863,864,865,866,867])&&same(parameters.deferred_file_ordinals,[817]),"full finishing versus deferred cross-window contract");
need(controls.actual_START_created===false&&controls.actual_guard_store_used===false&&controls.real_tools_called===false&&controls.original_payload_read===false,"controls used only local synthetic callbacks and stores");
const result={schema:"heptatorch.main3908.fixed1071.window4-wrapper-complete-source-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_FINITE_CONTROLS_ACTUAL_HOLD",replay_check_count:checks.length,complete_checks:checks,complete_unique_read_roster:rows,complete_read_bytes:rows.reduce((n,r)=>n+r.pin.bytes,0),complete_derivation_identity:U.identity(generatedRaw),complete_control_identity:U.identity(raw.controls),source_generation_checks:generated.check_count,source_coordinate_edits:generated.complete_edits.length,finite_protocol_checks:controls.check_count,finite_protocol_cases:controls.complete_observations.length,all12_production_sources_unchanged:true,actual_ROOT_GO_generated:false,actual_START_created:false,actual_wrapper_called_with_original_loader:false,prior853_payload_read:false,original_payload_decoded:false,originalZIP_or_TAR_read:false,native_or_Torch_executed:false,refs_written:false,qualification:"HOLD"};
if(ready.complete_expected_replay&&!identity(JSON.stringify(result,null,2)+"\n",ready.complete_expected_replay))throw Error("full fresh source replay does not equal expected result");
return result;
}
