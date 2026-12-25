async function deriveFourComponentColdWorkflow(IO,H,tailReadyPin) {
 "use strict";
 if(!tailReadyPin||typeof tailReadyPin.path!=="string"||!Number.isSafeInteger(tailReadyPin.bytes)
  ||tailReadyPin.bytes<=0||!/^[0-9a-f]{40}$/.test(tailReadyPin.blob_sha)||!/^[0-9a-f]{64}$/.test(tailReadyPin.sha256))
  throw Error("complete final tail READY is mandatory before any workflow is instantiated");
 const FIXED={
  "workflow": {
    "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
    "blob_sha": "868d327410a027bde7ef7a918065886dbd68879d",
    "bytes": 219761,
    "sha256": "3afac95644b4c967195a195a0804aa4a25c21ff622a3de07dd92524d80e75d4c"
  },
  "review_input": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/tail-binding-v1/review-input.json",
    "blob_sha": "c6ef905a4ab68166ece7286396fdbc81d7d5beac",
    "bytes": 14077,
    "sha256": "efbbfcea9954e39a50a3ff69ca7ecd2dcb802f00f7c42f553a511e53483ad2a7"
  }
};
 let checks=0;const reads=[];
 const need=(v,label)=>{checks++;if(!v)throw Error("workflow binding: "+label);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b),eq=(a,b,l)=>need(same(a,b),l);
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const pin4=p=>({path:p.path,...id3(p)});
 async function read(p){
  need(p&&p.bytes>=0&&p.bytes<=1048576&&Number.isSafeInteger(p.bytes),"bounded complete physical input");
  const raw=await IO.read(p);eq(H.identity(raw),id3(p),"complete input all3 identities "+p.path);
  reads.push(pin4(p));return raw;
 }
 async function readGroup(specs){
  const out={};
  for(let i=0;i<specs.length;i+=8){
   const group=specs.slice(i,i+8),rs=await Promise.allSettled(group.map(async([k,p])=>[k,await read(p)]));
   for(let j=0;j<rs.length;j++){need(rs[j].status==="fulfilled","complete input "+group[j][0]);const[k,v]=rs[j].value;out[k]=v;}
  }return out;
 }
 function constant(text,name){
  const m=new RegExp("^"+name+" = ","m").exec(text);need(!!m,"actual constant "+name);
  const start=m.index+m[0].length,first=text[start];
  if(first!=="{"&&first!=="[")return JSON.parse(text.slice(start,text.indexOf("\n",start)));
  let depth=0,quoted=false,escape=false;
  for(let i=start;i<text.length;i++){
   const c=text[i];
   if(quoted){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quoted=false;}
   else if(c==='"')quoted=true;
   else if(c==="{"||c==="[")depth++;
   else if(c==="}"||c==="]"){depth--;if(!depth)return JSON.parse(text.slice(start,i+1));}
  }throw Error("unclosed actual constant "+name);
 }
 function one(text,part,label){
  need(typeof part==="string"&&part.length>0&&text.split(part).length===2,"unique full literal "+label);
  return text.indexOf(part);
 }
 function span(text,start,end,label){
  const i=one(text,start,label+" start")+start.length,j=text.indexOf(end,i);
  need(j>=i&&text.indexOf(end,j+end.length)<0,"unique exact suffix "+label);
  return text.slice(i,j);
 }
 function safePath(path){
  need(typeof path==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(path)&&!path.startsWith("/")
   &&path.split("/").every(x=>x&&x!=="."&&x!==".."),"literal safe complete checkout path");
  return path;
 }
 function paths(W,wPin,wfPath){
  need(Array.isArray(W.files)&&W.files.length===W.file_count,"full W runtime descriptor array");
  const list=W.files.map(p=>safePath(p.path));
  eq(list,list.slice().sort(),"complete W runtime sorted");
  need(new Set(list).size===list.length,"complete W runtime unique");
  for(const p of W.files)need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=33554432
    &&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"original runtime32MiB and three identities");
  need(W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"whole runtime declared bytes");
  need(W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count,"complete Python descriptor census");
  need(!list.includes(wPin.path)&&!list.includes(wfPath),"W and workflow remain separate from executable runtime roster");
  return [...list,safePath(wPin.path),safePath(wfPath)].sort();
 }
 const first=await readGroup([["workflow",FIXED.workflow],["review_input",FIXED.review_input],["tail_READY",tailReadyPin]]);
 const oldYAML=first.workflow,RI=JSON.parse(first.review_input),ready=JSON.parse(first.tail_READY);
 const selected=["Q","QI","Outer","PF","W"];
 const bodies=await readGroup([
  ...selected.map(k=>["old"+k,RI.before[k]]),
  ...selected.map(k=>["new"+k,RI.after[k]])
 ]);
 const oldW=JSON.parse(bodies.oldW),W=JSON.parse(bodies.newW);
 const oldQI=JSON.parse(bodies.oldQI),QI=JSON.parse(bodies.newQI);
 need(RI.before.W.path==="continuation/main64_source_batch_aggregate_parse_reuse_v1/outer-source-adapter-v1/workflow-input.json","actual corrected old W locator");
 eq(ready.execution,RI.after,"final tail READY exact five execution authorities");
 eq(ready.author_review.input,FIXED.review_input,"final tail READY exact review-input authority");
 const wfPath=FIXED.workflow.path;
 need(wfPath===".github/workflows/hia-main4396-observing-source-two-cold.yml","same exact workflow path");
 need(RI.after.W.bytes<=1048576&&RI.before.W.bytes<=1048576,"original whole workflow-input1MiB gate");
 const oldPaths=paths(oldW,RI.before.W,wfPath),newPaths=paths(W,RI.after.W,wfPath);
 need(oldPaths.length===902&&newPaths.length===1070,"entire old/new W-derived checkout cardinalities");

 eq(W.programs.workflow,RI.after.Outer,"real final Outer in W");
 eq(W.programs.preflight,RI.after.PF,"real final PF in W");
 eq(W.programs.cold,RI.after.Q,"real final Q in W");
 eq(W.inputs.cold,RI.after.QI,"real final QI in W");
 eq(QI.program,RI.after.Q,"real Q self binding");
 for(const side of ["old","new"]){
  const f=side==="old"?RI.before:RI.after,ww=side==="old"?oldW:W;
  for(const k of ["Outer","PF"]){
   eq(constant(bodies[side+k],"COLD"),f.Q,"actual "+side+k+" Q header");
   eq(constant(bodies[side+k],"COLD_INPUT"),f.QI,"actual "+side+k+" QI header");
   eq(constant(bodies[side+k],"SCHEMA"),ww.schema,"actual "+side+k+" W schema");
   eq(constant(bodies[side+k],"SOURCE_PROFILE"),ww.profile,"actual "+side+k+" SOURCE profile");
  }
 }
 eq(W.budget,QI.budget,"entire W/QI budget equal");
 eq(W.build_scope,QI.build_scope,"entire W/QI build scope equal");
 need(W.build_scope.functions===4400&&W.build_scope.blocks===44503&&W.build_scope.instructions===207236
  &&W.build_scope.units===64&&W.build_scope.external_calls===24044&&W.build_scope.original_whole_unit_objects===22
  &&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65,"true final source/object/cold census");
 for(const key of ["actual_context","budget","build_driver_variant","console_bytes","controller_seconds",
  "emission_roles","execution_step_minutes","job","job_minutes","phase_seconds","post_capture","priority_roles",
  "required_success_whole_roles","retained_commit","retained_files","retained_tree","role_count","schema","qualification"])
  eq(W[key],oldW[key],"entire original workflow contract retained "+key);
 need(W.file_count===1068&&W.python_count===161&&W.full_file_bytes===134124710,"exact final runtime descriptor totals");
 need(W.job==="main4396-source-cold"&&W.execution_step_minutes===211&&W.job_minutes===249
  &&W.controller_seconds===12424&&W.console_bytes===2097152,"exact original job/envelope/console");
 need(W.role_count===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25,"whole original role gates");
 eq(W.phase_seconds,{run:11524,read:600},"original complete run/read envelopes");
 eq(W.budget.step_minutes,[10,10,1,5,211,5,5],"original seven step budgets");
 need(W.budget.total_step_minutes===247&&W.budget.outer_shell_timeout_seconds===12514
  &&W.budget.outer_shell_kill_after_seconds===30&&W.budget.execution_step_margin_seconds===236
  &&W.budget.phase_count===16&&W.budget.run_phase_cap_sum_seconds===10500,"all fixed budget arithmetic");
 eq(W.budget,oldQI.budget,"no old budget cap changed");
 eq(QI.limits,oldQI.limits,"all original14 limits");
 need(Object.keys(QI.limits).length===14&&W.retained_files.length===68,"original14 limits and68 retained");
 eq(QI.compiler,oldQI.compiler,"original compiler identity");
 eq(QI.linker,oldQI.linker,"original linker identity");
 eq(QI.retained_files,oldQI.retained_files,"entire original retained68 descriptors");
 function extractTrigger(text){
  return span(text,"    paths:\n","  workflow_dispatch: {}","push paths");
 }
 function extractSparse(text){
  const start="          sparse-checkout: |\n",i=text.indexOf(start);
  need(i>=0,"first actual sparse-checkout block");
  const j=text.indexOf("      - name: Checkout original detached retained source carrier\n",i);
  need(j>i,"first checkout ends at original detached checkout");
  return text.slice(i+start.length,j);
 }
 const triggerBefore=extractTrigger(oldYAML),sparseBefore=extractSparse(oldYAML);
 const triggerFor=pp=>pp.map(p=>"      - '"+p+"'\n").join("");
 const sparseFor=pp=>pp.map(p=>"            "+p+"\n").join("");
 need(triggerBefore===triggerFor(oldPaths),"entire old push roster matches true old W plus W and workflow");
 need(sparseBefore===sparseFor(oldPaths),"entire old checkout roster matches true old W plus W and workflow");
 const oldRetained=span(oldYAML,"      - name: Checkout original detached retained source carrier\n",
  "      - name: Create independent actual run and attempt output\n","detached retained checkout");
 const retainedMarker="          sparse-checkout: |\n";
 const retainedPos=one(oldRetained,retainedMarker,"retained sparse marker")+retainedMarker.length;
 const retainedText=oldRetained.slice(retainedPos);
 need(retainedText===sparseFor(oldW.retained_files.map(p=>safePath(p.path))),"complete original68 retained checkout order");
 need(oldRetained.includes("          ref: "+W.retained_commit+"\n"),"actual fixed retained commit remains");
 need(oldRetained.includes("          path: "+W.actual_context.retained+"\n"),"actual retained checkout path");

 const open="<<'MAIN4396_PREFLIGHT'\n",close="          MAIN4396_PREFLIGHT\n";
 const pfInlineBefore=span(oldYAML,open,close,"whole embedded preflight");
 function indentPython(python){
  need(python.endsWith("\n")&&!python.includes("\r"),"complete canonical LF Python source");
  return python.slice(0,-1).split("\n").map(line=>"          "+line+"\n").join("");
 }
 need(pfInlineBefore===indentPython(bodies.oldPF),"entire original inline PF equals original fixed Python file");
 const changes=[];
 let yaml=oldYAML;
 function replace(name,before,after){
  need(before!==after,"explicit changed whole region "+name);
  const at=one(yaml,before,name);
  yaml=yaml.slice(0,at)+after+yaml.slice(at+before.length);
  changes.push({name,count:1,before,after,before_identity:H.identity(before),after_identity:H.identity(after)});
 }
 replace("explicit final SOURCE display name",
  "name: Exact shared-entry main4397 SOURCE and two64-object cold builds\n",
  "name: Exact BN NLL Gather Affine main4400 SOURCE and two64-object cold builds\n");
 replace("explicit checkout display name",
  "      - name: Checkout every fixed shared-entry main4397 SOURCE and cold input\n",
  "      - name: Checkout every fixed BN NLL Gather Affine main4400 SOURCE and cold input\n");
 replace("complete actual-runtime push path roster",triggerBefore,triggerFor(newPaths));
 replace("complete actual-runtime current sparse checkout",sparseBefore,sparseFor(newPaths));
 replace("whole final preflight body",pfInlineBefore,indentPython(bodies.newPF));
 const argsBefore='            "$PWD" "$PWD/'+RI.before.W.path+'" "'+RI.before.W.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
 const argsAfter='            "$PWD" "$PWD/'+RI.after.W.path+'" "'+RI.after.W.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
 replace("actual complete W path and SHA passed to preflight",argsBefore,argsAfter);
 function command(text,mode){
  const needle="            "+RI.before.Outer.path+" --mode "+mode+" \\\n";
  const at=one(text,needle,"actual old Outer "+mode);
  const start=text.lastIndexOf("          timeout --signal=TERM --kill-after=30s ",at);
  const end=text.indexOf("          status=$?\n",at);
  need(start>=0&&end>at,"complete original "+mode+" command region");
  return text.slice(start,end);
 }
 function updateCommand(raw){
  for(const [before,after]of [[RI.before.Outer.path,RI.after.Outer.path],[RI.before.W.path,RI.after.W.path],[RI.before.W.sha256,RI.after.W.sha256]]){
   one(raw,before,"actual command pin");raw=raw.replace(before,after);
  }return raw;
 }
 const superviseBefore=command(yaml,"supervise");
 replace("actual final Outer and W supervise command",superviseBefore,updateCommand(superviseBefore));
 const emitBefore=command(yaml,"emit");
 replace("actual final Outer and W emit command",emitBefore,updateCommand(emitBefore));
 need(changes.length===8,"only eight complete literal regions changed");
 let inverse=yaml;
 for(const edit of changes.slice().reverse()){
  const at=one(inverse,edit.after,"inverse "+edit.name);
  inverse=inverse.slice(0,at)+edit.before+inverse.slice(at+edit.after.length);
 }
 need(inverse===oldYAML,"whole original YAML byte-exact inverse");
 eq(H.identity(inverse),id3(FIXED.workflow),"entire old YAML restored all three identities");
 need(extractTrigger(yaml)===triggerFor(newPaths),"entire final push roster");
 need(extractSparse(yaml)===sparseFor(newPaths),"entire final current checkout roster");
 need(span(yaml,open,close,"final whole embedded PF")===indentPython(bodies.newPF),"entire final inline PF equals actual source file");
 const preservedRetained=span(yaml,"      - name: Checkout original detached retained source carrier\n",
  "      - name: Create independent actual run and attempt output\n","final detached retained checkout");
 need(preservedRetained===oldRetained,"entire original retained checkout section unchanged");
 const oldControl=span(oldYAML,"  workflow_dispatch: {}\n","      - name: Checkout every fixed shared-entry main4397 SOURCE and cold input\n","original workflow control");
 const newControl=span(yaml,"  workflow_dispatch: {}\n","      - name: Checkout every fixed BN NLL Gather Affine main4400 SOURCE and cold input\n","final workflow control");
 need(oldControl===newControl,"whole permissions/concurrency/job/runner/control unchanged");

 for(const text of [
  "on:\n  push:\n    branches: [hia/continuation-20261215]\n    paths:\n",
  "  workflow_dispatch: {}\n",
  "  cancel-in-progress: false\n",
  "  group: hia-main64-final-source-two-cold-"+"$"+"{{ github.ref }}-"+"$"+"{{ github.sha }}\n",
  "  main4396-source-cold:\n",
  "    runs-on: ubuntu-24.04\n",
  "    timeout-minutes: 249\n",
  "          ref: "+"$"+"{{ github.sha }}\n",
  "          path: .main4396-source-cold-current\n",
  "          persist-credentials: false\n",
  "          fetch-depth: 1\n",
  "          sparse-checkout-cone-mode: false\n"
 ])need(yaml.includes(text)&&oldYAML.includes(text),"actual original workflow control literal");
 const oldStepNames=[...oldYAML.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);
 const newStepNames=[...yaml.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);
 need(oldStepNames.length===7&&newStepNames.length===7,"exact original seven steps");
 eq(newStepNames.slice(1),oldStepNames.slice(1),"all other six step display names retained");
 const minutes=text=>[...text.matchAll(/^        timeout-minutes: (\d+)$/gm)].map(m=>Number(m[1]));
 eq(minutes(yaml),W.budget.step_minutes,"all seven actual workflow step budgets");
 eq(minutes(yaml),minutes(oldYAML),"all original workflow step budgets");
 const conditions=text=>[...text.matchAll(/^        if: (.+)$/gm)].map(m=>m[1]);
 eq(conditions(yaml),conditions(oldYAML),"entire original always/failure conditions");
 const uses=text=>[...text.matchAll(/^        uses: (.+)$/gm)].map(m=>m[1]);
 eq(uses(yaml),uses(oldYAML),"all exact pinned checkout/upload actions retained");
 const uploadStart="      - name: Retain all complete source product process and failure files\n";
 need(yaml.slice(yaml.indexOf(uploadStart))===oldYAML.slice(oldYAML.indexOf(uploadStart)),"entire original upload/archive step unchanged");
 const scopeStart="      - name: Create independent actual run and attempt output\n",scopeEnd="      - name: Read all fixed inputs and compile all complete Python files\n";
 need(span(yaml,scopeStart,scopeEnd,"final context scope")===span(oldYAML,scopeStart,scopeEnd,"old context scope"),"entire actual run/attempt context creation unchanged");
 need(yaml.includes("          timeout --signal=TERM --kill-after=30s 12514s /usr/bin/python3.12 -I -S -B \\\n"),"actual12514 shell envelope");
 need(yaml.split("timeout --signal=TERM --kill-after=30s 270s /usr/bin/python3.12 -I -S -B").length-1===2,"original preflight and emission270 envelopes");
 need(yaml.split(RI.after.W.sha256).length-1===3,"exact three final W external SHA arguments");
 need(yaml.split("            "+RI.after.Outer.path+" --mode ").length-1===2,"exact final supervise/emit launcher paths");
 const freshIdentity=H.identity(yaml);
 need(freshIdentity.bytes<=1048576,"bounded complete YAML artifact");
 const preserved={job:W.job,workflow_dispatch:true,push_branch:"hia/continuation-20261215",
  trigger_kind_unchanged:true,push_paths_derived_from_actual_W:true,concurrency_cancel_in_progress:false,
  original_concurrency_group:true,original_actions:true,steps:7,step_minutes:W.budget.step_minutes,
  execution_minutes:211,job_minutes:249,total_step_minutes:247,controller_seconds:12424,
  run_seconds:11524,independent_read_seconds:600,outer_shell_seconds:12514,outer_kill_seconds:30,
  execution_margin_seconds:236,phase_count:16,Batch_seconds:600,
  roles:536,priorities:209,required_whole:25,console_bytes:2097152,
  runtime_file_limit_bytes:33554432,workflow_input_limit_bytes:1048576,original14_limits:QI.limits,
  whole_original_retained68:true,all_original_context_paths:true,all_original_stream_exit_and_upload_control:true};
 const ordered=reads.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 const derivation={
  schema:"heptatorch.four-component-cold-workflow.complete-binding-derivation.v1",
  status:"PASS_STATIC_WORKFLOW_BINDING_PENDING_ACTIVATION",
  before:FIXED.workflow,after:{path:wfPath,...freshIdentity},
  tail_review_input:FIXED.review_input,tail_READY:tailReadyPin,
  old_roles:Object.fromEntries(selected.map(k=>[k,RI.before[k]])),
  new_roles:RI.after,source_provider:W.source_provider,source_runtime:W.source_runtime,build_scope:W.build_scope,
  complete_literal_edits:changes,complete_forward_equal:true,complete_inverse_equal:true,literal_edit_groups:changes.length,
  checkout:{current_paths:newPaths,old_current_path_count:oldPaths.length,current_path_count:newPaths.length,
   exact_union:"W.files plus complete W input plus workflow itself",retained_paths:W.retained_files.map(p=>p.path),
   retained_commit:W.retained_commit,retained_tree:W.retained_tree},
  complete_inline_preflight:{before:RI.before.PF,after:RI.after.PF,all_bytes_before_equal:true,all_bytes_after_equal:true,indentation_only:10},
  runtime:{files:W.file_count,Python:W.python_count,bytes:W.full_file_bytes,whole_runtime_bodies_read:false},
  preserved,author_reads:ordered,checks,
  boundaries:{source_or_native_executed:false,closed_entry_called:false,tail_converter_called:false,
   workflow_activated:false,refs_written:false,actions_logs_or_artifacts_requested:false,
   runtime_tree_placement_verified:false,actual_duration_measured:false,actual_600_second_fit_measured:false,
   actual_report_fit_measured:false,qualification_transferred:false,
   activation_decision:"Root only; tail READY activation hold retained"},
  inherited_activation_hold:ready.activation_hold
 };
 const finding={schema:"heptatorch.four-component-cold-workflow.author-review.v1",
  status:"PASS_COMPLETE_STATIC_WORKFLOW_BINDING",checks,
  whole_reads:ordered.length,whole_read_bytes:ordered.reduce((n,p)=>n+p.bytes,0),
  whole_read_roster:ordered,before:FIXED.workflow,after:{path:wfPath,...freshIdentity},
  tail_READY:tailReadyPin,tail_review_input:FIXED.review_input,execution:RI.after,
  complete_literal_edit_groups:changes.length,all_complete_forward_inverse_equal:true,complete_inline_PF_equal:true,
  old_checkout_paths:oldPaths.length,current_checkout_paths:newPaths.length,retained_paths:68,
  runtime:derivation.runtime,preserved,author_is_current_SOURCE_and_previous_Q_outer_author:true,
  independent_peer_pending:true,actual_runtime_qualification:false,activation_hold:ready.activation_hold};
 return {workflow:{path:wfPath,raw:yaml,identity:freshIdentity},derivation,finding};
}
