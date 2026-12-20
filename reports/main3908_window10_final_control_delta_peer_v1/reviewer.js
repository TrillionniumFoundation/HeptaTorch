async function reviewWindow10FinalControlsDelta(input,bank){
"use strict";
const checks=[];function need(v,m){if(!v)throw Error("W10 final delta peer: "+m);checks.push(m);}
const raw=p=>{need(p&&typeof bank[p.blob_sha]==="string","complete input "+(p&&p.blob_sha));return bank[p.blob_sha];};
const U=new Function(raw(input.identity))(),T=new Function(raw(input.utf8)+";return createStrictUtf8();")(),G=new Function("return ("+raw(input.git)+");")()(T),git=s=>G.gitBlob(T.encode(s));
const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
for(const p of input.complete_sources){const s=raw(p),d=U.identity(s);need(d.bytes===p.bytes&&d.sha256===p.sha256&&git(s)===p.blob_sha,"whole source identity "+p.blob_sha);}
const author=JSON.parse(raw(input.author_ready)),roster=JSON.parse(raw(input.author_roster)),prior=JSON.parse(raw(input.prior_peer_ready)),ai=JSON.parse(raw(input.author_input));
need(roster.files.length===22&&roster.source_files===14&&roster.evidence_files===8,"final22 population");
need(new Set(roster.files.map(p=>p.path)).size===22&&roster.actual_START_or_GO_in_this_roster===false&&roster.refs_written===false,"unique SOURCE-only publication");
for(const p of roster.files)need(input.complete_sources.some(q=>same(p,q)),"whole publication bound "+p.path);
for(const [a,b]of [["reviewed_loader","complete_source_entry"],["reviewed_executor","complete_runner"],["reviewed_context","complete_context"],["reviewed_profile","complete_profile"],["reviewed_pending_input","complete_pending_input"]])need(same(prior[a],author[b]),"previous exact production unchanged "+a);
need(author.complete_current_window.blob_sha==="a6be81f0559ecded87cf23c8503786a657f544c4"&&author.complete_saved_sources.blob_sha==="6f9c40fb1c86bcbd379c33bb4ff2f21308f07bc5"&&author.complete_saved_stream_verifier.blob_sha==="ffc96fec8d83fad5b28b1fe24978ae7b70af54b6","Window Saved verifier unchanged");
need(author.independent_peer.author_new_fake_controls_not_in_this_peer===true,"earlier peer limitation retained");
const S={},role=n=>ai.complete_inputs.find(p=>p.role===n);
for(const n of ["identity","utf8","json","codec","plan_admission"])S[n]=raw(role("original/"+n));
S.original_window=raw(role("original/window"));for(const n of ["git","durable_io","saved_verifier","saved_sources","executor"])S[n]=raw(role("new/"+n));
const cs=raw(input.controls);
need(!cs.includes("tools.mcp__codex_apps__github_")&&cs.includes('const tools={')&&cs.includes('const transport={decodeChunks:'),"fake locally scoped tools and decoder only");
need(cs.includes('rawBytes=new Uint8Array([i+1,0,255]')&&cs.includes('NON_NATIVE_STOP_BEFORE_ANY_LOG_OR_PART'),"tiny binary and explicit stop before originals");
const r=await new Function(cs+";return checkMain3908Window10ContinuationControls;")()(S),s=JSON.stringify(r,null,2)+"\n";
need(s===raw(input.expected_controls),"complete23-case result byte equal");
need(r.checks===146&&r.complete_cases.length===23,"exact23 cases146 checks");
need(r.actual_tool_calls===0&&r.actual_log_or_part_reads===0&&r.actual_stream_decodes===0&&!r.actual_START_created&&!r.original_Window_receiver_invoked&&r.old_execution_status==="UNKNOWN","finite scope and old UNKNOWN");
const names=["NON_NATIVE_COMPLETE_SAVED27_AND_FAKE_NEW4","wrong old START","wrong entire saved index","wrong saved raw SHA","wrong interval offset","old27 cannot be skipped","wrong compressed chunk offset","extra original chunk field","wrong original compressed SHA","duplicate saved metadata decode","wrong saved publication label","first missing canonical pin mismatch","fifth new decode prohibited","NON_NATIVE_RUNNER_old-START","NON_NATIVE_RUNNER_old-GO","NON_NATIVE_RUNNER_bad-GO","NON_NATIVE_RUNNER_bad-START","NON_NATIVE_RUNNER_old-claim","NON_NATIVE_RUNNER_capture-undefined","NON_NATIVE_RUNNER_valid-authorization","NON_NATIVE_PENDING","NON_NATIVE_UNKNOWN_CREATE_null","NON_NATIVE_UNKNOWN_CREATE_undefined"];
need(JSON.stringify(r.complete_cases.map(c=>c.case))===JSON.stringify(names),"all exact23 scenarios and order");
const good=r.complete_cases[0];need(good.counts.reads===56&&good.counts.new_fake_decodes===4&&good.counts.new_fake_publications===4,"saved27 plus2 metadata56 reads and only4 fake new");
for(const c of r.complete_cases)need(c.actual_tools===0&&c.actual_streams===0,"non-native case "+c.case);
for(const c of r.complete_cases.filter(c=>c.case.startsWith("NON_NATIVE_RUNNER_")))need(c.status==="STOP_NEW_CONTINUATION_NO_AUTOMATIC_RETRY"&&!c.complete_IO_labels.includes("fixed-official/log"),"no original IO on refusal "+c.case);
const cap=r.complete_cases.find(c=>c.case==="NON_NATIVE_RUNNER_capture-undefined");need(cap.secondary_capture_error_types.includes("undefined")&&cap.capture_labels.includes("admitted-new-START"),"local complete START survives undefined capture");
for(const t of ["null","undefined"]){const c=r.complete_cases.find(c=>c.case==="NON_NATIVE_UNKNOWN_CREATE_"+t);
need(JSON.stringify(c.complete_fake_calls.map(x=>x.kind))==='["GET","CREATE","GET"]',"one readonly probe after unknown CREATE "+t);
need(c.complete_audit.quarantined===true&&c.complete_audit.unknown_creates.length===1,"quarantine despite successful probe "+t);
need(c.complete_audit.unknown_creates[0].complete_exception.complete_thrown_value.type===t,"complete typed raw throw "+t);
need(c.complete_audit.complete_IO.at(-1).status==="WHOLE_PUBLICATION_VERIFIED","full probe bytes confirmed without retry "+t);}
const sr=raw(input.author_reviewer);need(sr.includes('S.original_window=get("original/window")')&&sr.includes('["git","durable_io","saved_verifier","saved_sources","executor"]'),"author complete controls dependencies");
need(sr.includes('controlResult.complete_cases.length===23')&&sr.includes('controlResult.checks===146')&&sr.includes('JSON.stringify(controlResult,null,2)+"\\n"===get("expected/controls")'),"author complete output and census admission");
const ex=JSON.parse(raw(input.execution_interface));need(ex.current_GO===null&&ex.current_START===null&&ex.current_terminal===null&&!ex.actual_START_created,"final interface no actual");
need(ex.old_execution.status==="UNKNOWN"&&ex.planned_new_scope.allowed_inflate_ordinals.join(",")==="1019,1020,1021,1022"&&ex.planned_new_scope.file841_not_complete===true,"bounded plan with old UNKNOWN and841 deferred");
return {schema:"heptatorch.main3908.window10.final-controls-independent-peer.v1",status:"PASS_SOURCE_AND_23_FAKE_CONTROLS_DELTA_ONLY",checks:checks.length,complete_checks:checks,complete_controls:r,complete_control_result_identity:{blob_sha:git(s),...U.identity(s)},complete_author_ready:input.author_ready,complete_author_roster:input.author_roster,complete_prior_peer:input.prior_peer_ready,complete_whole_source_roster:input.complete_sources,previous131_and566_not_reexecuted:true,original_runtime_sources_changed:false,actual_log_or_part_reads:0,actual_original_inflate_calls:0,actual_START_or_GO_created:false,old_execution_status:"UNKNOWN",Python_native_Torch_or_refs:false};
}
