(async function reviewUnifiedNativeWorkflow(readWholePinnedBlob, identityUTF8) {
"use strict";
const FIXED={
  "derivation": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-workflow-v1/complete-caller-derivation.json",
    "blob_sha": "d2d96e3f8c96db2cf46594166917e9fdd499b7c7",
    "bytes": 274360,
    "sha256": "5057d58e801caf14994988c17c7581748e29a720811aa37e166cc26d369dccc5"
  },
  "runner": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-workflow-v1/run_native.py",
    "blob_sha": "49b3537facfec1cf411df6f3862b948335fc123d",
    "bytes": 82639,
    "sha256": "447cba8fe74ce2978e260ba231ae085e39fc9e7f0b4445c5553a2cad7e3ce0ac"
  },
  "workflow_input": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-workflow-v1/workflow-input.json",
    "blob_sha": "9d65f9c03dd2bacaf07c2e0af3c6287619218ee5",
    "bytes": 561451,
    "sha256": "3a5cd40684fbe41f4449f44c4c7d8881ace88cc493074e625317c2a235cf05dd"
  },
  "syntax": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-workflow-v1/verify_python.py",
    "blob_sha": "dbebfc95617a54a0ffd4112d0a9821d6af91d1ae",
    "bytes": 14108,
    "sha256": "821c250e41da49e321aabd12ff2ba13cf34d646b283d224a644fb62955e5f708"
  },
  "emitter": {
    "path": "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/native-workflow-v1/emit_outputs.py",
    "blob_sha": "7d7bf462a239cb0442971ca324f345fa905b7b59",
    "bytes": 14682,
    "sha256": "f5ec2d0c2fef5f823485a52ba6ff26eebb893ce2f2b0127e5ce50109153f1743"
  },
  "workflow": {
    "path": ".github/workflows/hia-current-operator-inputs-unified-native.yml",
    "blob_sha": "64007138f708f6b25c8a884996d418a56f779fff",
    "bytes": 64725,
    "sha256": "4c19e4f2acf16cddf3b67ade48ce5e1de9dc1a554de91d31f99e35875f9fb3e7"
  }
};
const checks=[], facts=[], bodies=new Map();
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function stable(v){if(Array.isArray(v))return v.map(stable);if(v&&typeof v==="object"){const out={};for(const k of Object.keys(v).sort())out[k]=stable(v[k]);return out;}return v;}
function same(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b));}
function identity(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function key(p){return p.path+"#"+p.blob_sha;}
function admit(p,raw){need(typeof raw==="string","whole UTF8 "+p.path);need(same(identityUTF8(raw),identity(p)),"whole three identities "+p.path);bodies.set(key(p),raw);facts.push(p);return raw;}
async function whole(p){if(bodies.has(key(p)))return bodies.get(key(p));return admit(p,await readWholePinnedBlob(p));}
async function batch(rows){for(let i=0;i<rows.length;i+=4){const group=rows.slice(i,i+4),result=await Promise.allSettled(group.map(p=>bodies.has(key(p))?Promise.resolve(bodies.get(key(p))):readWholePinnedBlob(p)));for(let j=0;j<group.length;j++){if(result[j].status!=="fulfilled")throw result[j].reason;const p=group[j];if(!bodies.has(key(p)))admit(p,result[j].value);}}}
function section(raw,name){const m=new RegExp("^def "+name+"\\(","m").exec(raw);if(!m)throw Error("missing function "+name);const rest=raw.slice(m.index+m[0].length),end=/\n(?=def |class |if __name__)/.exec(rest);return raw.slice(m.index,end?m.index+m[0].length+end.index+1:raw.length);}
function literal(raw,edit,reverse){const from=reverse?edit.new:edit.old,to=reverse?edit.old:edit.new;need(typeof from==="string"&&from.length>0&&typeof to==="string"&&to.length>0&&from!==to,"distinct complete literal");need(Number.isInteger(edit.count)&&edit.count>0,"exact positive literal count");need(raw.split(from).length-1===edit.count,"literal occurrence count");return raw.split(from).join(to);}
function lexical(raw,label){const stack=[];let q=null,comment=false;for(let i=0;i<raw.length;i++){const c=raw[i];if(comment){if(c==="\n")comment=false;continue;}if(q){if(c==="\\"){i++;continue;}if(raw.slice(i,i+q.length)===q){i+=q.length-1;q=null;}continue;}if(c==="#"){comment=true;continue;}if(c==="'"||c==='"'){q=raw.slice(i,i+3)===c.repeat(3)?c.repeat(3):c;i+=q.length-1;continue;}if("([{".includes(c))stack.push(c);else if(")]}".includes(c)){const wanted={")":"(","]":"[","}":"{"}[c];need(stack.pop()===wanted,label+" matched lexical delimiter "+i);}}need(q===null&&stack.length===0,label+" closed strings and delimiters only; not CPython compile");}
const D=JSON.parse(await whole(FIXED.derivation));
await batch(Object.values(FIXED).filter(p=>p!==FIXED.derivation));
const W=JSON.parse(await whole(FIXED.workflow_input)),runner=await whole(FIXED.runner),syntax=await whole(FIXED.syntax),emitter=await whole(FIXED.emitter),workflow=await whole(FIXED.workflow);
need(same(D.execution,{runner:FIXED.runner,input:FIXED.workflow_input,syntax:FIXED.syntax,emitter:FIXED.emitter,workflow:FIXED.workflow}),"all five complete execution identities");
await batch(Object.values(D.originals));
const C=D.new_parent_constructor;
let reconstructed=C.header+C.helpers.map(x=>x.after_body).join(C.helper_separator)+C.after_helpers_separator+C.new_contract_functions+C.before_main_separator+C.new_main;
need(reconstructed===runner,"whole parent constructor equals final original UTF8 bytes");
need(same(C.exact_whole_new_parent,FIXED.runner),"constructor final identity");
need(C.helpers.length===19&&C.unchanged_existing_helper_count===14&&C.exact_derived_helper_count===5,"19 helper population");
let unchanged=0,derived=0;
for(const row of C.helpers){const old=await whole(row.before_program),body=section(old,row.before_function);need(body===row.before_body,"original whole helper "+row.before_function);let f=body;for(const edit of row.edits)f=literal(f,edit,false);need(f===row.after_body,"complete helper forward "+row.after_function);let b=f;for(const edit of [...row.edits].reverse())b=literal(b,edit,true);need(b===body,"complete helper inverse "+row.after_function);need(section(runner,row.after_function)===row.after_body+(row===C.helpers[C.helpers.length-1]?C.after_helpers_separator+/^[\r\n]*/.exec(C.new_contract_functions)[0]:C.helper_separator),"new whole helper exact plus declared separator "+row.after_function);if(row.edits.length)derived++;else unchanged++;}
need(unchanged===14&&derived===5,"exact unchanged/derived helpers");
const oldSyntax=await whole(D.python_preflight.before);let p=oldSyntax;
for(const edit of D.python_preflight.edits)p=literal(p,edit,false);
need(p===syntax&&D.python_preflight.edits.length===4,"whole preflight four edits forward");
for(const edit of [...D.python_preflight.edits].reverse())p=literal(p,edit,true);
need(p===oldSyntax,"whole preflight exact inverse");
const oldEmitter=await whole(D.emitter.before);
for(const row of D.emitter.whole_retained_functions){need(section(oldEmitter,row.name)===row.before&&row.after===row.before+(row.name==="priority_source_controls"?"\n\n":"\n")&&section(emitter,row.name)===row.after,"complete emitter helper unchanged "+row.name);need(same(identityUTF8(row.after),row.identity),"emitter helper three identities "+row.name);}
need(emitter.endsWith(D.emitter.complete_new_main),"whole emitter new main retained in derivation");
for(const [name,raw]of [["runner",runner],["preflight",syntax],["emitter",emitter]])lexical(raw,name);
const closure=JSON.parse(await whole(W.fixed.complete_runtime_closure));
need(closure.file_count===529&&closure.python_count===268&&closure.bytes===44242450,"whole admission closure original529/268/44242450");
const registry=new Map(W.files.map(p=>[p.path,p]));
need(registry.size===W.files.length&&W.file_count===533,"current533 unique paths");
need(W.files.filter(p=>p.path.endsWith(".py")).length===271&&W.python_count===271,"current271 Python files");
need(W.files.reduce((s,p)=>s+p.bytes,0)===44500791&&W.full_file_bytes===44500791,"current44500791 complete bytes");
const expected=new Map(closure.files.map(p=>[p.path,p]));
for(const pin of D.complete_runtime.new_exact_runtime_files){need(!expected.has(pin.path),"new path outside original529 "+pin.path);expected.set(pin.path,pin);}
need(expected.size===533,"exact original529 plus four runtime files");
for(const p of W.files)need(same(expected.get(p.path),p),"exact declared full runtime "+p.path);
await batch(W.files);
const CW=JSON.parse(await whole(W.fixed.cold_workflow_input)),NW=JSON.parse(await whole(W.fixed.inputs_workflow_input)),DW=JSON.parse(await whole(W.fixed.dtype_workflow_input));
for(const [label,old]of [["cold",CW],["inputs",NW],["dtype",DW]])for(const p of old.files)need(same(registry.get(p.path),p),"all original "+label+" runtime retained "+p.path);
for(const k of ["retained_commit","retained_tree","retained_files","recovery_input","recovery_programs","recovery_program_files","public_context_fields"])need(same(CW[k],W[k]),"original cold complete "+k);
need(same(CW.execution,W.original_cold_execution)&&same(CW.programs,W.original_cold_programs),"original cold execution and all programs");
need(same(CW.deadlines_seconds,W.original_cold_deadlines)&&same(CW.stage_deadlines_seconds,W.original_cold_stage_deadlines),"original cold external2040/internal600 limits");
need(same(W.reference_families,NW.reference_families),"None/inputs entire reference contracts");
need(same(W.private_cache,DW.private_cache),"entire shared private cache contract");
need(same(W.dtype_reference,DW.reference),"entire fixed dtype reference extension");
for(const p of Object.values(W.fixed))need(same(registry.get(p.path),p),"all explicit fixed identities "+p.path);
for(const p of Object.values(W.programs))need(same(registry.get(p.path),p),"all program identities "+p.path);
const CI=JSON.parse(await whole(W.fixed.core_input)),NI=JSON.parse(await whole(W.fixed.inputs_input)),DI=JSON.parse(await whole(W.fixed.dtype_input));
need(same(W.fixed_runtime,CI.final_runtime)&&same(W.runtime_counts,CI.runtime_counts),"exact acb9 runtime and full counters");
need(W.fixed_runtime.blob_sha==="acb9c81374c381fb501c94d8c0e1ac1af58df435"&&W.runtime_counts.functions===4230&&W.runtime_counts.blocks===43415&&W.runtime_counts.instructions===199420,"fixed acb9/4230/43415/199420");
need(W.external_source_call_sites===22398&&W.module_count===53&&W.source_outputs===506,"complete22398/53/506");
need(same(W.population.inputs,{inputs_attempts_each:48,inputs_cases_each:35,inputs_steps_each:57,original_None_attempts_each:46,original_None_cases_each:28,original_None_refusals_each:2}),"entire original None/inputs numeric population");
need(same(W.population.dtype,{cases:168,identity_calls:42,cross_dtype_calls:126,portable_numeric_domain_calls:166,unqualified_float_to_i64_calls:2,declared_calls:925,actual_frames:926,owner_observations:1851})&&W.population.independent_cold_images===2,"entire original dtype168/42/166 and two unqualified conversions");
need(W.original_numeric_qualification_transferred===false&&W.known_GC_release_blocker_pending===true&&W.full_PyTorch_qualification===false,"no transfer and known GC failure remains");
need(W.budgets.console_bytes===2097152&&W.budgets.one_shared_console_bytes===2097152&&W.budgets.compiler_or_linker_seconds===120&&W.budgets.cold_builder_seconds===330,"original console/tool/builder limits");
need(W.budgets.complete_source_report_bytes===67108864&&W.budgets.complete_cold_output_bytes===1073741824&&W.budgets.original_all14_limits_from_contract===true,"whole64MiB/1GiB and14 original caps");
const budget=D.deadline_accounting;
need(same(W.phase_limits,{source_each:600,private_prepare:2040,reference_parent_each:2040,original_private_child_each:600,native_each:600,source_child_count:5,reference_parent_count:3,reference_parallelism:3,native_child_count:4}),"exact5SOURCE+prepare+3parallelreference+4native limits");
need(budget.complete_original_cold_nominal_seconds===4*2040&&budget.new_native_nominal_critical_path_seconds===5*600+2040+2040+4*600,"complete maximum nominal phases");
need(budget.whole_job_nominal_critical_path_seconds===17640&&budget.whole_job_limit_seconds===21600,"294 nominal minutes within360 envelope");
need(budget.original_cold_step_limit_seconds===9000&&budget.new_native_step_limit_seconds===10800&&budget.global_other_steps_already_allocated_seconds===1800,"cold150/native180/other30 allocated separately");
need(budget.original_outer_supervisor_max_explicit_wait_calls_seconds===31&&budget.conservative_explicit_wait_call_sum_seconds===17*31,"explicit retained supervisor wait accounting");
need(budget.original_cold_nonphase_reserve_seconds===840&&budget.new_native_nonphase_reserve_seconds===1320&&budget.cold_remaining_IO_reserve_seconds===716&&budget.native_remaining_IO_reserve_seconds===917,"explicit waits deducted from each execution reserve");
need(budget.global_other_step_allocation_not_reused_as_execution_cleanup===true&&budget.these_are_limits_and_not_measured_elapsed_results===true,"no double allocation or unobserved timing claim");
const groups=W.console.legacy_role_groups,roles=W.console.roles;
need(groups.length===3&&same(groups.map(g=>g.complete_original_role_count),[60,357,435]),"all three original console groups");
const mapped=[];
for(const group of groups){const old=JSON.parse(await whole(group.original_workflow));need(same(group.complete_role_mapping.map(r=>[r.original_role,r.original_relative_path]),old.console.roles),"complete original role rows "+group.group);for(const r of group.complete_role_mapping){need(r.role===group.group+"--"+r.original_role&&r.path===group.selected_scope_prefix+"/"+r.original_relative_path,"exact role mapping "+r.role);mapped.push([r.role,r.path]);}}
need(same(roles.slice(0,852),mapped)&&roles.length===911&&roles.slice(852).length===59,"852 original plus59 current roles");
need(new Set(roles.map(x=>x[0])).size===911,"all911 role names unique");
const pathroles=new Map();for(const [role,path]of roles){need(typeof role==="string"&&typeof path==="string"&&!path.split("/").includes("..")&&!path.startsWith("/"),"safe relative output role "+role);if(!pathroles.has(path))pathroles.set(path,[]);pathroles.get(path).push(role);}
const aliases=[...pathroles].filter(x=>x[1].length>1).map(([path,rows])=>({path,roles:rows}));
need(same(aliases,W.console.explicit_shared_path_aliases)&&aliases.length===5,"five explicit whole-path aliases no silent deduplication");
for(const role of W.console.complete_payload_priority_roles)need(roles.some(r=>r[0]===role),"complete failure priority exists "+role);
need(W.console.one_shared_budget_bytes===2097152&&D.emitter.one_shared_original_budget===2097152,"one original2MiB budget");
need(D.emitter.no_missing_or_INDEX_ONLY_as_complete_payload===true&&W.console.missing_unexecuted_historical_roles_never_imply_success===true,"MISSING and INDEX_ONLY remain unqualified");
const oldWorkflow=await whole(D.workflow.before);
const blocks=D.workflow.complete_blocks;
for(const name of ["current","retained","scopes","compile","cold","native","emitter","artifact"])need(workflow.split(blocks[name]).length===2,"one entire workflow step "+name);
need(oldWorkflow.includes(blocks.cold)&&blocks.cold===D.workflow.whole_original_cold_execution_block,"original cold execution YAML entire step unchanged");
need(blocks.compile.includes(D.workflow.whole_original_compile_script)&&oldWorkflow.includes(D.workflow.whole_original_compile_script),"original whole compile script preserved suffix");
need(blocks.compile.indexOf(FIXED.syntax.path)<blocks.compile.indexOf(D.workflow.whole_original_compile_script),"new complete syntax preflight before original preflight");
function checkoutPaths(block){const m=/sparse-checkout: \|\n([\s\S]*)/.exec(block);need(!!m,"complete sparse checkout block");return m[1].trimEnd().split("\n").map(x=>x.trim()).filter(Boolean).map(p=>{need(p.startsWith("/")&&!p.startsWith("//"),"exact anchored checkout path "+p);return p.slice(1);});}
const currentPaths=checkoutPaths(blocks.current),retainedPaths=checkoutPaths(blocks.retained);
need(same(currentPaths,D.workflow.current_checkout_paths)&&currentPaths.length===535&&new Set(currentPaths).size===535,"current535 complete checkout paths");
need(same([...retainedPaths].sort(),[...D.workflow.retained_checkout_paths].sort())&&retainedPaths.length===68&&new Set(retainedPaths).size===68,"retained68 complete checkout paths");
const expectedCurrent=[...W.files.map(p=>p.path),FIXED.workflow_input.path,FIXED.workflow.path].sort();
need(same([...currentPaths].sort(),expectedCurrent),"all533 files plus current input and workflow checkout");
need(same([...retainedPaths].sort(),W.retained_files.map(p=>p.path).sort()),"all68 original retained checkout");
const minutes=["current","retained","scopes","compile","cold","native","emitter","artifact"].map(k=>Number(/timeout-minutes: (\d+)/.exec(blocks[k])[1]));
need(same(minutes,[5,5,1,5,150,180,5,9])&&minutes.reduce((a,b)=>a+b,0)===360,"all explicit step ceilings total360");
need(/\n    timeout-minutes: 360\n/.test(workflow)&&workflow.includes("\n  operator-inputs-union-cold:\n")&&workflow.includes("runs-on: ubuntu-24.04"),"fixed actual x86 job and complete job ceiling");
need(workflow.split(FIXED.workflow_input.sha256).length-1===3,"exact new input sha three executable commands");
need(workflow.split(W.fixed.cold_workflow_input.sha256).length-1===2,"old cold input sha two unchanged commands");
need(blocks.emitter.split(FIXED.emitter.path).length-1===1&&!blocks.cold.includes(CW.programs.emit.path)&&!blocks.native.includes(CW.programs.emit.path),"one bounded emitter invocation");
need(blocks.artifact.includes("always()")&&blocks.artifact.includes("include-hidden-files: true")&&blocks.artifact.includes("compression-level: 0"),"always complete hidden-file artifact");
need(blocks.artifact.includes("${{ env.CURRENT_OPERATOR_INPUTS_UNION_COLD_SCOPE }}")&&blocks.artifact.includes("${{ env.CURRENT_OPERATOR_INPUTS_UNION_NATIVE_SCOPE }}")&&blocks.scopes.includes("heptatorch-operator-inputs-union-cold-")&&blocks.scopes.includes("heptatorch-operator-inputs-union-native-"),"both complete evidence scopes retained");
const helperNames=C.helpers.filter(r=>r.edits.length).map(r=>r.after_function);
need(same(helperNames,["read_python","current_native","current_failed_native","read_public_worker","read_dtype_reference"]),"only five declared helper successors");
for(const name of ["current_native","current_failed_native","read_public_worker"])need(section(runner,name).includes('producer_context="parent"'),"explicit parent worker reader "+name);
const protocol=section(runner,"native_protocols");
need(protocol.includes('native_program=FIXED["inputs_worker"], native_input=FIXED["inputs_input"]')&&protocol.includes('dict(public["native"], program=FIXED["dtype_worker"], input=FIXED["dtype_input"])'),"only fixed worker/input protocol adaptation");
need(!protocol.includes("core_program=")&&!protocol.includes("core_input="),"original selected-input producer core arguments preserved");
const main=C.new_main;
for(const text of ['ThreadPoolExecutor(max_workers=3','concurrent.futures.as_completed(futures)','with concurrent.futures.ThreadPoolExecutor','for role in ("none","inputs","dtype")','report["reference_completion_order"]','admission-after-','M.read_admission','R.stopped','"native-inputs-a","native-inputs-b","native-dtype-candidate-a","native-dtype-candidate-b"'])need(main.includes(text),"whole parent concrete stage mechanism "+text);
need(main.includes('all(row["complete_child_stop_proven"] for row in report["parent_admission_reads"])'),"all started child stops prove admission barrier");
need(main.includes('report["primary_failure"] is None and not report["retention_failures"]'),"final success requires no primary or retention failure");
need(main.includes('if report["primary_failure"] is not None or report["retention_failures"] or report["status"] != PASS:'), "finally unconditional failure qualification revocation");
need(main.includes('report["native_numeric_qualification"] = False')&&main.includes('report["finite166_dtype_numeric_qualification"] = False'),"both finite native qualifications false on failure");
need(section(runner,"run_phase")===section(await whole(W.fixed.inputs_parent),"run_phase")+C.helper_separator,"original entire execution/stop supervisor helper unchanged plus explicit separator");
need(W.scope.parent_reads_explicit_producer_context==="parent"&&W.scope.native_children_BASE3_unchanged===true&&W.scope.every_new_child_followed_by_full_parent_admission===true,"explicit parent versus BASE3 contract");
need(Object.values(D.qualification).every(v=>v===false),"no hosted review grants runtime qualification");
return stable({schema:"heptatorch.current-operator-inputs-union.unified-native-caller.complete-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_INTERFACE_REVIEW_ONLY",
checks:checks.length,checks_complete:checks,whole_inputs:facts.length,whole_bytes:facts.reduce((s,p)=>s+p.bytes,0),complete_whole_inputs:facts,
execution:FIXED,complete_runtime:D.complete_runtime,complete_deadline_accounting:budget,population:W.population,
complete_original_helper_count:19,unchanged_helper_count:14,derived_helper_count:5,
current_runtime_files:533,current_python_files:271,current_runtime_bytes:44500791,current_checkout:535,retained_checkout:68,
console_role_count:911,complete_original_roles:852,new_role_count:59,explicit_alias_count:5,one_shared_console_bytes:2097152,
all_original_guarded_workers_remain_fixed:true,known_GC_release_blocker_pending:true,
deterministic_read_registration:"Complete file reads may run four at a time; facts and checks are registered in the declared input order.",
actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,actual_new_workflow_executed:false,native_numeric_qualification:false,full_PyTorch_qualification:false});
})
