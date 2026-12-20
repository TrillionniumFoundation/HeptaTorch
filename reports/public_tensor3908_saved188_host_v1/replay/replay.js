function createTensor3908Saved188FinalSourceReplay(U,UTF8,gitBlobSha){
"use strict";
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=raw=>({blob_sha:gitBlobSha(raw),...U.identity(raw)});
return async function replayTensor3908Saved188FinalSource(packet,readRaw,capture){
 const checks=[],reads=[],need=(v,label)=>{if(!v)throw Error("saved188 final SOURCE replay: "+label);checks.push({label,pass:true});};
 need(packet&&packet.actual_payload_execution_allowed===false&&typeof readRaw==="function"&&typeof capture==="function","explicit SOURCE-only replay input and full capture callback");
 const firstRaw=await readRaw(packet.input,"complete fixed SOURCE input");
 need(typeof firstRaw==="string"&&eq(id(firstRaw),packet.input),"entire fixed SOURCE input identity");
 reads.push({role:"complete fixed SOURCE input",...packet.input});
 const input=JSON.parse(firstRaw);
 need(input.actual_payload_execution_allowed===false&&input.actual_codec_allowed===false&&input.initial_candidate_historical_only===true,"old draft remains historical and no actual byte/codec mode is available");
 need(eq(input.complete_source_order,Object.keys(input.complete_source_pins)),"full input dictionary insertion order is fixed");
 const names=[...input.complete_source_order,"repair/reviewer","repair/expected-review"],pins={...input.complete_source_pins,"repair/reviewer":input.complete_reviewer,"repair/expected-review":input.complete_expected_review},raws={};
 for(const name of names)raws[name]=null;
 const pending=names.map(name=>readRaw({...pins[name]},name)),settled=await Promise.allSettled(pending);
 for(let i=0;i<names.length;i++){
  const name=names[i],r=settled[i];
  need(r.status==="fulfilled"&&typeof r.value==="string","entire immutable text "+name);
  need(eq(id(r.value),pins[name]),"complete SHA and Git identity "+name);
  raws[name]=r.value;reads.push({role:name,...pins[name]});
 }
 const join=JSON.parse(raws["original/saved/join_result"]),blacklist=new Set(join.complete_parts.map(x=>x.canonical_base64.blob_sha));
 need(reads.every(x=>!blacklist.has(x.blob_sha)),"none of the original eight ZIP payload objects were read");
 const sourceCaptures=[],loaderReads=[],bySHA=new Map(names.map(name=>[pins[name].blob_sha,raws[name]]));
 const Load=new Function(raws["final/loader"]+";return loadTensor3908Saved188OriginalFiles;")();
 const observed=await Load({mode:"pending"},async pin=>{
  const raw=bySHA.get(pin.blob_sha);
  if(typeof raw!=="string"||!eq(id(raw),pin))throw Error("SOURCE loader requested a non-admitted immutable input");
  loaderReads.push({...pin});return raw;
 },{capture_source(value){const raw=JSON.stringify(value,null,2)+"\n";if(capture("complete-final-pending-source-capture-before-comparison",raw)!==undefined)throw Error("synchronous capture required");sourceCaptures.push(value);}});
 const loaderCapture={status:"PASS_SOURCE_ONLY_PENDING_LOADER",complete_result:observed,complete_reads:loaderReads,complete_source_capture_pins:sourceCaptures.map(c=>({complete_plan:U.identity(c.complete_plan_raw),complete_pending:U.identity(JSON.stringify(c.complete_pending,null,2)+"\n"),complete_read_roster:c.complete_read_roster})),actual_ZIP_payload_reads:0,actual_member_decodes:0};
 const loaderRaw=JSON.stringify(loaderCapture,null,2)+"\n";
 need(capture("complete-final-loader-result-before-comparison",loaderRaw)===undefined,"synchronous complete loader result capture");
 need(loaderRaw===raws["repair/loader-capture"],"whole corrected pending result identical to frozen capture");
 need(!Object.prototype.hasOwnProperty.call(Load,"get_last_execution_capture"),"pending does not install or execute an actual receiver");
 need(sourceCaptures.length===1&&sourceCaptures[0].complete_plan_raw===raws["source/complete-plan"]&&JSON.stringify(sourceCaptures[0].complete_pending,null,2)+"\n"===raws["source/complete-pending"],"whole plan and3575-check pending body byte identical");
 const captureManifest=JSON.parse(raws["repair/source-capture-manifest"]),sourceRaw=JSON.stringify(sourceCaptures[0],null,2)+"\n";
 need(eq(id(sourceRaw),captureManifest.whole),"complete generated source capture matches ordered storage whole identity");
 const previous=JSON.parse(raws["history/loader-capture"]),locations=[["complete_result","complete_read_roster",32],["complete_result","complete_read_roster",34],["complete_result","complete_host_source_pins","saved188_receive"],["complete_result","complete_host_source_pins","loader"],["complete_result","complete_pending","complete_host_source_pins","saved188_receive"],["complete_result","complete_pending","complete_host_source_pins","loader"],["complete_reads",32],["complete_source_capture_pins",0,"complete_read_roster",32],["complete_source_capture_pins",0,"complete_read_roster",34]],changes=[];
 for(const path of locations){
  let parent=previous;for(const key of path.slice(0,-1))parent=parent[key];const key=path[path.length-1],before=parent[key];
  const role=before.blob_sha==="72c4c42727d55fc469e4d2f0b0b54d08996b97b3"?"final/receive":before.blob_sha==="f5727795d6cf4dc4db3d003dafbda1e019856912"?"final/loader":null;
  need(role!==null,"one exact historical receiver or loader pin at "+JSON.stringify(path));const after={...before,...pins[role]};parent[key]=after;changes.push({path,complete_before:before,complete_after:after});
 }
 const projectedRaw=JSON.stringify(previous,null,2)+"\n";
 need(capture("complete-final-pending-nine-pin-projection-before-comparison",projectedRaw)===undefined,"complete old-to-new pending projection captured");
 need(projectedRaw===loaderRaw,"only nine complete identity objects changed in the full pending output");
 const Controls=new Function(raws["repair/controls"]+";return testTensor3908Saved188CaptureRepair;")();
 const control=await Controls(raws["final/receive"],U),controlCapture=JSON.stringify(control,null,2)+"\n";
 need(capture("complete-focused-non-native-control-return-with-original-stacks",controlCapture)===undefined,"full original control diagnostics captured without stack normalization");
 const controlRaw=JSON.stringify(control.result,null,2)+"\n";
 need(controlRaw===raws["repair/control-result"],"whole focused91 result identical, dynamic stacks remain separate");
 const Review=new Function(raws["repair/reviewer"]+";return reviewTensor3908Saved188CaptureRepairSource;")();
 const reviewed=Review(raws,U,gitBlobSha),reviewRaw=JSON.stringify(reviewed,null,2)+"\n";
 need(capture("complete-final-source-review-before-comparison",reviewRaw)===undefined,"complete source review captured");
 need(reviewRaw===raws["repair/expected-review"],"whole final98 source review identical");
 need(observed.complete_pending.source_check_count===3575&&control.result.check_count===91&&reviewed.check_count===98,"three exact source-only check populations");
 const result={schema:"heptatorch.public.tensor3908.saved188-final-source-replay-result.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY_AFTER_CAPTURE_REPAIR",complete_read_roster:reads,complete_checks:checks,check_count:checks.length,complete_loader_capture:loaderCapture,complete_nine_identity_edits:changes,complete_focused_control_result:control.result,complete_source_review:reviewed,complete_original_source_capture_identity:id(sourceRaw),original_counterexample_preserved:pins["repair/peer-counterexample"],original_candidate_roster:pins["history/original-candidate-roster"],historical_controls_not_reexecuted:true,actual_original_payload_reads:0,actual_codec_or_ZIP_calls:0,actual_GO_or_START_created:false,public_tensor_qualified:false,qualification:"SOURCE_ONLY_ACTUAL188_AND_NUMERICAL_GATES_PENDING"};
 if(capture("complete-final-replay-result-before-return",JSON.stringify(result,null,2)+"\n")!==undefined)throw Error("complete replay result capture required");
 return result;
};
}
