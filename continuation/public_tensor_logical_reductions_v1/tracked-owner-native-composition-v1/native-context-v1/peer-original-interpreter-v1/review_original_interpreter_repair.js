async function reviewOriginalInterpreterRepair(H,IO,inputPin) {
  const checks=[],whole=[],raws={};
  function same(a,b) {
    if(typeof a!==typeof b||a===null||b===null)return a===b;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));
    if(typeof a==="object")return JSON.stringify(Object.keys(a).sort())===JSON.stringify(Object.keys(b).sort())&&Object.keys(a).every(k=>same(a[k],b[k]));
    return a===b;
  }
  function need(ok,name,detail){const c={name,passed:!!ok};if(detail!==undefined)c.detail=detail;checks.push(c);if(!ok)throw Error(name);}
  async function read(pin){
    need(pin&&typeof pin.path==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&
      Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete pin "+pin.path);
    if(raws[pin.blob_sha]===undefined){
      const raw=await IO.read(pin);need(same(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),
        "whole three-identity body "+pin.path);raws[pin.blob_sha]=raw;whole.push(pin);
    }
    return raws[pin.blob_sha];
  }
  function regions(raw){const rows=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)],out={};
    for(let i=0;i<rows.length;i++){need(!out[rows[i][1]],"unique whole region "+rows[i][1]);
      out[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);}return out;}
  function has(raw,items,label){for(const item of items)need(raw.includes(item),label,{complete_literal:item});}
  const I=JSON.parse(await read(inputPin));need(I.schema==="heptatorch.logical-current.original-interpreter-peer-input.v1","peer schema");
  const before=await read(I.before),after=await read(I.after),D=JSON.parse(await read(I.derivation));
  need(same(D.before,I.before)&&same(D.after,I.after)&&D.literal_count===2&&D.literals.length===2&&D.complete_forward_inverse===true,
    "two full exact forward/reverse literals");
  let raw=before;const stages=[];
  for(const x of D.literals){const i=raw.indexOf(x.before);need(i>=0&&raw.indexOf(x.before,i+1)<0&&
    H.utf8(raw.slice(0,i)).length===x.offset_in_current_before_bytes,"unique whole forward "+x.role);
    raw=raw.slice(0,i)+x.after+raw.slice(i+x.before.length);stages.push({role:x.role,identity:H.identity(raw)});}
  need(raw===after,"entire guard after forward route");
  for(const x of D.literals.slice().reverse()){const i=raw.indexOf(x.after);need(i>=0&&raw.indexOf(x.after,i+1)<0&&
    H.utf8(raw.slice(0,i)).length===x.offset_in_current_after_bytes,"unique whole reverse "+x.role);
    raw=raw.slice(0,i)+x.before+raw.slice(i+x.after.length);}
  need(raw===before,"entire old guard restored");
  const B=regions(before),A=regions(after),R={},dependencyRaw={};
  for(const [name,pin] of Object.entries(I.dependencies)){dependencyRaw[name]=await read(pin);R[name]=regions(dependencyRaw[name]);}
  const finding=JSON.parse(await read(I.prior_causal_finding));
  need(finding.status==="CONFIRMED_SOURCE_INTERFACE_BLOCKER_PENDING_AUTHOR_SUCCESSOR"&&
    same(finding.affected,I.before)&&same(finding.referencePreparation,I.dependencies.preparation),"original defect remains preserved and precisely bound");
  need(same(Object.keys(A),Object.keys(B))&&Object.keys(A).length===19,"no added or removed guard function");
  const changed=Object.keys(A).filter(k=>A[k]!==B[k]),preserved=Object.keys(A).filter(k=>A[k]===B[k]);
  need(same(changed,["actual_common_build"])&&preserved.length===18,"exact one-function change and eighteen full unchanged functions");
  need(before.slice(0,before.indexOf("def need("))===after.slice(0,after.indexOf("def need(")),"entire header imports and constants unchanged");
  need(same(D.changed_functions,changed)&&same(D.preserved_functions.map(x=>x.name),preserved),"exact derivation function population");
  for(const row of D.preserved_functions)need(same(H.identity(A[row.name]),row.identity),"whole preserved function "+row.name);
  const main=A.actual_common_build;
  need(B.actual_common_build.includes("str(Path(sys._base_executable).resolve(strict=True))")&&
       !main.includes("sys._base_executable")&&!main.includes("sys.executable"),"historical interpreter no longer comes from current consumer");
  has(main,[
    'parent_context = outer["current_supervised_context"]',
    'record_pin, request_pin = parent_context["record"], parent_context["request"]',
    'checked_request_pin(record_pin)','checked_request_pin(request_pin)',
    'record_pin["path"] == str(build_scope / "native/build-gate/parent-context/record.json")',
    'request_pin["path"] == str(build_scope / "native/build-gate/parent-context/request.json")',
    'bridge = load_module(root, CONTEXT_BRIDGE, "current_common_original_interpreter_record", native_inputs)',
    'parent_record, parent_record_fact = bridge.readonly_record(record_pin)',
    'parent_process = gate.historical_process(parent_record["producer"]["process"])',
    'expected_argv = [parent_process["executable"], "-I", "-S", "-B",',
    'need(outer["argv"] == expected_argv',
    'gate.require_success(actual["complete_original_receipt"], expected_argv, 1800)',
    'historical_context = gate.read_stopped_build_context(outer, expected_argv,',
    'actual["complete_original_receipt"], supervised_context=supervised_context)',
    'bridge.same_value(historical_context["original_parent_record"],',
    'dict(pin=record_pin, fact=parent_record_fact, value=parent_record))',
    'json.dumps(historical_context, sort_keys=True, allow_nan=False)',
    'json.dumps(outer["complete_stopped_build_context"], sort_keys=True, allow_nan=False)',
    'native_inputs.recheck()','inputs.recheck()'
  ],"complete historical producer selection and original gate join");
  const order=['checked_request_pin(record_pin)','bridge.readonly_record(record_pin)','gate.historical_process(',
    'expected_argv = [parent_process["executable"]','need(outer["argv"] == expected_argv','gate.bind_terminal(',
    'gate.require_success(','gate.read_stopped_build_context(','bridge.same_value(historical_context["original_parent_record"]'];
  let previous=-1;for(const item of order){const i=main.indexOf(item);need(i>previous,"whole call order "+item);previous=i;}
  const originalTail=B.actual_common_build.slice(B.actual_common_build.indexOf('    source_paths = [root / pin["path"]'));
  need(main.endsWith(originalTail),"entire original nine-input/both-cold/final-recheck/result suffix unchanged");
  need(main.split("builder.bind_current_build_authorization(").length===3,"original full authorization before and after historical readback");
  has(R.bridge.readonly_record,['checked_pin(pin, absolute=True)','whole(pin["path"], pin, maximum=MAXIMUM_RECORD_BYTES)',
    'stat.S_IMODE(info.st_mode) == 0o444','info.st_uid == os.getuid()','need(encode(value) == raw,'],
    "complete owned readonly record exact bytes");
  has(R.bridge.whole,["path.resolve(strict=True) == path","before.st_nlink == 1","not path.is_symlink()",
    'raw = stream.read(before.st_size + 1)','len(raw) == before.st_size and first == opened == after_open == after',
    'str(path) == expected["path"]','("blob_sha", "bytes", "sha256")'],"whole physical and three-identity read");
  has(R.bridge.same_value,['if type(left) is not type(right):','return False',
    'set(left) == set(right) and all(same_value(left[key], right[key]) for key in left)'],
    "strict repeated full-record type equality");
  has(R.gate.historical_process,['"pid", "parent_pid", "start_ticks", "cwd", "executable", "argv"',
    'type(value["pid"]) is type(value["parent_pid"]) is type(value["start_ticks"]) is int',
    'path.resolve(strict=True) == path'],"closed original historical process");
  need(!R.gate.historical_process.includes("os.getpid")&&!R.gate.historical_process.includes("sys.executable"),
    "historical shape never substitutes current consumer");
  has(R.gate.read_stopped_build_context,[
    'current = R.verify_request(supervised_context)','fields = dict(current["context"])',
    'set(fields) == set(B.CONTEXT_FIELDS)','B.same_value(producer["context"], fields)',
    'parent_process = historical_process(producer["process"])',
    'script == root / fixture["programs"]["gate"]["path"]',
    'parent_process["argv"][1:script_offset] == ["-I", "-S", "-B"]',
    'unused, interpreter_fact = B.whole(parent_process["executable"])',
    'B.same_value(producer["interpreter"], interpreter_fact)',
    'B.same_value(argv, expected_argv)','B.same_value(record, expected_record)',
    'B.same_value(context["complete_parent_verification"], expected_parent)',
    'B.same_value(context["complete_parent_verification_after"], expected_parent)',
    'require_success(terminal["complete_original_receipt"], argv, 1800)',
    'process["pid"] == receipt["pid"]','process["parent_pid"] == parent_process["pid"]',
    'tracked[0]["start_ticks"] == process["start_ticks"] >= parent_process["start_ticks"]',
    'tracked[0]["ppid"] == parent_process["pid"]',
    'tracked[0]["process_group"] == tracked[0]["session"] == process["pid"]',
    'process["argv"] == argv and process["cwd"] == str(root)',
    'process["executable"] == parent_process["executable"]',
    'initial_environment=dict(B.BASE_ENVIRONMENT)',
    'B.same_value(verified, expected_child)',
    'B.same_value(child_context["complete_child_verification_after"], expected_child)',
    'original_parent_record=dict(pin=record_pin,fact=record_fact,value=record)',
    'current_consumer_PID_included=False, stopped_parent_required_live=False'
  ],"original common whole stopped record/request/producer/child proof");
  has(R.gate.main,['interpreter=Path(sys.executable).resolve(strict=True)','argv=[str(interpreter),"-I","-S","-B"',
    'B.create_parent_record(record_path,','R.create_request(request_path,record_pin=record_pin',
    'parent_verification=R.verify_request(','command=B.child_command(',
    'receipt=supervisor.execute(argv,process_dir,budget,cwd=root)',
    'parent_after=R.verify_request('],"original actual common producer and child construction");
  has(R.request.verify_request,['current = B.process_snapshot(os.getpid())','proof = B.verify_context(',
    'scope = checked_scope(B, value, proof)','context=dict(proof["context"])'],
    "caller request still verifies the current real process");
  has(R.request.checked_scope,['expected_relative = ".native-active" if purpose == "common-build" else ".canonical-source"',
    'context["GITHUB_SHA"] + "\\n"','set(sources) == required',
    'record["children"][0]["program"] == "build"','child["dynamic_files"].get("request") == request["request_path"]'],
    "original current-root/full-source/late-request contract");
  has(R.bridge.verify_context,['need(dict(os.environ) == BASE_ENVIRONMENT,',
    'process["parent_pid"] == os.getppid() == record["producer"]["process"]["pid"]',
    'process["argv"] == argv and process["cwd"] == child["cwd"]',
    'process["executable"] == str(Path(argv[0]).resolve(strict=True))',
    'Path(sys.executable).resolve(strict=True) == Path(process["executable"])',
    'process_snapshot(os.getpid()) == process'],"unchanged live BASE3 child binding");
  has(R.bridge.checked_record,['same_value(process_snapshot(process["pid"]), process)',
    'same_value(producer["interpreter"], interpreter_fact)',
    'selected_actual_environment(process["pid"]) == producer["context"]'],
    "unchanged live original parent and selected public fields");
  has(R.build.bind_current_build_authorization,[
    'activation.require_current_source(ROOT, I, fixture_raw, supervised_context=supervised_context)',
    'BUILD_AUTHORIZATION is None or BUILD_AUTHORIZATION == current'],
    "whole shared SOURCE authorization unchanged");
  has(R.gate.require_success,['saved["stdout_EOF"] is True and saved["stderr_EOF"] is True',
    'saved["forced_cleanup"] is False','saved["exit_code"]==0','saved["running_descendants_after_cleanup"]==[]'],
    "original whole EOF exit and cleanup boundary");
  has(R.preparation.main,['tree(installed / "bin", "bin")',
    'Path(sys.executable).resolve() == prefix / "bin/python3.12"',
    'Path(sys.prefix).resolve() == prefix and Path(sys.base_prefix).resolve() == prefix'],
    "original independent private interpreter remains unchanged");
  for(const [name,text]of Object.entries({after,...dependencyRaw}))need(!text.includes("os.environ.update(")&&
    !text.includes("os.environ.clear("),"no environment replacement introduced "+name);
  const selected={guard:["actual_common_build","verified_parent_context","environment_context","require_current_native_context"],
    gate:["historical_process","read_stopped_build_context","main","require_success","bind_terminal"],
    request:["verify_request","checked_scope"],bridge:["readonly_record","whole","same_value","checked_record","verify_context"],
    build:["bind_current_build_authorization"],preparation:["main"]};
  const functions=[];
  for(const [role,names]of Object.entries(selected))for(const name of names){
    const full=(role==="guard"?A:R[role])[name];
    functions.push({role,name,identity:H.identity(full),complete_source:full});
  }
  return {schema:"heptatorch.logical-current.original-interpreter-peer-review.v1",
    status:"PASS_STATIC_ORIGINAL_COMMON_INTERPRETER_REPAIR_INTERFACE_ONLY",
    input:inputPin,old_guard:I.before,current_guard:I.after,prior_finding:I.prior_causal_finding,
    defect_resolution:"The 307 private-consumer interpreter selection is closed in 8ec source. The independently pinned original readonly common record supplies the historical executable; the unchanged complete common gate revalidates it and all original process/argv/context facts.",
    checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,
    whole_input_bytes:whole.reduce((n,x)=>n+x.bytes,0),complete_literal_stages:stages,
    entire_forward_inverse:true,changed_functions:changed,preserved_functions:preserved.map(name=>({name,identity:H.identity(A[name])})),
    complete_interface_functions:functions,
    scope:{complete_source_review:true,hosted_JavaScript_replay:true,actual_CPython:false,
      actual_process_execution:false,actual_common_build:false,actual_Torch:false,actual_native:false,
      numerical_qualification:false,original_private_environment_changed:false,
      common_gate_changed:false,bridge_or_request_changed:false,final_workflow_reviewed:false,
      refs_changed:false,logs_or_archives_reopened:false},
    remaining_gate:"Final production workflow and its own actual SOURCE/build/finite execution remain required."};
}
