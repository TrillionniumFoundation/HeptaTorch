"use strict";
return async function reviewBatchBinding(IO, H, RI) {
  const checks = [];
  const whole = [];
  const cache = new Map();
  const canonical = value => JSON.stringify(value, function (key, item) {
    if (item && typeof item === "object" && !Array.isArray(item))
      return Object.fromEntries(Object.keys(item).sort().map(k => [k, item[k]]));
    return item;
  });
  const same = (a, b) => canonical(a) === canonical(b);
  function check(ok, label) {
    if (!ok) throw new Error("batch binding review: " + label);
    checks.push(label);
  }
  function pin3(pin) {
    return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};
  }
  function validPin(pin, label) {
    check(pin && same(Object.keys(pin).sort(), ["blob_sha","bytes","path","sha256"]), label + " exact pin fields");
    check(typeof pin.path === "string" && pin.path.length > 0
      && !pin.path.startsWith("/") && !pin.path.includes("//")
      && !pin.path.split("/").some(x => x === "." || x === "..")
      && /^[0-9a-f]{40}$/.test(pin.blob_sha)
      && /^[0-9a-f]{64}$/.test(pin.sha256)
      && Number.isSafeInteger(pin.bytes) && pin.bytes >= 0, label + " complete pin");
  }
  async function read(pin) {
    validPin(pin, pin.path || "unnamed");
    if (cache.has(pin.path)) {
      check(same(cache.get(pin.path).pin, pin), "one whole identity at " + pin.path);
      return cache.get(pin.path).raw;
    }
    const raw = await IO.read(pin);
    check(typeof raw === "string" && same(H.identity(raw), pin3(pin)), "whole three identities " + pin.path);
    cache.set(pin.path, {pin, raw});
    whole.push(pin);
    return raw;
  }
  function count(raw, literal) {
    check(typeof literal === "string" && literal.length > 0, "nonempty exact literal");
    return raw.split(literal).length - 1;
  }
  function replaceUnique(raw, before, after, label) {
    check(count(raw, before) === 1, label + " unique source");
    return raw.replace(before, after);
  }
  function oneLineJSON(raw, name) {
    const rows = raw.split("\n").filter(line => line.startsWith(name + " = "));
    check(rows.length === 1, "one complete JSON constant " + name);
    return JSON.parse(rows[0].slice(name.length + 3));
  }
  function stageRows(raw, allowUnbound) {
    const start = "STAGE_ROWS = (\n", end = "\n)\nBASE_CONV = ";
    check(count(raw, start) === 1 && count(raw, end) === 1, "one ordered stage row region");
    const body = raw.slice(raw.indexOf(start) + start.length, raw.indexOf(end));
    return body.split("\n").map((line, index) => {
      if (allowUnbound && line === "    None,") return null;
      check(/^    \{.*\},$/.test(line), "whole JSON stage row " + index);
      return JSON.parse(line.slice(4, -1));
    });
  }
  function findPin(value, target) {
    if (!value || typeof value !== "object") return false;
    if (!Array.isArray(value) && value.path === target.path
        && value.blob_sha === target.blob_sha && value.bytes === target.bytes
        && value.sha256 === target.sha256) return true;
    return Object.values(value).some(v => findPin(v, target));
  }
  function definition(defs, name) {
    const items = defs.filter(d => d.name === name && d.indent === 0);
    check(items.length === 1, "one complete top-level definition " + name);
    return items[0];
  }
  function argumentsOf(body) {
    const match = body.match(/(?:^|\n)def\s+[A-Za-z_][A-Za-z0-9_]*\(([\s\S]*?)\):\n/);
    check(!!match, "complete ordinary Python signature");
    return match[1].split(",").map(x => x.trim()).filter(Boolean);
  }
  function containsAll(raw, needles, label) {
    for (const needle of needles) check(raw.includes(needle), label + ": " + needle);
  }

  check(RI.schema === "heptatorch.main64-final-source-cascade.author-review-input.v1", "review input schema");
  check(RI.final_binding_author === "native_activation" && RI.independent_final_review === "root",
        "authored final binding is not labelled independent peer");
  const draft = await read(RI.original_draft);
  const beforeAlias = await read(RI.retained_before);
  const program = await read(RI.program);
  const inputRaw = await read(RI.input);
  const derivationRaw = await read(RI.derivation);
  const parserRaw = await read(RI.python_definition_parser);
  const priorRulesRaw = await read(RI.prior_independent_rule_plan);
  const I = JSON.parse(inputRaw), D = JSON.parse(derivationRaw);
  const priorRules = JSON.parse(priorRulesRaw);
  check(beforeAlias === draft, "retained complete before equals actual v2 draft");
  check(same(D.before.original, RI.original_draft)
    && same(D.before.retained_complete_alias, RI.retained_before)
    && same(D.after.program, RI.program) && same(D.after.input, RI.input), "derivation whole endpoints");
  check(same(Object.keys(I).sort(), RI.expected_input_fields.slice().sort()), "exact twelve input fields");
  check(I.schema === "heptatorch.main64-final-source-cascade.input.v1"
    && I.profile === RI.expected_profile && same(I.program, RI.program), "executing batch authority");
  check(I.process_seconds === RI.expected_seconds && RI.expected_seconds === 600, "unchanged six-hundred-second cap");
  check(same(I.original14_limits, RI.original14_limits)
    && Object.keys(I.original14_limits).length === 14, "all fourteen original limits");
  check(same(I.qualification, {
    actual_batch_runtime_measured:false,cold_build_executed:false,native_executed:false,
    Torch_executed:false,numerical_qualification:false,compatibility_qualification:false,
    qualification_transferred:false
  }), "exact SOURCE-only qualification");
  const rows = stageRows(program, false), draftRows = stageRows(draft, true);
  const base = oneLineJSON(program, "BASE_CONV");
  check(Array.isArray(I.stage_rows) && same(rows, I.stage_rows), "actual JSON list equals eight bound rows");
  check(same(rows.map(row => row.name), RI.expected_stage_names) && rows.length === 8, "fixed eight-stage order");
  check(same(rows.slice(0,6), draftRows.slice(0,6))
    && draftRows[6] === null && draftRows[7] === null, "only final two original None rows bound");
  check(same(base, oneLineJSON(draft, "BASE_CONV")) && same(base, I.base_conv), "BASE_CONV whole constant unchanged");
  check(same(oneLineJSON(program, "ORIGINAL_LIMITS"), RI.original14_limits), "program fourteen limits equal input");

  const expectedOldDoc = "UNBOUND INTERFACE DRAFT. The last two STAGE_ROWS entries are None.\n"
    + "No executable profile exists until the actual BatchNorm and seven-function\n"
    + "producer identities and the full runtime census are sealed and reviewed.";
  const expectedNewDoc = "The two final stages bind the complete published BatchNorm and sealed seven-function\n"
    + "SOURCE producers. The exact runtime union is fixed by the companion input.\n"
    + "This SOURCE batch creates no cold, native, Torch or compatibility qualification.";
  const expectedOps = [
    {before:expectedOldDoc,after:expectedNewDoc},
    {before:"    None,\n    None,\n",after:rows.slice(6).map(row => "    " + JSON.stringify(row) + ",\n").join("")},
    {before:"\ndef deadline():\n",after:"\n@contextlib.contextmanager\ndef deadline():\n"}
  ];
  check(D.literal_operations.length === expectedOps.length && D.unique_literal_operations === 3, "exact three literal regions");
  for (let i=0;i<expectedOps.length;i++)
    check(D.literal_operations[i].before === expectedOps[i].before
      && D.literal_operations[i].after === expectedOps[i].after, "permitted complete literal " + i);
  let forward = draft;
  for (let i=0;i<expectedOps.length;i++) forward = replaceUnique(forward, expectedOps[i].before, expectedOps[i].after, "forward " + i);
  check(forward === program, "whole v2 to final program equality");
  let reverse = program;
  for (let i=expectedOps.length-1;i>=0;i--) reverse = replaceUnique(reverse, expectedOps[i].after, expectedOps[i].before, "reverse " + i);
  check(reverse === draft, "whole final to v2 inverse equality");

  const parse = Function(parserRaw + ";return {completePythonDefinitions};")().completePythonDefinitions;
  const oldDefs = parse(draft), newDefs = parse(program);
  check(oldDefs.length === 18 && newDefs.length === oldDefs.length, "same eighteen complete Python definitions");
  const functionFacts = [];
  for (let i=0;i<oldDefs.length;i++) {
    const old = oldDefs[i], after = newDefs[i];
    check(old.name === after.name && old.indent === after.indent, "complete definition order " + old.name);
    const normalized = old.name === "deadline" ? after.body.replace(/^@contextlib\.contextmanager\n/, "") : after.body;
    check(normalized === old.body, "whole original statement body " + old.name);
    functionFacts.push({
      name:old.name,indent:old.indent,before:H.identity(old.body),after:H.identity(after.body),
      entire_definition_unchanged:old.body === after.body,statement_body_unchanged:true,
      added_decorator:old.name === "deadline" ? "contextlib.contextmanager" : null
    });
  }
  check(same(functionFacts, D.complete_function_definitions), "complete function facts exactly match derivation");
  check(functionFacts.filter(x => x.entire_definition_unchanged).length === 17
    && D.unchanged_full_definition_count === 17 && D.unchanged_statement_body_count === 18,
    "seventeen whole definitions and all eighteen statement bodies preserved");

  const deadline = definition(newDefs, "deadline").body;
  const main = definition(newDefs, "main").body;
  const bind = definition(newDefs, "bind").body;
  const run = definition(newDefs, "run_source").body;
  const readSource = definition(newDefs, "read_source").body;
  const calculate = definition(newDefs, "calculate").body;
  const checked = definition(newDefs, "checked_read").body;
  const stageArguments = definition(newDefs, "stage_arguments").body;
  check(draft.includes("import contextlib\n") && program.includes("import contextlib\n"), "real contextlib import already present");
  check(count(program, "@contextlib.contextmanager\n") === 1
    && deadline.startsWith("@contextlib.contextmanager\ndef deadline():\n")
    && !/^deadline\s*=/m.test(program), "actual decorator wraps the exact generator, no later reassignment");
  check(count(definition(oldDefs,"deadline").body, "yield\n") === 1
    && !definition(oldDefs,"deadline").body.includes("@contextlib.contextmanager"), "prior draft plain generator defect acknowledged");
  containsAll(deadline, [
    "old_handler = signal.getsignal(signal.SIGALRM)",
    "old_timer = signal.getitimer(signal.ITIMER_REAL)",
    'require(old_timer == (0.0, 0.0), "no existing timer may be displaced")',
    "began = time.monotonic()", "expired = False", "nonlocal expired", "expired = True",
    "signal.signal(signal.SIGALRM, alarm_expired)",
    "signal.setitimer(signal.ITIMER_REAL, CAP_SECONDS)\n        yield",
    "if expired or time.monotonic() - began >= CAP_SECONDS:",
    "finally:\n        signal.setitimer(signal.ITIMER_REAL, 0.0)\n        signal.signal(signal.SIGALRM, old_handler)\n        signal.setitimer(signal.ITIMER_REAL, *old_timer)"
  ], "complete unchanged deadline");
  const completeContext = "    with deadline():\n"
    + "        bound = bind(args.repository, args.input, args.input_sha256)\n"
    + "        scope = Path(args.scope).resolve(strict=True)\n"
    + "        output = Path(args.output).resolve()\n"
    + '        result = (run_source if args.mode == "run" else read_source)(bound, scope, output)\n';
  check(main.includes(completeContext)
    && main.indexOf("sys.stdout.buffer.write") > main.indexOf(completeContext) + completeContext.length,
    "decorated generator is actually entered; full bind/run/read precede normal context exit and success stdout");
  check(D.prior_review_correction.earlier_finite_v2_review_missed_missing_contextmanager === true
    && D.prior_review_correction.final_authored_package_not_claimed_independent_peer === true,
    "earlier review omission and current author role accurately recorded");

  check(same(argumentsOf(bind), ["repository","input_path","input_sha256"])
    && bind.includes("return root, R, I, input_fact, tuple(stages)"), "actual batch three-argument bind returns five slots");
  check(same(argumentsOf(run), ["bound","scope","output"])
    && same(argumentsOf(readSource), ["bound","scope","output"]), "actual batch run/read each take three arguments");
  containsAll(bind, [
    "final_binding = S.bind(root, root / last[\"input\"][\"path\"], last[\"input\"][\"sha256\"])",
    "R = final_binding[2]", "for index in range(7, -1, -1):",
    "current_binding[2] is R", "R.same(fact, current_binding[5])",
    "R.same(S.PARENT, parent[\"program\"])",
    "R.same(S.PARENT_INPUT, parent[\"input\"])",
    "S, current_binding = current_binding[1], current_binding[3]",
    "stages.reverse()", "R.same(base_input_fact, current_binding[5])",
    'R.same(I["stage_rows"], list(STAGE_ROWS))',
    'for pin in final_binding[4]["files"]:', 'for row in (*STAGE_ROWS, BASE_CONV):',
    'add(I["program"])', 'raw, _ = R.complete(path, pin)',
    'compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'
  ], "exact original binding and complete runtime union");
  containsAll(stageArguments, [
    "previous = [paths[name] for name in BASE_DIRS + NAMES[:index]]",
    "return (*bound[4][index][2], *previous, paths[NAMES[index]])"
  ], "real original six-slot positional expansion");

  const actualStageFacts = [];
  const actualInputs = [];
  for (let index=0;index<rows.length;index++) {
    const row = rows[index], parent = index ? rows[index-1] : base;
    for (const role of ["program","input","ready"]) {
      validPin(row[role], row.name + "." + role);
      check(row[role].bytes > 0, row.name + "." + role + " nonempty program/input/READY");
    }
    const sraw = await read(row.program), iraw = await read(row.input), readyRaw = await read(row.ready);
    const si = JSON.parse(iraw), ready = JSON.parse(readyRaw), defs = parse(sraw);
    actualInputs.push(si);
    check(same(si.program,row.program) && si.profile === row.profile, row.name + " actual input program/profile");
    check(same(si.parent_program,parent.program) && same(si.parent_input,parent.input)
      && same(si.parent_ready,parent.ready), row.name + " complete adjacent parent P/I/READY");
    check(same(oneLineJSON(sraw,"PARENT"),parent.program)
      && same(oneLineJSON(sraw,"PARENT_INPUT"),parent.input)
      && oneLineJSON(sraw,"PROFILE") === row.profile, row.name + " actual program constants");
    check(findPin(ready,row.program) && findPin(ready,row.input), row.name + " complete READY binds P/I");
    check(same(si.original14_limits,RI.original14_limits), row.name + " original fourteen limits");
    const bd=definition(defs,"bind").body, rn=definition(defs,"run_source").body, rd=definition(defs,"read_source").body;
    const runArgs=argumentsOf(rn), readArgs=argumentsOf(rd), boundArgs=runArgs.slice(0,6);
    check(same(argumentsOf(bd),["repository","input_path","input_sha256"]), row.name + " actual three-argument bind");
    check(runArgs.length === 13+index && same(runArgs,readArgs), row.name + " actual original run/read arity");
    check(same(runArgs.slice(6),RI.expected_directory_parameter_names.slice(0,6+index).concat(["output"])),
      row.name + " complete positional directory order");
    check(bd.includes("return " + boundArgs.join(", ")), row.name + " actual six-slot return");
    const predecessor=boundArgs[3];
    check(bd.includes(predecessor + " = P.bind(root, root / PARENT_INPUT[\"path\"], PARENT_INPUT[\"sha256\"])")
      && bd.includes("R = " + predecessor + "[2]"), row.name + " actual parent recursion and shared R module");
    const returned=rn.match(/return read_source\(([\s\S]*?)\)\s*$/);
    check(returned && same(returned[1].split(",").map(s=>s.trim()).filter(Boolean),runArgs),
      row.name + " run returns complete original readback on identical arguments");
    check(rd.includes('\"status\": \"' + row.read_status + '\"')
      && rd.includes('\"report\": {\"fact\": fact, \"value\": value}')
      && rd.includes('\"profile\": PROFILE') && rd.includes('\"public_source_merge_complete\": True'),
      row.name + " real stopped status and full original report shape");
    containsAll(rd, ['raw == R.encode(value)', 'R.same(R.decode(raw), value)',
      '\"native_executed\": False','\"Torch_executed\": False','\"numerical_qualification\": False',
      '\"compatibility_qualification\": False','\"qualification_transferred\": False'], row.name + " original read guards");
    actualStageFacts.push({
      name:row.name,program:row.program,bind_parameters:argumentsOf(bd),bind_return:boundArgs,
      run_parameters:runArgs,read_parameters:readArgs,positional_arguments:runArgs.length,
      original_run_returns_original_complete_read:true,
      original_bodies:{bind:H.identity(bd),run_source:H.identity(rn),read_source:H.identity(rd)}
    });
  }
  for (const role of ["program","input","ready"]) check(base[role].bytes > 0, "base Conv nonempty " + role);
  const baseProgram = await read(base.program);
  const baseInputRaw = await read(base.input), baseReadyRaw = await read(base.ready);
  const baseI = JSON.parse(baseInputRaw), baseReady = JSON.parse(baseReadyRaw), baseDefs=parse(baseProgram);
  check(same(baseI.program,base.program) && findPin(baseReady,base.program) && findPin(baseReady,base.input),
    "complete original Conv P/I/READY");
  check(argumentsOf(definition(baseDefs,"run_source").body).length === 12
    && argumentsOf(definition(baseDefs,"read_source").body).length === 12, "unchanged actual Conv parent twelve-argument API");
  check(same(actualStageFacts,D.original_source_stages), "derivation matches all twenty-four full original API bodies");

  const expected = new Map();
  function add(pin,label) {
    validPin(pin,label);
    check(!expected.has(pin.path) || same(expected.get(pin.path),pin), "runtime identity agreement " + pin.path);
    if (pin.bytes === 0) check(same(pin3(pin),H.identity("")), "whole empty-file identity " + pin.path);
    expected.set(pin.path,pin);
  }
  const finalInput = actualInputs[7];
  check(finalInput.files.length === finalInput.file_count, "complete final-seven runtime count");
  for (const pin of finalInput.files) add(pin, "final-seven runtime " + pin.path);
  for (const row of rows.concat([base]))
    for (const role of ["program","input","ready"]) add(row[role], row.name + "." + role);
  add(RI.program,"executing batch");
  const union = [...expected.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  check(same(I.files,union), "entire exact sorted runtime union, with no missing or extra path");
  check(I.file_count === union.length && I.python_count === union.filter(pin=>pin.path.endsWith(".py")).length
    && I.full_file_bytes === union.reduce((n,pin)=>n+pin.bytes,0), "dynamic complete runtime census");
  const finalMap = new Map(finalInput.files.map(pin=>[pin.path,pin]));
  for (let j=0;j<actualInputs.length;j++)
    for (const pin of actualInputs[j].files)
      check(finalMap.has(pin.path) && same(finalMap.get(pin.path),pin), "whole descriptor inheritance " + j + ":" + pin.path);
  for (const pin of baseI.files)
    check(finalMap.has(pin.path) && same(finalMap.get(pin.path),pin), "whole base descriptor inheritance " + pin.path);
  const added = union.filter(pin=>!finalMap.has(pin.path));
  check(same(added,D.runtime_union.additional_paths)
    && D.runtime_union.file_count === I.file_count
    && D.runtime_union.python_count === I.python_count
    && D.runtime_union.full_file_bytes === I.full_file_bytes, "derivation exact runtime additions and census");

  containsAll(checked, [
    "result = S.read_source(*stage_arguments(bound, scope, output, index))",
    'set(report) == {"fact", "value"}',
    'R.same(fact, report["fact"]) and raw == R.encode(report["value"])',
    'R.same(R.decode(raw), report["value"])',
    'report["value"]["source82_count"] == 82',
    'report["value"]["client14_count"] == 14',
    'report["value"]["cold_build_executed"] is False'
  ], "unmodified complete original read admission");
  containsAll(run, [
    "produced = S.run_source(*stage_arguments(bound, scope, output, index))",
    "readback = checked_read(bound, scope, output, index)",
    "require(R.same(produced, readback)",
    'R.write_new(output / "REPORT.json", R.encode(value))',
    'saved, fact = R.complete(output / "REPORT.json")',
    "return dict(status=SAVED_STATUS", "independent_batch_report_recomputed=False",
    "except BaseException as error:", "traceback=traceback.format_exc()",
    'R.write_new(output / "FAILURE.json", R.encode(failure))',
    "except BaseException as secondary:",
    'error.add_note("Original failure preservation also failed: " + repr(secondary))',
    "        raise\n"
  ], "unmodified run and original failure preservation");
  check(!run.includes("status=READ_STATUS"), "saved run never claims independent stopped batch read");
  containsAll(calculate, [
    "for index, (row, S, stage_binding) in enumerate(stages):",
    "result = checked_read(bound, scope, output, index)",
    'R.inventory(output) == ["REPORT.json"]'
  ], "independent batch calculation fully rechecks all eight original readers");
  containsAll(readSource, [
    "value = calculate(bound, scope, output)",
    'raw, fact = R.complete(output / "REPORT.json")',
    "raw == R.encode(value) and R.same(R.decode(raw), value)",
    "return dict(status=READ_STATUS", "independent_batch_report_recomputed=True"
  ], "only independent read returns STOPPED after full byte/value equality");
  check(count(run,"checked_read(") === 1 && count(calculate,"checked_read(") === 1
    && count(run,"S.run_source(") === 1 && rows.length === 8,
    "eight original runs, eight wrapper run reads, eight independent batch reads; original nested work untouched");
  check(D.deadline.seconds === 600 && D.deadline.actual_batch_runtime_measured === false
    && D.read_cost_and_status.no_claim_600_seconds_is_sufficient === true,
    "deadline declared, duration not measured");
  check(D.qualification.actual_CPython_executed === false
    && D.qualification.actual_SOURCE_batch_executed === false
    && D.qualification.original_stage_implementations_modified === false,
    "small static review does not promote execution qualification");

  return {
    schema:"heptatorch.main64-final-source-cascade.author-binding-review.v1",
    status:"PASS_COMPLETE_STATIC_BATCH_BINDING_REVIEW",
    authorship:{final_binding_and_this_review_author:"native_activation",independent_final_review:"root"},
    program:RI.program,input:RI.input,derivation:RI.derivation,
    checks:checks.length,whole_files:whole.length,whole_file_bytes:whole.reduce((n,pin)=>n+pin.bytes,0),
    complete_whole_reads:whole,
    exact_literal_regions:expectedOps.length,
    complete_forward_and_reverse_equal:true,
    complete_python_definitions:functionFacts,
    original_stage_interfaces:actualStageFacts,
    base_conv:base,
    runtime:{files:I.file_count,python_files:I.python_count,full_file_bytes:I.full_file_bytes,
      final_seven_files:finalInput.files.length,added_paths:added,
      descriptors_complete:true,runtime_bodies_reread:false},
    deadline:{seconds:600,decorator_actually_wraps_generator:true,with_calls_decorated_definition:true,
      original_body_unchanged:true,permanent_expiration:true,success_only_after_normal_context_exit:true,
      original_handler_timer_restored:true,measured_runtime:null},
    status_contract:{run:"PASS_SAVED_EIGHT_SOURCE_STAGES_REQUIRING_INDEPENDENT_BATCH_READ",
      run_independent_batch_report_recomputed:false,read:"PASS_COMPLETE_STOPPED_EIGHT_SOURCE_STAGES",
      read_independent_batch_report_recomputed:true,original_full_readbacks_preserved:true,
      original_complete_report_facts_and_values_checked:true},
    prior_v2_review_omission:{missing_contextmanager_previously_missed:true,
      final_binding_corrects_the_actual_entry_defect:true,
      prior_rule_plan:RI.prior_independent_rule_plan,prior_rules_read_complete:true},
    qualification:{JavaScript_static_checks:true,CPython_executed:false,SOURCE_batch_executed:false,
      whole_runtime_reread:false,cold_executed:false,native_executed:false,Torch_executed:false,
      numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,
      no_success_fixture:true,no_Actions_or_log_or_artifact_access:true,refs_written:false}
  };
};
