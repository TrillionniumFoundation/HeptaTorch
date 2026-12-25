async function reviewPortableAcquisition(IO, H, RI) {
  const checks = [], whole = [], bodies = new Map();
  function need(ok, name, evidence) {
    if (!ok) throw new Error(name);
    checks.push({name, evidence: evidence === undefined ? true : evidence});
  }
  function canonical(v) {
    if (Array.isArray(v)) return v.map(canonical);
    if (v && typeof v === "object") return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));
    return v;
  }
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  function account(p,raw,assembled=false) {
    need(same(H.identity(raw),pin3(p)),"complete three identities: "+p.path);
    const old=bodies.get(p.path);
    need(old===undefined || old===raw,"unique complete path bytes: "+p.path);
    bodies.set(p.path,raw);
    whole.push({...p,assembled});
    return raw;
  }
  async function read(p) { return account(p,await IO.read(p)); }
  function assignments(raw,name) {
    const at=raw.indexOf("\n"+name+" = {");
    need(at>=0,"fixed complete descriptor assignment "+name);
    const end=raw.indexOf("\n}",at);
    need(end>at,"complete descriptor closing "+name);
    return JSON.parse(raw.slice(raw.indexOf("{",at),end+2));
  }
  function def(raw,name) {
    const start=raw.indexOf("def "+name+"(");
    need(start>=0 && (start===0 || raw[start-1]==="\n"),"complete function start "+name);
    const tail=raw.slice(start);
    const points=[tail.indexOf("\ndef ",1),tail.indexOf("\nclass ",1),tail.indexOf('\nif __name__',1)].filter(i=>i>=0);
    const text=points.length?tail.slice(0,Math.min(...points)):tail;
    need(text.endsWith("\n"),"complete function text "+name);
    return text;
  }
  function includes(raw, parts, name) {
    for(const part of parts) need(raw.includes(part),name+": "+part);
  }
  need(RI.schema==="heptatorch.portable-source.acquisition-review-input.v1","fixed review input schema");
  const I=JSON.parse(await read(RI.input));
  const idx=JSON.parse(await read(RI.wheel_index));
  need(idx.parts.length===6 && idx.identity.bytes===2227036,"all six original wheel-list slices");
  let joined="",offset=0;
  for(let n=0;n<idx.parts.length;n++) {
    const p=idx.parts[n];
    need(p.ordinal===n && p.byte_offset===offset,"exact original wheel slice order "+n);
    const raw=await read(p.pin); joined+=raw; offset+=p.pin.bytes;
  }
  const wheel={path:idx.original_path,...idx.identity};
  account(wheel,joined,true);
  const names=I.files.map(p=>p.path);
  need(same(names,[...new Set(names)].sort()),"exact ordered unique35 execution paths");
  need(names.length===35 && I.file_count===35 && I.python_files===15 && I.file_bytes===3026533,
       "complete35/15/3026533 closure", {files:I.file_count,python:I.python_files,bytes:I.file_bytes});
  need(I.files.reduce((n,p)=>n+p.bytes,0)===I.file_bytes && names.filter(n=>n.endsWith(".py")).length===I.python_files,
       "whole census independently computed");
  const pending=I.files.filter(p=>p.path!==wheel.path);
  const settled=await Promise.allSettled(pending.map(p=>IO.read(p)));
  for(let n=0;n<pending.length;n++) {
    need(settled[n].status==="fulfilled","whole fixed runtime available "+pending[n].path);
    account(pending[n],settled[n].value);
  }
  need(same(I.files.find(p=>p.path===wheel.path),wheel),"logical full wheel identity consumes all six slices");
  const PI=JSON.parse(bodies.get(I.portable_input.path));
  const original=I.original_producer;
  const OI=JSON.parse(bodies.get(original.input.path));
  const oldWorkflow=JSON.parse(bodies.get(original.workflow.path));
  for(const p of PI.files) need(same(I.files.find(q=>q.path===p.path),p),"unchanged portable dependency "+p.path);
  need(PI.files.length===29 && OI.file_count===22 && OI.python_files===6 && OI.file_bytes===2773223,
       "original complete29 and producer22 domains preserved");
  const original24=[...OI.files,original.input,original.workflow].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(original24.length===24 && new Set(original24.map(p=>p.path)).size===24,"exact producer24 full paths");
  for(const p of original24) need(same(H.identity(bodies.get(p.path)),pin3(p)),"original producer full content "+p.path);
  const ps=I.programs;
  need(same(Object.keys(ps).sort(),["acquire","checkout","preflight","support"]),"four new runtime roles");
  for(const p of Object.values(ps)) need(same(I.files.find(q=>q.path===p.path),p),"new role complete descriptor "+p.path);
  const S=bodies.get(ps.support.path),Q=bodies.get(ps.acquire.path),G=bodies.get(ps.checkout.path),F=bodies.get(ps.preflight.path);
  need(same(assignments(S,"COMMON"),PI.programs.common),"whole fixed61f common binding");
  need(same(assignments(S,"PORTABLE_INPUT"),I.portable_input),"unchanged852500 consumer input binding");
  need(same(assignments(S,"ORIGINAL_INPUT"),original.input),"strict553b producer input binding");
  need(same(assignments(S,"ORIGINAL_WORKFLOW"),original.workflow),"strict7c974 original workflow binding");
  need(same(assignments(S,"ADMISSION"),PI.programs.admission),"strict originald934 admission helper");
  for(const [name,raw] of [["acquire",Q],["checkout",G],["preflight",F]])
    need(same(assignments(raw,"SUPPORT"),ps.support),"full support binding "+name);
  const expectedBudgets={acquire:1200,metadata:120,download:600,extract_and_read:420,
      checkout:600,checkout_network:420,checkout_proof:120,read:600,api_bytes:16*2**20,
      origin_bytes:64*2**20,archive_bytes:64*2**30,expanded_bytes:128*2**30,
      member_bytes:16*2**30,report_bytes:512*2**20,stream_bytes:64*2**20,
      reserve_bytes:4*2**30,available_memory_bytes:8*2**30};
  need(same(I.budgets,expectedBudgets),"complete fixed budgets including whole original byte caps");
  need(120+600+420===1140 && 1200-1140===60 && 420+120===540 && 600-540===60,
       "two independent bounded preparation critical paths");
  includes(S,[
    'value = os.environ.pop(TOKEN_ENV, None)',
    'all(type(p[k]) is int and p[k] > 0 for k in ("run_id", "run_attempt", "job_id"))',
    'and re.fullmatch(r"[0-9a-f]{40}", p["head_sha"]) is not None',
    'and run["conclusion"] == "success"',
    'and run["run_attempt"] == p["run_attempt"]',
    'jobs["total_count"] == 1',
    'and artifact["expired"] is False',
    'artifact["digest"][7:]',
    'and job["conclusion"] == "success"',
    'A.consumer_context(X["root"], output, spec, mode)',
    'report["status"] == "PASS_EXACT_FROZEN_SOURCE_CPU_BUILD_AND_IDENTITY_ONLY"',
    'readback["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK"',
    'and readback.get("exact_source_oracle_qualification") is True',
    'A.same(readback["original_report"]["value"], report)',
    'AD._processes(report["processes"], output, original_member, member_json)',
    'AD._processes(parent["processes"], directory, original_member, member_json)',
    'and process["stage"] == phase and process["timeout_seconds"] == seconds',
    '== b"0\\n"',
    'A.need(A.same(context, expected)',
    'and A.inventory(root) == sorted(members)',
    'return origin, dict(original_reports=values',
    'final_unchanged_consumer_admission_still_required=True'
  ],"exact original provenance and report gate");
  includes(Q,[
    'class NoRedirect',
    'urllib.request.ProxyHandler({})',
    'ssl.create_default_context()',
    'parsed.hostname == "api.github.com"',
    'headers["Authorization"] = "Bearer " + self.token',
    'headers = {"User-Agent": "HeptaTorch-fixed-artifact-acquisition", "Accept": "application/octet-stream"}',
    'storage = self.open(url, False)',
    'with target.open("xb")',
    'record["downloaded_bytes"] == binding["archive_bytes"]',
    'and h2.hexdigest() == binding["archive_sha256"]',
    'item.orig_filename == item.filename',
    'not stat.S_ISLNK(mode)',
    'files.intersection(ancestors)',
    'zipped.read(item) == b""',
    'with zipped.open(item) as stream:',
    'A.same(facts, report["extracted_current_facts"])',
    'A.same(origin, report["origin"]["value"])',
    '== A.encode(origin)',
    'set(A.inventory(output)) == expected_files',
    'S.report_origin(X, output / "artifact", rows, binding)',
    'result = verify_saved(X, S, output, report)',
    'with A.deadline(S.BUDGETS["metadata"]',
    'with A.deadline(S.BUDGETS["download"]',
    'with A.deadline(S.BUDGETS["extract_and_read"]'
  ],"full artifact acquisition and stopped re-read");
  need(!Q.includes(".extractall(") && !Q.includes("traceback.format_exc") && !Q.includes("message=str(error)"),
       "no extractall or URL-bearing exception serialization");
  includes(G,[
    'env["GIT_CONFIG_COUNT"]',
    '("http.followRedirects", "false")',
    '("http.https://github.com/.extraheader", "AUTHORIZATION: basic " + self.encoded)',
    'environment_public=public',
    'start_new_session=True',
    'os.killpg(proc.pid, signal.SIGTERM)',
    'os.killpg(proc.pid, signal.SIGKILL)',
    'proc.wait(timeout=3)',
    'secret_output_rejected',
    'self.token = None',
    'self.encoded = None',
    '["/usr/bin/git", "fetch", "--filter=blob:none", "--no-tags", "--depth=1"',
    '["/usr/bin/git", "sparse-checkout", "set", "--no-cone", "--stdin"]',
    '["/usr/bin/git", "checkout", "--detach", "--force"',
    'A.collect_checkout(processes, checkout',
    'A.verify_checkout(X["custody"], checkout',
    'A.checkout_spec(X["OI"], S.ORIGINAL_INPUT, S.ORIGINAL_WORKFLOW)',
    'physical_files(A, checkout) == [p["path"] for p in descriptors]',
    'not checkout.is_relative_to(X["root"])',
    'with A.deadline(S.BUDGETS["checkout_network"]',
    'with A.deadline(S.BUDGETS["checkout_proof"]',
    'result = verify_saved(X, S, output, report)'
  ],"real original Git checkout and24 proof");
  includes(F,['S.bootstrap(','"preflight", __file__','actual_CPython_compile=True','network_requests=0','git_fetches=0'],
       "future real Python preflight, not hosted execution");
  includes(S,['compile(body, str(path), "exec")','custody.read(path, pin, 8 << 20)'],
       "entire runtime identity precedes Python compilation");
  for(const raw of [Q,G]) {
    const main=def(raw,"main");
    includes(main,['args.mode == "run" else read_complete','args.read_output','A.save(target, result)'],
       "public run/read CLI and full external readback");
    need(!main.includes("os.environ.update") && !main.includes("GITHUB_JOB="),"no old/current context impersonation");
  }
  const Handoff=JSON.parse(await read(RI.handoff));
  const Request=JSON.parse(await read(RI.request_schema));
  await read(RI.readme);
  const D=JSON.parse(await read(RI.derivation));
  need(same(Handoff.input,RI.input) && same(Handoff.programs,ps),"complete handoff pins");
  need(Handoff.future_outer_minutes.total===357 &&
       Handoff.future_outer_minutes.current_checkout+Handoff.future_outer_minutes.parallel_acquisition_and_two_checkouts+
       Handoff.future_outer_minutes.preflight+Handoff.future_outer_minutes.controller+
       Handoff.future_outer_minutes.emit+Handoff.future_outer_minutes.upload===357,
       "explicit357/360 future budget without execution promise");
  need(Handoff.required_downstream.initial_run_seconds===4200 &&
       Handoff.required_downstream.initial_read_seconds===2400,"unchanged actual initial portable read remains mandatory");
  need(Request.additionalProperties===false && Request.properties.producer.additionalProperties===false &&
       Request.properties.artifact.additionalProperties===false,"real request schema only, no successful sample");
  need(!("default" in Request.properties.producer.properties.run_id) && !("examples" in Request),"no invented request identities");
  need(D.only_new_paths===true && D.no_original_program_modified===true &&
       D.actual_network_requests===0 && D.actual_CPython_execution===false,"new implementation with no execution claim");
  need(I.known_boundary.new_dependency_metadata_producer_successor_requires_explicit_consumer_and_acquisition_rebinding===true &&
       I.known_boundary.current_original_run_success===false,"failed original/new producer authority remains explicit");
  const boundaries={
    no_actual_CPython:true,no_actual_download:true,no_actual_Git_fetch:true,no_success_fixture:true,
    no_actual_workflow:true,no_ref_change:true,producer_and_consumer_contexts_distinct:true,
    current_producer_contract_requires_explicit_successor:true,source_oracle_qualification:false,
    portable_installed_oracle_qualification:false,HIA_qualification:false,numeric_qualification:false};
  const functionPins={};
  for(const [key,raw,names] of [
      ["support",S,["bootstrap","context","bind_metadata","locate_layout","report_origin"]],
      ["acquire",Q,["zip_plan","extract","verify_saved","run","read_complete","main"]],
      ["checkout",G,["physical_files","process_readback","verify_saved","run","read_complete","main"]]]) {
    functionPins[key]=Object.fromEntries(names.map(n=>[n,H.identity(def(raw,n))]));
  }
  return {
    schema:"heptatorch.portable-source.acquisition-hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_SOURCE_BINDING_ONLY",
    checks:checks.length,whole_reads:whole.length,
    complete_logical_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    runtime:{files:I.file_count,python:I.python_files,bytes:I.file_bytes},
    original_producer24:original24,complete_reads:whole,assertions:checks,
    complete_function_identities:functionPins,authority:boundaries,
    unchanged_consumer:PI.programs.consumer,unchanged_admission:PI.programs.admission,
    original_context_not_applied_to_consumer:true
  };
}