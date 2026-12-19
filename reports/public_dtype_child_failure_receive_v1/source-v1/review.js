function reviewDtypeChildFailurePreparation(input, U) {
  const checks=[];
  function need(ok,label,detail){checks.push({label,ok:!!ok,...(detail===undefined?{}:{detail})});if(!ok)throw Error(label);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function canonical(x){if(Array.isArray(x))return x.map(canonical);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]));return x;}
  function equal(a,b){return same(canonical(a),canonical(b));}
  function block(raw,name){const lines=raw.split("\n");const at=lines.findIndex(s=>s.startsWith("def "+name+"(")||s.startsWith("class "+name+":")||s.startsWith("class "+name+"("));need(at>=0,"complete definition "+name);let end=at+1;while(end<lines.length&&!/^(?:def |class |if __name__)/.test(lines[end]))end++;return lines.slice(at,end).join("\n");}
  const NS="tools/public_dtype_child_failure_receive_v1/";
  const files=input.complete_files, C=JSON.parse(files[NS+"contract.json"]), L=JSON.parse(files[NS+"source-lock.json"]);
  const driver=files[NS+"receive.py"], wf=files[".github/workflows/hia-public-dtype-child-failure-receive.yml"];
  const run=JSON.parse(files[NS+"original-run.json"]), jobs=JSON.parse(files[NS+"original-jobs.json"]), artifacts=JSON.parse(files[NS+"original-artifacts.json"]);
  const frontend=JSON.parse(files[NS+"original-frontend-source-contract.json"]);
  need(Object.keys(files).length===19,"all nineteen complete production files");
  for(const[name,pin]of Object.entries(input.complete_file_identities))need(equal(U.identity(files[name]),pin),"whole production identity "+name);
  need(Object.keys(input.complete_file_identities).length===19,"no missing or extra production identity");
  need(L.schema==="heptatorch.public.dtype-child-failure-source-lock.v1"&&L.archived_code_executed===false,"exact complete source lock schema");
  need(Object.keys(L.files).length===17,"all seventeen non-circular source-lock entries");
  for(const[name,pin]of Object.entries(L.files))need(name.startsWith(NS)&&equal(U.identity(files[name]),pin),"complete source lock "+name);
  const lockSHA=U.identity(files[NS+"source-lock.json"]).sha256;
  need(driver.includes('CONTRACT_SHA256 = "'+U.identity(files[NS+"contract.json"]).sha256+'"'),"driver fixed whole contract identity");
  need(wf.split(lockSHA).length===3,"same whole source lock fixed in compile and receiving commands");
  for(const[name,pin]of Object.entries(C.complete_fixed_inputs))need(equal(L.files[name],pin),"all original immutable input pins "+name);
  need(Object.keys(C.complete_fixed_inputs).length===14,"fourteen complete immutable source and official inputs");
  for(const[name,raw]of Object.entries(input.complete_unchanged_original_files))need(files[name]===raw,"unchanged complete original "+name);
  need(Object.keys(input.complete_unchanged_original_files).length===14,"unchanged original file roster complete");
  need(C.repository==="TrillionniumFoundation/HeptaTorch"&&C.original.run_id===50498801739&&C.original.job_id===155817303115&&C.original.head==="c4f1a0488f6a2093b6b2c2ac7ac4f39620f1d280"&&C.original.attempt===1,"exact actual failed original attempt");
  need(run.id===C.original.run_id&&run.head_sha===C.original.head&&run.run_attempt===C.original.attempt&&run.workflow_id===C.original.workflow_id&&run.path===C.original.path&&run.event==="push"&&run.status==="completed"&&run.conclusion==="failure","complete official failed run binds contract");
  need(jobs.total_count===1&&jobs.jobs.length===1,"full single original job list");
  const job=jobs.jobs[0];need(job.id===C.original.job_id&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="failure","original failed job tuple");
  const failed=job.steps.filter(s=>s.conclusion==="failure");need(failed.length===1&&failed[0].number===28,"sole original failed step28");
  need(job.steps.find(s=>s.number===27)?.conclusion==="success"&&job.steps.find(s=>s.number===29)?.conclusion==="skipped","installation success and original pure readback skipped");
  need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete original artifact census");
  const artifact=artifacts.artifacts[0];need(artifact.id===17316177714&&artifact.id===C.artifact_id&&artifact.name===C.artifact_name&&artifact.size_in_bytes===1476356046&&artifact.size_in_bytes===C.zip.bytes&&artifact.digest==="sha256:"+C.zip.sha256&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"whole original fixed ZIP metadata");
  need(C.zip.sha256==="0229dd326b2bfcd796e670a19f539dc6a43060a0ee515a70d0c70e6b0c7ac79e","original entire ZIP SHA");
  need(equal(C.ZIP_members,["native-evidence.tar","manifest.json","SHA256SUMS"])&&C.members===43838&&C.original_regular_payload_bytes===3844681746&&C.tar_sha256==="8d8281b6cf37d6fb618c0aca1ce0e77aa326faffab930e8a3b40579637a83b9e","original raw TAR format and actual printed population");
  const log=files[NS+"original-job.log"];
  need(log.includes('ValueError: actual original process owner reached complete expected exit and cleanup')&&log.includes('"full_payload_bytes": 3844681746')&&log.includes('"members": 43838')&&log.includes(C.tar_sha256),"whole original log retains exact refusal and archive receipt");
  need(!("tar" in C)&&!("tar_bytes" in C),"unknown TAR byte length is not invented");
  const limits={whole_ZIP_bytes:1476356046,maximum_expanded_ZIP_total_bytes:8589934592,maximum_manifest_bytes:268435456,maximum_checksums_bytes:1024,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384,official_metadata_bytes:33554432};
  need(equal(C.limits,limits),"every complete unchanged format limit and explicit bounded receiving total");
  need(C.source_roots.join(",")==="runner-temp,workspace,upstream"&&C.required_suffixes.length===0,"complete fixed source roots");
  need(Object.keys(C.source_pins).length===46,"all current and original full source identities");
  for(const[p,pin]of Object.entries(frontend.production_files))need(equal(C.source_pins["workspace/.frontend/"+p],pin),"all current frontend source bytes "+p);
  for(const[p,pin]of Object.entries(frontend.original_files))need(equal(C.source_pins["workspace/"+p],pin),"all original dependency bytes "+p);
  need(Object.keys(frontend.production_files).length===13&&Object.keys(frontend.original_files).length===29,"original full source populations preserved");
  need(Object.keys(C.complete_original_workflow_source_SHA256_inputs).length===165,"every original workflow source SHA preserved");
  for(const[p,sha]of Object.entries(frontend.original_workflow_complete_sha256_pins))need(C.complete_original_workflow_source_SHA256_inputs["workspace/"+p]===sha,"original workflow SHA "+p);
  need(!("workspace/heptatorch/profiles/public_dtype_object_v1.json" in C.source_pins),"activated installed profile is not falsely pinned to old pending profile");
  need(C.archived_source_prefixes.includes("workspace/heptatorch/")&&C.archived_source_prefixes.includes("workspace/.frontend/heptatorch/"),"both original source profile and actual installed profile fully selected");
  need(C.missing_original_process_outputs_are_preserved_as_absent===true,"missing original receipts preserved");
  const D=files[NS+"original_download.py"], Z=files[NS+"original_zip.py"], owner=files[NS+"original-process-owner.py"];
  const api={}, defs={};
  for(const name of ["api_request","api_json","download","member_table","parse_tar","header_matches","binary_chunks","MultipleFiles"]){api[name]=block(D,name);need(api[name].length>100,"complete original helper definition retained "+name);}
  for(const name of ["zip_directory","whole_zip","read_stable"]){api[name]=block(Z,name);need(api[name].length>100,"complete original ZIP helper definition retained "+name);}
  for(const name of ["stable","stable_digest","write_raw","frozen_module","source_proof","source_after","official","selected_names","receive_archive","historical_member","process_diagnostic","export_complete","run","main"])defs[name]=block(driver,name);
  need(api.api_request.includes('"/repos/"')===false&&api.api_request.includes('"https://api.github.com/repos/" + contract["repository"] + suffix'),"fixed official repository API helper");
  need(api.api_json.includes("response.read((32 << 20) + 1)")&&api.api_json.includes("not response.read(1)"),"complete bounded original metadata EOF");
  need(api.download.includes('"/actions/artifacts/" + str(contract["artifact_id"]) + "/zip"')&&api.download.includes('actual == contract["zip"]'),"fixed original artifact download and full SHA");
  need(D.includes("class NoRedirect(urllib.request.HTTPRedirectHandler)")&&defs.frozen_module.includes('exec(compile(source, module.__file__, "exec"')&&!defs.frozen_module.includes("ast."),"whole receiver module loader supports original redirect subclass");
  need(defs.run.includes('"dtype_fixed_original_complete_download"')&&defs.run.includes('"dtype_fixed_original_complete_zip"')&&!driver.includes("D.complete_archive("),"only original generic APIs used for the actual three-member archive");
  need(defs.receive_archive.includes('Z.zip_directory(raw, contract["ZIP_members"]')&&defs.receive_archive.includes('sum(row["expanded"] for row in rows)')&&defs.receive_archive.includes('maximum_expanded_ZIP_total_bytes'),"central directory and entire expansion bound");
  need(defs.receive_archive.includes('Z.whole_zip(raw, contract["ZIP_members"],')&&!defs.receive_archive.includes("output=output")&&defs.receive_archive.indexOf("del raw")<defs.receive_archive.indexOf("D.parse_tar("),"complete ZIP verified without materializing huge TAR, raw ZIP released before sequential TAR");
  need(api.whole_zip.includes("raw_deflate_EOF_verified")&&api.whole_zip.includes('crc & 4294967295 == row["crc32"]')&&api.whole_zip.includes("all_member_names_modes_offsets_sizes_and_CRC_verified"),"original full raw-DEFLATE CRC local central checks remain");
  need(api.zip_directory.includes("all_physical_ZIP_bytes_accounted_for=True")&&api.zip_directory.includes("one entire original 32-bit or ZIP64 data descriptor"),"original ZIP64 descriptor contiguous byte-accounting unchanged");
  need(defs.receive_archive.includes("D.member_table(manifest, contract)")&&defs.receive_archive.includes("D.parse_tar(archive, manifest, members, visitor)"),"exact original manifest and streaming TAR APIs");
  need(defs.receive_archive.includes('if row["kind"] == "file" and "hardlink_to" not in row'),"printed regular payload count excludes hardlink references");
  need(api.parse_tar.includes("header_matches(info, row)")&&api.parse_tar.includes("whole = stream.finish()")&&api.parse_tar.includes("digest.hexdigest() == row[\"sha256\"]"),"whole original header and payload predicates unchanged");
  need(defs.receive_archive.includes('while "hardlink_to" in members[terminal]:')&&defs.receive_archive.includes("D.MultipleFiles(by_terminal[row[\"path\"]])"),"complete selected hardlink target readback without following archived links");
  need(defs.receive_archive.includes('stable_digest(zip_path, contract["zip"], zip_physical)')&&defs.stable_digest.includes("physical(path.lstat()) == before"),"final full ZIP SHA and same physical file");
  need(defs.selected_names.includes('name.startswith(contract["frontend_prefix"])')&&defs.selected_names.includes('selected = set(contract["source_pins"]) | set(contract["required_members"])'),"all frontend outputs and complete source dependencies selected");
  need(defs.selected_names.includes('maximum_selected_member_bytes')&&defs.selected_names.includes('maximum_selected_total_bytes'),"original complete selected byte bounds remain");
  need(defs.official.includes('job == frozen[1]["jobs"][0] and artifact == frozen[2]["artifacts"][0]')&&defs.run.includes("before == after"),"entire official job and artifact objects preserved and compared before and after");
  need(defs.source_after.includes('rows == original["complete_inputs"]')&&defs.source_after.includes('state == original["source_lock"]["physical"]'),"whole source and physical source-lock final readback");
  need(defs.run.includes('"workflow-context.json"')&&defs.run.includes("source_only_context_is_not_original_process_custody=True"),"new receiving context separate from actual failed process custody");

  const originalCompleted=block(files[NS+"original-owner-build.py"],"completed_owner");
  const originalOwned=block(files[NS+"original-owned-readback.py"],"owned");
  const originalReview=block(files[NS+"original-frontend-common.py"],"review_case");
  need(originalCompleted.startsWith("def completed_owner(receipt,directory,inputs,expected=0):")
       && originalOwned.startsWith("def owned(directory,receipt,inputs,builder,argv,cwd,seconds,upstream,expected=0,environment=None):")
       && originalReview.includes("SECONDS, upstream, environment=ENVIRONMENT)"),
       "exact original zero-exit caller path; no changed expected code");
  for(const expression of [
    'receipt["status"] == ("OWNED_PROCESS_COMPLETED" if expected == 0 else "QUALIFICATION_FAILED")',
    'type(receipt["returncode"]) is int',
    'receipt["returncode"] == expected',
    'receipt["cleanup"]["complete"] is True',
    'receipt["exit_observed_before_deadline"] is True',
    'receipt["supervisor_returncode"] == (0 if expected == 0 else 1)'])
      need(originalCompleted.includes(expression),"complete original first refusal predicate "+expression);
  const diagnosticClauses=[
    '"status_is_OWNED_PROCESS_COMPLETED": type(actual) is dict and actual.get("status") == "OWNED_PROCESS_COMPLETED"',
    '"returncode_type_is_exact_int": type(actual) is dict and type(actual.get("returncode")) is int',
    '"returncode_equals_zero": type(actual) is dict and actual.get("returncode") == 0',
    '"cleanup_complete_is_True": type(cleanup) is dict and cleanup.get("complete") is True',
    '"exit_observed_before_deadline_is_True": type(actual) is dict and actual.get("exit_observed_before_deadline") is True',
    '"supervisor_returncode_equals_zero": type(actual) is dict and actual.get("supervisor_returncode") == 0'
  ];
  for(const s of diagnosticClauses)need(defs.process_diagnostic.includes(s),"exact first predicate diagnostic "+s.split(":")[0]);
  need(defs.process_diagnostic.includes('if name not in members:\n            return dict(present=False, original_member=name), None')
       &&defs.process_diagnostic.includes('except (ValueError, UnicodeError, AssertionError) as error:')
       &&defs.process_diagnostic.includes("complete_original_record=record")
       &&defs.process_diagnostic.includes('absent_original_process_files='),
       "original absent or invalid owner receipt preserved with whole actual original record");
  const owned=block(owner,"run_owned");
  for(const name of ["owner.json","owner.json.request.json","owner.json.stdout.log","owner.json.stderr.log","stdout.raw","stderr.raw"])
    need(C.process_members.includes(name),"each original process output selected "+name);
  need(owned.includes('request_path = Path(paths["receipt_path"] + ".request.json")')
    &&owned.includes('owner_out = Path(paths["receipt_path"] + ".stdout.log")')
    &&owned.includes('owner_err = Path(paths["receipt_path"] + ".stderr.log")'),
    "all supervisor output names come from the complete fixed original writer");
  need(defs.historical_member.includes("candidates.append((len(prefix), label + \"/\" + relative))")
    &&defs.historical_member.includes("return max(candidates)[1]")
    &&defs.process_diagnostic.includes('historical_member(record["process_directory"], manifest["source_roots"]) == process'),
    "full original absolute process path maps via actual manifest roots, never local substitution");
  const application=files[NS+"original-frontend-run.py"];
  need(application.includes('report["records"].append(record)')&&application.indexOf('record.update(actual=receipt')<application.indexOf("conclusion = c.review_case(")
    &&application.includes('report["traceback"] = traceback.format_exc()'),"original application retained complete actual record before failing readback");
  need(C.process_colds.join(",")==="first,second"&&C.process_kinds.join(",")==="arguments,objects,pickle"
    &&defs.process_diagnostic.includes('ordinal == contract["process_colds"].index(cold) * len(contract["process_kinds"])'),
    "recorded real process sequence has no invented additional execution");
  need(defs.export_complete.includes('offsets = list(range(0, len(raw), limits["raw_part_bytes"])) or [0]')
    &&defs.export_complete.includes("payload = raw[start:end]")
    &&defs.export_complete.includes("D.binary_chunks(member, payload, role)"),"complete contiguous arbitrary binary parts including original empty files");
  need(api.binary_chunks.includes("compressed = zlib.compress(raw, 9)")&&api.binary_chunks.includes("if restored != raw:")
    &&api.binary_chunks.includes("decoder.eof")&&api.binary_chunks.includes("decoder.unused_data")&&api.binary_chunks.includes("decoder.unconsumed_tail"),
    "unchanged strict whole zlib roundtrip and EOF");
  need(defs.export_complete.includes('len(row) == 12')
    &&defs.export_complete.includes('len(row["encoded"]) <= limits["chunk_characters"]')
    &&defs.export_complete.includes('len(payload) <= limits["maximum_stream_bytes"]'),
    "full original twelve-field chunk and stream limits");
  need(defs.export_complete.includes('total_encoded = encoded_total + sum(len(row["encoded"]) for row in inventory_chunks)')
    &&defs.export_complete.includes('total_raw = raw_total + len(inventory_raw)')
    &&defs.export_complete.indexOf('total_encoded <= limits["maximum_encoded_characters"]')<defs.export_complete.indexOf("for row in inventory_chunks:\n        print("),
    "both complete totals include inventory and gate before all chunk emission");
  need(defs.export_complete.indexOf('write_raw(output / "transport-inventory.json", inventory_raw)')<
       defs.export_complete.indexOf('total_encoded <= limits["maximum_encoded_characters"]'),
       "whole over-budget proposed inventory saved before a genuine refusal");
  need(defs.export_complete.includes('stable(output / fact["path"], fact["complete_identity"])')
    &&defs.export_complete.includes('state == fact["current_physical"]'),"every whole exported file independently reread before emission");
  need(defs.run.includes("error.add_note(")&&defs.run.includes("original_traceback = traceback.format_exc()")
    &&defs.run.includes('"FAIL_RECEIVER_WITH_ORIGINAL_BYTES_RETAINED"')
    &&defs.run.includes('"FAIL_COMPLETE_EXPORT_WITH_ALL_ORIGINAL_FILES_RETAINED"'),
    "original receiving failure survives evidence/export cleanup errors");
  need(!driver.includes("subprocess.")&&!driver.includes("os.system(")&&!driver.includes("eval(")
    &&!driver.includes("extractall(")&&!driver.includes("sys.path.insert"),"no child process, archived-code loader or whole archive extraction");
  const steps=wf.split("\n").filter(s=>s.startsWith("      - name:"));
  need(steps.length===5,"five independent read-only recovery steps");
  need(wf.includes("contents: read\n  actions: read")&&!wf.includes("contents: write")&&!wf.includes("actions: write"),
    "read-only repository and Actions permissions");
  need(wf.includes("ref: $"+"{{ github.sha }}")&&wf.includes("persist-credentials: false"),"whole current exact receiver checkout without retained credentials");
  need(!wf.includes("\n    env:\n      GH_TOKEN")&&wf.includes("          GH_TOKEN: $"+"{{ github.token }}")
    &&wf.split("GH_TOKEN:").length===2,"token only in receiving step");
  need(!wf.slice(wf.indexOf("\n    env:"),wf.indexOf("\n    defaults:")).includes("runner.temp"),
    "no invalid job-level runner context");
  need(wf.includes('compile(source, str(root / name), "exec", dont_inherit=True, optimize=0)')
    &&!wf.includes("exec(compile("),"source preflight compiles complete Python without executing old producers");
  for(const flag of ["--producer-root","--output","--cache","--source-lock-sha256"])
    need(wf.includes(flag)&&defs.main.includes(flag==="--source-lock-sha256"?'"--source-lock-sha256"':'"'+flag.slice(2)+'"'),"complete CLI "+flag);
  need(wf.includes('--output "$RUNNER_TEMP/hia-public-dtype-child-failure/receipt"')
    &&wf.includes('--cache "$RUNNER_TEMP/hia-public-dtype-child-failure-cache"')
    &&wf.includes('path: $"{"')===false
    &&wf.includes('path: '+"$"+"{{ runner.temp }}/hia-public-dtype-child-failure"),
    "large original ZIP cache excluded from always uploaded receiving root");
  need(wf.split("if: always()").length===3&&wf.includes("if-no-files-found: error")&&wf.includes("retention-days: 14"),
    "unconditional complete original-byte artifact and its finalized identity");
  need(!wf.includes("rerun")&&!wf.includes("workflow_dispatch:")===false&&wf.includes("cancel-in-progress: false"),
    "independent new source workflow without original run rerun");
  need(wf.includes("native_reexecuted")===false&&wf.includes("No original native process"),"workflow summary preserves the original failed qualification");
  for(const[key,value]of Object.entries(C.scope))
    need(key==="read_only_recovery"?value===true:value===false,"exact receiver scope "+key);
  const before=input.complete_driver_before_context, edits=input.complete_driver_context_edits;
  let forward=before;
  for(const e of edits){need(forward.split(e.before).length===2,"unique full context forward edit");forward=forward.replace(e.before,e.after);}
  need(forward===driver,"complete driver WIP1 to final forward bytes");
  let inverse=driver;
  for(const e of [...edits].reverse()){need(inverse.split(e.after).length===2,"unique full context inverse edit");inverse=inverse.replace(e.after,e.before);}
  need(inverse===before,"complete driver final to WIP1 inverse bytes");
  const prior=input.complete_initial_contract, restored=JSON.parse(JSON.stringify(C));
  for(const p of Object.keys(restored.source_pins))if(!(p in prior.source_pins))delete restored.source_pins[p];
  delete restored.complete_original_workflow_source_SHA256_inputs;
  delete restored.missing_original_process_outputs_are_preserved_as_absent;
  need(equal(restored,prior),"whole original fixed-input contract recovered with only explicit extra source pins and missing-file custody fields");
  const result={schema:"heptatorch.public.dtype-child-failure-receive.source-review.v1",
    status:"PASS_COMPLETE_READ_ONLY_RECOVERY_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
    complete_production_identities:input.complete_file_identities,
    complete_original_failed_run:C.original,complete_original_artifact:{id:C.artifact_id,name:C.artifact_name,...C.zip},
    original_TAR_format:C.ZIP_members,original_complete_archive_census:{members:C.members,regular_payload_bytes:C.original_regular_payload_bytes,sha256:C.tar_sha256,bytes:null},
    complete_helper_definition_identities:Object.fromEntries(Object.entries(api).map(([n,s])=>[n,U.identity(s)])),
    complete_new_definition_identities:Object.fromEntries(Object.entries(defs).map(([n,s])=>[n,U.identity(s)])),
    complete_original_first_failure_predicate:originalCompleted,complete_original_owner_call:originalOwned,
    complete_original_application_call:originalReview,
    original_run_still_failed:true,original_child_failure_reason:"UNKNOWN_ORIGINAL_CHILD_BYTES_NOT_RECEIVED",
    planned_steps:steps,complete_limits:C.limits,
    complete_before_after_driver_inverses:true,complete_initial_contract_inverse:true,
    Python_executed:false,archive_downloaded:false,ZIP_received:false,TAR_received:false,
    native_executed:false,Torch_executed:false,original_Owner_executed:false,
    original_failure_reclassified:false,public_dtype_qualified:false};
  return result;
}

