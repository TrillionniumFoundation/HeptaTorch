function reviewNative17FailureRelaySource(packet,production,hostCode,auditCode,originalSources,sharedSources,identity){
 "use strict";
 const checks=[];
 function canon(v){if(Array.isArray(v))return"["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
 function eq(a,b){return canon(a)===canon(b);}
 function need(ok,message){if(!ok)throw Error("native17 relay source review: "+message);checks.push(message);}
 function evaluate(source){return new Function("return ("+source+");")();}
 function assertPin(raw,pin,label){need(typeof raw==="string"&&eq(identity(raw),pin),"whole source "+label);}
 function wholeLedger(row,candidate,label){
  need(row&&Array.isArray(row.edits)&&typeof row.complete_original_source==="string","entire ledger "+label);
  let current=row.complete_original_source;assertPin(current,row.input,label+" input");const results=[];
  for(const e of row.edits){
   assertPin(current,e.input,label+" step input");
   need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&e.before!==e.after,"nonempty literal source transaction");
   const at=[];let n=0;while((n=current.indexOf(e.before,n))>=0){at.push(n);n+=e.before.length;}
   need(at.length===e.count&&at.length===e.positions.length,"whole literal count "+label);
   let explicit="",offset=0;
   for(let i=0;i<at.length;i++){const pos=e.positions[i];need(typeof pos==="number"?pos===at[i]:pos.before_byte_offset===identity(current.slice(0,at[i])).bytes,"original coordinate "+label);explicit+=current.slice(offset,at[i])+e.after;offset=at[i]+e.before.length;}
   explicit+=current.slice(offset);const forward=current.split(e.before).join(e.after);need(explicit===forward,"whole global and coordinate forward "+label);assertPin(forward,e.output,label+" step output");
   const afterAt=at.map((v,i)=>v+i*(e.after.length-e.before.length));let inverse="",end=0;
   for(let i=0;i<afterAt.length;i++){const pos=e.positions[i];need(forward.slice(afterAt[i],afterAt[i]+e.after.length)===e.after,"output literal coordinate "+label);if(typeof pos!=="number")need(pos.after_byte_offset===identity(forward.slice(0,afterAt[i])).bytes,"output byte coordinate "+label);inverse+=forward.slice(end,afterAt[i])+e.before;end=afterAt[i]+e.after.length;}
   inverse+=forward.slice(end);
   need(inverse===current&&forward.split(e.after).length-1===e.count&&forward.split(e.after).join(e.before)===current,"entire global and coordinate inverses "+label);
   results.push({label:e.label||null,count:e.count,input:e.input,output:e.output,whole_global_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});current=forward;
  }
  assertPin(current,row.output,label+" whole output");need(current===candidate,"entire candidate matches all source transactions "+label);
  let restored=current;for(const e of [...row.edits].reverse())restored=restored.split(e.after).join(e.before);need(restored===row.complete_original_source,"entire composed inverse "+label);
  return{label,input:row.input,output:row.output,transactions:results,whole_source_bytes_preserved_except_listed_edits:true};
 }
 const ns="tools/rankn_double_matmul17_actual_failure_reports_v1",wf=".github/workflows/hia-rankn-double-matmul17-actual-failure-reports.yml";
 const expected=["receive.py","source-contract.json","actual-failure.json","README.md","original-window-receiver.py","source-ledger.json"].map(n=>ns+"/"+n).concat([wf]).sort();
 need(eq(Object.keys(production).sort(),expected),"exact seven production/workflow files");
 const original=packet.complete_original_parent_sources,program=packet.complete_derivation_programs,c=JSON.parse(production[ns+"/source-contract.json"]),old=JSON.parse(original.contract);
 assertPin(production[ns+"/source-contract.json"],{bytes:68910,sha256:"0c14ba837dbe50dfb55978a8198530637ba3c0fc3ff1cc068ffc7d7a91a2dae0"},"final immutable source-derived24-required contract");
 need(c.run_id===50291728808&&c.job_id===155123282862&&c.run_head==="116cd58bf11ff56512368cf1eb927b4e76f5fb91"&&c.artifact_id===17234665546,"actual immutable failed native17 job and completed application artifact");
 need(c.zip.bytes===692278409&&c.zip.sha256==="46fdbb2fa811ed04c0efa85798f0b6a6b6395ec72f0326baaa679ccdc55ff807","fixed whole original ZIP");
 need(eq(c.limits,old.limits)&&eq(c.window_limits,old.window_limits),"all original full-container and window hard limits unchanged");
 need(c.execution.original_container_downloads===1&&c.execution.original_complete_XZ_TAR_scans===1&&c.execution.read_only===true,"one original download and full scan");
 need(c.execution.original_application_reexecuted===false&&c.execution.compiler_executed===false&&c.execution.native_executed===false&&c.execution.Torch_executed===false&&c.execution.archived_code_executed===false,"no original computation reexecution or archived source execution");
 const fixedParentPins={"producer":{"bytes":68324,"sha256":"75300eb6870e23bfa8941decd5cfafd39f54a1ffd514c1ad8a8a33834053fd95"},"contract":{"bytes":64997,"sha256":"2d4ceb807ea443938623eb4347c861999bc7ccf2aa44773e12e2fb79fadb1361"},"host":{"bytes":85963,"sha256":"b347325a157bc127760983c36b55dafb2ec1166d378bf4ada4868079d6268ddb"},"workflow":{"bytes":24482,"sha256":"bce1dedc00661e8c939296ef905d18966571a9838a9fac93d719c76d98fef967"},"workflow_generator":{"bytes":11201,"sha256":"43d8a231f6fd8fdf488cff0573507ffbcf8758ea922cca47e0eb6fe5b4de6b03"},"identity":{"bytes":2494,"sha256":"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"container":{"bytes":70540,"sha256":"090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"}};
 need(packet.complete_parent_source_readbacks.length===7,"all seven immutable parent source/identity readbacks");
 for(const row of packet.complete_parent_source_readbacks){const raw=row.role==="identity"?packet.complete_identity_utility:original[row.role];assertPin(raw,fixedParentPins[row.role],"fixed published parent "+row.role);need(eq(row.identity,fixedParentPins[row.role])&&row.complete_remote_readback===true&&/^[0-9a-f]{40}$/.test(row.blob),"complete published parent readback "+row.role);}
 const reconstructed=evaluate(program.contract)(old,production[ns+"/actual-failure.json"],Object.entries(originalSources.actual).map(([path,content])=>({path,content})),identity);
 need(JSON.stringify(reconstructed,null,2)+"\n"===production[ns+"/source-contract.json"],"full contract regenerated from complete actual metadata and actual staged source bytes");
 const producer=evaluate(program.producer)(original.producer,original.container,production[ns+"/source-contract.json"],packet.complete_new_producer_functions,identity);
 need(producer.complete_source===production[ns+"/receive.py"],"complete producer regenerated byte for byte");
 const ledger=JSON.parse(production[ns+"/source-ledger.json"]);
 need(eq(ledger.complete_source_derivation,producer.complete_source_derivation)&&eq(ledger.stage_custody_derivation,producer.stage_custody_derivation)&&eq(ledger.unchanged_bootstrap_functions,producer.unchanged_bootstrap_functions),"published complete producer/stage ledgers and9 unchanged helpers");
 const inverses=[];
 inverses.push(wholeLedger(ledger.complete_source_derivation,production[ns+"/receive.py"],"original68324 producer to final native17 receiver"));
 const stageOut=producer.stage_custody_derivation.edits.reduce((s,e)=>s.split(e.before).join(e.after),producer.stage_custody_derivation.complete_original_source);
 inverses.push(wholeLedger(ledger.stage_custody_derivation,stageOut,"original complete stage custody literal prefix"));
 need(Object.keys(ledger.own_files).length===5&&Object.keys(ledger.legacy_inputs).length===8,"all five self-pinned and eight unchanged legacy inputs");
 for(const[path,pin]of Object.entries(ledger.own_files))assertPin(production[path],pin,path);
 for(const[path,pin]of Object.entries(ledger.legacy_inputs))assertPin(sharedSources[path],pin,path);
 need(production[ns+"/original-window-receiver.py"]===original.producer,"full frozen original receiver retained without executing its actual profile");
 need(production[ns+"/README.md"]===packet.readme_correction.complete_original_source+packet.readme_correction.complete_append,"whole README append preserves prior text and explains source-discovered nonexistent files");
 const generated=evaluate(program.workflow)(production,c,identity);need(generated===production[wf],"complete actual read-only workflow regenerated");
 inverses.push(wholeLedger(packet.workflow_generator_derivation,program.workflow,"original read-only workflow generator"));
 const workflowLedger=evaluate(program.workflow_ledger)(original.workflow,production[wf],identity);
 need(eq(workflowLedger,packet.workflow_derivation),"complete original-workflow JSON leaf ledger recreated");
 inverses.push(wholeLedger(workflowLedger,production[wf],"complete unchanged topology read-only workflow"));
 const workflow=JSON.parse(production[wf]);
 need(eq(Object.keys(workflow.jobs),["prepare","windows"])&&workflow.jobs.prepare.steps.length===10&&workflow.jobs.windows.steps.length===7,"only10-step original preparation and7-step smaller-window workers");
 need(workflow.jobs.prepare["timeout-minutes"]===30&&workflow.jobs.windows["timeout-minutes"]===30&&workflow.jobs.windows.strategy["max-parallel"]===3&&workflow.jobs.windows.strategy["fail-fast"]===false,"unchanged30-minute/parallel3 read-only jobs and per-window failure isolation");
 need(eq(workflow.permissions,{contents:"read",actions:"read"})&&workflow.concurrency["cancel-in-progress"]===false,"read-only permissions and no other-run cancellation");
 for(const job of Object.values(workflow.jobs)){need(!Object.hasOwn(job,"env"),"runner.temp remains in allowed step/with contexts");for(const step of job.steps)if(step.uses&&step.uses.startsWith("actions/checkout@"))need(step.with["persist-credentials"]===false,"all source checkouts retain no credentials");}

 const hostInput={...sharedSources,...production},pins=Object.fromEntries(Object.entries(hostInput).map(([path,raw])=>[path,identity(raw)]));
 need(Object.keys(sharedSources).length===13&&Object.keys(hostInput).length===20&&eq(pins,packet.host_source_pins),"all20 complete final host inputs");
 const host=evaluate(program.host)(original.host,pins,packet.complete_new_host_functions,identity);need(host.complete_source===hostCode,"entire strict host reproduced byte for byte");
 need(eq(host.complete_source_derivation,packet.host_derivation),"entire host source ledger reproduced");
 inverses.push(wholeLedger(host.complete_source_derivation,hostCode,"original strict host to exact native17 failure profile"));
 const admitted=evaluate(hostCode)(identity).admitSources(hostInput);
 need(eq(admitted,packet.complete_actual_generic_host_controls.complete_source_admission),"fresh complete host source admission equals the actual final generic-control admission");
 const controls=packet.complete_actual_generic_host_controls;
 need(controls.status==="PASS_GENERIC_COMPLETE_BYTE_RECEIVER_CONTROLS_ONLY"&&controls.positive_count===4&&controls.rejection_count===33&&controls.complete_positive_fixtures.length===4&&controls.complete_rejections.length===33&&controls.complete_rejections.every(r=>r.rejected===true&&r.fixture_not_actual_archive===true),"retained actual complete4 positive/33 refusal generic results");
 need(controls.actual_new_archive_received===false&&controls.actual_new_report_bytes_received===false&&controls.Python_executed===false&&controls.native_executed===false&&controls.Torch_executed===false,"generic controls do not claim an actual original archive");
 const sourceProof=evaluate(program.original_source_review)(c,originalSources,identity);
 need(eq(sourceProof,packet.complete_original_source_provenance_result),"all24 original path writers/13 report field groups/30 whole definitions independently rebound");
 const correctionResults=[];
 for(const[name,row]of Object.entries(packet.complete_required_file_corrections)){correctionResults.push(wholeLedger(row.ledger,row.complete_source,"unpublished required-file correction "+name));}
 correctionResults.push(wholeLedger(packet.audit_contract_repin,auditCode,"corrected standalone audit exact contract pin"));
 need(auditCode.includes("const CONTRACT_ID="+JSON.stringify(identity(production[ns+"/source-contract.json"]))+";")&&!auditCode.includes('await bytes("application.exit-code.txt")'),"standalone whole-report reader preserves corrected source identity and no nonexistent file assumption");
 evaluate(auditCode);
 need(!production[ns+"/receive.py"].includes('whole("application.exit-code.txt")')&&c.groups.reports.members.length===24,"producer has exactly source-supported required24 and no invented outer exit reader");
 need(!packet.complete_new_producer_functions.validate_full_report_syntax.includes('== 15')&&!packet.complete_new_producer_functions.validate_full_report_syntax.includes('== 16'),"native completed/attempted counts are read and recomputed rather than hardcoded");
 const sourceReceipts=packet.complete_original_source_readbacks;
 need(sourceReceipts.length===40,"all40 fresh immutable original file receipts");
 for(const row of sourceReceipts){const raw=originalSources[row.role][row.path];need(eq(identity(raw),row.pin)&&row.complete_remote_readback===true&&/^[0-9a-f]{40}$/.test(row.blob),"whole fresh original blob receipt "+row.path);}
 need(packet.complete_shared_source_readbacks.length===13,"all13 full fresh unchanged transport inputs");
 for(const row of packet.complete_shared_source_readbacks)need(eq(identity(sharedSources[row.path]),row.identity)&&row.complete_remote_readback===true&&/^[0-9a-f]{40}$/.test(row.blob),"whole shared readback "+row.path);
 return{schema:"heptatorch.native17.failure-relay.whole-source-review.v1",status:"PASS_COMPLETE_SOURCE_REPRODUCTION_AND_ORIGINAL_WRITER_BINDINGS_ONLY",
  complete_checks:checks,complete_check_count:checks.length,complete_production_files:Object.fromEntries(Object.entries(production).map(([k,v])=>[k,identity(v)])),strict_host:identity(hostCode),standalone_received_report_reader:identity(auditCode),
  complete_original_source_provenance:sourceProof,complete_source_transactions:inverses,complete_unpublished_required_file_correction_transactions:correctionResults,complete_current_host_source_admission:admitted,
  actual_generic_controls:identity(JSON.stringify(controls)+"\n"),actual_generic_positive_count:4,actual_generic_refusal_count:33,
  job_cost:{original_artifact_downloads:1,original_archive_full_scans:1,original_ZIP_bytes:692278409,original_XZ_bytes:688055540,original_TAR_member_count:59860,original_regular_file_bytes:3040924563,actual_windows_and_encoded_bytes_unknown_until_complete_original_prepare:true,maximum_windows:16,maximum_parallel_windows:3,total_job_formula:"1 + actual complete bounded window count",worker_input:"only the immutable smaller handoff produced by the one original complete scan",retry_scope:"failed fixed window; no original computation rerun",whole_file_byte_budget:201326592,whole_window_encoded_cap:4194304,part_raw_cap:1048576,original_global_encoded_cap:16777216},
  Python_executed:false,actual_new_archive_received:false,actual_inner_original_report_values_interpreted:false,native_executed:false,Torch_executed:false,original_application_rerun:false,original_failure_reclassified:false,original17_case15_expected7_unchanged:true,public_qualification:"HOLD"};
}
