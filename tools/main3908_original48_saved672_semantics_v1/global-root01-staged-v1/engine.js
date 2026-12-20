async function advanceMain3908GlobalRecoveryStage(E,io,opened,authorization,S){
"use strict";
const {U,UTF8,P,Traces,SHA,git,fixed,plan,createContext,createImage,createSourceProof,createELF,createApplication,createReference,createResource,createOriginal16,createFinalNative,createCase,createProjector}=E;
const T=Traces.f32step16,{need}=T,eq=P.valueEqual,canon=v=>P.canonical(v)+"\n";
need(authorization&&authorization.execute_actual_saved_original_bytes===true&&authorization.complete_durable_START_readback_verified===true,"complete durable START before global original data reader");
need(typeof io.publish==="function"&&typeof io.read==="function"&&typeof io.capture==="function","complete original-data and durable-report interfaces");
const K=createContext(U,P,T,fixed),I=createImage(U,P,T,K,fixed,createSourceProof,createELF),A=createApplication(U,P,T,K,fixed),R=createReference(U,P,T,K,fixed),Resource=createResource(U,P,T,K,fixed),O=createOriginal16(U,P,T,K,fixed),N=createFinalNative(U,P,T,K,fixed);
const Cases=Object.fromEntries(Object.keys(Traces).map(p=>[p,createCase(U,UTF8,P,Traces[p],fixed)]));
const priorCases=new Map(plan.complete_prior_finite32.complete_case_results.map(r=>[r.ordinal,r])),inherited=new Set(plan.complete_prior_finite32.complete_reused_case_original_file_ordinals),seen=new Set([...inherited,...S.readReceipts.map(r=>r.ordinal)]),readReceipts=S.readReceipts,reports=S.reports,caseResults=S.caseResults,profiles=S.profiles,referenceReviews=S.referenceReviews,profileResults=S.profileResults,phaseRecords=S.phaseRecords,original16Sides=S.original16Sides,original16Phases=S.original16Phases;
const byPath=new Map(fixed.files.map(r=>[r.path,r])),MAX_RESULT=16777216,MAX_CASE_RESULT=8388608;
const schedule=E.readSchedule;need(schedule&&schedule.status==="SOURCE_ONLY_EXACT_METADATA_PLAN"&&schedule.complete_operations.length===847,"complete source-reviewed deterministic original read schedule");let readAt=S.readAt;
let state=S.state,pendingReport=null;
const startChecks=()=>Object.values(Traces).reduce((n,t)=>n+t.checks(),0),checksBefore=startChecks();
function safe(v){if(v===undefined)return{missing_JSON_value:true};if(Array.isArray(v))return v.map(safe);if(v&&typeof v==="object"&&!(v instanceof Uint8Array)){const r={};for(const[k,x]of Object.entries(v))r[k]=safe(x);return r;}return v;}
function error(e){return{name:String(e?.name||"Error"),message:String(e?.message||e),complete_stack:typeof e?.stack==="string"?e.stack:null,detail:e?.detail===undefined?null:safe(e.detail),complete_tool_response:e?.complete_tool_response===undefined?null:e.complete_tool_response};}
async function publish(label,value,cap=MAX_RESULT){
 const raw=canon(safe(value)),identity=U.identity(raw),expected={blob_sha:git(raw),...identity};pendingReport={label,complete_raw:raw,expected};io.capture(label,pendingReport);
 need(identity.bytes<=cap,"entire bounded global derived report",{label,identity,cap});
 const got=await io.publish(label,raw,expected);need(got&&got.blob_sha===expected.blob_sha&&eq({bytes:got.bytes,sha256:got.sha256},identity)&&got.complete_remote_readback_verified===true,"whole durable report remote readback");
 reports.push({ordinal:reports.length,label,...got});state.published_reports++;state.published_report_bytes+=identity.bytes;pendingReport=null;return got;
}
async function checkpoint(label){
 return await publish("checkpoint/"+label,{schema:"heptatorch.main3908.complete-global-saved-original-checkpoint.v1",START:authorization.complete_durable_START,complete_state:{...state},complete_published_reports:reports.slice(),complete_read_original_ordinals:opened.restored_ordinals(),complete_reused_original_case_members:Array.from(inherited),complete_case_results:caseResults.slice(),global_qualification:"HOLD",native_or_Torch_executed:false,original_ZIP_or_log_read:false});
}
function begin(path){const f=byPath.get(path);need(f&&f.ordinal>=0&&f.ordinal<1071&&!seen.has(f.ordinal),"one whole original1071 file with no repeated or inherited-case read",{path});need(schedule.complete_operations[readAt]?.file_ordinal===f.ordinal,"exact entire original read schedule",{readAt,path,ordinal:f.ordinal});readAt++;seen.add(f.ordinal);return f;}
function recorded(f,out){const r=out.receipt;need(r.ordinal===f.ordinal&&r.path===f.path&&eq(r.identity,{bytes:f.bytes,sha256:f.sha256})&&r.complete_original_bytes_restored===true&&r.whole_SHA256_and_EOF_verified===true&&r.original_compressed_streams_redecoded===false,"whole original byte receipt");readReceipts.push(r);state.original_files_read++;state.original_bytes_read+=f.bytes;return out;}
async function binary(path){const f=begin(path),out=recorded(f,await opened.readOriginal(f.ordinal));need(out.bytes instanceof Uint8Array&&eq(U.identity(out.bytes),out.receipt.identity),"complete returned original arbitrary bytes");return out;}
async function json(path){let b=await binary(path);const raw=UTF8.decode(b.bytes),value=P.parse(raw,path).value,result={raw,value,identity:b.receipt.identity,receipt:b.receipt};b=null;return result;}
async function byteOnly(path){const f=begin(path),out=recorded(f,await opened.readOriginal(f.ordinal,()=>undefined));need(out.bytes===null,"unneeded complete original body only streams hash/EOF");return out.receipt;}
async function project(path,select,onToken,countArray){
 const f=begin(path),j=createProjector(U,UTF8,{maximum_document_bytes:f.bytes,complete_original_sha256:f.sha256,label:path,select,countArray},onToken);
 const out=recorded(f,await opened.readOriginal(f.ordinal,(bytes,range)=>{j.feed(bytes,range);})),projection=j.finish();
 need(out.bytes===null,"projected original body is not accumulated whole");return{receipt:out.receipt,projection};
}
async function rowsDocument(path){
 const metadata=Object.create(null),rows=[],rowTokens=[];
 const proof=await project(path,p=>(p.length===1&&p[0]!=="rows")||(p.length===2&&p[0]==="rows"),token=>{
 if(token.path[0]==="rows"){need(Number.isSafeInteger(token.path[1])&&token.path[1]===rows.length,"all original rows in exact order");rows.push(token.raw);rowTokens.push({index:token.path[1],identity:token.identity,start_character:token.start_character,end_character_exclusive:token.end_character_exclusive});}
 else{const k=token.path[0];need(!Object.prototype.hasOwnProperty.call(metadata,k),"unique entire metadata field");metadata[k]=P.parse(token.raw,path+"/"+k).value;}
 },p=>p.length===1&&p[0]==="rows");
 need(proof.projection.complete_array_counts[JSON.stringify(["rows"])]===rows.length,"whole original row array extent");return{metadata,rows,rowTokens,proof};
}
function sequence(seed=[]){const rows=seed.slice();let closed=false;return{add(v){need(!closed,"open portable original sequence");rows.push(P.canonical(v)+"\n");},rows(){return rows.slice();},finish(){need(!closed,"single portable original sequence finish");closed=true;const h=SHA.create();for(const raw of rows)h.update(U.utf8(raw));return{count:rows.length,ordered_canonical_value_stream:h.finish(),scope:"Every complete original row in original order; lossless typed value comparison uses a separate integer-token check."};}};}
const snapshotKeys=["path","dtype","numel","fields","status","different_fields"],replayKeys=O.replayKeys;
function replayProjection(v,index,profile){const r=profile==="original16"?{name:fixed.plans[profile].cases[index].name}:{index};for(const k of replayKeys){need(K.own(v,k),"every original saved reader return field");r[k]=v[k];}return r;}
function integerFields(v,fields,label){for(const k of fields)need(P.typeOf(v[k],v,k)==="int"&&typeof v[k]==="number"&&Number.isSafeInteger(v[k]),"original Python integer field "+label+"/"+k);}
async function process(path){const r=await json(path+"/runner.json"),stdout=await binary(path+"/runner.stdout"),stderr=await binary(path+"/runner.stderr");return{runner:r.value,runner_identity:r.identity,stdout:{identity:stdout.receipt.identity},stderr:{identity:stderr.receipt.identity}};}
async function resourceDocuments(prefix){
 const leaves=["resource-start.json","request.json","control/resource-report.json","control/complete-process-inverse.json","control/complete-process-derived.py","control/runner.json","control/terminal.json","control/runner.stdout","control/runner.stderr","sampler-repository/tests/current_runtime_process.py","sampler-repository/tools/ci/common2699_original_groups_v1/resource.py"],docs={};
 for(const leaf of leaves){const path=prefix+"/"+leaf;if(leaf.endsWith(".json"))docs[path]=await json(path);else if(leaf.endsWith(".py")){const x=await binary(path);docs[path]={raw:UTF8.decode(x.bytes),identity:x.receipt.identity};}else{const x=await binary(path);docs[path]={bytes:x.bytes,identity:x.receipt.identity};}}
 return docs;
}
async function originalReferenceDocuments(profile,reference){
 const spec=profile==="original16"?fixed.original16_contract.reference_observed_files:K.C.profiles[profile].reference_originals.complete_original_files,prefix=profile==="original16"?K.A+"/original-adam16/historical-reference":R.root(profile),math=profile==="original16"?"actual-provenance/adam-default-step-report.json":K.C.profiles[profile].reference_originals.mathematics_relative_path,docs={};
 for(const name of Object.keys(spec)){const path=prefix+"/"+name;if(name===math){docs[name]={identity:reference.proof.receipt.identity,projection:reference.proof};continue;}
  if(name==="complete-private-before.json"||name==="complete-private-after.json"||name.endsWith(".stdout")||name.endsWith(".stderr")){const b=await binary(path);docs[name]={bytes:b.bytes,identity:b.receipt.identity};}else docs[name]=await json(path);
 }
 return docs;
}
async function qualification(side,profile,independent){
 const key=side+"/"+profile,path=K.A+"/"+key+"/qualification/report.json",meta=Object.create(null),ss=sequence(),rs=sequence(),counts={snapshot_checks:0,complete_replays:0};
 const proof=await project(path,p=>(p.length===1&&!["snapshot_checks","complete_replays"].includes(p[0]))||(p.length===2&&["snapshot_checks","complete_replays"].includes(p[0])),token=>{
 const v=P.parse(token.raw,path+"/"+token.path.join("/")).value;if(token.path.length===1){need(!K.own(meta,token.path[0]),"unique whole qualification field");meta[token.path[0]]=v;return;}
 const n=token.path[0];need(token.path[1]===counts[n]++,"all qualification rows in original order");
 if(n==="snapshot_checks"){T.keys(v,snapshotKeys,"all original snapshot check keys");integerFields(v,["dtype","numel","fields"],"snapshot");ss.add(v);}
 else{T.keys(v,["index"].concat(replayKeys),"entire original complete replay");integerFields(v,["index"].concat(replayKeys.filter(k=>!k.startsWith("all_")&&!k.startsWith("every_")&&!k.startsWith("complete_"))),"replay");for(const x of Object.values(v.complete_opcode_census))need(typeof x==="number"&&Number.isSafeInteger(x)&&x>=0,"complete original opcode integer census");rs.add(v);}
 },p=>p.length===1&&["snapshot_checks","complete_replays"].includes(p[0]));
 for(const n of Object.keys(counts))need(proof.projection.complete_array_counts[JSON.stringify([n])]===counts[n],"whole qualification array count");
 const sequences={snapshot_checks:ss.finish(),complete_replays:rs.finish()},review=A.qualificationMeta(side,profile,meta,independent,sequences);
 return{complete_original_projection:proof,complete_original_metadata:meta,complete_original_sequences:sequences,complete_review:review};
}

async function priorF32(ordinal,side,index,fixture,nrow,rrow,native,reference,image){
 const pin=priorCases.get(ordinal);need(pin&&pin.side===side&&pin.case_index===index,"exact previously completed finite case result");
 const raw=await io.read(pin.result,"prior-finite32-complete-case/"+ordinal);
 need(typeof raw==="string"&&eq(U.identity(raw),{bytes:pin.result.bytes,sha256:pin.result.sha256})&&git(raw)===pin.result.blob_sha,"whole fixed prior finite result");
 const v=P.parse(raw,"complete prior finite case").value,q=v.complete_case_review,c=plan.complete_cases[ordinal];
 need(v.schema==="heptatorch.main3908.original48.finite-F32-case-result.v1"&&v.status==="PASS_FINITE_ORIGINAL_CASE_ONLY_GLOBAL_HOLD"&&v.ordinal===ordinal&&v.side===side&&v.case_index===index&&v.profile==="f32step16","complete exact prior successful case");
 need(v.global_qualification==="HOLD"&&v.actual_native_source_and_image_bound===false&&q.global_qualification==="HOLD"&&q.complete_global_context_revalidated===false&&q.source_and_aggregate_binding.actual_native_source_and_image_bound===false,"original finite false/HOLD result retained unchanged");
 K.same(v.source_profile,{bytes:plan.complete_prior_finite32.complete_source_profile.bytes,sha256:plan.complete_prior_finite32.complete_source_profile.sha256},"exact prior source-qualified finite profile");
 K.same(v.original,plan.original,"same original actual run");K.same(v.complete_manifest,plan.complete_manifest,"same whole original archive manifest");
 K.same(v.complete_original_file_ordinals,c.original_file_ordinals,"all seven exact inherited original members");
 const full=c.original_file_ordinals.map(n=>{const f=plan.complete_originals[n].complete_original;return{ordinal:n,path:f.path,identity:f.complete_identity};});
 K.same(q.complete_original_files.map(r=>({ordinal:r.ordinal,path:r.path,identity:r.identity})),full,"entire prior original member paths and identities");
 need(q.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY"&&q.complete_errors.length===0&&q.exact_public_comparison.difference_count===0&&v.complete_original_control_failure===null,"all four prior semantic stages passed");
 K.same(q.original_full_case_spec,fixture,"entire unchanged original case");
 K.same(q.original_source,K.C.source,"same whole prior source");K.same(q.Owner_source,K.C.Owner_source,"same whole prior Owner source");K.same(q.native_image,image.images[side].identity,"same full independently bound image");
 K.same(v.native_aggregate,native.proof.receipt.identity,"same original aggregate");K.same(v.reference,reference.proof.receipt.identity,"same fixed reference");
 K.same(q.complete_native_row_token,{complete_original:native.proof.receipt.identity,path:["rows",index]},"same whole original native row locator");
 K.same(q.complete_reference_row_token,{complete_original:reference.proof.receipt.identity,path:["rows",index]},"same whole original reference row locator");
 K.same(q.complete_original_terminal,nrow.transport,"entire current aggregate and previous terminal");
 K.same(nrow.spec,fixture,"same original aggregate case specification");K.same(rrow.spec,fixture,"same original fixed reference specification");
 const report=full.find(r=>r.path.endsWith("/report.json"));need(report,"one original report member");I.originalJSON(native.rows[index],2,report.identity);
 need(q.all_seven_original_files_rehashed_after_review===true&&q.source_and_aggregate_binding.archived_native_source_and_image_identity_cross_equal===true,"original accepted full finite byte and archived identity bindings");
 if(index===0)need(v.complete_original_controls&&v.complete_original_controls.status==="PASS_FIVE_ORIGINAL_REJECTIONS_ONLY"&&v.complete_original_controls.complete_original_negative_controls.length===5,"both prior original five-control sets retained");
 else need(v.complete_original_controls===null,"no invented non-first-case rejection execution");
 state.prior_case_results_reused++;
 return{review:q,prior_result:pin.result,population:v.population,complete_original_controls:v.complete_original_controls,prior_source_identity_unchanged:true,source_and_image_global_attestation:{native_source_and_image_report_binding_complete:true,whole_image_admission:image.whole_image_admission,original_prior_case_bound_flag:false,original_prior_global_qualification:"HOLD",prior_original_case_payload_reads:0,prior_numeric_or_saved_wire_reexecutions:0}};
}
async function caseGroupOne(side,profile,native,reference,image){
 const trace=Traces[profile],reviewer=Cases[profile],planCases=fixed.plans[profile].cases;
 need(native.rows.length===16&&reference.rows.length===16&&planCases.length===16,"complete original sixteen-case group");
 const snapshots=sequence(S.group?.snapshot_rows||[]),replays=sequence(S.group?.replay_rows||[]),independent=S.group?.independent||{cases:0,cycles:0,frames:0,snapshots:0,fields:0,words:{},difference_count:0,failed_cases:[],complete_case_reports:[],original_snapshot_checks:null,original_complete_replays:null,original_wire_cases:[],native:image.images[side].identity};
 const index=S.group?.next_index||0;need(index>=0&&index<16,"one next original case in group");{
  const c=plan.complete_cases.find(r=>r.side===side&&r.profile===profile&&r.case_index===index);need(c,"one exact global case plan row");
  state.current_case=c.ordinal;state.stage="CASE/"+c.ordinal;
  const fixture=planCases[index],nrow=P.parse(native.rows[index],"complete aggregate case").value,rrow=P.parse(reference.rows[index],"complete reference case").value;
  let review,originalReads=0,resultPin,prior=null;
  if(priorCases.has(c.ordinal)){
   prior=await priorF32(c.ordinal,side,index,fixture,nrow,rrow,native,reference,image);review=prior.review;resultPin=prior.prior_result;
   const attestation=await publish("prior-case-join/"+String(c.ordinal).padStart(4,"0"),{schema:"heptatorch.main3908.original48.prior-finite-case-global-context-join.v1",ordinal:c.ordinal,side,profile,index,complete_prior_case_result:resultPin,complete_prior_semantic_review:plan.complete_prior_finite32.complete_independent_result,complete_original_row_raw_identity:I.originalJSON(native.rows[index],2,review.complete_original_files.find(r=>r.name==="report.json").identity),complete_global_source_image_attestation:prior.source_and_image_global_attestation,prior_result_body_not_modified:true,original_case_payload_reads:0,numeric_and_wire_reexecutions:0,global_qualification:"HOLD"});
   prior.complete_context_join=attestation;
  }else{
   need(profile!=="f32step16","all prior32 F32 cases reused without original reads");
   const files={};let bytes=0;for(const f of c.files){const p=byPath.get(plan.complete_originals[f.ordinal].complete_original.path);files[f.leaf]=await binary(p.path);bytes+=files[f.leaf].bytes.length;originalReads++;}
   need(bytes===c.complete_original_bytes&&bytes<=plan.limits.maximum_case_bytes&&originalReads===7,"complete bounded original seven-file case");
   I.originalJSON(native.rows[index],2,files["report.json"].receipt.identity);
   review=reviewer.reviewCase({side,profile,index,files,fixture,nativeRow:nrow,referenceRow:rrow,nativeImage:image.images[side].identity,nativeAggregateIdentity:native.proof.receipt.identity,referenceRowToken:reference.rowTokens[index],nativeRowToken:native.rowTokens[index]});
   review.complete_global_image_prerequisite={whole_image_admission:image.whole_image_admission,complete_original_registry:image.complete_original_registry.complete_value_identity,source_and_image_report_binding_complete:true,actual_ELF_binary_bytes_received:false};
   resultPin=await publish("case/"+String(c.ordinal).padStart(4,"0"),review,MAX_CASE_RESULT);state.new_case_reviews++;
   for(const k of Object.keys(files))files[k]=null;
  }
  need(review.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY"&&review.complete_errors.length===0&&review.exact_public_comparison.difference_count===0,"all unchanged complete original case predicates",{ordinal:c.ordinal,result:resultPin});
  const r=review.wire_and_public_lifecycle,n=review.exact_public_comparison;
  replays.add(replayProjection(r,index,profile));if(profile==="original16")independent.original_wire_cases.push(replayProjection(r,index,profile));
  for(const s of n.complete_snapshot_checks)snapshots.add(Object.fromEntries(snapshotKeys.map(k=>[k,s[k]])));
  for(const[k,v]of Object.entries(n.words))independent.words[k]=(independent.words[k]||0)+v;
  independent.cases++;independent.cycles+=fixture.cycles.length;independent.frames+=r.frames;independent.snapshots+=n.snapshots;independent.fields+=n.fields;independent.difference_count+=n.difference_count;
  const row={ordinal:c.ordinal,side,profile,index,name:fixture.name,status:review.status,result:resultPin,prior_finite_result_reused:prior!==null,complete_new_context_join:prior?prior.complete_context_join:null,original_case_members_read_here:originalReads,math_or_wire_reexecuted_here:prior===null};
  independent.complete_case_reports.push(row);caseResults.push(row);await checkpoint("case-"+String(c.ordinal).padStart(4,"0"));
 }
 S.group={next_index:index+1,independent,snapshot_rows:snapshots.rows(),replay_rows:replays.rows()};
 if(index!==15)return null;
 independent.original_snapshot_checks=snapshots.finish();independent.original_complete_replays=replays.finish();state.current_case=null;return independent;
}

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

if(phase==="bridge"){
 const masterDoc=await bridgeJSON(K.A+"/report.json"),outerDoc=await bridgeJSON(K.A+"/outer-context.json");master=masterDoc.value;outer=outerDoc.value;
 need(Array.isArray(master.phases),"whole actual application phase sequence");
 const admission=master.phases.filter(x=>x.label==="image-admission");need(admission.length===1,"one original image admission");
 const argv=admission[0].argv;function option(name){const rows=[];argv.forEach((v,i)=>{if(v===name)rows.push(i);});need(rows.length===1&&rows[0]+1<argv.length,"one full original CLI option "+name);return argv[rows[0]+1];}
 K.setRoots({producer_root:option("--producer-root"),gate_root:option("--gate-root"),baseline_root:option("--base"),upstream_root:option("--upstream")});

 K.same(K.roots(),image.roots,"entire saved roots restored from original master");S.phase="owners";S.cursor=0;
}
else if(phase==="owners"){
 state.stage="COMPLETE_ALL_ELEVEN_APPLICATION_PROCESS_OWNERS";
 const labels=["source","reference-restoration","image-admission","a/f32step16/native","a/f32step16/pure","a/f64step16/native","a/f64step16/pure","b/f32step16/native","b/f32step16/pure","b/f64step16/native","b/f64step16/pure"],label=labels[S.cursor];need(typeof label==="string","one next original application process");phaseRecords[label]=await process(K.A+"/processes/"+label);S.cursor++;if(S.cursor===labels.length){S.phase="reference";S.profile="f32step16";S.side="a";}
}
else if(phase==="reference"){
 const profile=S.profile;state.stage="COMPLETE_HISTORICAL_REFERENCE/"+profile;
  const spec=K.C.profiles[profile],mathPath=R.root(profile)+"/"+spec.reference_originals.mathematics_relative_path;
  let reference=await rowsDocument(mathPath),docs=await originalReferenceDocuments(profile,reference),restoration=[];
  if(profile==="f32step16"){
   for(const[name,path]of [["reassemble",K.A+"/historical-reference/f32step16/reassembly.json"],["verify",K.A+"/historical-reference/f32step16/verification.json"]]){
    const d=await json(path);restoration.push({name,identity:d.identity,complete_report:d.value});
   }
  }else{const d=await json(K.A+"/historical-reference/f64step16/restored/report.json");restoration.push({name:"restore",identity:d.identity,complete_report:d.value});}
  referenceReviews[profile]=R.reviewProfile(profile,reference.metadata,reference.rows.map((raw,i)=>P.parse(raw,profile+"/reference/"+i).value),docs,restoration);
  await publish("context/reference-"+profile,{complete_original_projection:reference.proof,complete_original_metadata:reference.metadata,complete_review:referenceReviews[profile]});docs=null;

 S.reference=reference;S.phase="native";
}
else if(phase==="native"){
 const profile=S.profile,side=S.side;
   const key=side+"/"+profile,prefix=K.A+"/"+key;state.stage="COMPLETE_NATIVE_PROFILE/"+key;
   let native=await rowsDocument(prefix+"/observed/native/report.json");
   const nativeReview=A.nativeMeta(side,profile,native.metadata,native.rows.length,image.images);
   let resource=await json(prefix+"/observed/report.json"),resourceDocs=await resourceDocuments(prefix+"/observed");
   const resourceReview=Resource.review(side,profile,resource.value,native.metadata,image.images,resourceDocs);
   await publish("context/"+side+"-"+profile+"-native-and-resource",{complete_native_projection:native.proof,complete_native_review:nativeReview,complete_resource_review:resourceReview});resourceDocs=null;resource=null;

 S.native=native;S.current_resource=resourceReview;S.group=null;S.phase="case";
}
else if(phase==="case"){
 const completed=await caseGroupOne(S.side,S.profile,S.native,S.reference,image);if(completed){S.independent=completed;S.phase=S.profile==="original16"?"original-finish":"finish";}
}
else if(phase==="finish"){
 const profile=S.profile,side=S.side,key=side+"/"+profile,prefix=K.A+"/"+key,independent=S.independent,resourceReview=S.current_resource;let native=S.native;
   const qualified=await qualification(side,profile,independent);
   const sideResult=await json(prefix+"/result.json");profileResults[key]=sideResult.value;
   const resultReview=A.result(side,profile,sideResult.value);
   const summary={schema:"heptatorch.main3908.original48.complete-step-profile-review.v1",status:"PASS_COMPLETE_ORIGINAL16_STEP_PROFILE_PUBLIC12_WIRE_OWNER_AND_CONTEXT_ONLY",side,profile,independent,complete_original_qualification:qualified,complete_original_side_result:resultReview,complete_resource_review:resourceReview,actual_ELF_binary_bytes_received:false,original14_qualified:false,global_qualification:"HOLD"};
   const pin=await publish("profile/"+side+"-"+profile,summary);
   profiles.push({side,profile,result:pin,cases:independent.cases,cycles:independent.cycles,snapshots:independent.snapshots,fields:independent.fields,frames:independent.frames,words:independent.words,difference_count:independent.difference_count,failed_cases:independent.failed_cases,prior_cases_reused:profile==="f32step16"?16:0});
   native=null;await checkpoint("profile-"+side+"-"+profile);

 nextGroup();
}
else if(phase==="restoration"){
 state.stage="ENTIRE_TWENTY_ORIGINAL_REFERENCE_RESTORATION_JOIN";
 const restorationDoc=await json(K.A+"/historical-reference/report.json");restorationReview=R.restoration(restorationDoc.value,referenceReviews);
 await publish("context/reference-restoration",restorationReview);

 S.phase="original-reference";
}
else if(phase==="original-reference"){
 state.stage="ORIGINAL16_ENTIRE_HISTORICAL_REFERENCE";
let reference=await rowsDocument(OP+"/historical-reference/actual-provenance/adam-default-step-report.json"),referenceDocs=await originalReferenceDocuments("original16",reference);
 const reference16=R.original16(reference.metadata,reference.rows.map((raw,i)=>P.parse(raw,"original16/reference/"+i).value),referenceDocs);
 await publish("context/original16-reference",{complete_projection:reference.proof,complete_original_metadata:reference.metadata,complete_review:reference16});referenceDocs=null;

 S.reference=reference;S.reference16=reference16;S.phase="original-native";
}
else if(phase==="original-native"){
 const side=S.side;state.stage="ORIGINAL16_CURRENT_BINDING_AND_STAGED_SOURCE/"+side;
  const prefix=OP+"/"+side,initial=await json(prefix+"/initial-binding.json"),saved=await json(prefix+"/observed/native/production-admission.json"),config=await json(prefix+"/source/native/production-binding.json"),manifest=await json(prefix+"/source/source-manifest.json"),nativeManifest=await json(prefix+"/source/native/native-source-manifest.json");
  const bindingReview=O.coldBinding(initial.value,side,image),stageReview=O.staged(side,config.value,manifest.value,nativeManifest.value,initial.value,saved.value,image);
  let native=await rowsDocument(prefix+"/observed/native/report.json");
  const nativeReview=O.nativeMeta(side,native.metadata,native.rows.length,image,config.value,initial.value);
  let resource=await json(prefix+"/observed/report.json"),resourceDocs=await resourceDocuments(prefix+"/observed");
  const resourceReview=Resource.review(side,"original16",resource.value,native.metadata,image.images,resourceDocs);
  await publish("context/original16-"+side+"-binding-native-resource",{complete_binding_review:bindingReview,complete_staged_source_review:stageReview,complete_native_projection:native.proof,complete_native_review:nativeReview,complete_resource_review:resourceReview});resourceDocs=null;resource=null;

 S.native=native;S.current_resource=resourceReview;S.current_binding=bindingReview;S.current_stage=stageReview;S.current_initial=initial;S.group=null;S.phase="case";
}
else if(phase==="original-finish"){
 const side=S.side,prefix=OP+"/"+side,independent=S.independent,reference16=S.reference16,initial=S.current_initial,bindingReview=S.current_binding,stageReview=S.current_stage,resourceReview=S.current_resource;let native=S.native;
  const q=await json(prefix+"/qualification/report.json");
  const qualificationReview=O.qualification(side,q.value,independent,reference16),sideResult=await json(prefix+"/result.json");
  original16Sides[side]=O.sideResult(side,sideResult.value,q.value,initial.value);
  const summary={schema:"heptatorch.main3908.original48.complete-original16-side-review.v1",status:"PASS_COMPLETE_ORIGINAL_ADAM16_SIDE_PUBLIC12_WIRE_OWNER_AND_CONTEXT_ONLY",side,profile:"original16",independent,complete_qualification_review:qualificationReview,complete_original_side_result:original16Sides[side],complete_binding_review:bindingReview,complete_staged_source_review:stageReview,complete_resource_review:resourceReview,original14_qualified:false,global_qualification:"HOLD"};
  const pin=await publish("profile/"+side+"-original16",summary);
  profiles.push({side,profile:"original16",result:pin,cases:independent.cases,cycles:independent.cycles,snapshots:independent.snapshots,fields:independent.fields,frames:independent.frames,words:independent.words,difference_count:independent.difference_count,failed_cases:independent.failed_cases,prior_cases_reused:0});native=null;await checkpoint("profile-"+side+"-original16");

 nextGroup();
}
else if(phase==="original-owners"){
 state.stage="ORIGINAL16_COMPLETE_FOUR_PHASES_AND_OUTER_CONTROLLERS";const pairs=[["a","native"],["a","pure"],["b","native"],["b","pure"]];need(S.cursor>=0&&S.cursor<pairs.length,"one next original16 process");const[side,mode]=pairs[S.cursor];original16Phases[side+"/"+mode+"16"]=await process(OP+"/processes/"+side+"/"+mode);S.cursor++;if(S.cursor===pairs.length)S.phase="masters";
}
else if(phase==="masters"){
 const original16Master=await json(OP+"/run.json"),extension=await json(K.A+"/original-adam16-extension.json"),archive=await json(K.A+"/original-adam16-archive/complete-archive.json");
 original16Review=O.master(original16Master.value,image,original16Sides,original16Phases,extension.value,archive.value);
 await publish("context/original16-master",original16Review);
 masterReview=A.master(master,image,outer,profileResults,phaseRecords,extension.value,original16Review);
 await publish("context/complete96-master",masterReview);

 S.phase="tail";
}
else if(phase==="tail"){
 state.stage="ALL_REMAINING_SELECTED_ORIGINALS_WHOLE_BYTE_COVERAGE";const f=fixed.files.find(x=>!seen.has(x.ordinal));if(f){if(f.ordinal===827){const proof=await project(f.path,()=>false,()=>undefined);await publish("context/f64-original-restoration-document-complete-grammar-and-EOF",{ordinal:827,complete_original:proof,original_member_bytes:16940568,whole_DOM_allocated:false,original_gzip_redecoded:false,semantic_restoration_report_separately_reviewed:true,global_qualification:"HOLD"});}else await byteOnly(f.path);}if(!fixed.files.some(x=>!seen.has(x.ordinal)))S.phase="final";
}
else if(phase==="final"){
 need(readAt===847&&seen.size===1071&&state.original_files_read===847&&state.prior_original_case_members_reused===224&&state.new_case_reviews===64&&state.prior_case_results_reused===32,"all1071 complete originals and96 independent/prior cases without rereading prior224 bodies");
 const actual=opened.restored_ordinals();need(actual.length===847&&new Set(actual).size===847&&actual.every(n=>!inherited.has(n)),"all new original members read exactly once and inherited224 never read");
 const inheritedBytes=Array.from(inherited).reduce((n,o)=>n+plan.complete_originals[o].complete_original.complete_identity.bytes,0);
 need(state.original_bytes_read+inheritedBytes===231463063,"complete original1071 byte count with exact saved prior224 coverage");
 const totals={cases:0,cycles:0,snapshots:0,fields:0,frames:0,difference_count:0,failed_cases:0,words:{}};
 for(const p of profiles){for(const k of ["cases","cycles","snapshots","fields","frames","difference_count"])totals[k]+=p[k];totals.failed_cases+=p.failed_cases.length;for(const[k,v]of Object.entries(p.words))totals.words[k]=(totals.words[k]||0)+v;}
 K.same(Object.fromEntries(["cases","cycles","snapshots","fields","frames"].map(k=>[k,totals[k]])),plan.expected_population,"complete original96 population");need(totals.difference_count===0&&totals.failed_cases===0&&profiles.length===6&&caseResults.length===96,"all six complete groups and96 full accepted cases");
 const ordinals=caseResults.map(r=>r.ordinal).slice().sort((a,b)=>a-b);need(ordinals.every((n,i)=>n===i),"no original case omitted or repeated");caseResults.sort((a,b)=>a.ordinal-b.ordinal);
 state.stage="COMPLETE_SCOPED_REPORT_PASS";
 result={schema:"heptatorch.main3908.original48.complete1071-scoped-global-result.v1",status:"PASS_COMPLETE_ORIGINAL96_PUBLIC12_NUMERIC_WIRE_OWNER_RESOURCE_AND_SOURCE_IMAGE_REPORT_BINDINGS_ONLY",START:authorization.complete_durable_START,original:plan.original,complete_manifest:plan.complete_manifest,complete_plan:E.sourceProfile.complete_global_plan,complete_source_profile:E.sourceProfilePin,complete_population:totals,complete_case_results:caseResults,complete_profile_results:profiles,complete_actual_source_image_context:image,complete_native_eight_phase_and_custody_review:nativeFinalReview,complete_application_source_review:sourceReview,complete_reference_restoration_review:restorationReview,complete_original16_master_review:original16Review,complete_original96_master_review:masterReview,complete_saved_prior32_scope:{complete_prior_publication:E.sourceProfile.complete_prior_finite32_publication,complete_independent_result:plan.complete_prior_finite32.complete_independent_result,complete_terminal:plan.complete_prior_finite32.complete_terminal,case_results_reused:32,original_case_members_reused:224,original_case_bytes_reused:inheritedBytes,original_case_payload_rereads:0,prior_math_or_wire_reexecutions:0,old_result_HOLD_and_false_flags_preserved:true,ten_original_negative_controls_preserved:true},complete_original_receipts:readReceipts,complete_fresh_segment_original_receipts:readReceipts.slice(49),complete_original_byte_coverage:{originals:1071,bytes:231463063,parts:1301,new_whole_originals:798,new_whole_original_bytes:state.original_bytes_read-46160600,borrowed_old_checkpoint_originals:49,borrowed_old_checkpoint_bytes:46160600,inherited_case_members:224,inherited_case_bytes:inheritedBytes,oversized_original_whole_file_buffers_forbidden:true,oversized_members_streamed_only:[827,841],maximum_original_part_bytes:675000,previous_finite_reference_and_aggregate_body_reads_repeated_for_full_global_context:[815,713,775],actual_JS_heap_peak_measured:false},complete_state:state,complete_publications:reports.slice(),source_and_image_report_binding_complete:true,private_Owner_memory_qualified:false,actual_ELF_binary_bytes_received:false,unselected_native_custody_payloads_received:false,historical_private_environment_reopened:false,full14_or_is_view_storage_hex_qualified:false,original14_qualified:false,whole_PyTorch_rewrite_complete:false,global_qualification:"HOLD",overall_scope:"All96 public12 cases and saved public Owner lifecycle plus the selected1071 original source/image/resource/reference/outer-process report evidence. Complete private Owner, unselected binary/custody bodies, full14 and full rewrite remain outside this qualification.",native_Python_or_Torch_executed:false,original_job_log_or_ZIP_read:false,original_compressed_streams_redecoded:false,checks:S.completed_stage_checks+startChecks()-checksBefore,complete_segmented_recovery:{old_failed_execution:S.old_failed_execution,old_failed_return:S.old_failed_return,old_scope_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_uncheckpointed37_not_claimed_semantic:true,borrowed_native_context49:true,bridge_original_rereads:S.bridge_receipts,previous_stage_completion:authorization.previous_terminal,old_executor_restarted:false,one_original_case_per_stage:true}};
 const raw=canon(safe(result));io.capture("complete-recovered-global-result-before-publication",{complete_raw:raw,expected:{blob_sha:git(raw),...U.identity(raw)}});need(U.identity(raw).bytes<=MAX_RESULT,"unchanged complete final global report limit");S.final_result_pin=await publish("complete-recovered-global-result",result);S.phase="done";
}
else need(false,"one exact next resumable semantic stage");
Object.assign(S,{readAt,master,outer,image,sourceReview,nativeFinalReview,restorationReview,original16Review,masterReview});S.completed_stage_checks+=startChecks()-checksBefore;
return{schema:"heptatorch.main3908.global1071.one-semantic-stage-return.v1",phase_completed:phase,next_phase:S.phase,complete_new_publications:reports.slice(beforeReports),complete_state:S,complete_final_result:result,global_qualification:"HOLD",old_executor_restarted:false,native_or_Torch_executed:false};
}