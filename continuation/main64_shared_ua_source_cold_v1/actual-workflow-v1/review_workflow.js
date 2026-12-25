async function reviewSharedUAActualWorkflow(IO,H,spec) {
 "use strict";
 let checks=0;const labels=[];
 const need=(v,m)=>{checks++;if(!v)throw Error(m);labels.push(m);};
 const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
 const same=(a,b)=>canon(a)===canon(b);
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const occurrences=(s,x)=>s.split(x).length-1;
 const roles=["generator","original_workflow","original_input","original_preflight","successor_workflow","successor_input","successor_preflight","successor_program","derivation"];
 need(spec.schema==="heptatorch.shared-ua-actual-workflow.review-input.v1","review input schema");
 need(same(Object.keys(spec.inputs).sort(),roles.slice().sort()),"exact nine complete review roles");
 function valid(p,authority) {
  need(p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"safe exact relative pin path");
  need(/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete pin identity fields");
  need(!authority||p.bytes>0,"nonempty review authority");
  if(p.bytes===0)need(same(id(p),H.identity("")),"canonical whole empty fixture identity");
 }
 for(const role of roles)valid(spec.inputs[role],true);
 const values=await Promise.all(roles.map(role=>IO.read(spec.inputs[role])));
 const raw=Object.fromEntries(roles.map((role,i)=>[role,values[i]]));
 for(const role of roles)need(typeof raw[role]==="string"&&same(H.identity(raw[role]),id(spec.inputs[role])),"entire fixed role "+role);
 const before=raw.original_workflow,after=raw.successor_workflow,oldW=JSON.parse(raw.original_input),W=JSON.parse(raw.successor_input),D=JSON.parse(raw.derivation);
 const WF=".github/workflows/hia-main4396-observing-source-two-cold.yml";
 const NS="continuation/main64_shared_ua_source_cold_v1/outer-source-adapter-v1/";
 need(spec.inputs.original_workflow.path===WF&&spec.inputs.successor_workflow.path===WF,"preserved actual workflow path");
 need(spec.inputs.original_workflow.blob_sha==="1553c6b48098277c0f3ae25afb999b0fdb5902f6"&&spec.inputs.original_input.blob_sha==="ce40f9e37944883156245feaf2baf07e26260354"&&spec.inputs.original_preflight.blob_sha==="3fc5fde97f54e6109542377ab410fba294888d43","fixed three complete predecessor bodies");
 need(spec.inputs.generator.blob_sha==="751e754a0c258e36977186c87b5a6e8048bd6d9e","actual zero-byte-safe published generator");
 need(spec.inputs.successor_input.path===NS+"workflow-input.json"&&spec.inputs.successor_preflight.path===NS+"preflight.py"&&spec.inputs.successor_program.path===NS+"workflow.py","actual bound namespace");
 need(same(W.programs.preflight,spec.inputs.successor_preflight)&&same(W.programs.workflow,spec.inputs.successor_program),"actual full program role bindings");
 need(W.file_count===899&&W.python_count===147&&W.full_file_bytes===104534789,"actual complete runtime census");
 const map=new Map();
 for(const p of W.files){valid(p,false);need(!map.has(p.path),"unique runtime path "+p.path);map.set(p.path,p);}
 need(same([...map.keys()],[...map.keys()].sort())&&map.size===W.file_count,"complete sorted runtime union");
 need(W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes&&W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count,"recomputed runtime byte and Python counts");
 for(const p of Object.values(W.programs))need(same(map.get(p.path),p),"runtime contains full execution authority "+p.path);
 const newPaths=[...new Set([WF,spec.inputs.successor_input.path,...map.keys()])].sort();
 const oldPaths=[...new Set([WF,spec.inputs.original_input.path,...oldW.files.map(p=>p.path)])].sort();
 need(newPaths.length===901&&oldPaths.length===874,"complete current checkout counts");
 for(const p of newPaths)need(/^[A-Za-z0-9_.\/-]+$/.test(p),"literal-safe complete current path "+p);
 const wanted=[];
 function edit(label,before,after,count=1){wanted.push({label,before,after,occurrences:count,before_identity:H.identity(before),after_identity:H.identity(after)});}
 const push=paths=>"    paths:\n"+paths.map(p=>"      - '"+p+"'\n").join("")+"  workflow_dispatch: {}\n";
 const checkout=paths=>"          sparse-checkout: |\n"+paths.map(p=>"            "+p+"\n").join("")+"      - name: Checkout original detached retained source carrier\n";
 function inline(body){need(body.endsWith("\n")&&!body.includes("\r"),"whole LF preflight");return "<<'MAIN4396_PREFLIGHT'\n"+body.slice(0,-1).split("\n").map(l=>"          "+l).join("\n")+"\n          MAIN4396_PREFLIGHT\n";}
 edit("complete push path list",push(oldPaths),push(newPaths));
 edit("complete current sparse checkout",checkout(oldPaths),checkout(newPaths));
 edit("complete embedded preflight",inline(raw.original_preflight),inline(raw.successor_preflight));
 edit("supervise and emit program path",oldW.programs.workflow.path+" --mode ",W.programs.workflow.path+" --mode ",2);
 edit("three actual input path arguments",'"$PWD/'+spec.inputs.original_input.path+'"','"$PWD/'+spec.inputs.successor_input.path+'"',3);
 edit("preflight actual whole input SHA256 argument",'"'+spec.inputs.original_input.sha256+'" "$MAIN4396_COLD_SCOPE" ','"'+spec.inputs.successor_input.sha256+'" "$MAIN4396_COLD_SCOPE" ');
 edit("supervise and emit actual whole input SHA256 arguments",'--input-sha256 "'+spec.inputs.original_input.sha256+'" --scope ','--input-sha256 "'+spec.inputs.successor_input.sha256+'" --scope ',2);
 edit("display name","name: Exact main4396 observing SOURCE and two64-object cold builds\n","name: Exact shared-entry main4397 SOURCE and two64-object cold builds\n");
 edit("current checkout step label","      - name: Checkout every fixed main4396 SOURCE and cold input\n","      - name: Checkout every fixed shared-entry main4397 SOURCE and cold input\n");
 need(wanted.length===9&&same(wanted,D.edits),"all nine exact edit classes independently reconstructed");
 let forward=before;
 for(const e of wanted){need(occurrences(forward,e.before)===e.occurrences,"forward whole literal "+e.label);forward=forward.split(e.before).join(e.after);}
 need(forward===after,"complete independently reconstructed workflow");
 let inverse=after;
 for(const e of wanted.slice().reverse()){need(occurrences(inverse,e.after)===e.occurrences,"inverse whole literal "+e.label);inverse=inverse.split(e.after).join(e.before);}
 need(inverse===before&&same(H.identity(inverse),id(spec.inputs.original_workflow)),"complete whole inverse to the fixed original workflow");
 const record=role=>({pin:spec.inputs[role],raw:raw[role]});
 const generated=Function("return "+raw.generator)()(record("original_workflow"),record("original_input"),record("original_preflight"),record("successor_input"),record("successor_preflight"),H);
 need(generated.workflow_raw===after,"fixed published generator exact whole output");
 const full={...generated.derivation,generator:spec.inputs.generator,generator_zero_byte_predicate_addendum:spec.generator_zero_byte_predicate_addendum,authoring_scope:spec.authoring_scope};
 need(same(full,D)&&raw.derivation===JSON.stringify(full,null,2)+"\n","entire fixed derivation and original serialization");
 function span(s,begin,end,label){need(occurrences(s,begin)===1,"unique "+label+" start");const at=s.indexOf(begin)+begin.length,finish=s.indexOf(end,at);need(finish>=at,"complete "+label+" end");return s.slice(at,finish);}
 const pushRows=span(after,"    paths:\n","  workflow_dispatch: {}\n","push").trimEnd().split("\n").map(line=>{const m=/^      - '([^']+)'$/.exec(line);need(!!m,"whole push literal row");return m[1];});
 need(same(pushRows,newPaths),"all 901 push paths equal complete runtime checkout union");
 const stepMatches=[...after.matchAll(/^      - name: (.*)$/gm)];
 const oldMatches=[...before.matchAll(/^      - name: (.*)$/gm)];
 need(stepMatches.length===7&&oldMatches.length===7,"all seven original steps retained");
 const steps=stepMatches.map((m,i)=>({name:m[1],raw:after.slice(m.index,stepMatches[i+1]?.index??after.length)}));
 const oldSteps=oldMatches.map((m,i)=>({name:m[1],raw:before.slice(m.index,oldMatches[i+1]?.index??before.length)}));
 for(let i=1;i<7;i++)need(steps[i].name===oldSteps[i].name,"original step order "+i);
 function sparseRows(step){const marker="          sparse-checkout: |\n";need(occurrences(step.raw,marker)===1,"whole single checkout list");const tail=step.raw.slice(step.raw.indexOf(marker)+marker.length);return tail.trimEnd().split("\n").map(line=>{const m=/^            ([A-Za-z0-9_.\/-]+)$/.exec(line);need(!!m,"whole sparse checkout literal");return m[1];});}
 const currentRows=sparseRows(steps[0]),retainedRows=sparseRows(steps[1]);
 need(same(currentRows,newPaths),"all 901 current sparse paths equal push and runtime");
 need(steps[1].raw===oldSteps[1].raw,"whole retained checkout step unchanged");
 need(retainedRows.length===68&&new Set(retainedRows).size===68&&same(retainedRows.slice().sort(),W.retained_files.map(p=>p.path).sort()),"exact all68 retained paths");
 need(same(W.retained_files,oldW.retained_files)&&W.retained_commit===oldW.retained_commit&&W.retained_tree===oldW.retained_tree,"all retained complete pins and Git authority unchanged");
 for(const p of W.retained_files)valid(p,false);
 need(steps[2].raw===oldSteps[2].raw&&steps[6].raw===oldSteps[6].raw,"entire actual output-creation and upload steps unchanged");
 const preflight=span(steps[3].raw,"<<'MAIN4396_PREFLIGHT'\n","          MAIN4396_PREFLIGHT\n","embedded preflight");
 const pfLines=preflight.slice(0,-1).split("\n");
 need(preflight.endsWith("\n")&&pfLines.every(line=>line.startsWith("          ")),"complete embedded Python indentation");
 const extracted=pfLines.map(line=>line.slice(10)).join("\n")+"\n";
 need(extracted===raw.successor_preflight&&same(H.identity(extracted),id(spec.inputs.successor_preflight)),"exact complete actual preflight body and three identities");
 const preShell=steps[3].raw.slice(0,steps[3].raw.indexOf("<<'MAIN4396_PREFLIGHT'\n"));
 const tailShell=steps[3].raw.slice(steps[3].raw.indexOf("          MAIN4396_PREFLIGHT\n")+"          MAIN4396_PREFLIGHT\n".length);
 need(occurrences(preShell,'"$PWD" "$PWD/'+spec.inputs.successor_input.path+'" "'+spec.inputs.successor_input.sha256+'" "$MAIN4396_COLD_SCOPE"')===1,"actual four positional preflight arguments");
 need(raw.successor_preflight.includes('need(len(sys.argv) == 5, "ROOT INPUT SHA SCOPE required")')&&raw.successor_preflight.includes('Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).resolve(strict=True),\n        sys.argv[3], Path(sys.argv[4]).resolve(strict=True)'),'complete preflight argument binding shape');
 need(raw.successor_program.includes('parser.add_argument("--mode", choices=("run", "supervise", "emit"), required=True)')&&raw.successor_program.includes('for name in ("repository", "input", "input-sha256", "scope"):'),"whole actual runner CLI accepts emitted modes and all four arguments");
 need(raw.successor_program.includes('state = setup(args.repository, args.input, args.input_sha256, args.scope)')&&raw.successor_program.includes('supervise_workflow(state, Path(args.input).resolve(strict=True), args.input_sha256)')&&raw.successor_program.includes('emit_workflow(state)'),"actual CLI routes into supervised execution and emission");
 for(const [i,mode] of [[4,"supervise"],[5,"emit"]]) {
  need(occurrences(steps[i].raw,W.programs.workflow.path+" --mode "+mode)===1,"actual runner mode "+mode);
  need(occurrences(steps[i].raw,'--repository "$PWD"')===1&&occurrences(steps[i].raw,'--input "$PWD/'+spec.inputs.successor_input.path+'"')===1&&occurrences(steps[i].raw,'--input-sha256 "'+spec.inputs.successor_input.sha256+'" --scope "$MAIN4396_COLD_SCOPE"')===1,"all complete runner arguments "+mode);
 }
 const noInline=after.replace("<<'MAIN4396_PREFLIGHT'\n"+preflight+"          MAIN4396_PREFLIGHT\n","<<'MAIN4396_PREFLIGHT'\n          MAIN4396_PREFLIGHT\n");
 need(occurrences(noInline,spec.inputs.successor_input.sha256)===3&&occurrences(noInline,spec.inputs.original_input.sha256)===0,"three and only three actual shell input SHA arguments");
 need(occurrences(preShell,'/usr/bin/python3.12 -I -S -B -')===1&&steps[4].raw.includes('/usr/bin/python3.12 -I -S -B')&&steps[5].raw.includes('/usr/bin/python3.12 -I -S -B'),"all actual Python entry flags preserved");
 for(const [i,stem] of [[3,"preflight"],[4,"workflow"],[5,"emitter"]]) {
  const shell=i===3?preShell+tailShell:steps[i].raw;
  need(shell.includes('status=$?')&&shell.includes('"$MAIN4396_COLD_SCOPE/'+stem+'.exit"')&&shell.includes('exit "$status"'),"real exit and complete shell status retention "+stem);
  need(shell.includes('"$MAIN4396_COLD_SCOPE/'+stem+'.stderr"'),"real stderr retention "+stem);
 }
 need(preShell.includes('"$MAIN4396_COLD_SCOPE/preflight.stdout"')&&steps[4].raw.includes('"$MAIN4396_COLD_SCOPE/workflow.stdout"'),"complete non-console main process stdout retention");
 need(steps[5].raw.includes("always()")&&steps[6].raw.includes("always()"),"emission and full artifact failure retention");
 const stepMinutes=steps.map(s=>{const m=/^        timeout-minutes: (\d+)$/m.exec(s.raw);need(!!m,"explicit whole step deadline");return Number(m[1]);});
 need(same(stepMinutes,[10,10,1,5,211,5,5])&&same(stepMinutes,W.budget.step_minutes)&&stepMinutes.reduce((n,x)=>n+x,0)===247,"complete seven-step 247-minute sum");
 need(after.includes("  main4396-source-cold:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 249\n")&&W.job==="main4396-source-cold"&&W.job_minutes===249,"fixed real job and249-minute limit");
 need(same(W.budget,oldW.budget)&&same(W.phase_seconds,oldW.phase_seconds),"entire original budget and phase objects unchanged");
 const budget=W.budget;
 for(const [key,value] of Object.entries({phase_count:16,run_phase_cap_sum_seconds:10500,new_run_process_envelope_seconds:11524,independent_complete_reader_seconds:600,new_combined_parent_envelope_seconds:12424,outer_shell_timeout_seconds:12514,outer_shell_kill_after_seconds:30,additional_final_SOURCE_batch_run_seconds:600,additional_final_SOURCE_batch_read_seconds:600}))need(budget[key]===value,"fixed complete budget "+key);
 need(budget.run_phase_cap_sum_seconds+budget.explicit_supervisor_wait_seconds_all_phases_conservative+budget.remaining_run_validation_io_margin_after_explicit_waits_seconds===11524,"run phases and original stop/read margins");
 need(11524+600===budget.inner_run_and_read_caps_sum_seconds&&budget.inner_run_and_read_caps_sum_seconds+budget.controller_margin_seconds===12424,"independent complete reader and combined parent envelope");
 need(preShell.includes("timeout --signal=TERM --kill-after=30s 270s ")&&steps[4].raw.includes("timeout --signal=TERM --kill-after=30s 12514s ")&&steps[5].raw.includes("timeout --signal=TERM --kill-after=30s 270s "),"all real shell timeout and grace literals");
 need(12514+30<=211*60&&270+30===5*60&&247<249,"unchanged explicit deadline bounds");
 const concurrency=span(after,"concurrency:\n","jobs:\n","concurrency");
 need(concurrency===span(before,"concurrency:\n","jobs:\n","original concurrency")&&concurrency.includes("cancel-in-progress: false"),"whole original ref-and-SHA concurrency unchanged");
 need(same(W.actual_context,oldW.actual_context)&&same(W.qualification,oldW.qualification)&&same(W.post_capture,oldW.post_capture),"actual context, qualification and post-capture contract unchanged");
 need(W.console_bytes===2097152&&W.role_count===536&&W.emission_roles.length===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25,"fixed console and536/209/25 counts");
 need(same(W.emission_roles.slice(0,534),oldW.emission_roles)&&same(W.priority_roles.slice(0,207),oldW.priority_roles)&&same(W.required_success_whole_roles,oldW.required_success_whole_roles),"whole ordered original evidence roles, priorities and all25 requirements");
 need(new Set(W.emission_roles.map(x=>x.role)).size===536&&new Set(W.priority_roles).size===209,"unique complete emission and priority domains");
 need(W.build_scope.functions===4397&&W.build_scope.units===64&&W.build_scope.source82===82&&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65&&same(W.build_scope.source_chain_order,[...oldW.build_scope.source_chain_order,"shared-ua-entry"]),"exact real sharedSOURCE scope and append-only chain");
 const empties=W.files.filter(p=>p.bytes===0),oldMap=new Map(oldW.files.map(p=>[p.path,p]));
 need(empties.length===2&&empties.every(p=>same(p,oldMap.get(p.path))&&same(id(p),H.identity(""))),"both real zero-byte fixtures preserved without relaxing nonempty authority");
 const observed={
  current_paths:901,retained_paths:68,runtime:{files:899,python:147,bytes:104534789},
  edit_classes:wanted.map(e=>({label:e.label,occurrences:e.occurrences,before_identity:e.before_identity,after_identity:e.after_identity})),
  whole_inverse:H.identity(inverse),embedded_preflight:H.identity(extracted),
  historical_old_input_SHA256_occurrences_inside_actual_preflight:occurrences(extracted,spec.inputs.original_input.sha256),
  actual_input_SHA256_occurrences_outside_preflight:3,
  steps:steps.map((s,i)=>({name:s.name,timeout_minutes:stepMinutes[i]})),
  budget:W.budget,phase_seconds:W.phase_seconds,job:W.job,
  roles:{emission:536,priority:209,required_success:25,console_bytes:2097152},
  added_evidence_roles:W.emission_roles.slice(534),added_priorities:W.priority_roles.slice(207),
  source_scope:W.build_scope,source_profile:W.profile,empty_runtime_descriptors:empties,
  protected_complete_steps:{retained_checkout:H.identity(steps[1].raw),actual_scope_creation:H.identity(steps[2].raw),artifact_upload:H.identity(steps[6].raw)},
  checkout_paths_identity:H.identity(JSON.stringify(newPaths,null,2)+"\n"),
  retained_paths_identity:H.identity(JSON.stringify(retainedRows,null,2)+"\n"),
  runtime_bodies_read:false,fresh_branch_lease_performed:false,measured_runtime:false
 };
 return {schema:"heptatorch.shared-ua-actual-workflow.complete-review.v1",status:"COMPLETE_ACTUAL_WORKFLOW_SOURCE_REVIEW_ONLY",inputs:spec.inputs,assertion_count:checks,ordered_assertion_log_identity:H.identity(JSON.stringify(labels,null,2)+"\n"),whole_read_count:roles.length,whole_read_bytes:roles.reduce((n,r)=>n+spec.inputs[r].bytes,0),observed,relationship:{reviewer_is_Batch_M_binding_author:true,generator_author:"root",outer_author:"native_held_review",scope:"Independent actual YAML derivation/CLI/checkout/budget checks; no new independent qualification of own Batch/M or underlying SOURCE."},qualification:{actual_CPython:false,actual_HIA:false,actual_cold_build:false,actual_SOURCE_pipeline:false,actual_numeric:false,old_closed_entries_replayed:false,big_SOURCE_replayed:false,Actions_accessed:false,refs_written:false}};
}