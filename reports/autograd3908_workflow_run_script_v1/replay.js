async function replayAutograd3908WorkflowSuccessor(input,readRaw,U,G,captureBeforeCompare){
 "use strict";
 const checks=[],reads=[],id=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(v,label)=>{if(!v)throw new Error(label);checks.push({label,status:"PASS"});};
 const cache=new Map();
 async function read(p){const raw=await readRaw(p);const got=id(raw);need(same(got,p),"complete EOF/SHA/Git "+p.path);reads.push({pin:p,identity:got,complete_read:true});cache.set(p.blob_sha,raw);return raw;}
 need(input.schema==="heptatorch.autograd3908.workflow-run-source-successor.replay-input.v1","fixed replay schema");
 need(typeof captureBeforeCompare==="function","caller retains complete generated result before comparison");
 const program=await read(input.generator),fixed=JSON.parse(await read(input.fixed_input)),expectedRaw=await read(input.complete_expected_result);
 const generator=new Function(program+";return buildAutograd3908WorkflowSuccessor;")();
 const actual=await generator(fixed,read,U,G),actualRaw=JSON.stringify(actual,null,2)+"\n",actualIdentity=id(actualRaw);
 captureBeforeCompare({schema:"heptatorch.autograd3908.workflow-source-replay.complete-capture.v1",scope:"SOURCE_ONLY_NO_RUNTIME",complete_raw:actualRaw,identity:actualIdentity,generator_checks:actual.checks});
 need(actualRaw===expectedRaw&&same(actualIdentity,input.complete_expected_result),"complete generated result byte-for-byte equal");
 const expected=JSON.parse(expectedRaw);
 need(actual.checks===998&&expected.checks===998&&actual.production.length===3,"all998 SOURCE checks and three production files");
 for(const row of actual.production){
  const remote=await read(row.pin);need(remote===row.complete_raw,"complete frozen production equality "+row.pin.path);
 }
 for(const d of actual.whole_derivations){
  const before=d.path===fixed.workflow.path?cache.get(fixed.workflow.blob_sha):d.path===fixed.contract.path?cache.get(fixed.contract.blob_sha):actual.complete_original_script.complete_raw;
  const after=actual.production.find(r=>r.pin.path===d.path).complete_raw;
  need(same(id(before),d.before)&&same(id(after),d.after),"whole before and after identity "+d.path);
  let forward=before;
  for(const e of d.edits.slice().sort((a,b)=>b.before_offset-a.before_offset)){
   need(forward.slice(e.before_offset,e.before_offset+e.before.length)===e.before,"complete forward range "+d.path+"/"+e.kind);
   forward=forward.slice(0,e.before_offset)+e.after+forward.slice(e.before_offset+e.before.length);
  }
  need(forward===after,"complete independent forward "+d.path);
  let reverse=after;
  for(const e of d.edits.slice().sort((a,b)=>b.after_offset-a.after_offset)){
   need(reverse.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"complete inverse range "+d.path+"/"+e.kind);
   reverse=reverse.slice(0,e.after_offset)+e.before+reverse.slice(e.after_offset+e.after.length);
  }
  need(reverse===before,"complete independent inverse "+d.path);
 }
 const A=new Function(cache.get(fixed.extraction_library.blob_sha)+";return createWorkflowRunScriptExtraction;")()(U,G);
 const afterWF=actual.production.find(r=>r.pin.path===fixed.workflow.path).complete_raw,scanned=A.scan(afterWF),afterContract=JSON.parse(actual.production.find(r=>r.pin.path===fixed.contract.path).complete_raw),oldContract=JSON.parse(cache.get(fixed.contract.blob_sha));
 need(afterContract.native===null&&afterContract.native_execution_enabled===false&&afterContract.workflow.native_execution_enabled===false,"frontend native admission remains explicitly disabled");
 need(afterWF.includes('    if: "false"\n')&&scanned.steps.filter(r=>r.job==="source").length===4&&scanned.steps.filter(r=>r.job==="tensor").length===52,"same4 source and52 disabled tensor steps");
 need(scanned.runs.length===43&&scanned.runs.every(r=>r.kind==="literal"&&r.characters<=21000)&&Math.max(...scanned.runs.map(r=>r.characters))===20886,"all actual run values under21000");
 const script=actual.production.find(r=>r.pin.path===fixed.script_path).pin;
 need(eq(afterContract.production_files[fixed.script_path],{bytes:script.bytes,sha256:script.sha256}),"real common.sources complete-file contract binds extracted script");
 const priorCompact=JSON.stringify(fixed.contract.path)+":"+JSON.stringify({bytes:fixed.contract.bytes,sha256:fixed.contract.sha256});
 need(!afterWF.includes(priorCompact),"neither active consumer pin map retains old frontend contract");
 const now=actual.production.find(r=>r.pin.path===fixed.contract.path).pin,compact=JSON.stringify(fixed.contract.path)+":"+JSON.stringify({bytes:now.bytes,sha256:now.sha256});
 need(afterWF.split(compact).length-1===2,"both complete consumer maps bind the new contract");
 need(eq(afterContract.exp_extension,oldContract.exp_extension)&&eq(afterContract.installed_package,oldContract.installed_package)&&eq(afterContract.source_derivations,oldContract.source_derivations),"whole bundled and historical mathematical provenance unchanged");
 const cumsumWF=await read(input.cumsum_workflow),cumsumContract=JSON.parse(await read(input.cumsum_public_contract)),parentStep=A.scan(cumsumWF).steps.filter(s=>s.name==="Check out all exact parent Tensor15 installation sources without image promotion");
 need(parentStep.length===1&&parentStep[0].raw.includes("          ref: 65034a8794ff07a0d92eda57ca901d13fa0f148c\n"),"separate Cumsum parent stays at its exact historical checkout");
 need(cumsumContract.parent_tensor.commit==="65034a8794ff07a0d92eda57ca901d13fa0f148c"&&eq(cumsumContract.parent_tensor.contract,{bytes:fixed.contract.bytes,sha256:fixed.contract.sha256}),"Cumsum frozen parent contract is not rebound to current Autograd");
 const expScript=await read(input.exp_native_source_script);
 need(!expScript.includes(JSON.stringify(fixed.contract.path))&&!expScript.includes(JSON.stringify(fixed.script_path)),"external Exp producer does not consume this frontend contract/script");
 const distinct=new Set(reads.map(r=>r.pin.blob_sha));
 return{schema:"heptatorch.autograd3908.workflow-run-source-successor.replay-receipt.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_NATIVE_HOLD",generator_checks:actual.checks,replay_checks:checks.length,complete_checks:checks,complete_source_reads:reads,callbacks:reads.length,unique_whole_sources:distinct.size,complete_recomputed_result:input.complete_expected_result,complete_recomputed_result_bytes_exact:true,complete_result_captured_before_comparison:true,production:actual.production.map(r=>r.pin),summary:actual.summary,preserved_boundaries:{private_bundle_not_activated:true,old_SOURCE_or_native_evidence_not_promoted:true,current_native_job_if:"false",Cumsum_parent_commit_unchanged:true},scope:{SOURCE_only:true,CPython:false,shell:false,native:false,Torch:false,log_API:false,payload:false,dispatch:false,refs:false}};
}