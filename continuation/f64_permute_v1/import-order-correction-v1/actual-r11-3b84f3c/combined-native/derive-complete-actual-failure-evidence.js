function createCombinedActualFailureEvidence(H) {
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 async function run(I,readWhole) {
  const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
  async function read(p){const raw=await readWhole(p);need(typeof raw==="string","whole UTF8 input "+p.path);need(["blob_sha","bytes","sha256"].every(k=>H.identity(raw)[k]===p[k]),"complete three identities "+p.path);return raw;}
  async function logical(p){const m=JSON.parse(await read(p));need(m.schema==="heptatorch.actual-complete-UTF8-parts.v1"&&m.truncated===false&&m.part_count===m.parts.length,"whole manifest and exact physical count");let text="",offset=0;for(let i=0;i<m.parts.length;i++){const part=m.parts[i];need(part.ordinal===i&&part.offset_bytes===offset,"ordered physical part "+i);const raw=await read(part.pin);offset+=H.utf8(raw).length;text+=raw;}need(["blob_sha","bytes","sha256"].every(k=>H.identity(text)[k]===m.logical_identity[k]),"complete logical reassembly");return text;}
  const terminal=await logical(I.terminal_manifest),tool=JSON.parse(await logical(I.tool_manifest));
  need(tool.isError!==true&&tool.structuredContent.content===terminal,"complete original tool return equals entire decoded terminal");
  const run=JSON.parse(await read(I.run)),jobs=JSON.parse(await read(I.jobs)),artifacts=JSON.parse(await read(I.artifacts));
  const job=jobs.jobs.find(x=>x.id===I.job_id);
  need(run.id===I.run_id&&run.head_sha===I.head_sha&&run.path===I.workflow_path&&run.status==="completed"&&run.conclusion==="failure","actual immutable completed failed run");
  need(job&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="failure","actual same-head completed failed job");
  const failures=job.steps.filter(x=>x.conclusion==="failure").map(x=>x.number),skips=job.steps.filter(x=>x.conclusion==="skipped").map(x=>x.number);
  need(same(failures,[47,52,54,55,56,66]),"complete actual failed step set");
  need([48,49,50,51].every(x=>skips.includes(x)),"dependent larger populations were skipped");
  need([9,10,13,14,15,16,17,43,44,45,46,53,59,60,62,63,64,65,67,68].every(n=>job.steps.find(x=>x.number===n)?.conclusion==="success"),"actual source/build/lowlevel/install/view/archive steps succeeded");
  const P=Function(await read(I.general_parser)+";return createView44TerminalEvidenceParser")()(H);
  const D=Function(await read(I.public_decoder)+";return createCompletePublicTerminalDecoder")()(H);
  const parsed=P.parseTerminal(terminal),decoded=D.decode(terminal);
  const parsedResult={schema:"heptatorch.actual.complete-terminal-JSON-and-marker-parse.v1",line_count:parsed.line_count,complete_JSON_objects:parsed.objects,complete_plain_pass:parsed.plain_pass,complete_markers:parsed.markers};
  need(JSON.stringify(parsedResult,null,2)+"\n"===await read(I.expected_JSON_parse),"complete actual JSON parse byte equality");
  need(JSON.stringify(decoded,null,2)+"\n"===await logical(I.expected_public_decode_manifest),"complete public selected-field decode byte equality");
  const lines=terminal.split(/\r?\n/),actual=[];let group=0;
  for(let i=0;i<lines.length;i++){const text=lines[i].replace(/^\d{4}-\d\d-\d\dT\S+\s/,"");if(text.startsWith("##[group]")){group++;continue;}if(text==="##[endgroup]"){group=Math.max(0,group-1);continue;}if(!group)actual.push({line:i+1,text,original:lines[i]});}
  const traces=[];for(let i=0;i<actual.length;i++)if(actual[i].text==="Traceback (most recent call last):"){let j=i;while(j<actual.length&&!/^(?:[A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception)|AssertionError|ValueError):/.test(actual[j].text))j++;need(j<actual.length,"complete traceback terminal");traces.push(actual.slice(i,j+1));}
  need(traces.length===10,"all actual original traceback blocks");
  const statuses=parsed.objects.filter(o=>o.value&&typeof o.value==="object"&&!Array.isArray(o.value)&&typeof o.value.status==="string");
  const find=(status)=>statuses.filter(o=>o.value.status===status);
  const cold=find("PASS_NATIVE_BUILD_ONLY"),low=find("PASS_STATE_COPY_NATIVE55_ONLY"),owners=find("PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY"),reference=find("PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY");
  need(cold.length===2&&cold.every(o=>o.value.functions===4005&&o.value.units_planned===64),"two actual 4005-function 64-object builds");
  need(low.length===2&&low.every(o=>o.value.cases===55),"both actual lowlevel 55-case runs");
  need(owners.length===1&&owners[0].value.native_processes===17,"actual original17 Owner applications");
  need(reference.length===1&&reference[0].value.exact_common_comparisons===82,"actual exact82 lowlevel reference comparisons");
  need(parsed.plain_pass.filter(o=>o.exact_text==="PASS_COMPLETE_UNIFIED_OPTIMIZER_NATIVE").length===2&&parsed.plain_pass.filter(o=>o.exact_text==="PASS_COMPLETE_UNIFIED_OPTIMIZER_FIXED_REFERENCE").length===1,"two native optimizer observations and one fixed-reference observation printed before reader failure");
  const image=find("PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY")[0].value.image;
  const source=find("PASS_COMPLETE_MSE_SCALAR_VIEW44_NATIVE_SOURCE_PREPARATION_ONLY")[0].value.source;
  need(source.bytes===13330061&&source.sha256==="d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1","actual current source pair");
  const saved=decoded.complete_projection_population.find(x=>x.role==="retained-root-Saved"),sub=decoded.complete_projection_population.find(x=>x.role==="sub12");
  need(saved&&sub&&decoded.complete_projection_population.length===2,"all two actually transported complete selected-field projections");
  need(saved.complete_projection_value.status==="FAIL"&&saved.complete_projection_value.actual_comparisons===0,"Saved public comparison was not granted");
  const permute=actual.find(x=>x.text.startsWith("COMPLETE_FIXED27_ACTUAL_OBSERVATION "));
  need(permute,"actual fixed27 terminal metadata");
  const permuteValue=JSON.parse(permute.text.slice("COMPLETE_FIXED27_ACTUAL_OBSERVATION ".length));
  need(permuteValue.status==="FAIL"&&permuteValue.numeric_qualified===false&&actual.some(x=>x.text==="SEMANTIC_DIFFERENCE_OBSERVED"),"fixed27 semantic difference is preserved as failed equality gate");
  const archiveSteps=job.steps.filter(x=>[59,60,63,64,65,67,68].includes(x.number)).map(x=>({...x,elapsed_seconds:(Date.parse(x.completed_at)-Date.parse(x.started_at))/1000}));
  return {schema:"heptatorch.actual.complete-combined-failure-evidence.v1",run_id:run.id,job_id:job.id,head_sha:run.head_sha,workflow_path:run.path,status:"ACTUAL_COMPLETED_FAILURE_WITH_SCOPED_LOWER_LAYER_SUCCESSES",terminal_identity:H.identity(terminal),check_count:checks.length,checks,complete_steps:job.steps,run_started_at:run.run_started_at,job_started_at:job.started_at,job_completed_at:job.completed_at,job_elapsed_seconds:(Date.parse(job.completed_at)-Date.parse(job.started_at))/1000,complete_archive_steps_with_elapsed_time:archiveSteps,failed_steps:failures,skipped_steps:skips,actual_source:source,actual_image:image,actual_completed_layers:{original_SOURCE_and_activation:true,two_cold_64_objects:true,ELF_and_original_Owner_entry:true,lowlevel_native_cases_each_cold:55,lowlevel_original_owned_processes:17,lowlevel_reference_comparisons:82,public_dtype_original_entries:true,new_image_public_installation:true,optimizer_worker_observations_native:2,optimizer_worker_observations_fixed_reference:1,optimizer_final_comparison_completed:false,original135_all270_completed:false,dependent126_MSE_reductions_scalar_populations_completed:false,retained_Saved_final_comparison_completed:false,view5_step_success:true,Sub12_Sub18_MSE20_completed:false,permute27_observed_semantic_difference:true,permute27_numeric_qualified:false},complete_original_traceback_blocks:traces,complete_observed_pass_markers:parsed.plain_pass,complete_other_diagnostic_markers:actual.filter(x=>/^(COMPLETE_DIAGNOSTIC_OBSERVATION_|SEMANTIC_DIFFERENCE_OBSERVED|MATCH_OBSERVED|COMPLETE_FIXED27_ACTUAL_OBSERVATION)/.test(x.text)),fixed27_final_terminal:{line:permute.line,original:permute.original,value:permuteValue},complete_public_report_transport_events:decoded.complete_public_records.filter(x=>["REPORT_TRANSPORT_REFUSED","REPORT_NOT_CREATED","TRANSPORT_COMPLETE"].includes(x.complete_record.event)),complete_public_decoder_manifest:I.expected_public_decode_manifest,complete_all_JSON_parse:I.expected_JSON_parse,source_deductions:I.source_deductions,complete_artifact_metadata:artifacts,artifact_archives_downloaded:false,complete_original135_or_fixed27_artifact_bodies_reconstructed:false,old_image_qualification_transferred:false,full_PyTorch_qualification_granted:false};
 }
 return {run};
}
