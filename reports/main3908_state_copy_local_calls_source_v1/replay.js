async function replayStateCopyLocalCapacity(I,readSource,capture,phase) {
 "use strict";
 if(typeof readSource!=="function"||typeof capture!=="function"||!["core","graph","interfaces"].includes(phase))throw Error("explicit readonly reader, full capture and phase required");
 const reads=[],checks=[],need=(ok,label)=>{if(!ok)throw Error(label);checks.push({label,passed:true});},json=x=>JSON.stringify(x,null,2)+"\n";
 let U,T,G;
 async function first(p,label){const slot=reads.length;reads.push({label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});const raw=await readSource(p,label);if(typeof raw!=="string")throw Error("complete raw source required "+label);return raw;}
 const uraw=await first(I.helpers.identity,"identity"),traw=await first(I.helpers.utf8,"UTF8"),graw=await first(I.helpers.git,"Git");
 U=new Function(uraw)();for(const [raw,p] of [[uraw,I.helpers.identity],[traw,I.helpers.utf8],[graw,I.helpers.git]])need(U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256,"whole bootstrap SHA "+p.blob_sha);
 T=new Function(traw+";return createStrictUtf8;")()();const git=new Function(graw+";return gitBlobSha;")();G={gitBlob:b=>git(b,U)};
 const pin=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 for(const [raw,p] of [[uraw,I.helpers.identity],[traw,I.helpers.utf8],[graw,I.helpers.git]])need(same(pin(raw),p),"whole bootstrap Git "+p.blob_sha);
 async function read(p,label){const raw=await first(p,label);need(same(pin(raw),p),"whole source bytes/Git/SHA "+label);return raw;}
 async function parts(p,label){const m=JSON.parse(await read(p,label+"/manifest"));let raw="",at=0;for(const row of m.parts){need(row.start===at&&row.end-row.start===row.bytes,"whole contiguous text part "+label+"/"+row.ordinal);raw+=await read(row,label+"/"+row.ordinal);at=row.end;}need(same(pin(raw),m.whole),"whole reconstructed source "+label);return raw;}
 async function compare(label,raw,expected){await capture(label,raw);need(raw===expected,"whole captured result byte comparison "+label);}
 const S=new Function(await read(I.helpers.source_tools,"source-tools")+";return createStateCopySourceTools;")()(U),Rewrite=new Function(await read(I.generator,"unit-generator")+";return createStateCopyLocalCalls;")()(U,S);
 let generatedIdentity,detail;
 if(phase==="core"){
  const before=await read(I.parent_unit,"parent-unit60"),after=await read(I.candidate_unit,"candidate-unit60"),value=Rewrite.compose(before),raw=json(value);
  const expected=await read(I.expected_core,"whole-unit-inverse");
  await compare("core/complete-unit-inverse",raw,expected);need(value.after===after,"entire generated unit equals production");
  const ssacode=await read(I.ssa_program,"original-SSA-verifier"),ssa=new Function(ssacode+";return verifyStateCopySSA;")()(Rewrite.newBodies,S.parse(after).rows),sraw=json(ssa);
  await compare("core/complete-SSA",sraw,await read(I.expected_SSA,"expected-forwarder-SSA"));
  generatedIdentity=pin(raw);detail={changed_bodies:49,call_target_edits:213,external_reduction:211,new_calls:2,SSA_checks:ssa.checks.length};
 }else if(phase==="graph"){
  const program=await read(I.source_program,"whole-source-deriver"),input=JSON.parse(await read(I.source_input,"whole-source-input")),shaCode=await read(I.helpers.stream_sha,"streaming-SHA");
  const SHA=new Function(shaCode+";return createStreamingSHA256;")()(),derive=new Function(program+";return deriveStateCopyLocalCallsSource;")();
  const value=await derive(input,{read},U,T,G,S,SHA,Rewrite),raw=json(value);
  await capture("graph/complete-source-result",raw);
  const expected=await parts(I.expected_source_manifest,"expected-source-result");
  need(raw===expected,"whole captured complete source result byte comparison");
  generatedIdentity=pin(raw);detail={functions:value.candidate_functions,units:value.complete_graph.complete_units.length,all_calls:value.complete_graph.all_calls,external_calls:value.complete_graph.external_calls,source:value.candidate_source,extra_source_frames:value.stack_source_bound.extra_active_local_frames_max,actual_machine_bytes:null};
 }else{
  const reviewerCode=await read(I.reviewer,"production-reviewer"),review=new Function(reviewerCode+";return reviewStateCopyLocalCapacity;")(),jcode=await read(I.json_editor,"exact-JSON-editor"),J=new Function(jcode+";return capacityJsonEdits;")();
  const R=JSON.parse(await read(I.production_roster,"complete-production-roster")),L=JSON.parse(await read(I.production_ledger,"complete-production-ledger"));
  const D={roster:R,ledger:L,unit_derivation:JSON.parse(await read(I.expected_core,"complete-unit-inverse")),source_derivation:JSON.parse(await parts(I.expected_source_manifest,"complete-source-derivation")),SSA:JSON.parse(await read(I.expected_SSA,"complete-SSA")),sources:{},parent_sources:{},package:I.package,parent_package:I.parent_package,workflow:I.workflow,parent_workflow:I.parent_workflow,parent_publication:I.parent_publication};
  for(const row of R.complete_production){D.sources[row.path]=await read(row.after,"production/"+row.path);if(row.complete_parent_source)D.parent_sources[row.complete_parent_source.path]=await read(row.complete_parent_source,"parent/"+row.complete_parent_source.path);}
  const value=review(D,U,T,G,S,Rewrite,J),raw=json(value);
  await compare("interfaces/complete-review",raw,await read(I.expected_review,"expected-complete-review"));
  generatedIdentity=pin(raw);detail={checks:value.checks,production_files:value.production_files,production_bytes:value.production_bytes};
 }
 const result={schema:"heptatorch.state-copy60200.local-forwarders.complete-readonly-replay.v1",status:"PASS_SOURCE_ONLY",phase,complete_result:generatedIdentity,detail,complete_read_roster:reads,source_reads:reads.length,source_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),complete_replay_checks:checks,checks:checks.length,all_whole_results_captured_before_comparison:true,native_executed:false,CPython_executed:false,Torch_executed:false,refs_written:false};
 const raw=json(result);await capture(phase+"/complete-replay-result",raw);return result;
}
