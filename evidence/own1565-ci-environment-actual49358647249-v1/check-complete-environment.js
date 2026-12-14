return function verifyOriginalEnvironmentEvidence(files) {
  "use strict";
  const U = Function(files["safe-utils.js"])();
  const lossless = Function(files["lossless-codec.js"] + "\nreturn losslessJson;")();
  const decodeUTF8 = Function(files["lossless-codec.js"] + "\nreturn boundedUtf8Decode;")();
  const pyJSON = Function(files["python-json.js"])();
  function need(value, text) { if (!value) throw Error(text); }
  function same(a,b) { return U.canonical(a) === U.canonical(b); }
  function value(raw) { return lossless(raw); }
  function sdkText(record) {
    need(record && record.sdk && !record.sdk.isError
      && typeof record.sdk.structuredContent?.content === "string", "complete original SDK text");
    return record.sdk.structuredContent.content;
  }
  const first = JSON.parse(files["first-run-sdk.json"]);
  const firstJobs = JSON.parse(files["first-jobs-sdk.json"]);
  const terminal = JSON.parse(files["terminal-run-and-jobs-sdk.json"]);
  const logSDK = JSON.parse(files["job-log-sdk.json"]);
  need(terminal.length === 2 && terminal[0].role === "run" && terminal[1].role === "jobs",
       "original terminal pair");
  const firstRun = JSON.parse(sdkText(first));
  const firstJob = JSON.parse(sdkText(firstJobs));
  const run = JSON.parse(sdkText(terminal[0]));
  const jobs = JSON.parse(sdkText(terminal[1]));
  const log = sdkText(logSDK);
  need(log === files["original-job.log"], "full original log byte equality");
  need(firstRun.total_count === 1 && firstRun.workflow_runs.length === 1
    && firstRun.workflow_runs[0].id === 49358647249
    && firstRun.workflow_runs[0].status === "in_progress" && firstRun.workflow_runs[0].conclusion === null,
    "original first run without later rewrite");
  need(firstJob.total_count === 1 && firstJob.jobs[0].id === 151899316943
    && firstJob.jobs[0].status === "in_progress" && firstJob.jobs[0].conclusion === null,
    "original first jobs without later rewrite");
  need(run.id === 49358647249 && run.run_attempt === 1 && run.event === "push"
    && run.head_sha === "6378e623153508f626067861039406c1d557af33"
    && run.path === ".github/workflows/own1565-ci-source-cold-v3-environment-diagnostics.yml"
    && run.status === "completed" && run.conclusion === "success", "exact diagnostic terminal identity");
  need(jobs.jobs.length === 1 && jobs.jobs[0].id === 151899316943
    && jobs.jobs[0].name === "original-environment-diagnostics"
    && jobs.jobs[0].steps.every(s => s.status === "completed" && s.conclusion === "success"),
    "one exact diagnostic job and all steps");
  need(logSDK.request.job_id === 151899316943
    && logSDK.request.repo_full_name === "TrillionniumFoundation/HeptaTorch", "exact original log request");
  const reader = Function(files["receive-environment.js"])();
  const replay = reader(log, run, jobs, U);
  need(same(replay.result, JSON.parse(files["receiver-result.json"])), "complete receiver result reproduced");
  need(replay.result.selected_files === 46 && replay.result.selected_bytes === 2251059
    && replay.result.absent_requested_paths.length === 0, "all46 original selected files");
  const pack = JSON.parse(files["complete-original-environment-text.json"]);
  need(pack.files.length === 49 && pack.whole_ZIP_body_received === false
    && pack.original_product_run === 49344264769 && pack.original_product_conclusion === "failure",
    "complete49 roles with original failure boundary");
  const seen = new Set();
  const bodies = {};
  for (const row of pack.files) {
    need(!seen.has(row.role), "unique full-text role");
    seen.add(row.role);
    const raw = U.utf8(row.text), p = U.pin(row.text);
    need(row.bytes === p.bytes && row.sha256 === p.sha256 && row.git_blob_sha1 === p.git_blob_sha1,
         "whole text pin: " + row.role);
    need(replay.bodies[row.role] && decodeUTF8(replay.bodies[row.role]) === row.text
      && U.b64(replay.bodies[row.role]) === U.b64(raw), "whole log-to-text body: " + row.role);
    bodies[row.role] = row.text;
  }
  need(same([...seen].sort(), Object.keys(replay.bodies).sort()), "all exact transport roles retained");
  const text = path => {
    const role = "original-members/" + path;
    need(Object.prototype.hasOwnProperty.call(bodies, role), "required original path: " + path);
    return bodies[role];
  };
  const parse = path => value(text(path));
  const roots = {
    before: "pipeline/artifact/original/before",
    reviewed: "pipeline/artifact/original/after",
    first: "pipeline/execution/fresh-environment",
    last: "pipeline/execution/finish-environment/fresh-environment"
  };
  const environment = Object.fromEntries(Object.entries(roots).map(([key,root]) => [key,parse(root+"/result.json")]));
  need(text("pipeline/derivation/actual-environment.json") === text(roots.reviewed+"/result.json")
    && text("pipeline/derivation/actual-python-stdlib.json") === text(roots.reviewed+"/python-stdlib.json"),
    "complete reviewed environment and stdlib bytes are original after witness");
  const filePairs = {
    before: ["pipeline/artifact/original/before-launch.stdout", "pipeline/artifact/original/before-launch.stderr",
             "pipeline/artifact/original/before-launch.json"],
    reviewed: ["pipeline/artifact/original/after-launch.stdout", "pipeline/artifact/original/after-launch.stderr",
               "pipeline/artifact/original/after-launch.json"],
    first: ["pipeline/execution/fresh-environment.stdout", "pipeline/execution/fresh-environment.stderr",
            "pipeline/execution/fresh-environment-launcher.json"],
    last: ["pipeline/execution/finish-environment/fresh-environment.stdout",
           "pipeline/execution/finish-environment/fresh-environment.stderr",
           "pipeline/execution/finish-environment/fresh-environment-launcher.json"]
  };
  const summaries = {};
  const identity = row => Object.fromEntries(["bytes","sha256","git_blob_sha1","mode"].map(k=>[k,row[k]]));
  for (const [key,env] of Object.entries(environment)) {
    const root=roots[key], [out,err,launch]=filePairs[key], launcher=parse(launch);
    need(text(out) === text(root+"/result.json") && text(err) === "", "full witness stdout/report and empty stderr: "+key);
    need(env.errors.length === 0 && env.runtime && env.runtime.compatibility, "witness has no local error: "+key);
    const cp=env.runtime.compatibility, csha=U.sha256(U.utf8(pyJSON(cp)));
    need(csha === env.runtime.compatibility_sha256, "full compatibility canonical SHA: "+key);
    const std=text(root+"/python-stdlib.json"), stdPin=U.pin(std);
    need(stdPin.bytes === env.runtime.stdlib.bytes && stdPin.sha256 === env.runtime.stdlib.sha256
      && stdPin.git_blob_sha1 === env.runtime.stdlib.git_blob_sha1
      && stdPin.sha256 === cp.stdlib_sha256, "entire stdlib body: "+key);
    need(same(identity(env.runtime.python.identity),cp.python.identity)
      && env.runtime.python.resolved_path === cp.python.path, "full Python content identity: "+key);
    need(same(Object.keys(env.runtime.mapped_libraries).sort(),Object.keys(cp.mapped_libraries).sort()),
         "exact observed library set: "+key);
    for(const [name,row] of Object.entries(env.runtime.mapped_libraries))
      need(same(identity(row),cp.mapped_libraries[name]), "full observed library identity: "+key+":"+name);
    for(const [name,row] of Object.entries(env.runtime.host_tools))
      need(same({path:row.resolved_path,identity:identity(row.identity)},cp.tools[name]),
           "full host tool identity: "+key+":"+name);
    for(const [name,row] of Object.entries(env.runtime.tool_versions)) {
      need(row.returncode===0 && row.stdout_EOF===true && row.stderr_EOF===true
        && same(U.pin(row.stdout),row.stdout_pin) && same(U.pin(row.stderr),row.stderr_pin),
        "complete embedded tool receipt: "+key+":"+name);
    }
    const sudo=env.runtime.sudo_probe;
    need(sudo.returncode===0 && sudo.stdout_EOF===true && sudo.stderr_EOF===true
      && same(U.pin(sudo.stdout),sudo.stdout_pin) && same(U.pin(sudo.stderr),sudo.stderr_pin),
      "complete sudo receipt: "+key);
    const maps=text(root+"/python-process-maps.txt");
    const names=[...new Set(maps.split("\n").filter(Boolean).map(line=>{
      const m=line.trimEnd().match(/^\S+\s+\S+\s+\S+\s+\S+\s+\S+(?:\s+(.+))?$/);
      need(m,"complete stored map line: "+key);
      return m[1]||"";
    }).filter(s=>s.startsWith("/")))].sort();
    need(same(names,Object.keys(cp.mapped_libraries).sort()), "recorded maps explain exact recorded set: "+key);
    if(key==="first"||key==="last") {
      need(launcher.exit_code===0 && launcher.stdout_EOF===true && launcher.stderr_EOF===true
        && same(launcher.stdout,U.pin(text(out))) && same(launcher.stderr,U.pin(text(err))),
        "entire fresh witness child receipt: "+key);
    } else {
      need(launcher.exit_code===0,"original artifact witness launch success: "+key);
    }
    need(U.sha256(U.utf8(text(root+"/meminfo.txt"))) === env.runtime.memory.meminfo_sha256
      && U.sha256(U.utf8(text(root+"/cpuinfo.txt"))) === env.runtime.cpu.cpuinfo_sha256,
      "full original proc resource file pins: "+key);
    summaries[key] = {result:U.pin(text(root+"/result.json")),stdlib:stdPin,
      compatibility_sha256:csha,maps:U.pin(maps),recorded_library_names:names,
      last_map_record:maps.trimEnd().split("\n").slice(-1)[0],
      maps_EOF_was_not_recorded:true,status:env.status,initial:U.pin(text(root+"/initial.json"))};
  }
  need(Object.values(summaries).every(row=>row.stdlib.sha256===summaries.reviewed.stdlib.sha256),
       "all four complete stdlib bodies identical");
  function atomic(v) {
    return v===null || typeof v!=="object" ||
      (Object.keys(v).length===1&&typeof v.__hepta_exact_integer_v1__==="string");
  }
  function diff(a,b,path="") {
    if(same(a,b)) return [];
    if(atomic(a)||atomic(b)||Array.isArray(a)!==Array.isArray(b))
      return [{path,kind:"changed",before:a,after:b}];
    const out=[];
    for(const key of [...new Set([...Object.keys(a),...Object.keys(b)])].sort()){
      const next=path+"/"+key.replace(/~/g,"~0").replace(/\//g,"~1");
      if(!Object.prototype.hasOwnProperty.call(a,key))out.push({path:next,kind:"added",after:b[key]});
      else if(!Object.prototype.hasOwnProperty.call(b,key))out.push({path:next,kind:"removed",before:a[key]});
      else out.push(...diff(a[key],b[key],next));
    }
    return out;
  }
  const compatibility={
    reviewed_to_first:diff(environment.reviewed.runtime.compatibility,environment.first.runtime.compatibility),
    first_to_last:diff(environment.first.runtime.compatibility,environment.last.runtime.compatibility)};
  need(compatibility.reviewed_to_first.length===0 && compatibility.first_to_last.length===2,
       "actual exact compatibility difference count");
  const missing="/usr/lib/python3.12/lib-dynload/_bz2.cpython-312-x86_64-linux-gnu.so";
  const extra="/usr/lib/x86_64-linux-gnu/libc.so.6";
  need(compatibility.first_to_last.some(x=>x.kind==="removed"&&x.path==="/mapped_libraries/"+missing.replace(/\//g,"~1"))
    && compatibility.first_to_last.some(x=>x.kind==="added"&&x.path==="/mapped_libraries/"+extra.replace(/\//g,"~1")),
    "precise two original recorded map membership differences");
  for(const label of ["compiler","linker"]) {
    need(same(identity(environment.reviewed.toolchain[label].identity),
      identity(environment.first.toolchain[label].identity))
      && same(identity(environment.first.toolchain[label].identity),
      identity(environment.last.toolchain[label].identity)), "complete compiler/linker unchanged: "+label);
  }
  const execution=parse("pipeline/execution/result.json");
  need(execution.status==="FAIL_OR_UNCONFIRMED_INDEPENDENT_CI_STAGE"
    && execution.error_type==="RuntimeError"
    && execution.error==="entire actual Python/stdlib/host-tool environment matches reviewed witness",
    "preserved exact original overall failure");
  need(execution.SOURCE_process.launcher.exit_code===0 && execution.cold_process.launcher.exit_code===0,
    "original recorded child launcher0 only, no new qualification");
  const fullDiff={schema:"heptatorch.own1565.original-environment-lossless-differences.v1",
    unsafe_integer_encoding:"single reserved __hepta_exact_integer_v1__ string marker; original text retains exact integer tokens",
    comparisons:{original_before_to_reviewed_after:diff(environment.before,environment.reviewed),
      reviewed_to_first:diff(environment.reviewed,environment.first),
      first_to_last:diff(environment.first,environment.last)},
    compatibility,
    meaning:"All differences are retained. Physical IDs, paths, command receipt metadata, live resource observations and workflow identity are not erased. The exact enforcing compatibility dictionary differs only at two recorded map keys."};
  const source=files["ci_common.before.py"];
  need(source.includes('raw = stream.read(maximum + 1)') && source.includes('with open(path, "rb", buffering=0) as stream:'),
    "original one positive-size raw FileIO read");
  need(files["environment_witness.py"].includes('raw = C.proc_text("/proc/self/maps")')
    && files["environment_witness.py"].includes("mapped_libraries={name: C.identity_projection(row)"),
    "recorded incomplete prefix feeds compatibility map");
  need(files["run_bound_stage.py"].includes('runtime["compatibility_sha256"] == record["runtime_compatibility_sha256"]')
    && files["run_bound_stage.py"].includes(execution.error), "unchanged full environment equality assertion");
  const result={schema:"heptatorch.own1565.environment-diagnostic-complete-replay.v1",
    status:"PASS_COMPLETE_ORIGINAL_TRANSPORT_AND_PRECISE_FAILURE_DIAGNOSIS_ONLY",
    run:run.id,job:jobs.jobs[0].id,head:run.head_sha,original_API_calls:5,
    original_log:U.pin(log),roles:49,selected_files:46,selected_bytes:2251059,
    original_ZIP_body_received:false,original_ZIP:replay.result.original_ZIP,
    complete_directory_entries:1049,environments:summaries,
    complete_tool_and_sudo_receipts_verified:true,all_four_stdlib_bodies_identical:true,
    compatibility,whole_environment_difference_counts:Object.fromEntries(
      Object.entries(fullDiff.comparisons).map(([k,v])=>[k,v.length])),
    precise_failure_trigger:"Full compatibility SHA mismatch; exactly _bz2.so removed and libc.so.6 added in the recorded incomplete map-prefix sets.",
    root_cause_scope:"Original raw proc_text performs one positive-size FileIO read and does not observe EOF. Its stored prefixes explain this comparator failure. These records do not prove actual library unloading or the complete historical process maps.",
    original_overall_conclusion:"failure",original_SOURCE_launcher_exit:0,original_cold_launcher_exit:0,
    product_reexecuted:false,product_qualification_added:false,
    local_python_or_OS_regression_executed:false};
  return {result,fullDiff};
};
