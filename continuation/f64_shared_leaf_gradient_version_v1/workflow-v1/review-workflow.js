(async function reviewF64Workflow(readWholePinnedBlob, identityUTF8) {
"use strict";
const DERIVATION={"path":"continuation/f64_shared_leaf_gradient_version_v1/workflow-v1/complete-workflow-derivation.json","blob_sha":"3250c053cd60667f8850d34fdd738ba82da0a283","bytes":403026,"sha256":"b5e618acc8c7704c272347bcb04bc0decaebfd854b83c8b07d350265d7484929"};
const checks=[],facts=new Map(),bodies=new Map();
const canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);
const same=(a,b)=>canon(a)===canon(b);
const pinOnly=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
function count(raw,s){return raw.split(s).length-1;}
async function whole(p){const k=p.path+"@"+p.blob_sha;if(bodies.has(k))return bodies.get(k);const r=await readWholePinnedBlob(p);need(typeof r==="string"&&same(await identityUTF8(r),pinOnly(p)),"whole "+k);facts.set(k,{path:p.path,...pinOnly(p)});bodies.set(k,r);return r;}
function defs(raw){const starts=[...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)];const out={};for(let i=0;i<starts.length;i++){if(starts[i][1])out[starts[i][1]]=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length).trimEnd()+"\n";}return out;}
const D=JSON.parse(await whole(DERIVATION)),M=JSON.parse(await whole(D.minimal_ready));
need(D.schema==="heptatorch.f64-private-leaf.actual-workflow.complete-derivation.v1","complete derivation schema");
async function route(role,r,n){
 const b=await whole(r.before),a=await whole(r.after);let v=b;
 need(r.edits.length===n,role+" complete literal population");
 for(let i=0;i<n;i++){const e=r.edits[i];need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&e.before!==e.after&&Number.isInteger(e.count)&&e.count>0,role+" exact typed literal "+i);need(count(v,e.before)===e.count,role+" forward count "+i);v=v.split(e.before).join(e.after);}
 need(v===a,role+" whole forward");
 for(let i=n-1;i>=0;i--){const e=r.edits[i];need(count(v,e.after)===e.count,role+" inverse count "+i);v=v.split(e.after).join(e.before);}
 need(v===b,role+" whole inverse");
 if(r.protected_definitions){const bd=defs(b),ad=defs(a);for(const p of r.protected_definitions)need(bd[p.name]===ad[p.name]&&same(await identityUTF8(ad[p.name]),p.identity),role+" protected "+p.name);
 need(same(Object.keys(bd).filter(k=>bd[k]!==ad[k]).sort(),r.changed_definitions.slice().sort())&&same(Object.keys(ad).filter(k=>!(k in bd)).sort(),r.added_definitions.slice().sort()),role+" exact definition scope");}
 return {before:b,after:a};
}
const R=await route("runner",D.program_routes.runner,23),F=await route("preflight",D.program_routes.preflight,8),Y=await route("workflow",D.workflow_route,8);
const W=JSON.parse(await whole(D.workflow_input.after)),oldW=JSON.parse(await whole(D.workflow_input.before));
need(same(oldW,D.workflow_input.complete_before_value)&&same(W,D.workflow_input.complete_after_value),"complete workflow JSON before and after");
need(W.schema==="heptatorch.f64-shared-leaf-gradient-version.workflow-input.v1"&&W.profile==="operator-inputs-gc-f64-leaf-version-v1"&&W.job==="f64-leaf-version","explicit fixed profile and job");
need(same(M.runtime_closure.files,D.runtime_union.minimal_runtime),"all111 minimal runtime files");
need(same(D.runtime_union.programs,W.programs)&&same(D.runtime_union.inputs,W.inputs)&&same(D.runtime_union.files,W.files),"complete roles and declared union");
const union=new Map();
for(const p of [...M.runtime_closure.files,...Object.values(W.programs),...Object.values(W.inputs)]){need(!union.has(p.path)||same(union.get(p.path),p),"one exact runtime path "+p.path);union.set(p.path,p);}
const ordered=[...union.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(same(ordered,W.files)&&W.file_count===117&&W.files.length===117,"exact117 runtime union");
need(W.python_count===60&&W.files.filter(p=>p.path.endsWith(".py")).length===60&&W.full_file_bytes===22994264&&W.files.reduce((s,p)=>s+p.bytes,0)===22994264,"60Python complete22994264bytes");
for(const p of W.files)await whole(p);
const wb={},wi={};for(const[k,p]of Object.entries(W.programs))wb[k]=await whole(p);for(const[k,p]of Object.entries(W.inputs))wi[k]=JSON.parse(await whole(p));
need(same(W.programs.workflow,D.program_routes.runner.after)&&same(W.programs.preflight,D.program_routes.preflight.after)&&same(W.programs.runtime_controls,D.new_runtime_source_helper),"three sealed current programs");
for(const[k,v]of [["client_source","client_source_main"],["reference","reference"],["build","profile"],["native","native"],["prepare_reference","prepare"]])need(same(W.programs[k],D.original_functions[v]),"fixed original execution "+k);
need(same(W.inputs.reference,D.original_functions.reference_input),"complete original reference input");

need(same(W.source_runtime,wi.build.after_runtime)&&same(W.source_counts,wi.build.after_counts)&&same(W.source_counts,{functions:4230,blocks:43453,instructions:199759}),"exact new2c aggregate and all HIA counts");
need(wi.build.external_calls===22463&&Object.keys(wi.build.unchanged_objects).length===44&&wi.build.known_unresolved_semantics.only_two_unreachable_blocks_removed_no_reachable_body_or_ABI_change===false,"22463calls44old objects and explicit reachable source change");
need(same(W.original_population,{cases:28,backward_attempts_each:46,original_None_refusals_each:2,cold_images:2}),"two original28/46 and before2");
need(wi.reference.case_count===28&&wi.reference.backward_attempts===46&&wi.reference.successes===34&&wi.reference.released_graph_errors===8&&wi.reference.saved_version_errors===4&&wi.reference.reference_children===1&&wi.reference.child_deadline_seconds===600,"unchanged reference population and private600");
for(const k of ["source_semantics_commit","actual_oracle_build_commit","oracle_version"])need(W.original_reference_identity[k]===wi.reference[k],"reference identity "+k);
need(W.original_reference_identity.source_and_actual_build_equality_claimed===false&&same(union.get(W.original_reference_identity.wheel_anchor.path),W.original_reference_identity.wheel_anchor),"source/build distinction and whole2227036byte wheel anchor");
need(wi.build.files.every(p=>same(union.get(p.path),p)),"complete profile69 dependency closure");
need(wi.client.files.every(p=>same(union.get(p.path),p)),"complete original22 client SOURCE dependency closure");
const rd=defs(R.after),fd=defs(F.after),sd=defs(wb.runtime_controls);
function has(body,items,label){need(items.every(s=>body.includes(s)),label);}
for(const[k,b]of Object.entries({runner:R.after,preflight:F.after,controls:wb.runtime_controls})){const keys=[...b.matchAll(/\bW\[(["'])([^"']+)\1\]/g)].map(m=>m[2]);need(keys.length>0&&keys.every(x=>Object.prototype.hasOwnProperty.call(W,x)),k+" all literal W fields exist");}
has(rd.setup,['W["historical_numeric_qualification_transferred"] is False','Path(context["RUNNER_TEMP"])','scope / "current-job.json"','repository / ".git/HEAD"'],"real context HEAD temporary scope and strict false transfer field");
need(W.historical_numeric_qualification_transferred===false,"qualification transfer false");
has(fd.main,['compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)','compiled == sum(pin["path"].endswith(".py") for pin in rows)','report["failures"] == []'],"all60 complete Python files compiled before project entry");
has(rd.phase_command,['entry("native") + fixed("native", "run")','entry("reference") + fixed("reference", "run")','["--mode", label, "--profile", PROFILE]','"--retained-root"','"--client-admission"'],"existing profile reference native CLI contracts");
has(rd.native_arguments,['["observed_images"]["cold-" + label]','original_client_source=','profile_report='],"actual selected cold image and original108/profile admission");
has(rd.run_phase,['outer.execute(argv, directory, seconds, cwd=str(repository)','outer.supervise_parent(argv, directory, seconds, cwd=str(repository))','S.execute(argv, directory, seconds, cwd=repository, mirror_stderr=False)'],"original public-context references and BASE3 other processes");
has(rd.run_phase,['"timed_out" not in value and "execution_error" not in value','{0, 1} if native else {0}','value["stderr_bytes"] == 0','A.same(value, frozen)'],"complete original stop receipt and narrow failed-native terminal");
has(rd.run_workflow,['stdout = None if label == "reference-prepare" else A.decode(stdout_raw)'],"original mixed preparation stdout not parsed as JSON");
has(rd.check_phase,['R.preparation_binding(prepared)','original_observations=108','rejected_mutants=5','value["terminal_contract"]["control_count"] == 16','value["terminal_contract"]["rejected_mutations"] == 14'],"whole original108 SOURCE and16 terminal controls plus original prepare API");
has(sd.run_source,['modules["cache"].run_source','modules["native"].owner_cleanup_source_controls'],"original runtime control providers");
has(sd.read_source,['cache["value"]["control_count"] == 24','owner["control_count"] == 10','value["actual_HIA"] is False'],"existing24cache and10diagnostic SOURCE only");
has(rd.check_phase,['modules["native"].read_native(U, U.Custody(), I, repository,','result["status"] == "PASS_COMPLETE_STOPPED_PUBLIC_BACKWARD28_46"'],"original ten-argument native reader and exact status");
has(rd.read_reference,['modules["reference"].read_complete_reference('],"original complete stopped reference reader");
has(rd.repeat_after_native,['A.same(profile, previous["read"]["profile"])','A.same(reference, previous["actual-reference"]["readback"])'],"whole repaired profile and reference reread after each native");
has(rd.run_workflow,['row["post_child_complete_profile_and_reference"] = repeat_after_native(','evidence = read_failed_native_files(A, custody, scope, label, modules)','report["native_failures"].append','successful_child=True'],"safe failed native retained and post-child full read before second image");
has(rd.read_failed_native_files,['modules["native"].PASS if successful_child else "FAIL_ACTUAL_PUBLIC_BACKWARD"','value["native_numeric_qualification"] is successful_child','modules["native"].output_files'],"original success/failure child claims retained distinctly with full files");
has(rd.run_workflow,['A.put_report(evidence_path, evidence)','saved == A.encode(evidence)','A.same(terminal, row["terminal"])','limit=64 << 20'],"separate complete64MiB evidence and entire final stopped replay");
has(rd.run_workflow,['len(left) == len(right) == 28','[row["case_result"] for row in left]','if report["native_failures"]:','native_numeric_qualification=False'],"all28 crossimage results and every failure blocks qualification");
has(rd.failure_originals,['"after/comparison-at-failure.json"','"after/comparison-27.json"','"complete_original_text"'],"original failure streams and new complete comparisons retained");
need(D.actual_case27_old_value_unknown===true&&D.expected_and_actual_persisted_before_unchanged_comparison===true,"unknown old actual27 never reconstructed and unchanged comparison retained");

const labels=["client-source","reference-source","runtime-controls","build","read","reference-prepare","actual-reference","native-a","native-b"],caps=[600,600,600,4200,600,2040,2040,600,600];
need(same(Object.keys(W.phase_seconds),labels)&&same(Object.values(W.phase_seconds),caps)&&same(D.exact_runtime_stages.map(r=>r.label),labels)&&same(D.exact_runtime_stages.map(r=>r.seconds),caps),"nine exact independent stage deadlines");
need(caps.reduce((a,b)=>a+b,0)===11880&&same(D.budget,W.budget_accounting)&&W.workflow_seconds===13080&&W.workflow_seconds===11880+1200&&W.workflow_step_minutes===220&&W.job_minutes===270,"phase sum11880 plus1200 IO and cleanup margin");
need(D.budget.sum_step_minutes===256&&Object.values(D.budget.step_minutes).reduce((a,b)=>a+b,0)===256&&D.budget.remaining_job_minutes===14&&270-256===14&&D.budget.workflow_step_margin_after_timeout_and_grace_seconds===90&&220*60-13080-30===90,"job256of270 and shell30grace plus90step margin distinct");
need(same(D.budget.original_build_internal_limits,wi.build.budgets)&&same(D.budget.original_fourteen_builder_limits,wi.build.limits)&&D.budget.reference_private_child_seconds===600&&D.budget.original_native_each_seconds===600&&D.budget.measured_duration_guarantee===false,"original fourteen limits and all internal deadlines unchanged");
const current=[...W.files.map(p=>p.path),D.workflow_input.after.path,D.workflow_route.after.path].sort();
need(new Set(current).size===119&&same(current,D.complete_checkout.current),"all119 exact current checkout paths");
need(same(D.complete_checkout.retained,W.retained_files.map(p=>p.path))&&W.retained_files.length===68&&same(W.retained_files,wi.build.retained_files)&&W.retained_commit===wi.build.retained_commit&&W.retained_tree===wi.build.retained_tree,"all68 original retained paths commit and tree");
const sparse=[...Y.after.matchAll(/          sparse-checkout: \|\n((?:            [^\n]+\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(x=>x.slice(12)));
need(sparse.length===2&&same(sparse[0],current)&&same(sparse[1],D.complete_checkout.retained),"actual workflow current119 and retained68 complete checkouts");
const start=Y.after.indexOf('          """Compile every complete fixed Python input'),end=Y.after.indexOf('          PROFILE_PREFLIGHT',start);
const embedded=Y.after.slice(start,end).split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n");
need(start>=0&&end>start&&embedded.trimEnd()+"\n"===F.after,"entire preflight embedded before project load");
need(count(Y.after,D.workflow_input.after.sha256)===3,"three exact workflow input SHA arguments");
has(Y.after,['timeout --signal=TERM --kill-after=30s 13080s /usr/bin/python3.12 -I -S -B','timeout-minutes: 270','timeout-minutes: 220','runs-on: ubuntu-24.04','always() && steps.current.outcome','include-hidden-files: true','compression-level: 0','contents: read'],"actual architecture isolated flags exact deadlines and always full artifacts");
need(!Y.after.includes("skip ci"),"ordinary push-triggered workflow no skip");
need(W.console_bytes===2097152&&W.emission_role_count===278&&W.emission_roles.length===278&&new Set(W.emission_roles.map(r=>r.role)).size===278&&same(D.emission.roles,W.emission_roles)&&D.emission.limit===2097152,"278complete roles one original2MiB budget");
need(W.emission_roles.every(r=>!r.path.startsWith("/")&&!r.path.split("/").includes(".."))&&W.priority_roles.every(r=>W.emission_roles.some(x=>x.role===r)),"bounded local output paths and every priority exists");
for(const image of ["a","b"])for(let n=0;n<28;n++)need(W.emission_roles.some(r=>r.role==="native-"+image+"-after-comparison-"+String(n).padStart(2,"0")&&r.path==="native-"+image+"/after/comparison-"+String(n).padStart(2,"0")+".json"),"complete comparison role "+image+"/"+n);
has(rd.emit_priority,['used=sum(len(row["index"]) for row in entries)','priority_rank.get(row["role"], len(priorities))','assert actual<=E.LIMIT'],"every index reserved before explicit failure priority selection");
has(rd.emit_workflow,['E.LIMIT == 2 << 20'],"unchanged original2MiB emission cap");
need(Object.values(W.qualification).every(x=>x===false)&&Object.values(D.qualification).every(x=>x===false)&&D.workloads.new_protocol_or_memory_tests===0,"all runtime qualification pending and no new protocol or memory tests");
const wholeFacts=[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:1);
return {schema:"heptatorch.f64-private-leaf.workflow.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_WORKFLOW_SOURCE_INTERFACE_ONLY",complete_derivation:DERIVATION,complete_workflow_input:D.workflow_input.after,complete_workflow:D.workflow_route.after,complete_runtime_census:{files:117,python:60,bytes:22994264,current_checkout:119,retained_checkout:68,emission_roles:278},complete_workload:D.workloads,complete_budget:D.budget,checks:checks.length,complete_checks:checks,whole_files:wholeFacts.length,whole_bytes:wholeFacts.reduce((s,p)=>s+p.bytes,0),complete_whole_files:wholeFacts,actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
})
