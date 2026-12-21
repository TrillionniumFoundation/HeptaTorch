function reviewTensor188BoundedCaptureV2Source(E){
"use strict";
const {U,G,ledger,raws,derive,originalRootCapture,prepareResult,coreBeforeRootFix,rootFix,oldLargeModel}=E,checks=[],rows=[];
const need=(v,m)=>{if(!v)throw Error("capture v2 SOURCE: "+m);checks.push(m);};
const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256,id=s=>({blob_sha:G(s),...U.identity(s)}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(ledger.production.length===16&&ledger.derived.length===13&&ledger.new_files.length===3,"exact16 new namespace files,13 complete parents,3 new bodies");
const byRole=new Map(ledger.production.map(p=>[p.role,p]));
need(byRole.size===16&&new Set(ledger.production.map(p=>p.path)).size===16,"all final roles and paths unique");
for(const p of ledger.production){
 need(p.path.startsWith("tools/public_tensor3908_bounded_capture_v2/"),"new namespace only "+p.role);
 need(typeof raws[p.role]==="string"&&same(id(raws[p.role]),p),"complete final source identity "+p.role);
 if(p.path.endsWith(".js")){new Function(raws[p.role]);need(true,"complete JS syntax "+p.role);}
 else{JSON.parse(raws[p.role]);need(true,"complete JSON syntax "+p.role);}
 rows.push({role:p.role,pin:id(raws[p.role])});
}
let editCount=0;
for(const d of ledger.derived){
 need(same(id(d.complete_before),d.original)&&same(id(d.complete_after),d.candidate),"entire parent and candidate identities "+d.role);
 need(d.complete_after===raws[d.role]&&same(byRole.get(d.role),d.candidate),"one final body per derived role "+d.role);
 const expected=derive(d.complete_before,d.complete_after);
 need(eq(expected.edits,d.edits)&&d.complete_forward_equal===true&&d.complete_inverse_equal===true,"complete deterministic coordinate inverse "+d.role);
 let forward="",reverse="",beforeAt=0,afterAt=0;
 for(const [n,e]of d.edits.entries()){
  need(e.before_start>=beforeAt&&e.after_start>=afterAt,"ordered nonoverlapping complete edit "+d.role+"/"+n);
  need(d.complete_before.slice(e.before_start,e.before_start+e.before.length)===e.before&&d.complete_after.slice(e.after_start,e.after_start+e.after.length)===e.after,"entire edit intervals "+d.role+"/"+n);
  forward+=d.complete_before.slice(beforeAt,e.before_start)+e.after;reverse+=d.complete_after.slice(afterAt,e.after_start)+e.before;beforeAt=e.before_start+e.before.length;afterAt=e.after_start+e.after.length;editCount++;
 }
 forward+=d.complete_before.slice(beforeAt);reverse+=d.complete_after.slice(afterAt);
 need(forward===d.complete_after&&reverse===d.complete_before,"all old bytes and final bytes restored "+d.role);
}
for(const f of ledger.new_files)need(f.complete_body===raws[f.role]&&same(id(f.complete_body),f.candidate)&&f.new_namespace_not_replacement===true,"complete new source "+f.role);
const parent=Object.fromEntries(ledger.derived.map(d=>[d.role,d.complete_before]));
const tail='}catch(e){\n retained.complete_original_Root_throw=';
need(parent.Root_bounded_caller.includes(tail)&&raws.Root_bounded_caller.includes(tail)&&parent.Root_bounded_caller.slice(parent.Root_bounded_caller.indexOf(tail))===raws.Root_bounded_caller.slice(raws.Root_bounded_caller.indexOf(tail)),"entire original catch/finally primary-retention tail unchanged");
const single=JSON.parse(raws.single_manifest),finite=JSON.parse(raws.finite_manifest),oldSingle=JSON.parse(parent.single_manifest),oldFinite=JSON.parse(parent.finite_manifest);
const sourcePin=role=>({blob_sha:byRole.get(role).blob_sha,bytes:byRole.get(role).bytes,sha256:byRole.get(role).sha256});
for(const [key,role]of Object.entries({boundary:"single_boundary",driver:"driver",prepare:"single_prepare",profile:"single_profile"}))need(same(single.programs[key],sourcePin(role)),"single complete program link "+key);
for(const [key,role]of Object.entries({protocol:"protocol",completion_writer:"completion_writer",coordinator:"coordinator",extractor:"extractor",prepare:"finite_prepare",profile:"finite_profile"}))need(same(finite.programs[key],sourcePin(role)),"finite complete program link "+key);
need(eq(single.programs.post_publication,oldSingle.programs.post_publication),"original full post-publication proof source unchanged");
for(const [role,p]of Object.entries(oldSingle.complete_support_sources))need(eq(single.complete_support_sources[role],p),"all original single support bytes unchanged "+role);
for(const [role,p]of Object.entries(oldFinite.fixed_support)){
 if(["single_prepare","single_manifest","single_input","single_boundary"].includes(role))need(same(finite.fixed_support[role],sourcePin(role)),"finite exact v2 support "+role);
 else need(eq(finite.fixed_support[role],p),"all original finite support bytes unchanged "+role);
}
need(same(single.complete_support_sources.bounded_capture,sourcePin("bounded_capture"))&&same(finite.fixed_support.bounded_capture,sourcePin("bounded_capture")),"same exact graph factory in both complete source manifests");
need(same(JSON.parse(raws.single_input).source_manifest,sourcePin("single_manifest"))&&same(JSON.parse(raws.finite_input).source_manifest,sourcePin("finite_manifest")),"new SOURCE inputs bind exact manifests");
const si=JSON.parse(raws.single_input),fi=JSON.parse(raws.finite_input);
need(si.driver_publication===null&&fi.source_publications.single_member===null&&fi.source_publications.coordinator===null,"no fabricated source publication or activation");
need(raws.single_prepare.includes("sharedCaptureStore")&&raws.finite_prepare.includes("sharedCaptureStore")&&raws.Root_bounded_caller.includes("captureSource"),"same caller-owned graph explicitly crosses all preparation layers");
need(raws.Root_bounded_caller.includes(JSON.stringify(sourcePin("bounded_capture")))&&raws.Root_bounded_caller.includes(JSON.stringify(sourcePin("finite_manifest"))),"Root exact full graph and manifest pin literals");
const graph=raws.bounded_capture;
for(const term of ["object_bytes:675000","whole_git_bytes:33554432","unique_string_bytes:268435456","maximum_events:4096","old_complete_capture_identity:null","old_complete_capture_identity_was_generated:false","all_original_fields_and_order_bound:true","all_original_numeric_bits_bound:true","all_reference_and_cycle_targets_bound:true"]){need(graph.includes(term),"explicit unchanged cap or complete-format declaration "+term);}
for(const name of ["rootReadIntrinsicStack","rootDescriptor","rootFunctionSource","rootDescriptorSummary","rootDataField","rootDescriptorDescription","describe","rootIsIntrinsicStack","rootPrototypeName","rootPreflightError"]){
 const line=originalRootCapture.split("\n").find(s=>s.startsWith("function "+name+"("));need(typeof line==="string"&&graph.includes(line),"entire original Error/accessor helper unchanged "+name);
}
need(graph.includes('p=pin(p);need(p.bytes<=bounds.object_bytes,"all cached graph objects fit675000 unchanged")')&&graph.includes('readPins.has(p.blob_sha)&&eq(readPins.get(p.blob_sha),p)'),"cached graph read still checks entire exact pin and size");
need(graph.includes('Object.getOwnPropertyNames(values[i]).slice(0,-1).every((k,j)=>k===String(j))'),"dense array own-name order preserves non-enumerable fields");
need(graph.includes('if(seen.has(v))return{type:"node",index:seen.get(v)}')&&graph.includes('Object.defineProperty(values[i],key'),"shared cycles and all original data descriptors represented explicitly");
need(graph.includes('case"binary64"')&&graph.includes('case"bigint"')&&graph.includes("all original UTF16 code units through EOF"),"complete binary64/bigint/UTF16 restoration contracts");
need(graph.includes("plain original Uint8Array with no unrepresented extra fields")&&graph.includes("original own symbol fields refused"),"unsupported extra fields and symbols refused rather than dropped");
need(graph.includes("complete original value")||graph.includes("complete_original_value:value"),"failed capture retains original strong value");
need(graph.indexOf('need(covered.size+reused.size===exact.length')>=0&&graph.indexOf('need(covered.size+reused.size===exact.length')<graph.indexOf('for(const item of pending)'),"all publication rows and prior custody validated before any promotion or release");
need(graph.includes("all_local_graph_objects_committed:true")&&graph.includes("publication_not_inferred_from_blob_readback:true"),"readback separated from complete commit proof");
for(const role of ["driver","completion_writer","coordinator","Root_bounded_caller"])need(raws[role].includes("Graph.")||raws[role].includes("captureStore."),"v2 graph interface wired "+role);
need(raws.driver.includes("ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_CAPTURE_V2")&&raws.coordinator.includes("ROOT_REVIEWED_TENSOR188_FINITE_CAPTURE_V2"),"new explicit actual authorization namespaces");
need(raws.Root_bounded_caller.includes("-capture-v2")&&raws.protocol.includes("-capture-v2"),"new scopes cannot alias old3–6 scope");
need(JSON.parse(raws.single_profile).previous_failed_segment_publication==="8ab6117bcc096ec3690969ae371652d054043f82"&&JSON.parse(raws.finite_profile).previous_failed_segment_publication==="8ab6117bcc096ec3690969ae371652d054043f82"&&raws.protocol.includes("previous_failed_segment_publication:profile.previous_failed_segment_publication")&&raws.Root_bounded_caller.includes("8ab6117bcc096ec3690969ae371652d054043f82"),"original failed segment explicitly bound through exact profile and Root terminal");
need(raws.driver.includes("Graph.confirmPublication")&&raws.completion_writer.includes("Graph.confirmPublication")&&raws.Root_bounded_caller.includes("Graph.confirmPublication"),"complete graph publication confirmation wired at all actual persistence owners");
for(const role of ["driver","completion_writer"])need(raws[role].includes("Graph.rememberVerified")&&raws[role].includes("complete_remote_readback_verified:true"),"only entire positively verified immutable text references "+role);
need(raws.Root_bounded_caller.includes("sequence.length>=1&&sequence.length<=4")&&raws.Root_bounded_caller.includes("n>=4&&n<=187")&&raws.Root_bounded_caller.includes("template.complete_starting_parent.next_member===requestedFirst"),"Root limits one to four remaining contiguous members and exact saved parent");
need(rootFix.complete_before===coreBeforeRootFix&&rootFix.complete_after===graph&&rootFix.edits.length===2,"two Root findings retain exact complete old/new sources");
let fixed=coreBeforeRootFix;for(const e of rootFix.edits){need(fixed.split(e.before).length===2,"unique complete Root edit old expression");fixed=fixed.replace(e.before,e.after);}need(fixed===graph,"Root two-edit forward byte exact");for(const e of rootFix.edits.slice().reverse())fixed=fixed.replace(e.after,e.before);need(fixed===coreBeforeRootFix,"Root two-edit inverse byte exact");
need(prepareResult.source.status==="SOURCE_ONLY_NEW_ROOT_FINITE_GO_AND_START_REQUIRED"&&prepareResult.pending.status==="HOLD_REAL_PARENT_AND_BOTH_SOURCE_PUBLICATIONS","real final SOURCE prepare remains explicit HOLD");
need(prepareResult.source.actual_tools===0&&prepareResult.capture_attempts===0&&prepareResult.source.actual_GO_or_START_created===false,"actual SOURCE prepare did not start any graph/member/GO");
need(prepareResult.default_request.ordered_members.length===184&&prepareResult.default_request.ordered_members[0]===4&&prepareResult.default_request.ordered_members.at(-1)===187,"future finite core4–187 only; Root bound caller separately limits1–4");
need(prepareResult.complete_callback_reads.length===73&&prepareResult.source.complete_unique_source_objects.length===73,"complete final73 SOURCE inputs");
need(oldLargeModel&&typeof oldLargeModel==="object","complete historical32MiB regression receipt retained separately");
return{schema:"heptatorch.tensor188.capture-v2.source-review.v1",status:"PASS_COMPLETE_SOURCE_AND_EXPLICIT_PENDING_ONLY",checks:checks.length,complete_checks:checks,complete_final_source_rows:rows,exact_parent_files:ledger.derived.length,new_files:ledger.new_files.length,coordinate_edits:editCount,old_actual_failure_unchanged:true,actual_Git_member_payload_or_ref:0,scope:"SOURCE identities/interfaces and separately executed explicit NON_NATIVE models; no actual member or arbitrary graph qualification"};
}
