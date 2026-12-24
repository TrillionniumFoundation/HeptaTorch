async function verifyMeanComparisonAnalyzerCandidate(H,IO,I){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),checks=[],census=[];
 function need(v,n){if(!v)throw Error("mean analyzer candidate review: "+n);checks.push({name:n,status:"PASS"});}
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function whole(pin,role){const raw=await IO.read(pin);need(eq(H.identity(raw),identity(pin)),"whole three identities "+role);census.push({role,pin,whole:true});return raw;}
 need(I.schema==="heptatorch.mean-analyzer.candidate-review-input.v1","fixed review input schema");
 const roles=["analyzer","contract","controls","control_summary","synthetic_manifest"],raws={};
 const results=await Promise.allSettled(roles.map(async role=>({role,raw:await IO.read(I.files[role])})));
 for(let i=0;i<results.length;i++){need(results[i].status==="fulfilled","complete candidate body "+roles[i]);const x=results[i].value;need(eq(H.identity(x.raw),identity(I.files[x.role])),"candidate three identities "+x.role);raws[x.role]=x.raw;census.push({role:x.role,pin:I.files[x.role],whole:true});}
 const contract=JSON.parse(raws.contract),sources={};
 const sourceResults=await Promise.allSettled(Object.entries(contract.sources).map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
 for(let i=0;i<sourceResults.length;i++){need(sourceResults[i].status==="fulfilled","whole fixed original source "+i);const x=sourceResults[i].value;need(eq(H.identity(x.raw),identity(x.pin)),"fixed original three identities "+x.role);sources[x.role]=x.raw;census.push({role:"original/"+x.role,pin:x.pin,whole:true});}
 const create=Function("return "+raws.analyzer)(),controls=Function("return "+raws.controls)();
 const actual=controls(H,create,raws.contract,sources),summaryRaw=JSON.stringify(actual.summary,null,2)+"\n";
 need(summaryRaw===raws.control_summary,"whole original sealed synthetic control results byte-identical");
 need(actual.summary.control_count===60&&actual.summary.status==="PASS_HOSTED_SYNTHETIC_ANALYZER_CONTROLS_ONLY","all60 actual hosted synthetic controls");
 for(const flag of ["actual_CPython","actual_native","actual_Torch","actual_HIA","qualification_granted"])need(actual.summary[flag]===false,"synthetic no-execution scope "+flag);
 need(actual.summary.actual_original_reports_read===0,"zero actual six-report reads during candidate controls");
 const manifest=JSON.parse(raws.synthetic_manifest);
 need(manifest.schema==="heptatorch.synthetic-mean-analysis.complete-parts.v1"&&manifest.evidence_kind==="SYNTHETIC_TEST_ONLY"&&manifest.parts.length===8&&manifest.aggregate_blob_created===false,"fixed complete synthetic eight-part declaration");
 let joined="",offset=0;
 const parts=await Promise.allSettled(manifest.parts.map(async row=>({row,raw:await IO.read(row.pin)})));
 for(let i=0;i<parts.length;i++){need(parts[i].status==="fulfilled","complete synthetic part "+(i+1));const {row,raw}=parts[i].value;need(row.ordinal===i+1&&row.offset_bytes===offset&&eq(H.identity(raw),identity(row.pin)),"ordered entire synthetic part "+(i+1));need(row.pin.bytes>0&&row.pin.bytes<=400000,"bounded complete part "+(i+1));joined+=raw;offset+=row.pin.bytes;census.push({role:"synthetic-part/"+(i+1),pin:row.pin,whole:true});}
 need(eq(H.identity(joined),manifest.complete_identity)&&offset===3192101,"complete original synthetic result three identities3192101B");
 need(joined===actual.complete_positive_raw,"fresh complete synthetic analysis equals every retained byte");
 need(eq(actual.summary.complete_positive_analysis_identity,manifest.complete_identity),"summary binds whole generated synthetic output");
 need(actual.complete_positive_analysis.top_level_comparison_rows===442&&actual.complete_positive_analysis.nested_original_AD_aliases===284&&actual.complete_positive_analysis.total_unequal_rows===58&&actual.complete_positive_analysis.total_unequal_leaves===58,"complete original-plan synthetic population and exact differences");
 return {schema:"heptatorch.mean-analyzer.candidate-review-finding.v1",status:"PASS_COMPLETE_HOSTED_SYNTHETIC_ANALYZER_REPLAY_ONLY",base:I.base,review_checks:checks.length,complete_checks:checks,whole_inputs:census.length,whole_input_bytes:census.reduce((s,x)=>s+x.pin.bytes,0),complete_whole_input_census:census,complete_synthetic_controls:actual.summary,complete_synthetic_analysis:manifest,analyzer_api:"createMeanComparisonAnalyzer(H, contractRaw, originalSourceBodies).analyzeActual(manifestPin, manifestRaw, sixRawBodiesByRole)",actual_original_report_reads:0,qualification_granted:false,source_code_changed:false,original_HIA_runtime_changed:false,logs_archives_artifacts_storage_or_upstream_read:false,refs_modified:false};
}
