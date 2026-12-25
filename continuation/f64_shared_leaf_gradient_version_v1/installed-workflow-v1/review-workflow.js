(async function reviewInstalledF64(readWholePinnedBlob,identityUTF8){
"use strict";
const DP={"path":"continuation/f64_shared_leaf_gradient_version_v1/installed-workflow-v1/complete-derivation.json","blob_sha":"67c3716808939c780943517ff21fa9525160693b","bytes":500599,"sha256":"103387532768acbaeb6a91d47fd3c92f98a2204a4eaadf16d2472c69b502bf4d"};
const checks=[],facts=new Map(),bodies=new Map();
const canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);
const same=(a,b)=>canon(a)===canon(b),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function need(v,s){if(!v)throw Error(s);checks.push(s);}
function count(r,s){return r.split(s).length-1;}
async function whole(p){const k=p.path+"@"+p.blob_sha;if(bodies.has(k))return bodies.get(k);const r=await readWholePinnedBlob(p);need(typeof r==="string"&&same(await identityUTF8(r),id(p)),"whole "+k);bodies.set(k,r);facts.set(k,{path:p.path,...id(p)});return r;}
function defs(raw){const starts=[...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)];const out={};for(let i=0;i<starts.length;i++){if(starts[i][1])out[starts[i][1]]=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length).trimEnd()+"\n";}return out;}
const D=JSON.parse(await whole(DP)),N=JSON.parse(await whole(D.original_nine_ready));
need(D.schema==="heptatorch.f64-leaf.installed-workflow.complete-derivation.v1","fixed combined full derivation");
const priorProgram=await whole(N.complete_hosted_review.program);
const prior=await Function("return "+priorProgram)()(whole,identityUTF8);
const priorSaved=await whole(N.complete_hosted_review.finding);
need(JSON.stringify(prior,null,2)+"\n"===priorSaved&&prior.checks===511,"entire original nine-stage511 review reruns byte-identically");
const Wraw=await whole(D.input.after),W=JSON.parse(Wraw),old=JSON.parse(await whole(D.input.before));
need(same(old,D.input.complete_before_value)&&same(W,D.input.complete_after_value),"entire old and new workflow input values");
need(same(D.input.before,D.original_nine_runtime_input)&&same(old.files,D.exact_runtime_union.original117),"same fixed original117 runtime");
const FR=JSON.parse(await whole(D.factory_ready)),FI=JSON.parse(await whole(D.factory_runtime)),FC=JSON.parse(await whole(D.factory_stage_contract));
need(same(FR.runtime_manifest,D.factory_runtime)&&same(FI.files,D.exact_runtime_union.factory77),"same fixed factory77 runtime");
need(same(FI.producer.program,W.programs.build)&&same(FI.producer.input,W.inputs.build)&&same(old.programs.build,W.programs.build)&&same(old.inputs.build,W.inputs.build),"one unchanged c84a/7f9a profile shared by all routes");
const union=new Map();for(const p of [...old.files,...FI.files,...Object.values(W.programs),...Object.values(W.inputs)]){
 need(!union.has(p.path)||same(union.get(p.path),p),"one exact path "+p.path);union.set(p.path,p);}
