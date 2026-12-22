function deriveOriginal1bbComparisonRecovery(I,B,H) {
  "use strict";
  const checks=[], reads=[];
  function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
  function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
  function same(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
  function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","whole body exists "+pin.path);const actual=H.identity(raw);for(const key of ["blob_sha","bytes","sha256"])need(actual[key]===pin[key],"whole "+key+" "+pin.path);reads.push(pin);return raw;}
  function inventory(raw){const ms=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)];return Object.fromEntries(ms.map((m,i)=>[m[1],raw.slice(m.index,ms[i+1]?.index??raw.length)]));}
  need(I.schema==="heptatorch.original1bb-comparison-recovery-derivation-input.v1","fixed derivation schema");
  need(I.rows.length===2&&I.rows[0].role==="reader"&&I.rows[1].role==="workflow","only independent reader and workflow derived");
  const outputs=[];
  for(const row of I.rows){
    const before=read(row.before),actualAfter=read(row.after);let generated=before;
    need(row.edits.length===(row.role==="reader"?5:9),"fixed edit population "+row.role);
    for(const [i,e] of row.edits.entries()){need(Number.isSafeInteger(e.offset)&&e.offset>=0,"edit offset "+row.role+" "+i);need(generated.slice(e.offset,e.offset+e.before.length)===e.before,"complete before span "+row.role+" "+i);generated=generated.slice(0,e.offset)+e.after+generated.slice(e.offset+e.before.length);}
    need(generated===actualAfter,"whole actual after equals derived "+row.role);
    let inverse=generated;
    for(let i=row.edits.length-1;i>=0;i--){const e=row.edits[i];need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse span "+row.role+" "+i);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
    need(inverse===before,"whole original inverse "+row.role);
    outputs.push({role:row.role,before:row.before,after:row.after,edits:row.edits,complete_before:before,complete_after:generated,complete_inverse:inverse,inverse_identity:H.identity(inverse)});
  }
  const reader=outputs[0].complete_after,workflow=outputs[1].complete_after;
  const oldFns=inventory(outputs[0].complete_before),newFns=inventory(reader);
  need(I.unchanged_donor_helpers.length===19,"exact nineteen original helper/class definitions");
  const unchanged=[];
  for(const name of I.unchanged_donor_helpers){need(name!=="main"&&oldFns[name]===newFns[name],"unchanged complete donor definition "+name);unchanged.push({name,identity:H.identity(oldFns[name]),complete_source:oldFns[name]});}
  const inputRaw=read(I.runtime_input),input=JSON.parse(inputRaw);
  need(input.schema==="heptatorch.original1bb-comparison-artifact-input.v1","runtime input schema");
  need(input.run_id===51085122900&&input.job_id===157848933023&&input.original_head==="1bb9583520c20fac1f0e9158d353b49b8633d93d","fixed original run job and head");
  need(input.artifact.id===17581397689&&input.artifact.bytes===16826851287&&input.artifact.sha256==="7ae5a6740cc817526a4f4acf69351f55020829d87cc723b9aa85bb49d401fb84","one fixed complete original artifact");
  need(input.member_prefix==="hia-training4005-scalar-public/51085122900-1/"&&input.member_prefix_must_be_verified_in_actual_ZIP_before_reading===true,"exact original member prefix is checked at actual read");
  need(same(input.optimizer.cases,[{ordinal:21,name:"typed-load-f32-moments-to-f64"},{ordinal:22,name:"typed-load-f64-moments-to-f32"}]),"complete two original optimizer cases per worker");
  need(Object.keys(input.optimizer.workers).join(",")==="a,b,reference","original three worker roles");
  need(input.optimizer.custody_files.length===27&&new Set(input.optimizer.custody_files).size===27,"complete23 custody and4 remaining reference process files");
  need(input.permute.identity.bytes===773372413&&input.permute.identity.sha256==="0d175235501ddb3f42f4f4e0b14a076ff95b2de91406320ab389d15ccaf76699","whole original773MB permute report identity");
  need(input.permute.original_status==="SEMANTIC_DIFFERENCE_OBSERVED"&&input.permute.complete_projected_comparison_count===54,"original semantic difference and all54 comparisons preserved");
  for(const key of ["original_experiments_rerun","compiler_executed","native_executed","Torch_executed","numerical_qualification_granted"])need(input.execution_scope[key]===false,"no new execution claim "+key);
  need(input.execution_scope.large_report_decode_is_not_constant_memory===true&&input.execution_scope.actual_disk_or_memory_failures_remain_failures===true,"actual memory and disk failures remain failures");
  const runtime=[];
  need(I.runtime_pins.length===12&&new Set(I.runtime_pins.map(p=>p.path)).size===12,"twelve unique runtime source paths");
  for(const pin of I.runtime_pins){const raw=read(pin);runtime.push({pin,actual:H.identity(raw)});}
  need(same(input.source_snapshots,I.frozen_source_snapshots),"saved runtime input contains exact frozen source mapping");
  need(Object.keys(I.frozen_source_snapshots).length===9,"nine original source snapshots");
  for(const [role,row]of Object.entries(I.frozen_source_snapshots)){const a=read(row.original),b=read(row.frozen);need(a===b,"whole frozen source equals original "+role);need(I.runtime_pins.some(p=>same(p,row.frozen)),"frozen source included in runtime closure "+role);}
  const pinsMatch=/^          pins = (.+)$/m.exec(workflow);
  need(!!pinsMatch&&same(JSON.parse(pinsMatch[1]),I.runtime_pins),"workflow whole pin list equals all runtime sources");
  const triggerBlock=workflow.slice(workflow.indexOf("    paths:\n"),workflow.indexOf("\npermissions:\n"));
  const paths=[...triggerBlock.matchAll(/^      - ([^\n]+)$/gm)].map(m=>m[1]);
  need(paths.length===13&&new Set(paths).size===13,"exact thirteen triggers without evidence glob");
  need(same([...paths].sort(),[I.rows[1].after.path,...I.runtime_pins.map(p=>p.path)].sort()),"only own workflow and runtime source paths trigger");
  need(!paths.some(p=>p.includes("*")),"no wildcard evidence trigger");
  need((workflow.match(/^      - name:/gm)||[]).length===4,"four independent read-only workflow steps");
  need((workflow.match(/GH_TOKEN:/g)||[]).length===1&&workflow.includes("GH_TOKEN: ${{ github.token }}"),"token only in one download step");
  need(workflow.includes("--input-sha256 "+I.runtime_input.sha256),"exact whole input CLI pin");
  need(workflow.includes('original1bb-artifact-17581397689.zip')&&workflow.includes('path: ${{ runner.temp }}/original1bb-comparison-recovery/'),"one original ZIP and only selected output upload");
  need(workflow.includes("if: always()")&&workflow.includes("cancel-in-progress: false")&&workflow.includes("timeout-minutes: 60"),"complete failure preservation and fixed workflow limits");
  need(!/\b(?:subprocess|os\.system|Popen)\b/.test(reader),"no original experiment process launcher in reader");
  need(reader.includes("MAX_SELECTED_TOTAL = 6 << 30\nMAX_LARGE_MEMBER = 2 << 30\nMAX_PERMUTE_CONSOLE = 128 << 20\n"),"explicit selected disk/member/spool bounds");
  need(reader.includes("MAX_ARCHIVE = 16 << 30\n"),"original16GiB whole ZIP bound retained");
  need(reader.includes('worker["complete_population_progress"]')&&reader.includes('worker["complete_population_observation"]["complete_original_cases"]'),"complete original progress mirror checked");
  need(reader.includes('"COMPLETE_CASE_SAVED"'),"complete original durable case status checked");
  const originalMeta=JSON.parse(read(I.original_evidence.metadata));
  need(originalMeta.run_id===input.run_id&&originalMeta.job_id===input.job_id&&originalMeta.head_sha===input.original_head,"published original metadata same run job head");
  need(originalMeta.run.status==="completed"&&originalMeta.run.conclusion==="failure","original run failure is preserved");
  const originalArtifactResponse=JSON.parse(read(I.original_evidence.artifact_metadata));
  const artifact=originalArtifactResponse.structuredContent.artifacts.find(a=>a.id===input.artifact.id);
  need(!!artifact&&artifact.size_in_bytes===input.artifact.bytes&&artifact.digest==="sha256:"+input.artifact.sha256,"original complete artifact metadata agrees");
  need(artifact.workflow_run.id===input.run_id&&artifact.workflow_run.head_sha===input.original_head,"artifact original run and head agree");
  const terminalManifest=JSON.parse(read(I.original_evidence.terminal));
  need(terminalManifest!==null,"complete original terminal manifest is physically bound");
  return {schema:"heptatorch.original1bb-comparison-recovery-complete-derivation.v1",status:"COMPLETE_SOURCE_FORWARD_INVERSE_AND_RUNTIME_BINDINGS_ONLY",checks,check_count:checks.length,read_count:reads.length,physical_reads:reads,outputs,unchanged_donor_definitions:unchanged,runtime_sources:runtime,complete_runtime_input:inputRaw,original_artifact_metadata:artifact,scope:{one_read_only_original_ZIP:true,original_verdicts_preserved:true,whole_original_files_retained:true,raw_case_fields_not_normalized:true,complete54_original_projected_fields:true,large_JSON_memory_not_bounded:true,actual_disk_memory_failures_remain_failures:true},actual_execution:I.actual_execution};
}
