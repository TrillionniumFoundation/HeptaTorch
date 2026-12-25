async function reviewMain4393TwoCold(IO,H) {
"use strict";
const FIXED_D={"path":"continuation/main_f32_current86_source_union_v1/cold-workflow-v1/complete-workflow-derivation.json","blob_sha":"ee006806210a4a89fcbd935a693a66930d91ab7e","bytes":501985,"sha256":"99dd983acbe5265ef823094dc499fd51f34b7e925675e13dc48bb1958b46b3f6"},parseDefs=(function pydefs(raw){const out={};const rows=[...raw.matchAll(/^(?:def ([A-Za-z_]\w*)\(|class [A-Za-z_]\w*|[A-Za-z_]\w*\s*=|if __name__\s*==)/gm)];for(let i=0;i<rows.length;i++)if(rows[i][1])out[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);return out;});
const checks=[],records=[],cache=new Map(),ids=new Map();
function ok(x,s){if(!x)throw Error(s);checks.push(s);}
function stable(v){return Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;}
function same(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b));}
function pin3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function id(s){if(!ids.has(s))ids.set(s,H.identity(s));return ids.get(s);}
function accept(p,v){const s=typeof v==="string"?v:v.raw;ok(typeof s==="string","whole UTF8 "+p.path);ok(same(id(s),pin3(p)),"whole three identities "+p.path);const k=p.path+"\0"+p.blob_sha;if(!cache.has(k)){cache.set(k,s);records.push({...p});}return s;}
async function read(p){const k=p.path+"\0"+p.blob_sha;return cache.has(k)?accept(p,cache.get(k)):accept(p,await IO.read(p));}
async function reads(ps){for(let n=0;n<ps.length;n+=8){const bs=ps.slice(n,n+8),rs=await Promise.allSettled(bs.map(p=>cache.has(p.path+"\0"+p.blob_sha)?Promise.resolve(cache.get(p.path+"\0"+p.blob_sha)):IO.read(p)));for(let i=0;i<bs.length;i++){if(rs[i].status!=="fulfilled")throw Error("whole read "+bs[i].path+": "+String(rs[i].reason));accept(bs[i],rs[i].value);}}}
function body(p){const s=cache.get(p.path+"\0"+p.blob_sha);ok(typeof s==="string","already whole-read "+p.path);return s;}
function rep(s,es,rev,label){for(const [i,e]of(rev?[...es].reverse():es).entries()){const a=rev?e.new:e.old,b=rev?e.old:e.new;ok(typeof a==="string"&&a.length>0&&typeof b==="string"&&b.length>0&&a!==b&&Number.isInteger(e.count)&&e.count>0,label+" complete distinct literal "+i);ok(s.split(a).length-1===e.count,label+" exact count "+i);s=s.split(a).join(b);}return s;}
function inc(s,vs,label){for(const v of vs)ok(s.includes(v),label+" "+v);}
function roster(ps,label){ok(Array.isArray(ps)&&ps.length>0,label+" list");ok(same(ps.map(p=>p.path),[...new Set(ps.map(p=>p.path))].sort()),label+" exact ordered paths");for(const p of ps)ok(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isInteger(p.bytes)&&p.bytes>=0,label+" fixed pin "+p.path);}
function subset(old,ps,label){const m=new Map(ps.map(p=>[p.path,p]));for(const p of old)ok(same(m.get(p.path),p),label+" "+p.path);}
function constant(s,n){const m=s.match(new RegExp("^"+n+" = (\\{[^\\n]+\\})$","m"));ok(!!m,"exact JSON constant "+n);return JSON.parse(m[1]);}
function codeOnly(s){let r="",i=0;while(i<s.length){const c=s[i];if(c==="#"){while(i<s.length&&s[i]!=="\n"){r+=" ";i++;}continue;}if(c==="'"||c==='"'){const d=s.slice(i,i+3)===c+c+c?c+c+c:c;r+=" ".repeat(d.length);i+=d.length;while(i<s.length){if(s[i]==="\\"){r+="  ";i+=2;continue;}if(s.slice(i,i+d.length)===d){r+=" ".repeat(d.length);i+=d.length;break;}r+=s[i]==="\n"?"\n":" ";i++;}continue;}r+=c;i++;}return r;}
function globals(s,label){const c=codeOnly(s),ds=[...c.matchAll(/^\s*def ([A-Za-z_]\w*)\(/gm)].map(m=>m[1]),allow=new Set([...ds,"all","any","dict","len","list","set","str","sum","sorted","next","getattr","type","int","range","enumerate","compile","exec","isinstance","hasattr","repr","bool","bytes","Path","ValueError","SystemExit","if","for","while","return","with","except"]),calls=[...new Set([...c.matchAll(/(?<![.\w])([A-Za-z_]\w*)\s*\(/g)].map(m=>m[1]))].sort();const keywords=new Set(["if","for","while","return","with","except","in","not","and","or","else"]);const actual=calls.filter(n=>!keywords.has(n));for(const n of actual)ok(allow.has(n),label+" explicit bare-call binding "+n);return actual;}
const D=JSON.parse(await read(FIXED_D));ok(D.schema==="heptatorch.main4393-two-cold.complete-workflow-derivation.v1","fixed derivation schema");
await reads([...Object.values(D.execution),D.component_derivation,...Object.values(D.fixed_sources),...D.exact_derivations.flatMap(x=>[x.before,x.after]),D.full_unchanged_parent_supervisor.before,D.full_unchanged_parent_supervisor.after,...Object.values(D.console.post_capture).filter(x=>x&&typeof x==="object"&&x.path)]);
const E=D.execution,W=JSON.parse(body(E.workflow_input)),I=JSON.parse(body(E.cold_input)),CD=JSON.parse(body(D.component_derivation));
ok(W.schema==="heptatorch.main4393-two-cold.workflow-input.v1"&&I.schema==="heptatorch.main4393-two-cold.input.v1","both complete new input schemas");
roster(W.files,"workflow244");roster(I.files,"cold239");
ok(W.files.length===W.file_count&&W.file_count===244&&W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes&&W.full_file_bytes===66770086,"complete244/66770086 census");
ok(W.python_count===29&&W.files.filter(p=>p.path.endsWith(".py")).length===29,"all29 complete Python inputs");
ok(I.file_count===239&&I.files.length===239&&I.python_count===25&&I.files.filter(p=>p.path.endsWith(".py")).length===25&&I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes&&I.full_file_bytes===66609920,"complete239/25/66609920 census");
ok(same(D.runtime.cold239,I.files)&&same(D.runtime.workflow244,W.files),"whole declared closures");
ok(same(CD.runtime.files,I.files)&&CD.runtime.count===239&&CD.runtime.bytes===66609920&&CD.runtime.python===25,"complete component census");
subset(I.files,W.files,"all239 original cold dependencies retained");
await reads(W.files);
const SI=JSON.parse(body(D.fixed_sources.source_input)),RI=JSON.parse(body(D.fixed_sources.recovery_input)),PI=JSON.parse(body(D.fixed_sources.retained_parent_input)),C=JSON.parse(body(D.fixed_sources.original_contract)),SD=JSON.parse(body(D.fixed_sources.derivation)),M=JSON.parse(body(D.fixed_sources.manifest));
subset(SI.files,I.files,"all227 source dependencies retained");ok(SI.files.length===227&&same(D.runtime.source227,SI.files),"exact source227 roster");
ok(same(W.retained_files,I.retained_files)&&same(I.retained_files,PI.retained_files)&&same(D.runtime.retained68,I.retained_files),"entire original retained68 roster");
ok(I.retained_files.length===68&&I.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b"&&I.retained_tree==="60bdafdc7482e1fbdfa37f2077446ba664e59023","original retained commit and tree");
await reads(I.retained_files);
ok(W.retained_commit===I.retained_commit&&W.retained_tree===I.retained_tree,"outer retained scope exact");
const Q=body(E.cold),F=body(E.workflow),PF=body(E.preflight),P=body(D.fixed_sources.utility),U=body(D.fixed_sources.source),R=body(D.fixed_sources.recovery),EM=body(E.emitter),O=body(E.parent_supervisor),S=body(D.fixed_sources.supervisor),Y=body(E.yaml),B=body(D.fixed_sources.builder);
const qf=parseDefs(Q),ff=parseDefs(F),pf=parseDefs(P),uf=parseDefs(U),rf=parseDefs(R),of=parseDefs(O),sf=parseDefs(S),bf=parseDefs(B);

ok(Q===D.full_new_cold_program.body&&F===D.full_new_workflow_program.body,"entire new programs bound");
for(const x of CD.function_routes){ok(x.before===pf[x.name]&&x.after+"\n"===qf[x.name],"whole before/after function and exact added1LF separator "+x.name);ok(rep(x.before,x.edits,false,x.name+" forward")===x.after,"full forward "+x.name);ok(rep(x.after,x.edits,true,x.name+" inverse")===x.before,"full inverse "+x.name);}
ok(CD.function_routes.length===2&&CD.function_routes[0].edits.length===15&&CD.function_routes[1].edits.length===7,"exact15+7 original reader routes");
for(const h of CD.original_utility_functions)ok(pf[h.name]===h.body&&same(id(h.body),h.identity),"unchanged complete original helper "+h.name);
ok(qf.elf_header===pf.elf_header&&qf.elf_header===CD.local_helper.complete_body,"original complete258B ELF helper locally bound");
const fix=CD.prepublication_interface_correction;ok(Q.split(fix.after).length-1===1,"one helper insertion boundary");const preQ=Q.replace(fix.after,fix.before);ok(same(id(preQ),pin3(fix.old_program))&&same(id(Q),pin3(fix.new_program)),"complete unbound draft inverse");ok(!preQ.includes("def elf_header")&&preQ.includes("        elf_header(A, image, 2 if name == \"link\" else 1)"),"exact original missing-global counterexample preserved");
for(const x of D.exact_derivations){const a=body(x.before),b=body(x.after);ok(rep(a,x.edits,false,x.name+" forward")===b,"entire forward "+x.name);ok(rep(b,x.edits,true,x.name+" inverse")===a,"entire inverse "+x.name);}
ok(body(D.full_unchanged_parent_supervisor.before)===O,"original real-context supervisor entire bytes unchanged");
ok(same(constant(Q,"UTILITY"),D.fixed_sources.utility)&&same(constant(Q,"SOURCE_PROGRAM"),D.fixed_sources.source)&&same(constant(Q,"SOURCE_INPUT"),D.fixed_sources.source_input)&&same(constant(Q,"RETAINED_PARENT_INPUT"),D.fixed_sources.retained_parent_input),"all worker initial source constants");
ok(same(constant(F,"UTILITY"),D.fixed_sources.utility)&&same(constant(F,"COLD"),E.cold)&&same(constant(F,"COLD_INPUT"),E.cold_input),"all controller initial source constants");
for(const [k,p]of Object.entries(W.programs))ok(W.files.some(v=>same(v,p)),"whole program role in runtime "+k);
for(const [k,p]of Object.entries(W.inputs))ok(W.files.some(v=>same(v,p)),"whole input role in runtime "+k);
ok(same(I.program,E.cold)&&same(I.source_program,D.fixed_sources.source)&&same(I.source_input,D.fixed_sources.source_input)&&same(I.main_recovery_program,D.fixed_sources.recovery)&&same(I.main_recovery_input,D.fixed_sources.recovery_input),"exact provider and worker roles");
ok(same(I.compiler,PI.compiler)&&same(I.compiler,C.compiler)&&same(I.linker,PI.linker)&&same(I.linker,C.linker),"original compiler/linker complete identities");
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
ok(same(I.limits,limits)&&same(PI.limits,limits)&&same(C.limits,limits)&&same(SI.limits,limits),"all original14 exact limits");
ok(Object.keys(M.runtime).length===5&&M.runtime.functions===4393&&M.runtime.blocks===44939&&M.runtime.instructions===209423&&M.units.length===64,"whole4393 manifest counters");
ok(same(SD.after_counts,{functions:4393,blocks:44939,instructions:209423,units:64,external_calls:24362})&&Object.keys(SD.source82_after).length===82,"whole source82 derivation");
ok(M.runtime.sha256===SD.after_runtime.sha256&&same(W.source_runtime,SD.after_runtime),"candidate runtime exact identity");
ok(new Set(M.units.map(u=>u.name)).size===64,"all64 unique ordered modules");
const unchanged={};for(const u of M.units){const path="tools/current_runtime/source/"+u.path,a=PI.original_source70[path],b=SD.source82_after[path];ok(!!b&&u.sha256===b.sha256,"whole unit descriptor "+u.name);if(a&&a.bytes===b.bytes&&a.sha256===b.sha256){ok(!!C.products[u.name+".o"],"original object "+u.name);unchanged[u.name]={source_path:path,source:b,object:C.products[u.name+".o"]};}}
ok(Object.keys(unchanged).length===25&&same(unchanged,I.unchanged_original_objects),"independent exact25 original whole-unit domains");
const originals=Object.fromEntries(CD.original_object_mapping.rows.map(({unit,...r})=>[unit,r]));ok(same(originals,unchanged),"complete component original object mapping");
ok(I.build_scope.functions===4393&&I.build_scope.units===64&&I.build_scope.external_calls===24362&&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65&&W.build_scope.original_whole_unit_objects===25,"64/65/68/25/24362 domains");
inc(qf.verify_cold,["B[\"limits\"], C[\"limits\"]","len(B[\"limits\"]) == 14","len(B[\"processes\"]) == 65","stdout_EOF","stderr_EOF","not p.get(\"timed_out\")","elf_header(A, image","C[\"products\"][name + \".o\"]","struct.pack(\"<3Q\", 64, 4, 0)","h[9] == 24","C[\"limits\"][\"stack_path_bytes\"]","source_report[\"external_call_sites\"]","len(products) == 68"],"actual complete ELF/build reader");
inc(qf.compare_builds,["== 25","== 68","== 64","== 24362","custody.read(Path(a[\"path\"]), a) == custody.read(Path(b[\"path\"]), b)"],"complete cross-build products");
const globalCalls={cold:globals(Q,"cold"),workflow:globals(F,"workflow")};
for(const n of [...new Set([...Q.matchAll(/\bA\.([A-Za-z_]\w*)/g)].map(m=>m[1]))].sort())ok(new RegExp("\\b"+n+"=").test(pf.api),"every actual P.api member "+n);
for(const n of [...new Set([...(Q+"\n"+F).matchAll(/\bP\.([A-Za-z_]\w*)\(/g)].map(m=>m[1]))].sort())ok(!!pf[n]||new RegExp("^class "+n+"[(:]","m").test(P),"every original module call bound "+n);
inc(qf.bootstrap,["dict(os.environ) == BASE3","sys.flags.no_site == 1","platform.machine() == \"x86_64\"","compile(body, str(path), \"exec\", dont_inherit=True, optimize=0)","root, R, SI, source_fact = U.bind","retained_root / \".git/HEAD\""],"strict cold bootstrap");
inc(uf.bind,["sys.flags.no_site == 1","return repository, R, I, input_fact"],"original SOURCE binding");
ok(/^def run_source\(repository, R, I, input_fact, recovery_output, output\):/.test(uf.run_source)&&/^def read_source\(repository, R, I, input_fact, recovery_output, output\):/.test(uf.read_source),"actual SOURCE six-position run/read API");
ok(/^def bind\(repository, input_path, input_sha256\):/.test(rf.bind)&&rf.bind.includes("return repository, I, fact"),"actual main recovery three-position binding");
inc(qf.source_state,["output / \"recovery\"","P.recovery_terminals(repository, PI, custody, output,","R.read_recovery(root, RI, recovery_fact, output / \"main-recovery\")","U.read_source(repository, R, SI, source_fact,","output / \"main-recovery\", output / \"source\")","value[\"source_summary\"]","value[\"main_client14\"]","value[\"current86_client14\"]"],"complete source/recovery readers and distinct clients");
inc(pf.recovery_terminals,["output / \"recovery\"","output / \"recovery/recovered\"","command, 900","RI[\"retained_restore_timeout_seconds\"]"],"unchanged retained topology");
inc(qf.commands,["(\"retained\", retained, 2040)","(\"main-recovery\", recovered, 600)","(\"source\", source + [\"--mode\", \"run\"], 600)","(\"source-read\", source + [\"--mode\", \"read\"], 600)","compiler, linker, output / label), 330)","P.builder_argv(interpreter, output / \"source/source82\""],"exact original phase deadlines");
inc(qf.run,["(output / \"recovery\").mkdir()","P.run_process(P.api(), custody, S, argv,","receipt[\"value\"][\"exit_code\"] == 0","receipt[\"value\"][\"stderr_bytes\"] == 0","P.put_report(output / \"REPORT.json\", value)","return read_complete(bound, output)","P.put_report(output / \"FAILURE.json\", failure)","raise"],"real supervision and primary failure retention");
inc(qf.read_complete,["result = calculate(bound, output)","raw == P.encode(result) and P.same(P.decode(raw), result)"],"whole independent report bytes recomputed");
inc(qf.output_tree,["64 << 20","1 << 30","P.inventory(output)","REPORT.json","FAILURE.json"],"original bounded complete output tree");

inc(ff.run_workflow,["for phase in (\"run\", \"read\"):","P.run_process(P.api(), custody, S, child_command(state, phase)","W[\"phase_seconds\"][phase]","complete_result(state, phase)","P.same(reports[0], reports[1])"],"independent stopped run/read");
inc(ff.supervise_workflow,["O.execute(argv, directory, 5700","P.stopped(P.api(), custody, O, directory, argv, 5700","returned[\"exit_code\"] == 0","value[\"status\"] == STATUS"],"original real-context outer supervision");
inc(sf.execute,["env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","start_new_session=True"],"original exactBASE3 child");
inc(of.execute,["env=source_parent_environment()","start_new_session=True","mirror_stdout=False"],"unchanged real-context parent");
inc(ff.setup,["context = {key: os.environ[key] for key in FIELDS}","GITHUB_REPOSITORY","GITHUB_JOB","RUNNER_OS","current-job.json",".git/HEAD","5700","135","97","2 << 20"],"strict actual job entry");
for(const k of W.actual_context.fields)ok(F.includes('"'+k+'"')&&PF.includes('"'+k+'"'),"actual field in both entries "+k);
ok(W.actual_context.fields.length===11&&W.actual_context.inner_environment.PATH==="os.defpath","all eleven real fields and separate child environment");
for(const [s,o,n]of[[F,W,"workflow"],[PF,W,"preflight"],[Q,I,"cold"]])for(const k of [...new Set([...s.matchAll(new RegExp("\\b"+(n==="cold"?"I":"W")+"\\[\"([^\"]+)\"\\]","g"))].map(m=>m[1]))])ok(Object.hasOwn(o,k),"complete top-level field contract "+n+"."+k);
inc(ff.seal_common_report,["gzip.compress(raw, compresslevel=9, mtime=0)","gzip.decompress(actual) == raw","original_file_retained=True"],"whole report lossless inverse");
inc(ff.emit_workflow,["P.stopped(P.api(), custody, O","retain_failed_tool(state)","stop_error","E.emit_complete_or_index","modes.get(role) == \"complete\"","W[\"required_success_whole_roles\"]","raise stop_error"],"complete evidence and failed stop cannot pass");
inc(ff.retain_failed_tool,["last_failed_original_process","item[\"name\"] + \".stderr\"","item[\"name\"] + \".o\"","P.put(target, body)"],"complete failing compiler streams");
ok(W.emission_roles.length===472&&new Set(W.emission_roles.map(r=>r.role)).size===472&&new Set(W.emission_roles.map(r=>r.path)).size===472,"all472 unique evidence roles and paths");
ok(W.priority_roles.every(r=>W.emission_roles.some(x=>x.role===r))&&W.required_success_whole_roles.length===15&&W.required_success_whole_roles.every(r=>W.priority_roles.includes(r)),"all priorities and fifteen required complete bodies");
ok(same(D.console.roles,W.emission_roles)&&same(D.console.required_success_whole_roles,W.required_success_whole_roles),"entire declared evidence list");
ok(W.console_bytes===2097152&&EM.includes("LIMIT=2*1024*1024")&&EM.includes("ROLE_PRIORITY.get(row[\"role\"]"),"single original2MiB emitter cap");
const steps=Y.slice(Y.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean);ok(steps.length===7,"exact seven actual steps");
const mins=[...Y.matchAll(/timeout-minutes: (\d+)/g)].map(m=>Number(m[1]));ok(same(mins,[135,10,10,1,5,97,5,5]),"whole job and step deadlines");
ok(mins.slice(1).reduce((n,x)=>n+x,0)===133&&W.budget.total_step_minutes===133,"all133 minutes below135 job");
ok(same(W.phase_seconds,{run:4800,read:600})&&W.controller_seconds===5700&&W.budget.run_phase_cap_sum_seconds===4500,"new enclosing deadlines explicit");
ok(2040+600+600+600+330+330===4500&&4500+300===4800&&4800+600+300===5700&&5790+30===97*60,"all original stages and cleanup margins");
ok(W.budget.outer_shell_timeout_seconds===5790&&W.budget.outer_shell_kill_after_seconds===30&&W.budget.actual_duration_pending===true,"no unobserved timing qualification");
const current=steps[0].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim()),expected=[...new Set(W.files.map(p=>p.path).concat([E.workflow_input.path,E.yaml.path]))].sort();
ok(current.length===246&&same(current,expected)&&same(current,D.runtime.current_checkout246),"whole246 current sparse closure");
const filters=Y.match(/    paths:\n([\s\S]*?)  workflow_dispatch:/)[1].trimEnd().split("\n").map(x=>x.trim().slice(3,-1));ok(same(filters,current),"exact all-runtime push path filter");
const retained=steps[1].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim());ok(retained.length===68&&same([...retained].sort(),W.retained_files.map(p=>p.path).sort()),"original full68 retained checkout");
const oldY=body(D.exact_derivations.find(x=>x.name==="yaml").before),oldSteps=oldY.slice(oldY.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean);
ok(steps[1]===oldSteps[1].replace(".operator-profile-retained",".main4393-source-cold-retained"),"whole retained step only local root changes");
const inline=Y.split("<<'MAIN4393_PREFLIGHT'\n")[1].split("          MAIN4393_PREFLIGHT\n")[0].split("\n").slice(0,-1).map(l=>l.slice(10)).join("\n")+"\n";
ok(inline===PF,"complete inline preflight equals fixed source");
ok(Y.split(W.programs.workflow.path+" --mode supervise").length===2&&Y.split(W.programs.workflow.path+" --mode emit").length===2,"exact controller modes");
ok(Y.split(E.workflow_input.sha256).length-1===3,"all three whole workflow SHA pins");
inc(Y,["timeout --signal=TERM --kill-after=30s 5790s","timeout --signal=TERM --kill-after=30s 270s","contents: read","cancel-in-progress: false","runs-on: ubuntu-24.04","/usr/bin/python3.12 -I -S -B","include-hidden-files: true","compression-level: 0"],"actual YAML");
ok(!Y.includes("continue-on-error")&&!Y.includes("skip ci")&&!Y.includes("secrets."),"no skipped gates or secret expansion");
ok(same(W.qualification,{actual_CPython:false,actual_cold_build:false,linked_HIA_image_executed:false,numerical_qualification:false,Torch_executed:false,public_client_merge_complete:false,default_profile_promoted:false,historical_qualification_transferred:false}),"all actual/default/qualification still false");
return {schema:"heptatorch.main4393-two-cold.complete-hosted-review.v1",status:"PASS_COMPLETE_STATIC_REPLAY_ONLY",derivation:FIXED_D,execution:E,checks:checks.length,complete_checks:checks,whole_inputs:records.length,whole_input_bytes:records.reduce((n,p)=>n+p.bytes,0),complete_whole_inputs:records,runtime:{workflow:244,python:29,bytes:66770086,cold:239,source:227,retained:68,checkout:246},build_scope:W.build_scope,budget:W.budget,global_call_bindings:globalCalls,all25_original_object_domains:unchanged,qualification:W.qualification,scope:"Complete source/manifest/call interface/dependency/original limit review only. No Python/HIA program or workflow executed; no numerical/protocol/memory population added; no qualification transferred."};
}
