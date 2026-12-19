function reviewActualProofBoundary50533530876(s,U,parseLossless){
 const checks=[];function need(v,k){if(!v)throw Error("actual proof-boundary: "+k);checks.push(k);}
 const C=v=>Array.isArray(v)?"["+v.map(C).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+C(v[k])).join(",")+"}":JSON.stringify(v),same=(a,b)=>C(a)===C(b);
 const pin=(raw,p,k)=>need(typeof raw==="string"&&same(U.identity(raw),p),k);
 const HEAD="533c3ab9903ba4b53e119f7e506fa488bb9cf63b",ROOT="/home/runner/work/HeptaTorch/HeptaTorch/",P={bytes:2110199,sha256:"51cdd77dbcbb0908e7f7ef928930115ee2557a40e9edc50f131e1d664a2baa80"};
 for(const[n,x]of Object.entries(s.originals))pin(x.raw,x.identity,"whole original "+n);
 const run=JSON.parse(s.originals.run.raw),jobs=JSON.parse(s.originals.jobs.raw),arts=JSON.parse(s.originals.artifacts.raw),wf=JSON.parse(s.originals.workflow.raw);
 need(run.id===50533530876&&run.head_sha===HEAD&&run.run_attempt===1&&run.workflow_id===460661927&&run.path===".github/workflows/hia-public-tensor-proof-boundary.yml"&&run.status==="completed"&&run.conclusion==="success"&&run.event==="push","exact original terminal run");
 need(run.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&jobs.total_count===1&&jobs.jobs.length===1,"whole repository and job population");
 const job=jobs.jobs[0];need(job.id===155925183941&&job.run_id===run.id&&job.head_sha===HEAD&&job.status==="completed"&&job.conclusion==="success"&&job.name==="controls","exact successful job");
 need(same(job.steps.map(x=>x.number),[1,2,3,4,8,9])&&job.steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"every actual step complete");
 need(arts.total_count===1&&arts.artifacts.length===1,"one complete artifact descriptor");
 const art=arts.artifacts[0];need(art.id===17328497357&&art.name==="public-tensor-proof-boundary-50533530876-1"&&art.size_in_bytes===96386&&art.digest==="sha256:45c49d1d35af26891501596e6f3f3763178944f03671ca5497b636afacedaf4f"&&art.workflow_run.id===run.id&&art.workflow_run.head_sha===HEAD,"exact original uploaded artifact");
 need(wf.jobs.controls.steps.length===3&&wf.jobs.controls.steps[0].with.ref===("$"+"{{ github.sha }}")&&wf.jobs.controls.steps[1].run.includes('python3.12 -I -S -B tools/public_tensor_proof_boundary_v1/check.py --output "$RUNNER_TEMP/public-tensor-proof-boundary/controls.json"'),"fixed isolated CPython command");
 const match=/\npins=(\{[^\n]+\})\n/.exec(wf.jobs.controls.steps[1].run);need(!!match,"whole workflow source map");const pins=JSON.parse(match[1]);need(Object.keys(pins).length===50,"fifty exact workflow inputs");
 for(const[path,x]of Object.entries(s.complete_sources))pin(x.raw,pins[path],"whole actual source "+path);
 const control=s.complete_sources["tools/public_tensor_proof_boundary_v1/check.py"].raw;
 need(control.includes("FunctionType")&&control.includes("source_only_fixtures=True")&&control.includes("original_verify_completed_called=True"),"original control code bound");
 const records=[],summaries=[],admissions=[],prefixes=[];
 for(const[line,text]of s.originals.log.raw.split("\n").entries()){
   const m=/^(\uFEFF?)(\d{4}-\d{2}-\d{2}T[0-9:.]+Z) (.*)$/.exec(text);if(!m)continue;
   if(m[1])prefixes.push({line,timestamp:m[2],prefix:"U+FEFF"});
   if(!m[3].startsWith("{"))continue;const v=JSON.parse(m[3]);
   if(v.status==="PUBLIC_TENSOR_PROOF_BOUNDARY_REPORT_CHUNK")records.push({line,value:v});
   else if(v.status==="PASS_COMPLETE_PROOF_BOUNDARY_SOURCE_PINS_ONLY")admissions.push(v);
   else if(v.status==="PASS_THREE_ORIGINAL_READER_JSON_BOUNDARIES_AND_COMPLETE_REFUSALS")summaries.push(v);
 }
 need(admissions.length===1&&admissions[0].source_files===50&&admissions[0].native_executed===false,"one whole source admission");
 need(same(prefixes.map(x=>x.line),[0,428]),"exact log-prefix census without report rewriting");
 need(records.length===Math.ceil(P.bytes/8192),"complete original 258-part population");
 let raw="";for(let i=0;i<records.length;i++){const v=records[i].value;
   need(same(Object.keys(v).sort(),["complete_report","part","part_identity","parts","start","status","text"]),"seven original fields "+i);
   need(v.part===i&&v.parts===records.length&&v.start===raw.length&&v.text.length===Math.min(8192,P.bytes-v.start)&&/^[\x00-\x7f]*$/.test(v.text),"exact original range and ASCII "+i);
   pin(v.text,v.part_identity,"complete original part "+i);need(same(v.complete_report,P),"whole report pin "+i);raw+=v.text;
 }
 pin(raw,P,"complete original report");pin(s.complete_report_raw,P,"saved original report");need(raw===s.complete_report_raw,"all saved bytes equal full log reconstruction");
 const decoded=parseLossless(raw),r=decoded.value;
 need(decoded.stats.complete_parse&&decoded.stats.all_unsafe_numeric_lexemes_preserved&&decoded.stats.exact_unsafe_integer_tokens===452,"all exact physical nanosecond integers");
 need(r.status==="PASS_THREE_ORIGINAL_READER_JSON_BOUNDARIES_AND_COMPLETE_REFUSALS"&&r.actual_CPython_controls_executed===true&&r.actual_native_processes===0&&r.source_only_fixtures===true,"actual CPython-only terminal scope");
 for(const k of["Tensor_or_autograd_application_qualified","actual_application_archives_received","full_PyTorch_rewrite_qualified","numerical_kernels_executed"])need(r[k]===false,"original scope exclusion "+k);
 const counts={actual_positive_controls:9,actual_negative_controls:138,old_direct_comparison_rejections:3,original_readers:3,original_outer_readers:3,outer_old_direct_comparison_rejections:6,actual_outer_positive_controls:9,actual_outer_negative_controls:822};
 need(summaries.length===1,"single terminal summary");for(const[k,n]of Object.entries(counts))need(r[k]===n&&summaries[0][k]===n,"full report and stdout count "+k);
 need(same(summaries[0].complete_report,P)&&summaries[0].actual_native_processes===0&&summaries[0].source_only_fixtures===true,"full terminal identity/scope");
 need(same(r.control_source,pins["tools/public_tensor_proof_boundary_v1/check.py"]),"executed control source exact identity");
 const bound=new Set();need(r.complete_profile_source_bindings.length===2,"both actual source profiles");
 for(const b of r.complete_profile_source_bindings){need(b.all_complete_sources_rechecked===true,"whole source final readback "+b.profile);
   for(const[absolute,x]of Object.entries(b.complete_inputs)){need(absolute.startsWith(ROOT)&&x.path===absolute,"original source absolute path");const p=absolute.slice(ROOT.length);
     need(!bound.has(p)&&same(pins[p],x.identity),"unique whole original source "+p);bound.add(p);
     need(x.physical.st_size===x.identity.bytes&&x.physical.st_nlink===1&&x.physical.st_mode===33188,"original regular source physical facts "+p);
   }
 }
 need(bound.size===49&&Object.keys(pins).every(p=>p==="tools/public_tensor_proof_boundary_v1/check.py"||bound.has(p)),"all49 profile inputs plus control source");
 const paths=["tests/public_tensor_frontend_v1/readback.py","tests/public_tensor_autograd_frontend_v1/baseline_readback.py","tests/public_tensor_autograd_frontend_v1/readback.py"],rows=[];
 need(r.complete_records.length===3&&r.complete_outer_report_controls.length===3,"three complete inner and outer original readers");
 for(let i=0;i<3;i++){
   const x=r.complete_records[i],path=paths[i];
   need(x.reader===path&&x.function===(i===2?"load_session":"read_session")&&same(x.source.identity,pins[path])&&x.source.path===ROOT+path,"exact inner reader "+i);
   need(x.positive_count===3&&x.negative_count===46&&x.complete_positive_controls.length===3&&x.complete_negative_controls.length===46,"complete inner population "+i);
   need(same(x.complete_positive_controls.map(z=>z.name),["live-original-tuples","already-serialized-lists","complete-key-order-changed"])&&new Set(x.complete_negative_controls.map(z=>z.name)).size===46,"all inner controls named "+i);
   for(const[ok,items]of[[true,x.complete_positive_controls],[false,x.complete_negative_controls],[false,[x.old_direct_comparison]]])for(const z of items){
     need(z.original_function_code_used===true&&z.original_journal_fixture_substituted===true&&z.stopped_before_transport_or_native_read===true,"original inner code and stop "+i+" "+(z.name||"old"));
     need(z.result===(ok?"ACCEPTED_COMPLETE_BOUNDARY_FIXTURE":"REJECTED_COMPLETE_BOUNDARY_FIXTURE")&&z.complete_predicate_checks.length===1&&z.complete_predicate_checks[0].passed===ok,"exact actual inner outcome "+i+" "+(z.name||"old"));
     need(z.complete_predicate_checks[0].message===(i===2?"actual original persistent session and complete native closure boundary":"actual original persistent session and honest closure boundary"),"unchanged inner predicate "+i);
   }
   const y=r.complete_outer_report_controls[i],body=s.complete_sources[path].raw;
   need(y.reader===path&&y.function==="read"&&same(y.complete_reader_source,pins[path]),"exact outer reader "+i);
   need(body.includes(y.complete_original_return_expression)&&body.includes('c.canonical(result) == c.canonical(report["complete_readback"][index])'),"full actual return and canonical whole-value comparison "+i);
   for(const k of["every_complete_return_leaf_mutated_on_both_sides","every_nontrivial_fixture_sequence_order_refused_on_both_sides","every_top_level_return_field_deleted_on_both_sides","non_native_fixture_only","only_original_final_return_expression_evaluated","original_process_receipt_replaced_by_explicit_non_native_fixture","original_read_function_code_used","original_verify_completed_called"])need(y[k]===true,"original full outer scope "+i+" "+k);
   need(y.actual_native_processes===0&&y.full_review_observation_executed===false&&y.native_or_Torch_application_qualified===false,"no actual native application from fixtures "+i);
   need(y.positive_count===3&&y.negative_count===(i===2?298:262)&&y.old_direct_comparison_rejections===2&&y.complete_positive_controls.length===3&&y.complete_negative_controls.length===y.negative_count&&y.complete_old_direct_comparison_rejections.length===2,"whole outer counts "+i);
   need(new Set(y.complete_negative_controls.map(z=>z.name)).size===y.negative_count,"unique outer refusal names "+i);
   const f=y.complete_CLI_fixture;
   need(f.native_processes_started===0&&f.non_native_fixture_only===true&&f.original_read_file_function_called===true&&f.original_verify_completed_function_called===true&&f.placeholder_ELF_prefix_was_never_executed===true,"actual original CLI functions with explicit data fixture "+i);
   need(f.complete_original_verify_completed_return.runtime_qualified===false&&f.complete_original_verify_completed_return.application_executed===false&&f.complete_original_verify_completed_return.Torch_executed===false,"fixture CLI qualification false "+i);
   for(const[ok,items]of[[true,y.complete_positive_controls],[false,y.complete_negative_controls],[false,y.complete_old_direct_comparison_rejections]])for(const z of items){
     need(z.native_processes_started===0&&z.non_native_process_receipt_fixture===true&&z.original_read_code_used===true&&z.exact_original_final_return_expression_fixture===true&&z.stopped_before_result_writer===true,"real outer code and explicit stop "+i+" "+z.name);
     const q=z.complete_predicate_checks,fail=q.filter(p=>p.passed===false);
     need(z.result===(ok?"ACCEPTED_COMPLETE_OUTER_BOUNDARY_FIXTURE":"REJECTED_COMPLETE_OUTER_BOUNDARY_FIXTURE")&&fail.length===(ok?0:1)&&q.every(p=>typeof p.passed==="boolean"),"all original outer predicate outcomes "+i+" "+z.name);
     if(ok)need(z.rejected_side===null&&q.length===5,"both sides actually accepted "+i+" "+z.name);
     else need((z.rejected_side==="a"||z.rejected_side==="b")&&fail[0].message===(i===2?"entire independent readback and actual supervised observer PID":"entire independent observation re-read agrees")&&q[q.length-1]===fail[0],"exact first actual outer rejection "+i+" "+z.name);
   }
   const groups=y.complete_negative_controls.reduce((a,z)=>{const k=z.name.split(":")[0];a[k]=(a[k]||0)+1;return a;},{});
   const wanted=i===2?{"complete-leaf":216,"missing-complete-field":44,"extra-complete-field":2,"extra-nested-proof-field":2,"appended-session":2,"reordered-complete-sequence":30,"independent-supervised-PID":2}:{"complete-leaf":194,"missing-complete-field":38,"extra-complete-field":2,"extra-nested-proof-field":2,"appended-session":2,"reordered-complete-sequence":24};
   need(same(groups,wanted),"all complete outer mutation families on both sides "+i);
   rows.push({reader:path,source:pins[path],inner_positive:3,inner_negative:46,inner_old_rejected:1,outer_positive:3,outer_negative:y.negative_count,outer_old_rejected:2,outer_mutation_families:groups,complete_return_fields:y.complete_original_return_field_names});
 }
 return {schema:"heptatorch.actual.public-tensor-proof-boundaries.receipt.v1",status:"PASS_COMPLETE_ACTUAL_CPYTHON_INNER_AND_OUTER_BOUNDARY_CONTROLS_ONLY",original_run:run.id,original_job:job.id,head:HEAD,attempt:1,complete_original_log:U.identity(s.originals.log.raw),complete_original_report:P,complete_original_report_parts:records.length,complete_log_prefix_records:prefixes,complete_lossless_JSON_stats:decoded.stats,complete_counts:counts,actual_source_files:50,complete_reader_summaries:rows,complete_checks:checks,checks:checks.length,actual_CPython_controls_received:true,CPython_executed_by_this_host:false,native_or_Torch_application_qualified:false,artifact_ZIP_bytes_received:false,complete_official_artifact:art,scope:"The actual CPython control run and its complete report only. Real reader and verify_completed code used explicitly non-native fixtures. No numerical kernels, application archive, native process, Tensor/autograd application, or full-PyTorch qualification is inferred."};
}
