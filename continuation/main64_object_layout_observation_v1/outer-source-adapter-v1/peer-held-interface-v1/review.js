async function reviewObserverOuterInterface(IO,H,options){
"use strict";
let checks=0;const sections={};let section="whole_inputs";
function need(value,message){checks++;sections[section]=(sections[section]||0)+1;if(!value)throw Error("Observer outer interface peer: "+message);}
function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
const encoded=v=>JSON.stringify(canonical(v),null,2)+"\n";
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const bodies={},read=[];need(new Set(options.files.map(p=>p.path)).size===options.files.length,"unique complete selected paths");
for(const p of options.files){need(Number.isSafeInteger(p.bytes)&&p.bytes<=1048576,"selected small whole file bound");const r=await IO.read(p),actual=H.identity(r);for(const k of ["blob_sha","bytes","sha256"])need(actual[k]===p[k],"complete "+k+" "+p.path);bodies[p.path]=r;read.push({path:p.path,...actual});}
const r=options.roles,raw=n=>bodies[r[n].path],json=n=>JSON.parse(raw(n));
const D=json("derivation"),W=json("input"),OW=json("oldInput"),QI=json("QI"),MI=json("MI"),READY=json("ready");
const code=raw("workflow"),pf=raw("preflight"),oldCode=raw("oldWorkflow"),oldPF=raw("oldPreflight"),q=raw("Q"),m=raw("M"),u=raw("utility"),s=raw("supervisor"),o=raw("parentSupervisor"),e=raw("emitter");
function has(body,needle,label){need(body.includes(needle),label);}
function topFunctions(text){
 const matches=[...text.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],result={};
 for(let i=0;i<matches.length;i++){
  const start=matches[i].index;let end=i+1<matches.length?matches[i+1].index:text.indexOf('\nif __name__',start);
  if(end<0)end=text.length;
  result[matches[i][1]]=text.slice(start,end).trimEnd()+"\n";
 }
 return result;
}
const f=topFunctions(code),of=topFunctions(oldCode),ff=topFunctions(pf),off=topFunctions(oldPF),qf=topFunctions(q),mf=topFunctions(m),uf=topFunctions(u);
section="complete_derivation";
const routes=[["controller",oldCode,code],["preflight",oldPF,pf]];
const inverse=[];
for(const [name,before,after] of routes){
 const route=D.programs[name];need(same(route.before,r[name==="controller"?"oldWorkflow":"oldPreflight"])&&same(route.after,r[name==="controller"?"workflow":"preflight"]),"exact program route "+name);
 need(route.literal_edits.length===(name==="controller"?16:3),"complete literal population "+name);
 let x=before;
 for(const edit of route.literal_edits){need(typeof edit.before==="string"&&typeof edit.after==="string"&&edit.count===1,"one fixed edit "+name+"/"+edit.name);need(x.split(edit.before).length===2,"unique complete forward "+name+"/"+edit.name);x=x.replace(edit.before,edit.after);}
 need(x===after,"entire forward bytes "+name);
 for(const edit of [...route.literal_edits].reverse()){need(x.split(edit.after).length===2,"unique complete reverse "+name+"/"+edit.name);x=x.replace(edit.after,edit.before);}
 need(x===before,"entire reverse bytes "+name);
 const bf=topFunctions(before),af=topFunctions(after);
 need(same(Object.keys(bf),Object.keys(af))&&same(Object.keys(af),route.complete_function_roster),"entire function roster "+name);
 const functionRows=[];
 for(const row of route.functions){
  need(typeof bf[row.name]==="string"&&typeof af[row.name]==="string","whole function available "+row.name);
  need((bf[row.name]===af[row.name])===row.whole_body_equal,"whole function unchanged declaration "+row.name);
  for(const [which,text] of [["before",before],["after",after]]){
   const start=text.indexOf("def "+row.name+"(");need(start>=0&&text.indexOf("def "+row.name+"(",start+1)<0,"one complete definition "+row.name);
   const all=[...text.slice(start).matchAll(/^(?:def [A-Za-z_]\w*\(|if __name__)/gm)].map(x=>x.index);
   const stop=all.find(n=>n>0);const span=text.slice(start,stop===undefined?text.length:start+stop);
   const chosen=span.slice(0,row[which].bytes);
   need(span.slice(row[which].bytes).trim()===""&&same(H.identity(chosen),row[which]),"complete original declared function body identity "+which+"/"+row.name);
  }
  functionRows.push({name:row.name,before:H.identity(bf[row.name]),after:H.identity(af[row.name]),complete_normalized_body_equal:bf[row.name]===af[row.name]});
 }
 inverse.push({route:name,edits:route.literal_edits.length,whole_forward:true,whole_reverse:true,complete_functions:functionRows});
}
need(same(Object.keys(f).filter(n=>f[n]!==of[n]),["setup","complete_result","run_workflow","supervise_workflow","retain_failed_tool"]),"five changed outer definitions only");
need(same(Object.keys(ff).filter(n=>ff[n]!==off[n]),["main"]),"one changed preflight definition only");
for(const n of ["require","identity","initial_read","module","child_command","seal_common_report","emit_workflow","main"])need(f[n]===of[n],"original full outer function retained "+n);
for(const n of ["need","identity","read_complete","decode","save"])need(ff[n]===off[n],"original full preflight function retained "+n);
need(same(D.input.before,r.oldInput)&&same(D.input.after,r.input),"whole W route identity");
need(encoded(OW)===raw("oldInput")&&encoded(W)===raw("input"),"both complete W canonical raw bytes");
const edits=D.input.whole_top_level_field_edits;
need(edits.length===9&&same(edits.map(v=>v.field),["build_driver_variant","file_count","files","full_file_bytes","inputs","post_capture","programs","python_count","schema"]),"nine explicit whole top-level changes");
let forward=JSON.parse(JSON.stringify(OW));
for(const edit of edits){
 need(Object.hasOwn(forward,edit.field)===edit.before_present,"old field presence "+edit.field);
 if(edit.before_present)need(same(forward[edit.field],edit.before),"complete old field "+edit.field);
 forward[edit.field]=edit.after;
}
need(encoded(forward)===raw("input"),"entire W forward bytes");
for(const edit of [...edits].reverse()){
 need(same(forward[edit.field],edit.after),"complete new field "+edit.field);
 if(edit.before_present)forward[edit.field]=edit.before;else delete forward[edit.field];
}
need(encoded(forward)===raw("oldInput"),"entire W reverse bytes");
section="closure_descriptors";
need(W.file_count===442&&W.python_count===77&&W.full_file_bytes===74821866,"exact successor descriptor census");
need(OW.file_count===427&&W.files.length===442&&QI.file_count===422&&MI.file_count===420,"fixed closure cardinalities");
need(same(W.files.map(p=>p.path),[...new Set(W.files.map(p=>p.path))].sort()),"sorted unique runtime paths");
need(W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes&&W.files.filter(p=>p.path.endsWith(".py")).length===77,"declared runtime bytes/Python census recomputed");
const wm=new Map(W.files.map(p=>[p.path,p])),om=new Map(OW.files.map(p=>[p.path,p]));
for(const p of W.files)need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=32*1048576,"every declared runtime fits original preflight whole-read bound "+p.path);
for(const p of OW.files)need(same(wm.get(p.path),p),"entire original427 descriptor retained "+p.path);
for(const p of QI.files)need(same(wm.get(p.path),p),"new complete Q closure descriptor retained "+p.path);
for(const p of MI.files)need(same(wm.get(p.path),p),"materializer closure descriptor retained "+p.path);
const added=W.files.filter(p=>!om.has(p.path));
need(added.length===15&&same(added,D.runtime.added),"exact fifteen descriptor additions");
const expectedUnion=new Map();
for(const p of [...OW.files,...QI.files,r.QI,r.workflow,r.preflight,r.emitter,W.post_capture.console_decoder,W.post_capture.gzip_decoder,W.post_capture.strict_integer_codec]){
 need(!expectedUnion.has(p.path)||same(expectedUnion.get(p.path),p),"one identity in independently derived outer union "+p.path);
 expectedUnion.set(p.path,p);
}
need(same(W.files,[...expectedUnion.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0)),"complete runtime union independently rebuilt");
need(D.runtime.complete_union==="original W.files + observing Q input.files + observing Q input + current controller/preflight + fixed gzip emitter + all3 complete decoder dependencies","D describes exact checked union");
for(const [name,pin] of Object.entries(W.programs))need(same(wm.get(pin.path),pin),"all direct program pins included "+name);
for(const [name,pin] of Object.entries(W.inputs))need(same(wm.get(pin.path),pin),"all direct input pins included "+name);
for(const name of ["supervisor","parent_supervisor","utilities"])need(same(W.programs[name],OW.programs[name]),"old supervisor utility identity "+name);
need(same(W.programs.cold,r.Q)&&same(W.inputs.cold,r.QI)&&same(W.programs.workflow,r.workflow)&&same(W.programs.preflight,r.preflight)&&same(W.programs.emitter,r.emitter),"new executable bindings whole");
need(same(QI.materializer,r.M)&&same(QI.materializer_input,r.MI),"provider dependency whole");
for(const value of [OW,QI,MI]){
 need(same(W.retained_files,value.retained_files)&&W.retained_commit===value.retained_commit&&W.retained_tree===value.retained_tree,"complete retained68 binding preserved");
}
need(W.retained_files.length===68,"original68 roster");
need(Object.keys(QI.limits).length===14&&same(QI.limits,MI.original14_limits)&&same(QI.limits,D.original14_limits),"all fourteen original limits");
section="actual_context_and_cli";
const constants=[
 ['JOB = "main4396-source-cold"',code],['CURRENT = ".main4396-source-cold-current"',code],['RETAINED = ".main4396-source-cold-retained"',code],
 ['SOURCE_PROFILE = "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1"',code],
 ['DRIVER_VARIANT = "main64-object-layout-observation-v1"',code]];
for(const [needle,text] of constants)has(text,needle,"explicit stable actual context constant");
for(const name of ["COLD","COLD_INPUT","UTILITY"]){const match=code.match(new RegExp("^"+name+" = (\\{[^\\n]+\\})","m"));need(match!==null,"complete direct pin literal "+name);const expected={COLD:r.Q,COLD_INPUT:r.QI,UTILITY:r.utility}[name];need(same(JSON.parse(match[1]),expected),"exact direct pin dictionary "+name);}
const fields=["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_SHA","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_WORKSPACE","RUNNER_OS","RUNNER_TEMP"];
const match=code.match(/FIELDS = \(([\s\S]*?)\)\nSTATUS/);need(match!==null,"entire actual context tuple");
need(same([...match[1].matchAll(/"([^"]+)"/g)].map(m=>m[1]),fields)&&same(D.actual_context.fields,fields),"all actual eleven fields");
for(const needle of [
 'sys.version_info[:2] == (3, 12)','sys.implementation.name == "cpython"','sys.flags.isolated == 1','sys.flags.no_site == 1','sys.dont_write_bytecode','sys.flags.optimize == 0',
 'context = {key: os.environ[key] for key in FIELDS}','context["GITHUB_JOB"] == JOB','Path.cwd() == repository','platform.machine() == "x86_64"',
 'custody.read(repository / ".git/HEAD") == (context["GITHUB_SHA"] + "\\n").encode()',
 'P.same(P.decode(custody.read(scope / "current-job.json")), context)',
 'retained = Path(context["GITHUB_WORKSPACE"]) / RETAINED',
 'custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\\n").encode()'])
 has(f.setup,needle,"original real setup guard "+needle);
has(f.setup,'path == repository / PREFIX / "workflow-input.json"',"strict new W physical path");
has(ff.main,'repository / PREFIX / "workflow-input.json"',"strict new preflight physical path");
has(ff.main,'W["build_driver_variant"] == "main64-object-layout-observation-v1"',"preflight observer variant");
has(f.setup,'W["build_driver_variant"] == DRIVER_VARIANT',"controller observer variant");
has(f.child_command,'[interpreter, "-I", "-S", "-B", str(repository / COLD["path"])]'.slice(0,-1),"real isolated Q process");
for(const name of ["repository","input","input-sha256","retained-root","output"]){has(f.child_command,'"--'+name+'"',"child CLI "+name);has(qf.main,'"'+name+'"',"Q accepted CLI "+name);}
has(qf.main,'choices=("run", "read")',"original Q modes");
has(qf.main,'bound = bootstrap(args.repository, args.input, args.input_sha256, args.retained_root)',"Q four bootstrap positions");
has(qf.main,'(run if args.mode == "run" else read_complete)(bound, output)',"Q run/read dispatch");
has(f.main,'choices=("run", "supervise", "emit")',"outer three modes");
has(f.main,'state = setup(args.repository, args.input, args.input_sha256, args.scope)',"outer four setup positions");
has(f.supervise_workflow,'O.execute(argv, directory, 11162, cwd=repository,\n                             mirror_stderr=False, mirror_stdout=False)',"original parent execute full parameters");
has(o,'env=source_parent_environment()',"real public current context parent environment");
has(o,'return dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **selected)',"only original BASE3 plus actual public fields");
has(s,"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","original inner BASE3 unchanged");
need(!code.includes("os.environ[")||code.includes("context = {key: os.environ[key] for key in FIELDS}"),"context collected without replacement");
need(!/os\.environ\[[^\n]+\]\s*=/.test(code)&&!code.includes("os.environ.update("),"no manufactured environment or producer job");
section="complete_report_interfaces";
has(qf.main,'status=result["status"], report=result["report"]',"Q small stdout exact identity shape");
has(qf.main,'functions=4396, units=64, products_per_build=68, numerical_qualification=False',"Q stdout metrics");
has(qf.read_complete,'return dict(status=READ_STATUS, report=dict(path=str(output / "REPORT.json"), **P.identity(raw)),',"Q stopped report flat original identity");
has(q,'READ_STATUS = "PASS_COMPLETE_STOPPED_MAIN4396_OBSERVING_TWO_COLD_READBACK"',"matching read status");
has(q,'STATUS = "PASS_COMPLETE_MAIN4396_OBSERVING_SOURCE_AND_TWO_COLD_ONLY"',"matching whole status");
has(qf.calculate,'schema="heptatorch.main4396-observing-two-cold.report.v1", status=STATUS',"matching whole schema");
has(qf.calculate,'profile=PROFILE, source=source, terminals=terminal_rows, builds=builds',"report embeds complete separate source");
for(const key of ["functions","blocks","instructions","units","tools_per_build","products_per_build","original_unchanged_objects","actual_external_relocations_per_build","all68_products_equal","all14_limits","retained68_complete","cold_build_executed","linked_HIA_image_executed","public_client_merge_complete","numerical_qualification","Torch_executed","historical_qualification_transferred"]){
 has(f.complete_result,'value["'+key+'"]',"outer full report field "+key);
 has(qf.calculate,key+"=","actual producer return field "+key);
}
for(const needle of ['functions=4396, blocks=44831, instructions=208993, units=64','tools_per_build=65, products_per_build=68, original_unchanged_objects=25','actual_external_relocations_per_build=24247','all14_limits=I["limits"]','linked_HIA_image_executed=False','numerical_qualification=False','Torch_executed=False','historical_qualification_transferred=False'])
 has(qf.calculate,needle,"exact actual producer field values");
has(f.complete_result,'row["report"]["path"] == str(path)',"strict same physical cold report");
has(f.complete_result,'complete = custody.read(path, row["report"], 64 << 20)',"entire exact report raw read");
has(qf.read_complete,'raw == P.encode(result) and P.same(P.decode(raw), result)',"upstream full stopped report recomputation preserved");
for(const key of ["original_SOURCE_state","observing_SOURCE_admission","source_root","source82","complete_merged_client14","original_object_names"]){
 has(qf.source_state,key+"=","actual Q source field "+key);
 has(f.complete_result,'source["'+key+'"]',"outer Q source field "+key);
}
has(qf.source_state,'admission = M.read_source(*binding, output, output / "observing-source")',"independent M read in new Q source_state");
has(mf.read_source,'report=dict(fact=custody.files[str(output / REPORT)], value=value)',"actual nested physical admission fact/value");
has(f.complete_result,'admission["report"]["fact"]["identity"]',"outer uses nested identity, not entire physical fact");
has(f.complete_result,'P.same(custody.files[str(admission_path)], admission["report"]["fact"])',"complete physical fact separately compared");
has(u,'fact = dict(path=str(path), identity=actual, stat=fields(after))',"actual original Custody fact shape");
has(u,'actual = identity(raw)',"Custody physical whole identity");
has(f.complete_result,'admission_raw == P.encode(admission_value)',"whole canonical admission raw equality");
has(f.complete_result,'P.same(P.decode(admission_raw), admission_value)',"whole admission parsed equality");
for(const needle of [
 'source["source_root"] == admission["source_root"]','str(scope / "build/observing-source/source82")','str(scope / "build/conv/client14")',
 'P.same(source["original_SOURCE_state"], admission["original_source_state"])',
 'P.same(source["source82"], materializer_input["source82_after"])',
 'materializer_input["source82_before"]','materializer_input["client14"]',
 'admission_value["original_source_root"] == str(scope / "build/conv/source82")',
 'admission_value["observing_source_root"] == str(scope / "build/observing-source/source82")',
 'P.same(admission_value["original14_limits"], I["limits"])'])
 has(f.complete_result,needle,"explicit source-domain binding");
for(const key of ["source_only","compiler_executed","linker_executed","native_executed","Torch_executed","numerical_qualification","compatibility_qualification","qualification_transferred","original_Q_modified"]){
 has(mf.read_source,key+"=","actual M boundary field "+key);has(f.complete_result,'admission["'+key+'"]',"outer independent boundary gate "+key);
}
need(Object.keys(MI.source82_before).length===82&&Object.keys(MI.source82_after).length===82&&Object.keys(MI.client14).length===14,"all SOURCE/client descriptor domains");
need(same(Object.keys(MI.source82_before),Object.keys(MI.source82_after)),"same source82 path domain");
need(same(Object.keys(MI.source82_before).filter(n=>!same(MI.source82_before[n],MI.source82_after[n])),["tools/current_runtime/build.py"]),"only observing builder descriptor differs");
for(const needle of ['M.run_source(*binding, output, output / "observing-source")','M.read_source(*binding, output, output / "observing-source")','P.same(admitted, independently_read)'])
 has(qf.run,needle,"complete admission before cold");
need(qf.run.indexOf('M.run_source(')<qf.run.indexOf('(output / label).mkdir()')&&qf.run.indexOf('M.read_source(')<qf.run.indexOf('(output / label).mkdir()'),"both complete admission calls precede first cold directory");
section="stops_failure_and_emission";
has(f.run_workflow,'for phase in ("run", "read"):',"original run/read order");
has(f.run_workflow,'W["phase_seconds"][phase],\n                repository, {0,1}, False)',"exact original inner supervisor signature");
has(f.run_workflow,'observed["value"]["exit_code"] == 0',"original strict child success");
has(f.run_workflow,'observed["value"]["stderr_bytes"] == 0',"original full stderr success");
has(f.run_workflow,'P.same(reports[0], reports[1])',"both complete stopped results equal");
has(f.supervise_workflow,'P.stopped(P.api(), custody, O, directory, argv, 11162,\n                             returned, {0,1}, False)',"exact parent execute/stopped timeout match");
has(f.emit_workflow,'P.stopped(P.api(), custody, O, root_receipt.parent, saved["argv"], 11162,',"same stopped deadline before emission");
for(const n of ["run_process","stopped"]){
 const body=uf[n];for(const needle of ['stdout_EOF','stderr_EOF','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup','tracked_processes'])has(body,needle,"original complete stop predicate "+n+"/"+needle);
}
has(uf.stopped,'exact-PID-starttime-and-pidfd-signals',"actual original stopped incarnation method");
has(uf.stopped,'now["start_ticks"] != row["start_ticks"] or now["state"] in ("Z", "X")',"actual original exact incarnation stopped check");
has(f.retain_failed_tool,'for name in ("SOURCE-ADMISSION.json", "FAILURE.json"):',"two complete observing evidence names");
has(f.retain_failed_tool,'state="MISSING", qualification=False',"missing remains explicit");
has(f.retain_failed_tool,'raw = custody.read(path, limit=64 << 20)',"complete failure/admission raw read");
has(f.retain_failed_tool,'raw == P.encode(value)',"whole canonical failure value");
has(f.retain_failed_tool,'identity=P.identity(raw)',"separate original evidence identity");
has(f.retain_failed_tool,'row["value"] = value',"entire failure/admission body in existing failed role");
has(f.retain_failed_tool,'if completed and name == "SOURCE-ADMISSION.json":',"only success embeds already present admission");
has(f.retain_failed_tool,'row["complete_value_in_successful_cold_report"] = True',"successful common report holds admission");
has(f.retain_failed_tool,'original_file_retained=True',"original physical file retained");
has(f.emit_workflow,'if stop_error is not None:\n        raise stop_error',"original stop failure preserved");
has(f.emit_workflow,'if success and stop_error is None:\n        seal_common_report(state)',"common success sealing only after stop");
has(f.emit_workflow,'modes.get(role) == "complete" for role in W["required_success_whole_roles"]',"no required INDEX acceptance");
has(f.emit_workflow,'E.ROLE_PRIORITY = {name:index for index,name in enumerate(W["priority_roles"])}',"exact original priority application");
has(f.emit_workflow,'E.emit_complete_or_index(scope, roles, sys.stdout.buffer)',"same bounded emission channel");
for(const key of ["emission_roles","priority_roles","required_success_whole_roles"]){need(same(W[key],OW[key]),"complete original ordered roster "+key);}
need(W.emission_roles.length===508&&W.priority_roles.length===181&&W.required_success_whole_roles.length===23,"original508/181/23");
const roleNames=W.emission_roles.map(x=>x.role);need(new Set(roleNames).size===508,"unique roles");
for(const role of [...W.priority_roles,...W.required_success_whole_roles])need(roleNames.includes(role),"priority/required names actual emitted role "+role);
need(W.emission_roles.some(x=>x.role==="failed-tool-retention-json"&&x.path==="failed-tool-retention.json"),"failure body uses existing role");
has(e,'PREFIX="OWNED_LEAF"',"same original channel");
has(e,'LIMIT=2*1024*1024',"original buffering and packet bound");
has(e,'blocks=[] if before.st_size<=LIMIT else None',"unchanged per-file buffer eligibility");
has(e,'complete=whole_file_packets(role,raw,fact["identity"])',"real full-file gzip helper call");
has(e,'encoding="gzip", encoded_identity=compressed_identity',"encoded identity distinct from original");
has(e,'need(observed == identity, "complete original bytes and original three identities")',"original3ID before encoding");
has(e,'gzip.decompress(compressed) == raw',"entire raw inverse");
has(e,'if len(candidate) < len(original):',"only smaller complete packet selected");
has(e,'used=sum(len(row["index"]) for row in entries)',"every original complete index reserved");
has(e,'assert used<=LIMIT',"same aggregate cap");
has(e,'assert actual<=LIMIT',"every output packet cumulative bound");
has(e,'assert actual==used',"final byte count equality");
has(e,'complete_file_fact=row["fact"]',"original physical full-file fact in emission record");
need(Object.hasOwn(W.post_capture,"console_decoder")&&Object.hasOwn(W.post_capture,"gzip_decoder")&&Object.hasOwn(W.post_capture,"strict_integer_codec"),"fixed post-capture full decoders declared");
for(const k of ["console_decoder","gzip_decoder","strict_integer_codec"])need(same(wm.get(W.post_capture[k].path),W.post_capture[k]),"fixed decoder descriptor in closure "+k);
need(!f.emit_workflow.includes("E.main")&&!f.emit_workflow.includes("E.controls"),"outer only calls existing emitter API, no donor CLI/control population");
section="budget_and_role_boundary";
need(same(W.budget,OW.budget)&&same(W.budget,D.budgets)&&same(W.phase_seconds,OW.phase_seconds),"complete old budget values unchanged");
need(same(W.phase_seconds,{run:10262,read:600})&&W.controller_seconds===11162&&W.execution_step_minutes===189&&W.job_minutes===227&&W.console_bytes===2097152,"fixed outer numeric limits");
const B=W.budget;
need(B.run_phase_cap_sum_seconds===9300&&B.phase_count===14&&B.explicit_supervisor_wait_seconds_per_phase_conservative===31,"old inner budget facts");
need(14*31===B.explicit_supervisor_wait_seconds_all_phases_conservative&&10262-9300-434===528&&B.remaining_run_validation_io_margin_after_explicit_waits_seconds===528,"unmeasured validation/IO margin arithmetic");
need(10262+600===10862&&11162-10862===300,"original parent margin");
need(B.outer_shell_timeout_seconds===11252&&B.outer_shell_kill_after_seconds===30&&11252+30<189*60,"old shell-plus-grace inside original step");
need(B.step_minutes.reduce((a,b)=>a+b,0)===225&&225<227,"old nominal step/job accounting only");
need(B.actual_runtime_pending===true&&B.actual_duration_pending===true&&D.boundaries.actual_budget_fit_pending===true,"no claim that new full reads have measured fit");
need(D.boundaries.new_active_yaml===false&&D.boundaries.new_inactive_yaml===false,"no new YAML component");
need(READY.publication.active_workflow_created===false&&READY.publication.inactive_yaml_created===false&&READY.publication.dispatch_created===false&&READY.publication.refs_written===false,"inactive publication contract");
need(READY.publication.payload.every(p=>!p.path.startsWith(".github/")),"payload contains no active YAML");
need(same(READY.program,r.workflow)&&same(READY.preflight,r.preflight)&&same(READY.input,r.input),"final READY exact execution pins");
need(same(READY.derivation,r.derivation)||same(READY.complete_derivation,r.derivation),"final READY whole D binding");
need(READY.publication.current_runtime_plus_input_paths===443&&READY.publication.current_existing===440&&READY.publication.new_runtime_plus_input_paths===3,"published path census is descriptive and separate from whole-body review");
const semanticFindings=[
 {area:"positive CLI and context",conclusion:"No definite mismatch found in the examined outer setup/child/parent entry interfaces. Current real GitHub context and detached checkout remain in the parent; Q receives original BASE3 and -I-S-B. No old producer job is manufactured."},
 {area:"SOURCE admission shape",conclusion:"The outer reads Q's stopped flat REPORT identity, then independently reads M's nested report.fact.identity, separately compares the full physical fact, and checks complete raw/value equality. Frozen conv/source82 and observing-source/source82 remain distinct; final client14 and original25-object names are crossbound."},
 {area:"success and failure retention",conclusion:"Complete SOURCE-ADMISSION and FAILURE values retain original identity and files in the existing failed-tool role, while successful admission already occurs in the common cold report. Original stop, stderr, full report equality,508 roles/181 priority/23 required whole roles and2MiB failure gates remain."},
 {area:"runtime and budget",conclusion:"442 runtime descriptors preserve all427 originals and the fixed Q/M inputs. This peer reads only the listed small programs, inputs and derivation, not all442 bodies or retained68 bodies. All original deadlines are byte/value preserved. New admission/full-custody work consumes existing unmeasured validation/IO margins; successful fit and compressed required-file fit remain pending."}
];
return {
 schema:"heptatorch.main64-observer-outer.limited-independent-interface-peer.v1",
 status:"PASS_SPECIFIED_SOURCE_INTERFACE_REVIEW_NO_DEFINITE_BLOCKER",
 checks,sections,whole_selected_inputs:read,whole_selected_summary:{files:read.length,bytes:read.reduce((a,p)=>a+p.bytes,0)},
 execution:{workflow:r.workflow,preflight:r.preflight,input:r.input,derivation:r.derivation,ready:r.ready},
 whole_program_derivation:inverse,whole_input_derivation:{edits:9,forward_bytes_equal:true,inverse_bytes_equal:true},
 runtime_descriptor_census:{files:442,python:77,bytes:74821866,original_preserved:427,added:15,retained:68,current_plus_input:443,new_payload_paths:3},
 emission:{roles:508,priorities:181,required_success_whole:23,console_and_raw_buffer_bytes:2097152,all_three_rosters_whole_equal:true,new_console_channel:false},
 budgets:{run:10262,read:600,parent:11162,original_step_minutes:189,original_job_minutes:227,old_steps_sum_minutes:225,remaining_run_validation_io_seconds:528,actual_duration_pending:true,compressed_required_evidence_fit_pending:true},
 findings:semanticFindings,
 authorship:{this_outer_candidate_authored_by:"source33_branch_recovery",this_review_by:"native_held_review",reviewer_authored_related_gzip_donor_and_prior_SOURCE_components:true,independent_scope:"new outer ordinary Python wiring and complete literal/input derivation only; not independent authorship review of donor gzip or prior SOURCE semantics"},
 boundaries:{CPython_executed:false,source_chain_executed:false,compiler_or_linker_executed:false,native_executed:false,Torch_executed:false,new_cases_or_protocol_or_memory_tests:false,Actions_log_or_artifact_GET:false,reference_updates:false,active_or_inactive_YAML_created:false,whole442_source_body_review:false,retained68_whole_body_review:false,Git_tree_path_lease_replayed:false,author_large_or_original_review_replayed:false,no_index_only_body_reconstructed:true,no_actual_execution_or_numeric_or_compatibility_qualification:true}
};
}