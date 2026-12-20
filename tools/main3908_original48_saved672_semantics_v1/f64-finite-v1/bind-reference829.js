function bindMain3908FiniteF64Reference829Source(I,U,parseJSON,git){
"use strict";
const checks=[],reads=[],edits=[],files=[];
function need(v,m){checks.push({label:m,passed:!!v});if(!v)throw Error("F64 reference829 SOURCE binding: "+m);}
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function pin(raw){return{blob_sha:git(raw),...U.identity(raw)};}
function samePin(a,b){return a&&b&&a.blob_sha===b.blob_sha&&eq(id(a),id(b));}
function read(n){const d=I[n],expected=I.complete_inputs.find(r=>r.role===n);need(d&&expected&&typeof d.raw==="string"&&samePin(d.pin,expected.pin)&&samePin(pin(d.raw),d.pin),"complete fixed SOURCE/metadata input "+n);reads.push({role:n,...expected.pin});return d.raw;}
function doc(n){return parseJSON(read(n)).value;}
function json(v){return JSON.stringify(v,null,2)+"\n";}
function clone(v){return parseJSON(JSON.stringify(v)).value;}
function field(k,v){return JSON.stringify({[k]:v},null,2).split("\n").slice(1,-1).join("\n");}
function change(role,path,before,oldFragment,newFragment,label){
 const at=before.indexOf(oldFragment);
 need(oldFragment.length>0&&at>=0&&before.indexOf(oldFragment,at+oldFragment.length)<0,"one exact fragment: "+label);
 const after=before.slice(0,at)+newFragment+before.slice(at+oldFragment.length);
 need(after.slice(0,at)+oldFragment+after.slice(at+newFragment.length)===before,"complete reverse: "+label);
 edits.push({role,path,label,character_offset:at,byte_offset:U.identity(before.slice(0,at)).bytes,before_fragment:oldFragment,after_fragment:newFragment,complete_before:pin(before),complete_after:pin(after),forward_exact:true,reverse_exact:true});
 return after;
}
function output(role,path,raw){const row={role,path,...pin(raw),raw};files.push(row);return row;}
need(I.schema==="heptatorch.main3908.finite-F64.reference829-binding.fixed-input.v1","exact receipt follow-up schema");
need(I.namespace==="tools/main3908_original48_saved672_semantics_v1/f64-finite-v1","F64-owned namespace");
need(I.parent_source_publication==="e66fe439d6ddb4d38083734fe1806fce3c4ed0ce"&&I.complete_guard_layer_ready.blob_sha==="5838e20e406c8aaab0a86864c93e28f40678b93e","fixed original F64 and separate guard layer");
need(I.reference_receipt_publication==="da9473ca89701e3a544d6c9527ec5feb6ab2c66c","real Root-published W8 metadata commit");
need(I.execute_actual_saved_original_bytes===false&&I.actual_START===null&&I.global_qualification==="HOLD"&&I.original_case_or_reference_payload_reads_allowed===false&&I.actual_loader_or_IO_claim_allowed===false,"SOURCE-only binding has no execution authority");
need(I.complete_inputs.length===11&&new Set(I.complete_inputs.map(r=>r.role)).size===11,"eleven exact whole SOURCE/receipt metadata inputs");
const parentRaw=read("parent_plan"),parent=parseJSON(parentRaw).value,profileRaw=read("profile"),profile=parseJSON(profileRaw).value,loaderRaw=read("loader"),pendingRaw=read("pending"),pending=parseJSON(pendingRaw).value;
const preparationRaw=read("preparation"),roster=doc("production_roster"),durableRaw=read("durable_io"),W=doc("W8_ready"),terminal=doc("W8_terminal"),w8Roster=doc("W8_roster");
need(parent.schema==="heptatorch.main3908.original48.finite-F64-source-plan.v1"&&parent.status==="SOURCE_READY_ACTUAL_COMPARISON_PENDING"&&parent.profile==="f64step16","exact frozen F64 plan shape");
need(parent.execution_enabled===false&&parent.actual_execution_start===null&&parent.actual_native_source_and_image_bound===false&&parent.global_qualification==="HOLD","parent remains source-only and globally unqualified");
need(parent.reference_receipt_ready===false&&eq(parent.missing_original_receipt_ordinals,[829])&&parent.required_reference_receipt.saved_whole_receipt===null&&parent.required_reference_receipt.receipt_publication===null,"old reference829 absence preserved as beforeimage");
need(parent.complete_cases.length===32&&parent.complete_originals.length===227&&parent.complete_original_bytes===26353648&&parent.source_checks===1215,"complete historical 32-case/227-original parent with its original 1215 SOURCE checks");
need(parent.original.run_id===50545500536&&parent.original.job_id===155962646572&&parent.original.head==="d55c09edd8c77e1924d14a832266094072d8769e"&&parent.original_artifact_id===17332949059,"original native producer and artifact identities unchanged");
need(eq(parent.expected_population,{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25488})&&parent.original_negative_controls_per_side===5,"original finite population and five refusal classes per side");
need(json(parent)===parentRaw&&json(profile)===profileRaw,"complete lossless parsed parents reproduce all original bytes");
need(samePin(profile.finite_plan,I.parent_plan.pin)&&profile.reference_receipt_ready===false&&eq(profile.required_reference_receipt,parent.required_reference_receipt)&&eq(profile.missing_original_receipt_ordinals,[829]),"layer1 profile still names complete historical plan");
need(profile.execution_enabled===false&&profile.actual_START===null&&profile.global_qualification==="HOLD","profile has no actual grant");
need(samePin(profile.complete_sources.durable_io,I.durable_io.pin)&&profile.complete_sources.durable_io.path===I.namespace+"/durable-io.js"&&durableRaw.includes('name.startsWith("main3908-finite-F64:")')&&!durableRaw.includes('name.startsWith("main3908-finite-F32:")'),"exact layer1 F64-owned claim guard is retained");
const referenceRows=parent.complete_originals.filter(r=>r.complete_original.ordinal===829);
need(referenceRows.length===1&&referenceRows[0].role==="fixed-reference-mathematics"&&referenceRows[0].saved_whole_receipt===null&&referenceRows[0].original_body_read_here===false,"single complete parent reference metadata row");
const referenceRow=referenceRows[0];
const P={complete_files:{829:referenceRow.complete_original}};
const receiptStart=preparationRaw.indexOf("const referenceReceived=I.reference_receipt!==null;"),receiptEnd=preparationRaw.indexOf("\nconst archive=new Map",receiptStart);
need(receiptStart>=0&&receiptEnd>receiptStart,"complete original receipt predicate boundaries");
const originalReceiptBlock=preparationRaw.slice(receiptStart,receiptEnd);
need(eq(U.identity(originalReceiptBlock),{bytes:2723,sha256:"fe9591517b7b23c9d3171764c5413431fa85d8a8194725929e7a3808ea057de0"}),"original 2723-byte receipt predicate block unchanged");
const receiptCheckStart=checks.length;
const referenceReceived=I.reference_receipt!==null;
let referencePin=null,referencePublication=null;
if(referenceReceived){need(I.reference_receipt&&typeof I.reference_receipt.raw==="string"&&/^[0-9a-f]{40}$/.test(I.reference_receipt_publication),"explicit future whole receipt and real publication");const r=doc("reference_receipt");referencePin=I.reference_receipt.pin;referencePublication=I.reference_receipt_publication;const expected=P.complete_files[829];need(r.schema==="heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1"&&r.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&r.ordinal===829&&r.kind==="original"&&r.path===expected.path&&eq(r.complete_original_identity,expected.complete_identity)&&r.original_mode===expected.original_mode&&eq(r.original_physical,expected.original_physical)&&r.case_priority===expected.case_priority,"entire future original829 receipt identity and physical record");need(r.whole_file_SHA_and_EOF_verified===true&&r.arbitrary_bytes_not_assumed_UTF8===true&&r.all_unsafe_original_integer_lexemes_preserved_in_original_bytes===true&&r.largest_original_part_bytes===675000&&r.whole_file_buffer_allocated===false&&r.original16MiB_global_predicate_passed===false&&r.numerical_semantics_checked===false&&r.native_or_application_qualified===false,"future receipt keeps byte-only scope and original global failure");need(Array.isArray(r.complete_parts)&&r.complete_parts.length===4,"all four future original829 part metadata");for(let j=0;j<4;j++){const got=r.complete_parts[j],p=expected.complete_parts[j];for(const k of["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(eq(got[k],p[k]),"future original829 part field "+j+"/"+k);const t=got.complete_original_transport,b=got.complete_canonical_base64_blob;need(t.member===p.member&&t.role===p.role&&eq(t.complete_identity,p.raw_identity)&&eq(t.compressed_identity,p.compressed_identity)&&t.chunks===p.chunk_count&&t.original_chunk_characters===16384,"future original829 complete transport metadata");for(const k of["producer_chunk_text_hash_and_roundtrip_fields_present","complete_original_chunk_fields_verified","complete_base64_and_deflate_extent_verified","Adler32_verified","whole_compressed_and_raw_SHA256_verified"])need(t[k]===true,"future original829 transport predicate "+k);need(b&&/^[0-9a-f]{40}$/.test(b.blob_sha)&&/^[0-9a-f]{64}$/.test(b.sha256)&&b.bytes===4*Math.ceil(p.raw_identity.bytes/3)&&b.bytes<=900000&&b.complete_remote_readback_verified===true&&eq(id(b),got.complete_canonical_base64_identity),"future original829 complete saved raw-part locator");}}
else need(I.reference_receipt_publication===null,"pending reference has no invented publication");
const originalReceiptChecks=checks.length-receiptCheckStart;
need(referenceReceived===true&&referencePin!==null&&referencePublication===I.reference_receipt_publication,"actual byte receipt is present, with no numerical promotion");
const r=parseJSON(I.reference_receipt.raw).value;
need(W.schema==="heptatorch.main3908.fixed1071.complete-actual-window-ready.v1"&&W.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&W.window===8&&W.original_run===50555634386&&W.original_job===155998393470&&W.original_attempt===1&&W.original_head==="a7453c6b8938297a9565c2a8e888c967635c18e2","complete published W8 Ready tuple");
need(W.ready_publication_path===I.W8_ready_path&&samePin(W.complete_terminal,I.W8_terminal.pin)&&samePin(W.complete_roster,I.W8_roster.pin),"published Ready names complete terminal and roster");
need(terminal.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&terminal.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&terminal.window===8&&terminal.original_part_count===22&&terminal.finished_whole_file_count===3,"complete original W8 terminal scope");
need(W.full1071_received===false&&W.full_application_qualified===false&&W.native_Torch_or_numerical_semantics_executed===false&&terminal.originalZIP_or_TAR_redecoded===false&&terminal.native_or_Torch_executed===false&&terminal.numerical_semantics_checked===false&&terminal.full_application_qualified===false,"published byte evidence remains byte-only");
need(eq(W.complete_finished_whole_file_receipts,terminal.complete_finished_files)&&eq(W.complete_original_official_pins,terminal.complete_official_originals),"all complete terminal/Ready receipt and original official locators agree without reading logs");
need(w8Roster.schema==="heptatorch.main3908.fixed1071.complete-window-publication-roster.v1"&&w8Roster.window===8&&w8Roster.count===57&&w8Roster.complete_files.length===57&&new Set(w8Roster.complete_files.map(x=>x.path)).size===57,"complete W8 publication roster metadata");
const announced=W.complete_finished_whole_file_receipts.filter(x=>x.ordinal===829);
need(announced.length===1&&announced[0].path===r.path&&announced[0].kind===r.kind&&eq(announced[0].complete_original_identity,r.complete_original_identity)&&samePin(announced[0].complete_receipt,referencePin)&&announced[0].complete_receipt.complete_remote_readback_verified===true,"whole829 actual receipt is the exact published completed file");
for(const[path,p]of[[I.reference_receipt_path,referencePin],[I.W8_terminal_path,I.W8_terminal.pin]]){
 const rows=w8Roster.complete_files.filter(x=>x.path===path);need(rows.length===1&&samePin(rows[0],p),"whole publication path and identity: "+path);
}
for(const part of r.complete_parts){
 const b=part.complete_canonical_base64_blob,rows=w8Roster.complete_files.filter(x=>x.blob_sha===b.blob_sha);
 need(rows.length===1&&samePin(rows[0],b),"published immutable canonical base64 locator metadata "+part.ordinal);
}
need(r.original_physical.st_ctime_ns.exact_integer==="1797718206031175406"&&r.original_physical.st_mtime_ns.exact_integer==="1797718206031175406"&&Object.keys(r.original_physical).length===7,"both unsafe physical timestamp tokens and all seven fields preserved exactly");
const binding={
 schema:"heptatorch.main3908.finite-F64.reference829.SOURCE-binding.v1",
 status:"PASS_COMPLETE_SAVED_REFERENCE829_METADATA_ONLY",
 complete_parent_plan:I.parent_plan.pin,
 historical_parent_source_checks:parent.source_checks,
 original_full_preparation_rerun:false,
 complete_original_receipt_predicate_source:I.preparation.pin,
 complete_original_receipt_predicate:U.identity(originalReceiptBlock),
 original_receipt_predicate_checks:originalReceiptChecks,
 exact_expected_record_source:"complete parent plan.complete_originals row829; original complete-plan record is reused, not reconstructed",
 complete_actual_byte_receipt:{...referencePin,path:I.reference_receipt_path},
 complete_receipt_publication:referencePublication,
 complete_W8_ready:{...I.W8_ready.pin,path:I.W8_ready_path},
 complete_W8_terminal:{...I.W8_terminal.pin,path:I.W8_terminal_path},
 complete_W8_publication_roster:{...I.W8_roster.pin,path:I.W8_roster_path},
 original_reference_bytes_read:false,
 original_case_bytes_read:false,
 numerical_comparison_executed:false,
 actual_START_created:false,
 global_qualification:"HOLD"
};
const nextRow=clone(referenceRow);nextRow.saved_whole_receipt=referencePin;
const nextRequired=clone(parent.required_reference_receipt);nextRequired.saved_whole_receipt=referencePin;nextRequired.receipt_publication=referencePublication;
let nextPlanRaw=parentRaw;
const planPath=I.namespace+"/complete-finite-plan.json",indentRow=v=>JSON.stringify(v,null,2).split("\n").map(line=>"    "+line).join("\n");
nextPlanRaw=change("plan",planPath,nextPlanRaw,indentRow(referenceRow),indentRow(nextRow),"only original829 saved whole receipt in complete227 rows");
nextPlanRaw=change("plan",planPath,nextPlanRaw,field("reference_receipt_ready",false),field("reference_receipt_ready",true),"receipt metadata ready");
nextPlanRaw=change("plan",planPath,nextPlanRaw,field("required_reference_receipt",parent.required_reference_receipt),field("required_reference_receipt",nextRequired),"actual829 receipt and real W8 publication");
nextPlanRaw=change("plan",planPath,nextPlanRaw,field("missing_original_receipt_ordinals",[829]),field("missing_original_receipt_ordinals",[]),"finite receipt gap closed only by the real whole receipt");
nextPlanRaw=change("plan",planPath,nextPlanRaw,field("source_checks",parent.source_checks)+"\n}\n",field("source_checks",parent.source_checks)+",\n"+field("reference_receipt_source_binding",binding)+"\n}\n","separate SOURCE follow-up provenance; historical preparation count is not rerun");
const nextPlan=parseJSON(nextPlanRaw).value,expectedPlan=clone(parent);
expectedPlan.complete_originals.find(x=>x.complete_original.ordinal===829).saved_whole_receipt=referencePin;
expectedPlan.reference_receipt_ready=true;expectedPlan.required_reference_receipt=nextRequired;expectedPlan.missing_original_receipt_ordinals=[];expectedPlan.reference_receipt_source_binding=binding;
need(eq(nextPlan,expectedPlan)&&json(nextPlan)===nextPlanRaw,"entire new plan equals exactly the declared metadata-only successor");
for(let i=0;i<parent.complete_originals.length;i++){
 const before=parent.complete_originals[i],after=nextPlan.complete_originals[i];
 need(eq(after,before.complete_original.ordinal===829?nextRow:before),"complete original row preserved except the829 receipt pointer: "+before.complete_original.ordinal);
}
for(let i=0;i<parent.complete_cases.length;i++)need(eq(parent.complete_cases[i],nextPlan.complete_cases[i]),"entire original F64 case mapping unchanged: "+i);
for(const k of Object.keys(parent).filter(k=>!["complete_originals","reference_receipt_ready","required_reference_receipt","missing_original_receipt_ordinals"].includes(k)))need(eq(parent[k],nextPlan[k]),"complete unchanged original plan field "+k);
need(nextPlan.actual_member_reads===0&&nextPlan.actual_comparisons===0&&nextPlan.actual_log_ZIP_or_TAR_reads===0&&nextPlan.actual_native_or_Torch_execution===false&&nextPlan.actual_native_source_and_image_bound===false&&nextPlan.global_qualification==="HOLD","new metadata does not claim payload or numerical execution");
const nextPlanFile=output("plan",planPath,nextPlanRaw),nextPlanPin={path:planPath,...pin(nextPlanRaw)};

let nextProfileRaw=profileRaw;
const profilePath=I.namespace+"/source-profile.json";
nextProfileRaw=change("profile",profilePath,nextProfileRaw,field("finite_plan",profile.finite_plan),field("finite_plan",nextPlanPin),"new whole finite plan identity");
nextProfileRaw=change("profile",profilePath,nextProfileRaw,field("reference_receipt_ready",false),field("reference_receipt_ready",true),"profile reflects real receipt metadata");
nextProfileRaw=change("profile",profilePath,nextProfileRaw,field("required_reference_receipt",profile.required_reference_receipt),field("required_reference_receipt",nextRequired),"profile exact829 receipt/publication");
nextProfileRaw=change("profile",profilePath,nextProfileRaw,field("missing_original_receipt_ordinals",[829]),field("missing_original_receipt_ordinals",[]),"profile finite receipt gap is closed");
const boundary="Complete original829 byte receipt and real W8 publication are bound. This SOURCE-only profile still requires a new explicit Root GO, a fresh execution identity and a durable START before any F64 original byte read. No actual comparison or global qualification is implied.";
nextProfileRaw=change("profile",profilePath,nextProfileRaw,field("pending_boundary",profile.pending_boundary),field("pending_boundary",boundary),"explicit remaining authorization boundary");
const nextProfile=parseJSON(nextProfileRaw).value,expectedProfile=clone(profile);
expectedProfile.finite_plan=nextPlanPin;expectedProfile.reference_receipt_ready=true;expectedProfile.required_reference_receipt=nextRequired;expectedProfile.missing_original_receipt_ordinals=[];expectedProfile.pending_boundary=boundary;
need(eq(nextProfile,expectedProfile)&&json(nextProfile)===nextProfileRaw,"entire profile changes only five declared receipt/plan fields");
need(eq(nextProfile.complete_sources,profile.complete_sources)&&eq(nextProfile.execution_policy,profile.execution_policy)&&eq(nextProfile.limits,profile.limits)&&nextProfile.execution_enabled===false&&nextProfile.actual_START===null&&nextProfile.global_qualification==="HOLD","all13 runtime sources, original limits and explicit execution policy unchanged");
const nextProfileFile=output("profile",profilePath,nextProfileRaw),nextProfilePin={path:profilePath,...pin(nextProfileRaw)};
const oldProfilePin={path:profilePath,...I.profile.pin};
const nextLoaderRaw=change("loader",I.namespace+"/load.js",loaderRaw,JSON.stringify(oldProfilePin),JSON.stringify(nextProfilePin),"single loader source-profile identity");
output("loader",I.namespace+"/load.js",nextLoaderRaw);
const newInput=clone(pending);newInput.source_profile=id(nextProfilePin);
const nextPendingRaw=change("pending",I.namespace+"/pending-input.json",pendingRaw,field("source_profile",pending.source_profile),field("source_profile",newInput.source_profile),"inactive input source-profile identity");
need(eq(parseJSON(nextPendingRaw).value,newInput)&&json(newInput)===nextPendingRaw&&newInput.execute_actual_saved_original_bytes===false&&newInput.execution_id===null&&newInput.execution_start===null&&newInput.prior_execution===null&&eq(newInput.complete_prior_case_results,[]),"entire actual-input template remains explicitly inactive and empty");
output("pending",I.namespace+"/pending-input.json",nextPendingRaw);
need(bindMain3908FiniteF64Reference829Source.toString().includes(originalReceiptBlock),"executed receipt validation is the complete original byte-identical block");
const guards=new Map(I.complete_guard_layer_production.map(row=>[row.path,row])),old=new Map(roster.complete_files.map(row=>[row.path,row]));
need(guards.size===11&&I.complete_guard_layer_production.length===11&&old.size===10,"complete11 guard-layer production and original10 population");
const layerRoles=new Map([["profile","source-profile.json"],["loader","load.js"],["pending","pending-input.json"],["durable_io","durable-io.js"]].map(([role,name])=>[I.namespace+"/"+name,role]));
for(const[path,row]of guards){
 const role=layerRoles.get(path);need(path.startsWith(I.namespace+"/")&&samePin(row,role?I[role].pin:old.get(path)),"complete layer1 production beforeimage "+path);
}
const afterByPath=new Map(files.map(x=>[x.path,{path:x.path,...pin(x.raw)}]));
const finalProduction=I.complete_guard_layer_production.map(row=>afterByPath.get(row.path)||row);
need(finalProduction.length===11&&new Set(finalProduction.map(x=>x.path)).size===11,"same11 runtime/source paths after the separate receipt layer");
for(const role of["plan","profile","loader","pending"]){
 const before=role==="plan"?parentRaw:role==="profile"?profileRaw:role==="loader"?loaderRaw:pendingRaw;
 const f=files.find(x=>x.role===role),steps=edits.filter(x=>x.role===role);let forward=before;
 for(const e of steps){need(samePin(pin(forward),e.complete_before)&&forward.slice(e.character_offset,e.character_offset+e.before_fragment.length)===e.before_fragment,"full forward input identity "+e.label);forward=forward.slice(0,e.character_offset)+e.after_fragment+forward.slice(e.character_offset+e.before_fragment.length);need(samePin(pin(forward),e.complete_after),"full forward output identity "+e.label);}
 need(forward===f.raw,"entire final afterimage "+role);let reverse=f.raw;
 for(const e of steps.slice().reverse()){need(samePin(pin(reverse),e.complete_after)&&reverse.slice(e.character_offset,e.character_offset+e.after_fragment.length)===e.after_fragment,"full reverse input identity "+e.label);reverse=reverse.slice(0,e.character_offset)+e.before_fragment+reverse.slice(e.character_offset+e.after_fragment.length);need(samePin(pin(reverse),e.complete_before),"full reverse output identity "+e.label);}
 need(reverse===before,"entire original beforeimage restored "+role);
}
need(reads.length===11&&new Set(reads.map(x=>x.role)).size===11,"every fixed SOURCE/receipt whole input read once; no original payload");
const proof={
 schema:"heptatorch.main3908.finite-F64.reference829.complete-SOURCE-derivation.v1",
 status:"PASS_SOURCE_REFERENCE829_BOUND_EXPLICIT_ACTUAL_AUTHORIZATION_PENDING",
 complete_parent_guard_ready:I.complete_guard_layer_ready,
 complete_reference_publication:referencePublication,
 complete_actual_reference829_receipt:referencePin,
 complete_W8_ready:I.W8_ready.pin,
 complete_W8_terminal:I.W8_terminal.pin,
 complete_W8_publication_roster:I.W8_roster.pin,
 complete_source_read_roster:reads,
 complete_original_receipt_predicate:{source:I.preparation.pin,character_start:receiptStart,character_end_exclusive:receiptEnd,...U.identity(originalReceiptBlock),raw:originalReceiptBlock},
 original_receipt_predicate_checks:originalReceiptChecks,
 expected_record_is_exact_parent_original829:true,
 parent_full_preparation_rerun:false,
 parent_historical_source_checks:parent.source_checks,
 complete_beforeimages:[{role:"plan",path:planPath,...I.parent_plan.pin},{role:"profile",path:profilePath,...I.profile.pin},{role:"loader",path:I.namespace+"/load.js",...I.loader.pin},{role:"pending",path:I.namespace+"/pending-input.json",...I.pending.pin}],
 complete_afterimages:files.map(({role,path,blob_sha,bytes,sha256})=>({role,path,blob_sha,bytes,sha256})),
 complete_forward_and_reverse_edits:edits,
 complete_existing_production_after:finalProduction,
 changed_runtime_or_numeric_JS_bodies:0,
 original_F32_production_changes:0,
 actual_original_payload_reads:0,
 actual_original_logs_or_archive_reads:0,
 actual_IO_claims:0,
 actual_STARTs:0,
 actual_comparisons:0,
 native_or_Torch_execution:false,
 global_qualification:"HOLD",
 refs_written:false,
 source_checks:checks.length,
 complete_checks:checks
};
return{proof,files};
}
