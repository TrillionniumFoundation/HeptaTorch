async function prepareMain3908Fixed1071PreservedCollection(input,readWholeSource){
"use strict";
const FROZEN={"profile":{"blob_sha":"4adfbccd11e60a59e72475abe8172ded96253d59","bytes":11281,"sha256":"bbe448f1909d87e49c11f8e36e1103764e7dd990733b40bfd47e6874be95df32"},"utilities":{"identity":{"blob_sha":"b941e0e007540b1c2e7e4badf2867f0d30449de3","bytes":2494,"sha256":"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"utf8":{"blob_sha":"0818d7a67e16fccc0c25aef21639e698082bfe11","bytes":2921,"sha256":"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"},"git":{"blob_sha":"b571c825e9933f2685f82dd4f7dc8ef97f3e4c90","bytes":1648,"sha256":"2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914"},"json":{"blob_sha":"851945886d191bd33ef28657c50041462abdf29b","bytes":2852,"sha256":"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"}}},sources={},rows=[],checks=[];
const need=(v,s)=>{if(!v)throw Error("fixed1071 collection SOURCE prepare: "+s);checks.push(s);};
const bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
need(input&&input.schema==="heptatorch.main3908.fixed1071.collection-convergence-source-input.v1"&&typeof readWholeSource==="function","exact SOURCE input and complete-source callback");
need(same(input.complete_profile,FROZEN.profile),"exact reviewed complete profile");
need(input.source_publication===null||/^[0-9a-f]{40}$/.test(input.source_publication),"pending null or one real SOURCE publication");
need(input.original_logs===null&&input.payloads===null&&input.execution_start===null&&input.actual_invocation===null,"no original payload/log or claimed actual execution in SOURCE input");
need(Object.keys(input.complete_utilities).sort().join(",")==="git,identity,json,utf8","all four exact original utility sources");
for(const name of ["identity","utf8","git","json"]){
 const p=FROZEN.utilities[name];need(same(input.complete_utilities[name],p),"fixed utility "+name);
 const raw=await readWholeSource(p,"original-utility/"+name);
 need(typeof raw==="string"&&raw.length===p.bytes,"complete ASCII utility source "+name);
 sources[name]=raw;
}
const U=new Function(sources.identity)(),UTF8=new Function(sources.utf8+";return createStrictUtf8();")(),Git=new Function(sources.git+";return createReceiptGitBlobIdentity;")()(UTF8),parseJSON=new Function(sources.json)();
function verify(raw,p,label){
 need(typeof raw==="string","whole UTF8 SOURCE "+label);
 const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&Git.gitBlob(UTF8.encode(raw))===p.blob_sha,"complete SOURCE length/SHA/Git "+label);
 rows.push({role:label,complete_source:bare(p)});return raw;
}
for(const name of ["identity","utf8","git","json"])verify(sources[name],FROZEN.utilities[name],"original-utility/"+name);
const profileRaw=verify(await readWholeSource(FROZEN.profile,"complete-profile"),FROZEN.profile,"complete-profile"),parsed=parseJSON(profileRaw);
need(parsed.stats.complete_parse&&parsed.stats.all_unsafe_numeric_lexemes_preserved&&parsed.stats.duplicate_keys_rejected,"strict complete profile JSON");
const profile=parsed.value;
need(profile.schema==="heptatorch.main3908.fixed1071.collection-convergence-profile.v1"&&profile.actual_collection_execution_enabled===false&&profile.actual_root_authorization===null&&profile.complete_terminal_pins.length===16,"SOURCE profile and16 actual terminal identities");
need(Object.keys(profile.programs).sort().join(",")==="join,provenance"&&Object.keys(profile.original_sources).sort().join(",")==="collection_join,plan_admission,window","exact two new and three original SOURCE roles");
for(const name of ["plan_admission","collection_join","window"]){const p=profile.original_sources[name];sources["original/"+name]=verify(await readWholeSource(p,"original-source/"+name),p,"original-source/"+name);}
for(const name of ["provenance","join"]){const p=profile.programs[name];sources[name]=verify(await readWholeSource(p,"new-source/"+name),p,"new-source/"+name);}
need(profile.original_sources.collection_join.blob_sha==="b82ced78b5193990e2da7adbb62155def6b3adfe"&&profile.original_sources.plan_admission.blob_sha==="2b1ce2780ec33afa9461383268c72f617d3d3ccf"&&profile.original_sources.window.blob_sha==="40c74ffcc79090a28d88455c73cb85b886363715","all exact unchanged original admission/Join/Window implementations");
const Plan=new Function(sources["original/plan_admission"]+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON);
const OriginalJoin=new Function(sources["original/collection_join"]+";return createMain3908Fixed1071CollectionJoin;")();
const Provenance=new Function(sources.provenance+";return createMain3908Fixed1071PreservedExecutionProvenance;")()(U,Git,UTF8,Plan.equal);
const runtimeProfile=Object.assign(Object.create(null),profile,{self_pin:bare(FROZEN.profile)});
const core=new Function(sources.join+";return createMain3908Fixed1071CollectionConvergence;")()(U,UTF8,Git,parseJSON,Plan,OriginalJoin,Provenance,runtimeProfile);
const sourceReceipt={schema:"heptatorch.main3908.fixed1071.collection-convergence-prepared-SOURCE.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_ONLY",source_publication:input.source_publication,complete_input_identity:{blob_sha:Git.gitBlob(UTF8.encode(JSON.stringify(input)+"\n")),...U.identity(JSON.stringify(input)+"\n")},complete_profile:bare(FROZEN.profile),complete_sources:rows,checks:checks.length,complete_checks:checks,original_Plan_admit_calls:0,original_CollectionJoin_calls:0,window_calls:0,log_or_payload_reads:0,archive_or_stream_decodes:0,Git_CREATES:0,refs_written:false,native_or_Torch_executed:false,numerical_qualification:false,pending:core.pending()};
let entered=false;
async function runActual(authorization,readWholeMetadata){
 need(input.source_publication!==null&&/^[0-9a-f]{40}$/.test(input.source_publication),"real published SOURCE required before one readonly join");
 need(authorization==="ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1"&&typeof readWholeMetadata==="function","new explicit Root saved-metadata authorization");
 need(!entered,"one actual join from this retained prepared object");entered=true;
 return core.review({schema:"heptatorch.main3908.fixed1071.collection-convergence-invocation.v1",authorization,mode:"join-saved-metadata-only",source_publication:input.source_publication,complete_profile:bare(FROZEN.profile)},readWholeMetadata);
}
return{source_receipt:sourceReceipt,pending:core.pending,runActual,snapshot:core.snapshot,getOriginalThrow:core.getOriginalThrow,getCompleteReturnRaw:core.getCompleteReturnRaw};
}
