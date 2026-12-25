(async function reviewIntegratedF64Workflow(readWholePinnedBlob, identityUTF8) {
 const DERIVATION = {"path":"continuation/integrated_operator_profile_v1/actual-f64-installed-v1/complete-workflow-derivation.json","blob_sha":"20d0e3a6c11aeee1e2719e47b9b13a98909b36b2","bytes":567464,"sha256":"af7bc5b014572389a7feaaae14278237b1bd348430ea1647e3f4b1a111d09f36"};
 const checks=[],whole=[],cache=new Map();
 function need(ok,message){if(!ok)throw Error(message);checks.push(message);}
 function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object")return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));return a===b;}
 function pinIdentity(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function defs(raw){const a=[...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)],out={};for(let i=0;i<a.length;i++)if(a[i][1])out[a[i][1]]=raw.slice(a[i].index,i+1<a.length?a[i+1].index:raw.length).trimEnd()+"\n";return out;}
 function key(p){return p.path+"@"+p.blob_sha;}
 function record(p,raw){const k=key(p);if(cache.has(k))return cache.get(k);const got=identityUTF8(raw);for(const f of ["blob_sha","bytes","sha256"])need(got[f]===p[f],"complete "+f+": "+k);cache.set(k,raw);whole.push(p);return raw;}
 async function read(p){const k=key(p);return cache.has(k)?cache.get(k):record(p,await readWholePinnedBlob(p));}
 async function many(pins){for(let i=0;i<pins.length;i+=8){const batch=pins.slice(i,i+8),rs=await Promise.allSettled(batch.map(async p=>({p,raw:cache.has(key(p))?cache.get(key(p)):await readWholePinnedBlob(p)})));for(let j=0;j<rs.length;j++){if(rs[j].status!=="fulfilled")throw Error("complete input read "+key(batch[j])+": "+String(rs[j].reason));record(rs[j].value.p,rs[j].value.raw);}}}
 const D=JSON.parse(await read(DERIVATION));
 need(D.schema==="heptatorch.integrated-f64-preserved-workflow.derivation.v1","fixed complete derivation schema");
 need(D.profile==="operator-inputs-gc-f64-leaf-heaviside-power-v1","one integrated profile");
 need(D.complete_program_routes.length===4&&D.complete_program_routes.reduce((s,r)=>s+r.literals.length,0)===19,"exact four program routes and nineteen literal groups");
 need(D.complete_json_routes.length===2&&D.complete_json_routes.reduce((s,r)=>s+r.fields.length,0)===24,"two whole workflow inputs and twenty-four complete field routes");
 need(D.current_file_count===185&&D.current_python_count===99&&D.current_full_file_bytes===27401126,"complete fixed current runtime census");
 need(D.complete_current_files.length===D.current_file_count&&D.complete_current_files.filter(p=>p.path.endsWith(".py")).length===D.current_python_count&&D.complete_current_files.reduce((s,p)=>s+p.bytes,0)===D.current_full_file_bytes,"complete declared current census");
 need(same(D.complete_current_files.map(p=>p.path),[...new Set(D.complete_current_files.map(p=>p.path))].sort()),"all complete current paths unique and ordinal");
 await many(D.complete_current_files);
 const programs=[];
 for(const r of D.complete_program_routes){
  const before=await read(r.before),after=await read(r.after);let value=before;
  for(const [i,e] of r.literals.entries()){need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after&&e.count===1,"literal route "+r.role+"/"+i);need(value.split(e.before).length-1===e.count,"unique original literal "+r.role+"/"+i);value=value.split(e.before).join(e.after);}
  need(value===after,"entire forward program "+r.role);
  for(const [i,e] of r.literals.slice().reverse().entries()){need(value.split(e.after).length-1===e.count,"unique inverse literal "+r.role+"/"+i);value=value.split(e.after).join(e.before);}
  need(value===before,"entire original program restored "+r.role);
  const b=defs(before),a=defs(after);
  need(same(Object.keys(b),r.complete_definition_names)&&same(Object.keys(a),r.complete_definition_names),"complete definition census "+r.role);
  need(same(Object.keys(b).filter(k=>b[k]===a[k]),r.unchanged_complete_definitions)&&same(Object.keys(b).filter(k=>b[k]!==a[k]),r.changed_complete_definitions),"all changed and unchanged definitions "+r.role);
  for(const name of r.unchanged_complete_definitions)need(b[name]===a[name],"entire original protected definition "+r.role+"/"+name);
  programs.push({role:r.role,before:r.before,after:r.after,complete_inverse_equal:true,unchanged_complete_definitions:r.unchanged_complete_definitions,changed_complete_definitions:r.changed_complete_definitions});
 }
 const jsonRoutes=[];
 for(const r of D.complete_json_routes){
  const before=JSON.parse(await read(r.before)),after=JSON.parse(await read(r.after)),value=JSON.parse(JSON.stringify(before));
  need(new Set(r.fields.map(f=>f.field)).size===r.fields.length,"unique full field routes "+r.role);
  for(const f of r.fields){need(Object.hasOwn(value,f.field)===f.before_present&&(!f.before_present||same(value[f.field],f.before)),"whole original field "+r.role+"/"+f.field);if(f.after_present)value[f.field]=f.after;else delete value[f.field];}
  need(same(value,after),"whole new input object "+r.role);
  for(const f of r.fields.slice().reverse()){need(Object.hasOwn(value,f.field)===f.after_present&&(!f.after_present||same(value[f.field],f.after)),"whole new field "+r.role+"/"+f.field);if(f.before_present)value[f.field]=f.before;else delete value[f.field];}
  need(same(value,before),"whole original input restored "+r.role);
  jsonRoutes.push({role:r.role,before:r.before,after:r.after,complete_fields:r.fields.map(f=>f.field),complete_inverse_equal:true});
 }
 const W=JSON.parse(await read(D.integrated_native_input)),E=JSON.parse(await read(D.integrated_installed_input)),OW=JSON.parse(await read(D.original_native_input)),OE=JSON.parse(await read(D.original_installed_input));
 const S=JSON.parse(await read(D.shared_runtime_manifest)),N=JSON.parse(await read(D.native_runtime_manifest)),R=JSON.parse(await read(D.adapter_ready));
 const byRole=Object.fromEntries(R.files.map(p=>[p.role,{path:p.path,...pinIdentity(p)}]));
 need(W.schema==="heptatorch.integrated-f64-native-workflow.input.v1"&&E.schema==="heptatorch.integrated-f64-installed-workflow.input.v1","separate current workflow input schemas");
 need(W.profile===D.profile&&E.profile===D.profile&&S.profile===D.profile&&N.profile===D.profile,"all producers and consumers select one integrated profile");
 for(const x of [W,E]){
  need(same(x.source_runtime,S.producer.source_runtime)&&same(x.source_counts,S.producer.source_counts),"same full integrated source identity and census");
  need(same(x.programs.build,S.producer.program)&&same(x.inputs.build,S.producer.input),"same complete integrated builder and fixed input");
  need(x.files.length===x.file_count&&x.files.filter(p=>p.path.endsWith(".py")).length===x.python_count&&x.files.reduce((s,p)=>s+p.bytes,0)===x.full_file_bytes,"whole workflow runtime census "+x.schema);
  need(same(x.files.map(p=>p.path),[...new Set(x.files.map(p=>p.path))].sort()),"whole workflow ordinal unique file roster "+x.schema);
  const index=new Map(x.files.map(p=>[p.path,p]));
  for(const [role,p]of Object.entries({...x.programs,...Object.fromEntries(Object.entries(x.inputs).map(([k,v])=>["input-"+k,v]))}))need(index.has(p.path)&&same(index.get(p.path),p),"all whole execution roles in closure "+x.schema+"/"+role);
  need(same(x.retained_files,OW.retained_files)&&x.retained_commit===OW.retained_commit&&x.retained_tree===OW.retained_tree,"unchanged detached retained source domain "+x.schema);
 }
 need(W.file_count===178&&W.python_count===95&&W.full_file_bytes===26964880,"native178/95/26964880");
 need(E.file_count===184&&E.python_count===99&&E.full_file_bytes===27200628,"installed184/99/27200628");
 need(same(W.programs.native,N.native_program)&&same(W.inputs.native,N.native_input)&&same(W.inputs.native_runtime,D.native_runtime_manifest),"actual integrated F64 worker and native input");
 need(same(W.programs.runtime_controls,byRole.F64_runtime_controls),"explicit current F64 runtime controls, no original hardbound worker");
 const controls=await read(W.programs.runtime_controls);
 need(controls.includes(W.programs.native.blob_sha)&&controls.includes(W.programs.native.sha256)&&controls.includes(W.schema),"runtime-control worker and workflow identities agree");
 for(const role of ["client_source","native_utility","reference","reference_parent","private_cache_source","prepare_reference","outer_supervisor","supervisor","emitter_original"])need(same(W.programs[role],OW.programs[role]),"unchanged original execution dependency "+role);
 for(const role of ["client","reference"])need(same(W.inputs[role],OW.inputs[role]),"unchanged original input "+role);
 need(same(E.original_files,W.files)&&same(E.factory_files,S.files)&&same(E.inputs.original_workflow,D.integrated_native_input)&&same(E.inputs.factory,D.shared_runtime_manifest),"complete new native and shared installation domains");
 need(same(E.programs.original_workflow,W.programs.workflow)&&same(E.programs.installer,S.programs.installer)&&same(E.programs.loader_source,S.programs.source_controls)&&same(E.programs.functional,S.programs.functional),"installed controller binds exact current four consumers");
 for(const group of [W.files,S.files,OE.files])for(const p of group)need(E.files.some(q=>q.path===p.path&&same(q,p)),"entire declared ancestor or current runtime retained "+p.path);
 need(same(W.phase_seconds,OW.phase_seconds)&&same(W.budget_accounting,OW.budget_accounting)&&W.workflow_seconds===13080&&W.workflow_step_minutes===220&&W.job_minutes===270,"original nine-stage deadlines and sub-envelope");
 need(same(E.phase_seconds,OE.phase_seconds)&&same(E.budget,OE.budget)&&same(D.original_budget,E.budget)&&E.extension_seconds===2400&&E.extension_step_minutes===42&&E.job_minutes===320,"original installed deadlines and enclosing320-minute job");
 need(same(W.original_population,OW.original_population)&&same(E.original_workloads,OE.original_workloads)&&same(E.original_workloads,W.original_population),"same28/46/before2/two-cold population");
 need(E.added_source_controls===21&&E.added_functional_cases===3&&E.second_cold_build===false&&E.session_timeout===120,"same source21 and three installed finite examples without another build");
 need(same(W.original_reference_identity,OW.original_reference_identity)&&same(E.original_reference_identity,OE.original_reference_identity)&&W.original_reference_identity.source_and_actual_build_equality_claimed===false,"original reference identity preserves distinct source and actual wheel build");
 need(same(W.emission_roles,OW.emission_roles)&&same(E.emission_roles,OE.emission_roles)&&same(W.priority_roles,OW.priority_roles)&&same(E.priority_roles,OE.priority_roles)&&W.console_bytes===2097152&&E.console_bytes===2097152,"entire original emission roster priorities and one2MiB budget");
 need(E.emission_role_count===340&&W.emission_role_count===278&&same(E.emission_roles.slice(0,W.emission_roles.length),W.emission_roles),"all original278 roles prefix complete340 installed roster");
 const oldWF=await read(D.job_derivation.before_workflow),job=await read(D.job_derivation.after);
 const b=oldWF.split(/\n(?=      - name:)/),header=b[0].slice(b[0].indexOf("  f64-leaf-version:\n")),oldJob=header+"\n"+b.slice(1).join("\n"),now=job.split(/\n(?=      - name:)/);
 need(same(identityUTF8(oldJob),D.job_derivation.before_job_identity),"entire original job extraction");
 need(now.length===10&&b.length===10,"same nine actual workflow steps");
 let value=oldJob;
 for(const r of D.job_derivation.complete_block_changes){need(b[r.ordinal]===r.before&&value.split(r.before).length===2,"whole old workflow block "+r.ordinal);value=value.replace(r.before,r.after);}
 need(value===job,"entire forward job composition");
 for(const r of D.job_derivation.complete_block_changes.slice().reverse()){need(value.split(r.after).length===2,"whole inverse workflow block "+r.ordinal);value=value.replace(r.after,r.before);}
 need(value===oldJob,"entire original job restored");
 for(const i of D.job_derivation.unchanged_complete_blocks)need(now[i]===b[i],"unchanged entire checkout/scope block "+i);
 const getPaths=block=>block.split("          sparse-checkout: |\n")[1].split("\n").map(x=>x.trim()).filter(Boolean);
 const paths=[D.job_derivation.workflow_path,D.integrated_installed_input.path,...E.files.map(p=>p.path)].sort();
 need(same(getPaths(now[1]),paths)&&same(paths,D.job_derivation.checkout_paths)&&paths.length===186,"exact186 current checkout paths including real workflow");
 need(same(getPaths(now[2]).sort(),E.retained_files.map(p=>p.path).sort())&&now[2].includes("ref: "+E.retained_commit),"all68 retained checkout paths at the frozen commit");
 const routes=Object.fromEntries(D.complete_program_routes.map(r=>[r.role,r]));
 for(const [i,role,end]of [[4,"installed_preflight","F64_INSTALLED_PREFLIGHT"],[5,"native_preflight","PROFILE_PREFLIGHT"]]){
  const raw=await read(routes[role].after),start=now[i].indexOf("<<'"+end+"'\n");
  need(start>=0,"actual embedded preflight delimiter "+role);
  const rest=now[i].slice(start+("<<'"+end+"'\n").length),stop=rest.indexOf("\n          "+end+"\n");
  need(stop>=0,"actual complete preflight end "+role);
  const embedded=rest.slice(0,stop).split("\n").map(l=>{if(!l.startsWith("          "))throw Error("embedded indentation");return l.slice(10);}).join("\n")+"\n";
  need(embedded===raw,"whole actual embedded preflight equals declared program "+role);
 }
 const limits=[...job.matchAll(/^        timeout-minutes: ([0-9]+)$/gm)].map(m=>+m[1]);
 need(same(limits,[10,10,1,5,5,220,42,5,5])&&limits.reduce((a,b)=>a+b,0)===303&&job.includes("    timeout-minutes: 320\n"),"same303-minute steps inside320-minute job");
 need(now[6].includes("13080s")&&now[6].includes(W.programs.workflow.path)&&now[6].includes(D.integrated_native_input.sha256),"real native controller exact command and deadline");
 need(now[7].includes("2400s")&&now[7].includes(E.programs.extension.path)&&now[7].includes(D.integrated_installed_input.sha256),"real installed controller exact command and deadline");
 need(now[8].includes("--mode emit")&&now[8].includes(E.programs.extension.path)&&now[8].includes(D.integrated_installed_input.sha256),"one complete installed and native evidence emitter");
 need(now[9].includes("include-hidden-files: true")&&now[9].includes("compression-level: 0")&&now[9].includes("${{ env.F64_LEAF_SCOPE }}"),"entire actual output scope artifact retention");
 const extension=await read(E.programs.extension),installer=await read(E.programs.installer),loader=await read(E.programs.loader_source),smoke=await read(E.programs.functional);
 for(const [actual,schema]of [[installer,"heptatorch.integrated-operator-profile.python-install-result.v1"],[loader,"heptatorch.integrated-operator-profile.python-loader-source.v1"],[smoke,"heptatorch.installed-integrated-operator-profile.functional-smoke.v1"]])need(actual.includes(schema)&&extension.includes(schema),"shared installed producer and reader exact schema "+schema);
 need(extension.includes('root/"heptatorch_integrated"/name')&&installer.includes('output / "heptatorch_integrated"'),"shared physical installed package path");
 need(Object.values(D.qualification).every(v=>v===false)&&D.actual_workflow_added===false,"source-only preparation without execution or activation claims");
 return {schema:"heptatorch.integrated-f64-preserved-workflow.complete-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_INTEGRATED_F64_SOURCE_AND_WORKFLOW_ONLY",profile:D.profile,derivation:DERIVATION,complete_checks:checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((s,p)=>s+p.bytes,0),complete_program_routes:programs,complete_JSON_routes:jsonRoutes,native_input:D.integrated_native_input,installed_input:D.integrated_installed_input,job:D.job_derivation.after,runtime:{native_files:W.file_count,native_python:W.python_count,native_bytes:W.full_file_bytes,installed_files:E.file_count,installed_python:E.python_count,installed_bytes:E.full_file_bytes},actual_job_budget_minutes:320,original_cases_each:28,original_backward_attempts_each:46,source_controls:21,installed_examples:3,qualification:D.qualification};
})
