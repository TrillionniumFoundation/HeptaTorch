function buildBoolOriginalArchiveReceipt(input, identity) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const ns="tools/bool_not25_actual50411623228_receipt_v1";
  const wfpath=".github/workflows/hia-bool25-original-archives-receipt.yml";
  const rawJSON=x=>JSON.stringify(x,null,2)+"\n";
  const orig=input.originals,helpers=input.helpers;
  for(const [name,row] of Object.entries(orig))need(JSON.stringify(identity(row.content))===JSON.stringify({bytes:row.bytes,sha256:row.sha256}),"whole original "+name);
  for(const [name,row] of Object.entries(helpers))need(JSON.stringify(identity(row.content))===JSON.stringify({bytes:row.bytes,sha256:row.sha256}),"whole helper "+name);
  need(identity(input.complete_receiver).sha256==="667192c418630dee62cf7b904fa7de61e096be51da191c091abd91b1303c1667","fixed whole new receive.py");
  need(identity(input.complete_diagnostic).sha256==="282442b4f89845c40a2c743700198bda851ad3e3e0da93efc20f2ceffbbc7cdc","fixed whole pure diagnostic");
  const run=JSON.parse(input.official_snapshot.run),jobs=JSON.parse(input.official_snapshot.jobs),arts=JSON.parse(input.official_snapshot.artifacts);
  need(run.id===50411623228&&run.run_attempt===1&&run.head_sha==="3ae87b3da2f15b868b42129f029454540bf30716"&&run.status==="completed"&&run.conclusion==="failure","actual original run");
  need(jobs.total_count===1&&jobs.jobs[0].id===155539228339&&jobs.jobs[0].conclusion==="failure","actual original job");
  need(arts.total_count===2&&arts.artifacts.length===2,"two original artifacts");
  const originalContract=JSON.parse(orig["contract.json"].content);
  const appStdout=input.complete_original_archive_stdout.find(x=>x.value.status==="PASS_COMPLETE_NATIVE_EVIDENCE_TAR_READBACK").value;
  const nativeStdout=input.complete_original_archive_stdout.find(x=>x.value.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE").value;
  need(appStdout.file_count===58216&&appStdout.file_bytes===3016434721&&appStdout.manifest.bytes===30013776,"actual app payload and manifest, no 16MiB assumption");
  need(nativeStdout.complete_files===3175,"actual native payload census");
  const expectedArtifacts={
    application:{id:17281948887,name:"hia-bool3435-not25-50411623228-1",zip:{bytes:689751208,sha256:"597052b3ee6e5ceaa5d17a66a1347b48b57ada9dc9f4d77c65fc0932b0d58d3b"}},
    native:{id:17281746169,name:"hia-bool3435-native-50411623228-1",zip:{bytes:134217038,sha256:"3d70b17be2ac7c7f15332ca274192ecf9ff2dbdc345fbc1eb63b94a00aa0b0f2"}}
  };
  for(const row of Object.values(expectedArtifacts)){
    const a=arts.artifacts.find(x=>x.id===row.id);
    need(a&&a.name===row.name&&a.size_in_bytes===row.zip.bytes&&a.digest==="sha256:"+row.zip.sha256&&!a.expired,"fixed exact official artifact");
  }
  const artifacts=clone(expectedArtifacts);
  Object.assign(artifacts.application,{
    root:"/home/runner/work/_temp/hia-bool3435-not25",
    zip_members:["evidence.tar.xz","manifest.json","checksums.json","readback.json"],
    known_zip_member_pins:{"evidence.tar.xz":appStdout.archive,"manifest.json":appStdout.manifest,"checksums.json":appStdout.checksums},
    file_count:58216,file_bytes:3016434721,complete_original_archive_stdout:appStdout
  });
  Object.assign(artifacts.native,{
    root:"/home/runner/work/_temp/hia-bool3435-native",
    zip_members:["complete-evidence.tar.gz","complete-archive.json"],
    known_zip_member_pins:{"complete-evidence.tar.gz":nativeStdout.archive},
    file_count:3175,complete_original_archive_stdout:nativeStdout
  });
  const staged={};
  for(const [path,pin] of Object.entries(originalContract.original_stage_inputs))staged["staged-repository/"+path]=pin;
  for(const [name,pin] of Object.entries(originalContract.local_inputs))staged["staged-repository/tests/bool_not25_native3435_v1/"+name]=pin;
  staged["staged-repository/tests/bool_not25_native3435_v1/contract.json"]=identity(orig["contract.json"].content);
  staged["staged-repository/tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]=
    {bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
  const contract={
    schema:"heptatorch.bool25.original-archives.contract.v1",
    repository:"TrillionniumFoundation/HeptaTorch",repository_id:1458991568,
    run_id:50411623228,job_id:155539228339,head:"3ae87b3da2f15b868b42129f029454540bf30716",
    attempt:1,workflow_id:459866307,branch:"hia/continuation-20261215",
    original_workflow_path:".github/workflows/hia-bool-not3435-native25.yml",
    current_workflow_path:wfpath,current_namespace:ns,
    source:originalContract.source,
    private_root:"/home/runner/work/_temp/hia-bool3435-not25-private",
    original_complete_step_outcomes:jobs.jobs[0].steps.map(x=>Object.fromEntries(["number","name","status","conclusion"].map(k=>[k,x[k]]))),
    artifacts,
    limits:{maximum_zip_member_bytes:2147483648,maximum_manifest_bytes:67108864,
      maximum_original_file_count:131072,maximum_tar_bytes:8589934592,xz_decoder_memory_bytes:1073741824,
      maximum_selected_member_bytes:67108864,maximum_selected_files:11,maximum_selected_total_bytes:201326592,
      maximum_diagnostic_stdout_bytes:1048576},
    complete_staged_input_pins:staged,original_local_source_pins:originalContract.local_inputs,
    original_stage_pins:originalContract.original_stage_inputs,original_reference_contract:originalContract.reference,
    unchanged_original_native_limits:originalContract.native_gate.original_limits,
    original_image_limit_bytes:originalContract.native_gate.original_limits.image_bytes,
    native_images:originalContract.native_gate.image_paths,
    application_members:[
      "application/report.json","application/reference/report.json","application/cold-binding/binding.json",
      "application/processes/reference/process.json","application/processes/reference/runner.json",
      "application/processes/reference/runner.stdout","application/processes/reference/runner.stderr",
      "application/processes/reference/reference-intent.json","source-admission/source-admission.json",
      "workflow-archive-context.json","staged-repository/stage-custody.json"
    ],
    native_members:["run.json","admission/result.json","cold/result.json","custody/result.json",
      "cold/a/native/heptatorch","cold/b/native/heptatorch","cold/a/native/build.json","cold/b/native/build.json"],
    old_failure:{status:"FAIL_BOUNDED_ACTUAL_APPLICATION",reference_status:"FAIL_ACTUAL_REFERENCE",
      failed_observation:"bool-input-before",native_executed:false,Torch_executed:true,
      exact_original_child_message:input.required_failure_message,original_qualification_report_available:false},
    scope:{downloads_existing_archives_only:true,all_original_payloads_read_and_hashed:true,
      archived_code_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,
      changes_original_fixture:false,changes_original_fourteen_fields:false,
      original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"}
  };
  const before=helpers["archive_reader.py"].content;
  const schemaBefore="heptatorch.current3434_affinity.complete-attempted-native-evidence-archive.v1";
  const schemaAfter="heptatorch.bool3435_affinity.complete-attempted-native-evidence-archive.v1";
  const b='require(archive["schema"] == "'+schemaBefore+'"';
  const a='require(archive["schema"] == "'+schemaAfter+'"';
  need(before.split(b).length===2&&!before.includes(a),"one original schema");
  const after=before.replace(b,a),offset=before.indexOf(b);
  need(after.replace(a,b)===before&&orig["gate-archive.py"].content.includes(schemaAfter),"complete schema inverse and source binding");
  const ledger={before:identity(before),after:identity(after),complete_before:before,complete_after:after,
    edit:{offset,before:b,after:a,schema_before:schemaBefore,schema_after:schemaAfter},whole_forward_and_global_inverse:true,whole_coordinate_inverse:true,
    all_other_bytes_unchanged:true,original_producer:identity(orig["gate-archive.py"].content)};
  const helperOrigins={};
  for(const n of ["ordinary_archive_reader.py","original_zip_receiver.py","original_download_codec.py"])
    helperOrigins[n]={commit:helpers[n].commit,path:helpers[n].path,blob:helpers[n].blob,identity:identity(helpers[n].content)};
  const evidence={schema:"heptatorch.bool25.original-archives.complete-source-evidence.v1",
    originals:clone(orig),helper_origins:helperOrigins,gate_reader_derivation:ledger,
    original_official_receipt:input.original_official_receipt,
    complete_original_archive_stdout:input.complete_original_archive_stdout,
    initial_supervisor_interface_correction:input.supervisor_interface_correction,
    Python_receiver_executed:false,native_or_Torch_executed:false};
  const snapshot={schema:"heptatorch.bool25.original-archives.complete-official-snapshot.v1"};
  for(const n of ["run","jobs","artifacts"])snapshot[n]={raw:input.official_snapshot[n],identity:identity(input.official_snapshot[n])};
  const files={
    [ns+"/receive.py"]:input.complete_receiver,
    [ns+"/diagnose.py"]:input.complete_diagnostic,
    [ns+"/ordinary_archive_reader.py"]:helpers["ordinary_archive_reader.py"].content,
    [ns+"/original_zip_receiver.py"]:helpers["original_zip_receiver.py"].content,
    [ns+"/original_download_codec.py"]:helpers["original_download_codec.py"].content,
    [ns+"/archive_reader.py"]:after,
    [ns+"/contract.json"]:rawJSON(contract),
    [ns+"/source-evidence.json"]:rawJSON(evidence),
    [ns+"/original-official.json"]:rawJSON(snapshot)
  };
  files[ns+"/README.md"]=
`# Original Bool25 failure archive receipt

This isolated receiver reads the two finalized artifacts of run 50411623228, attempt 1, at 3ae87b3da2f15b868b42129f029454540bf30716. It does not rebuild an image, run a native application, import Torch, or execute archived code.

The original run failed at the first reference observation, bool-input-before, before torch.bitwise_not. The actual application and reference failures are preserved. The original native application was not launched, and its native, pure and qualification reports were not created. The original reference writes its complete partial lifecycle after the assertion; the receiver requires this report, both complete child streams, the exact supervisor receipt and its separate original intent record.

## Exact sources and archive boundaries

The application ZIP is 689751208 bytes, SHA256 597052b3ee6e5ceaa5d17a66a1347b48b57ada9dc9f4d77c65fc0932b0d58d3b. Its complete four members include a 30013776-byte manifest and the original XZ archive. All 58216 TAR members and 3016434721 original payload bytes are streamed, hashed, and checked against full names, modes, physical metadata, PAX geometry and complete XZ/TAR EOF. Selected reports are copied whole; no fields are trimmed.

The native-build ZIP is 134217038 bytes, SHA256 3d70b17be2ac7c7f15332ca274192ecf9ff2dbdc345fbc1eb63b94a00aa0b0f2. Its two original members are read in full, then all 3175 original gzip/TAR members are validated. The two existing ELF files and whole original phase reports are retained and bound to the application cold-binding report, including original image/source identities and physical records. Existing source payloads are fully checked inside the archive but need not be copied again.

The three ZIP/XZ/download modules are byte-identical copies of the previously reviewed receiver. The gzip reader has one exact schema literal change, sourced from the complete original Bool archive producer; both whole inverses are included. Full original source files, immutable local/stage pins and complete official snapshots are in source-evidence.json and original-official.json.

The old ordinary receiver limits remain: 2 GiB outer-member bound, 64 MiB whole metadata/member bound, 8 GiB complete TAR bound, 1 GiB XZ decoder bound, eleven selected files and 192 MiB selected bytes per archive. The actual manifest is 30 MB and is therefore explicitly supported. The original native/compiler/Torch limits are unchanged. Any unexpected excess fails and preserves produced evidence; no truncation is allowed.

## Actual diagnostic

After the entire application archive passes, stdout emits one complete bounded diagnostic with the original first observation, all three constructor stages, every original fourteen-field comparison and the original five-term assertion order. It reconstructs six logical raw bytes from the archived physical storage/geometry as a pure data check. It does not guess that the logical-byte field is the first divergence. The original error and HOLD remain.

This diagnostic precedes native-build archive reception so a later build-archive transport failure cannot erase the already saved original partial observation. Final two-archive receipt success requires both complete ZIP identities, both full TARs and cross-archive image/source bindings. A failed receipt remains failed independently of the already failed original application.

Complete source-proof, official before/after metadata, full original manifest/readback files, all selected raw reports, full child stdout/stderr, original ELF files, pure diagnostic and final receiver report are saved in the one output artifact. Only the diagnostic and small identity/status summaries are printed; raw large reports are not replaced by summaries.

## Execution

The workflow invokes isolated CPython 3.12 with -I -S -B. First it independently verifies every current source pin and compiles Python without executing it. Source admission runs before the receiver. The only network credential is the read-only Actions token; the original downloader never forwards it to a signed storage URL.

The CLI accepts --source-lock-sha256, --output and --cache. --check-only performs source admission only. For locally materialized original archives, --application-zip and --native-zip must be provided together, with the same fixed whole identities; official original metadata is still checked. A fresh separate output/cache is required.

Original artifact and byte receipt is not application qualification. A later separate observer comparison or application run must retain the original failure, fixed Torch custody, unchanged fixture and all fourteen fields. This receiver schedules none of those executions.
`;
  const lock={schema:"heptatorch.bool25.original-archives.source-lock.v1",
    files:Object.fromEntries(Object.entries(files).sort((a,b)=>a[0].localeCompare(b[0])).map(([p,s])=>[p,identity(s)]))};
  const lockraw=rawJSON(lock);files[ns+"/source-lock.json"]=lockraw;
  const lockpin=identity(lockraw);
  const expected=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,identity(s)]));
  const verify=`set -euo pipefail
python3.12 -I -S -B - <<'PY'
import hashlib,json,os,stat,sys
from pathlib import Path
assert __debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
root=Path.cwd().resolve(strict=True)
expected=json.loads(${JSON.stringify(JSON.stringify(expected))})
for name,pin in sorted(expected.items()):
 path=root/name
 assert path.resolve(strict=True)==path
 before=path.lstat()
 assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
 raw=path.read_bytes()
 after=path.lstat()
 fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
 assert tuple(getattr(before,k) for k in fields)==tuple(getattr(after,k) for k in fields)
 assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==pin
 if name.endswith(".py"): compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
print(json.dumps(dict(status="PASS_FIXED_BOOL_RECEIPT_FULL_SOURCE_BYTES_ONLY",files=len(expected),original_archives_received=False),sort_keys=True),flush=True)
PY
mkdir "$BOOL_RECEIPT_ROOT"
python3.12 -I -S -B ${ns}/receive.py --source-lock-sha256 ${lockpin.sha256} --output "$BOOL_RECEIPT_ROOT/source" --check-only
`;
  const workflow={
    name:"Read complete original Bool25 failure and both existing build images",
    on:{push:{branches:["hia/continuation-20261215"],paths:[ns+"/**",wfpath]},workflow_dispatch:{}},
    permissions:{contents:"read",actions:"read"},
    jobs:{receive:{
      "runs-on":"ubuntu-24.04","timeout-minutes":30,
      env:{BOOL_RECEIPT_ROOT:"${{ runner.temp }}/hia-bool25-original-receipt",BOOL_RECEIPT_CACHE:"${{ runner.temp }}/hia-bool25-original-receipt-cache"},
      steps:[
        {name:"Checkout only the fixed read-only Bool archive receiver",uses:"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
          with:{"persist-credentials":false,"fetch-depth":1,"sparse-checkout-cone-mode":false,"sparse-checkout":ns+"\n"+wfpath}},
        {name:"Verify complete receiver bytes and all original source bindings",id:"source",run:verify},
        {name:"Read only both fixed original archives and emit the complete original first observation",
          run:`set -euo pipefail
python3.12 -I -S -B ${ns}/receive.py --source-lock-sha256 ${lockpin.sha256} --output "$BOOL_RECEIPT_ROOT/actual" --cache "$BOOL_RECEIPT_CACHE"
`,env:{GH_TOKEN:"${{ secrets.GITHUB_TOKEN }}"}},
        {name:"Preserve all complete selected original reports and any receiver failure",if:"always()",
          uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
          with:{name:"hia-bool25-original-receipt-${{ github.run_id }}-${{ github.run_attempt }}",path:"${{ runner.temp }}/hia-bool25-original-receipt/",
            "if-no-files-found":"error","include-hidden-files":true,"retention-days":30,"compression-level":6}}
      ]
    }}
  };
  files[wfpath]=rawJSON(workflow);
  return {schema:"heptatorch.bool25.original-two-archive-receipt.generated.v1",files,source_lock:lockpin,
    original_run:{id:50411623228,head:contract.head,attempt:1,status:"completed",conclusion:"failure"},
    original_artifacts:expectedArtifacts,complete_gate_reader_derivation:ledger,
    source_members:Object.entries(files).map(([path,content])=>({path,...identity(content)})),
    status:"SOURCE_ONLY_ORIGINAL_ARCHIVES_NOT_YET_RECEIVED",
    original_application_failure_preserved:true,archived_code_executed:false,
    native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
