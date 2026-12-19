function reviewMain3777ActualActivation(preparation, actual, result, correction, bundle, published, U) {
"use strict";
const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
const eq=(a,b)=>canonical(a)===canonical(b), pin=raw=>U.identity(raw), checks=[];
function need(ok,label,detail){const row={ordinal:checks.length,label,pass:!!ok};if(detail!==undefined)row.detail=detail;checks.push(row);if(!ok){const e=new Error("activation source review: "+label);e.complete_checks=checks;throw e;}}
function same(a,b,label){need(eq(a,b),label);}
const ns="tools/current_runtime/main3777_streamed_linker_native_v1", files=new Map();
for(const f of result.complete_files){need(typeof f.content==="string"&&!files.has(f.path),"complete unique output: "+f.path);same(pin(f.content),{bytes:f.bytes,sha256:f.sha256},"whole output identity: "+f.path);files.set(f.path,f);}
need(files.size===41&&preparation.complete_files.length===12,"41 outputs from 12 prepared files");
need(published.head==="11a0b58bd03567152a9ab59b4de85af35909cd27"&&published.files.length===12,"exact published pending controller");
for(const p of preparation.complete_files){const f=published.files.find(x=>x.path===p.path);need(!!f&&f.content===p.content,"complete pending source equals fixed publication: "+p.path);same(pin(p.content),{bytes:p.bytes,sha256:p.sha256},"complete pending pin: "+p.path);if(!p.path.endsWith("/contract.json"))need(files.get(p.path).content===p.content,"prepared whole Python/README preserved: "+p.path);}
const c=result.complete_contract,old=JSON.parse(result.complete_original_contract),q=result.complete_qualified_linker;
same(old,preparation.complete_pending_contract,"original contract exact pending object");
need(result.complete_original_contract===preparation.complete_files.find(f=>f.path===ns+"/contract.json").content,"original contract exact complete bytes");
need(files.get(ns+"/contract.json").content===result.complete_current_contract,"final complete contract bytes");
same(JSON.parse(result.complete_current_contract),c,"final complete contract object");
const changed=["native_execution_enabled","linker","actual_native_identity","qualified_streamed_linker","recorded_builder","qualification","local_inputs","repository_inputs"];
same(Object.keys(old).sort(),Object.keys(c).sort(),"no implicit contract field deletion/addition");
for(const k of Object.keys(old))if(!changed.includes(k))same(c[k],old[k],"unchanged contract field: "+k);
for(const k of changed)need(!eq(c[k],old[k]),"explicit activation field: "+k);
same(q,bundle.complete_qualification,"whole actual qualification equals independently received Native bundle");
same(result.complete_actual_builder_derivation,bundle.complete_builder,"whole builder derivation equals received Native bundle");
same(q.native,{bytes:454656,sha256:"410f1890d5108d41ea212162fcee29b29ec084d38c348ed8bcf32e8f6f397196"},"exact received native linker");
same(c.linker,q.native,"contract linker equals actual linker");
same(c.actual_native_identity,q.native,"contract actual image identity");
same(c.qualified_streamed_linker,q,"contract complete qualification");
same(c.recorded_builder,{bytes:19784,sha256:"2ada46c48f90ebf8363b05f08287dc8f5137a0bcf2f9cb4d705e1aa211652b9c"},"exact eight-edit derived builder");
same(c.candidate,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"},"exact merged3777 source");
same(c.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"exact21-import Owner");
need(c.original_Owner_source.bytes===19708&&c.Owner_imports===21,"original and current Owner kept distinct");
need(c.functions===3777&&c.units===63&&c.total_native_defined_functions===3805&&c.global_exports===3788&&c.import_declarations===5513,"actual source and all63 unit counts preserved");
need(c.cold_builds===2&&c.expected_application_compiler_linker_children===128&&c.current_fresh_linker_builds===2&&c.current_fresh_linker_native_children===8,"runtime128 and new linker8 separately fixed");
same(c.original_global_source_prediction,{threshold:32768,predicate:"external_calls < 32768",external_calls:38026,accepted:false},"original global call gate remains false");
need(c.source_preparation_publication_commit==="f90bdb36d3288d4f289f7f92488443c49e04c5ff","fixed whole source preparation publication");
need(c.native_execution_enabled===true,"future native execution enabled after actual qualification");
for(const k of ["compiler_executed","linker_executed","application_executed","Torch_executed","runtime_qualified","historical_finite_linker_gate_reexecuted_this_run"])need(c[k]===false,"current execution not claimed: "+k);
need(result.actual_current_native_build_executed===false&&result.actual_current_application_executed===false&&result.Torch_executed===false&&result.no_workflow_dispatched===true,"source generation did not execute current program or workflow");
same(JSON.parse(files.get(ns+"/qualified-linker.json").content),q,"whole qualified-linker JSON");
same(JSON.parse(files.get(ns+"/native-build-edits.json").content),result.complete_actual_builder_derivation.ledger,"whole recorded builder ledger JSON");
need(Object.keys(old.repository_inputs).length===113&&Object.keys(c.repository_inputs).length===139,"26 whole historical files appended to113 fixed repository inputs");
for(const [path,p]of Object.entries(old.repository_inputs))same(c.repository_inputs[path],p,"old repository pin retained: "+path);
need(Object.keys(c.local_inputs).length===Object.keys(old.local_inputs).length+2,"only two local activation documents added");
for(const [path,p]of Object.entries(c.local_inputs)){const f=files.get(ns+"/"+path);need(!!f,"local source supplied: "+path);same(pin(f.content),p,"local source whole pin: "+path);if(path in old.local_inputs)same(p,old.local_inputs[path],"local source pin retained: "+path);}
const originalRows=new Map(bundle.complete_26_historical_inputs.map(x=>[x.name,x])),received=[];
need(Object.keys(actual.evidence).length===8&&Object.keys(actual.object_reports).length===18&&originalRows.size===26,"eight complete evidence and18 complete object reports");
for(const [group,target]of [["evidence",q.evidence],["object_reports",q.object_reports]])for(const [name,loc]of Object.entries(target)){const v=actual[group][name],o=originalRows.get(name),f=files.get(loc.path);need(!!v&&typeof v.raw==="string"&&!!o&&!!f,"complete actual input supplied: "+name);same(pin(v.raw),{bytes:loc.bytes,sha256:loc.sha256},"actual complete raw identity: "+name);same({bytes:o.bytes,sha256:o.sha256},{bytes:loc.bytes,sha256:loc.sha256},"independent original locator identity: "+name);need(o.qualified_path===loc.path&&v.origin.blob_sha===o.blob_sha&&f.original_blob_sha===o.blob_sha&&f.original_bytes_preserved===true&&f.content===v.raw,"original whole bytes and Git blob preserved: "+name);same(c.repository_inputs[loc.path],{bytes:loc.bytes,sha256:loc.sha256},"historical contract pin: "+name);received.push({name,path:loc.path,blob:o.blob_sha,bytes:loc.bytes,sha256:loc.sha256});}
same(received.reduce((n,x)=>n+x.bytes,0),6582153,"all26 received raw bytes");
const run=JSON.parse(actual.evidence.run.raw),jobs=JSON.parse(actual.evidence.jobs.raw),arts=JSON.parse(actual.evidence.artifacts.raw),comparison=JSON.parse(actual.evidence.comparison.raw),behavior=JSON.parse(actual.evidence.behavior.raw),job=jobs.jobs.find(j=>j.id===155684330402);
need(run.id===50455917374&&run.workflow_id===460078825&&run.run_attempt===1&&run.head_sha==="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"&&run.status==="completed"&&run.conclusion==="success","exact real successful gate run");
need(jobs.total_count===1&&job&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success","exact real gate job/attempt");
need(arts.total_count===1&&arts.artifacts.length===1&&arts.artifacts[0].id===17296874704&&arts.artifacts[0].expired===false&&arts.artifacts[0].workflow_run.id===run.id&&arts.artifacts[0].workflow_run.head_sha===run.head_sha,"exact real gate artifact metadata");
same({run:q.run_id,job:q.job_id,workflow:q.workflow_id,head:q.head_sha,attempt:q.attempt},{run:run.id,job:job.id,workflow:run.workflow_id,head:run.head_sha,attempt:run.run_attempt},"qualification bound to full official metadata");
need(comparison.candidate_native_children===8&&comparison.original_control_native_children===4&&comparison.independently_cold_compiled_candidate_builds===2,"historical native build counts remain8plus4");
need(behavior.actual_compiler_children===18&&behavior.actual_linker_children===24&&behavior.actual_generated_application_children===11&&behavior.actual_recorded_child_processes===53&&behavior.actual_response_frames===22&&behavior.cases.length===8,"historical actual53 children and22 frames");
need(behavior.old_inclusive_global32768_observed===true&&behavior.new_cross_object32769_observed===true&&behavior.hand_authored_ELF_objects===false,"actual original and streamed capacity behavior retained");
need(q.original_main3777_application_executed===false&&q.original_artifact_payload_downloaded_by_activation===false&&q.original_report_bytes_preserved===true&&q.original_physical_records_rewritten===false,"qualification receiving scope explicit");
const bd=result.complete_actual_builder_derivation,d=bd.complete_derivation;
need(d.edits.length===8,"eight explicit whole builder edits");
let current=d.complete_original;
for(const e of d.edits){same(pin(current),e.before_source,"builder edit before"+e.ordinal);need(current.indexOf(e.before)===e.at&&current.lastIndexOf(e.before)===e.at,"builder edit unique original coordinate"+e.ordinal);current=current.slice(0,e.at)+e.after+current.slice(e.at+e.before.length);same(pin(current),e.after_source,"builder edit after"+e.ordinal);}
need(current===d.complete_current&&current===bd.complete_source,"complete builder forward");
same(pin(current),c.recorded_builder,"complete derived builder whole pin");
for(const e of [...d.edits].reverse()){need(current.indexOf(e.after)===e.at&&current.lastIndexOf(e.after)===e.at,"builder inverse unique coordinate"+e.ordinal);current=current.slice(0,e.at)+e.before+current.slice(e.at+e.after.length);}
need(current===d.complete_original,"complete builder inverse");
need(bd.ledger.Owner_support_unchanged===false&&bd.ledger.exact_Owner_support_identity_rebound===true,"Owner rebinding not claimed unchanged");
same(bd.ledger.original_Owner_source,c.original_Owner_source,"builder original Owner identity");
same(bd.ledger.candidate_Owner_source,c.Owner_source,"builder current Owner identity");
same(bd.ledger.qualified_native,q.native,"builder actual linker identity");
need(bd.complete_source.includes('child_environment = {"PATH": ""}')&&bd.complete_source.includes("child_timeout = 120")&&bd.complete_source.includes('"stdout_EOF": False, "stderr_EOF": False'),"original child emptyPATH timeout and EOF recording preserved");
need(correction.complete_original===preparation.complete_workflow_generator&&correction.edits.length===1,"single whole workflow-generator correction");
const ce=correction.edits[0];need(ce.before==="raw.includes('    env:\\n')"&&ce.after==="/^    env:\\r?$/m.test(raw)","exact unanchored-to-line-anchored guard edit");
need(correction.complete_original.indexOf(ce.before)===ce.at&&correction.complete_original.lastIndexOf(ce.before)===ce.at,"guard original unique coordinate");
need(correction.complete_original.slice(0,ce.at)+ce.after+correction.complete_original.slice(ce.at+ce.before.length)===correction.complete_current,"whole guard forward");
need(correction.complete_current.replace(ce.after,ce.before)===correction.complete_original&&correction.complete_current.slice(0,ce.at)+ce.before+correction.complete_current.slice(ce.at+ce.after.length)===correction.complete_original,"whole guard global and coordinate inverse");
same(pin(correction.complete_current),correction.current,"corrected guard generator whole identity");
const w=result.complete_workflow_derivation,wf=w.workflow,split=s=>s.split(/^      -\r?\n/m).slice(1),steps=split(wf),parents=split(w.complete_original_workflow);
need(steps.length===15&&w.steps===15,"fifteen complete workflow steps");
need(w.complete_original_workflow===preparation.complete_original_gate_workflow,"exact fixed gate parent workflow");
need(steps[1]===parents[1]&&steps[2]===parents[2]&&steps[1].includes(c.baseline_commit)&&steps[2].includes(c.upstream_commit),"two whole fixed checkout steps preserved");
need(w.whole_preserved_baseline_checkout.includes(c.baseline_commit)&&w.whole_preserved_upstream_checkout.includes(c.upstream_commit),"preservation proof carries exact fixed parents");
same(pin(wf),w.identity,"complete workflow whole identity");
need(files.get(w.workflow_path).content===wf&&w.workflow_path===c.workflow_path,"unique final workflow path and bytes");
need(wf.includes("    timeout-minutes: 360")&&c.job_timeout_minutes===360,"original full job timeout retained");
need(!/^    env:\r?$/m.test(wf)&&wf.includes('    env:\n'),"actual old guard false-positive distinguished from job env");
need(/^    env:\r?$/m.test("    env:\n")&&!/^    env:\r?$/m.test("        env:\n"),"precise four-space rejection and step-level acceptance");
need(!wf.includes("        env:\n          ROOT:")&&correction.complete_current.includes('raw.includes("        env:\\n          ROOT:")'),"existing ROOT guard retained");
const expectedPhases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
for(const [i,phase]of expectedPhases.entries())need(steps[i+3].includes("--phase "+phase+" ")&&!steps[i+3].includes("continue-on-error"),"real fixed normal phase"+phase);
need(!wf.includes("--phase behavior"),"historical finite behavior not rerun");
need(steps[10].includes('if: "always()"')&&steps[10].includes("--phase custody"),"failure custody always preserved");
need(steps[11].includes('if: "always()"')&&steps[11].includes("--contract-sha256 "+pin(result.complete_current_contract).sha256),"failure archive always and exact activated contract");
need(steps[12].includes('if: "always()"')&&steps[13].includes("steps.upload.outcome == 'failure'")&&steps[14].includes('"earlier_failure_conclusions_changed":False'),"bounded upload retry preserves prior failures");
need(w.planned_runtime_children===128&&w.planned_fresh_linker_children===8&&w.runtime_modules_per_cold===63&&w.planned_independent_objects===126,"planned real child counts remain separate");
need(w.current_finite_linker_behavior_rerun===false&&w.application_executed===false&&w.Torch_executed===false&&w.workflow_dispatched_by_generation===false,"workflow plan not represented as execution");
const pre=w.full_preflight_pins;need(w.preflight_files===153&&Object.keys(pre).length===153,"153 full preflight pins");
for(const [path,p]of Object.entries(c.repository_inputs))same(pre[path],p,"preflight repository pin: "+path);
for(const [name,p]of Object.entries(c.local_inputs))same(pre[ns+"/"+name],p,"preflight local pin: "+name);
same(pre[ns+"/contract.json"],pin(result.complete_current_contract),"preflight exact activated contract");
for(const [path,p]of Object.entries(pre))need(wf.includes(JSON.stringify(path)+": {")&&wf.includes(p.sha256),"workflow full preflight contains identity: "+path);
return {schema:"heptatorch.main3777.actual-activation-finite-source-review.v1",status:"PASS_ACTUAL_INPUT_BOUND_ACTIVATION_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_received_inputs:received,complete_output_identities:result.complete_files.map(f=>({path:f.path,...pin(f.content),original_blob_sha:f.original_blob_sha??null})),actual_gate:{run:run.id,job:job.id,head:run.head_sha,attempt:run.run_attempt,native:q.native,historical_behavior_children:53,historical_tool_build_children:12},future_runtime:{source:c.candidate,Owner:c.Owner_source,units:63,runtime_build_children:128,fresh_linker_build_children:8,native_execution_pending:true},guard_correction:{original:correction.original,current:correction.current,edits:correction.edits,actual_old_guard_false_positive:true},Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,workflow_dispatched:false,original101_transport_or_semantic_checks_repeated:false,refs_modified:false};
}