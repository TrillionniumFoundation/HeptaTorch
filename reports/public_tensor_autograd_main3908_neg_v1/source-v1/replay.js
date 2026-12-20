async function replayNegationSourcePackage(input,readBlobRawString,onPhase) {
 if(typeof readBlobRawString!=="function")throw Error("complete raw-string Git reader required");
 const rawCache=new Map(),reads=[];let U,UTF8,G;
 function need(x,label){if(!x)throw Error(label);}
 async function bootstrap(pin,label){const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","whole bootstrap raw "+label);rawCache.set(pin.blob_sha,raw);reads.push({role:label,...pin});return raw;}
 const idRaw=await bootstrap(input.utilities.identity,"identity"),utfRaw=await bootstrap(input.utilities.utf8,"strict UTF8"),gitRaw=await bootstrap(input.utilities.git_identity,"Git blob identity");
 U=new Function(idRaw)();UTF8=new Function(utfRaw+"\nreturn createStrictUtf8;")()();G=new Function("return ("+gitRaw+");")()(UTF8);
 function check(raw,pin,label){need(typeof raw==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"complete pin "+label);const id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G.gitBlob(UTF8.encode(raw))===pin.blob_sha,"full UTF8/SHA/Git identity "+label);}
 check(idRaw,input.utilities.identity,"identity");check(utfRaw,input.utilities.utf8,"UTF8");check(gitRaw,input.utilities.git_identity,"Git");
 async function read(pin,label){if(rawCache.has(pin.blob_sha)){const raw=rawCache.get(pin.blob_sha);check(raw,pin,label);return raw;}const raw=await readBlobRawString(pin.blob_sha);check(raw,pin,label);rawCache.set(pin.blob_sha,raw);reads.push({role:label,...pin});return raw;}
 async function phase(name){if(onPhase)await onPhase({phase:name,unique_whole_reads:reads.length});}
 const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/";
 need(input.schema==="heptatorch.public.neg-source-replay-inputs.v1"&&input.only_source_replay===true,"fixed source replay inputs");
 const parent={};for(const row of input.complete_parent_sources)parent[row.path]=await read(row,"parent/"+row.path);
 const gen={};for(const[name,pin]of Object.entries(input.generators))gen[name]=new Function("return ("+await read(pin,"complete generator/"+name)+");")();
 const api=gen.API(parent[N+"package/heptatorch/tensors.py"],parent[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"],U);
 const fixture=gen.fixtures(parent[T+"autograd-fixtures.json"],U),consumers=gen.consumers(parent,fixture.raw,U);
 const ei=JSON.parse(await read(input.extension_input,"complete extension generation input"));
 need(ei.complete_parent_API===parent[N+"package/heptatorch/tensors.py"]&&ei.complete_current_API===api.API
  &&ei.complete_parent_profile===parent[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]&&ei.complete_current_profile===api.profile
  &&ei.complete_parent_fixture===parent[T+"autograd-fixtures.json"]&&ei.complete_current_fixture===fixture.raw
  &&JSON.stringify(ei.complete_API_edits)===JSON.stringify(api.complete_edits),"original/current full extension input join");
 const extension=gen.extension(ei,U),extensionRaw=typeof extension==="string"?extension:JSON.stringify(extension,null,2)+"\n";
 const negSource=await read(input.handwritten_sources.neg_source,"complete new neg source checker"),README=await read(input.handwritten_sources.README,"complete new README"),INTEGRATION=await read(input.handwritten_sources.INTEGRATION,"complete new integration instructions");
 const componentFiles={...consumers.files,[N+"package/heptatorch/tensors.py"]:api.API,[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]:api.profile,
 [T+"autograd-fixtures.json"]:fixture.raw,[R+"fixtures.json"]:fixture.raw,[N+"neg-extension.json"]:extensionRaw,[T+"neg_source.py"]:negSource},componentEdits={};
 for(const[path,row]of Object.entries(consumers.derivations))componentEdits[path]={parent_identity:row.parent_identity,current_identity:row.current_identity,complete_edits:row.complete_edits};
 componentEdits[N+"package/heptatorch/tensors.py"]={parent_identity:api.parent_API,current_identity:api.current_API,complete_edits:api.complete_edits};
 function whole(path,current,label){componentEdits[path]={parent_identity:U.identity(parent[path]),current_identity:U.identity(current),complete_edits:[{label,offset:0,before:parent[path],after:current}]};}
 whole(N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",api.profile,"exact neg profile extension");
 whole(T+"autograd-fixtures.json",fixture.raw,"all32 original cases plus exact eight neg trajectories");whole(R+"fixtures.json",fixture.raw,"all32 original cases plus exact eight neg trajectories");
 const ii={schema:"heptatorch.public.neg-integration-complete-input.v1",base_publication:input.base_publication,
 complete_getw_parent_roster:JSON.parse(await read(input.getw_parent_roster,"exact required getw parent roster")),complete_parent_sources:parent,complete_component_files:componentFiles,
 complete_component_edits:componentEdits,complete_neg_extension:extensionRaw,complete_neg_source:negSource,complete_README:README,complete_INTEGRATION:INTEGRATION};
 const result=gen.integration(ii,U),roster=JSON.parse(await read(input.production_roster,"complete final23 production roster"));
 need(roster.files.length===23&&Object.keys(result.files).length===23,"23 complete outputs");
 for(const row of roster.files){need(typeof result.files[row.path]==="string","all output paths present");check(result.files[row.path],row,"derived output/"+row.path);need(await read(row,"expected full production/"+row.path)===result.files[row.path],"byte-exact complete source replay/"+row.path);}
 const ledgerRaw=JSON.stringify(result.complete_file_derivations,null,2)+"\n";need(ledgerRaw===await read(input.complete_derivations,"all21 complete source derivations"),"complete full53-edit ledger byte-exact");
 await phase("all23 complete outputs and all53 full inverses");
 const context={baseline:await read(input.context.baseline,"complete unchanged8 baseline"),current_ABI:await read(input.context.current_ABI,"complete current221 selected ABI"),plan:await read(input.context.plan,"complete original64 source plan"),modules:{}};
 for(const row of input.context.modules)context.modules[row.path]=await read(row,"whole source module/"+row.path);
 const reviewer=new Function("return ("+await read(input.source_reviewer,"complete author source reviewer")+");")();
 const report=reviewer({complete_parent_sources:parent,complete_result:result,context,production_roster:roster},U),reportRaw=JSON.stringify(report,null,2)+"\n";
 need(reportRaw===await read(input.source_review_result,"complete expected1413 source result"),"whole source review output byte-exact");await phase("complete source/interface review");
 const math=new Function("return ("+await read(input.math_reviewer,"complete exact fixture dyadic reviewer")+");")()(fixture.raw,U),mathRaw=JSON.stringify(math,null,2)+"\n";
 need(mathRaw===await read(input.math_result,"complete expected692 mathematical model"),"whole exact fixture review byte-exact");
 const merge=JSON.parse(await read(input.merge_history,"complete preserved22 to23 merge history"));
 need(merge.complete_current_integration_generator===rawCache.get(input.generators.integration.blob_sha)&&merge.complete_control_before===parent[T+"getw_source_controls.py"]
  &&merge.complete_control_after===result.files[T+"getw_source_controls.py"]&&merge.complete_current23_contract===result.files[N+"contract.json"]
  &&merge.complete_current23_workflow===result.files[".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml"],"complete merge history joins exact final source");
 const me=merge.generator_edit,mg=merge.complete_old_integration_generator,ng=merge.complete_current_integration_generator;
 need(mg.slice(me.offset,me.offset+me.before.length)===me.before&&mg.slice(0,me.offset)+me.after+mg.slice(me.offset+me.before.length)===ng
  &&ng.slice(me.offset,me.offset+me.after.length)===me.after&&ng.slice(0,me.offset)+me.before+ng.slice(me.offset+me.after.length)===mg,"full integration generator correction two-way");
 const history=JSON.parse(await read(input.reader_history,"preserved source-reviewer spelling failure"));
 need(history.complete_current_program===rawCache.get(input.source_reviewer.blob_sha)&&history.production_changed===false,"reader-only spelling history exact source");
 const he=history.complete_edit,hp=history.original_complete_program,hn=history.complete_current_program;
 need(hp.slice(he.offset,he.offset+he.before.length)===he.before&&hp.slice(0,he.offset)+he.after+hp.slice(he.offset+he.before.length)===hn
  &&hn.slice(0,he.offset)+he.before+hn.slice(he.offset+he.after.length)===hp,"full reviewer spelling two-way correction");
 await phase("source replay completed; no Python/native/Torch execution");
 const out={schema:"heptatorch.public.tensor-neg-complete-source-replay.v1",status:"PASS_COMPLETE_FROZEN_NEG_SOURCE_REPLAY_ONLY",
 complete_source_review:report,complete_dyadic_fixture_model:math,complete_production_roster:roster,complete_source_derivation_identity:U.identity(ledgerRaw),complete_fresh_read_identities:reads,
 counts:{unique_whole_Git_reads:reads.length,whole_bytes_read:reads.reduce((n,r)=>n+r.bytes,0),production_files:23,source_checks:report.counts.checks,dyadic_checks:math.complete_checks.length,source_edits:53,workflow_steps:52},
 all23_production_outputs_byte_equal:true,full_source_review_and_math_result_byte_equal:true,original32_cases_and8_baseline_preserved:true,original22_candidate_and_failed_source_reader_preserved:true,
 required_getw_parent_roster:input.getw_parent_roster,CPython_executed:false,native_executed:false,Torch_executed:false,numeric_qualified:false,full_frontend_qualified:false,refs_written:false,workflow_dispatched:false};
 rawCache.clear();return out;
}