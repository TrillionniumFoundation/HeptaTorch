async function reviewF64Reference829Independent(inputRaw,readBlobRaw,U,G){
"use strict";
const I=JSON.parse(inputRaw),checks=[],reads=[],sources={},raw={},pin={};
function need(v,label,detail){checks.push({label,pass:!!v,detail:detail===undefined?null:detail});if(!v){const e=new Error("F64 reference829 independent: "+label);e.complete_checks=checks;e.complete_source_read_roster=reads;throw e;}}
function eq(a,b){if(Object.is(a,b))return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&eq(a[k],b[k]));}
function ident(p){return{bytes:p.bytes,sha256:p.sha256};}
function samePin(a,b){return!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
function actualPin(text){return{blob_sha:G(text,U),...U.identity(text)};}
function stripped(v,names){const copy={...v};for(const k of names)delete copy[k];return copy;}
const roles=["ready","roster","binder","input","derivation","pending_reviewer","pending_review_input","pending_review_result","replay","replay_input","fresh","production_manifest","actual_receipt829","W8_ready","W8_terminal","W8_roster","before_parent_plan","before_preparation","before_profile","before_loader","before_pending","before_durable_io","before_production_roster","after_plan","after_profile","after_loader","after_pending","lossless","identity","git","executor","guard_ready","guard_publication","author_readme"];
need(I.schema==="heptatorch.finite-F64.reference829-independent-input.v1"&&I.source_only===true&&I.original_payload_reads_allowed===false&&I.actual_execution_allowed===false,"fixed SOURCE-only independent input");
need(I.source_count===34&&eq(I.complete_sources.map(r=>r.role),roles),"exact fixed34 source/metadata roles");
const results=await Promise.allSettled(I.complete_sources.map(async row=>{need(row.pin&&/^[0-9a-f]{40}$/.test(row.pin.blob_sha)&&Number.isSafeInteger(row.pin.bytes)&&row.pin.bytes>=0&&row.pin.bytes<=2097152&&/^[0-9a-f]{64}$/.test(row.pin.sha256),"bounded fixed SOURCE pin "+row.role);return readBlobRaw(row.pin.blob_sha);}));
for(let i=0;i<results.length;i++){const r=results[i],row=I.complete_sources[i];need(r.status==="fulfilled","whole callback returned "+row.role,r.status==="rejected"?String(r.reason):null);need(typeof r.value==="string"&&samePin(actualPin(r.value),row.pin),"whole bytes/SHA256/Git identity "+row.role);sources[row.role]={pin:row.pin,raw:r.value};raw[row.role]=r.value;pin[row.role]=row.pin;reads.push({ordinal:i,role:row.role,...row.pin});}
const parseJSON=new Function(raw.lossless)(),doc=role=>parseJSON(raw[role]).value;
const R=doc("ready"),roster=doc("roster"),B=doc("input"),D=doc("derivation"),M=doc("production_manifest"),old=doc("before_parent_plan"),next=doc("after_plan"),oldProfile=doc("before_profile"),profile=doc("after_profile"),pending=doc("after_pending"),r829=doc("actual_receipt829"),W=doc("W8_ready"),T=doc("W8_terminal"),WR=doc("W8_roster"),guard=doc("guard_ready"),publication=doc("guard_publication"),PR=doc("pending_review_result"),PI=doc("pending_review_input"),fresh=doc("fresh");
need(R.schema==="heptatorch.main3908.finite-F64.reference829.complete-SOURCE-ready.v1"&&R.status==="SOURCE_READY_REAL_REFERENCE829_BOUND_ACTUAL_AUTHORIZATION_PENDING","author exact final SOURCE Ready");
need(samePin(R.complete_roster,pin.roster)&&roster.count===19&&roster.complete_files.length===19&&new Set(roster.complete_files.map(p=>p.path)).size===19,"complete19 author roster");
for(const row of roster.complete_files){const source=Object.values(sources).find(x=>samePin(x.pin,row));need(!!source,"every declared final publication body is wholly present "+row.path);}
need(roster.bytes===roster.complete_files.reduce((n,p)=>n+p.bytes,0)&&roster.production_files===6&&roster.evidence_and_complete_beforeimages===13,"all roster population/byte totals");
need(R.counts.layer2_production_files===6&&R.counts.changed_existing_files===4&&R.counts.new_SOURCE_only_files===2&&R.counts.final_local_files===13,"six narrow production paths; thirteen total local files");
need(publication.status==="PUBLISHED_GUARD_LAYER1_ALL36_PATHS_VERIFIED"&&publication.commit===I.parent_guard_publication&&publication.commit==="8d721a23ce1efc2bbaa2d08b22edba4f3259ad9e"&&samePin(publication.author_Ready,pin.guard_ready),"real completed guard publication is separate from original SOURCE ancestry");
need(samePin(R.complete_parent_guard_ready,pin.guard_ready)&&samePin(B.complete_guard_layer_ready,pin.guard_ready)&&eq(M.complete_guard_layer_local_production,guard.complete_final_production),"whole guard lineage is exact");
need(samePin(R.complete_guard_layer_IO,pin.before_durable_io)&&raw.before_durable_io.includes('name.startsWith("main3908-finite-F64:")')&&!raw.before_durable_io.includes('name.startsWith("main3908-finite-F32:")'),"published own F64 guard unchanged");
need(eq(B.complete_guard_layer_production,guard.complete_final_production)&&B.reference_receipt_publication===I.actual_W8_metadata_publication&&I.actual_W8_metadata_publication==="da9473ca89701e3a544d6c9527ec5feb6ab2c66c","guard and real W8 publication inputs fixed");
need(B.complete_inputs.length===11&&new Set(B.complete_inputs.map(x=>x.role)).size===11,"exact11 binder inputs");
const bindingRoles={parent_plan:"before_parent_plan",preparation:"before_preparation",profile:"before_profile",loader:"before_loader",pending:"before_pending",durable_io:"before_durable_io",production_roster:"before_production_roster",reference_receipt:"actual_receipt829",W8_ready:"W8_ready",W8_terminal:"W8_terminal",W8_roster:"W8_roster"};
for(const row of B.complete_inputs)need(samePin(row.pin,pin[bindingRoles[row.role]]),"binder complete source identity "+row.role);
need(old.complete_originals.length===227&&next.complete_originals.length===227&&old.complete_cases.length===32&&next.complete_cases.length===32,"whole original227 and32 maps retained");
need(old.reference_receipt_ready===false&&eq(old.missing_original_receipt_ordinals,[829])&&old.required_reference_receipt.saved_whole_receipt===null&&old.required_reference_receipt.receipt_publication===null,"historical missing829 state remains exact beforeimage");
need(next.reference_receipt_ready===true&&eq(next.missing_original_receipt_ordinals,[]),"only actual saved829 metadata closes finite receipt gap");
need(eq(next.complete_cases,old.complete_cases),"all32 complete original case maps byte-value preserved");
const allowedPlanKeys=["complete_originals","reference_receipt_ready","required_reference_receipt","missing_original_receipt_ordinals","reference_receipt_source_binding"];
need(eq(stripped(old,allowedPlanKeys),stripped(next,allowedPlanKeys)),"all remaining complete plan keys and values unchanged");
const expectedReq={...old.required_reference_receipt,saved_whole_receipt:{blob_sha:pin.actual_receipt829.blob_sha,bytes:pin.actual_receipt829.bytes,sha256:pin.actual_receipt829.sha256},receipt_publication:I.actual_W8_metadata_publication};
need(eq(next.required_reference_receipt,expectedReq),"entire required829 record changes only saved receipt/publication");
const canonicalReceiptPin={blob_sha:pin.actual_receipt829.blob_sha,bytes:pin.actual_receipt829.bytes,sha256:pin.actual_receipt829.sha256};
need(samePin(next.required_reference_receipt.saved_whole_receipt,canonicalReceiptPin),"exact saved829 pin");
let n829=0,totalBytes=0;
for(let i=0;i<old.complete_originals.length;i++){const a=old.complete_originals[i],b=next.complete_originals[i],ord=a.complete_original.ordinal;need(ord===b.complete_original.ordinal,"original order "+i);totalBytes+=a.complete_original.complete_identity.bytes;if(ord===829){n829++;need(a.saved_whole_receipt===null&&eq(stripped(a,["saved_whole_receipt"]),stripped(b,["saved_whole_receipt"]))&&samePin(b.saved_whole_receipt,canonicalReceiptPin),"only829 receipt pointer changes; complete row retained");}else need(eq(a,b),"whole original row unchanged "+ord);}
need(n829===1&&totalBytes===26353648&&next.complete_original_bytes===totalBytes,"unique829; exact26353648 original byte total");
const originalCaseOrder=Array.from({length:16},(_,i)=>16+i).concat(Array.from({length:16},(_,i)=>48+i));
need(eq(next.complete_cases.map(x=>x.ordinal),originalCaseOrder)&&next.complete_cases.every(x=>x.original_file_ordinals.length===7),"exact original side/case order and224 case members");
need(eq(next.complete_originals.slice(-3).map(x=>x.complete_original.ordinal),[744,806,829]),"both native aggregates and original reference remain exact dependencies");
need(eq(next.expected_population,{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25488})&&next.original_negative_controls_per_side===5,"original finite counts and five negative control classes per side");
need(next.source_checks===1215&&eq(next.complete_source_read_roster,old.complete_source_read_roster),"historical1215 checks/read roster not reclassified");
need(next.execution_enabled===false&&next.actual_execution_start===null&&next.actual_native_source_and_image_bound===false&&next.global_qualification==="HOLD"&&next.actual_member_reads===0&&next.actual_comparisons===0&&next.actual_native_or_Torch_execution===false,"new plan has no execution grant or numerical/image qualification");

const requiredPin={blob_sha:pin.actual_receipt829.blob_sha,bytes:pin.actual_receipt829.bytes,sha256:pin.actual_receipt829.sha256};
need(eq(stripped(profile,["finite_plan","reference_receipt_ready","required_reference_receipt","missing_original_receipt_ordinals","pending_boundary"]),stripped(oldProfile,["finite_plan","reference_receipt_ready","required_reference_receipt","missing_original_receipt_ordinals","pending_boundary"])),"all other profile fields and policy retained");
need(samePin(profile.finite_plan,pin.after_plan)&&profile.reference_receipt_ready===true&&eq(profile.required_reference_receipt,next.required_reference_receipt)&&eq(profile.missing_original_receipt_ordinals,[]),"profile exact full successor plan and829 receipt");
need(eq(profile.complete_sources,oldProfile.complete_sources)&&Object.keys(profile.complete_sources).length===13&&eq(profile.execution_policy,oldProfile.execution_policy)&&eq(profile.limits,oldProfile.limits),"all13 runtime modules and exact original policy/limits unchanged");
need(samePin(profile.complete_sources.durable_io,pin.before_durable_io)&&samePin(profile.complete_sources.executor,pin.executor),"unchanged owned IO and executor full identities");
need(profile.execution_enabled===false&&profile.actual_START===null&&profile.global_qualification==="HOLD"&&profile.actual_native_source_and_image_bound===false&&profile.pending_boundary.includes("new explicit Root GO")&&profile.pending_boundary.includes("durable START"),"profile stays disabled and requires fresh authority");
const oldInput=doc("before_pending");
need(eq(stripped(pending,["source_profile"]),stripped(oldInput,["source_profile"]))&&eq(pending.source_profile,ident(pin.after_profile)),"pending input changes only complete profile identity");
need(pending.execute_actual_saved_original_bytes===false&&pending.execution_id===null&&pending.execution_start===null&&pending.prior_execution===null&&eq(pending.complete_prior_case_results,[]),"inactive pending input has no START/GO/prior/result");
need(D.complete_forward_and_reverse_edits.length===12&&D.source_checks===512&&D.original_receipt_predicate_checks===69,"fixed complete12-edit proof and declared original69 predicates");
const editProofs=[];
for(const role of ["plan","profile","loader","pending"]){
 const beforeRole=role==="plan"?"before_parent_plan":"before_"+role,afterRole="after_"+role,steps=D.complete_forward_and_reverse_edits.filter(e=>e.role===role);
 need(steps.length===(role==="plan"||role==="profile"?5:1),"exact declared edit count "+role);
 let forward=raw[beforeRole];
 for(const step of steps){
  need(samePin(actualPin(forward),step.complete_before),"complete forward before "+step.label);
  need(forward.slice(step.character_offset,step.character_offset+step.before_fragment.length)===step.before_fragment&&U.identity(forward.slice(0,step.character_offset)).bytes===step.byte_offset,"original whole coordinate "+step.label);
  forward=forward.slice(0,step.character_offset)+step.after_fragment+forward.slice(step.character_offset+step.before_fragment.length);
  need(samePin(actualPin(forward),step.complete_after),"complete forward after "+step.label);
 }
 need(forward===raw[afterRole],"entire final generated bytes "+role);
 let reverse=raw[afterRole];
 for(const step of steps.slice().reverse()){
  need(samePin(actualPin(reverse),step.complete_after)&&reverse.slice(step.character_offset,step.character_offset+step.after_fragment.length)===step.after_fragment,"complete reverse after "+step.label);
  reverse=reverse.slice(0,step.character_offset)+step.before_fragment+reverse.slice(step.character_offset+step.after_fragment.length);
  need(samePin(actualPin(reverse),step.complete_before),"complete reverse before "+step.label);
 }
 need(reverse===raw[beforeRole],"entire original beforeimage restored "+role);
 editProofs.push({role,complete_before:pin[beforeRole],complete_after:pin[afterRole],edit_count:steps.length,full_forward_and_reverse_equal:true});
}
const namespace=B.namespace;
const expectedLoaderBefore=JSON.stringify({path:namespace+"/source-profile.json",blob_sha:pin.before_profile.blob_sha,bytes:pin.before_profile.bytes,sha256:pin.before_profile.sha256});
const expectedLoaderAfter=JSON.stringify({path:namespace+"/source-profile.json",blob_sha:pin.after_profile.blob_sha,bytes:pin.after_profile.bytes,sha256:pin.after_profile.sha256});
need(raw.before_loader.split(expectedLoaderBefore).length===2&&raw.before_loader.replace(expectedLoaderBefore,expectedLoaderAfter)===raw.after_loader,"loader JS is byte-identical outside one exact whole-profile pin");
need(raw.after_loader.indexOf('if(I.execute_actual_saved_original_bytes===true)')<raw.after_loader.indexOf('actualIO=factory(raw.durable_io')&&raw.after_loader.includes('else need(io.authorization===undefined||io.authorization===null,"pending source input has no execution grant")'),"durable IO factory is reachable only under explicit actual flag");
need(M.complete_layer2_production.length===6&&M.complete_final_local_production.length===13&&eq(M.complete_guard_layer_local_production,guard.complete_final_production),"complete production successor manifest exact populations");
const afterByPath=new Map(R.complete_layer2_production.map(p=>[p.path,p]));
for(const p of guard.complete_final_production){const got=M.complete_final_local_production.find(x=>x.path===p.path),wanted=afterByPath.get(p.path)||p;need(samePin(got,wanted),"whole existing production retained or exact declared replacement "+p.path);}
for(const row of M.complete_layer2_production){need(row.path.startsWith(namespace+"/")&&samePin(row,afterByPath.get(row.path))&&roster.complete_files.some(x=>x.kind==="production"&&x.path===row.path&&samePin(x,row)),"all six source production pins close "+row.path);}
need(M.original_numeric_runtime_JS_edits_in_this_layer===0&&M.layer2_changed_existing_paths===4&&M.layer2_new_SOURCE_only_paths===2,"no mathematical or numeric-runtime body changed");
const receiptStart=raw.before_preparation.indexOf("const referenceReceived=I.reference_receipt!==null;");
const receiptEnd=raw.before_preparation.indexOf("\nconst archive=new Map",receiptStart);
need(receiptStart>=0&&receiptEnd>receiptStart,"complete original preparation receipt block boundaries");
const receiptBlock=raw.before_preparation.slice(receiptStart,receiptEnd);
need(eq(U.identity(receiptBlock),{bytes:2723,sha256:"fe9591517b7b23c9d3171764c5413431fa85d8a8194725929e7a3808ea057de0"})&&raw.binder.split(receiptBlock).length===2,"original2723 receipt block is whole and uniquely verbatim in binder");
need(D.complete_original_receipt_predicate.raw===receiptBlock&&samePin(D.complete_original_receipt_predicate.source,pin.before_preparation)&&D.complete_original_receipt_predicate.character_start===receiptStart&&D.complete_original_receipt_predicate.character_end_exclusive===receiptEnd,"complete original receipt source/coordinates bound");
const expected829=old.complete_originals.find(x=>x.complete_original.ordinal===829).complete_original;
const receiptChecks=[];
function receiptNeed(v,label){receiptChecks.push({label,passed:!!v});need(v,"original receipt predicate: "+label);}
const receiptI={reference_receipt:{raw:raw.actual_receipt829,pin:requiredPin},reference_receipt_publication:I.actual_W8_metadata_publication};
const receiptDoc=name=>{need(name==="reference_receipt","isolated original receipt doc scope");return r829;};
const receiptFn=new Function("I","P","need","doc","eq","id",receiptBlock+"\nreturn {referenceReceived,referencePin,referencePublication};");
const evaluatedReceipt=receiptFn(receiptI,{complete_files:{829:expected829}},receiptNeed,receiptDoc,eq,ident);
need(receiptChecks.length===68&&D.original_receipt_predicate_checks===receiptChecks.length+1,"68 original predicate calls plus whole-input identity admission equals declared69");
need(evaluatedReceipt.referenceReceived===true&&samePin(evaluatedReceipt.referencePin,requiredPin)&&evaluatedReceipt.referencePublication===I.actual_W8_metadata_publication,"unchanged original receipt predicate accepts only the complete fixed saved metadata");
need(eq(r829.complete_original_identity,I.expected_whole_original_reference_identity)&&r829.ordinal===829&&r829.original_mode===expected829.original_mode&&r829.path===expected829.path,"exact original reference byte/mode/path identity without reading its payload");
need(Object.keys(r829.original_physical).length===7&&eq(r829.original_physical,expected829.original_physical),"entire seven-field original physical record unchanged");
for(const key of Object.keys(expected829.original_physical))need(eq(r829.original_physical[key],expected829.original_physical[key]),"lossless original physical field "+key);
need(r829.original_physical.st_ctime_ns.exact_integer==="1797718206031175406"&&r829.original_physical.st_mtime_ns.exact_integer==="1797718206031175406","both unsafe timestamp lexemes retained exactly");
need(eq(r829.complete_parts.map(p=>p.ordinal),I.expected_original_parts)&&eq(I.expected_original_parts,[940,941,942,943]),"all four exact original part ordinals");
let end=0;for(let i=0;i<r829.complete_parts.length;i++){
 const p=r829.complete_parts[i],want=expected829.complete_parts[i];
 need(p.start===end&&p.end_exclusive===p.start+p.raw_identity.bytes&&p.file_ordinal===829&&p.part_index===i&&p.window===8,"contiguous original829 part metadata "+i);
 for(const key of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(eq(p[key],want[key]),"exact original part field "+i+"/"+key);
 need(p.raw_identity.bytes<=675000&&p.complete_canonical_base64_blob.bytes<=900000&&p.complete_canonical_base64_blob.bytes===4*Math.ceil(p.raw_identity.bytes/3),"unchanged raw/base64 part bounds "+i);
 end=p.end_exclusive;
}
need(end===r829.complete_original_identity.bytes&&end===2431594,"whole original829 EOF expected bytes, metadata only");

need(W.schema==="heptatorch.main3908.fixed1071.complete-actual-window-ready.v1"&&W.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&W.window===8,"whole W8 original byte-ready schema/status");
need(W.original_run===50555634386&&W.original_job===155998393470&&W.original_attempt===1&&W.original_head==="a7453c6b8938297a9565c2a8e888c967635c18e2","fixed actual W8 producer tuple");
need(W.ready_publication_path===B.W8_ready_path&&samePin(W.complete_terminal,pin.W8_terminal)&&samePin(W.complete_roster,pin.W8_roster),"entire Ready terminal/roster links");
need(T.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&T.status===W.status&&T.window===8&&T.original_part_count===22&&T.finished_whole_file_count===3,"whole W8 terminal original22 parts and3 finished files");
need(eq(W.complete_finished_whole_file_receipts,T.complete_finished_files)&&eq(W.complete_original_official_pins,T.complete_official_originals),"all complete Ready/terminal file and official records agree");
need(W.full1071_received===false&&W.full_application_qualified===false&&W.native_Torch_or_numerical_semantics_executed===false&&T.originalZIP_or_TAR_redecoded===false&&T.native_or_Torch_executed===false&&T.numerical_semantics_checked===false&&T.full_application_qualified===false,"W8 transport success never promoted application/source-image/numerical qualification");
need(WR.schema==="heptatorch.main3908.fixed1071.complete-window-publication-roster.v1"&&WR.window===8&&WR.count===57&&WR.complete_files.length===57&&new Set(WR.complete_files.map(p=>p.path)).size===57,"entire unique57 W8 publication roster");
for(const [path,p] of [[B.reference_receipt_path,requiredPin],[B.W8_terminal_path,pin.W8_terminal]]){const rows=WR.complete_files.filter(x=>x.path===path);need(rows.length===1&&samePin(rows[0],p),"exact full published metadata path "+path);}
const announced=W.complete_finished_whole_file_receipts.filter(x=>x.ordinal===829);
need(announced.length===1&&announced[0].path===r829.path&&announced[0].kind===r829.kind&&eq(announced[0].complete_original_identity,r829.complete_original_identity)&&samePin(announced[0].complete_receipt,requiredPin)&&announced[0].complete_receipt.complete_remote_readback_verified===true,"published complete829 receipt is exact original whole-file result");
for(const part of r829.complete_parts){const rows=WR.complete_files.filter(x=>x.blob_sha===part.complete_canonical_base64_blob.blob_sha);need(rows.length===1&&samePin(rows[0],part.complete_canonical_base64_blob),"saved canonical part locator belongs to exact W8 publication "+part.ordinal);}
const binding=next.reference_receipt_source_binding;
need(binding.schema==="heptatorch.main3908.finite-F64.reference829.SOURCE-binding.v1"&&binding.status==="PASS_COMPLETE_SAVED_REFERENCE829_METADATA_ONLY"&&samePin(binding.complete_parent_plan,pin.before_parent_plan)&&samePin(binding.complete_actual_byte_receipt,requiredPin)&&binding.complete_receipt_publication===I.actual_W8_metadata_publication,"new provenance binds exact parent and real complete829 metadata");
need(samePin(binding.complete_W8_ready,pin.W8_ready)&&samePin(binding.complete_W8_terminal,pin.W8_terminal)&&samePin(binding.complete_W8_publication_roster,pin.W8_roster)&&binding.original_receipt_predicate_checks===69&&binding.historical_parent_source_checks===1215,"new provenance names all complete W8 metadata and original count boundary");
need(binding.original_full_preparation_rerun===false&&binding.original_reference_bytes_read===false&&binding.original_case_bytes_read===false&&binding.numerical_comparison_executed===false&&binding.actual_START_created===false&&binding.global_qualification==="HOLD","binding is explicitly metadata-only, not a renewed original preparation");
need(PR.status==="PASS_REAL829_METADATA_BOUND_ACTUAL_AUTHORIZATION_STILL_PENDING"&&PR.source_checks===64&&PR.actual_original_payload_reads===0&&PR.actual_log_or_archive_reads===0&&PR.actual_claims===0&&PR.actual_STARTs===0&&PR.actual_native_or_Torch_calls===0,"complete saved author loader evidence has exact restricted scope");
need(PI.actual_execution_allowed===false&&PI.original_payload_reads_allowed===false&&PI.complete_loader_source_map.length===17,"fixed actual-loader SOURCE-only review capability");
const expectedSources=[{label:"fixed-finite-profile",pin:{path:namespace+"/source-profile.json",blob_sha:pin.after_profile.blob_sha,bytes:pin.after_profile.bytes,sha256:pin.after_profile.sha256}},...Object.keys(profile.complete_sources).map(name=>({label:"source/"+name,pin:profile.complete_sources[name]})),{label:"complete-227-file-plan",pin:profile.finite_plan},{label:"complete-original-application-contract",pin:profile.original_application_contract},{label:"complete-original-F64-fixture",pin:profile.original_fixture}];
need(expectedSources.length===17&&PR.complete_loader_source_calls.length===17&&PR.complete_loader_return.complete_source_read_roster.length===17,"all seventeen SOURCE capability associations are complete");
for(let i=0;i<17;i++){const expected=expectedSources[i],actual=PR.complete_loader_source_calls[i],record=PR.complete_loader_return.complete_source_read_roster[i];need(actual.label===expected.label&&samePin(actual.pin,expected.pin)&&record.label===expected.label&&samePin(record.pin,expected.pin)&&record.whole_body_verified===true,"fixed complete original loader SOURCE order "+i);need(PI.complete_loader_source_map.some(x=>samePin(x.pin,expected.pin)),"bounded SOURCE callback includes only declared input "+i);}
need(raw.pending_reviewer.includes('!("tools" in io)')&&raw.pending_reviewer.includes('!("state" in io)')&&raw.pending_reviewer.includes('allowed.get(p.blob_sha)')&&raw.pending_reviewer.includes('const result=await load(inputRaw,packet.pending_input,io);'),"saved full-loader SOURCE review uses fixed source-only capability with no tools/state");
need(raw.executor.indexOf("if(I.execute_actual_saved_original_bytes!==true)")<raw.executor.indexOf("await io.claim(")&&raw.executor.includes('authorization.status==="GO_FINITE_F64_ORIGINAL32_COMPARISON_ONLY"')&&raw.executor.includes('io.claim("main3908-finite-F64:"+I.execution_id)'),"original executor retains explicit finite authorization and source-owned claim frontier");
const ioAccess=[];
const forbiddenIO=new Proxy({}, {get(target,key){ioAccess.push(String(key));throw Error("SOURCE pending touched forbidden actual IO "+String(key));}});
const E={U,P:{valueEqual:eq,canonical:v=>JSON.stringify(v)},plan:next,sourceProfile:profile,sourceProfilePin:expectedSources[0].pin};
const execute=new Function(raw.executor+"\nreturn executeMain3908FiniteF64;")();
const independentlyPending=await execute(pending,null,forbiddenIO,E);
need(ioAccess.length===0,"real unchanged executor pending branch never touches actual IO");
need(eq(independentlyPending,PR.complete_loader_return.complete_result),"entire independent real-executor pending result equals saved complete loader result");
need(independentlyPending.status==="PENDING_EXPLICIT_ACTUAL_AUTHORIZATION"&&independentlyPending.actual_original_reads===0&&independentlyPending.actual_case_comparisons===0&&independentlyPending.actual_STARTs===0,"real pending result never reads or compares originals");
need(independentlyPending.actual_native_source_and_image_bound===false&&independentlyPending.global_qualification==="HOLD"&&eq(independentlyPending.complete_prior_case_results,[])&&eq(independentlyPending.missing_original_receipt_ordinals,[]),"only receipt availability changes; global and future grant remain HOLD");
need(fresh.status==="PASS_COMPLETE_SOURCE_REPLAY_REAL829_BOUND_ACTUAL_AUTHORIZATION_PENDING"&&fresh.derivation_checks===512&&fresh.pending_SOURCE_checks===64&&fresh.replay_checks===117&&fresh.original_receipt_predicate_checks===69&&fresh.complete_forward_and_reverse_edits===12,"saved whole author fresh claims bind the exact final results");
need(eq(fresh.complete_derivation_identity,ident(pin.derivation))&&eq(fresh.complete_pending_review_identity,ident(pin.pending_review_result))&&fresh.actual_original_payload_reads===0&&fresh.actual_STARTs===0&&fresh.old_full_preparation_reruns===0,"saved fresh whole identities and nonexecution scope retained");
need(raw.executor.includes('return{name:String(e.name||"Error"),message:String(e.message||e)')&&raw.before_durable_io.includes("function fullError"),"inherited Error-like exception behavior explicitly remains outside this narrow review qualification");

const inputKeys=["schema","source_profile","execute_actual_saved_original_bytes","execution_id","execution_start","prior_execution","complete_prior_case_results"];
need(eq(Object.keys(pending),inputKeys),"all seven exact input fields retained");
need(raw.executor.includes('need(plan.execution_enabled===false&&plan.profile==="f64step16"&&plan.global_qualification==="HOLD"')&&raw.after_loader.includes('profile.execution_enabled===false&&profile.actual_native_source_and_image_bound===false'),"plan/profile execution_enabled=false is required SOURCE state, not an unconditional actual rejection");
need(raw.executor.includes('need(starts===null,"new complete execution input has no reused START")')&&raw.executor.includes('startPin=await publish("START",start,1048576)')&&raw.executor.includes('startPin.existed_before===false&&startPin.creation_status==="CREATED_AND_VERIFIED"'),"original executor owns first START and rejects even byte-equal preexisting START");
need(raw.executor.indexOf('startPin=await publish("START"')<raw.executor.indexOf('actualInputPin=await publish("complete-actual-input"')&&raw.executor.indexOf('actualInputPin=await publish("complete-actual-input"')<raw.executor.indexOf('files=createFiles(')&&raw.executor.indexOf('files=createFiles(')<raw.executor.indexOf('files.readOriginal(829)'),"both complete durable START and actual input precede the first original829 payload read");
need(raw.executor.includes('const bare=canon(I),start=')&&raw.executor.includes('complete_actual_bare_input_identity:U.identity(bare)')&&raw.executor.includes('canon=v=>P.canonical(v)+"\\n"'),"START binds original P canonical bare input with newline");
need(raw.before_durable_io.includes('if(old!==undefined&&old!==null)return old;')&&raw.before_durable_io.includes('status:"CLAIMED_ONCE_IN_THIS_RUNTIME"')&&raw.before_durable_io.includes('global_guard_is_runtime_local:true'),"claim is runtime-local and cannot itself authorize a refreshed retry");
need(raw.before_durable_io.includes('creation_status:"PREEXISTING_VERIFIED"')&&raw.before_durable_io.includes('existed_before:true')&&raw.before_durable_io.includes('creation_status:"CREATED_AND_VERIFIED"'),"publication distinguishes existing bytes from a new fully read-back START");
const actualEntry={
source_only_interface_review:true,actual_called:false,
loader:{whole_source:pin.after_loader,entry:"loadMain3908FiniteF64(inputRaw,inputPin,io)",input_identity:"whole original inputRaw bytes/SHA256/Git identity; fixed profile bound by content",readSource:"io.readSource(pin,label), fixed17 complete SOURCE inputs, max2MiB each"},
source_plan_false_meaning:"Both loader and executor REQUIRE execution_enabled=false as the frozen SOURCE-owned state. A separately authorized actual input flag plus io.authorization permits finite actual work; the SOURCE plan/profile themselves must not be flipped to true.",
first_actual_input_required:{
schema:"heptatorch.main3908.original48.finite-F64-execution-input.v1",
source_profile:ident(pin.after_profile),
execute_actual_saved_original_bytes:true,
execution_id:"new unique string matching /^[a-z0-9][a-z0-9._-]{0,95}$/",
execution_start:null,prior_execution:null,complete_prior_case_results:[]
},
authorization_passed_at:"io.authorization, separate from inputRaw",
exact_authorization_fields:{
status:"GO_FINITE_F64_ORIGINAL32_COMPARISON_ONLY",
source_profile:ident(pin.after_profile),
case_ordinals:originalCaseOrder,
native_or_Torch_execution_allowed:false,
original_log_or_archive_reads_allowed:false,
global_qualification_allowed:false
},
actual_IO_capabilities:{tools:["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"],state:["synchronous get(key)","synchronous set(key,value)"],namespace:'"main3908-finite-F64/"+I.execution_id',claim:'"main3908-finite-F64:"+I.execution_id',claim_return_must_be:null,full_IO_source:pin.before_durable_io},
first_START:{
creator:"unchanged executeMain3908FiniteF64; caller must leave execution_start null and must not pre-publish this START",
schema:"heptatorch.main3908.original48.finite-F64-durable-START.v1",
status:"STARTED",
binds:"complete authorization, exact source profile/plan, original tuple/manifest, complete32 case order, empty prior cases and U.identity(P.canonical(I)+newline)",
publication_label:"START",max_bytes:1048576,
requires_whole_remote_readback:true,requires_existed_before:false,requires_creation_status:"CREATED_AND_VERIFIED",
preexisting_identical_Git_blob:"rejected by executor before any original read",
next_step:"publish complete-actual-input with execution_start set to the new START pin, then createFiles permit, then readOriginal(829)"
},
scope:{only_finite32_public12_wire_and_lifecycle:true,global_qualification:"HOLD",source_image_private_environment_not_qualified:true,original_IO_Error_like_throw_assumptions_unchanged:true,unknown_or_refreshed_execution_requires_separate_readonly_recovery:true}
};
return{
schema:"heptatorch.finite-F64.reference829-independent-review.v1",
status:"PASS_INDEPENDENT_COMPLETE_REFERENCE829_SOURCE_BINDING_AND_REAL_EXECUTOR_PENDING_ONLY",
complete_author_Ready:pin.ready,complete_author_roster:pin.roster,
complete_guard_publication:pin.guard_publication,parent_guard_commit:I.parent_guard_publication,
complete_source_read_roster:reads,complete_source_reads:reads.length,complete_source_bytes:reads.reduce((n,p)=>n+p.bytes,0),
source_checks:checks.length,complete_checks:checks,
complete_four_file_forward_reverse:editProofs,
complete_original_receipt_predicate:{source:pin.before_preparation,character_start:receiptStart,character_end_exclusive:receiptEnd,...U.identity(receiptBlock),raw:receiptBlock},
complete_original_receipt_predicate_evaluation:{predicate_calls:receiptChecks.length,complete_input_identity_checked:true,equivalent_original_total:receiptChecks.length+1,checks:receiptChecks,complete_result:evaluatedReceipt},
complete_reference_receipt_metadata:pin.actual_receipt829,
complete_W8_metadata:[pin.W8_ready,pin.W8_terminal,pin.W8_roster],
complete_original_reference_identity:r829.complete_original_identity,
complete_original_physical:r829.original_physical,
complete_original_four_part_metadata:r829.complete_parts,
complete_new_source_binding:binding,
complete_new_production:R.complete_layer2_production,
independent_pending_execution:{original_executor:pin.executor,actual_IO_accesses:ioAccess,complete_result:independentlyPending,saved_complete_loader_result_exact:true,full_loader_was_not_reexecuted_here:true},
actual_entry_interface:actualEntry,
inherited_scope_not_newly_qualified:{Error_like_throw_assumption_unchanged:true,claim_is_runtime_local_not_a_cross_runtime_lock:true,original_five_numeric_controls_not_reexecuted:true,all_original_reference_mathematics_unchecked:true},
scope:{SOURCE_only:true,production_changed_by_peer:false,old_full_preparation_reruns:0,actual_payload_reads:0,original_job_logs_or_archive_reads:0,actual_claims:0,actual_STARTs:0,actual_comparisons:0,native_or_Torch_calls:0,refs_written:false,global_qualification:"HOLD"}
};
}
