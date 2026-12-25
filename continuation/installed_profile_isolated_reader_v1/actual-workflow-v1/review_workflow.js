(async function reviewInstalledProfileIsolatedWorkflow(IO, H, derivationPin) {
"use strict";
const B = (function powerSuccessorHelpers(H){
 const clone=x=>JSON.parse(JSON.stringify(x));
 const sorted=x=>Array.isArray(x)?x.map(sorted):(x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x);
 const encode=x=>JSON.stringify(sorted(x),null,2)+"\n";
 const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function literals(before,rows){let raw=before;const edits=[];for(const e of rows){if(!e.before||!e.after||e.before===e.after)throw Error("distinct complete literal");let count=raw.split(e.before).length-1;if(count!==1)throw Error("forward literal count "+(e.label||"")+" "+count);raw=raw.replace(e.before,e.after);edits.push({...e,count:1});}let inverse=raw;for(const e of [...edits].reverse()){let count=inverse.split(e.after).length-1;if(count!==1)throw Error("inverse literal count "+(e.label||"")+" "+count);inverse=inverse.replace(e.after,e.before);}if(inverse!==before)throw Error("whole source inverse");return{raw,edits};}
 function union(...groups){const by=new Map();for(const p of groups.flat()){if(Object.keys(p).sort().join(",")!=="blob_sha,bytes,path,sha256")throw Error("exact four fields "+p.path);if(by.has(p.path)&&!same(by.get(p.path),p))throw Error("conflicting full path "+p.path);by.set(p.path,clone(p));}return[...by.values()].sort((a,b)=>a.path.localeCompare(b.path,"en",{sensitivity:"variant"}));}
 function physicalSorted(rows){return[...rows].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
 return{clone,sorted,encode,same,id3,literals,union:(...a)=>physicalSorted(union(...a))};
})(H);
const pydefs = function pydefs(raw){const out={};for(const m of raw.matchAll(/^def (\w+)\(/gm)){const tail=raw.slice(m.index+1),n=/^(?:def |class |if __name__|[A-Z][A-Z0-9_]*\s*(?:=|:))/m.exec(tail);out[m[1]]=raw.slice(m.index,n?m.index+1+n.index:raw.length);}return out;};
const checks = [], facts = [], cache = new Map(), identityCache = new Map();
const count = (raw, part) => raw.split(part).length - 1;
function identity(raw) { if (!identityCache.has(raw)) identityCache.set(raw,H.identity(raw)); return identityCache.get(raw); }
function need(ok, name) { if (!ok) throw Error(name); checks.push(name); }
async function whole(pin) {
  const key=pin.path+"@"+pin.blob_sha;
  if(cache.has(key))return cache.get(key);
  const result=await IO.read(pin), raw=typeof result==="string"?result:result.raw;
  need(typeof raw==="string"&&B.same(identity(raw),B.id3(pin)),"whole three identities "+pin.path);
  cache.set(key,raw);facts.push({path:pin.path,...identity(raw)});return raw;
}
function constantJSON(raw,name) {
 const start=raw.indexOf(name+" = "), tail=raw.slice(start+name.length+3);
 need(start>=0,"complete constant "+name);
 const end=tail.indexOf("\n\n");
 return JSON.parse(tail.slice(0,end).trim());
}
const D = JSON.parse(await whole(derivationPin));
need(D.schema==="heptatorch.installed-profile-isolated.workflow-complete-derivation.v1","exact new workflow derivation");
need(D.status==="COMPLETE_FIXED_CANDIDATE_WITH_ACTUAL_EXECUTION_PENDING","actual qualification remains pending");
const R = {};
for(const route of D.programs) {
 const before=await whole(route.before),after=await whole(route.after);
 let current=before;
 for(const [i,e] of route.edits.entries()) {
  need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after&&e.before.length>0&&e.after.length>0&&Number.isSafeInteger(e.count)&&e.count>0,"typed distinct complete literal "+route.role+" "+i);
  need(count(current,e.before)===e.count,"complete forward literal population "+route.role+" "+i);
  current=current.split(e.before).join(e.after);
 }
 need(current===after,"whole forward program "+route.role);
 for(const [i,e] of [...route.edits].reverse().entries()) {
  need(count(current,e.after)===e.count,"complete reverse literal population "+route.role+" "+i);
  current=current.split(e.after).join(e.before);
 }
 need(current===before,"whole reverse program "+route.role);
 R[route.role]={before,after,route};
}
for(const p of D.preserved_functions) {
 const b=pydefs(R[p.role].before),a=pydefs(R[p.role].after);
 need(b[p.name]===p.whole_body&&a[p.name]===p.whole_body&&B.same(identity(p.whole_body),p.identity),"whole original function retained "+p.role+"."+p.name);
}
const oldRaw=await whole(D.input_route.before),newRaw=await whole(D.input_route.after);
const oldW=JSON.parse(oldRaw),W=JSON.parse(newRaw);
need(B.same(oldW,D.input_route.complete_before)&&B.same(W,D.input_route.complete_after),"both complete workflow input values");
let routed=B.clone(oldW);
for(const row of D.input_route.fields) {
 need(Object.prototype.hasOwnProperty.call(routed,row.key)===row.before_present&&(!row.before_present||B.same(routed[row.key],row.before)),"whole before input field "+row.key);
 if(row.after_present)routed[row.key]=B.clone(row.after);else delete routed[row.key];
}
need(B.same(routed,W),"all complete input fields forward");
for(const row of [...D.input_route.fields].reverse()) {
 need(Object.prototype.hasOwnProperty.call(routed,row.key)===row.after_present&&(!row.after_present||B.same(routed[row.key],row.after)),"whole after input field "+row.key);
 if(row.before_present)routed[row.key]=B.clone(row.before);else delete routed[row.key];
}
need(B.same(routed,oldW),"all complete input fields inverse");
const componentReady=JSON.parse(await whole(D.component));
const component=JSON.parse(await whole(W.inputs.component));
need(component.file_count===146&&component.python_count===74&&component.full_file_bytes===25185998,"published complete146 loader component");
need(B.same(component.producer,D.producer)&&component.profile===W.profile,"exact unchanged complete86 producer contract");
need(B.same(W.qualification,component.qualification),"all original finite qualification values unchanged");
const expectedFiles=B.union(oldW.files,component.files,Object.values(W.programs),Object.values(W.inputs));
need(B.same(W.files,expectedFiles),"complete exact old74 plus component146 and current roles union");
need(W.file_count===W.files.length&&W.python_count===W.files.filter(p=>p.path.endsWith(".py")).length&&W.full_file_bytes===W.files.reduce((s,p)=>s+p.bytes,0),"complete actual runtime census");
need(W.file_count===161&&W.python_count===87&&W.full_file_bytes===25481988,"final161/87/25481988 runtime identities");
for(const pin of W.files) await whole(pin);
for(const pin of [...Object.values(W.programs),...Object.values(W.inputs)]) need(W.files.some(x=>B.same(x,pin)),"every explicit execution role is whole-bound "+pin.path);
for(const pin of oldW.files)need(W.files.some(x=>B.same(x,pin)),"every original74 member retained "+pin.path);
for(const pin of component.files)need(W.files.some(x=>B.same(x,pin)),"every component146 member retained "+pin.path);
need(B.same(W.retained_files,oldW.retained_files)&&B.same(W.retained_files,component.retained.files)&&W.retained_files.length===68&&W.retained_commit===oldW.retained_commit&&W.retained_tree===oldW.retained_tree,"all68 original fixed retained descriptors");
for(const [role,pin] of Object.entries(D.preserved_full_programs)) {
 const raw=await whole(pin);
 need(raw.length>0,"whole unchanged execution source "+role);
}
const ordinary=await whole(W.programs.ordinary_entry), retention=await whole(W.programs.reader_retention);
const functional=await whole(W.programs.functional), source=await whole(W.programs.python_source);
need(B.same(W.programs.functional,{"blob_sha":"b71d28fe4cfc3f34ad9aebfa03d755d3807259ed","bytes":12044,"path":"continuation/installed_profile_isolated_reader_v1/functional_smoke.py","sha256":"f93fdb0efcf8d749c48f1d4d696e2b62d66d12e35e3c813143e0c969b2bf5f79"})&&B.same(W.programs.python_source,{"blob_sha":"809d3063e87298a116a698b796d26a22c72fb062","bytes":19810,"path":"continuation/installed_profile_isolated_reader_v1/python_source_controls.py","sha256":"6931af61654229de10383e2f126423ddb6bc1bbebb4a783e240c316f906a1c83"}),"original3 and original21 entire programs unchanged");
need(B.same(constantJSON(ordinary,"FUNCTIONAL"),W.programs.functional),"ordinary adapter has the exact whole original program pin");
need(count(ordinary,"code = module.main()")===1&&ordinary.includes('sys.argv = [str(path), "--installation", str(installation), "--output", str(output)]'),"exact one original main call with unchanged original CLI");
need(ordinary.includes("dict(isolated=0, no_site=0, dont_write_bytecode=0, optimize=0)")&&!ordinary.includes("sys.flags =")&&!ordinary.includes("sys.flags.no_site ="),"ordinary site flags are actual observations and strict conditions");
need(ordinary.includes('dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}')&&ordinary.includes('reader.complete_evidence()'),"actual BASE3 caller and retained complete reader proofs");
need(count(functional,'dict(name="')===3&&functional.includes('for case in CASES:')&&functional.includes('return 0 if complete else 1'),"complete original three-case population and failure exit");
need(source.includes("total")&&source.includes("21"),"entire original21 SOURCE retained");
const runner=R.workflow.after, oldFns=pydefs(R.workflow.before), newFns=pydefs(runner);
for(const name of ["need","encoded","load_program","run_phase","complete_json","failure_originals"]) need(oldFns[name]===newFns[name],"whole original controller helper "+name);
need(runner.includes('return [interpreter, str(repository / W["programs"]["ordinary_entry"]["path"]),')&&!newFns.phase_command.includes('return entry("functional", site=True)'),"functional stage launches ordinary CPython without -S or synthetic flags");
need(newFns.phase_command.includes('flags = ["-I", "-B"] if site else ["-I", "-S", "-B"]')&&newFns.phase_command.includes('entry("python_source")')&&newFns.phase_command.includes('entry("installer")'),"all original SOURCE/build/read/install entries remain actual isolated");
need(newFns.check_phase.includes('value["total"] == 21')&&newFns.check_phase.includes('value["passed_cases"] == 3')&&newFns.check_phase.includes('value["native_processes_observed"] == 3')&&newFns.check_phase.includes('value["complete_trace_readback"] is True'),"all original SOURCE and finite native result gates retained");
need(newFns.check_phase.includes('case["retention_errors"] == []')&&newFns.check_phase.includes('all(result is True for result in case["transport"]["checks"].values())'),"whole original cleanup and transport acceptance remains strict");
need(runner.includes('and value["pid"] == row["terminal"]["value"]["pid"] and value["ppid"] == os.getpid()')&&runner.includes('and value["argv"] == row["argv"][1:]'),"actual ordinary parent and child command boundaries bound");
need(runner.includes('R.begin(A, scope, label)')&&runner.includes('R.retain(')&&runner.includes('primary.add_note("complete isolated-reader retention: " + repr(retention))'),"reader originals retained after stage stop without replacing primary error");
need(runner.includes('report["complete_common_readback"] = R.seal_common_readback(A, scope, previous)'),"shared complete reader body requires successful five-read gate");
need(retention.includes('EXPECTED = {"install": 3, "functional": 2}')&&retention.includes('set(raw) == set(NAMES)'),"exact3+2 whole nine-file reader roster");
need(retention.includes('A.stopped(A.api(), check, S, source / "supervisor", argv, 600, receipt, {0}, True)')&&retention.includes('A.same(proof["complete_stop"], stopped)'),"original stopped-reader interface is fully replayed");
need(retention.includes('child["ppid"] == stage["pid"]')&&retention.includes('row["start_ticks"] == root_row["start_ticks"]'),"each reader bound to exact real stage descendant incarnation");
need(retention.includes('raw[member] == b""')&&retention.includes('receipt["stdout_bytes"] == 0'),"both internal and external original empty stream guards");
need(retention.includes('set(proof["complete_parent_custody"]) == expected_custody')&&retention.includes('A.same(original_custody.files[path], fact)'),"all original12 files and nine custody fields reread");
need(retention.includes('left == right == original')&&retention.includes('len(members) == 5')&&retention.includes('gzip.decompress(compressed) == original'),"five complete originals and copies plus full common gzip decompression equality");
need(!retention.includes(".unlink(")&&!retention.includes(".rename("),"retention never removes or rewrites original evidence");
const outerBefore=R.parent_supervisor.before,outerAfter=R.parent_supervisor.after;
const classBody=s=>s.slice(s.indexOf("class ProcessTree:"),s.indexOf("PUBLIC_CONTEXT_FIELDS ="));
need(classBody(outerBefore)===classBody(outerAfter),"entire original PID-starttime ProcessTree unchanged");
const ob=pydefs(outerBefore),oa=pydefs(outerAfter);
need(ob.execute===oa.execute&&ob.process_row===oa.process_row&&ob.process_table===oa.process_table&&ob.supervise_parent===oa.supervise_parent,"entire original parent execute and cleanup bodies unchanged");
need(outerAfter.includes('"GITHUB_WORKSPACE","RUNNER_TEMP","RUNNER_OS"]')&&outerAfter.includes('value = os.environ[name]'),"actual eleven parent fields including original runner OS without environment fabrication");
need(newFns.supervise_workflow.includes('O.execute(argv, directory, 6600, cwd=str(repository),')&&newFns.supervise_workflow.includes('A.api(), custody, O, directory, argv, 6600, returned, {0, 1}, False)'),"actual6600 parent and original full stop interface");
need(newFns.supervise_workflow.includes('returned["exit_code"] == 0')&&newFns.supervise_workflow.includes('all(row["status"] == "PASS"'),"normal failure exit1 never grants workflow acceptance");
need(newFns.supervise_workflow.includes('report["status"] = "FAIL"')&&newFns.supervise_workflow.includes('late_reader_retention'),"late partial evidence remains failure");
const usedKeys=[...runner.matchAll(/\bW\[(["'])([A-Za-z_][A-Za-z_0-9]*)\1\]/g)].map(m=>m[2]);
for(const key of [...new Set(usedKeys)].sort()) need(Object.prototype.hasOwnProperty.call(W,key),"all actual controller top-level literal input keys exist "+key);
const pf=R.preflight.after;
need(pf.includes('compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)')&&pf.includes('report["failures"] == []'),"all actual full Python inputs compile before project execution with failure preservation");
need(pf.includes('sys.flags.no_site and sys.dont_write_bytecode')&&pf.includes('context["GITHUB_JOB"] == "installed-profile-isolated"'),"actual isolated preflight and true job context");
const Y=R.workflow_yaml.after,oldY=R.workflow_yaml.before;
const job=Y.match(/^    timeout-minutes: (\d+)$/m),steps=[...Y.matchAll(/^        timeout-minutes: (\d+)$/gm)].map(m=>Number(m[1]));
need(Number(job[1])===150&&B.same(steps,[10,10,1,5,112,5,5])&&steps.reduce((a,b)=>a+b,0)===148,"all original actual step ceilings148 and job150 unchanged");
need(B.same(W.phase_seconds,{build:4200,functional:600,install:600,"python-source":300,read:600})&&W.workflow_seconds===6600&&W.workflow_step_minutes===112,"original five independent phase budgets and controller cap unchanged");
need(W.deadline_scope.max_install_reader_caps_sum_seconds===1800&&W.deadline_scope.max_smoke_reader_caps_sum_seconds===1200&&W.deadline_scope.max_reader_caps_do_not_prove_outer600_fit===true&&W.deadline_scope.actual_install_and_smoke_duration_pending===true,"explicit per-reader versus original outer600 timing boundary");
need(W.deadline_scope.public_with_body_new_deadline_seconds===null&&W.deadline_scope.IO_duration_not_proven===true,"public body has no new global deadline and IO fit remains pending");
const sparse=[...Y.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)].map(m=>m[1].trimEnd().split("\n").map(x=>x.trim()));
const current=[...W.files.map(p=>p.path),D.input_route.after.path,R.workflow_yaml.route.after.path].sort();
need(sparse.length===2&&B.same(sparse[0],current)&&B.same(sparse[1],W.retained_files.map(p=>p.path)),"whole exact163 current and68 retained sparse checkout");
const trigger=Y.match(/    paths:\n((?:      - [^\n]*\n)+)/);
need(B.same(trigger[1].trimEnd().split("\n").map(x=>x.match(/^      - '([^']+)'$/)[1]),current),"complete precise runtime push filter without broad wildcard");
need(Y.includes('permissions:\n  contents: read')&&Y.includes('cancel-in-progress: false')&&Y.includes('persist-credentials: false'),"original read-only credentials and no cancellation");
need(Y.includes('actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803')&&Y.includes('actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'),"original fixed checkout and complete upload actions");
need(Y.includes('workflow.py --mode supervise')&&count(Y,D.input_route.after.sha256)===3,"actual parent, preflight and emitter use one exact whole input");
need(Y.includes('timeout --signal=TERM --kill-after=30s 270s')&&Y.includes('include-hidden-files: true')&&Y.includes('compression-level: 0'),"original preflight/emitter caps and full retained output upload");
const preflightSection=Y.slice(Y.indexOf("<<'PROFILE_PREFLIGHT'")+23,Y.indexOf("\n          PROFILE_PREFLIGHT"));
need(preflightSection.length>0&&Y.includes(pf.trimEnd().split("\n").map(x=>"          "+x).join("\n")),"complete fixed preflight body appears in actual YAML");
need(W.emission_role_count===188&&W.emission_roles.length===188&&new Set(W.emission_roles.map(r=>r.role)).size===188&&new Set(W.emission_roles.map(r=>r.path)).size===188,"all188 unique complete role and path entries");
need(B.same(W.emission_roles.slice(0,oldW.emission_roles.length),oldW.emission_roles)&&oldW.emission_roles.length===82,"all82 original emission roles retained in order");
need(W.console_bytes===2097152&&newFns.emit_priority.includes('assert used<=E.LIMIT')&&newFns.emit_priority.includes('assert actual<=E.LIMIT'),"one unchanged2MiB complete-index-first budget");
need(newFns.emit_priority.includes('row["role"] == "common-profile-readback-gzip"')&&newFns.emit_priority.includes('row["mode"]="complete"'),"complete common gzip gets highest payload priority and remains honestly indexed if too large");
need(W.complete_shared_readback.index_only_does_not_establish_whole_evidence===true&&D.qualification.actual_CPython===false&&D.qualification.actual_ordinary_site_smoke===false,"no hosted or INDEX_ONLY qualification transfer");
need(W.required_complete_reader_roles.length===49&&new Set(W.required_complete_reader_roles).size===49&&W.required_complete_reader_roles.every(role=>W.emission_roles.some(row=>row.role===role)),"all49 required complete reader roles declared");
need(newFns.emit_workflow.includes('modes.get(role) != "complete"')&&newFns.emit_workflow.includes('need(missing == [], "successful workflow must emit every required whole reader proof and common body")'),"successful finite workflow cannot silently accept missing whole emitted reader bodies");
const gzipRaw=await whole(W.post_capture_consumers.gzip_reader);
const consoleRaw=await whole(W.post_capture_consumers.console_decoder);
need(W.post_capture_consumers.console_tag==="OWNED_LEAF"&&W.post_capture_consumers.requires_browser_stream_APIs===false,"whole ordinary console and no browser stream dependency");
need(!gzipRaw.includes("DecompressionStream")&&!gzipRaw.includes("TextDecoder")&&!gzipRaw.includes("ReadableStream")&&!gzipRaw.includes("Blob("),"self-contained fixed pure JS whole gzip decoder");
need(gzipRaw.includes("type===1||type===2")&&gzipRaw.includes("if(type===0)")&&gzipRaw.includes("gzip ISIZE")&&gzipRaw.includes("gzip CRC32")&&gzipRaw.includes('equalIdentity(H.identity(output),expected)'),"all deflate block forms, trailer and complete three-identity output checks");
need(gzipRaw.includes('alias.members.length===5')&&gzipRaw.includes('member.phase==="install"?3:2')&&gzipRaw.includes('equalIdentity(pin,alias.common_uncompressed_identity)'),"whole decoder binds original3+2 alias members");
const gzip=Function("return "+gzipRaw)()(H);
const hello=gzip.decodeGzip("H4sIAAAAAAACA8tIzcnJBwCGphA2BQAAAA==",H.identity("hello"));
need(B.same(H.identity(hello),H.identity("hello")),"fixed complete gzip literal-block sanity only; no numerical population added");
need(consoleRaw.startsWith("function decoderFactory(H)")&&consoleRaw.includes('same(got,head.identity)')&&consoleRaw.includes('if(kind==="INDEX_ONLY"){indexes.push(value);continue;}'),"original console decoder preserves whole-vs-index boundary");

return B.sorted({
 schema:"heptatorch.installed-profile-isolated.workflow-hosted-review.v1",
 status:"PASS_COMPLETE_STATIC_WORKFLOW_DERIVATION_ONLY",
 derivation:derivationPin,programs:D.programs.map(x=>({role:x.role,before:x.before,after:x.after,literals:x.edits.length})),
 input:D.input_route.after,counts:{checks:checks.length,whole_files:facts.length,whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),runtime_files:W.file_count,runtime_python:W.python_count,runtime_bytes:W.full_file_bytes,current_checkout:current.length,retained_checkout:W.retained_files.length,emission_roles:W.emission_role_count},
 complete_checks:checks,complete_files:facts,
 preserved_original_populations:{client_SOURCE:21,ordinary_examples:3},
 budget:W.deadline_scope,
 qualification:{actual_CPython:false,actual_ordinary_site_loader:false,actual_native:false,full_PyTorch:false,installed_runtime_fit_pending:true}
});
})
