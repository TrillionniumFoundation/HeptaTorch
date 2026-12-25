(async function reviewInstalledProfileIsolatedReader(IO,H){
"use strict";
const D_PIN={"path":"continuation/installed_profile_isolated_reader_v1/complete-derivation.json","blob_sha":"c4f1c0b6f1525ac122f9797085e672f5572ad4cf","bytes":131937,"sha256":"5d8cc2399f16a3b3839e7f28471f31fbab58ffacd4d0d3f5b6b848f8afd84a08"};
const I_PIN={"path":"continuation/installed_profile_isolated_reader_v1/runtime-input.json","blob_sha":"4f035aa13febdde9d7085a70f32aee93bca8943c","bytes":73155,"sha256":"e3802ffb0ddb99ed25fcd519cc81b3b1edfc589597a89a92b2ac76822fd34cee"};
const parseDefs=(function pydefs(raw){const out={};for(const m of raw.matchAll(/^def (\w+)\(/gm)){const tail=raw.slice(m.index+1),n=/^(?:def |class |if __name__|[A-Z][A-Z0-9_]*\s*(?:=|:))/m.exec(tail);out[m[1]]=raw.slice(m.index,n?m.index+1+n.index:raw.length);}return out;});
const helperFactory=(function powerSuccessorHelpers(H){
 const clone=x=>JSON.parse(JSON.stringify(x));
 const sorted=x=>Array.isArray(x)?x.map(sorted):(x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x);
 const encode=x=>JSON.stringify(sorted(x),null,2)+"\n";
 const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function literals(before,rows){let raw=before;const edits=[];for(const e of rows){if(!e.before||!e.after||e.before===e.after)throw Error("distinct complete literal");let count=raw.split(e.before).length-1;if(count!==1)throw Error("forward literal count "+(e.label||"")+" "+count);raw=raw.replace(e.before,e.after);edits.push({...e,count:1});}let inverse=raw;for(const e of [...edits].reverse()){let count=inverse.split(e.after).length-1;if(count!==1)throw Error("inverse literal count "+(e.label||"")+" "+count);inverse=inverse.replace(e.after,e.before);}if(inverse!==before)throw Error("whole source inverse");return{raw,edits};}
 function union(...groups){const by=new Map();for(const p of groups.flat()){if(Object.keys(p).sort().join(",")!=="blob_sha,bytes,path,sha256")throw Error("exact four fields "+p.path);if(by.has(p.path)&&!same(by.get(p.path),p))throw Error("conflicting full path "+p.path);by.set(p.path,clone(p));}return[...by.values()].sort((a,b)=>a.path.localeCompare(b.path,"en",{sensitivity:"variant"}));}
 function physicalSorted(rows){return[...rows].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
 return{clone,sorted,encode,same,id3,literals,union:(...a)=>physicalSorted(union(...a))};
});
const B=helperFactory(H), checks=[], whole=[], bodies=new Map();
function need(ok,message){if(!ok)throw Error(message);checks.push(message);}
function key(p){return p.path+"|"+p.blob_sha+"|"+p.sha256+"|"+p.bytes;}
function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
async function fetchRaw(p){
 const response=await IO.read(p);const raw=typeof response==="string"?response:response.raw;
 if(typeof raw!=="string"||!B.same(H.identity(raw),id3(p)))throw Error("whole pinned body "+p.path);
 return raw;
}
function record(p,raw){
 const k=key(p);if(bodies.has(k)){if(bodies.get(k)!==raw)throw Error("body drift");return;}
 bodies.set(k,raw);whole.push(p);need(B.same(H.identity(raw),id3(p)),"whole pinned "+p.path);
}
async function read(p){if(bodies.has(key(p)))return bodies.get(key(p));const raw=await fetchRaw(p);record(p,raw);return raw;}
function count(raw,literal){return raw.split(literal).length-1;}
const D=JSON.parse(await read(D_PIN)),I=JSON.parse(await read(I_PIN));
const oldI=JSON.parse(await read(D.old_factory_input));
need(D.schema==="heptatorch.installed-profile.isolated-reader.complete-derivation.v1","exact derivation schema");
need(I.schema==="heptatorch.installed-profile.isolated-reader.input.v1","exact runtime schema");
need(B.same(D.new_runtime_input,I_PIN),"complete derivation binds actual runtime");
for(let start=0;start<I.files.length;start+=8){
 const group=I.files.slice(start,start+8);
 const results=await Promise.allSettled(group.map(fetchRaw));
 for(let j=0;j<group.length;j++){
  if(results[j].status!=="fulfilled")throw results[j].reason;
  record(group[j],results[j].value);
 }
}
const roster=I.files.map(p=>p.path);
need(new Set(roster).size===roster.length,"all runtime paths unique");
need(I.file_count===I.files.length&&I.python_count===I.files.filter(p=>p.path.endsWith(".py")).length&&I.full_file_bytes===I.files.reduce((s,p)=>s+p.bytes,0),"complete runtime count/Python/byte totals");
for(const pin of oldI.files)need(I.files.some(p=>B.same(p,pin)),"original runtime retained "+pin.path);
need(B.same(I.retained,oldI.retained),"all original68 retained descriptors and totals");
need(B.same(I.producer,oldI.producer),"whole65b/e76 producer source71/client14/cold/44object/limits contract unchanged");
need(B.same(I.qualification,oldI.qualification),"all original qualification fields unchanged");
need(B.same(I.entry_contracts,oldI.entry_contracts),"all original public signatures and workload declarations unchanged");
need(B.same(I.complete_client14,oldI.complete_client14),"all14 original client identities unchanged");
for(const route of D.program_routes){
 const before=await read(route.before),after=await read(route.after);let forward=before;
 for(let n=0;n<route.edits.length;n++){
  const e=route.edits[n];need(e.count===1&&e.old.length>0&&e.new.length>0&&e.old!==e.new,"distinct complete "+route.role+" literal "+n);
  need(count(forward,e.old)===e.count,"exact forward "+route.role+" literal "+n);forward=forward.replace(e.old,e.new);
 }
 need(forward===after,"whole "+route.role+" forward exactly after");
 let inverse=after;
 for(let n=route.edits.length-1;n>=0;n--){
  const e=route.edits[n];need(count(inverse,e.new)===e.count,"exact reverse "+route.role+" literal "+n);inverse=inverse.replace(e.new,e.old);
 }
 need(inverse===before,"whole "+route.role+" inverse exactly original");
 const bd=parseDefs(before),ad=parseDefs(after);
 for(const row of route.unchanged_complete_functions)
  need(bd[row.name]===ad[row.name]&&B.same(H.identity(bd[row.name]),row.identity),"complete protected "+route.role+"."+row.name);
}
for(const row of D.identical_full_file_aliases)
 need((await read(row.before))===(await read(row.after))&&B.same(id3(row.before),id3(row.after)),"whole identical "+row.role);
const programs=I.programs;
const added=[...D.program_routes.map(r=>r.after),...D.identical_full_file_aliases.map(r=>r.after),D.added_program];
need(B.same(B.union(oldI.files,[D.old_factory_input],added),I.files),"exact old137 plus predecessor input and eight new files union");
const wrapper=await read(programs.wrapper),installer=await read(programs.installer),child=await read(programs.isolated_reader),supervisor=await read(programs.installed_supervisor),client=await read(programs.client);
const w=parseDefs(wrapper),h=parseDefs(child),inst=parseDefs(installer);
const programObject=JSON.parse(installer.match(/PROGRAMS = (\{[\s\S]*?\n\})/)[1]);
const installed={
 "__init__.py":programs.init,"_client.py":programs.client,"_profile.py":programs.wrapper,
 "_isolated_reader.py":programs.isolated_reader,"_supervisor.py":programs.installed_supervisor
};
need(B.same(programObject,installed),"installer exact five complete deployment programs");
const helperPin=JSON.parse(wrapper.match(/ISOLATED_READER = (\{[\s\S]*?\n\})/)[1]);
need(B.same(helperPin,programs.isolated_reader),"wrapper exact complete helper identity");
need(wrapper.includes('PACKAGE_FILES = ("__init__.py", "_client.py", "_profile.py", "_isolated_reader.py", "_supervisor.py")'),"exact installed and executing five-file roster");
need(w._installation.includes('set(program_pins) == set(PACKAGE_FILES)')&&w._installation.includes('_pinned(root / "heptatorch_integrated" / name, program_pins[name])'),"unchanged full executing and installed file validation");
need(h.read_full_profile.includes('S.execute(argv, supervisor_output, READ_SECONDS, cwd=repository,\n                             mirror_stderr=False)'),"original three-positional execute with real cwd and retained stderr");
need(h.read_full_profile.includes('P.stopped(\n            P.api(), custody, S, supervisor_output, argv, READ_SECONDS, returned,\n            (0, 1), empty_stderr=False)'),"original eight-positional full stopped reader before success gate");
need(h.read_full_profile.includes('returned["exit_code"] == 0 and returned["stderr_bytes"] == 0')&&h.read_full_profile.includes('returned["stdout_bytes"] == 0'),"child exit1 retained but never admitted successful");
need(h.read_full_profile.includes('["-I", "-S", "-B"')||h.read_full_profile.includes('"-I", "-S", "-B", *child_argv'),"real independent isolated child argv");
need(h.child.includes('P.read_profile(repository, input_path, INPUT["sha256"], profile_root,\n                                       profile=PROFILE)'),"original four-positional complete producer reader in child");
need(!h.read_full_profile.includes('P.read_profile(')&&!w._read_full_profile.includes('module.read_profile('),"ordinary site parent never invokes synchronous producer SOURCE");
need(h.child.indexOf('sys.flags.no_site == 1')<h.child.indexOf('P.read_profile(')&&h.child.includes('sys.flags.isolated == 1')&&h.child.includes('sys.flags.dont_write_bytecode == 1')&&h.child.includes('sys.flags.optimize == 0'),"actual child flag checks precede original SOURCE");
need(h.child.includes('dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}'),"actual exact BASE3 child environment");
need(!/sys\.flags\s*=|os\.environ\s*=|os\.environ\.(?:clear|update)\(/.test(child+wrapper),"no parent flags or environment impersonation");
need(supervisor.includes("start_new_session=True")&&supervisor.includes("row['ppid'] in alive or row['session'] in sessions"),"original outer tree follows real nested child sessions through live parents");
need(h.read_full_profile.includes("custody.stable()")&&h.read_full_profile.includes('whole(path)')&&h.read_full_profile.includes('write(output / "reader-proof.json", proof)'),"all normal input/stream/return custody and whole retained proof");
need(!child.includes("shutil.rmtree")&&!child.includes(".unlink("),"reader evidence is retained on success and failure");

need(I.isolated_reader_contract.unconsumed_internal_stdout_stderr_forbidden===true&&h.read_full_profile.includes('all(report["complete_internal_streams"][name]["bytes"] == 0'),"whole retained inner stdout and stderr cannot silently bypass original output gates");
need(count(h.child,"P.read_profile(")===1,"one full producer invocation per actual child");
need(count(w.open_profile,"_read_full_profile(")===2,"complete before and after public-context reads");
need(w.open_profile.indexOf("with open_checked_client(")<w.open_profile.indexOf("after, after_raw = _read_full_profile"),"post-context whole read follows original session cleanup and private client unload");
need(w.open_profile.includes('primary = error\n        raise')&&w.open_profile.includes('if primary is None:\n                raise')&&w.open_profile.includes('for note in getattr(retention, "__notes__", ()):'),"application exception remains primary and complete secondary evidence notes remain visible");
need(w.open_profile.startsWith("def open_profile(installation, *, profile=PROFILE):"),"public open signature unchanged");
need(client.includes('def session(self, *, timeout=120, trace_directory=None,')&&client.includes('expected_sha256=self._binary["sha256"]'),"original session signature and forced native SHA");
need(inst.install.includes('len(reader_evidence) == 3')&&count(inst.install,"api._read_full_profile(")===1&&count(inst.install,"package.open_profile(")===1,"installer initial read plus public entry/exit and complete three-proof sidecar");
need(h.complete_evidence.includes('decode(whole(Path(pin["path"]), pin))'),"evidence collector rechecks whole stored proof rather than cached bytes");
const constants={READER:I.producer.program,INPUT:I.producer.input,SUPERVISOR:id3(programs.installed_supervisor)};
for(const [name,pin]of Object.entries(constants)){
 const pattern=new RegExp(name+" = (\\{[\\s\\S]*?\\n\\})");
 const got=JSON.parse(child.match(pattern)[1]);
 need(B.same(got,pin),"exact child "+name+" constant");
}
const producer=await read(I.producer.program),pdefs=parseDefs(producer);
const stopEdge=D.invocation_edges.find(x=>x.callee==="65b stopped");
need(B.same(H.identity(pdefs.stopped),stopEdge.whole_body_identity),"entire original stopped acceptance body binding");
need(pdefs.stopped.includes('value["forced_cleanup"] is False')&&pdefs.stopped.includes('and not value.get("timed_out")')&&pdefs.stopped.includes('value["running_descendants_after_cleanup"] == []'),"full original rejection of cleanup, timeout and live descendants retained");
need(pdefs.read_profile.includes("source = read_source(")&&pdefs.read_profile.includes('for saved, label in zip(report["cold_builds"], STAGES):')&&pdefs.read_profile.includes('read_output_tree(custody, output, report["complete_output_tree"])'),"real reader retains full SOURCE, two cold and output tree checks");

need(I.deadline_scope.individual_reader_child_seconds===600&&child.includes("READ_SECONDS = 600"),"per-child original600 upper bound");
need(I.deadline_scope.original_smoke3_outer_seconds===600&&I.deadline_scope.original_installation_phase_seconds===600&&I.deadline_scope.original_source21_seconds===300,"original external smoke/install/SOURCE phase caps unchanged");
need(B.same(I.deadline_scope.supervisor_explicit_cleanup_waits_seconds,[10,10,10,1]),"original explicit drain and wait cleanup accounting");
need(I.deadline_scope.public_body_has_no_new_global_deadline===true&&I.isolated_reader_contract.with_body_global_deadline_added===false,"ordinary public with-body has no new global deadline");
need(I.deadline_scope.worst_case_two_reads_fit_original_smoke_600===false&&I.deadline_scope.worst_case_three_reads_fit_original_install_600===false,"no false worst-case deadline fit declaration");
need(I.deadline_scope.actual_existing_workload_timing_qualification==="pending"&&D.qualification.actual_deadline_fit_proven===false,"actual external budget fit remains pending");
need(!wrapper.includes("signal.alarm")&&!wrapper.includes("setitimer")&&!wrapper.includes("threading.Timer"),"no public-body timer added");
need(I.isolated_reader_contract.validation_child_builds_or_installs_profile===false&&!child.includes(".build_profile("),"reader does not start a new build");
need(D.contracts.existing_SOURCE_population===21&&D.contracts.existing_numerical_population===3&&D.contracts.new_protocol_memory_or_numerical_test_population===0,"only original21 and original3 workload declarations");
need(B.same(D.deadline_scope,I.deadline_scope),"complete runtime and derivation deadline contract identical");
need(D.qualification.actual_CPython_compile===false&&D.qualification.actual_site_enabled_public_context===false&&D.qualification.actual_smoke3===false&&D.qualification.actual_HIA_or_native_execution===false&&D.qualification.historical_qualification_transferred===false,"static review does not claim execution or transferred qualification");
need(D.qualification.existing_c743_workflow_changed===false,"frozen two-job workflow not changed");
return{
 schema:"heptatorch.installed-profile.isolated-reader.hosted-review.v1",
 status:"PASS_COMPLETE_HOSTED_DERIVATION_ONLY",
 checks:checks.length,checks_complete:checks,
 whole_logical_files:whole.length,whole_logical_bytes:whole.reduce((s,p)=>s+p.bytes,0),
 complete_whole_files:whole,derivation:D_PIN,runtime_input:I_PIN,
 runtime_count:I.file_count,runtime_python_count:I.python_count,runtime_bytes:I.full_file_bytes,
 protected_wrapper_functions:D.program_routes[0].unchanged_complete_functions,
 protected_installer_functions:D.program_routes[1].unchanged_complete_functions,
 original_CLIENT_supervisor_SOURCE21_smoke3_full_bytes_unchanged:true,
 complete_old137_and_retained68_preserved:true,
 request_and_real_child_stopped_interfaces_checked:true,
 ordinary_public_body_deadline_added:false,
 existing_workload_deadline_fit_proven:false,
 actual_CPython_compile:false,actual_site_enabled_public_open:false,actual_smoke3:false,
 actual_HIA_or_native_execution:false,historical_qualification_transferred:false,
 boundary:"Hosted complete source, interface and identity checks only. Existing21/3 actual execution and unchanged outer600 timing remain pending."
};
})