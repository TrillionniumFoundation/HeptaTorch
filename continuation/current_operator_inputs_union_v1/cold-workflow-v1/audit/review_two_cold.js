return async function review(read,identity) {
const checks=[],cache=new Map(),facts=new Map();
function ok(v,s){if(!v)throw Error(s);checks.push(s);}
function canon(x){return Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;}
function eq(a,b){return JSON.stringify(canon(a))===JSON.stringify(canon(b));}
function k(p){return p.path+":"+p.blob_sha;}
function id(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
async function get(p){if(cache.has(k(p)))return cache.get(k(p));const r=await read(p);ok(eq(await identity(r),id(p)),"whole "+k(p));cache.set(k(p),r);facts.set(k(p),p);return r;}
function sec(r,n){const m=new RegExp("^def "+n+"\\(","m").exec(r);if(!m)throw Error("missing "+n);const t=r.slice(m.index+m[0].length),e=/\n(?=def |class |if __name__)/.exec(t);return r.slice(m.index,e?m.index+m[0].length+e.index+1:r.length);}
function count(r,s){return r.split(s).length-1;}
function replay(raw,es,reverse=false){for(const e of reverse?[...es].reverse():es){const a=reverse?(e.after??e.new):(e.before??e.old),b=reverse?(e.before??e.old):(e.after??e.new);ok(typeof a==="string"&&a.length>0&&a!==b,"complete distinct literal");ok(Number.isInteger(e.count)&&e.count>0&&count(raw,a)===e.count,"exact literal count");raw=raw.split(a).join(b);}return raw;}
const dp={"path":"continuation/current_operator_inputs_union_v1/cold-workflow-v1/complete-cold-derivation.json","blob_sha":"1be346994f7418b3a18ab2753287bf5ea8192a56","bytes":216367,"sha256":"9a6453cd493c76b55922713908978cfb4bd1ccfefc60bd0628ec1b816bffe8ba"},tp={"path":"continuation/current_operator_inputs_union_v1/cold-workflow-v1/complete-caller-derivation.json","blob_sha":"b4b0828e0807ce97cc0e0f1a23378ada386c0168","bytes":521626,"sha256":"6ea2417e0bc26242b6f60b647a01702defeacf94ad77bc9dbc486eb6cd602fe8"},D=JSON.parse(await get(dp)),T=JSON.parse(await get(tp));
ok(eq(T.cold_derivation,dp),"caller binds cold derivation");
for(const r of [...D.code_routes,...T.code_routes]){const a=await get(r.before),b=await get(r.after);ok(replay(a,r.edits)===b,"full forward "+r.after.path);ok(replay(b,r.edits,true)===a,"full inverse "+r.before.path);}
for(const r of [...D.json_routes,...T.json_routes]){const a=JSON.parse(await get(r.before)),b=JSON.parse(await get(r.after));ok(eq(a,r.complete_before)&&eq(b,r.complete_after),"full exact JSON "+r.after.path);const c=[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>!eq(a[k],b[k])).sort();ok(eq(c,[...r.changed_fields,...(r.added_fields||[])].sort()),"only declared JSON fields");ok(Object.keys(a).every(k=>k in b),"no original JSON keys removed");}
const qr=D.code_routes[0],pr=T.code_routes[0],sr=T.code_routes[1],er=T.code_routes[2],wr=T.code_routes[3];
const q0=await get(qr.before),q=await get(qr.after),p0=await get(pr.before),p=await get(pr.after),s0=await get(sr.before),s=await get(sr.after),e0=await get(er.before),e=await get(er.after),wf=await get(wr.after);
for(const n of qr.complete_original_functions_retained)ok(sec(q0,n)===sec(q,n),"whole original cold function "+n);
for(const r of qr.nested_function_edits)ok(replay(sec(q0,r.function),r.edits)===sec(q,r.function)&&replay(sec(q,r.function),r.edits,true)===sec(q0,r.function),"nested cold complete "+r.function);
for(const [a,b,names,label] of [[p0,p,T.preserved_whole_functions.source_parent,"source parent"],[s0,s,T.preserved_whole_functions.preflight,"preflight"],[e0,e,T.preserved_whole_functions.emitter,"emitter"]])for(const n of names)ok(sec(a,n)===sec(b,n),"whole retained "+label+" "+n);
for(const [n,edits] of [["bootstrap",pr.bootstrap_edits],["main",pr.main_edits]])ok(replay(sec(p0,n),edits)===sec(p,n)&&replay(sec(p,n),edits,true)===sec(p0,n),"whole nested parent "+n);
ok(sec(await get(pr.read_cold_original),"read_cold")===pr.read_cold_before&&sec(p,"read_cold")===pr.read_cold_after,"explicit original/new full cold reader");
const J=D.json_routes[0].complete_after,W=T.json_routes[0].complete_after,SW=T.json_routes[0].complete_before;
ok(eq(W.source_workflow_input,D.source_workflow)&&eq(J.source_workflow_input,D.source_workflow),"exact original302 source workflow");
ok(eq(W.core_input,D.source_input)&&eq(W.core_program,D.source_producer)&&eq(W.core_input,J.source_input),"same full070 producer/input");
ok(eq(W.cold_input,D.json_routes[0].after)&&eq(W.programs.cold,qr.after)&&eq(W.programs.runner,pr.after)&&eq(W.programs.syntax_preflight,sr.after)&&eq(W.programs.emit,er.after),"whole actual programs and input joins");
ok(eq(W.programs.stage,T.source_stage)&&eq(W.programs.stage,SW.programs.stage)&&eq(J.programs.source_reader,SW.programs.runner),"original b88 driver and2ee reader retained");
const reg=new Map();for(const pin of W.files){ok(!reg.has(pin.path),"unique runtime "+pin.path);reg.set(pin.path,pin);}
ok(eq(W.files.map(x=>x.path),[...reg.keys()].sort()),"sorted entire runtime");
ok(W.file_count===308&&W.python_count===162&&W.full_file_bytes===18091011&&W.files.length===W.file_count&&W.files.filter(x=>x.path.endsWith(".py")).length===W.python_count&&W.files.reduce((a,x)=>a+x.bytes,0)===W.full_file_bytes,"exact308/162/18091011 runtime");
ok(SW.file_count===302&&SW.python_count===158&&SW.full_file_bytes===17753344,"original302/158 census");
for(const pin of SW.files)ok(eq(reg.get(pin.path),pin),"retained original SOURCE "+pin.path);
for(const pin of J.files)ok(eq(reg.get(pin.path),pin),"retained cold closure "+pin.path);
ok(J.file_count===304&&J.python_count===159&&J.full_file_bytes===17914083,"cold304/159 full census");
for(let offset=0;offset<W.files.length;offset+=4){const rows=W.files.slice(offset,offset+4),results=await Promise.allSettled(rows.map(pin=>cache.has(k(pin))?Promise.resolve(cache.get(k(pin))):read(pin)));for(let i=0;i<rows.length;i++){const pin=rows[i],r=results[i];ok(r.status==="fulfilled","read original "+k(pin));ok(typeof r.value==="string","complete UTF8 "+k(pin));ok(eq(await identity(r.value),id(pin)),"three whole identities "+k(pin));cache.set(k(pin),r.value);facts.set(k(pin),pin);}}
const I=JSON.parse(await get(W.core_input));for(const pin of I.files)ok(eq(reg.get(pin.path),pin),"exact core dependency "+pin.path);
ok(I.files.length===266&&I.files.filter(x=>x.path.endsWith(".py")).length===130,"complete266/130 core");
ok(eq(I.final_runtime,D.runtime.runtime)&&eq(I.runtime_counts,{functions:4230,blocks:43417,instructions:199422})&&I.external_source_call_sites===22398,"full070 and complete runtime counts");
const C=JSON.parse(await get(J.original_contract)),BI=JSON.parse(await get(I.parents.inputs.input)),JI=JSON.parse(await get(BI.joint.input)),M=JSON.parse(await get(I.manifest));
ok(Object.keys(C.limits).length===14&&C.counts.external_calls===22154,"all original14 caps and baseline calls");
ok(M.units.length===53&&M.runtime.sha256===I.final_runtime.sha256&&eq(M.units.slice(-2).map(x=>x.name),[I.new_unit,"owners"]),"whole final53 manifest");
const unchanged=M.units.filter(x=>(x.name+".o") in I.future_original46_objects).map(x=>x.name),changed=M.units.filter(x=>!unchanged.includes(x.name)).map(x=>x.name);
ok(unchanged.length===46&&eq(changed,J.changed_owner_units),"manifest exact46 old/seven changed");
for(const [n,pin] of Object.entries(I.future_original46_objects))ok(eq(pin,C.products[n]),"original complete object "+n);
ok(Object.keys(C.after_client14).length===14&&Object.keys(JI.expected_client14).length===14&&Object.keys(I.final_client14).length===14&&!eq(C.after_client14,JI.expected_client14)&&!eq(JI.expected_client14,I.final_client14),"three complete distinct14 identities");
const state=sec(q,"source_state");
for(const token of ['A.whole_tree(custody, original_client, C["after_client14"])','A.whole_tree(custody, build_client, JI["expected_client14"])','A.whole_tree(custody, public_client, I["final_client14"])','report, pin = original_report["value"], original_report["fact"]','return C, candidate, build_client, source_report, pin','U.read_stage(A, custody, root, scope, W, mode, phases[name])','R.stopped(A, custody, S, directory, argv, 2040, saved, {0}, True)','U.read_source(A, custody, R, root, scope, W, I)','complete506_source_outputs_verified=True','no_ARM_or_previous_cold_qualification_transferred=True'])ok(state.includes(token),"strict source interface "+token);
const core=await get(W.core_program),report=sec(core,"run_or_read");
for(const token of ['build_client14=str(bases["union_path"] / "metadata-stage" / "client14")','complete_final_source71=hia["complete_source71"]','external_source_call_sites=22398','len(expected_files) == len(set(expected_files)) == 506'])ok(report.includes(token),"actual complete source producer "+token);
ok(sec(core,"read_json").startsWith("def read_json(custody, root, pin):"),"actual inherited JSON API");
ok(sec(q,"read_complete").startsWith("def read_complete(A, custody, root, J, I, output, stopped_module, outer):"),"original eight-parameter pure read API");
ok(sec(q,"main").includes('("repository", "input", "input-sha256", "repair", "compiler", "linker", "output")'),"original seven-argument cold CLI");
const pm=sec(p,"main"),qm=sec(q,"main"),rc=sec(p,"read_cold");
ok(count(pm,"run_phase(A, custody, S, R, W, root,")===4&&count(pm,"read_cold(A, custody, S, R, root, scope, W, I)")===2,"four supervised phases and two complete stopped cold reads");
ok(pm.indexOf('report["complete_source_readback"] =')<pm.indexOf('report["phase_intents"]["cold"] ='),"complete506 SOURCE before cold");
ok(qm.includes('for label in STAGES:')&&q.includes('STAGES = ("cold-a", "cold-b")')&&qm.includes('330, output, {0}, True')&&!qm.includes('"--client"'),"two original330 builders; no fake public execution");
ok(eq(W.deadlines_seconds,{recovery:2040,apply:2040,read:2040,cold:2040})&&eq(W.stage_deadlines_seconds,SW.stage_deadlines_seconds)&&eq(W.stage_supervision,SW.stage_supervision),"all original2040/600 phase mechanisms retained");
ok(W.cold_supervision.total_supervised_envelope_seconds===8160&&W.execution.execution_step_minutes===150&&W.execution.job_minutes===165,"new explicit complete four-phase envelope");
ok(J.builder_seconds===330&&J.tool_seconds===120&&J.complete_report_bytes===67108864&&J.process_receipt_bytes===4194304&&J.output_tree_bytes===1073741824&&eq(W.budgets,SW.budgets),"all original builder/tool/data/console caps");
for(const token of ["all108_processes_stopped","all114_product_instances_read","all46_original_objects_exact_each","physical_relocations_each"])ok(rc.includes(token)&&sec(q,"read_complete").includes(token),"actual stopped return field "+token);
ok(!p.includes("A.put_report(")&&!q.includes("A.put_report(")&&count(q,"A.put_complete_report(")===2&&count(pm,"A.put_complete_report(")===7,"exact full64MiB writers");
ok(pm.includes('failed_cold_original_report')&&pm.includes('partial["value"]["actual_HIA_compilation"]')&&pm.includes('complete_same_job_two_cold=False, physical_relocation_verification=False'),"complete primary failure and observation tri-state preserved");
ok(pm.includes("known_GC_release_blocker_pending=True")&&sec(q,"read_complete").includes('report["known_GC_release_blocker_pending"] is True'),"GC remains unclosed");
const sparse=[...wf.matchAll(/          sparse-checkout: \|\n((?:            \/[^\n]+\n)+)/g)].map(m=>m[1].trim().split("\n").map(x=>x.trim().slice(1)));
ok(sparse.length===2&&eq(sparse[0],T.checkout.current)&&eq(sparse[1],T.checkout.retained),"exact full two checkout blocks");
ok(eq(T.checkout.current,[...W.files.map(x=>x.path),T.json_routes[0].after.path,wr.after.path].sort())&&T.checkout.current.length===310&&T.checkout.retained.length===68,"all310 current and68 retained paths");
ok(eq(W.retained_files,SW.retained_files)&&W.retained_commit===SW.retained_commit,"entire original carrier retained");
ok(wf.includes("runs-on: ubuntu-24.04\n")&&wf.includes("timeout-minutes: 165")&&wf.includes("timeout-minutes: 150"),"actual new x86 runner and total deadlines");
ok(count(wf,T.json_routes[0].after.sha256)===3&&count(wf,W.programs.syntax_preflight.sha256)===1,"three complete input hashes and first preflight SHA");
ok(wf.includes("exec /usr/bin/python3.12 -I -S -B")&&wf.includes("sha256sum --check --strict --status")&&wf.indexOf("Compile every whole pinned Python body")<wf.indexOf("Recover original86 then supervise"),"actual compilation before controller imports");
ok(wf.includes("contents: read")&&count(wf,"persist-credentials: false")===2&&count(wf,"always()")===2&&wf.includes("include-hidden-files: true")&&wf.includes("compression-level: 0"),"unchanged read-only checkouts and whole failure artifact retention");
ok(W.console.roles.length===60&&eq(W.console.roles.slice(0,44),SW.console.roles)&&new Set(W.console.roles.map(x=>x[0])).size===60&&new Set(W.console.roles.map(x=>x[1])).size===60,"60 unique outputs preserve44 SOURCE roles");
ok(W.legacy_cold_console_role_mapping.length===45,"all45 old cold logical report roles");
for(const r of W.legacy_cold_console_role_mapping)ok(W.console.roles.some(x=>x[0]===r.after_role&&x[1]===r.after_path),"cold diagnostic role preserved "+r.before_role);
ok(eq(W.console.complete_payload_priority_roles,T.console.priority)&&W.console.one_shared_budget_bytes===2097152&&sec(e,"priority_source_controls").includes("assert len(controls) == 6"),"one2MiB budget and all six exact priority controls");
for(const n of ["cold-process-stderr","cold-report","core-source-stderr","staged-apply-report"])ok(W.console.complete_payload_priority_roles.includes(n),"whole failure priority "+n);
ok(W.source_execution_only===false&&W.source_and_cold_only===true&&W.scope.actual_HIA_execution===false&&W.scope.actual_Torch===false&&W.scope.native_numeric_qualification===false,"source and compilation only scope");
ok(D.qualification.actual_CPython===false&&T.qualification.actual_HIA===false&&T.qualification.known_GC_release_blocker_pending===true,"this hosted review grants no execution qualification");
const originals=[...facts.values()].sort((a,b)=>k(a)<k(b)?-1:k(a)>k(b)?1:0);
return{schema:"heptatorch.current-operator-inputs-union.two-cold.hosted-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_AND_COLD_INTERFACE_REVIEW_ONLY",checks:checks.length,checks_complete:checks,whole_files:originals,whole_file_count:originals.length,whole_file_bytes:originals.reduce((a,x)=>a+x.bytes,0),complete_cold_derivation:dp,complete_caller_derivation:tp,runtime_files:W.file_count,runtime_python:W.python_count,runtime_file_bytes:W.full_file_bytes,current_checkout:310,retained_checkout:68,source_output_files:506,cold_count:2,modules_each:53,processes_each:54,products_each:57,physical_relocations_required_each:22398,original_objects_required_each:46,known_GC_release_blocker_pending:true,actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
};