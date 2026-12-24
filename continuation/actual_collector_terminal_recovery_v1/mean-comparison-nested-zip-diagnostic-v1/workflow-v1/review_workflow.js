async function reviewMeanNestedWorkflow(H,IO,entry) {
  const seen=new Map(),predicates=[];
  function need(ok,name){if(!ok)throw Error("review: "+name);predicates.push(name);}
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  async function read(p){const raw=await IO.read(p);need(equal(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole:"+p.path);seen.set(p.blob_sha,{pin:p,raw});return raw;}
  function block(raw,name){const m=raw.match(new RegExp("^(?:def|class) "+name+"\\b","m"));need(!!m,"definition:"+name);const t=raw.slice(m.index),e=t.slice(1).search(/^(?:def|class) /m);return e<0?t:t.slice(0,e+1);}
  const W=JSON.parse(await read(entry.input)),wf=await read(entry.workflow),builder=await read(entry.builder);
  const deriv=JSON.parse(await read(entry.download_derivation)),closure=JSON.parse(await read(entry.closure));
  const sources=W.sources,bodies={};
  for(const [role,p] of Object.entries(sources))bodies[role]=await read(p);
  const pkg=JSON.parse(bodies.package_input),metadata=JSON.parse(bodies.metadata),F=W.contract;
  need(W.schema==="heptatorch.mean-nested-diagnostic.workflow-input.v1","workflow input schema");
  need(Object.keys(sources).length===16&&new Set(Object.values(sources).map(p=>p.path)).size===16,"16 unique source paths");
  need(Object.values(sources).filter(p=>p.path.endsWith(".py")).length===9,"9 complete Python bodies");
  need(Object.values(sources).reduce((n,p)=>n+p.bytes,0)===296507,"296507 complete source bytes");
  const bypath=new Map(Object.values(sources).map(p=>[p.path,p]));
  for(const [role,p] of Object.entries(pkg.sources))need(equal(bypath.get(p.path),p),"package exact:"+role);
  need(Object.keys(pkg.sources).length===11,"11 complete diagnostic dependencies");
  need(equal(pkg.sources.offline_entry,sources.offline)&&equal(pkg.sources.diagnostic_controls,sources.diagnostic_controls)&&equal(pkg.sources.metadata,sources.metadata),"actual CLI roles");
  need(F.artifact.id===17746913177&&F.artifact.archive_bytes===3972427&&F.artifact.archive_sha256==="d55c4357d2605e53b86fd118a7d96c8ac149c1542d936a5ba269ea4133b05afc","one new artifact");
  need(F.origin.run_id===51529793522&&F.origin.job_id===159253152104&&F.origin.head==="febc09c56e84531f617edd3a8009993a46a9cda8"&&F.origin.run_attempt===1,"exact failed run job and head");
  need(metadata.artifact.id===F.artifact.id&&metadata.artifact.size_in_bytes===F.artifact.archive_bytes&&metadata.artifact.digest==="sha256:"+F.artifact.archive_sha256&&metadata.artifact.expired===false,"whole artifact metadata");
  need(metadata.run.id===F.origin.run_id&&metadata.job.id===F.origin.job_id&&metadata.run.head_sha===F.origin.head&&metadata.job.head_sha===F.origin.head&&metadata.run.conclusion==="failure"&&metadata.job.conclusion==="failure","original failure retained");
  need(equal(F.origin.workflow,sources["package:origin_workflow"])&&equal(metadata.actual_workflow,F.origin.workflow),"actual origin workflow");
  need(F.nested_saved_member.member==="capture/archive-download.zip"&&F.nested_saved_member.archive_bytes===3887557&&F.nested_saved_member.archive_sha256==="5d3c77492a27c35ec11c8b2295035ce6ef64ade3ad5f3f1f740c033fe0f51fbe","one exact saved inner ZIP");
  need(F.policy.api_requests_max===1&&F.policy.storage_redirect_requests_max===1&&F.policy.automatic_retries===0&&F.policy.immutable_blob_writes===false&&F.policy.old_log_and_archive_budgets_reopened===false,"one API one storage no retry no writes");
  const ancestor=bodies["package:original_reader"],down=bodies.download;
  need(equal(deriv.ancestor,sources["package:original_reader"])&&equal(deriv.after,sources.download),"download construction endpoints");
  const parts=deriv.ordered_original_definition_names.map(n=>n==="download_once"?block(ancestor,n).replaceAll("17740057012","17746913177"):block(ancestor,n));
  need(deriv.new_module_header+parts.join("")+deriv.complete_new_tail===down,"complete module construction");
  const oldDownload=block(ancestor,"download_once"),newDownload=block(down,"download_once");
  need(oldDownload.split("17740057012").length-1===2&&oldDownload.replaceAll("17740057012","17746913177")===newDownload,"exact two literal forward");
  need(newDownload.replaceAll("17746913177","17740057012")===oldDownload,"complete download inverse");
  for(const row of deriv.preserved_complete_definitions){const original=block(ancestor,row.name);need(equal(H.identity(original),{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256})&&block(down,row.name).startsWith(original),"original complete helper:"+row.name);}
  need(deriv.preserved_complete_definitions.length===16,"all16 helpers retained");
  const constant=down.match(/^FIXED_CONTRACT = json.loads\(r'''(.*)'''\)$/m);
  need(!!constant&&equal(JSON.parse(constant[1]),F),"whole current contract");
  need(down.includes("MAX_ARCHIVE = 3972427\n")&&F.limits.network_socket_seconds===30&&F.limits.network_wall_seconds===900,"exact size original deadlines");

  for(const text of ["len(report[\"controls\"]) == 14","SOURCE_ONE_TOKEN_FREE_STORAGE","SOURCE_OVERFLOW_BYTES_RETAINED","SOURCE_FIXED_DISPATCH_COUNTS_NO_RETRY","EXACT_ONE_API_ONE_STORAGE_ZERO_RETRY","EXACT_NEW_FAILURE_ARTIFACT_SIZE_AND_SHA256","ALL_DOWNLOAD_SOURCE_FILES_COMPLETELY_REREAD","os.environ.pop(\"HEPTA_NESTED_ARTIFACT_TOKEN\", None)","platform.machine() == \"aarch64\""])
    need(down.includes(text),"download boundary:"+text);
  const patch=JSON.parse(bodies["package:patch"]),patched=bodies["package:diagnostic_reader"];
  let f=ancestor;
  for(const row of patch.replacements){need(f.split(row.before).length===2,"unique diagnostic forward");f=f.replace(row.before,row.after);}
  let inv=patched;
  for(const row of patch.replacements.slice().reverse()){need(inv.split(row.after).length===2,"unique diagnostic inverse");inv=inv.replace(row.after,row.before);}
  need(f===patched&&inv===ancestor,"whole diagnostic forward inverse");
  for(const text of patch.unchanged_exact_expressions)need(ancestor.split(text).length===2&&patched.split(text).length===2,"original exact guard:"+text);
  need(ancestor.match(/^FIXED_CONTRACT = .*$/m)[0]===patched.match(/^FIXED_CONTRACT = .*$/m)[0],"all original32 contract limits and names unchanged");
  need(sources["package:original_controls"].blob_sha==="d9d11d742370f9b17f38cebab0c7c9aad3c93b2c","original32 full bytes");
  const off=bodies.offline,controls=bodies.diagnostic_controls;
  for(const text of ["sys.addaudithook(audit)","0 < len(infos) <= len(raw) // 46","NESTED_COMPLETE_EXACT_EOF","NESTED_CRC","NESTED_COMPLETE_SHA256","other_member_bodies_read=0, other_member_body_CRCS_verified=False","ZIP_EXACT_TARGET_SIZE_OR_COMPRESSION","not-reached-for-current-target","original_run_reclassified=False","retained-archive-download.zip"])
    need(off.includes(text),"offline closed path:"+text);
  need(!off.includes("core.download_once(")&&!off.includes("core.capture(")&&!off.includes("core.immutable_blob_roundtrip("),"no retained transport invoked offline");
  for(const text of ["result = controls.run(","result[\"control_count\"] == 32","len(report[\"focused_controls\"]) == 19","original32_source_bytes_unchanged=True","os.environ[\"GITHUB_WORKSPACE\"] = old_workspace","S.need(guard[\"blocked_events\"] == []"])
    need(controls.includes(text),"actual controls interface:"+text);
  need(sources.original_emitter.blob_sha==="d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","original emitter pin");
  for(const text of ["E.controls(output)","E.emit_complete_or_index(scope, roles, captured)","<= 2097152","diagnostic/diagnostic-report.json","diagnostic/retained-archive-download.zip"])
    need(bodies.emitter.includes(text),"actual emitter:"+text);
  need(Function(builder+";return buildMeanNestedWorkflow")()(W,entry.input)===wf,"whole YAML construction");
  need(wf.includes("runs-on: ubuntu-24.04-arm")&&wf.includes("contents: read")&&!wf.includes("contents: write"),"ARM minimum read permissions");
  need((wf.match(/HEPTA_NESTED_ARTIFACT_TOKEN: \$\{\{ github.token \}\}/g)||[]).length===1,"one token-only step");
  need(wf.indexOf("id: download_source")<wf.indexOf("id: diagnostic_source")&&wf.indexOf("id: diagnostic_source")<wf.indexOf("id: capture")&&wf.indexOf("id: capture")<wf.indexOf("id: diagnostic\n"),"actual SOURCE before download then offline");
  need((wf.match(/        if: always\(\)/g)||[]).length===2&&wf.includes("compression-level: 0")&&wf.includes("include-hidden-files: true"),"always entire failure retention");
  need(!/jobs:[\s\S]*?steps:/m.exec(wf)[0].includes("runner.temp"),"no job-level runner context");
  need((wf.match(/      - name:/g)||[]).length===8,"eight steps");
  const sparse=wf.match(/          sparse-checkout: \|\n((?:            \/.*\n)+)/);
  need(!!sparse,"sparse manifest exists");
  const expected=[...Object.values(sources).map(p=>p.path),entry.input.path,entry.workflow.path];
  need(equal(sparse[1].trimEnd().split("\n").map(x=>x.trim().slice(1)),expected)&&expected.length===18,"all18 exact sparse paths");
  need(closure.required_checkout_files===18&&closure.conflicts===0&&closure.exact_existing===8&&closure.new_absent===10,"complete declared tree closure");
  const map=new Map([...Object.values(sources),entry.input,entry.workflow].map(p=>[p.path,p]));
  for(const row of closure.files)need(equal(map.get(row.path),row.after)&&(!row.before||row.before.blob_sha===row.after.blob_sha),"tree:"+row.path);
  const runs=[...wf.matchAll(/        run: \|\n((?:          .*\n| *\n)+)/g)].map(m=>m[1].split("\n").map(s=>s.slice(10)).join("\n"));
  need(runs.length===6&&Math.max(...runs.map(s=>s.length))<21000,"six bounded complete run blocks");
  return {schema:"heptatorch.mean-nested-diagnostic.hosted-workflow-review.v1",status:"PASS_COMPLETE_SOURCE_AND_WORKFLOW_INTERFACES_ONLY",checks:predicates.length,predicates,whole_unique_bodies:seen.size,whole_unique_bytes:[...seen.values()].reduce((s,x)=>s+x.pin.bytes,0),complete_read_identities:[...seen.values()].map(x=>x.pin),runtime_sources:16,complete_python_bodies:9,checkout_paths:18,original_source_controls_pending:32,diagnostic_controls_pending:19,download_controls_pending:14,maximum_run_block_characters:Math.max(...runs.map(s=>s.length)),actual_CPython:false,actual_network_downloads:0,old_archive_or_logs_reopened:false,artifact_data_executed:false,original_failure_reclassified:false,qualification:false};
}
