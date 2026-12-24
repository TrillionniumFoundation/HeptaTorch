async function verifyContextBridgeSourceConstruction(H, IO, inputPin) {
  const rows = [], F = {}, facts = [];
  function check(value, label) {
    if (!value) throw Error("context SOURCE construction: " + label);
    rows.push({label, status:"PASS"});
  }
  function same(a,b) { return JSON.stringify(a) === JSON.stringify(b); }
  function regions(raw) {
    const m = [...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)], out={};
    for(let i=0;i<m.length;i++) {
      check(out[m[i][1]] === undefined, "unique function " + m[i][1] + " " + H.identity(raw).blob_sha);
      out[m[i][1]] = raw.slice(m[i].index, i+1<m.length ? m[i+1].index : raw.length);
    }
    return out;
  }
  async function read(role,pin) {
    const raw=await IO.read(pin), actual=H.identity(raw);
    for(const key of ["blob_sha","bytes","sha256"]) check(actual[key]===pin[key], "whole "+role+" "+key);
    F[role]=raw; facts.push({role,pin,actual}); return raw;
  }
  const raw=await read("review_input",inputPin), I=JSON.parse(raw);
  check(I.schema==="heptatorch.context-source.hosted-construction-input.v1","review input schema");
  for(const [role,pin] of Object.entries(I.files)) await read(role,pin);
  const source=F.controls, bridge=F.bridge, sourceI=JSON.parse(F.source_input),
        contract=JSON.parse(F.contract), route=JSON.parse(F.bridge_route);
  const C=regions(source), B=regions(bridge), O=regions(F.original_bridge), S=regions(F.supervisor), P=regions(F.custody);
  function needText(body,text,label) { check(body.includes(text),label); }
  function ordered(body,parts,label) {
    let previous=-1;
    for(let n=0;n<parts.length;n++) { const at=body.indexOf(parts[n],previous+1);
      check(at>previous,label+" "+n); previous=at; }
  }
  function assignment(name) {
    const found=source.match(new RegExp("^"+name+" = (.+)$","m"));
    check(found!==null,"full JSON-native declaration "+name);
    return JSON.parse(found[1]);
  }
  const plan=assignment("CONTROL_PLAN"), context=assignment("CONTEXT_FIELDS");
  check(same(sourceI.control_plan,plan),"complete SOURCE input and actual program plan equal");
  check(same(contract.control_plan,plan),"complete contract and actual program plan equal");
  check(plan.length===31 && new Set(plan.map(x=>x.name)).size===31,"all31 unique controls");
  check(plan.filter(x=>x.outcome==="ACCEPT").length===3,"three actual positive groups declared");
  check(plan.filter(x=>x.outcome==="REJECT").length===28,"twenty-eight refusal groups declared");
  check(plan.filter(x=>x.kind.startsWith("typed-")).length===10,"ten distinct typed record refusals");
  check(context.length===14 && new Set(context).size===14 &&
        same(context,sourceI.context_fields) && same(context,contract.context_fields),"whole fourteen-field public context");
  check(context.includes("HIA_COMMON_SOURCE_DIR"),"common SOURCE directory not omitted");
  check(same(sourceI.programs.controls,I.files.controls),"whole current control program bound");
  check(same(sourceI.programs.bridge,I.files.bridge),"whole final bridge bound");
  check(same(sourceI.programs.supervisor,I.files.supervisor) &&
        same(sourceI.programs.custody,I.files.custody),"both unchanged original programs bound");
  check(same(sourceI.files,["bridge","supervisor","custody","controls"].map(k=>sourceI.programs[k])),
        "all four operational source files in fixed order");
  check(same(assignment("FIXED_SUPERVISOR"),I.files.supervisor),"unchanged original supervisor pin literal");
  check(same(assignment("FIXED_CUSTODY"),I.files.custody),"unchanged original custody pin literal");
  check(sourceI.status==="PENDING_ACTUAL_ORIGINAL_SUPERVISOR_CONTEXT_SOURCE_ONLY" &&
        sourceI.actual_CPython_execution_pending===true,"actual CPython remains pending");
  for(const key of ["actual_native","actual_Torch","actual_HIA_compiler"]) check(sourceI[key]===false,"pending boundary "+key);
  check(sourceI.control_count===31 && sourceI.positive_count===3 && sourceI.rejection_count===28 &&
        sourceI.actual_original_supervisor_children_required===30 &&
        sourceI.actual_typed_record_refusals_required===10,"exact complete runtime populations");
  check(sourceI.per_child_timeout_seconds===15 && contract.per_child_timeout_seconds===15,
        "fixed independent SOURCE child budget");
  needText(source,'CHILD_TIMEOUT = 15',"actual source timeout literal");
  needText(C.parent,'supervisor.execute(argv, paths["runner"], CHILD_TIMEOUT,',"real original supervisor invocation");
  check((source.match(/supervisor\.execute\(/g)||[]).length===1,"one actual production supervisor call site");
  check(!/subprocess\.|os\.system|shell\s*=\s*True/.test(source),"no substitute or shell process executor");
  needText(S.execute,"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","whole original Popen BASE3");
  needText(S.execute,"start_new_session=True","original isolated process session");
  needText(S.execute,"finally:","original supervisor always retains stopped process and streams");
  needText(P.actual_process,"environment=dict(os.environ) if include_environment else None","whole original actual process environment");
  check((source.match(/custody\.actual_process\(root \/ SELF_PATH\)/g)||[]).length===3 &&
        (C.child.match(/custody\.actual_process\(root \/ SELF_PATH\)/g)||[]).length===3,
        "all original full process environment snapshots confined to actual BASE3 child");
  check(!/os\.environ\s*\[[^\n]*\]\s*=|os\.environ\.(?:update|clear|pop)|os\.putenv|os\.unsetenv/.test(source),
        "control program never writes ambient environment");
  check(Object.entries(C).filter(([k,v])=>v.includes("dict(os.environ)")).every(([k])=>k==="child"),
        "parent never serializes unselected environment");
  needText(C.public_context,'{name: os.environ[name] for name in CONTEXT_FIELDS}',"parent selects only declared fourteen fields");
  needText(C.source_module,'exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0)',"whole source module executes without replacement");
  ordered(C.load_inputs,['whole(absolute["path"], absolute)','compile(complete, absolute["path"]','source_module(root, programs["bridge"]'],
        "whole fixed programs before real module load");
  needText(C.load_inputs,'sources["input"] = dict(path=str(path), **input_fact["identity"])',"complete input bound as a fifth source");
  check(!/sources\["record_pin"\]\s*=|sources\["probe"\]\s*=/.test(C.load_inputs),"late output files are not prematurely declared existing sources");
  const errors={};
  const errorBody=source.slice(source.indexOf("EXPECTED_ERRORS = {"),source.indexOf("\n\n\ndef need"));
  for(const match of errorBody.matchAll(/^\s*"([^"]+)": "([^"]+)",?$/gm)) {
    check(errors[match[1]]===undefined,"unique expected refusal "+match[1]); errors[match[1]]=match[2];
  }
  check(Object.keys(errors).length===28,"all28 explicit final-validator refusal predicates");
  for(const item of plan) {
    if(item.outcome==="REJECT") {
      check(typeof errors[item.kind]==="string","exact expected predicate "+item.name);
      needText(bridge,JSON.stringify(errors[item.kind]),"predicate exists in actual final bridge "+item.name);
    }
    if(item.kind.startsWith("typed-")) {
      check(Array.isArray(item.mutation_path) && item.mutation_path.length>=2,"whole actual JSON mutation path "+item.name);
      check(item.mutation_path.includes("bytes") || item.mutation_path.includes("st_size") ||
            item.mutation_path.includes("start_ticks") || item.mutation_path.includes("parent_pid"),
            "bounded exact integer-to-float source field "+item.name);
    }
  }
  check(new Set(plan.filter(x=>x.kind.startsWith("typed-")).map(x=>JSON.stringify(x.mutation_path))).size===10,
        "ten independent complete-record integer fields");
  needText(C.setup_negative,'value = decode(raw)',"record mutation starts from a fresh JSON object graph");
  ordered(C.setup_negative,['value = decode(raw)','replacement = float(prior)','changed = encode(value)',
        'rewrite_control(paths["record"], changed, 0o444)','rewrite_control(paths["record_pin"], encode(record_pin)',
        'replace_argument(argv, "--record-sha256"','replace_argument(argv, "--record-pin-file-sha256"'],
        "typed refusal binds complete mutant bytes and actual late metadata before spawning");
  ordered(C.create_case,['bridge.create_parent_record(','bridge.verify_context(','write_new(paths["record_pin"], record_pin)',
        'write_new(paths["probe"]','bridge.child_command('],"real parent then complete late outputs then exact command");
  ordered(C.parent,['create_case(','setup_negative(','supervisor.execute(','verify_stopped_child(','finally:',
        'preserve_stopped(paths)','cleanup_fixture(paths, cleanup)'],"whole original spawn, stopped readback and guaranteed cleanup order");
  needText(C.create_case,'flags = ["-I", "-B"] if reference else ["-I", "-S", "-B"]',"actual native and reference flags");
  needText(C.create_case,'dynamic_files=dict(record_pin=str(paths["record_pin"]), probe=str(paths["probe"]))',"exact two late whole-file roles");
  needText(C.create_case,'sources=sources, children=[template]',"one declared child under the unchanged production bound");
  needText(C.create_case,'command["dynamic_files"], {"record_pin": pin_fact, "probe": probe_fact}',"actual complete dynamic-file physical facts");
  ordered(C.child,['need(dict(os.environ) == BASE','custody.actual_process(root / SELF_PATH)',
        'whole(args.record_pin_file','checked_pin(decode(raw), True)','child_arguments(',
        'report["validator_call_count"] += 1','bridge.verify_context(supplied, **kwargs)'],
        "BASE3 and whole late descriptor precede the single real final-validator call");
  check(!/whole\(args\.record[,) ]/.test(C.child) &&
        !/read_bytes|readonly_record|checked_record/.test(C.child_arguments),
        "negative record itself is not pre-rejected by the test harness");
  needText(C.child,'type(error) is ValueError',"exact expected rejection type");
  needText(C.child,'str(error) == EXPECTED_ERRORS[case["kind"]]',"complete intended predicate comparison");
  needText(C.child,'exact_value(final, initial)',"complete original actual process remains equal after bridge");
  needText(C.child,'complete_retention_errors',"complete child failure and retention records");
  for(const key of ["stdout_EOF","stderr_EOF","forced_cleanup","timed_out","cleanup_errors",
                    "running_descendants_after_cleanup","terminated_process_groups","termination_method",
                    "stdout_bytes","stderr_bytes","stdout_sha256","stderr_sha256","tracked_processes"])
    needText(C.verify_stopped_child,JSON.stringify(key),"whole original supervisor readback "+key);
  needText(C.verify_stopped_child,'initial["ppid"] == os.getpid()',"saved child bound to the real still-live producer");
  needText(C.verify_stopped_child,'initial["python"] == custody.identity(argv[0])',"whole original interpreter custody");
  needText(C.verify_stopped_child,'initial["script"] == custody.identity(root / SELF_PATH)',"whole original script custody");
  needText(C.verify_stopped_child,'stdout == (json.dumps(expected_summary',"complete stdout without excerpt or index substitution");
  needText(C.verify_stopped_child,'stderr == b""',"whole original child stderr remains empty");
  for(const [operation,registration] of [
      ['os.chmod(paths["record"], 0o644)','cleanup.append(("mode", paths["record"]))'],
      ['os.link(paths["record"], alias)','cleanup.append(("hardlink", alias))'],
      ['alias.symlink_to(paths["record"])','cleanup.append(("symlink", alias))']])
    ordered(C.setup_negative,[operation,registration],"register exact SOURCE fixture cleanup immediately "+registration);
  needText(C.setup_negative,'directory, cleanup):',"cleanup accumulator survives failed fixture preparation");
  needText(C.cleanup_fixture,'path.stat().st_ino == paths["record"].stat().st_ino',"only exact created hardlink is removed");
  needText(C.cleanup_fixture,'os.readlink(path) == str(paths["record"])',"only exact created symbolic link is removed");
  check((source.match(/\.unlink\(\)/g)||[]).length===2 &&
        (C.cleanup_fixture.match(/\.unlink\(\)/g)||[]).length===2,"all removals confined to two explicit SOURCE fixtures");
  needText(C.cleanup_fixture,'os.chmod(path, 0o444)',"negative writable record restored with a receipt");
  needText(C.parent,'no SOURCE-only special fixture remains',"archive-compatible final output fixture topology");
  for(const token of ['stream.flush()','os.fsync(stream.fileno())','saved == data'])
    needText(C.write_new,token,"complete bounded retained writer "+token);
  needText(C.whole,'eof == b""',"true full EOF readback");
  needText(C.parent,'actual_typed_record_refusal_count"] == 10',"all typed refusals required before SOURCE PASS");
  needText(C.parent,'actual_completed_validator_child_count"] == len(CONTROL_PLAN) - 1',"all30 real validator children required");
  needText(C.parent,'report["complete_retention_errors"] == [] and primary is None',"failure and retention refusal gate");
  for(const field of ["private_begin_called=False","torch_imported=False","environment_modified=False"])
    needText(C.parent,field,"SOURCE retains authority boundary "+field);
  check(!/private\.begin\(|import torch|import heptatorch|Runtime\(/.test(source),"no HIA, Torch, Runtime or private begin execution");
  for(const [name,sig] of Object.entries(contract.bridge_api)) {
    needText(bridge,"def "+sig+":","exact shared public API "+name);
    check(typeof B[name]==="string","whole public API region "+name);
  }
  check(!/os\.environ\s*\[[^\n]*\]\s*=|os\.environ\.(?:update|clear|pop)|os\.putenv|os\.unsetenv/.test(bridge),
        "final bridge never writes process environment");
  needText(B.verify_context,'need(dict(os.environ) == BASE_ENVIRONMENT',"real child BASE3 check in final validator");
  needText(B.verify_context,'process["parent_pid"] == os.getppid() == record["producer"]["process"]["pid"]',
        "real immediate parent relationship");
  needText(B.checked_record,'same_value(record["producer_pin"], producer_pin)',"full repeated producer pin exact types");
  for(const text of [
    'same_value(record["sources"], bound_sources)',
    'same_value(process_snapshot(process["pid"]), process)',
    'same_value(producer["program"], program_fact)',
    'same_value(producer["interpreter"], interpreter_fact)'])
    needText(B.checked_record,text,"complete repeated fact type closure "+text);
  needText(B.selected_actual_environment,'# Unselected names and values never leave this function.',"no parent secret/environment projection");
  needText(B.producer_state,'selected_actual_environment(os.getpid()) == context',"actual producer selected context equals proc source");
  needText(B.checked_record,'selected_actual_environment(process["pid"]) == producer["context"]',"child independently verifies actual live parent public context");
  needText(B.verify_context,'"authority": dict(AUTHORITY)',"bridge return still grants no execution authority");
  needText(B.readonly_record,'stat.S_IMODE(info.st_mode) == 0o444',"complete immutable read-only record");
  needText(B.whole,'before.st_nlink == 1',"actual one-link input requirement");
  needText(B.create_parent_record,'os.fchmod(descriptor, 0o444)',"producer seals the complete record before child");
  check(same(route.before,I.files.original_bridge) && same(route.after,I.files.bridge),"whole bridge before/after identities");
  check(route.replacements.length===4 && route.preserved_functions.length===22,"four complete literal groups and22 preserved functions");
  let fwd=F.original_bridge;
  for(const [index,r] of route.replacements.entries()) {
    check(typeof r.before==="string" && typeof r.after==="string" && r.before!==r.after,"complete changed literal "+index);
    check(fwd.split(r.before).length===2,"unique forward whole literal "+index);
    fwd=fwd.replace(r.before,r.after);
  }
  check(fwd===bridge,"entire bridge forward replay");
  let back=bridge;
  for(const [index,r] of [...route.replacements].reverse().entries()) {
    check(back.split(r.after).length===2,"unique inverse whole literal "+index);
    back=back.replace(r.after,r.before);
  }
  check(back===F.original_bridge,"entire bridge inverse replay");
  for(const r of route.preserved_functions) {
    check(O[r.name]===B[r.name] && O[r.name]===r.complete_original_source,"full unchanged bridge function "+r.name);
    check(same(H.identity(O[r.name]),r.identity),"whole unchanged function identity "+r.name);
  }
  check(Object.keys(C).length===29,"all29 complete SOURCE definitions accounted");
  check(Object.keys(B).length===26,"all26 complete final bridge definitions accounted");
  check(Object.keys(B).filter(k=>!(k in O)).join(",")==="same_value","only recursive type validator added to original bridge");
  check(contract.consumer_scope.verify_stopped_child.includes("Same original live producer only"),
        "later reader cannot substitute a new process PID");
  check(contract.consumer_scope.reference_phase.includes("before original private.begin"),
        "reference bridge precedes original five-field updates");
  check(contract.actual_CPython_execution_completed===false && contract.actual_native===false &&
        contract.actual_Torch===false && contract.actual_HIA_compiler===false,
        "construction proof does not grant actual SOURCE or native qualification");
  const retainedFunctions=[
    ["control_child",C.child],["control_case_creation",C.create_case],
    ["control_mutations",C.setup_negative],["control_stopped_readback",C.verify_stopped_child],
    ["control_cleanup",C.cleanup_fixture],["control_parent",C.parent],
    ["control_original_source_load",C.load_inputs],["bridge_checked_record",B.checked_record],
    ["bridge_verify_context",B.verify_context],["bridge_create_record",B.create_parent_record],
    ["bridge_dynamic_command",B.child_command],["original_supervisor_execute",S.execute],
    ["original_custody_actual_process",P.actual_process]
  ].map(([role,complete_source])=>({role,identity:H.identity(complete_source),complete_source}));
  return {
    schema:"heptatorch.actual-parent-context.hosted-source-construction-finding.v1",
    status:"PASS_WHOLE_HOSTED_CONSTRUCTION_ONLY",
    review_input:inputPin,checks:rows.length,complete_checks:rows,
    whole_read_file_count:facts.length,whole_read_bytes:facts.reduce((a,r)=>a+r.actual.bytes,0),
    complete_inputs:facts,controls:31,positive_controls:3,rejection_controls:28,
    planned_actual_supervisor_children:30,planned_typed_record_refusals:10,
    bridge_literal_groups:4,preserved_bridge_functions:22,
    whole_source_functions:29,whole_bridge_functions:26,
    complete_call_boundary_regions:retainedFunctions,
    actual_CPython_executed:false,actual_supervisor_children_executed:false,
    actual_HIA_compiler:false,actual_native:false,actual_Torch:false,
    original_logs_or_archives_opened:false,refs_modified:false,
    actual_source_and_native_qualification_pending:true
  };
}
