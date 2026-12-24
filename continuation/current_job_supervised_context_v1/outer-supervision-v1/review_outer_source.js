async function reviewOuterSupervision(H, IO, inputPin) {
  const checks=[], whole=[], bodies={};
  function check(ok,name,details) {
    const row={name,passed:!!ok};if(details!==undefined)row.details=details;checks.push(row);
    if(!ok)throw Error("outer SOURCE review: "+name);
  }
  function same(a,b) {
    if(typeof a!==typeof b||a===null||b===null)return a===b;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));
    if(typeof a==="object")return JSON.stringify(Object.keys(a).sort())===JSON.stringify(Object.keys(b).sort())&&Object.keys(a).every(k=>same(a[k],b[k]));
    return a===b;
  }
  async function read(pin) {
    check(pin&&typeof pin.path==="string"&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&
      /^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete pin "+(pin&&pin.path));
    let raw=bodies[pin.blob_sha];
    if(raw===undefined) {
      raw=await IO.read(pin);
      check(same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole immutable body "+pin.path);
      whole.push(pin);bodies[pin.blob_sha]=raw;
    }
    return raw;
  }
  function regions(raw) {
    const matches=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)],out={};
    for(let i=0;i<matches.length;i++) {
      check(!out[matches[i][1]],"unique Python region "+matches[i][1]);
      out[matches[i][1]]=raw.slice(matches[i].index,i+1<matches.length?matches[i+1].index:raw.length);
    }
    return out;
  }
  function has(raw,fragments,name) {
    for(const fragment of fragments)check(raw.includes(fragment),name,{complete_literal:fragment});
  }
  function lacks(raw,fragments,name) {
    for(const fragment of fragments)check(!raw.includes(fragment),name+" excludes "+fragment);
  }
  function lexical(raw) {
    let stack=[],quote=null,triple=false,escape=false,comment=false,line=1,errors=[];
    for(let i=0;i<raw.length;i++) {
      const c=raw[i];
      if(c==="\n"){line++;comment=false;if(quote&&!triple&&!escape)errors.push({line,why:"singleline string"});if(quote&&!triple&&escape)escape=false;continue;}
      if(comment)continue;
      if(quote) {
        if(escape){escape=false;continue;}if(c==="\\"){escape=true;continue;}
        if(triple&&raw.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}
        else if(!triple&&c===quote)quote=null;
        continue;
      }
      if(c==="#"){comment=true;continue;}
      if(c==="'"||c==='"'){quote=c;triple=raw.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
      if("([{".includes(c))stack.push({c,line});
      if(")]}".includes(c)){const p=stack.pop(),want={")":"(","]":"[","}":"{"}[c];if(!p||p.c!==want)errors.push({line,c,p});}
    }
    return {stack,quote,errors};
  }
  async function route(pin,name) {
    const value=JSON.parse(await read(pin));
    let raw=await read(value.before);const after=await read(value.after),stages=[];
    check(value.complete_forward_inverse===true&&value.literal_count===value.literals.length,name+" route count");
    for(const row of value.literals) {
      const i=raw.indexOf(row.before);
      check(i>=0&&raw.indexOf(row.before,i+1)<0&&H.utf8(raw.slice(0,i)).length===row.offset_in_current_before_bytes,
        name+" forward literal "+row.role);
      raw=raw.slice(0,i)+row.after+raw.slice(i+row.before.length);
      stages.push({role:row.role,complete_stage_identity:H.identity(raw)});
    }
    check(raw===after,name+" entire forward body");
    for(const row of value.literals.slice().reverse()) {
      const i=raw.indexOf(row.after);
      check(i>=0&&raw.indexOf(row.after,i+1)<0&&H.utf8(raw.slice(0,i)).length===row.offset_in_current_after_bytes,
        name+" reverse literal "+row.role);
      raw=raw.slice(0,i)+row.before+raw.slice(i+row.after.length);
    }
    check(raw===bodies[value.before.blob_sha],name+" entire original restored");
    return {pin,value,stages};
  }
  const V=JSON.parse(await read(inputPin));
  check(V.schema==="heptatorch.outer-supervision.static-review-input.v1","reviewer input schema");
  const I=JSON.parse(await read(V.source_input)),P="continuation/current_job_supervised_context_v1/outer-supervision-v1/";
  check(I.schema==="heptatorch.current-outer-supervision.source-input.v1"&&I.status==="PENDING_ACTUAL_OUTER_PROCESS_TREE_SOURCE_ONLY",
    "pending real SOURCE identity");
  check(I.prefix===P&&V.source_input.path===P+"source-input.json","fixed namespace");
  check(same(Object.keys(I.programs).sort(),["ancestor","controls","fixture","inner","outer"]),"closed five program roles");
  const sources={};for(const [role,pin]of Object.entries(I.programs))sources[role]=await read(pin);
  const outer=await route(I.complete_derivation,"outer complete ancestor");
  const source=await route(V.source_reader_derivation,"SOURCE stopped-reader successor");
  const input=await route(V.input_derivation,"whole SOURCE input successor");
  check(same(outer.value.after,I.programs.outer)&&same(outer.value.before,I.programs.ancestor),"outer complete endpoints");
  check(same(outer.value.inner_supervisor_unchanged,I.programs.inner),"original inner supervisor fixed");
  check(same(source.value.after,I.programs.controls)&&same(input.value.after,V.source_input),"SOURCE/input complete endpoints");
  check(outer.value.literal_count===5&&source.value.literal_count===7&&input.value.literal_count===2,"three complete routes/fourteen replacements");
  const R={outer:regions(sources.outer),ancestor:regions(sources.ancestor),controls:regions(sources.controls),
    fixture:regions(sources.fixture),before_controls:regions(bodies[source.value.before.blob_sha])};
  check(same(outer.value.preserved_regions.map(x=>x.name),["process_row","process_table","ProcessTree","source_parent_environment"]),
    "four complete unchanged ownership/context regions");
  for(const row of outer.value.preserved_regions)check(R.outer[row.name]===R.ancestor[row.name]&&
    R.outer[row.name]===row.complete_source&&same(H.identity(row.complete_source),row.identity),"whole original region "+row.name);
  check(source.value.preserved_regions.length===18&&source.value.new_regions.length===11,"SOURCE preserved/new region population");
  const preserved=Object.keys(R.before_controls).filter(k=>R.before_controls[k]===R.controls[k]);
  check(same(preserved,source.value.preserved_regions.map(x=>x.name)),"exact whole preserved SOURCE roster");
  for(const row of source.value.preserved_regions)check(R.controls[row.name]===row.complete_source&&
    same(H.identity(row.complete_source),row.identity),"whole unchanged SOURCE function "+row.name);
  const added=Object.keys(R.controls).filter(k=>!(k in R.before_controls));
  check(same(added,source.value.new_regions.map(x=>x.name)),"exact whole new SOURCE roster");
  for(const row of source.value.new_regions)check(R.controls[row.name]===row.complete_source&&
    same(H.identity(row.complete_source),row.identity),"whole newly reviewed SOURCE function "+row.name);
  for(const [role,raw]of Object.entries(sources)) {
    const result=lexical(raw);
    check(!result.stack.length&&result.quote===null&&!result.errors.length&&!raw.includes("\0"),
      "literal delimiter/string scan only "+role,result);
    lacks(raw,["os.environ.update(","os.environ.clear(","os.environ =","os.environ="],"environment replacement "+role);
  }

  has(R.outer.supervise_parent,[
    'if type(timeout_seconds) is not int or timeout_seconds not in PRODUCTION_TIMEOUT_SECONDS:',
    'raise ValueError("exact outer SOURCE600 or collector2040 deadline")',
    'if command[1:4] != ["-I", "-S", "-B"]:',
    'path.resolve(strict=True) != path','directory.exists() or directory.is_symlink()',
    'not directory.is_relative_to(runner)','directory.is_relative_to(workspace)',
    'mirror_stderr=False, mirror_stdout=False)'],"production parent contract");
  check(R.outer.supervise_parent.indexOf("type(timeout_seconds)")<R.outer.supervise_parent.indexOf("cwd, directory = Path(cwd), Path(directory)"),
    "deadline refusal before directory conversion");
  has(R.outer.execute,[
    'def execute(command, directory, timeout_seconds, *, cwd, mirror_stderr=False, mirror_stdout=False):',
    'if type(mirror_stderr) is not bool:','if type(mirror_stdout) is not bool:',
    'start_new_session=True,','env=source_parent_environment()','sys.stdout if mirror_stdout else None',
    'deadline = time.monotonic() + 10','child.wait(timeout=10)','cleanup_deadline = time.monotonic() + 1',
    "termination_method='exact-PID-starttime-and-pidfd-signals'",
    'running_descendants_after_cleanup=sorted(remaining)'],"original whole execution boundaries");
  has(R.outer.ProcessTree,["os.pidfd_open(pid)","now['start_ticks'] != row['start_ticks']",
    "signal.pidfd_send_signal(descriptor, wanted)","signal.SIGSTOP","signal.SIGKILL"],"exact actual owned cleanup");
  lacks(R.outer.ProcessTree,["killpg(","signal.SIGTERM"],"substituted group/TERM cleanup");
  check(R.outer.execute.split("subprocess.Popen(").length===2,"one original real spawn statement");
  check(same(I.production_deadlines_seconds,[600,2040])&&I.source_timeout_seconds===5&&
    I.source_fixture_ordinary_deadline_seconds===10&&I.cleanup_bound_seconds===30&&I.original_inner_deadline_seconds===600,
    "fixed production and SOURCE deadlines");
  check(I.current_public_context_fields.length===14&&new Set(I.current_public_context_fields).size===14,
    "fourteen unique public fields");
  for(const field of I.current_public_context_fields)check(sources.outer.includes('"'+field+'"')&&sources.fixture.includes('"'+field+'"'),
    "complete actual public field "+field);
  has(R.fixture.start,["need(dict(os.environ)==expected,","process=process_value()",'role="parent" if parent else "inner"'],
    "real fixture environment and witness");
  has(R.fixture.process_value,['"/proc"','"cmdline"','"stat"','os.getpid()','os.getppid()','os.getpgrp()',
    'os.getsid(0)','os.readlink("/proc/self/exe")'],"full actual kernel process witness");
  has(R.fixture.parent,['original,original_fact=module(root,INNER,','original.execute(command,runner,600,',
    'mirror_stderr=False)','threading.Thread(target=invoke,daemon=True)','thread.start()','"ready.flag"',
    'b"PARENT_TRACKING_WINDOW\\n"','os._exit(23)','os.close(1)','os.close(2)','time.sleep(0.3)',
    'complete_inner_supervisor=receipt'],"real original inner/failure/stream fixtures");
  has(R.fixture.inner,['(out/"ready.flag").touch(exist_ok=False)','if args.action=="hang":','while True:',
    'time.sleep(0.05)','outer.source_parent_environment()','"missing actual public SOURCE parent context"'],
    "real separate-session wait and missing-context refusal");
  const C=R.controls;
  has(C.exercise,["S.supervise_parent(command,case/","S.execute(command,case/","complete_case_readback(","result.update(details)",
    "except BaseException as error:",'result["status"]="FAIL"','result["complete_control_result"]=save(case/"control-result.json",result)'],
    "actual control execution, full failure retention and shared validation");
  has(C.inspect_actual,['whole(runner/"runner.json")','saved["stdout_EOF"] is saved["stderr_EOF"] is True',
    'saved["cleanup_errors"]==saved["running_descendants_after_cleanup"]==[]',
    'after=stopped_rows(S,saved,allow_cleanup=original_source_pid is None)',
    'producer_pid=os.getpid() if original_source_pid is None else original_source_pid',
    'len(saved["tracked_processes"])==2','whole(root/"tests/current_runtime_process.py")[1]'],
    "whole actual stream/receipt/ownership and original-source bindings");
  has(C.complete_case_readback,['streams==dict(stdout=stdout,stderr=stderr)','whole(case/"fixture/inner-runner/runner.json")',
    'original["timeout_seconds"]==600','original["exit_code"]==0',
    'sorted(streams["stdout"].splitlines(keepends=True))==','sorted([b"INNER_READY\\n"]+[b"PARENT_TRACKING_WINDOW\\n"]*20)',
    'not (case/"fixture/result.json").exists()','not (case/"fixture/inner/result.json").exists()'],
    "shared full positive and failure readback");
  has(C.wrong_starttime_control,["pool.submit(exercise","current=S.process_row(",
    'wrong=dict(current,start_ticks=current["start_ticks"]+1)',
    'guard.signal_exact(parent["pid"],wrong,signal.SIGSTOP)',"returned is False","future.result(timeout=35)"],
    "actual stale-incarnation refusal and original cleanup");
  has(C.parallel_control,["ThreadPoolExecutor(max_workers=2)","pool.submit(exercise",'first.isdisjoint(second)',
    'active==0 and peak==2','process_tree_ownership_crossed=False'],"two real independent outer owners");
  has(C.deadline_refusals,["(True,600.0,2040.0,0,599,2041)","S.supervise_parent(command,target,value,cwd=root)",
    "output_observed_absent="],"six actual production deadline refusals");
  has(C.mirror_refusals,['for role in ("stdout","stderr"):','supplied["mirror_"+role]=0',"S.execute(command,directory,10,",
    'receipt["started"] is False and "pid" not in receipt','not (directory/"runner.stdout").exists()'],
    "both actual mirror refusals");
  check(I.control_count===13&&I.control_names.length===13&&new Set(I.control_names).size===13,"all thirteen control groups");
  for(const name of I.control_names)check(sources.controls.includes('"'+name+'"'),"source control "+name);
  has(C.run,["producer_process=F.process_value()","producer_interpreter=whole(","actual_detached_SOURCE_HEAD=head_fact",
    "complete_actual_outer_environment=selected","len(all_runs)==11","len(set(parent_ids+inner_ids))==22",
    "actual_outer_new_session_cleanup_cases=4","actual_expected_deadline_refusals=6","actual_expected_mirror_refusals=2",
    "inventory_roster(output,before,terminal=False)",
    'terminal_records_created_after_this_inventory"]=["report.json","gate-summary.json"]'],
    "actual main producer/counts/two terminal records");
  has(C.retained_case,['executable=producer["executable"]','original_source_pid=producer["pid"]',
    'stopped_saved_rows(value["complete_stopped_process_readback"],receipt)',
    'if key!="complete_stopped_process_readback":','need(exact_value(value[key],item)',
    'current_readonly_stopped_process_readback=now["complete_stopped_process_readback"]'],
    "historical case original source identity and separate current stopped state");
  has(C.stopped_rows,["if remaining and not allow_cleanup:","saved SOURCE incarnation is still running","if remaining:"],
    "readonly branch before cleanup");
  check(C.stopped_rows.indexOf("if remaining and not allow_cleanup:")<C.stopped_rows.indexOf("tree=S.ProcessTree"),
    "historical live evidence refuses before signal code");
  has(C.retained_producer,['whole actual SOURCE producer process record','argv[1:4]==["-I","-S","-B"]',
    'argv[5:]==["--repository",str(root),"--input",str(root/INPUT_PATH)','whole(executable)',
    'after=S.process_row(process["pid"])','after["start_ticks"]!=process["start_ticks"] or after["state"] in ("Z","X")',
    'signals_sent=False'],"saved producer full argv/interpreter and readonly stopped check");
  lacks(C.retained_producer,["sys.executable","os.getpid()","signal_exact(",".stop("],"current consumer identity substitution");
  has(C.retained_tree,["terminal=False","terminal=True","output_inventory(output)",'exact_value(expected_files,actual_files)',
    '("st_dev","st_ino","st_mode","st_nlink")',
    'root_terminal_creation_changes_limited_to=["st_size","st_mtime_ns","st_ctime_ns"]'],
    "full original/final census and explicit root metadata transition");
  has(C.read_stopped_source,[
    "def read_stopped_source(producer_root,source_output,*,current_context,source_input_pin):",
    "input_pin=checked_pin(source_input_pin)","Path(__file__).resolve(strict=True)==root/SELF_PATH",
    'whole(output/"report.json")','whole(output/"gate-summary.json")',
    'exact_value(report["actual_selected_public_context"],current_context)',"retained_producer(","retained_case(",
    "retained_parallel_and_wrong_start(","retained_refusals(","lineage_control(","retained_tree(",
    "current_context=current_context","consumer_started_processes=False","consumer_signals_sent=False",
    'status="PASS_COMPLETE_ACTUAL_OUTER_SOURCE_STOPPED_READBACK_ONLY"'],"whole stopped call graph and output");
  for(const name of ["stopped_saved_rows","retained_control","retained_case","retained_refusals","retained_parallel_and_wrong_start",
    "expected_output_roster","inventory_roster","retained_tree","retained_producer","read_stopped_source"])
    lacks(C[name],["os.environ[","os.environ.update(","os.kill(","signal_exact(",".execute(",".supervise_parent(","subprocess.","os.getpid()"],
      "readonly stopped function "+name);
  check(I.runtime_output_contract.stopped_reader.function==="read_stopped_source"&&
    I.runtime_output_contract.stopped_reader.expected_original_nonterminal_files===140&&
    I.runtime_output_contract.stopped_reader.expected_complete_terminal_files===142&&
    I.runtime_output_contract.stopped_reader.expected_directories===63&&
    I.runtime_output_contract.stopped_reader.signals_sent===false&&I.runtime_output_contract.stopped_reader.processes_started===false,
    "complete published stopped reader contract");

  const files=new Set(),dirs=new Set([""]),names=I.control_names;
  const cases=[[names[0],"normal"],[names[1],"normal"],[names[2],"normal"],[names[3],"normal"],
    [names[4],"normal"],[names[5],"timeout"],[names[6],"early"],[names[7]+"/actual","timeout"],
    [names[8]+"/success","normal"],[names[8]+"/timeout","timeout"],[names[9],"normal"]];
  const common=["control-result.json","runner/runner.json","runner/runner.stdout","runner/runner.stderr",
    "fixture/start.json","fixture/inner-command.json","fixture/inner/start.json","fixture/inner/ready.flag",
    "fixture/inner-runner/runner.stdout","fixture/inner-runner/runner.stderr"];
  for(const [p,kind]of cases) {
    for(const d of ["","runner","fixture","fixture/inner","fixture/inner-runner"])dirs.add(p+(d?"/"+d:""));
    for(const f of common)files.add(p+"/"+f);
    if(kind==="normal")for(const f of ["fixture/result.json","fixture/inner/result.json","fixture/inner-runner/runner.json"])files.add(p+"/"+f);
    if(kind==="early")files.add(p+"/fixture/planned-parent-exit.json");
  }
  for(const i of [7,8,10,11,12]){dirs.add(names[i]);files.add(names[i]+"/control-result.json");}
  files.add(names[7]+"/wrong-starttime-refusal.json");
  for(const role of ["stdout","stderr"]){dirs.add(names[11]+"/"+role);files.add(names[11]+"/"+role+"/runner.json");}
  check(files.size===140&&dirs.size===63&&cases.length===11,"independent complete output roster 140/63/11");
  for(const path of common)check(C.expected_output_roster.includes('"'+path+'"'),"whole process-file roster "+path);
  const originalFiles=[...files].sort();
  files.add("report.json");files.add("gate-summary.json");check(files.size===142,"entire terminal roster");
  const scope={kind:"HOSTED_JAVASCRIPT_STATIC_SOURCE_REVIEW_ONLY",actual_CPython:false,
    actual_process_supervision:false,actual_fixture_processes:false,actual_native:false,actual_HIA_compiler:false,
    actual_Torch:false,numerical_qualification:false,
    required_next_gate:"Same-job real CPython SOURCE executes all thirteen groups; the stopped reader then reads the entire retained tree before any eight-family collector starts."};
  return {schema:"heptatorch.outer-supervision.complete-static-source-review.v1",
    status:"PASS_COMPLETE_STATIC_OUTER_SOURCE_AND_STOPPED_READER_REVIEW_ONLY",
    input:inputPin,source_input:V.source_input,checks,check_count:checks.length,
    whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,x)=>n+x.bytes,0),
    complete_routes:[outer,source,input].map(x=>({pin:x.pin,before:x.value.before,after:x.value.after,
      literal_count:x.value.literal_count,stages:x.stages,entire_forward_inverse:true})),
    complete_original_nonterminal_output_roster:originalFiles,complete_terminal_output_roster:[...files].sort(),
    complete_output_directories:[...dirs].sort(),reviewed_case_order:cases.map(([path,kind])=>({path,kind})),scope};
}
