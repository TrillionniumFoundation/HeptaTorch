function reviewRetainedNativeIntegration(packet, profiles, originalInputs, preparation, identity) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=v=>v&&typeof v==="object"?Array.isArray(v)?v.map(canonical):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const pin=(raw,w,label)=>{need(typeof raw==="string",label+" whole string");const p=identity(raw);need(same(p,{bytes:w.bytes,sha256:w.sha256}),label+" complete bytes/SHA");return p;};
 const contract=JSON.parse(packet.complete_contract), workflow=JSON.parse(packet.complete_workflow), files=packet.complete_files;
 const dir="tools/current_runtime/rankn_retain3215_native_v1/";
 const source={bytes:10471982,sha256:"71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5"};
 const initial={bytes:305808,sha256:"78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a"};
 pin(packet.complete_contract,packet.contract_identity,"contract");pin(packet.complete_workflow,packet.workflow_identity,"workflow");
 need(Object.keys(files).length===16&&same(Object.keys(files).sort(),Object.keys(contract.local_inputs).sort()),"16 complete local files");
 const local=[];for(const[name,raw]of Object.entries(files)){const p=pin(raw,packet.complete_file_identities[name],name);need(same(p,contract.local_inputs[name]),name+" contract pin");local.push({name,...p});}
 const originals=[];
 for(const[name,row]of Object.entries(originalInputs.complete_sources)){pin(row.content,row.identity,"original "+name);originals.push({name,raw:row.content,identity:row.identity});}
 for(const[name,raw]of Object.entries(preparation.complete_original_template_sources)){originals.push({name,raw,identity:identity(raw)});}
 const inverse=[];
 let stages=0;
 for(const[name,ledger]of Object.entries(packet.complete_file_derivations)){
  let g=files[name],p=g;pin(g,ledger.current,name+" final");
  for(const e of [...ledger.edits].reverse()){
   need(Number.isSafeInteger(e.at)&&e.at>=0&&e.before&&e.after&&e.before!==e.after,name+" complete edit shape");
   pin(g,e.after_source,name+" after stage");need(g===p,name+" inverse states agree");
   need(g.split(e.after).length===2&&p.slice(e.at,e.at+e.after.length)===e.after,name+" inverse contexts");
   g=g.replace(e.after,e.before);p=p.slice(0,e.at)+e.before+p.slice(e.at+e.after.length);
   need(g===p,name+" complete inverse equality");pin(g,e.before_source,name+" before stage");
  }
  pin(g,ledger.original,name+" original");
  const donors=originals.filter(r=>same(identity(r.raw),ledger.original));need(donors.length>0,name+" complete original donor");
  need(donors.every(r=>r.raw===g),name+" full original bytes match");
  let fg=g,fp=g;
  for(const e of ledger.edits){
   pin(fg,e.before_source,name+" forward before");need(fg.split(e.before).length===2&&fp.slice(e.at,e.at+e.before.length)===e.before,name+" forward contexts");
   fg=fg.replace(e.before,e.after);fp=fp.slice(0,e.at)+e.after+fp.slice(e.at+e.before.length);
   need(fg===fp,name+" two complete forwards agree");pin(fg,e.after_source,name+" forward after");
  }
  need(fg===files[name]&&fp===files[name],name+" complete forward final");stages+=ledger.edits.length;
  inverse.push({name,stages:ledger.edits.length,original:ledger.original,current:ledger.current,complete_donors:donors.map(x=>x.name),global_inverse:true,coordinate_inverse:true,global_forward:true,coordinate_forward:true});
 }
 need(inverse.length===10&&stages===71,"all 10 original files and 71 exact edit stages");
 const originalTransport=originals.filter(r=>r.raw===files["transport.py"]);need(originalTransport.length>0,"complete original transport retained");
 need(files["cases.py"].includes("def source_recipe(packet")&&files["source.py"].includes('cases.source_recipe(packet, initialized["initial"], row["profile"])'),"full raw packet/initial/profile case API");
 const calls=Object.entries(files).filter(([name])=>name.endsWith(".py")).map(([name,raw])=>({name,calls:(raw.match(/(?<!def )\breplay_decoder_controls\s*\(/g)||[]).length}));
 need(calls.filter(x=>x.calls).length===1&&calls.find(x=>x.name==="source.py").calls===1,"controls called once only in source admission");
 need(files["source.py"].includes('output / "decoder-controls.json"')&&files["source.py"].includes('complete_decoder_controls=identity(control_raw)'),"whole decoder controls retained and bound");
 const plans=[];
 for(const row of contract.cases){
  const id=row.profile.name.split(":")[1],expected=profiles.profiles[id],locator=profiles.recipe_plans.find(x=>x.case_id===id);
  need(expected&&locator&&same(row.profile,expected),"case complete fixed profile "+id);
  need(row.path===expected.report_path&&same(row.identity,expected.report_identity)&&row.origin_commit===expected.fixed_repository_commit,"whole case input identity "+id);
  const raw=JSON.stringify(row.complete_plan,null,2)+"\n";pin(raw,locator,"complete case plan "+id);
  const plan=row.complete_plan,frames=plan.complete_public_frames;need(same(plan.initial,initial)&&frames.length===plan.public_frames&&plan.source_owner_phases===frames.length,"all phase/frame population "+id);
  let prior=initial,attempts=0,variable=0,refusals=0;
  for(const f of frames){
   need(same(f.before,prior),"whole planned committed continuity "+id);prior=f.owner;attempts+=f.complete_source_attempts.length;
   need(f.complete_source_attempts.length>0,"complete planned attempts "+id);
   for(const a of f.complete_source_attempts){need(same(a.clone,a.metadata.cloned)&&same(a.trial,a.metadata.complete_trial_state)&&same(a.entry_response,a.metadata.entry_response),"whole original source attempt metadata "+id);}
   const terminal=f.complete_source_attempts.at(-1).metadata;
   if(terminal.entry_status==="0"){need(same(f.response,terminal.entry_response)&&same(f.owner,terminal.complete_trial_state),"whole planned successful commit "+id);}
   else{need(f.response.bytes===32&&same(f.before,f.owner),"separate complete public rejection "+id);refusals++;}
   if(f.response.bytes>64)variable++;
  }
  need(attempts===plan.source_entry_attempts&&frames.length===expected.expected_counts.commands&&attempts===expected.expected_counts.attempts,"all original attempts "+id);
  plans.push({id,plan:identity(raw),frames:frames.length,attempts,phases:plan.source_owner_phases,states:expected.expected_counts.states,tensors:expected.expected_counts.tensors,variable_response_frames:variable,rejected_frames:refusals});
 }
 need(plans.length===6,"exact six historical profiles");
 const sum=k=>plans.reduce((n,r)=>n+r[k],0),computed={source_cases_per_cold:6,source_public_frames:sum("frames"),source_entry_attempts:sum("attempts"),source_owner_phases:sum("phases"),native_processes:12,native_public_frames:sum("frames")*2,native_empty_initialization_frames:12,native_wire_frames:sum("frames")*2+12,native_owner_observations:(sum("frames")*2+12)*2,source_prediction_puts:6+sum("frames")+2*sum("attempts"),source_internal_trials_observed_natively:false};
 need(same(computed,contract.planned_population),"all exact native/source populations");
 need(sum("states")===230&&sum("tensors")===107&&sum("variable_response_frames")===201&&sum("rejected_frames")===60,"complete finite descriptor and response populations");
 need(same(contract.candidate,source)&&contract.functions===3215&&contract.units===60&&contract.cold_builds===2&&contract.expected_application_compiler_linker_children===122,"fixed source native counts");
 const steps=workflow.jobs.native.steps;need(steps.length===14&&workflow.jobs.native["timeout-minutes"]===360,"entire 14-stage workflow/timeout");
 need(workflow.permissions.contents==="read"&&workflow.concurrency["cancel-in-progress"]===false,"read permission/noncancel existing workflow");
 const clean=s=>s.trim().replace(/^\/+/,"").replace(/\/+$/,""),lines=s=>s.trim().split("\n").map(clean);
 const current=lines(steps[0].with["sparse-checkout"]),baseline=lines(steps[1].with["sparse-checkout"]);
 const expectedCurrent=[dir,contract.workflow_path,...Object.keys(contract.repository_inputs)].map(clean).sort();
 need(same(current.slice().sort(),expectedCurrent),"all 16 current checkout entries");
 need(same(baseline.slice().sort(),Object.keys(contract.base_inputs).sort())&&baseline.length===215,"all exact 215 baseline inputs");
 need(steps[1].with.ref===contract.baseline_commit&&steps[2].with.ref===contract.upstream_commit,"fixed full baseline/upstream commits");
 need(steps.slice(0,3).every(s=>s.with["persist-credentials"]===false),"all checkout credentials not persisted");
 const m=steps[3].run.match(/^expected = (.+)$/m);need(m,"entire receiving-pin object");const receivePins=JSON.parse(m[1]);
 const expectedReceive=Object.fromEntries(local.map(r=>[dir+r.name,{bytes:r.bytes,sha256:r.sha256}]));
 expectedReceive[dir+"contract.json"]=packet.contract_identity;need(same(receivePins,expectedReceive),"all17 complete workflow receiving pins");
 need(steps.slice(3,13).every(s=>s.run.includes("ulimit -s 8192")&&s.run.includes("python3.12 -I -S -B")),"all 10 execution steps exact original interpreter/stack");
 need(steps[11].if==="always()"&&steps[12].if==="always()"&&steps[13].if==="always()","attempted custody/archive/upload preserved");
 need(steps[12].run.includes(packet.contract_identity.sha256),"archive exact complete contract pin");
 need(contract.outer_phase_timeout_seconds===1800&&contract.original_toolchain_phase_timeout_seconds===600&&contract.native_tool_timeout_seconds===120,"original stage/child timeouts");
 const fixedLimits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
 need(same(contract.limits,fixedLimits),"all original bootstrap/native limits");
 need(same(contract.initialization.complete_initial,initial)&&contract.initialization.source_owner_bytes_injected===false&&same(contract.initialization.origin_source,{bytes:9474069,sha256:"2b7bf0b3a55a8d3354d5b4203f6a363452405ad2c2daaec7aeb563c1f107ab48"}),"old protocol initialization prediction source preserved");
 return{schema:"heptatorch.native-retain3215.independent-source-integration-review.v1",status:"PASS_COMPLETE_SOURCE_INTEGRATION_REVIEW_ONLY",local_files:local,complete_original_derivations:inverse,complete_edit_stages:stages,original_transport_whole_equal_donors:originalTransport.map(x=>x.name),decoder_control_call_census:calls,complete_case_plans:plans,computed_populations:computed,total_states:sum("states"),total_tensor_observations:sum("tensors"),variable_response_frames:sum("variable_response_frames"),public_nonzero_frames:sum("rejected_frames"),workflow:{identity:packet.workflow_identity,steps:steps.map(s=>s.name),receiving_pins:receivePins,current_checkout:current,all215_baseline_checkout:baseline,exact_limits:contract.limits,original_partition_limits:contract.source_partition_limits},initialization:contract.initialization,complete_Python_compile_or_execution:false,original_HIA_reexecuted:false,native_executed:false,Torch_executed:false,full_pytorch_rewrite_complete:false,current3390_qualification_inherited:false};
}