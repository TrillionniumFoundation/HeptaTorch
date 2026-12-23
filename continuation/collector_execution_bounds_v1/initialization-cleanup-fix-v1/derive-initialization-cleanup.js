function deriveCollectorInitializationCleanup(I,B,H){
"use strict";
const checks=[];function need(x,n){checks.push({name:n,passed:!!x});if(!x)throw Error(n);}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","complete before available "+p.path);need(eq(H.identity(raw),id(p)),"complete before identity "+p.path);return raw;}
function apply(raw,edits,label){let after=raw;for(const [n,e] of edits.entries()){need(after.slice(e.offset,e.offset+e.before.length)===e.before,label+" forward literal "+n);after=after.slice(0,e.offset)+e.after+after.slice(e.offset+e.before.length);}let inverse=after;for(let n=edits.length-1;n>=0;n--){const e=edits[n];need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,label+" inverse literal "+n);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}need(inverse===raw,label+" complete inverse");return {before_body:raw,after_body:after,inverse_body:inverse,edits};}
function definitions(raw){const m=[...raw.matchAll(/^(?:def|class)\s+([A-Za-z_]\w*)[\s(:]/gm)];return m.map((x,i)=>({name:x[1],body:raw.slice(x.index,m[i+1]?.index??raw.length)}));}
need(I.schema==="heptatorch.collector.initialization-cleanup.fixed-input.v1","fixed schema");
const before={};for(const [key,p] of Object.entries(I.before))before[key]=read(p);
need(I.wrapper_edits.length===11&&I.control_edits.length===4&&I.workflow_edits.length===11,"fixed eleven/four/eleven literal counts");
const wrapper=apply(before.wrapper,I.wrapper_edits,"wrapper"),controls=apply(before.controls,I.control_edits,"controls"),workflow=apply(before.workflow,I.workflow_edits,"workflow");
const runtimeOld=JSON.parse(before.runtime_input),runtime=JSON.parse(before.runtime_input);
runtime.wrapper=I.after.wrapper;
const runtimeRaw=JSON.stringify(runtime,null,2)+"\n";
const runtimeInverse=JSON.parse(runtimeRaw);runtimeInverse.wrapper=runtimeOld.wrapper;
need(JSON.stringify(runtimeInverse,null,2)+"\n"===before.runtime_input,"runtime input complete inverse");
for(const key of Object.keys(runtimeOld).filter(k=>k!=="wrapper"))need(eq(runtime[key],runtimeOld[key]),"runtime input original field "+key);
need(eq(runtime.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60}),"original complete 3600/30/60 limits");
need(runtime.original_process.blob_sha==="d4341ebeaea9423433f92b1ea19807445a843724","original ProcessTree source pin");
need(runtime.collectors.length===4&&eq(runtime.collectors,runtimeOld.collectors),"four original complete collector and fixture bindings");
const sourceOld=JSON.parse(before.source_input),source=JSON.parse(before.source_input);
const replacement=Object.fromEntries([I.after.wrapper,I.after.runtime_input,I.after.controls].map(p=>[p.path,p]));
source.files=source.files.map(p=>replacement[p.path]||p);source.controlled_process_cases=13;
source.runtime_input=I.after.runtime_input;source.program=I.after.controls;
const sourceRaw=JSON.stringify(source,null,2)+"\n",sourceInverse=JSON.parse(sourceRaw);
for(const key of ["files","controlled_process_cases","runtime_input","program"])sourceInverse[key]=sourceOld[key];
need(JSON.stringify(sourceInverse,null,2)+"\n"===before.source_input,"source input complete inverse");
need(sourceOld.controlled_process_cases===12&&source.files.length===12,"original twelve controls and twelve fixed physical sources");
for(const [n,p] of source.files.entries())need(eq(p,replacement[p.path]||sourceOld.files[n]),"complete source manifest row "+n);
for(const key of Object.keys(sourceOld).filter(k=>!["files","controlled_process_cases","runtime_input","program"].includes(k)))need(eq(source[key],sourceOld[key]),"source original field "+key);
const after={wrapper:wrapper.after_body,runtime_input:runtimeRaw,controls:controls.after_body,source_input:sourceRaw,workflow:workflow.after_body};
for(const [key,raw] of Object.entries(after))need(eq(H.identity(raw),id(I.after[key])),"complete after identity "+key);
const oldDefinitions=definitions(before.wrapper),newDefinitions=definitions(after.wrapper);
const oldMap=Object.fromEntries(oldDefinitions.map(x=>[x.name,x.body])),newMap=Object.fromEntries(newDefinitions.map(x=>[x.name,x.body]));
need(eq(newDefinitions.filter(x=>x.name!=="process_tree_shell").map(x=>x.name),oldDefinitions.map(x=>x.name)),"all original complete definitions retain their order");
const changed=oldDefinitions.filter(x=>x.body!==newMap[x.name]).map(x=>x.name);
need(eq(changed,["track_owned","run_process"]),"only ownership wording and run_process change");
const unchanged=[];
for(const row of oldDefinitions.filter(x=>!changed.includes(x.name))){need(row.body===newMap[row.name],"complete original definition unchanged "+row.name);unchanged.push({name:row.name,identity:H.identity(row.body)});}
const shell=newMap.process_tree_shell,run=newMap.run_process;
need(shell.includes("shell = object.__new__(process.ProcessTree)")&&shell.includes("shell.__dict__.update(root=root_pid, known={}, root_initialized=True,")&&shell.includes("cleanup_errors=[], terminated_groups=set())"),"five original fields prepared in a local shell");
need(shell.indexOf("shell.__dict__.update(")<shell.indexOf("return shell"),"only complete local shell is returned");
need(!shell.includes("process.ProcessTree.__init__")&&!shell.includes("process.proc("),"fallback shell never invokes failed constructor or binds bare root");
need(run.indexOf('receipt["launch_attempted"] = True')<run.indexOf("child = subprocess.Popen("),"launch intention precedes Popen return-assignment window");
need(run.indexOf("tree = process_tree_shell(process, root_pid)")<run.indexOf("process.ProcessTree.__init__(tree, root_pid)")&&run.indexOf("process.ProcessTree.__init__(tree, root_pid)")<run.indexOf("tree_ready = True"),"normal constructor preserved after complete shell and before ready");
const fallback=run.slice(run.indexOf('if receipt["launch_attempted"] and not tree_ready:'),run.indexOf("if tree is not None:"));
need(fallback.includes("root_pid = child.pid if child is not None else 0")&&fallback.includes("tree = process_tree_shell(process, root_pid)")&&fallback.includes("track_owned(tree, process, -1, adopted)"),"both incomplete constructor and unreturned Popen use kernel-owned fallback");
need(!fallback.includes("ProcessTree.__init__"),"fallback does not repeat failed constructor");
need(newMap.direct_children===oldMap.direct_children&&newMap.track_owned.includes('row["session"] != os.getsid(0)')&&newMap.track_owned.includes('old["start_ticks"] == row["start_ticks"]'),"kernel direct-child census and original session/starttime boundaries retained");
need(run.includes('need(not direct_children(process), "no pre-existing children before this owned process")'),"exclusive empty child census before launch");
need(run.includes('receipt["original_subreaper"] = set_subreaper()')&&run.includes("tree.stop()"),"original subreaper plus original ProcessTree stop path");
need(run.includes('and receipt["complete_primary"] is None and not receipt["forced_cleanup"]')&&run.includes('receipt["stream_writer_tree_quiescent"] = False'),"primary or cleanup failures cannot claim clean success");
need(newMap.seal_output===oldMap.seal_output&&newMap.stream_fact===oldMap.stream_fact&&newMap.copy_sources===oldMap.copy_sources,"quiet full stream sealing and actual source-copy bodies untouched");
const names=raw=>[...raw.matchAll(/^        check\("([^"]+)"/gm)].map(m=>m[1]);
const oldNames=names(before.controls),newNames=names(after.controls);
need(oldNames.length===12&&newNames.length===13,"exact old twelve and new thirteen control registrations");
need(eq(newNames.filter(x=>x!=="actual-initialization-and-unreturned-spawn-cleanup"),oldNames),"all original twelve controls retain original order");
need(I.control_edits[0].after.endsWith(I.control_edits[0].before),"only new complete control block inserted before original control");
for(const e of I.control_edits.slice(1))need(e.before.includes("12")||e.before.includes("twelve"),"remaining control edits only population labels");
const c=I.control_edits[0].after;
for(const value of ['self.__dict__.pop("known", None)','original_popen(*values, **keywords)','controlled Popen return-assignment interruption','process.ProcessTree.__init__ = original_init','M.subprocess.Popen = original_popen','no_running(first)','no_running(second)'])need(c.includes(value),"real fault-control source includes "+value);
need(c.includes('not (Path("/proc")/str(first["pid"])).exists()')&&c.includes('not (Path("/proc")/str(pid)).exists()'),"both controlled actual child PIDs must disappear");
need((after.workflow.match(/^      - name:/gm)||[]).length===6,"six original source workflow steps");
const triggerText=after.workflow.slice(after.workflow.indexOf("    paths:\n"),after.workflow.indexOf("\npermissions:"));
need((triggerText.match(/^      - [^\n]+$/gm)||[]).length===14,"fourteen exact workflow trigger paths");
need(!after.workflow.includes("\n    env:\n"),"no invalid job-level runner context");
need((after.workflow.match(/^        env:$/gm)||[]).length===3,"three run steps have valid step env");
const scope="SOURCE_SCOPE: $"+"{{ runner.temp }}/collector-outer-bounds-source";
need(after.workflow.split(scope).length-1===3,"each run step retains the absolute runner temp scope");
need(after.workflow.includes("path: $"+"{{ runner.temp }}/collector-outer-bounds-source"),"upload with.path uses the same absolute runner temp");
need(after.workflow.includes('r["passed"]==13')&&after.workflow.includes('len(r["controls"])==13'),"actual SOURCE13 report population is required");
need(after.workflow.includes(I.after.runtime_input.sha256)&&after.workflow.includes(I.after.source_input.sha256)&&after.workflow.includes(I.after.source_input.blob_sha),"full runtime and source input caller identities");
return {schema:"heptatorch.collector.initialization-cleanup.complete-derivation.v1",status:"PASS_FINITE_SOURCE_REPLAY_PENDING_ACTUAL_SOURCE13",checks,checks_passed:checks.length,outputs:Object.entries(after).map(([key,body])=>({role:key,...I.after[key],body})),complete_forward_inverse:{wrapper,controls,workflow,runtime_input:{before_body:before.runtime_input,after_body:runtimeRaw,inverse_body:before.runtime_input,only_changed_field:"wrapper"},source_input:{before_body:before.source_input,after_body:sourceRaw,inverse_body:before.source_input,changed_fields:["files[0:3]","controlled_process_cases","runtime_input","program"]}},unchanged_complete_wrapper_definitions:unchanged,original_control_names:oldNames,current_control_names:newNames,retained_boundaries:{original_ProcessTree_source:runtime.original_process,limits:runtime.limits,original_collectors_and_fixtures:runtime.collectors,original_child_timeouts_seconds:[600,600,600],original_guard_and_numeric_predicates_unchanged:true},actual_validation:{CPython:false,controlled_processes:false,native:false,Torch:false},publication_gate:"Run the new thirteen actual SOURCE controls before activating the four heavy workflows. The prior twelve-control workflow was rejected before any jobs started because runner context was used in job.env."};
}