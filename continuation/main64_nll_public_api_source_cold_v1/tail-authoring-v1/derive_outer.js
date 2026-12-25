async function(IO,H){
const F={
  "Outer": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "30171e8831d3ce9d27c9ae29a33e62f0234e1520",
    "bytes": 43767,
    "sha256": "820576970a043bcb9f6f540fc8f25ed56d0170e8d45e0f8ed6b239a416059eb6"
  },
  "PF": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "f0e2f4cdaf41a43c665c20d2cf79c9d47a5e80e9",
    "bytes": 18266,
    "sha256": "5ca601d942dc3183c7b52d41d451a04f28e6a6ccc5d68bd7c752f365fec50565"
  },
  "W": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "44061e199ef165eb5564ee9f4a41e5243f33b96d",
    "bytes": 419749,
    "sha256": "6813766a0f1abbef09a8f73e9a80babe941b39736bc867d9917cb52fb7a087a2"
  },
  "Q": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "d924490059f58698010a96e20770cbadafc6311f",
    "bytes": 51505,
    "sha256": "529e6e3014f4db30755f5ea45ea99fb91a5381f8f0036ce814b650c8dedc6b3d"
  },
  "QI": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "bafce5947f997c0194a2d017e4ee1ffc23e4fcfe",
    "bytes": 379810,
    "sha256": "fd3060aad759e7d76ddaef6de3c329df97bb34baee3a86177f209c341d79be09"
  },
  "M": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "fcb55b3c7455f3bbfcd2c62f691162c9a5d23cf9",
    "bytes": 51785,
    "sha256": "27593e07582e7cdf19ddf1a875f50bd7dd69789d5c60f472e92abb1341387914"
  },
  "MI": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "6d8c3479dbcd019e36add36e6d17bc10082c605d",
    "bytes": 404536,
    "sha256": "4d0cb6f7864db0d17e3e61cd07d906ca8ed706b8cac970ff2b314c482b16ffa5"
  },
  "source_input": {
    "path": "continuation/main64_nll_public_api_source_v1/production-v1/input.json",
    "blob_sha": "b4e82a5783deb0d4f68166e130363880d29fe309",
    "bytes": 356276,
    "sha256": "b74db9b05c0cef7116bb081c0df60eab2ccaa89175f9a0709c6e4c8076564eec"
  },
  "source_derivation": {
    "path": "continuation/main64_nll_public_api_source_v1/production-v1/complete-source-derivation.json",
    "blob_sha": "6a0a21564e359381b4fa00422ecc4f7fe40e9adc",
    "bytes": 1023876,
    "sha256": "5a0882fb0031da825db4f165749495ddb9bb4cb4c30f82c08e3668414342a252"
  },
  "source_ready": {
    "path": "continuation/main64_nll_public_api_source_v1/production-v1/READY-source.json",
    "blob_sha": "09396677ba2d76bd788b5222d51b1818785939d3",
    "bytes": 470654,
    "sha256": "e1ba7094a17c0ddde84ff01730d9e67166c61939065c487553e5ae8d7a96c4f6"
  },
  "original_outer_input": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
    "bytes": 230349,
    "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
  },
  "MQ_ready": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/binding-v1/READY-bound-materializer-cold.json",
    "blob_sha": "27b631549a7c72035b3f02324e5266c663e3e778",
    "bytes": 382689,
    "sha256": "f1d1374a3ab78338ca7e0428da8e8a6631ad646b5a8fb122bed4a327e89f1c97"
  },
  "MQ_closed_addendum": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/binding-v1/AUTHOR-ENTRY-CLOSED-ADDENDUM.json",
    "blob_sha": "306721cf065e2c3881dbbdce4591a9b4b3a9facd",
    "bytes": 3029,
    "sha256": "418e3b6522f5d407feb07a1a793209b8074f450679ab7613b7bf4716b396c7cf"
  }
};
return await (async function deriveNLLColdOuter(IO,H,F){
  let checks=0;const reads=[];
  function need(v,m){checks++;if(!v)throw Error("NLL outer binding: "+m);}
  function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object"){const r={};for(const k of Object.keys(v).sort())r[k]=canonical(v[k]);return r;}return v;}
  const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),copy=v=>JSON.parse(JSON.stringify(v)),enc=v=>JSON.stringify(v,null,2)+"\n",id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const sources={};
  const all=await Promise.allSettled(Object.entries(F).map(async([role,pin])=>{const raw=await IO.read(pin);need(eq(H.identity(raw),id(pin)),"complete actual source "+role);return{role,pin,raw};}));
  for(const result of all){need(result.status==="fulfilled","complete fixed source read");const r=result.value;sources[r.role]=r;reads.push({role:r.role,...r.pin});}
  const parse=n=>JSON.parse(sources[n].raw);
  const oldW=parse("W"),QI=parse("QI"),MI=parse("MI"),FI=parse("source_input"),FD=parse("source_derivation"),FR=parse("source_ready"),donor=parse("original_outer_input"),ready=parse("MQ_ready"),closed=parse("MQ_closed_addendum");
  const prefix="continuation/main64_nll_public_api_source_cold_v1/outer-source-adapter-v1/",profile="main64-nll-public-api-source-v1",mprofile="main64-nll-public-api-observing-source-v1";
  need(QI.profile===MI.source_profile&&QI.profile===FI.profile&&QI.profile===FD.profile&&QI.profile===FR.profile&&QI.profile===profile&&MI.profile===mprofile,"actual exact source and materializer profiles");
  need(eq(QI.program,F.Q)&&eq(QI.materializer,F.M)&&eq(QI.materializer_input,F.MI)&&eq(MI.program,F.M)&&eq(QI.final_source_input,F.source_input)&&eq(QI.final_source_derivation,F.source_derivation)&&eq(QI.final_source_ready,F.source_ready),"complete actual bound M/Q input authorities");
  need(eq(ready.outputs,{M:F.M,MI:F.MI,Q:F.Q,QI:F.QI})&&closed.author_entry_invocations===1&&closed.author_entry_or_review_function_reexecution_prohibited===true,"closed upstream author entry and actual outputs; no invocation");
  need(eq(FI.source82,FD.source82_after)&&eq(FI.source82,MI.source82_before)&&eq(FI.client14,MI.client14)&&eq(FI.source_runtime,FD.after_runtime)&&eq(FI.source_runtime,FR.after_runtime)&&eq(MI.final_census,FD.after_counts),"whole source maps, current14 and census");
  const counts=FD.after_counts;
  need(eq(counts,{functions:4403,blocks:44563,instructions:207897,units:64,external_calls:24137}),"sealed4403 source census");
  need(Object.keys(QI.limits).length===14&&eq(QI.limits,FI.original14_limits)&&eq(QI.budget,oldW.budget)&&QI.retained_files.length===68&&eq(QI.retained_files,oldW.retained_files),"complete original limits, budget and retained68");
  function occurrences(s,v){return s.split(v).length-1;}
  const edits={Outer:[],PF:[]};
  function change(kind,s,role,before,after){need(before&&after&&before!==after&&occurrences(s,before)===1,"unique complete before "+kind+"/"+role);const r=s.replace(before,after);need(occurrences(r,after)===1,"unique complete after "+kind+"/"+role);edits[kind].push({role,before,after});return r;}
  function line(kind,s,name,value){const m=new RegExp("^"+name+" = [^\\n]*\\n","m").exec(s);need(!!m,"fixed complete header line "+name);return change(kind,s,"actual-"+name,m[0],name+" = "+JSON.stringify(value)+"\n");}
  function doc(kind,s,text){const m=/"""[\s\S]*?"""/.exec(s);need(!!m,"complete module doc");return change(kind,s,"complete-module-docstring",m[0],'"""'+text+'"""');}
  let Outer=sources.Outer.raw,PF=sources.PF.raw;
  Outer=doc("Outer",Outer,"Fixed NLL public API observing SOURCE and two-cold controller.\n\nThe actual source profile and census bind the explicit PNLL producer.\nHistorical current14 and successor14 remain separate within the complete\nM/Q reports; the original nested parent histories are retained.\nThe main4396 job and physical names, all complete evidence roles,\n211/249-minute budgets, stop gates and source/cold readers are unchanged.\nBinding claims no observed SOURCE runtime fit or native qualification.\n");
  PF=doc("PF",PF,"Preflight for the fixed NLL public API SOURCE/cold component.\n\nRead every complete runtime input and compile all declared Python files\nunder the original actual context, resource limits and whole-file gates.\n");
  for(const name of ["Outer","PF"]){
    let s=name==="Outer"?Outer:PF;
    s=line(name,s,"PREFIX",prefix);
    s=line(name,s,"SOURCE_PROFILE",profile);
    s=line(name,s,"COLD",F.Q);
    s=line(name,s,"COLD_INPUT",F.QI);
    if(name==="Outer")Outer=s;else PF=s;
  }
  Outer=change("Outer",Outer,"actual-final-function-count",'and counts["functions"] == 4400 and counts["units"] == 64','and counts["functions"] == '+counts.functions+' and counts["units"] == 64');
  Outer=change("Outer",Outer,"actual-M-profile",'and admission["profile"] == "main64-bn-nll-gather-affine-observing-source-v1"','and admission["profile"] == '+JSON.stringify(mprofile));
  PF=change("PF",PF,"actual-final-function-count",'and W["build_scope"]["functions"] == 4400 and W["build_scope"]["units"] == 64','and W["build_scope"]["functions"] == '+counts.functions+' and W["build_scope"]["units"] == 64');
  const OuterPin={path:prefix+"workflow.py",...H.identity(Outer)},PFPin={path:prefix+"preflight.py",...H.identity(PF)};
  const W=copy(oldW);
  W.profile=profile;W.programs.cold=F.Q;W.programs.workflow=OuterPin;W.programs.preflight=PFPin;W.inputs.cold=F.QI;
  W.build_scope=copy(QI.build_scope);W.source_provider=F.source_ready;W.source_runtime=copy(FI.source_runtime);
  function pin(p){need(p&&typeof p.path==="string"&&p.path&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(s=>s&&s!=="."&&s!=="..")&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256),"every full runtime descriptor");if(p.bytes===0)need(p.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&p.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","exact original empty body");}
  const union=new Map;
  const previous=[W.previous_observing_workflow,W.previous_observing_preflight,W.previous_observing_workflow_input];
  for(const p of [...donor.files,...QI.files,...previous,...Object.values(W.programs),F.QI]){pin(p);need(!union.has(p.path)||eq(union.get(p.path),p),"one full identity per runtime path");union.set(p.path,p);}
  W.files=[...union.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  W.file_count=W.files.length;W.python_count=W.files.filter(p=>p.path.endsWith(".py")).length;W.full_file_bytes=W.files.reduce((n,p)=>n+p.bytes,0);
  need(eq(Object.keys(W).sort(),Object.keys(oldW).sort())&&eq(Object.keys(W.programs).sort(),Object.keys(oldW.programs).sort())&&eq(Object.keys(W.inputs).sort(),Object.keys(oldW.inputs).sort()),"original exact field and role domains");
  const changes=Object.keys(oldW).filter(k=>!eq(oldW[k],W[k]));
  const allowed=["build_scope","file_count","files","full_file_bytes","inputs","profile","programs","python_count","source_provider","source_runtime"];
  need(eq(changes.slice().sort(),allowed.slice().sort()),"exact ten changed W top-level fields");
  for(const k of Object.keys(oldW))if(!allowed.includes(k))need(eq(W[k],oldW[k]),"entire unchanged outer input field "+k);
  need(W.emission_roles.length===536&&W.role_count===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25&&W.console_bytes===(2<<20),"original536/209/25 and2MiB");
  need(eq(W.emission_roles,oldW.emission_roles)&&eq(W.priority_roles,oldW.priority_roles)&&eq(W.required_success_whole_roles,oldW.required_success_whole_roles),"every ordered evidence role unchanged");
  need(eq(W.budget,QI.budget)&&W.budget.phase_count===16&&W.budget.additional_final_SOURCE_batch_run_seconds===600&&W.budget.additional_final_SOURCE_batch_read_seconds===600&&W.budget.builder_seconds_each===330&&W.budget.tool_seconds_each===120&&W.controller_seconds===12424&&W.execution_step_minutes===211&&W.job_minutes===249,"all original actual phase/tool/step/job budgets");
  need(eq(W.phase_seconds,{run:11524,read:600})&&W.budget.outer_shell_timeout_seconds===12514&&W.budget.outer_shell_kill_after_seconds===30&&W.budget.total_step_minutes===247,"original supervision envelope");
  need(eq(W.actual_context,oldW.actual_context)&&W.job==="main4396-source-cold"&&W.actual_context.fields.length===11&&W.actual_context.current===".main4396-source-cold-current"&&W.actual_context.retained===".main4396-source-cold-retained","real existing job and11environment field domain");
  for(const k of Object.keys(W.programs))if(!["cold","workflow","preflight"].includes(k))need(eq(W.programs[k],oldW.programs[k]),"unchanged tool program "+k);
  for(const k of Object.keys(W.inputs))if(k!=="cold")need(eq(W.inputs[k],oldW.inputs[k]),"all original historical input roles "+k);
  for(const p of QI.files)need(eq(union.get(p.path),p),"complete Q input closure retained");
  need(W.build_scope.functions===4403&&W.build_scope.units===64&&W.build_scope.external_calls===24137&&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65&&W.build_scope.merged_client14_bytes===351053&&W.build_scope.original_whole_unit_objects===22,"complete new scope and unchanged domain counts");
  function inverse(s,rows){for(const e of rows.slice().reverse()){need(occurrences(s,e.after)===1,"whole literal inverse "+e.role);s=s.replace(e.after,e.before);}return s;}
  need(inverse(Outer,edits.Outer)===sources.Outer.raw&&inverse(PF,edits.PF)===sources.PF.raw,"two complete program inverses");
  const fieldEdits=changes.map(key=>({key,before:oldW[key],after:W[key]}));
  const restored=copy(W);for(const e of fieldEdits)restored[e.key]=copy(e.before);
  need(eq(restored,oldW),"all complete JSON fields inverse");
  function defs(s){const rows=[...s.matchAll(/^def (\w+)\(/gm)],r={};for(let i=0;i<rows.length;i++){let end=i+1<rows.length?rows[i+1].index:s.length;const k=s.slice(rows[i].index,end).search(/^if __name__/m);if(k>=0)end=rows[i].index+k;r[rows[i][1]]=s.slice(rows[i].index,end).trimEnd()+"\n";}return r;}
  const functionRows={};
  for(const [kind,raw]of [["Outer",Outer],["PF",PF]]){const before=defs(sources[kind].raw),after=defs(raw);need(eq(Object.keys(before),Object.keys(after)),"all original definitions retained "+kind);const changed=Object.keys(before).filter(n=>before[n]!==after[n]).sort(),expected=(kind==="Outer"?["complete_result","workflow_contract"]:["validate_workflow_contract"]).sort();need(eq(changed,expected),"exact complete changed functions "+kind);functionRows[kind]={count:Object.keys(before).length,changed,whole_unchanged:Object.keys(before).filter(n=>before[n]===after[n]),identities:Object.fromEntries(Object.keys(before).map(n=>[n,{before:H.identity(before[n]),after:H.identity(after[n]),whole_equal:before[n]===after[n]}]))};}
  const unchangedBodyProbes=['P.same(source["original_SOURCE_state"], admission["original_source_state"])','P.same(source["complete_merged_client14"], MI["client14"])','P.same(admission["whole_client14"], MI["client14"])','P.same(source["object_domain_transfer"], admission["object_domain_transfer"])','parent_supervisor','failed-tool-retention'];
  for(const probe of unchangedBodyProbes)need(Outer.includes(probe),"retained actual report/cleanup contract "+probe);
  need(!Outer.includes("parse_reuse_policy")&&!PF.includes("parse_reuse_policy"),"no stale parse policy equality");
  need(Outer.includes('and admission["profile"] == '+JSON.stringify(MI.profile))&&sources.Q.raw.includes('and admission["profile"] == '+JSON.stringify(MI.profile)),"Q/Outer use identical actual M profile");
  const Wraw=enc(W),Wpin={path:prefix+"workflow-input.json",...H.identity(Wraw)};
  const outputs={Outer:{pin:OuterPin,raw:Outer},PF:{pin:PFPin,raw:PF},W:{pin:Wpin,raw:Wraw}};
  for(const name of ["Outer","PF","W"]){const p=await IO.put(outputs[name].pin.path,outputs[name].raw);need(eq(p,outputs[name].pin),"whole CREATE/readback "+name);}
  const derivation={schema:"heptatorch.nll-observing-outer-bound-source.derivation.v1",status:"COMPLETE_FINITE_SOURCE_BINDING_WITH_FULL_INVERSE",fixed:F,whole_sources:reads,checks,outputs:Object.fromEntries(Object.entries(outputs).map(([k,v])=>[k,v.pin])),complete_before:{Outer:sources.Outer.raw,PF:sources.PF.raw,W:sources.W.raw},complete_after:{Outer,PF,W:Wraw},program_edits:edits,workflow_input_field_edits:fieldEdits,functions:functionRows,full_program_and_input_inverse_equal:true,source_profile:profile,materializer_profile:mprofile,source_counts:counts,complete_runtime_census:{files:W.file_count,python:W.python_count,bytes:W.full_file_bytes,current_checkout_without_yaml:W.file_count+1,current_checkout_including_yaml:W.file_count+2,retained:68},whole_ordered_roles:{roles:W.emission_roles,priorities:W.priority_roles,required:W.required_success_whole_roles},whole_budget:W.budget,all_fourteen_limits:QI.limits,actual_context:W.actual_context,original_history_inputs_unchanged:true,source_client_succession_is_read_by_bound_Q:true,physical_O_still_required_before_first_cold:true,report_caps_unchanged:true,original536_209_25_and2MiB_unchanged:true,author_method:"One new small metadata composer, no other entry or runtime invoked.",boundaries:{actual_CPython:false,actual_SOURCE:false,actual_cold:false,native:false,numerical_qualification:false,qualification_transferred:false,old_CLOSED_entries_called:false,workflow_created:false,refs_written:false},next_required:"Root creates/reviews the actual YAML with whole new PF, exact new W identity and current checkout list. Original actual jobs and frozenCI stay unchanged.",publication:Object.values(outputs).map(v=>v.pin)};
  const dRaw=enc(derivation);
  return{outputs,derivation,derivationRaw:dRaw,derivationIdentity:H.identity(dRaw),checks,reads};
})(IO,H,F);
}
