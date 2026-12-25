async function reviewObservingYaml(IO,H,options){
"use strict";
let checks=0;const groups={};let group="whole_inputs";
const need=(v,m)=>{checks++;groups[group]=(groups[group]||0)+1;if(!v)throw Error("Observer YAML limited peer: "+m);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const r=options.roles,bodies={},whole=[];
need(options.files.length===6&&new Set(options.files.map(p=>p.path)).size===6,"six distinct selected whole files");
for(const p of options.files){
 need(Number.isSafeInteger(p.bytes)&&p.bytes<=1048576,"small fixed whole read");
 const text=await IO.read(p),id=H.identity(text);
 for(const k of ["blob_sha","bytes","sha256"])need(id[k]===p[k],"whole "+k+" "+p.path);
 bodies[p.path]=text;whole.push({path:p.path,...id});
}
const raw=n=>bodies[r[n].path],D=JSON.parse(raw("derivation")),W=JSON.parse(raw("input"));
const yaml=raw("workflow"),old=raw("oldWorkflow"),outer=raw("outer"),pf=raw("preflight");
need(same(D.original,r.oldWorkflow)&&same(D.workflow,r.workflow)&&same(D.source_program,r.outer)&&same(D.source_preflight,r.preflight)&&same(D.input,r.input),"all exact D/W/PF/controller identities");
need(same(W.programs.workflow,r.outer)&&same(W.programs.preflight,r.preflight),"whole W execution identities");
group="eight_complete_inverse_groups";
need(D.changes.length===8,"eight complete replacements, not eight job steps");
need(same(D.changes.map(x=>x.name),["workflow name","distinct concurrency group","complete push roster","complete current sparse roster","whole pinned preflight body","shell input path","shell input SHA256","supervise and emit controller path"]),"exact allowed edit domains");
need(same(D.changes.map(x=>x.count),[1,1,1,1,1,3,3,2]),"exact occurrences of eight groups");
let x=old;const edits=[];
for(const change of D.changes){
 need(typeof change.before==="string"&&typeof change.after==="string"&&change.before.length>0&&change.after.length>0,"complete nonempty literal");
 need(x.split(change.before).length-1===change.count,"exact forward count "+change.name);
 x=x.split(change.before).join(change.after);
 edits.push({name:change.name,count:change.count,before:H.identity(change.before),after:H.identity(change.after)});
}
need(x===yaml,"whole YAML forward bytes");
for(const change of [...D.changes].reverse()){
 need(x.split(change.after).length-1===change.count,"exact inverse count "+change.name);
 x=x.split(change.after).join(change.before);
}
need(x===old&&same(H.identity(x),D.full_inverse),"whole YAML inverse bytes and all three identities");
group="literal_yaml_layout";
for(const [name,text] of [["old",old],["new",yaml]]){
 need(!text.includes("\r")&&!text.includes("\t")&&!text.includes("\0")&&text.endsWith("\n"),"plain LF indentation "+name);
 need(same([...text.matchAll(/^(on|permissions|concurrency|jobs):$/gm)].map(x=>x[1]),["on","permissions","concurrency","jobs"]),"single original top-level mapping keys "+name);
 need([...text.matchAll(/^    steps:$/gm)].length===1,"single job steps sequence "+name);
 need([...text.matchAll(/^  main4396-source-cold:$/gm)].length===1,"one exact original job "+name);
 need(text.includes("  workflow_dispatch: {}\npermissions:\n  contents: read\n"),"manual dispatch and contents-read permission "+name);
 need(text.includes("  cancel-in-progress: false\njobs:\n  main4396-source-cold:\n    runs-on: ubuntu-24.04\n    timeout-minutes: 227\n"),"uncancelled original Linux job bounds "+name);
 need(text.includes("    branches: [hia/continuation-20261215]\n"),"same explicit branch "+name);
}
need(yaml.startsWith("name: Exact main4396 observing SOURCE and two64-object cold builds\n"),"distinct explicit workflow title");
need(yaml.includes("  group: hia-main4396-observing-source-two-cold-${{ github.ref }}\n"),"distinct concurrency group");
function stepBlocks(text){
 const starts=[...text.matchAll(/^      - name: ([^\n]+)\n/gm)];
 need(starts.length===7,"seven original actual steps");
 return starts.map((m,i)=>({name:m[1],raw:text.slice(m.index,i+1<starts.length?starts[i+1].index:text.length)}));
}
const steps=stepBlocks(yaml),oldSteps=stepBlocks(old);
need(same(steps.map(s=>s.name),oldSteps.map(s=>s.name)),"all seven original step names/order");
function timeout(step){const m=step.raw.match(/^        timeout-minutes: ([0-9]+)$/m);need(m!==null,"one step timeout");need([...step.raw.matchAll(/^        timeout-minutes:/gm)].length===1,"unique step timeout");return Number(m[1]);}
need(same(steps.map(timeout),[10,10,1,5,189,5,5]),"all seven actual minute caps");
for(const n of [1,2,6])need(steps[n].raw===oldSteps[n].raw,"entire original unaffected step "+n);
function roster(step){
 const marker="          sparse-checkout: |\n",at=step.raw.indexOf(marker);need(at>=0&&step.raw.indexOf(marker,at+1)<0,"one literal sparse block");
 const text=step.raw.slice(at+marker.length),lines=text.split("\n");need(lines.pop()==="","sparse block final LF");
 const names=[];
 for(const line of lines){need(/^            [A-Za-z0-9_.\/-]+$/.test(line),"literal exact sparse path with12-space indentation");const name=line.slice(12);need(!name.startsWith("/")&&!name.split("/").includes(".."),"relative concrete sparse path");names.push(name);}
 need(new Set(names).size===names.length,"unique complete sparse roster");return names;
}
function pushRoster(text){
 const start=text.indexOf("    paths:\n"),end=text.indexOf("  workflow_dispatch: {}\n",start);
 need(start>=0&&end>start,"entire push path block");
 const textBlock=text.slice(start+"    paths:\n".length,end),lines=textBlock.split("\n");
 need(lines.pop()==="","push block final LF");
 return lines.map(line=>{const m=/^      - '([A-Za-z0-9_.\/-]+)'$/.exec(line);need(m!==null,"literal single-quoted concrete push path");need(!m[1].startsWith("/")&&!m[1].split("/").includes(".."),"safe exact push path");return m[1];});
}
const newCurrent=roster(steps[0]),oldCurrent=roster(oldSteps[0]),retained=roster(steps[1]),oldRetained=roster(oldSteps[1]);
const push=pushRoster(yaml),oldPush=pushRoster(old);
need(same(newCurrent,D.complete_rosters.new_current)&&same(oldCurrent,D.complete_rosters.old_current)&&same(retained,D.complete_rosters.retained),"all current/retained rosters independently extracted");
need(same(push,D.complete_rosters.new_push)&&same(oldPush,D.complete_rosters.old_push),"all push rosters independently extracted");
need(same(newCurrent,push)&&same(oldCurrent,oldPush)&&same(retained,oldRetained),"exact corresponding push/current and retained order");
const expected=[r.workflow.path,r.input.path,...W.files.map(p=>p.path)].sort();
need(newCurrent.length===444&&new Set(expected).size===444&&same(newCurrent,expected),"444 exact current=self+WI+all442 runtime");
need(oldCurrent.length===429&&retained.length===68,"old429/current444/retained68");
need(same([...retained].sort(),W.retained_files.map(p=>p.path).sort()),"complete retained declared paths");
need(W.retained_commit===D.retained_commit&&W.retained_tree===D.retained_tree,"same retained commit/tree");
need(steps[0].raw.includes("          ref: ${{ github.sha }}\n          path: .main4396-source-cold-current\n"),"real current SHA checkout");
need(steps[1].raw.includes("          ref: "+W.retained_commit+"\n          path: .main4396-source-cold-retained\n"),"exact original retained commit checkout");
for(const n of [0,1])for(const needle of ["uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","          persist-credentials: false\n","          fetch-depth: 1\n","          sparse-checkout-cone-mode: false\n"])need(steps[n].raw.includes(needle),"whole original checkout setting "+n+"/"+needle);
group="complete_shell_and_heredoc";
function script(step){
 const marker="        run: |\n",at=step.raw.indexOf(marker);need(at>=0&&step.raw.indexOf(marker,at+1)<0,"single literal run script");
 const lines=step.raw.slice(at+marker.length).split(/(?<=\n)/);
 return lines.map(line=>{need(line.trim()===""||line.startsWith("          "),"entire shell line has original YAML indentation");return line.startsWith("          ")?line.slice(10):line;}).join("");
}
const scope=script(steps[2]),pre=script(steps[3]),execute=script(steps[4]),emit=script(steps[5]);
const expectedScope='set -euo pipefail\nMAIN4396_COLD_SCOPE="$GITHUB_WORKSPACE/main4396-source-cold-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"\nmkdir -- "$MAIN4396_COLD_SCOPE"\nprintf \'MAIN4396_COLD_SCOPE=%s\\n\' "$MAIN4396_COLD_SCOPE" >> "$GITHUB_ENV"\n';
need(scope===expectedScope,"whole fresh scope script no substituted actual job fields");
for(const n of [3,4,5])need(steps[n].raw.includes("        working-directory: .main4396-source-cold-current\n        shell: bash\n        run: |\n"),"actual cwd and bash literal block "+n);
const marker="<<'MAIN4396_PREFLIGHT'\n",start=pre.indexOf(marker);
need(start>=0&&pre.indexOf(marker,start+1)<0,"one quoted heredoc prevents shell expansion");
const contentStart=start+marker.length,end=pre.indexOf("MAIN4396_PREFLIGHT\n",contentStart);
need(end>contentStart&&pre.indexOf("MAIN4396_PREFLIGHT\n",end+1)<0,"exact unindented terminator after YAML stripping");
const inline=pre.slice(contentStart,end);
need(inline===pf&&same(H.identity(inline),{blob_sha:r.preflight.blob_sha,bytes:r.preflight.bytes,sha256:r.preflight.sha256}),"entire inline preflight equals fixed whole program");
need(pf.includes('need(len(sys.argv) == 5, "ROOT INPUT SHA SCOPE required")'),"stdin child accepts exactly four positional inputs");
const sl=String.fromCharCode(92),Wpath=r.input.path,Wsha=r.input.sha256,Cpath=r.outer.path;
const prefix=[
 "set -uo pipefail","set +e",
 "timeout --signal=TERM --kill-after=30s 270s /usr/bin/python3.12 -I -S -B - "+sl,
 '  "$PWD" "$PWD/'+Wpath+'" "'+Wsha+'" "$MAIN4396_COLD_SCOPE" '+sl,
 '  > "$MAIN4396_COLD_SCOPE/preflight.stdout" 2> "$MAIN4396_COLD_SCOPE/preflight.stderr" '+marker.trimEnd()
].join("\n")+"\n";
const preSuffix="MAIN4396_PREFLIGHT\nstatus=$?\nprintf '%s\\n' \"$status\" > \"$MAIN4396_COLD_SCOPE/preflight.exit\"\nexit \"$status\"\n";
need(pre===prefix+pf+preSuffix,"complete preflight shell/argv/streams/status bytes");
function expectedController(mode,seconds,stderr){
 return ["set -uo pipefail","set +e",
 "timeout --signal=TERM --kill-after=30s "+seconds+"s /usr/bin/python3.12 -I -S -B "+sl,
 "  "+Cpath+" --mode "+mode+" "+sl,'  --repository "$PWD" '+sl,
 '  --input "$PWD/'+Wpath+'" '+sl,
 '  --input-sha256 "'+Wsha+'" --scope "$MAIN4396_COLD_SCOPE" '+sl,stderr,"status=$?",
 "printf '%s\\n' \"$status\" > \"$MAIN4396_COLD_SCOPE/"+(mode==="supervise"?"workflow":"emitter")+".exit\"",
 'exit "$status"'].join("\n")+"\n";
}
need(execute===expectedController("supervise",11252,'  > "$MAIN4396_COLD_SCOPE/workflow.stdout" 2> "$MAIN4396_COLD_SCOPE/workflow.stderr"'),"whole supervised shell command identity/flags/streams/exit");
need(emit===expectedController("emit",270,'  2> "$MAIN4396_COLD_SCOPE/emitter.stderr"'),"whole emitter shell command fixed input/single stdout channel");
need(steps[5].raw.includes("        if: ${{ always() && steps.current.outcome == 'success' && env.MAIN4396_COLD_SCOPE != '' }}\n"),"original always emission guard");
need(steps[6].raw.includes("        if: ${{ always() && env.MAIN4396_COLD_SCOPE != '' }}\n"),"original always full archive guard");
need(steps[6].raw.includes("uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"fixed original upload action");
for(const needle of ["          path: ${{ env.MAIN4396_COLD_SCOPE }}\n","          include-hidden-files: true\n","          if-no-files-found: error\n","          compression-level: 0\n","          retention-days: 30\n"])need(steps[6].raw.includes(needle),"complete original archive setting");
need(!execute.includes("cat ")&&!pre.slice(0,start).includes("cat ")&&!emit.includes("cat "),"no shell stream bypass of shared console");
need(!yaml.includes("        continue-on-error:")&&!yaml.includes("  env:\n"),"no newly overriding public job environment or continue-on-error");
group="existing_outer_interface_binding";
for(const needle of [
 'JOB = "main4396-source-cold"','CURRENT = ".main4396-source-cold-current"','RETAINED = ".main4396-source-cold-retained"',
 'context = {key: os.environ[key] for key in FIELDS}','context["GITHUB_ACTIONS"] == "true"','context["GITHUB_JOB"] == JOB',
 'repository == Path(context["GITHUB_WORKSPACE"]) / CURRENT','Path.cwd() == repository',
 '(JOB + "-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"])',
 'custody.read(repository / ".git/HEAD") == (context["GITHUB_SHA"] + "\\n").encode()',
 'P.same(P.decode(custody.read(scope / "current-job.json")), context)',
 'path == repository / PREFIX / "workflow-input.json"',
 'parser.add_argument("--mode", choices=("run", "supervise", "emit"), required=True)',
 'for name in ("repository", "input", "input-sha256", "scope"):'
])need(outer.includes(needle),"actual caller contract "+needle);
const fields=["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_SHA","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_WORKSPACE","RUNNER_OS","RUNNER_TEMP"];
const ft=outer.match(/FIELDS = \(([\s\S]*?)\)\nSTATUS/),pt=pf.match(/CONTEXT = \(([\s\S]*?)\)\nPREFIX/);
need(ft!==null&&pt!==null,"both whole environment tuples");
need(same([...ft[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]),fields)&&same([...pt[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]),fields)&&same(fields,D.actual_context.fields),"actual eleven fields equal in PF/controller/derivation");
need(pf.includes('save(scope / "current-job.json", context)'),"real preflight context creates actual current-job input");
need(!/GITHUB_[A-Z_]+\s*=/.test(scope+execute+emit)&&!/(?:env|export)\s+GITHUB_/.test(yaml),"no fabricated GitHub context");
need(W.job===D.job&&D.job==="main4396-source-cold"&&W.file_count===442&&W.python_count===77&&W.full_file_bytes===74821866,"explicit complete workflow descriptor census");
need(W.files.reduce((s,p)=>s+p.bytes,0)===W.full_file_bytes&&W.files.filter(p=>p.path.endsWith(".py")).length===77,"descriptor totals independently recomputed");
need(W.emission_roles.length===508&&W.priority_roles.length===181&&W.required_success_whole_roles.length===23&&same(D.roles,{all:508,priority:181,required_whole:23}),"exact original508/181/23");
need(W.console_bytes===2097152&&D.console_bytes===2097152,"single original2MiB limit");
need(outer.includes('require(E.LIMIT == W["console_bytes"] == 2 << 20')&&outer.includes('modes.get(role) == "complete" for role in W["required_success_whole_roles"]'),"same bounded emitter and required whole success gate");
group="unchanged_budget_arithmetic";
need(same(D.budgets,W.budget),"entire declared budget unchanged and bound");
need(same(W.phase_seconds,{read:600,run:10262})&&W.controller_seconds===11162,"original inner and parent deadlines");
need(outer.includes("O.execute(argv, directory, 11162")&&outer.includes("P.stopped(P.api(), custody, O, directory, argv, 11162")&&outer.includes('root_receipt.parent, saved["argv"], 11162'),"all original execute/stopped boundaries match");
const minutes=steps.map(timeout),sum=minutes.reduce((a,b)=>a+b,0);
need(sum===225&&sum===D.budgets.total_step_minutes&&W.job_minutes===227&&D.budgets.job_minutes===227,"225 nominal minutes inside227 job");
need(11252+30+58===189*60&&D.budgets.outer_shell_timeout_seconds===11252&&D.budgets.outer_shell_kill_after_seconds===30,"execution timeout+kill grace+58s remainder");
need(11252-11162===90&&11162-10262-600===300,"unchanged original caller and read margins");
need(270+30===5*60&&D.budgets.preflight_shell_seconds===270&&D.budgets.emission_shell_seconds===270,"original preflight/emission shell caps unchanged");
need(10262-9300-14*31===528&&W.budget.remaining_run_validation_io_margin_after_explicit_waits_seconds===528,"existing IO margin, not an observed duration");
need(W.budget.actual_duration_pending&&W.budget.actual_runtime_pending,"actual fit remains pending");
return {
 schema:"heptatorch.main4396-observer.workflow-activation.limited-independent-peer.v1",
 status:"PASS_SPECIFIED_STATIC_YAML_SHELL_INTERFACE_REVIEW_NO_DEFINITE_BLOCKER",
 checks,groups,whole_selected_inputs:whole,whole_selected_summary:{files:whole.length,bytes:whole.reduce((a,p)=>a+p.bytes,0)},
 targets:{workflow:r.workflow,original:r.oldWorkflow,derivation:r.derivation,controller:r.outer,preflight:r.preflight,input:r.input},
 derivation:{whole_forward_equal:true,whole_reverse_equal:true,edits},
 layout:{actual_steps:7,original_step_names:steps.map(x=>x.name),job:"main4396-source-cold",current:".main4396-source-cold-current",retained:".main4396-source-cold-retained",push_and_current_count:444,current_is_self_plus_input_plus_runtime442:true,retained_count:68,retained_commit:W.retained_commit,retained_tree:W.retained_tree,eleven_actual_context_fields:fields,preflight_entire_heredoc_identity:H.identity(inline)},
 budget:{step_minutes:minutes,total_step_minutes:225,job_minutes:227,execution_step_seconds:11340,timeout_seconds:11252,kill_after_seconds:30,remainder_seconds:58,controller_seconds:11162,run_seconds:10262,read_seconds:600,new_SOURCE_IO_margin_measured:false,actual_duration_pending:true},
 output:{roles:508,priorities:181,required_success_whole:23,console_bytes:2097152,original_stream_exit_and_always_archive_semantics_preserved:true},
 conclusion:"No definite new YAML/shell/CLI/context/roster/budget mismatch in the specified complete files. Eight exact full replacements invert to the original workflow. The quoted heredoc equals fixed preflight bytes; all three shell callers bind the same new WI SHA. This is static interface evidence only.",
 scope:{reviewer:"native_held_review",author_of_new_yaml:"root",reviewer_authored_related_gzip_donor_and_earlier_SOURCE_components:true,independent_scope:"root YAML and shell wiring relative to fixed already-reviewed outer; no new donor semantic independence claim",complete442_dependencies_read:false,retained68_bodies_read:false,Git_tree_lease_verified:false,big_common_decoded:false,CPython_or_shell_execution:false,Actions_log_or_artifact_GET:false,reference_write:false,workflow_dispatch:false,new_case_population:false,native_or_numeric_qualification:false,general_YAML_parser_execution:false,syntax_method:"Complete original byte inverse plus conservative fixed literal-mapping/list/block extraction and complete shell/heredoc reconstruction."}
};
}