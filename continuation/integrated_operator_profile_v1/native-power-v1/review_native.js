(async function reviewIntegratedPortablePowerNative(readWholePinnedBlob, identityUTF8) {
  const DERIVATION = {"path":"continuation/integrated_operator_profile_v1/native-power-v1/complete-derivation.json","blob_sha":"884bcf81313b29733177a51bc42767e9d808e648","bytes":12822,"sha256":"7eb1829f49d0854d9bc59578fab690a388206538c64f30e6179f71fd57fe1cd8"};
  const checks = [], whole = [], cache = new Map();
  function need(ok, message) { if (!ok) throw Error(message); checks.push(message); }
  function same(a, b) {
    if (typeof a !== typeof b || a === null || b === null) return a === b;
    if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b) &&
      a.length === b.length && a.every((v, i) => same(v, b[i]));
    if (typeof a === "object") return Object.keys(a).length === Object.keys(b).length &&
      Object.keys(a).every(k => Object.hasOwn(b, k) && same(a[k], b[k]));
    return a === b;
  }
  function id3(p) { return Object.fromEntries(["blob_sha", "bytes", "sha256"].map(k => [k, p[k]])); }
  function definitions(raw) {
    const starts = [...raw.matchAll(/^(?:(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)\b|if __name__\s*==|[A-Za-z_]\w*\s*(?::[^=\n]+)?=(?!=))/gm)], out = {};
    for (let i = 0; i < starts.length; i++) if (starts[i][1])
      out[starts[i][1]] = raw.slice(starts[i].index, i + 1 < starts.length ? starts[i + 1].index : raw.length).trimEnd() + "\n";
    return out;
  }
  function register(p, raw) {
    const key = p.path + "@" + p.blob_sha;
    if (cache.has(key)) return cache.get(key);
    need(typeof raw === "string", "whole UTF-8 input: " + p.path);
    const id = identityUTF8(raw);
    for (const name of ["blob_sha", "bytes", "sha256"])
      need(id[name] === p[name], "complete " + name + ": " + key);
    cache.set(key, raw); whole.push(p); return raw;
  }
  async function read(p) {
    const key = p.path + "@" + p.blob_sha;
    return cache.has(key) ? cache.get(key) : register(p, await readWholePinnedBlob(p));
  }
  async function ordered(pins) {
    const results = await Promise.allSettled(pins.map(p => readWholePinnedBlob(p)));
    for (let i = 0; i < pins.length; i++) {
      if (results[i].status !== "fulfilled") throw Error("whole " + pins[i].path + ": " + results[i].reason);
      register(pins[i], results[i].value);
    }
  }
  const D = JSON.parse(await read(DERIVATION));
  need(D.schema === "heptatorch.integrated-portable-power.native-derivation.v1", "exact finite native derivation schema");
  need(D.program.edits.length === 1, "one complete SUPPORT constant edit");
  await ordered([D.program.before, D.program.after, D.support, D.functional_input,
    D.producer.program, D.producer.input, D.original_functional_input, D.original_cases]);
  const prior = await read(D.program.before), current = await read(D.program.after), e = D.program.edits[0];
  need(Object.keys(e).sort().join(",") === "after,before,count", "exact complete literal record shape");
  need(typeof e.before === "string" && typeof e.after === "string" && e.before !== e.after &&
    e.before.startsWith("SUPPORT = {\n") && e.after.startsWith("SUPPORT = {\n") &&
    e.before.endsWith("}\n") && e.after.endsWith("}\n") && e.count === 1, "only the complete fixed support dictionary");
  need(prior.split(e.before).length - 1 === 1 && current.split(e.after).length - 1 === 1,
    "unique complete forward and inverse support literal");
  need(prior.replace(e.before, e.after) === current, "entire native source forward equality");
  need(current.replace(e.after, e.before) === prior, "entire native source inverse equality");
  const a = definitions(prior), b = definitions(current), names = Object.keys(a);
  need(same(names, ["load_support", "make_public_run", "verify_transport", "read_native", "run_native", "main"]) &&
    same(Object.keys(b), names), "same six entire original native definitions");
  for (const name of names) {
    need(a[name] === b[name], "complete original function preserved: " + name);
    need(same(identityUTF8(a[name]), D.program.unchanged_complete_definitions[name]), "whole function identity: " + name);
  }
  need(same(JSON.parse(e.after.slice("SUPPORT = ".length)), D.support), "current support constant is the complete fixed portable provider");
  const I = JSON.parse(await read(D.functional_input)), PI = JSON.parse(await read(D.producer.input)),
    OI = JSON.parse(await read(D.original_functional_input)), CASES = JSON.parse(await read(D.original_cases));
  need(same(I.programs.native, D.program.after) && same(I.programs.support, D.support), "final parent input binds this exact native and portable support");
  need(same(I.programs.profile, D.producer.program) && same(I.inputs.profile, D.producer.input), "final input binds complete immutable integrated producer");
  need(I.profile === D.profile && PI.profile === D.profile, "one explicit integrated source profile");
  need(same(I.source_runtime, PI.after_runtime) && same(I.source_runtime, D.source_runtime), "whole a2bc runtime identity retained");
  need(same(I.client14, PI.client14) && Object.keys(I.client14).length === 14, "complete same fourteen integrated clients");
  need(same(I.cases, D.original_cases) && same(I.cases, OI.cases), "original case packet identity unchanged");
  need(same(I.forms, OI.forms) && same(I.forms, ["method", "function", "operator"]) &&
    I.case_count === 37 && I.primary_calls === 111, "same37 recipes and three forms111 calls");
  need(I.overload === OI.overload && I.overload === "pow.Tensor_Tensor" &&
    I.dtype === "int64" && I.requires_grad === false, "same finite signed-I64 Tensor/Tensor no-grad scope");
  need(CASES.profile === "operator-inputs-gc-i64-tensor-power-v1" &&
    CASES.case_count === 37 && CASES.primary_calls === 111 && CASES.cases.length === 37,
    "case packet keeps its historical source profile without changing recipes");
  need(same(I.cases, D.original_cases) && CASES.expected_refusals === 0,
    "same successful ordinary case population, no invented refusal fixture");
  const S = definitions(await read(D.support)), B = definitions(await read(D.producer.program));
  const originalSupport = JSON.parse(e.before.slice("SUPPORT = ".length));
  const OS = definitions(await read(originalSupport));
  for (const name of ["utility", "pin3", "values", "routes", "profile_binding", "inspect_reference", "artifacts"])
    need(S[name] === OS[name], "entire original native support function: " + name);
  need(S.profile_read === D.complete_profile_read_body, "portable support carries the exact complete integrated profile reader adapter");
  need(S.profile_read.includes('modules["profile"].read_profile(') &&
    S.profile_read.includes('profile=PROFILE'), "actual full producer read invoked");
  for (const predicate of [
    'value["schema"] == "heptatorch.integrated-operator-profile.readback.v1"',
    'dict(functions=4230, blocks=43460, instructions=199784)',
    'value["units"] == 53 and value["external_calls"] == 22463',
    'value["all44_original_objects_exact_each"] is True',
    'value["all108_tool_processes_stopped"] is True',
    'value["all114_product_instances_read"] is True',
    'value["all57_products_equal"] is True',
    'value["complete_client14"].items()'
  ]) need(S.profile_read.includes(predicate), "complete production binding: " + predicate);
  need(B.read_profile.includes('read_source(repository, I, input_pin, custody, output / "source"') &&
    B.read_profile.includes('verify_cold(api(), custody, C, source_root') &&
    B.read_profile.includes('read_output_tree(custody, output, report["complete_output_tree"])'),
    "immutable producer actually reads source, two cold builds, and complete product tree");
  need(S.bootstrap.startsWith("def bootstrap(repository, input_path, input_sha256, role, *, site=False):") &&
    S.bootstrap.includes("return A, custody, I, root, bodies, modules, cases"), "exact original bootstrap arguments and seven returned slots");
  need(S.bootstrap.includes('I["schema"] == "' + I.schema + '"') &&
    S.bootstrap.includes('and cases["profile"] == CASE_PROFILE') &&
    S.bootstrap.includes('(NATIVE_PREFIX if role == "native" else PREFIX)'),
    "actual bootstrap accepts this schema, original case origin, and independent native path");
  const supportRaw = await read(D.support);
  for (const key of [...new Set([...supportRaw.matchAll(/\bI\["([^"]+)"\]/g)].map(m => m[1]))].sort())
    need(Object.hasOwn(I, key), "every literal top-level support input key exists: " + key);
  for (const member of D.support_members)
    need(member === "COMMIT" || typeof S[member] === "string", "native support member exists: " + member);
  need(b.run_native.startsWith("def run_native(repository, input_path, input_sha256, profile_root, request_path, reference_output, output):") &&
    b.read_native.startsWith("def read_native(repository, input_path, input_sha256, profile_root, request_path, reference_output, output):"),
    "seven native run/read positional arguments unchanged");
  need(b.run_native.includes("profile = S.profile_read(") && b.run_native.includes("after = S.profile_read(") &&
    b.read_native.includes("profile = S.profile_read("), "full profile read before, after, and stopped replay");
  need(b.make_public_run.includes('value["version"]') && b.make_public_run.includes('value["signed_values"]') &&
    b.make_public_run.includes('"current-operation-failure.json"'), "original pre-comparison observations and version/value predicates preserved");
  need(b.read_native.includes('expected["default"]') && b.read_native.includes('expected["version"]') &&
    b.read_native.includes('expected["signed_values"]'), "whole value/layout/version comparator preserved");
  need(b.read_native.includes('all37_eight_table_zero_conditions_replayed=True') &&
    b.read_native.includes('all_original_Owner_bytes_read=True'), "all original full Owner and zero conditions preserved");
  need(b.verify_transport.includes('len(records) == len(target_frames) == 111') &&
    b.verify_transport.includes('"clean_eof"') && b.verify_transport.includes('"automatic_request_retry"'),
    "all111 full native operation frames and original termination/retry predicates preserved");
  const indexed = new Map(I.files.map(p => [p.path, p]));
  need(I.files.length === I.file_count && I.files.filter(p => p.path.endsWith(".py")).length === I.python_count &&
    I.files.reduce((n, p) => n + p.bytes, 0) === I.full_file_bytes, "complete final input descriptor census");
  need(same(I.files.map(p => p.path), [...new Set(I.files.map(p => p.path))].sort()), "unique ordinal final dependency paths");
  for (const [role, p] of Object.entries(I.programs)) need(same(indexed.get(p.path), p), "fixed program role: " + role);
  for (const [role, p] of Object.entries(I.inputs)) need(same(indexed.get(p.path), p), "fixed input role: " + role);
  for (const p of PI.files) need(same(indexed.get(p.path), p), "whole integrated producer dependency: " + p.path);
  need(I.native_seconds === 600 && I.reference_seconds === 600 && I.profile_read_seconds === 600,
    "original native, reference, and profile read deadlines unchanged");
  need(D.qualification.actual_CPython === false && D.qualification.actual_Torch === false &&
    D.qualification.actual_HIA === false && D.qualification.numeric_qualification_transferred === false,
    "source review grants no execution or numerical qualification");
  return {schema:"heptatorch.integrated-portable-power.native-hosted-review.v1",
    status:"PASS_COMPLETE_NATIVE_SOURCE_AND_PROFILE_INTERFACE_REVIEW_ONLY",
    program:D.program.after,support:D.support,functional_input:D.functional_input,
    producer:D.producer,source_runtime:D.source_runtime,client14:I.client14,
    checks:checks.length,complete_checks:checks,whole_inputs:whole,
    whole_count:whole.length,whole_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    unchanged_complete_definitions:D.program.unchanged_complete_definitions,
    original_case_packet:D.original_cases,cases:37,forms:I.forms,primary_calls:111,
    final_runtime_descriptor_census:{files:I.file_count,python:I.python_count,bytes:I.full_file_bytes},
    all_final_runtime_bodies_reread_by_this_review:false,
    actual_CPython:false,actual_Torch:false,actual_HIA:false,
    numeric_qualification_transferred:false,protocol_or_memory_tests_added:false};
})
