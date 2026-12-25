(async function reviewIntegratedRootSeedTwoJobWorkflow(IO,H,D_PIN,WHEEL_INDEX_PIN) {
 const checks=[],whole=[],memo=new Map();function need(x,m){if(!x)throw Error(m);checks.push(m)}
 function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object")return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));return a===b}
 const key=p=>p.path+"@"+p.blob_sha;
 function accept(pin,raw){const k=key(pin);if(memo.has(k))return memo.get(k);const h=H.identity(raw);for(const f of ["blob_sha","bytes","sha256"])need(h[f]===pin[f],"whole "+f+" "+k);memo.set(k,raw);whole.push(pin);return raw}
 async function read(pin){if(memo.has(key(pin)))return memo.get(key(pin));return accept(pin,await IO.read(pin))}
 async function many(pins){for(let at=0;at<pins.length;at+=8){const rows=pins.slice(at,at+8),rs=await Promise.allSettled(rows.map(async p=>({pin:p,raw:memo.has(key(p))?memo.get(key(p)):await IO.read(p)})));for(let i=0;i<rows.length;i++){if(rs[i].status!=="fulfilled")throw Error("whole input failed "+key(rows[i])+": "+rs[i].reason);accept(rs[i].value.pin,rs[i].value.raw)}}}
 function defs(t){const m=[...t.matchAll(/^(?:def|class) ([A-Za-z0-9_]+)/gm)];return Object.fromEntries(m.map((x,i)=>[x[1],t.slice(x.index,m[i+1]?.index??t.length)]))}
 function pin3(p){return Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]))}

 const enc=v=>JSON.stringify(v,null,2)+"\n",pin4=p=>Object.fromEntries(["path","blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
 function replay(before,after,edits,label){let v=before;for(const [i,e] of edits.entries()){need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&e.before!==e.after&&Number.isInteger(e.count)&&e.count>0,"complete literal "+label+"/"+i);need(v.split(e.before).length-1===e.count,"forward literal count "+label+"/"+i);v=v.split(e.before).join(e.after)}need(v===after,"whole forward "+label);for(const [i,e] of [...edits].reverse().entries()){need(v.split(e.after).length-1===e.count,"inverse literal count "+label+"/"+i);v=v.split(e.after).join(e.before)}need(v===before,"whole inverse "+label)}
 function union(...groups){const m=new Map();for(const rows of groups)for(const p of rows){const q=pin4(p);need(!m.has(q.path)||same(m.get(q.path),q),"same current path "+q.path);m.set(q.path,q)}return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)}
 function census(x,label){const paths=x.files.map(p=>p.path);need(same(paths,[...new Set(paths)].sort()),"complete unique sorted paths "+label);need(x.file_count===x.files.length&&x.python_count===x.files.filter(p=>p.path.endsWith(".py")).length&&x.full_file_bytes===x.files.reduce((n,p)=>n+p.bytes,0),"complete file/Python/byte census "+label)}

 const D=JSON.parse(await read(D_PIN)),W=JSON.parse(await read(WHEEL_INDEX_PIN));
 need(D.schema==="heptatorch.integrated-root-seed-profile.two-job-workflow-derivation.v1","exact workflow derivation schema");
 need(D.profile==="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1","exact independent profile");
 let wheel="",off=0;for(const [i,row] of W.parts.entries()){need(row.ordinal===i&&row.byte_offset===off,"wheel contiguous part "+i);wheel+=await read(row.pin);off+=row.pin.bytes}accept({path:W.original_path,...W.identity},wheel);
 need(W.identity.blob_sha==="6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","whole original wheel anchor");
 await many(D.runtime.files);census(D.runtime,"two-job runtime");await many(D.execution_payload);
 need(D.runtime.file_count===257&&D.runtime.python_count===146&&D.runtime.full_file_bytes===32083592,"frozen257/146/32083592 closure");
 const PI=JSON.parse(await read(D.producer.input)),P=await read(D.producer.program),AR=JSON.parse(await read(D.component_READY)),OR=JSON.parse(await read(D.original_two_job_READY)),OA=JSON.parse(await read(D.original_adapter_READY)),CD=JSON.parse(await read(D.component_derivation)),CH=JSON.parse(await read(D.component_handoff));
 need(same(AR.producer.program,D.producer.program)&&same(AR.producer.input,D.producer.input)&&same(CH.producer.program,D.producer.program)&&same(CH.producer.input,D.producer.input),"all component producer pins exact");
 need(same(PI.after_runtime,D.source_runtime)&&same(PI.after_counts,D.source_counts)&&same(AR.producer.source_runtime,D.source_runtime)&&same(AR.producer.source_counts,D.source_counts),"whole new source identity and complete count binding");
 need(D.source_runtime.blob_sha==="86c827b0aca6be4d5d16339d5561e58e693a7b3c"&&D.source_runtime.bytes===14699158&&D.source_runtime.sha256==="a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12","fixed86c827 complete identity");
 need(PI.external_calls===22463&&Object.keys(PI.unchanged_objects).length===44&&Object.keys(PI.limits).length===14,"original44-object/22463-call/14-limit contract");
 need(same(D.retained.files,PI.retained_files)&&same(D.retained.commit,PI.retained_commit)&&same(D.retained.tree,PI.retained_tree)&&D.retained.files.length===68,"original complete retained68 contract");
 let aggregate="",position=0;for(const [i,row] of PI.aggregate_parts.parts.entries()){need(row.ordinal===i&&row.byte_offset===position,"aggregate contiguous part "+i);aggregate+=await read(row.pin);position+=row.pin.bytes}accept(PI.aggregate_parts.logical_original,aggregate);
 need(PI.aggregate_parts.logical_original.blob_sha==="6fa07727fc7e885894116b6521361646363eee58","whole original aggregate explicitly reconstructed");
 const runtime=new Map(D.runtime.files.map(p=>[p.path,p]));for(const p of PI.files)need(same(runtime.get(p.path),pin4(p)),"complete producer dependency "+p.path);for(const p of AR.runtime_closure.files)need(same(runtime.get(p.path),pin4(p)),"complete adapter dependency "+p.path);
 const programResults=[];need(D.program_routes.length===6,"six full program routes");
 for(const route of D.program_routes){const before=await read(route.before),after=await read(route.after);need(route.edits.length===(route.role==="Heaviside_workflow"?3:2),"exact PREFIX/profile and sole ordinary smoke repair literals "+route.role);replay(before,after,route.edits,route.role);const a=defs(before),b=defs(after);need(same(Object.keys(a),Object.keys(b)),"same complete definitions "+route.role);const unchanged=Object.keys(a).filter(n=>a[n]===b[n]),changed=Object.keys(a).filter(n=>a[n]!==b[n]);need(same(unchanged,route.unchanged_complete_definitions)&&same(changed,route.changed_complete_definitions),"whole definition partition "+route.role);for(const n of unchanged)need(a[n]===b[n],"complete preserved definition "+route.role+"/"+n);if(route.role.endsWith("preflight"))need(same(changed,["main"]),"preflight only main label "+route.role);else if(route.role==="Heaviside_workflow")need(same(changed,["profile_phase_command"]),"sole actual no-site smoke command function");else need(changed.length===0,"all workflow function bodies preserved "+route.role);programResults.push({role:route.role,before:route.before,after:route.after,literal_groups:route.edits.length,protected_definitions:unchanged,changed_definitions:changed,whole_forward_inverse:true})}

 const jsonResults=[],JSONs={};need(D.JSON_field_routes.length===3,"three full JSON input routes");
 for(const p of D.JSON_field_routes){const r=JSON.parse(await read(p)),br=await read(r.before),ar=await read(r.after),before=JSON.parse(br),after=JSON.parse(ar),v=JSON.parse(JSON.stringify(before));need(enc(before)===br&&enc(after)===ar,"complete canonical JSON bytes "+r.role);need(new Set(r.fields.map(f=>f.key)).size===r.fields.length,"unique full JSON fields "+r.role);
 for(const f of r.fields){need(Object.hasOwn(v,f.key)===f.before_present&&(!f.before_present||same(v[f.key],f.before)),"complete before field "+r.role+"/"+f.key);if(f.after_present)v[f.key]=f.after;else delete v[f.key]}
 need(same(v,after)&&enc(v)===ar,"complete JSON forward values and bytes "+r.role);
 for(const f of [...r.fields].reverse()){need(Object.hasOwn(v,f.key)===f.after_present&&(!f.after_present||same(v[f.key],f.after)),"complete after field "+r.role+"/"+f.key);if(f.before_present)v[f.key]=f.before;else delete v[f.key]}
 need(same(v,before)&&enc(v)===br,"complete JSON inverse values and bytes "+r.role);
 const unchanged=[...new Set([...Object.keys(before),...Object.keys(after)])].sort().filter(k=>same(before[k],after[k]));need(same(unchanged,r.unchanged_fields),"complete unchanged JSON field partition "+r.role);
 census(before,r.role+" original");census(after,r.role+" new");const fm=new Map(after.files.map(p=>[p.path,p]));for(const p of before.files)need(same(fm.get(p.path),p),"original runtime path and identity retained "+r.role+"/"+p.path);for(const p of after.files)need(same(runtime.get(p.path),pin4(p)),"complete nested runtime "+r.role+"/"+p.path);
 for(const k of ["phase_seconds","workflow_seconds","workflow_step_minutes","job_minutes","budget_accounting","budget","console_bytes","emission_roles","emission_role_count","priority_roles","original_population","original_workloads","ordered_phases","inner_functional_phase_seconds","retained_files","retained_commit","retained_tree","qualification","failure_policy"])if(Object.hasOwn(before,k))need(same(before[k],after[k]),"complete policy/population/role unchanged "+r.role+"/"+k);
 JSONs[r.role]={before,after,beforePin:r.before,afterPin:r.after};jsonResults.push({role:r.role,proof:p,before:r.before,after:r.after,changed_fields:r.fields.map(f=>f.key),original_file_count:before.file_count,new_file_count:after.file_count,new_python_count:after.python_count,new_full_file_bytes:after.full_file_bytes,whole_forward_inverse:true});
 }
 const B=JSONs.F64_workflow_input.after,J=JSONs.installed_workflow_input.after,V=JSONs.Heaviside_workflow_input.after;
 for(const x of [B,J,V]){need(same(x.programs.build,D.producer.program),"exact active producer role "+x.schema);need(same(x.inputs.build,D.producer.input),"exact active producer input "+x.schema)}
 need(same(B.programs.workflow,D.programs.F64_workflow)&&same(B.programs.preflight,D.programs.F64_preflight),"F64 complete parent/preflight binding");
 need(same(B.programs.native,D.bindings.component_programs.F64_native)&&same(B.programs.runtime_controls,D.bindings.component_programs.F64_runtime_controls)&&same(B.inputs.native,D.bindings.component_inputs.native)&&same(B.inputs.native_runtime,D.bindings.component_inputs.F64_runtime),"F64 native/runtime complete roles");
 need(same(J.programs.original_workflow,D.programs.F64_workflow)&&same(J.inputs.original_workflow,D.inputs.base)&&same(J.programs.extension,D.programs.installed_workflow)&&same(J.programs.preflight,D.programs.installed_preflight),"installation full original workflow role");
 need(same(J.inputs.factory,D.bindings.component_inputs.shared)&&same(J.programs.installer,D.bindings.component_programs.installer)&&same(J.programs.loader_source,D.bindings.component_programs.source_controls)&&same(J.programs.functional,D.bindings.component_programs.functional),"exact installer/SOURCE21/functional3 roles");
 need(same(V.programs.workflow,D.programs.Heaviside_workflow)&&same(V.programs.preflight,D.programs.Heaviside_preflight)&&same(V.programs.functional,D.bindings.component_programs.Heaviside_parent)&&same(V.programs.native,D.bindings.component_programs.Heaviside_native),"Heaviside parent/native/preflight whole roles");
 need(same(V.inputs.functional,D.bindings.component_inputs.heaviside)&&same(V.inputs.installed_runtime,D.bindings.component_inputs.shared),"Heaviside input/install full roles");
 const SI=JSON.parse(await read(D.bindings.component_inputs.shared)),HI=JSON.parse(await read(D.bindings.component_inputs.heaviside)),FI=JSON.parse(await read(D.bindings.component_inputs.F64_runtime)),NI=JSON.parse(await read(D.bindings.component_inputs.native));
 need(same(J.original_files,B.files)&&same(J.factory_files,SI.files)&&J.original_files.length===198&&J.factory_files.length===137,"exact original198 and factory137 full domains");
 need(NI.case_count===28&&NI.backward_attempts===46&&NI.before_None_refusals===2,"original28/46/twoBefore F64 population");
 need(HI.cases===52&&HI.primary_calls===104&&HI.reference_successes===100&&HI.shape_refusals===4&&HI.continuations===4&&HI.native_operations===108&&HI.source_controls===19,"original52/104/4/19 Heaviside population");
 need(SI.entry_contracts.source_controls===21&&SI.entry_contracts.original_functional_examples===3&&!SI.entry_contracts.session_binary_override_allowed&&!SI.entry_contracts.session_expected_sha256_override_allowed,"installed21/3 and forced observed image SHA");
 need(same(SI.complete_client14,PI.client14)&&same(HI.client14,PI.client14),"one complete final14 across consumers");
 need(same(HI.phase_seconds,{source:600,"source-read":600,reference:2040,native:600})&&HI.serial_phase_seconds===3840,"four original functional inner phase caps");

 const SC=D.ordinary_smoke_context_repair,carrier=await read(SC.complete_carrier),beforeSmoke=await read(SC.before_complete_function),afterSmoke=await read(SC.after_complete_function);
 need(carrier===await read(D.programs.Heaviside_workflow),"exact independently authored complete smoke repair carrier");
 need(defs(carrier).profile_phase_command===afterSmoke,"complete after smoke function extracted from active workflow");
 const oldH=D.program_routes.find(x=>x.role==="Heaviside_workflow");need(defs(await read(oldH.before)).profile_phase_command===beforeSmoke,"complete original smoke function extracted from exact old workflow");
 replay(beforeSmoke,afterSmoke,[{before:'entry("functional", site=True)',after:'entry("functional")',count:1}],"sole actual standard-library smoke command");
 need(same(SC.actual_child_flags,["-I","-S","-B"])&&SC.Torch52_reference_process_unchanged&&SC.F64_installed_stage_command_already_no_site&&!SC.arbitrary_site_enabled_public_loader_supported,"explicit real no-site scope without public site generalization");
 const Y=JSON.parse(await read(D.YAML_literal_derivation)),beforeY=await read(Y.before),afterY=await read(Y.after);
 need(same(Y.before,OR.workflow)&&same(Y.after,D.workflow),"exact whole old/new YAML pins");
 need(Y.jobs.length===2&&Y.jobs[0].label==="F64"&&Y.jobs[1].label==="Heaviside","original two job order");
 replay(Y.header.before,Y.header.after,Y.header.edits,"independent header");let beforeJoin=Y.header.before,afterJoin=Y.header.after;
 const jobResults=[];for(const j of Y.jobs){replay(j.before,j.after,j.edits,j.label+" whole job");beforeJoin+=j.before;afterJoin+=j.after;
 need(same(j.before.match(/^\s+timeout-minutes: \d+/gm),j.after.match(/^\s+timeout-minutes: \d+/gm)),"all exact job/step deadlines unchanged "+j.label);
 need(same(j.before.match(/timeout --signal=TERM --kill-after=\d+s \d+s/g),j.after.match(/timeout --signal=TERM --kill-after=\d+s \d+s/g)),"all exact shell timeout/grace unchanged "+j.label);
 const cb=[...j.before.matchAll(/^          sparse-checkout: \|\n((?:            .*\n)+)/gm)],ca=[...j.after.matchAll(/^          sparse-checkout: \|\n((?:            .*\n)+)/gm)],lines=t=>t.split("\n").filter(Boolean).map(s=>s.trim());
 need(cb.length===2&&ca.length===2,"two original current/retained checkouts "+j.label);
 need(same(lines(ca[0][1]),j.current_checkout)&&same(j.current_checkout,D.current_checkout[j.label]),"complete new current checkout exact "+j.label);
 need(cb[1][1]===ca[1][1]&&same(lines(ca[1][1]).slice().sort(),D.retained.files.map(p=>p.path).sort())&&new Set(lines(ca[1][1])).size===68,"complete original retained68 checkout exact "+j.label);
 const current=j.label==="F64"?J:V,ip=j.label==="F64"?D.inputs.installed:D.inputs.heaviside;
 need(same(j.current_checkout,union(current.files,[ip]).map(p=>p.path).concat(D.workflow.path).sort()),"entire runtime/W/YAML checkout "+j.label);
 const priorSelf=j.label==="F64"?JSONs.installed_workflow_input.beforePin.path:JSONs.Heaviside_workflow_input.beforePin.path;for(const p of lines(cb[0][1]).filter(p=>p!==Y.before.path&&p!==priorSelf))need(j.current_checkout.includes(p),"all original dependency checkout paths retained "+j.label+"/"+p);need(j.current_checkout.includes(ip.path)&&j.current_checkout.includes(D.workflow.path),"explicit replacement input/workflow self paths "+j.label);
 const scope=j.label==="F64"?["f64-leaf-version",".f64-leaf-version-current",".f64-leaf-version-retained"]:["public-heaviside-profile",".operator-profile-current",".operator-profile-retained"];
 for(const token of scope)need(j.after.includes(token),"original actual job/root identity "+j.label+"/"+token);
 jobResults.push({job:j.label,current_checkout:j.current_checkout.length,retained_checkout:68,literal_groups:j.edits.length,complete_before:H.identity(j.before),complete_after:H.identity(j.after),all_deadline_literals_unchanged:true});
 }
 need(beforeJoin===beforeY&&afterJoin===afterY,"entire two job YAML concatenation forward and inverse");
 const indent=raw=>raw.split("\n").slice(0,-1).map(line=>"          "+line+"\n").join("");
 for(const role of ["F64_preflight","installed_preflight","Heaviside_preflight"]){const body=indent(await read(D.programs[role]));need(afterY.split(body).length-1===1,"complete exact inline preflight "+role)}
 const FJ=Y.jobs[0].after,HJ=Y.jobs[1].after;
 for(const [role,j,jr] of [["base",FJ,"F64_workflow_input"],["installed",FJ,"installed_workflow_input"],["heaviside",HJ,"Heaviside_workflow_input"]]){const p=D.inputs[role],oldJob=Y.jobs[role==="heaviside"?1:0].before;need(j.split(p.sha256).length-1===oldJob.split(JSONs[jr].beforePin.sha256).length-1,"all active new input SHA occurrences "+role)}
 need(D.current_checkout.F64.length===209&&D.current_checkout.Heaviside.length===211,"complete209/211 current checkouts");
 need(FJ.includes("    timeout-minutes: 320\n")&&HJ.includes("    timeout-minutes: 285\n"),"actual original320/285 job caps");
 need(same(B.phase_seconds,{"client-source":600,"reference-source":600,"runtime-controls":600,build:4200,read:600,"reference-prepare":2040,"actual-reference":2040,"native-a":600,"native-b":600}),"all nine F64 original caps");
 need(Object.values(B.phase_seconds).reduce((a,b)=>a+b,0)===11880&&B.workflow_seconds===13080&&B.workflow_step_minutes===220,"F64 11880 plus1200 read/cleanup");
 need(same(J.budget.new_phase_seconds,{"python-install":600,"python-loader-source":300,"installed-functional":600,"installation-complete-read":600})&&J.budget.new_phase_sum_seconds===2100&&J.budget.new_shell_seconds===2400&&J.budget.new_step_minutes===42,"installed four phases2100 plus300");
 need(J.budget.sum_step_minutes===303&&J.budget.job_minutes===320&&J.budget.remaining_job_minutes===17,"F64 original enclosing job arithmetic");
 need(Object.values(V.phase_seconds).reduce((a,b)=>a+b,0)===14340&&V.serial_phase_seconds===14340&&V.workflow_seconds===14700&&V.workflow_step_minutes===247&&V.workflow_kill_grace_seconds===30&&V.job_minutes===285,"Heaviside14340/14700+30/247/285 arithmetic");
 need(same(V.inner_functional_phase_seconds,HI.phase_seconds)&&V.inner_functional_serial_seconds===3840&&V.private_reference_child_seconds===600,"private600 counted inside original3840");
 const stageMinutes=t=>[...t.matchAll(/^        timeout-minutes: (\d+)$/gm)].reduce((n,m)=>n+Number(m[1]),0);
 need(stageMinutes(FJ)===303&&stageMinutes(HJ)===283,"all YAML explicit step sums303/283");
 need(same(union(J.files,V.files,Object.values(D.inputs)),D.runtime.files),"exact full union257 runtime roster");

 const fr=D.program_routes.find(x=>x.role==="F64_workflow"),hr=D.program_routes.find(x=>x.role==="Heaviside_workflow"),ir=D.program_routes.find(x=>x.role==="installed_workflow");
 const ff=defs(await read(fr.after)),of=defs(await read(fr.before)),hf=defs(await read(hr.after)),oh=defs(await read(hr.before)),ii=defs(await read(ir.after)),oi=defs(await read(ir.before));
 for(const n of ["run_workflow","repeat_after_native","read_failed_native_files","failure_originals","check_phase","run_phase","read_reference"])need(ff[n]===of[n]&&typeof ff[n]==="string","F64 original A/B/stop/failure/reference function "+n);
 for(const n of Object.keys(oh).filter(n=>n!=="profile_phase_command"))need(hf[n]===oh[n],"Heaviside original current/BASE3/read whole function "+n);need(oh.profile_phase_command.replace('entry("functional", site=True)','entry("functional")')===hf.profile_phase_command,"sole complete smoke command repair");
 for(const n of Object.keys(oi))need(ii[n]===oi[n],"installed original parent/read whole function "+n);
 need(B.emission_roles.length===278&&J.emission_roles.length===340&&V.emission_roles.length===272,"original full emission rosters278/340/272");
 need(HI.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&HI.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed source and original wheel domains not equated");
 return {schema:"heptatorch.integrated-root-seed-profile.two-job-workflow-review.v1",status:"PASS_COMPLETE_TWO_JOB_DERIVATION_WITH_EXPLICIT_SMOKE_CONTEXT_REPAIR",derivation:D_PIN,profile:D.profile,producer:D.producer,source_runtime:D.source_runtime,source_counts:D.source_counts,checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),program_routes:programResults,JSON_routes:jsonResults,workflow:D.workflow,jobs:jobResults,runtime:D.runtime,budgets:D.budgets,workloads:D.workloads,qualification:{actual_CPython:false,actual_HIA_compilation:false,actual_native:false,ancestor_numeric_qualification_transferred:false,full_acceptance_changed:false},ordinary_smoke_context_repair:D.ordinary_smoke_context_repair,scope:"Whole immutable source derivation replay; preserves original finite controls, numerical assertions, Owner gates, current/BASE3 separation and stopped failure retention. No protocol/memory or added numerical tests; actual execution remains pending."};
})