async function reviewTensor3908IndependentBatchSource(input,readWhole){
"use strict";
const identityPin={blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},utf8Pin={blob_sha:"0818d7a67e16fccc0c25aef21639e698082bfe11",bytes:2921,sha256:"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"},gitPin={blob_sha:"b571c825e9933f2685f82dd4f7dc8ef97f3e4c90",bytes:1648,sha256:"2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914"},jsonPin={blob_sha:"851945886d191bd33ef28657c50041462abdf29b",bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"};
const checks=[],reads=[],cache=new Map();
function check(v,label){if(!v)throw Error("independent188 SOURCE: "+label);checks.push({label,pass:true});}
check(input.schema==="heptatorch.public.tensor3908.independent-batch-source-review-input.v1"&&typeof readWhole==="function","complete fixed SOURCE review interface");
const initial=await Promise.all([readWhole(identityPin.blob_sha),readWhole(utf8Pin.blob_sha),readWhole(gitPin.blob_sha),readWhole(jsonPin.blob_sha)]);
const U=new Function(initial[0])(),UTF8=new Function(initial[1]+";return createStrictUtf8();")(),G=new Function(initial[2]+";return createReceiptGitBlobIdentity;")()(UTF8),J=new Function(initial[3])(),git=raw=>G.gitBlob(UTF8.encode(raw));
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&eq(a[k],b[k]));}
function pin(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function exact(raw,p,label){check(typeof raw==="string"&&eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&git(raw)===p.blob_sha,"whole "+label);}
for(let i=0;i<4;i++){const p=[identityPin,utf8Pin,gitPin,jsonPin][i];exact(initial[i],p,"fixed utility"+i);cache.set(p.blob_sha,initial[i]);reads.push({role:"fixed utility"+i,...p});}
async function get(p,label){if(cache.has(p.blob_sha)){const r=cache.get(p.blob_sha);exact(r,p,label+" cached whole");return r;}const raw=await readWhole(p.blob_sha);exact(raw,p,label);cache.set(p.blob_sha,raw);reads.push({role:label,...pin(p)});return raw;}
function parse(raw,label){const p=J(raw);check(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless "+label);return p.value;}
const sourceInput=parse(await get(input.source_input,"source input"),"source input"),manifestRaw=await get(sourceInput.source_manifest,"manifest"),manifest=parse(manifestRaw,"manifest");
check(sourceInput.mode==="SOURCE_ONLY_PREPARE"&&sourceInput.new_source_publication===null,"actual source publication remains null");
check(Object.keys(manifest.complete_original_sources).length===35&&Object.keys(manifest.programs).length===6,"complete original35 plus six independent programs");
check(eq(pin(manifest.programs.prepare),pin(input.prepare)),"full currently reviewed preparation");
const sourceRaw={};
for(const[role,p]of Object.entries(manifest.complete_original_sources))sourceRaw[role]=await get(p,"original/"+role);
for(const[role,p]of Object.entries(manifest.ancillary_sources))sourceRaw[role]=await get(p,"ancillary/"+role);
for(const[role,p]of Object.entries(manifest.programs))sourceRaw["new/"+role]=await get(p,"new/"+role);
const bundle=parse(await get(input.old_bundle,"complete old bundle"),"old bundle");
check(bundle.source_publication==="3157985e034f4b3842c96e74ae6d5982974bd2e3","actual original SOURCE publication unchanged");
exact(bundle.complete_root_go_raw,{blob_sha:"c709d0dffb372a22ba652c872351d84f1536a9cd",bytes:8244,sha256:"4bd2f87090c38d6b0987cca953b80cf40e3c4e801899f4aa47386af5033764e3"},"complete original GO kept as history");
exact(bundle.complete_start_raw,{blob_sha:"f08393a825a495ce276544060e19c25d00df2e0b",bytes:7921,sha256:"1d1fb5efeb0a43b261860df42441221178f5161c9def7b60768b01dfca391e7b"},"complete original START kept as history");
const D=parse(await get(input.derivations,"full source derivations"),"derivations");
check(D.complete_four_WIP_to_final.length===4&&D.all_original_saved188_source_blobs_unchanged===true&&D.source_only===true&&D.actual_calls===0,"complete draft lineage distinct from actual");
function replayEdits(d,label){
 let out=d.complete_before_source;
 for(let i=0;i<d.edits.length;i++){const e=d.edits[i];check(Number.isSafeInteger(e.character_offset)&&e.character_offset>=0&&out.slice(e.character_offset,e.character_offset+e.before.length)===e.before,label+" forward whole span "+i);out=out.slice(0,e.character_offset)+e.after+out.slice(e.character_offset+e.before.length);}
 check(out===d.complete_after_source,label+" complete after");
 for(let i=d.edits.length-1;i>=0;i--){const e=d.edits[i];check(out.slice(e.character_offset,e.character_offset+e.after.length)===e.after,label+" reverse whole span "+i);out=out.slice(0,e.character_offset)+e.before+out.slice(e.character_offset+e.after.length);}
 check(out===d.complete_before_source,label+" complete before");
}
const roleMap={captureRaw:"capture",storageRaw:"storage",IORaw:"durable_io",coreRaw:"receive_one"};
for(const d of D.complete_four_WIP_to_final){exact(d.complete_before_source,d.complete_before,"complete WIP "+d.role);exact(d.complete_after_source,d.complete_after,"complete current "+d.role);replayEdits(d,d.role);check(sourceRaw["new/"+roleMap[d.role]]===d.complete_after_source,"whole current production matches WIP derivation "+d.role);}
const ioD=D.complete_original_IO_to_final;replayEdits(ioD,"unchanged original IO to independent IO");
check(ioD.complete_before_source===sourceRaw.original_base_IO&&ioD.complete_after_source===sourceRaw["new/durable_io"]&&ioD.edits.length===17&&ioD.original_source_changed===false,"all17 IO changes preserve complete original source");
const prepare=new Function(sourceRaw["new/prepare"]+";return prepareTensor3908IndependentSaved188Batches;")();
const prepared=await prepare(sourceInput,p=>get(p,"SOURCE preparation/"+p.blob_sha));
check(prepared.source.status==="HOLD_SOURCE_PUBLICATION_AND_NEW_ROOT_GO"&&prepared.source.complete_source_read_count===45&&prepared.source.unique_source_reads===45,"complete preparation stays HOLD with45 exact source identities");
check(prepared.source.complete_original_SOURCE_checks.length===3575&&prepared.source.complete_original_SOURCE_checks.every(r=>r.pass===true),"all unchanged3575 original SOURCE predicates");
const pending=prepared.openBatch(0,null).pending();
check(pending.batch_member_ordinal===0&&pending.actual_GO===null&&pending.actual_START===null&&pending.actual_ZIP_reads===0&&pending.actual_member_decodes===0&&pending.original_execution.status==="UNKNOWN","first retained batch is SOURCE pending only");
const plan=parse(sourceRaw.expected_plan,"complete original plan"),first=parse(await get(input.first_batch_template,"first pending batch"),"first pending batch");
check(first.status==="HOLD_REAL_NEW_SOURCE_PUBLICATION_ROOT_GO_AND_START"&&first.member_ordinal===0&&eq(first.complete_original_member,plan.complete_original_members[0])&&eq(first.source_manifest,sourceInput.source_manifest)&&eq(first.complete_source_input,pin(input.source_input)),"exact first original member and source template");
check(first.complete_original_member.expected_identity.bytes===1556&&first.complete_original_member.storage_parts.length===1&&first.complete_original_member.name==="hia-public-tensor3908-original-receipt/after-artifacts.json","minimal complete first member fixed from original plan");
check(first.new_source_publication===null&&first.phase_A.root_GO===null&&first.phase_A.read_START===null&&first.phase_B.intent===null&&first.phase_B.publication_START===null&&first.new_checkpoint===null,"no synthetic actual authorization or receipt in fixed input");
const core=sourceRaw["new/receive_one"],capture=sourceRaw["new/capture"],storage=sourceRaw["new/storage"],io=sourceRaw["new/durable_io"],boot=sourceRaw["new/prepare"],collection=sourceRaw["new/collection"];
const a=core.slice(core.indexOf("async function runRead("),core.indexOf("async function runPublish(")),b=core.slice(core.indexOf("async function runPublish("),core.lastIndexOf("return Object.freeze("));
check(a.includes("admitRequest(request,io")&&a.indexOf("admitRequest(request,io")<a.indexOf('io.read(part.canonical_base64')&&!a.includes("io.publish("),"new GO/START before saved input; Phase A no CREATE");
check(a.indexOf("zipReader.inspect(")<a.indexOf("B.structure(")&&a.indexOf("B.structure(")<a.indexOf("zipReader.member(")&&a.indexOf("zipReader.member(")<a.indexOf("B.member("),"complete original inspect/structure/member ordering");
check(a.includes("offset===plan.whole_ZIP.bytes")&&a.includes("eq(U.identity(zip),plan.whole_ZIP)")&&a.includes("decoded.bytes.length<=16777216"),"entire saved ZIP and original member bounds retained");
check(!b.includes("zipReader.")&&!b.includes("decodeBase64(")&&!b.includes("inflate")&&b.includes("S.inspectPart(")&&b.includes("codec.crc32(whole)")&&b.includes("S.makeCheckpoint("),"publication phase only captured bytes with complete original whole verification");
check(core.includes("r.member_ordinal===memberOrdinal")&&core.includes("readUsed=true")&&core.includes("publishUsed=true")&&core.includes('requestBase(r,false)')&&core.includes("if(requireReadStart)"),"one member per retained object and no START self-reference");
check(core.includes("S.inspectIndex(indexRaw,cp.complete_member_index,pm)")&&core.includes("r.member_ordinal-1")&&core.includes("eq(index.independent_provenance.batch_START,cp.batch_START)"),"next member depends on whole original prior index/checkpoint");
check(boot.includes('B.prepare(raws.profile,required)')&&boot.includes('d.planRaw===raws.expected_plan')&&!boot.includes("loadTensor3908Saved188OriginalFiles(")&&!boot.includes('new Function(raws.saved188_receive'),"original bindings used; original receiver and loader never invoked");
check(capture.includes("const records=[],vault=[],byText=new Map()")&&capture.includes("fallback.set(row.ordinal,value)")&&capture.includes("external capture callback must be synchronous")&&capture.includes("CAPTURE_FAILURE_AFTER_ORIGINAL_RETURN"),"complete local value captured before callback with exact failure classification");
check(capture.includes("if(!hasThrow&&!deliveryThrew)")&&capture.includes("if(hasThrow)throw originalThrow")&&capture.includes("originalValue:index=>({present:fallback.has(index),value:fallback.get(index)})"),"secondary capture never substitutes the original primary");
check(io.includes('namespace.startsWith("tensor3908-independent188:")')&&io.includes('put(namespace+":IO:"+row.ordinal,row)')&&!io.includes('put(namespace+":IO",records')&&io.includes("records.length<=128"),"new scope and bounded individual IO rows");
check(io.includes('old.phase==="VERIFIED"')&&io.includes("didThrow")&&io.includes('unknown create retained; execution stopped after one read-only probe')&&io.includes("quarantined=true"),"prior unknown mutation cannot turn into retry or successful continuation");
check(storage.includes('canonical_base64:encoded')&&storage.includes('render(v)===raw')&&storage.includes('receipt(m,v.complete_newly_observed_ZIP_receipt)')&&storage.includes('v.all_member_receipts_complete===false'),"exact canonical bytes and full measured receipt flags checked across publication boundary");
check(collection.includes("input.complete_batches.length===188")&&collection.includes("total===51917423&&parts===242&&empty===25")&&collection.includes("forbidden.has(p.blob_sha)")&&collection.includes("rebuilt.raw===cp.raw")&&!collection.includes("inflate"),"eventual complete collection is metadata-only and preserves original census");
check(eq(plan.ZIP_profile.limits,{maximum_entries:188,maximum_member_bytes:16777216,maximum_total_expanded_bytes:67108864,allowed_opaque_extra_ids:[],allow_directory_entries:false})&&plan.original_global_failure.predicates.encoded===false,"all original ZIP limits and old global export failure unchanged");
const controlSource=await get(input.controls,"complete NON_NATIVE controls"),storageIndex=parse(await get(input.control_storage,"complete control result storage"),"control result storage");
let expected="",offset=0;for(let i=0;i<storageIndex.parts.length;i++){const p=storageIndex.parts[i],raw=await get(p,"complete control result part"+i);check(p.index===i&&p.byte_offset===offset&&p.character_offset===expected.length&&p.bytes<=675000,"contiguous complete control output part"+i);expected+=raw;offset+=p.bytes;}
exact(expected,storageIndex.logical_whole,"whole expected control result");
const controls=await new Function(controlSource+";return reviewTensor3908IndependentBatchControls;")()({identity:sourceRaw.identity,utf8:sourceRaw.utf8,git_identity:sourceRaw.git_identity,lossless_json:sourceRaw.lossless_json,capture_codec:sourceRaw.capture_codec,raw_codec:sourceRaw.raw_codec,capture,storage,durable_io:io,receive_one:core});
const actual=JSON.stringify(controls,null,2)+"\n";
if(actual!==expected){const error=new Error("independent188 SOURCE: complete NON_NATIVE result differs");error.complete_actual_control_raw=actual;error.complete_expected_control_raw=expected;throw error;}
check(controls.check_count===144&&controls.case_count===49&&controls.complete_checks.every(r=>r.pass),"whole144/49 NON_NATIVE control output byte-exact");
check(controls.actual_tool_calls===0&&controls.actual_original_payload_reads===0&&controls.actual_original_ZIP_or_member_decodes===0&&controls.actual_GO_or_START===0&&controls.ref_writes===0,"all fake controls remain outside actual work");
for(const r of input.preserved_histories)await get(r,"complete preserved source history/"+r.role);
const fixPin=input.preserved_histories.find(r=>r.role==="non-native-callable-error-correction.json"),fix=parse(cache.get(fixPin.blob_sha),"complete reviewer Error correction");
let fixed=fix.complete_before_source;for(const e of fix.edits){check(fixed.split(e.before).length===2,"one complete control-only before span");fixed=fixed.replace(e.before,e.after);}check(fixed===fix.complete_after_source&&fixed===controlSource,"complete corrected control program");
for(const e of fix.edits.slice().reverse()){check(fixed.split(e.after).length===2,"one complete control-only after span");fixed=fixed.replace(e.after,e.before);}check(fixed===fix.complete_before_source&&fix.original_117_result_is_not_final_control_qualification===true&&fix.original_production_programs_changed===false,"all original reviewer failures retained and final production unchanged");

return{schema:"heptatorch.public.tensor3908.independent-saved188-complete-source-review.v1",status:"PASS_COMPLETE_INDEPENDENT_BATCH_SOURCE_ONLY",complete_source_input:pin(input.source_input),complete_manifest:pin(sourceInput.source_manifest),complete_first_batch_template:pin(input.first_batch_template),complete_source_preparation:prepared.source,complete_first_pending:pending,complete_author_checks:checks,author_check_count:checks.length,original_source_check_count:3575,non_native_control_check_count:144,non_native_control_case_count:49,complete_control_result:storageIndex.logical_whole,all_control_result_bytes_equal:true,complete_whole_source_reads:reads,complete_unique_read_count:reads.length,complete_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),original_execution:{execution_id:"tensor3908-saved188-root-once-01",cell:"g16:244",status:"UNKNOWN"},actual_saved_ZIP_reads:0,actual_member_decodes:0,actual_GO_or_START:0,actual_blob_CREATES:0,actual_native_or_Torch_executed:false,ref_writes:0,public_tensor_qualified:false};
}
