function deriveFixed1071Window3ActualWrapper(input,U,gitBlobSha){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("fixed1071 W3 wrapper source derivation: "+s);checks.push(s);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pinOf=raw=>({blob_sha:gitBlobSha(raw),...U.identity(raw)});
const identity=(raw,p)=>typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&gitBlobSha(raw)===p.blob_sha;
need(input.schema==="heptatorch.main3908.fixed1071.window3-wrapper-complete-input.v1","fixed complete source input schema");
for(const [name,row]of Object.entries(input.complete_inputs))need(identity(row.complete_raw,row.pin),"entire fixed source or prior metadata "+name);
const src=input.complete_inputs, before=src.parent_wrapper.complete_raw;
need(src.parent_wrapper.pin.blob_sha==="322a866564862ca0a89dd192e6952984f20e80f3","exact completed W2 parent wrapper");
need(src.prior704_index.pin.blob_sha==="f6505928d0f82aedc36d902785a7424a7fe3120a","exact actual W2 prior704 full index");
const prior=JSON.parse(src.prior704_index.complete_raw),host=JSON.parse(src.pending_input.complete_raw),plan=JSON.parse(src.execution_plan.complete_raw),profile=JSON.parse(src.profile.complete_raw);
need(prior.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&prior.original_run===50555634386,"original complete prior index schema and producer");
need(prior.complete_part.ordinal===704&&prior.complete_part.file_ordinal===688&&prior.complete_part.part_index===0&&prior.complete_part.window===2,"actual prior part704 belongs to earlier window2 and incoming file688");
need(prior.complete_part.start===0&&prior.complete_part.end_exclusive===675000&&prior.complete_part.raw_identity.bytes===675000&&prior.complete_part.raw_identity.sha256==="1bd233245085c88f7793cb391b04bbfd3a25e3cd1eb18508defa23015c3b1e9f","exact earlier original interval and raw hash");
need(prior.complete_part.complete_canonical_base64_blob.blob_sha==="8687907fd026afa3a0eadbd1f31bebfd8becfcaf"&&prior.complete_part.complete_canonical_base64_blob.bytes===900000&&prior.complete_part.complete_canonical_base64_blob.sha256==="c58b2f3e71c1ab9890f9702f17f45968f9128bd52cb7c515b54be009fd227c44"&&prior.complete_part.complete_canonical_base64_blob.complete_remote_readback_verified===true,"saved complete prior canonical base64 locator only, bytes not read here");
need(prior.complete_start.blob_sha==="6327822768fabb2eaad5825e0f08a1967ba4a4d3"&&prior.complete_start.bytes===1425&&prior.complete_start.sha256==="9c32496a7ea49b15ef7664458e3c549b159db4a9097b6b43f914ea6c2f2076c4","prior retains exact original W2 START");
need(prior.complete_data_plan.bytes===2092887&&prior.complete_data_plan.sha256==="4367e063a499f82c97cdcfccc3600b7fc2acf2ee01db49c9d145a36827bcaf3c"&&prior.all_original_byte_hashes_and_roundtrip_verified===true&&prior.native_or_application_qualified===false,"same immutable plan and original bytes-only receipt boundary");
need(host.window_input.window===3&&Object.keys(host.window_input.prior_part_receipt_pins).length===0&&!Object.hasOwn(host.window_input,"execution_start"),"unchanged pending W3 input before real prior insertion and before START");
need(src.pending_input.complete_raw===JSON.stringify(host,null,2)+"\n","complete canonical parent input representation retained");
need(host.complete_profile.blob_sha==="a636b0411235bbf580bd80773c77b1f3bfa35af4"&&same(host.complete_profile,host.window_input.complete_host_profile)&&same(host.complete_profile,src.profile.pin),"all original profile bindings are exact");
need(Object.keys(profile.complete_sources).length===12&&profile.complete_sources.bounded_publication.blob_sha==="2769415cc0cb6a529419900c54347b204ebb152d","all twelve production sources including approved bounded publisher unchanged");
need(profile.complete_sources.executor.blob_sha===src.executor.pin.blob_sha&&src.executor.pin.blob_sha==="692373aa4bd18d7c3156b38dd8482a4374181078","unchanged original executor");
need(plan.expected_original_part_ordinals.length===149&&plan.expected_original_part_ordinals.every((o,i)=>o===705+i),"planned 149 new parts705..853");
need(plan.expected_finished_original_file_ordinals.length===126&&plan.expected_finished_original_file_ordinals.every((o,i)=>o===688+i),"planned 126 completed whole files688..813");
need(same(plan.required_prior_part_ordinals,[704])&&plan.deferred_file===814&&same(plan.expected_next_window_prior_parts,[853]),"prior704 and deferred814/part853 boundaries exact");
need(src.executor.complete_raw.includes('const expectedInput=U.identity(JSON.stringify(bare(input))+"\\n");')&&src.executor.complete_raw.includes('prior_part_receipt_pins:input.prior_part_receipt_pins||{}'),'original START identity includes real prior index');
need(src.executor.complete_raw.includes('finishing=pw.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(p=>p.window))===n)')&&src.executor.complete_raw.includes('for(const ordinal of finishing){'),"original last-window whole completion rule is unchanged");
need(src.executor.complete_raw.includes('prior.set(ordinal,record.complete_part);')&&src.executor.complete_raw.includes('for(const [ordinal,row]of prior)parts.set(ordinal,row);'),"saved prior data joins new parts only during original whole-file finalization");
let current=before;const edits=[];
function edit(label,from,to,count=1){
 const hits=current.split(from).length-1;need(from.length>0&&hits===count,"exact forward occurrence count "+label);
 for(let i=0;i<count;i++){
  const offset=current.indexOf(from);need(offset>=0,"exact source position "+label+" "+i);
  edits.push({ordinal:edits.length,label,offset,before:from,after:to});
  current=current.slice(0,offset)+to+current.slice(offset+from.length);
 }
}
edit("next window boundary","window3_started:false","window4_started:false");
edit("entry name","runMain3908Fixed1071Window2ActualOnce","runMain3908Fixed1071Window3ActualOnce");
edit("single entry state","R1071:WINDOW2_OUTER_ONCE","R1071:WINDOW3_OUTER_ONCE");
edit("actual executor guards","FIXED1071_ACTUAL_WINDOW:2","FIXED1071_ACTUAL_WINDOW:3",2);
edit("no restart error","window2 already entered or stopped","window3 already entered or stopped");
edit("profile message","Root-approved exact loader and window2 profile","Root-approved exact loader and window3 profile");
edit("window input","input.window_input.window!==2","input.window_input.window!==3");
edit("prior metadata retained across failure","let result;","let result,prior704=null;");
edit("full exact prior704 before original loader",
 ' const source=await read(bundle.complete_loader);',
 ' const priorPin=bundle.complete_prior_part704_index;\n if(!priorPin||priorPin.blob_sha!=="f6505928d0f82aedc36d902785a7424a7fe3120a"||priorPin.bytes!==1869||priorPin.sha256!=="1374862962780dc793bd393ff6879de7880f2b043787fa84a0bd1637da080413"||JSON.stringify(input.window_input.prior_part_receipt_pins)!==JSON.stringify({"704":priorPin}))throw Error("complete real prior704 index bound before actual loader");\n const priorRaw=await read(priorPin);\n prior704={complete_index:priorPin,complete_raw:priorRaw,complete_identity:io.identity.identity(priorRaw)};\n const source=await read(bundle.complete_loader);');
edit("new part failure range","for(let i=508;i<=704;i++)","for(let i=705;i<=853;i++)");
edit("finished file failure range","for(let i=508;i<=687;i++)","for(let i=688;i<=813;i++)");
edit("failure schema","fixed1071.window2.outer-failure.v1","fixed1071.window3.outer-failure.v1");
edit("failure status","FAIL_OUTER_WINDOW2_RECEPTION_STOPPED","FAIL_OUTER_WINDOW3_RECEPTION_STOPPED");
edit("failure preserves complete prior index",
 "complete_saved_part_indexes:parts,complete_saved_whole_file_receipts:files,",
 "complete_prior_part704:prior704,complete_prior_part704_pin:bundle.complete_prior_part704_index,complete_saved_part_indexes:parts,complete_saved_whole_file_receipts:files,");
for(const key of ["WINDOW_RESULT_PENDING","WINDOW_FAILURE_PENDING","WINDOW_FAILURE_EXPORT_ERROR","WINDOW_IO_PENDING"])edit("window state "+key,"R1071:"+key+":2","R1071:"+key+":3");
edit("outer schema","fixed1071.window2.complete-actual-outer.v1","fixed1071.window3.complete-actual-outer.v1");
edit("outer retains complete prior",
 "complete_bundle:bundle,complete_loader_input_reads:reads,",
 "complete_bundle:bundle,complete_prior_part704:prior704,complete_loader_input_reads:reads,");
edit("prior windows boundary","original_windows0_and1_restarted:false","original_windows0_and1_and2_restarted:false");
edit("outer publication label",'io.publish(raw,"window2/complete-outer-result.json")','io.publish(raw,"window3/complete-outer-result.json")');
let reverse=current;
for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact coordinate inverse "+i);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
need(reverse===before,"complete parent wrapper restored by all coordinate inverses");
need(typeof new Function("return ("+current+");")()==="function","complete derived wrapper parses without invocation");
need(current.split("result=await entry(").length-1===1&&current.includes("{execute_actual_window_bytes:true}"),"one original actual loader call retained, not invoked in preparation");
need(current.includes('window4_started:false')&&!current.includes('FIXED1071_ACTUAL_WINDOW:2')&&!current.includes('R1071:WINDOW2_OUTER_ONCE'),"new actual window guards and next-window boundary exact");
const prepared=JSON.parse(src.pending_input.complete_raw);
prepared.window_input.prior_part_receipt_pins={"704":src.prior704_index.pin};
const preparedRaw=JSON.stringify(prepared,null,2)+"\n";
const restored=JSON.parse(preparedRaw);restored.window_input.prior_part_receipt_pins={};
need(JSON.stringify(restored,null,2)+"\n"===src.pending_input.complete_raw,"complete pending input recovered by sole prior-field inverse");
need(!Object.hasOwn(prepared.window_input,"execution_start"),"prepared actual input still contains no START");
const bare={window:prepared.window_input.window,complete_official_pins:prepared.window_input.complete_official_pins,prior_part_receipt_pins:prepared.window_input.prior_part_receipt_pins,complete_host_profile:prepared.window_input.complete_host_profile};
const bareRaw=JSON.stringify(bare)+"\n";
const oldBare={...bare,prior_part_receipt_pins:{}};
need(U.identity(bareRaw).sha256!==U.identity(JSON.stringify(oldBare)+"\n").sha256,"START input identity changes when real prior704 is bound");
return{
 schema:"heptatorch.main3908.fixed1071.window3-wrapper-complete-derivation.v1",
 status:"PASS_SOURCE_ONLY_COMPLETE_WRAPPER_AND_PRIOR_INPUT_ACTUAL_HOLD",
 checks:checks.length,complete_checks:checks,
 complete_before:before,complete_after:current,complete_edits:edits,complete_inverse:reverse,
 complete_before_identity:pinOf(before),complete_after_identity:pinOf(current),
 complete_pending_input_before:src.pending_input.complete_raw,complete_prepared_input_after:preparedRaw,
 complete_input_field_edit:{path:["window_input","prior_part_receipt_pins"],before:{},after:{"704":src.prior704_index.pin}},
 complete_prepared_input_identity:pinOf(preparedRaw),complete_input_inverse:JSON.stringify(restored,null,2)+"\n",
 complete_prior704_index_raw:src.prior704_index.complete_raw,complete_prior704_index:src.prior704_index.pin,
 complete_actual_bare_input_raw:bareRaw,complete_actual_bare_input_identity:U.identity(bareRaw),
 complete_original_execution_plan:plan,
 source_review_boundaries:{production12_sources_unchanged:true,prior704_raw_base64_read:false,old_windows_decoded_or_hashed:false,actual_START_created:false,actual_wrapper_invoked:false,originalZIP_or_TAR_read:false,native_or_Torch_executed:false,numerical_or_full_collection_qualified:false},
 inherited_preparation_status_label:"The unchanged preparation result status contains WINDOW2_HOLD; its exact raw source/output is preserved. Its separate window fields, explicit HOLD gate, ready schema and all W3 bindings above remain authoritative."
};
}