const ordered=[...union.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(same(ordered,W.files)&&same(W.files,D.exact_runtime_union.files)&&same(old.files,W.original_files)&&same(FI.files,W.factory_files),"entire complete original plus factory plus current union");
need(W.file_count===128&&W.files.length===128&&W.python_count===69&&W.files.filter(p=>p.path.endsWith(".py")).length===69&&W.full_file_bytes===23259861&&W.files.reduce((n,p)=>n+p.bytes,0)===23259861,"128files69Python23259861bytes exact");
for(const p of W.files)await whole(p);
const runner=await whole(D.program),rd=defs(runner);
need(same(D.program,W.programs.extension)&&same(W.programs.original_workflow,old.programs.workflow),"current thin program and complete original nine controller");
for(const [a,b]of [["installer","installer"],["loader_source","source_controls"],["functional","functional"]])need(same(W.programs[a],FI.programs[b]),"entire original factory provider "+a);
async function replay(role,r,n){const b=await whole(r.before),a=await whole(r.after);let v=b;need(r.edits.length===n,role+" exact edit population");
for(let i=0;i<n;i++){const e=r.edits[i];need(typeof e.before==="string"&&e.before.length&&typeof e.after==="string"&&e.after.length&&e.before!==e.after&&Number.isInteger(e.count)&&e.count>0,role+" typed literal "+i);need(count(v,e.before)===e.count,role+" forward count "+i);v=v.split(e.before).join(e.after);}
need(v===a,role+" complete forward");
for(let i=n-1;i>=0;i--){const e=r.edits[i];need(count(v,e.after)===e.count,role+" inverse count "+i);v=v.split(e.after).join(e.before);}
need(v===b,role+" complete inverse");return {before:b,after:a};}
const P=await replay("preflight",D.preflight_route,8),Y=await replay("workflow",D.workflow_route,6);
need(same(W.programs.preflight,D.preflight_route.after),"current full preflight pin");
for(const name of ["need","identity","read_complete","decode","save"])need(defs(P.before)[name]===defs(P.after)[name],"preflight protected whole "+name);
const archived=await whole(D.archived_original_workflow);need(archived===Y.before&&same(id(D.archived_original_workflow),id(D.workflow_route.before)),"original nine workflow exact archive alias");
for(const p of D.workflow_route.protected_original_steps)need(count(Y.before,p.raw)===1&&count(Y.after,p.raw)===1,"whole original YAML step preserved "+p.name);
need(!W.files.some(p=>p.path===D.workflow_route.before.path),"old active workflow not consumed at runtime");

function has(body,strings,label){need(strings.every(s=>body.includes(s)),label);}
for(const [role,body]of Object.entries({extension:runner,preflight:P.after})){
 const keys=[...body.matchAll(/\bW\[(["'])([^"']+)\1\]/g)].map(m=>m[2]);
 need(keys.length>0&&keys.every(k=>Object.prototype.hasOwnProperty.call(W,k)),role+" every literal top-level input key exists");
}
has(rd.bootstrap,['if mode == "read":','dict(os.environ) == BASE3','if mode == "run":','checked = B.setup(','A.same(checked[2],old) and A.same(checked[-1],context)'],"explicit strict BASE3 read child versus unchanged complete parent setup");
has(rd.bootstrap,['context = {key:os.environ[key] for key in B.FIELDS}','context["GITHUB_JOB"] == B.JOB','repository == Path(context["GITHUB_WORKSPACE"]) / B.CURRENT','scope == Path(context["RUNNER_TEMP"])','W["second_cold_build"] is False'],"all actual job/root/scope context and no second cold");
has(rd.read_prior,['value["status"] == "PASS_ACTUAL_F64_PRIVATE_LEAF_FIXED28_TWO_COLD"','value["native_failures"] == value["retention_failures"] == []','A.same(value["current_job"],context)','preflight["value"]["failures"]==[]','value["finite_case_count_each"]==28','value["backward_attempts_each"]==46','value["original_before_None_refusals_each"]==2'],"full original preflight and nine-stage finite PASS required before install");
has(rd.read_prior,['B.phase_command(','A.same(row["argv"],argv)','A.stopped(','B.check_phase(','A.encode(result)','A.encode(final)','[x["case_result"] for x in left]'],"all nine exact argv/caps and original stopped readers plus crossimage28 recomputed");
has(rd.read_prior,['row["post_child_complete_profile_and_reference"][role]','"whole original summary derives from complete report"'],"whole original summary and every original post-child profile/reference preserved");
need(!rd.read_prior.includes("run_workflow(")&&!rd.stage_command.includes('"--mode","build"'),"no original execution or second cold repeated by extension");
has(rd.read_installation,['I.read_program(repository,pin)','I.package_from_complete_bytes(repository,programs)','wrapper._installation(root)','wrapper._read_full_profile(repository,profile_root)','raw==custody.read(root/"install-readback.json",limit=64<<20)','wrapper._validate_binding','package.open_profile(root,profile=PROFILE)'],"full pinned installer and wrapper reader contract");
need(!runner.includes("bound.readback")&&!rd.read_installation.includes("bound.session(")&&!rd.read_installed_state.includes(".session("),"no invented readback property or native session in readers");
has(rd.read_installation,['A.same(bound.binary,current["binary"])','A.same(bound.qualification,current["qualification"])','imported_exact_client14=True','native_process_started_by_installer=False','A.same(stdout,expected)'],"factory binary qualification and complete installer stdout retained");
has(rd.read_loader_source,['SOURCE stdout is the entire saved original report','value["total"]==21','len(value["controls"])==21','ast.literal_eval(assignments[0].value)','[r["case"] for r in value["controls"]]==names','A.same(inputs,value["complete_inputs"])'],"whole original SOURCE21 report, names and complete inputs");
need(!rd.read_loader_source.includes("run_source("),"stopped source reader does not rerun population");
has(rd.read_functional,['value["passed_cases"]==value["native_processes_observed"]==3','value["complete_trace_readback"] is True','value["original_profile_qualification_unchanged"] is True','value["expected_case_names"]==[c["name"] for c in F.CASES]','A.same(value["profile_binary"],profile["binary"])'],"all original3 finite cases and same factory binary qualification");
has(rd.read_functional,['A.same(A.decode(record),saved)','A.same(row["expected"],case)','A.same(row["observed"],expected)','F.read_transport(root/"native",profile["binary"],row["pid"])','A.same(transport,row["transport"])','for filename,field in F.TRACE_FILES:'],"whole original numerical observations and full transport replay retained");
has(rd.read_installed_state,['read_installation(','read_loader_source(','read_functional(','A.read_profile(','A.same(current,installation["complete_profile"])'],"complete final installed/profile state");
has(rd.run_stage,['S.execute(argv,directory,seconds,cwd=repository,mirror_stderr=False)','"timed_out" not in value and "execution_error" not in value','A.stopped(A.api(),custody,S,directory,argv,seconds,frozen,{0},True)','supervisor-mirror.stdout'],"same original independent stage supervisor strict clean zero exit");
has(rd.run_extension,['preflight["value"]["status"]=="PASS_ACTUAL_COMPLETE_F64_INSTALLED_PREFLIGHT"','prior=read_prior(','complete-original-nine-before.json','after=read_prior(','A.same(prior,after)','complete-original-nine-after.json','native_numeric_qualification=False'],"all current preflight and original before/after readbacks with failure qualification false");
has(rd.run_extension,['for label,seconds in zip(PHASES,CAPS):','row["terminal"]=run_stage(','stage_evidence(','A.encode(evidence)','A.same(terminal,row["terminal"])'],"all four supervised stages and complete final receipts/evidence replay");
has(rd.main,['if args.mode=="read":','read_installed_state(','complete-installed-readback.json','final-read-FAILURE.json','else 1'],"independent complete final read child and failure remains nonzero");
has(rd.emit_extension,['E.LIMIT==W["console_bytes"]==2<<20','B.emit_priority(','installed-emission-index.json'],"one shared unchanged emitter and bounded index");
const stages=["python-install","python-loader-source","installed-functional","installation-complete-read"],caps=[600,300,600,600];
need(same(Object.keys(W.phase_seconds),stages)&&same(Object.values(W.phase_seconds),caps)&&same(FC.stages.map(x=>x.label),stages)&&same(FC.stages.map(x=>x.seconds),caps),"four exact original installer/source/smoke/read phase contracts");
need(W.added_source_controls===21&&W.added_functional_cases===3&&W.session_timeout===120&&same(W.original_workloads,old.original_population),"all existing workloads unchanged and original native timeout120");
need(same(W.source_runtime,old.source_runtime)&&same(W.source_counts,old.source_counts)&&same(W.original_reference_identity,old.original_reference_identity),"same new2c source and original three reference identities");
need(W.second_cold_build===false&&D.execution_order.no_extra_cold_build===true&&D.execution_order.no_extra_native_session_in_final_reader===true,"no second build or hidden reader native execution");

const b=W.budget;need(same(b,D.budget)&&same(b.original_nine_stage_caps,old.phase_seconds)&&b.original_nine_stage_seconds===11880&&b.original_nine_shell_seconds===13080&&b.original_nine_read_cleanup_margin_seconds===1200&&b.original_nine_step_minutes===220,"whole original nine phase and outer budgets retained");
need(caps.reduce((a,b)=>a+b,0)===2100&&b.new_phase_sum_seconds===2100&&b.new_read_cleanup_margin_seconds===300&&b.new_shell_seconds===2400&&b.new_kill_grace_seconds===30&&b.new_step_minutes===42&&42*60-2400-30===90&&b.new_step_margin_after_timeout_and_grace_seconds===90,"new2100 phase plus300 margin and separate30/90 grace");
need(Object.values(b.step_minutes).reduce((a,b)=>a+b,0)===303&&b.sum_step_minutes===303&&W.job_minutes===320&&b.job_minutes===320&&b.remaining_job_minutes===17&&320-303===17&&b.measured_duration_guarantee===false,"all303 step minutes plus17 overhead within320 and no measured guarantee");
const current=[...W.files.map(p=>p.path),D.input.after.path,D.workflow_route.after.path].sort();
need(current.length===130&&new Set(current).size===130&&same(current,D.workflow_route.current_checkout),"all130 exact current paths");
need(W.retained_files.length===68&&same(W.retained_files,old.retained_files)&&same(D.workflow_route.retained_checkout,W.retained_files.map(p=>p.path))&&W.retained_commit===old.retained_commit&&W.retained_tree===old.retained_tree,"all68 exact original retained paths commit/tree");
const sparse=[...Y.after.matchAll(/          sparse-checkout: \|\n((?:            [^\n]+\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(l=>l.slice(12)));
need(sparse.length===2&&same(sparse[0],current)&&same(sparse[1],D.workflow_route.retained_checkout),"both complete actual workflow checkout lists");
const start=Y.after.indexOf('          """Compile the entire combined F64'),end=Y.after.indexOf("          F64_INSTALLED_PREFLIGHT",start);
const embedded=Y.after.slice(start,end).split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n");
need(start>=0&&end>start&&embedded.trimEnd()+"\n"===P.after,"entire combined128/69 preflight embedded before original project load");
need(count(Y.after,D.input.after.sha256)===3&&count(Y.after,D.input.before.sha256)===2,"three new and two unchanged original exact input hash arguments");
has(Y.after,["runs-on: ubuntu-24.04","timeout-minutes: 320","timeout-minutes: 220","timeout-minutes: 42","timeout --signal=TERM --kill-after=30s 13080s","timeout --signal=TERM --kill-after=30s 2400s","always() && steps.current.outcome","include-hidden-files: true","compression-level: 0","contents: read"],"exact architecture old/new envelopes and always complete failure artifacts");
need(count(Y.after,' --mode emit ' )===1||count(Y.after,' --mode emit \\\n')===1,"only one shared emission command");
need(W.emission_role_count===340&&W.emission_roles.length===340&&new Set(W.emission_roles.map(x=>x.role)).size===340&&same(W.emission_roles.slice(0,278),old.emission_roles),"original278 plus62 explicit installed roles");
need(W.console_bytes===2097152&&D.emission.console_bytes===2097152&&same(D.emission.complete_roles,W.emission_roles)&&same(D.emission.priorities,W.priority_roles),"one unchanged shared2MiB and complete role contract");
need(W.priority_roles.every(r=>W.emission_roles.some(x=>x.role===r))&&W.emission_roles.every(r=>!r.path.startsWith("/")&&!r.path.split("/").includes("..")),"all priorities declared and no path escapes");
for(const name of ["f32_square_sum_default_backward","f64_square_sum_default_backward","f32_square_sum_selected_leaf_backward"])
 for(const member of ["case.json","native/transport.json","native/requests.frames.bin","native/responses.frames.bin","native/frames.jsonl","native/stderr.bin","native/stdout-after-responses.bin"])
  need(W.emission_roles.some(r=>r.path==="installed-functional/"+name+"/"+member),"complete original installed output "+name+"/"+member);
need(Object.values(W.qualification).every(x=>x===false)&&D.exact_new_reader_interfaces.no_protocol_or_memory_population_added===true,"all hosted qualification false and no new protocol/memory population");
await whole(D.original_nine_peer);
const wholeFacts=[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:1);
return {schema:"heptatorch.f64-leaf.installed-workflow.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_THIN_INSTALLATION_WORKFLOW_ONLY",
 complete_derivation:DP,complete_workflow_input:D.input.after,complete_workflow:D.workflow_route.after,
 original_nine_review_identity:await identityUTF8(priorSaved),original_nine_review_checks:prior.checks,
 checks:checks.length,complete_checks:checks,whole_files:wholeFacts.length,whole_bytes:wholeFacts.reduce((n,p)=>n+p.bytes,0),complete_whole_files:wholeFacts,
 runtime:{files:128,python:69,bytes:23259861,current_checkout:130,retained_checkout:68,emission_roles:340},
 complete_budget:b,original_workload:W.original_workloads,added_source_controls:21,added_functional_cases:3,
 actual_CPython:false,actual_HIA:false,actual_Torch:false,actual_installation:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
})
