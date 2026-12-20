function composeMain3908GlobalSegmentEngine(original,U){
"use strict";
function need(v,m){if(!v)throw Error("global segment composition: "+m);}
need(U.identity(original).bytes===37742&&U.identity(original).sha256==="fea2965046a960fa287211e977a737ff2cf9934a27336120e564eb0000421418","whole immutable original global reviewer");
const edits=[];
function unique(s,a,b){need(a&&s.split(a).length===2,"one complete original edit anchor");const at=s.indexOf(a);edits.push({at,before:a,after:b});return s.slice(0,at)+b+s.slice(at+a.length);}
function part(a,b){const start=original.indexOf(a),end=original.indexOf(b,start+a.length);need(start>=0&&end>start,"complete original segment");return original.slice(start,end);}
let head=original.slice(0,original.indexOf("\nlet master=null,outer=null,image=null"));
head=unique(head,"async function reviewMain3908CompleteOriginal1071(E,io,opened,authorization){","async function advanceMain3908GlobalRecoveryStage(E,io,opened,authorization,S){");
head=unique(head,'const priorCases=new Map(plan.complete_prior_finite32.complete_case_results.map(r=>[r.ordinal,r])),inherited=new Set(plan.complete_prior_finite32.complete_reused_case_original_file_ordinals),seen=new Set(inherited),readReceipts=[],reports=[],caseResults=[],profiles=[],referenceReviews={},profileResults={},phaseRecords={},original16Sides={},original16Phases={};','const priorCases=new Map(plan.complete_prior_finite32.complete_case_results.map(r=>[r.ordinal,r])),inherited=new Set(plan.complete_prior_finite32.complete_reused_case_original_file_ordinals),seen=new Set([...inherited,...S.readReceipts.map(r=>r.ordinal)]),readReceipts=S.readReceipts,reports=S.reports,caseResults=S.caseResults,profiles=S.profiles,referenceReviews=S.referenceReviews,profileResults=S.profileResults,phaseRecords=S.phaseRecords,original16Sides=S.original16Sides,original16Phases=S.original16Phases;');
head=unique(head,'let readAt=0;','let readAt=S.readAt;');
head=unique(head,'let state={stage:"GLOBAL_REPORT_SOURCE_ADMISSION",original_files_read:0,original_bytes_read:0,prior_original_case_members_reused:inherited.size,new_case_reviews:0,prior_case_results_reused:0,published_reports:0,published_report_bytes:0,current_case:null},pendingReport=null;','let state=S.state,pendingReport=null;');
const oldSeq=part("function sequence(){","\nconst snapshotKeys=");
const newSeq='function sequence(seed=[]){const rows=seed.slice();let closed=false;return{add(v){need(!closed,"open portable original sequence");rows.push(P.canonical(v)+"\\n");},rows(){return rows.slice();},finish(){need(!closed,"single portable original sequence finish");closed=true;const h=SHA.create();for(const raw of rows)h.update(U.utf8(raw));return{count:rows.length,ordered_canonical_value_stream:h.finish(),scope:"Every complete original row in original order; lossless typed value comparison uses a separate integer-token check."};}};}';
head=unique(head,oldSeq,newSeq);
head=unique(head,'async function caseGroup(side,profile,native,reference,image){','async function caseGroupOne(side,profile,native,reference,image){');
head=unique(head,'const snapshots=sequence(),replays=sequence(),independent={','const snapshots=sequence(S.group?.snapshot_rows||[]),replays=sequence(S.group?.replay_rows||[]),independent=S.group?.independent||{');
head=unique(head,'for(let index=0;index<16;index++){\n  const c=','const index=S.group?.next_index||0;need(index>=0&&index<16,"one next original case in group");{\n  const c=');
head=unique(head,'independent.original_snapshot_checks=snapshots.finish();independent.original_complete_replays=replays.finish();state.current_case=null;return independent;','S.group={next_index:index+1,independent,snapshot_rows:snapshots.rows(),replay_rows:replays.rows()};\n if(index!==15)return null;\n independent.original_snapshot_checks=snapshots.finish();independent.original_complete_replays=replays.finish();state.current_case=null;return independent;');
const bridge=part(' const masterDoc=await json(K.A+"/report.json")',' const source=await json(K.A+"/source-admission/report.json")').replace('await json(K.A+"/report.json")','await bridgeJSON(K.A+"/report.json")').replace('await json(K.A+"/outer-context.json")','await bridgeJSON(K.A+"/outer-context.json")');
const stepReference=part('  const spec=K.C.profiles[profile],mathPath=','  for(const side of ["a","b"]){');
const stepNative=part('   const key=side+"/"+profile,prefix=','   const independent=await caseGroup(side,profile,native,reference,image);');
const stepFinish=part('   const qualified=await qualification(side,profile,independent);','  }\n  reference=null;');
const restoration=part(' const restorationDoc=await json(K.A+"/historical-reference/report.json");',' state.stage="ORIGINAL16_ENTIRE_HISTORICAL_REFERENCE";');
const originalReference=part(' const OP=K.A+"/original-adam16";let reference=',' for(const side of ["a","b"]){\n  state.stage="ORIGINAL16_CURRENT_BINDING');
const originalNative=part('  const prefix=OP+"/"+side,initial=','  const independent=await caseGroup(side,"original16",native,reference,image),q=');
const originalFinish=part('  const independent=await caseGroup(side,"original16",native,reference,image),q=',' }\n reference=null;\n state.stage="ORIGINAL16_COMPLETE');
const masters=part(' const original16Master=await json(OP+"/run.json")',' state.stage="ALL_REMAINING_SELECTED_ORIGINALS_WHOLE_BYTE_COVERAGE";');
let final=part(' need(readAt===847&&seen.size===1071','\n}catch(e){');
final=final.replace('complete_new_original_receipts:readReceipts','complete_original_receipts:readReceipts,complete_fresh_segment_original_receipts:readReceipts.slice(49)');
final=final.replace('new_whole_originals:847,new_whole_original_bytes:state.original_bytes_read','new_whole_originals:798,new_whole_original_bytes:state.original_bytes_read-46160600,borrowed_old_checkpoint_originals:49,borrowed_old_checkpoint_bytes:46160600');
final=final.replace('checks:startChecks()-checksBefore','checks:S.completed_stage_checks+startChecks()-checksBefore,complete_segmented_recovery:{old_failed_execution:S.old_failed_execution,old_failed_return:S.old_failed_return,old_scope_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_uncheckpointed37_not_claimed_semantic:true,borrowed_native_context49:true,bridge_original_rereads:S.bridge_receipts,previous_stage_completion:authorization.previous_terminal,old_executor_restarted:false,one_original_case_per_stage:true}');
const helper=String.raw`
let master=S.master,outer=S.outer,image=S.image,sourceReview=S.sourceReview,nativeFinalReview=S.nativeFinalReview,restorationReview=S.restorationReview,original16Review=S.original16Review,masterReview=S.masterReview,result=null;
const beforeReports=reports.length,phase=S.phase,OP=K.A+"/original-adam16";
need(priorCases.size===32&&inherited.size===224&&plan.complete_originals.length===1071&&plan.complete_cases.length===96,"complete actual prior32 and original1071 scope");
need(plan.complete_originals.every(x=>x.saved_whole_receipt!==null),"all1071 saved whole receipts explicitly admitted before actual global execution");
need(S.schema==="heptatorch.main3908.global1071.portable-semantic-state.v1"&&S.readAt===readReceipts.length&&S.state.original_files_read===readReceipts.length,"whole portable semantic state boundary");
need(S.image.native_source_and_image_report_binding_complete===true&&S.image.actual_ELF_binary_bytes_received===false,"full saved native context, no binary promotion");
K.setRoots({producer_root:image.roots.producer,gate_root:image.roots.gate,baseline_root:image.roots.base,upstream_root:image.roots.upstream},image.complete_original_raw_JSON_reconstructions.registry.identity);
async function bridgeJSON(path){
 const f=byPath.get(path);need([1001,935].includes(f?.ordinal)&&S.bridge_receipts.every(x=>x.ordinal!==f.ordinal),"exact two original master/root bootstrap rereads");
 const out=await opened.readBridgeOriginal(f.ordinal);need(out.bytes instanceof Uint8Array&&eq(U.identity(out.bytes),{bytes:f.bytes,sha256:f.sha256}),"entire explicit bridge original");
 S.bridge_receipts.push(out.receipt);const raw=UTF8.decode(out.bytes);return{raw,value:P.parse(raw,path).value,identity:out.receipt.identity,receipt:out.receipt};
}
function nextGroup(){
 S.native=null;S.group=null;S.independent=null;S.current_resource=null;S.current_binding=null;S.current_stage=null;S.current_initial=null;
 if(S.side==="a"){S.side="b";S.phase=S.profile==="original16"?"original-native":"native";return;}
 S.reference=null;S.side="a";
 if(S.profile==="f32step16"){S.profile="f64step16";S.phase="reference";}
 else if(S.profile==="f64step16"){S.profile="original16";S.phase="restoration";}
 else{S.phase="original-owners";S.cursor=0;}
}
`;
const main=[];
main.push(helper);
main.push('if(phase==="bridge"){\n'+bridge+'\n K.same(K.roots(),image.roots,"entire saved roots restored from original master");S.phase="owners";S.cursor=0;\n}');
main.push('else if(phase==="owners"){\n state.stage="COMPLETE_ALL_ELEVEN_APPLICATION_PROCESS_OWNERS";\n const labels=["source","reference-restoration","image-admission","a/f32step16/native","a/f32step16/pure","a/f64step16/native","a/f64step16/pure","b/f32step16/native","b/f32step16/pure","b/f64step16/native","b/f64step16/pure"],label=labels[S.cursor];need(typeof label==="string","one next original application process");phaseRecords[label]=await process(K.A+"/processes/"+label);S.cursor++;if(S.cursor===labels.length){S.phase="reference";S.profile="f32step16";S.side="a";}\n}');
main.push('else if(phase==="reference"){\n const profile=S.profile;state.stage="COMPLETE_HISTORICAL_REFERENCE/"+profile;\n'+stepReference+'\n S.reference=reference;S.phase="native";\n}');
main.push('else if(phase==="native"){\n const profile=S.profile,side=S.side;\n'+stepNative+'\n S.native=native;S.current_resource=resourceReview;S.group=null;S.phase="case";\n}');
main.push('else if(phase==="case"){\n const completed=await caseGroupOne(S.side,S.profile,S.native,S.reference,image);if(completed){S.independent=completed;S.phase=S.profile==="original16"?"original-finish":"finish";}\n}');
main.push('else if(phase==="finish"){\n const profile=S.profile,side=S.side,key=side+"/"+profile,prefix=K.A+"/"+key,independent=S.independent,resourceReview=S.current_resource;let native=S.native;\n'+stepFinish+'\n nextGroup();\n}');
main.push('else if(phase==="restoration"){\n state.stage="ENTIRE_TWENTY_ORIGINAL_REFERENCE_RESTORATION_JOIN";\n'+restoration+'\n S.phase="original-reference";\n}');
main.push('else if(phase==="original-reference"){\n state.stage="ORIGINAL16_ENTIRE_HISTORICAL_REFERENCE";\n'+originalReference.replace(' const OP=K.A+"/original-adam16";','')+'\n S.reference=reference;S.reference16=reference16;S.phase="original-native";\n}');
main.push('else if(phase==="original-native"){\n const side=S.side;state.stage="ORIGINAL16_CURRENT_BINDING_AND_STAGED_SOURCE/"+side;\n'+originalNative+'\n S.native=native;S.current_resource=resourceReview;S.current_binding=bindingReview;S.current_stage=stageReview;S.current_initial=initial;S.group=null;S.phase="case";\n}');
let of=originalFinish.replace('  const independent=await caseGroup(side,"original16",native,reference,image),q=','  const q=');
main.push('else if(phase==="original-finish"){\n const side=S.side,prefix=OP+"/"+side,independent=S.independent,reference16=S.reference16,initial=S.current_initial,bindingReview=S.current_binding,stageReview=S.current_stage,resourceReview=S.current_resource;let native=S.native;\n'+of+'\n nextGroup();\n}');
main.push('else if(phase==="original-owners"){\n state.stage="ORIGINAL16_COMPLETE_FOUR_PHASES_AND_OUTER_CONTROLLERS";const pairs=[["a","native"],["a","pure"],["b","native"],["b","pure"]];need(S.cursor>=0&&S.cursor<pairs.length,"one next original16 process");const[side,mode]=pairs[S.cursor];original16Phases[side+"/"+mode+"16"]=await process(OP+"/processes/"+side+"/"+mode);S.cursor++;if(S.cursor===pairs.length)S.phase="masters";\n}');
main.push('else if(phase==="masters"){\n'+masters+'\n S.phase="tail";\n}');
main.push('else if(phase==="tail"){\n state.stage="ALL_REMAINING_SELECTED_ORIGINALS_WHOLE_BYTE_COVERAGE";const f=fixed.files.find(x=>!seen.has(x.ordinal));if(f){if(f.ordinal===827){const proof=await project(f.path,()=>false,()=>undefined);await publish("context/f64-original-restoration-document-complete-grammar-and-EOF",{ordinal:827,complete_original:proof,original_member_bytes:16940568,whole_DOM_allocated:false,original_gzip_redecoded:false,semantic_restoration_report_separately_reviewed:true,global_qualification:"HOLD"});}else await byteOnly(f.path);}if(!fixed.files.some(x=>!seen.has(x.ordinal)))S.phase="final";\n}');
main.push('else if(phase==="final"){\n'+final+'\n const raw=canon(safe(result));io.capture("complete-recovered-global-result-before-publication",{complete_raw:raw,expected:{blob_sha:git(raw),...U.identity(raw)}});need(U.identity(raw).bytes<=MAX_RESULT,"unchanged complete final global report limit");S.final_result_pin=await publish("complete-recovered-global-result",result);S.phase="done";\n}');
main.push('else need(false,"one exact next resumable semantic stage");\nObject.assign(S,{readAt,master,outer,image,sourceReview,nativeFinalReview,restorationReview,original16Review,masterReview});S.completed_stage_checks+=startChecks()-checksBefore;\nreturn{schema:"heptatorch.main3908.global1071.one-semantic-stage-return.v1",phase_completed:phase,next_phase:S.phase,complete_new_publications:reports.slice(beforeReports),complete_state:S,complete_final_result:result,global_qualification:"HOLD",old_executor_restarted:false,native_or_Torch_executed:false};\n}');
const after=head+"\n"+main.join("\n");
new Function("return ("+after+");")();
const result={schema:"heptatorch.main3908.global1071.segment-engine-composition.v1",complete_before:original,complete_after:after,complete_header_edits:edits,complete_original_segments:{bridge,stepReference,stepNative,stepFinish,restoration,originalReference,originalNative,originalFinish,masters,final},original_reader_helpers_body_preserved:["safe","error","publish","checkpoint","begin","recorded","binary","json","byteOnly","project","rowsDocument","replayProjection","integerFields","process","resourceDocuments","originalReferenceDocuments","qualification","priorF32"],changed_control_flow_only_functions:["sequence","caseGroupOne"],new_explicit_bridge_original_rereads:[1001,935],old_semantic_prefix:49,old_uncheckpointed_evidence:37,whole_after:U.identity(after),Python_or_native_executed:false,actual_original_reads:0};
let rebuilt=original;for(const e of edits){need(rebuilt.slice(e.at,e.at+e.before.length)===e.before,"whole original header edit position");rebuilt=rebuilt.slice(0,e.at)+e.after+rebuilt.slice(e.at+e.before.length);}
const tail={at:head.length,before:rebuilt.slice(head.length),after:after.slice(head.length)},all=edits.concat([tail]);rebuilt=rebuilt.slice(0,tail.at)+tail.after;
need(rebuilt===after,"whole forward transformation exactly emitted");
let restored=after;for(const e of all.slice().reverse()){need(restored.slice(e.at,e.at+e.after.length)===e.after,"complete reverse edit position");restored=restored.slice(0,e.at)+e.before+restored.slice(e.at+e.after.length);}
need(restored===original,"complete unchanged original recovered by exact inverse");
return {...result,complete_transform_edits:all,complete_forward_and_reverse_equal:true};
}