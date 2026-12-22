function appendPermuteFixed27NativeGate(I,B,H){const F={"base":{"combined":{"path":".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml","blob_sha":"90c985a52267ceaea6516e8b538359ebefe3521b","bytes":180888,"sha256":"e1a9339975b8b43f4ba7c9a32c1596bd57d284f49754675b639db22b8ed99cec"},"downstream":{"path":"tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json","blob_sha":"60f56984a78de7af10283d112f2c910b2a5380a4","bytes":177174,"sha256":"a4a96ef0bc202d8881b283078a4074f25c12d7544bfb31bab6162c04e00aafca"},"public_SOURCE":{"path":".github/workflows/hia-public-training3997-mse-source.yml","blob_sha":"06c1238153da3bfa1d39fef07d3bd6979d56809f","bytes":34212,"sha256":"2059151e5f3a8446ac1bfdcfadef099b5930c06ce5d080462914f4f985c82aa1"}},"base_program":{"path":"continuation/f64_permute_v1/workflow-successor-v1/build-base64-public10.js","blob_sha":"253e519562555531f10485b94f99c6384781cf8a","bytes":36929,"sha256":"26e7a2aa2bb9ec4b349dadb2a9031a5b51ec28a54e388228aec03e629162c245"},"base_input":{"path":"continuation/f64_permute_v1/workflow-successor-v1/complete-fixed-input.json","blob_sha":"7adee4c33dc1c05a55e7bb4e2fab9cf4755449fe","bytes":22889,"sha256":"a15c7e10b99e46ae6003ea3b79a57e83fc4a33b4bf5472bb67c8a68ba5914ec4"},"base_return_manifest":{"path":"continuation/f64_permute_v1/workflow-successor-v1/complete-base64-public10-return.json.parts-manifest.json","blob_sha":"b69a5ec85b3e4b88f1e02ffed342a4e205967ccd","bytes":1785,"sha256":"4741b4fd81b7a7f62475aa1dc52faceba901a94dc6eac64203a1135365559f77"},"public":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/contract.json","blob_sha":"750ed09df79633af9c49f040503ddd06aaabe7ca","bytes":122217,"sha256":"221704c1ccbbd6016dc6133a61f5bd88a4b882dc7d3921377c6050a1b3205e81"},"scalar":{"path":"tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json","blob_sha":"af06b379180c595bba46135a914892cc401905b0","bytes":11083,"sha256":"bbe12d352723596e2439c67efc79a4c466184ac7ca4c331f5e5da07346d2ceac"},"diagnostic":{"path":"tools/public_tensor_permute_native_v1/execution.json","blob_sha":"46dfed708bfcdfb63263e6d6295d8853f8cb6771","bytes":10598,"sha256":"51d1790888c95ff3cbf647b79593ded3e9739d2f57ef70ce520d97718d2bfbb6"},"source_checker":{"path":"tests/public_tensor_permute_native_v1/check_execution_source.py","blob_sha":"2e8a7f418d42383eb91b536f805729ed30ba516b","bytes":9743,"sha256":"7a896cd010d9bf792c24cd861e85a7ac2ec8a15ef06f117ae0f4637272a548a7"},"independent_SOURCE":{"path":".github/workflows/hia-public-permute-source.yml","blob_sha":"5074473575739f0a4f16543978190cd29ba9d6d6","bytes":8238,"sha256":"3d6f5e461cfcd971b6a5d916c18e7efefe66317a7d937a26ce7f5fbd7654f4b0"},"counts":{"reference_cases":27,"native_per_cold":27,"comparisons":54,"processes":3,"permute_calls_per_cold":30,"as_strided_calls_per_cold":4,"clone_calls_per_cold":1,"backward_calls_per_cold":19,"retain_calls_per_cold":24,"mutations_per_cold":1,"expected_refusals_per_cold":5}},GATE="import hashlib, json, os, stat, traceback\nfrom pathlib import Path, PurePosixPath\nPINS = json.loads(@PINS@)\nCOUNTS = json.loads(@COUNTS@)\nroot = Path(os.environ[\"MSE4005_PUBLIC_SCOPE\"])\nout = root/\"permute27-diagnostic\"\ngate_path = root/\"permute27-result-check.json\"\ngate = dict(schema=\"heptatorch.permute.fixed27.workflow-verification.v1\",\n    status=\"FAIL\", checks=[], complete_report_identity=None,\n    actual_diagnostic_native_complete=False, actual_diagnostic_Torch_complete=False,\n    numeric_qualified=False, included_in_core61=False, full_PyTorch_qualified=False,\n    original_populations_replaced=False)\ndef need(value, label):\n    if not value:\n        raise AssertionError(label)\n    gate[\"checks\"].append(label)\ndef unique(pairs):\n    value={}\n    for key,item in pairs:\n        if key in value:\n            raise ValueError(\"duplicate complete JSON key: \"+key)\n        value[key]=item\n    return value\ndef invalid(value):\n    raise ValueError(\"nonfinite complete JSON constant: \"+value)\ndef decode(raw):\n    return json.loads(raw.decode(\"utf-8\",\"strict\"),object_pairs_hook=unique,parse_constant=invalid)\ndef whole(path, expected=None):\n    path=Path(path)\n    before=path.lstat()\n    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:\n        raise AssertionError(\"complete regular single-link file \"+str(path))\n    with path.open(\"rb\") as stream:\n        opened=os.fstat(stream.fileno())\n        raw=stream.read()\n        closed=os.fstat(stream.fileno())\n    after=path.lstat()\n    fields=(\"st_dev\",\"st_ino\",\"st_mode\",\"st_nlink\",\"st_size\",\"st_mtime_ns\",\"st_ctime_ns\")\n    original=tuple(getattr(before,k) for k in fields)\n    if not all(tuple(getattr(s,k) for k in fields)==original for s in (opened,closed,after)):\n        raise AssertionError(\"whole physical custody changed \"+str(path))\n    if len(raw)!=before.st_size:\n        raise AssertionError(\"whole physical file length \"+str(path))\n    fact=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())\n    if expected is not None:\n        if fact != {k:expected[k] for k in (\"bytes\",\"sha256\")}:\n            raise AssertionError(\"whole complete file identity \"+str(path))\n        if \"blob_sha\" in expected:\n            blob=hashlib.sha1(b\"blob \"+str(len(raw)).encode(\"ascii\")+b\"\\0\"+raw).hexdigest()\n            if blob != expected[\"blob_sha\"]:\n                raise AssertionError(\"whole Git blob identity \"+str(path))\n    return raw,fact\ntry:\n    P=decode(whole(PINS[\"public\"][\"path\"],PINS[\"public\"])[0])\n    E=decode(whole(PINS[\"scalar\"][\"path\"],PINS[\"scalar\"])[0])\n    D=decode(whole(PINS[\"diagnostic\"][\"path\"],PINS[\"diagnostic\"])[0])\n    plan=decode(whole(D[\"basis_files\"][\"population\"][\"path\"],D[\"basis_files\"][\"population\"])[0])\n    raw,fact=whole(out/\"report.json\")\n    report=decode(raw)\n    gate[\"complete_report_identity\"]=fact\n    need(D[\"schema\"]==\"heptatorch.permute.fixed27.execution-source.v1\"\n        and D[\"counts\"]==COUNTS and D[\"process_seconds\"]==600,\n        \"whole final fixed27 declaration and original600-second population\")\n    need(D[\"public_installation_contract\"]==PINS[\"public\"]\n        and D[\"parent_scalar_execution\"]==PINS[\"scalar\"]\n        and E[\"public_installation_contract\"]==PINS[\"public\"],\n        \"complete same-image public and scalar declaration identities\")\n    need(report[\"schema\"]==\"heptatorch.permute.fixed27.actual-join.v1\"\n        and report[\"status\"]==\"MATCH_OBSERVED_DIAGNOSTIC_ONLY\"\n        and report[\"primary_present\"] is False,\n        \"actual complete supervisor returned an observed match without primary failure\")\n    need(report[\"public_installation_contract\"]==PINS[\"public\"]\n        and report[\"execution_contract\"]=={k:PINS[\"scalar\"][k] for k in (\"bytes\",\"sha256\")}\n        and report[\"diagnostic_contract\"]=={k:PINS[\"diagnostic\"][k] for k in (\"bytes\",\"sha256\")},\n        \"actual returned physical execution and diagnostic identities\")\n    need(report[\"actual_diagnostic_native_complete\"] is True\n        and report[\"actual_diagnostic_Torch_complete\"] is True\n        and report[\"actual_comparisons\"]==54\n        and report[\"complete_source_owned_counts\"]==COUNTS,\n        \"all54 actual comparisons and all27 native/reference case counts completed\")\n    need(all(report[k] is False for k in (\"numeric_qualified\",\"full_PyTorch_qualified\",\n        \"full_MSE_qualified\",\"included_in_core61\",\"old_image_qualification_transferred\",\n        \"original_19_135_126_21_and_shared_populations_replaced\",\n        \"original_gates_executed_by_this_diagnostic\")),\n        \"finite diagnostic preserves every original population and qualification boundary\")\n    need(report[\"source\"]==P[\"candidate_source\"]==E[\"candidate_source\"]==D[\"candidate_source\"]\n        and report[\"complete_actual_binding\"][\"source\"]==report[\"source\"]\n        and report[\"complete_actual_binding\"][\"native\"]==report[\"native\"]\n        and report[\"complete_new_image_admission_before\"]==report[\"complete_new_image_admission_after\"]\n        and report[\"complete_observer_inputs_before\"]==report[\"complete_observer_inputs_after\"],\n        \"actual whole same image admission and immutable observer custody before and after\")\n    processes=report[\"processes\"]\n    need([(r[\"population\"],r[\"label\"]) for r in processes]==\n        [(\"permute-fixed27\",label) for label in (\"a\",\"b\",\"reference\")],\n        \"two independent actual cold Owners and one actual fixed-wheel reference process\")\n    for row in processes:\n        terminal=row[\"complete_return\"]\n        need(row[\"status\"]==\"COMPLETE_ORIGINAL_SUPERVISOR_AND_WHOLE_READBACK\"\n            and terminal[\"started\"] is True and terminal[\"exit_code\"]==0\n            and terminal[\"stdout_EOF\"] is True and terminal[\"stderr_EOF\"] is True\n            and not terminal[\"forced_cleanup\"] and not terminal.get(\"timed_out\")\n            and not terminal.get(\"error\") and not terminal.get(\"execution_error\")\n            and not terminal[\"cleanup_errors\"] and not terminal[\"running_descendants_after_cleanup\"]\n            and not terminal[\"terminated_process_groups\"] and not row[\"complete_retention_errors\"],\n            \"original complete process terminal and cleanup \"+row[\"label\"])\n    need(len(report[\"complete_populations\"])==1,\"exactly one independent fixed27 population\")\n    family=report[\"complete_populations\"][0]\n    compared=family[\"complete_comparison\"]\n    checks=compared[\"complete_checks\"]\n    need(family[\"population\"]==\"permute-fixed27\"\n        and family[\"status\"]==compared[\"status\"]==\"MATCH_OBSERVED_DIAGNOSTIC_ONLY\"\n        and compared[\"schema\"]==\"heptatorch.permute.fixed27.diagnostic-comparison.v1\"\n        and compared[\"complete\"] is True and compared[\"counts\"]==COUNTS\n        and compared[\"source\"]==report[\"source\"] and compared[\"native\"]==report[\"native\"],\n        \"complete actual comparison result binds the admitted image and exact population\")\n    need([(r[\"side\"],r[\"ordinal\"],r[\"name\"]) for r in checks]==\n        [(side,c[\"ordinal\"],c[\"name\"]) for side in (\"a\",\"b\") for c in plan[\"cases\"]]\n        and len(checks)==54\n        and all(r[\"equal\"] is True and r[\"complete_native\"]==r[\"complete_Torch\"]\n                and r[\"complete_native_original\"] and r[\"complete_Torch_original\"] for r in checks),\n        \"all54 whole native-versus-Torch case results match without projection loss\")\n    retained=report[\"complete_comparison_retention\"]\n    need(retained[\"status\"]==\"COMPLETE\" and retained[\"primary_present\"] is False\n        and retained[\"complete_checks\"]==checks and retained[\"complete_return\"]==compared,\n        \"the entire original comparison retention equals the complete returned result\")\n    need(set(family[\"native\"])=={\"a\",\"b\"} and family[\"reference\"] is not None,\n        \"complete observed native/reference returns retained\")\n    owner_roots=[]\n    refusal_receipts=[]\n    for side in (\"a\",\"b\"):\n        native=family[\"native\"][side][\"complete_wire_readback\"]\n        need(native[\"schema\"]==\"heptatorch.permute.fixed27.native-readback.v1\"\n            and native[\"complete\"] is True and native[\"source\"]==report[\"source\"]\n            and native[\"native\"]==report[\"native\"],\n            \"whole original packet reader bound actual cold \"+side)\n        names=(\"complete_permute_bindings\",\"complete_as_strided_bindings\",\"complete_clone_bindings\",\n            \"complete_retain_bindings\",\"complete_backward_bindings\",\"complete_mutation_bindings\",\n            \"complete_detach_bindings\")\n        need(tuple(len(native[k]) for k in names)==(30,4,1,24,19,1,1),\n            \"all real command payload windows and counts cold \"+side)\n        refused=[r for r in native[\"complete_permute_bindings\"] if r[\"native_status\"]!=0]\n        need([(r[\"case_ordinal\"],r[\"stage_index\"],r[\"native_status\"]) for r in refused]==\n            [(22,0,7),(23,0,2),(24,0,2),(25,0,7),(26,0,7)],\n            \"only the five exact expected local116 statuses cold \"+side)\n        owner=native[\"complete_original_Owner\"]\n        owner_roots.append(owner[\"root\"])\n        bad=[(i+1,f) for i,f in enumerate(owner[\"rows\"]) if f[\"status\"]!=0]\n        need([i for i,f in bad]==[r[\"window\"][\"last_frame\"] for r in refused],\n            \"all and only actual original nonzero Owner frames are the five local refusals cold \"+side)\n        for binding,(ordinal,frame) in zip(refused,bad):\n            need(binding[\"window\"][\"owner_root\"]==owner[\"root\"]\n                and frame[\"status\"]==binding[\"native_status\"]\n                and len(frame[\"commands\"])==1 and frame[\"commands\"][0][0]==116\n                and frame[\"records\"]==[] and frame[\"response\"][\"bytes\"]==32\n                and frame[\"request\"]==binding[\"request\"] and frame[\"response\"]==binding[\"response\"],\n                \"complete original32-byte refusal and actual command frame cold \"+side+\" case\"+str(binding[\"case_ordinal\"]))\n        refusal_receipts.append(dict(side=side,complete_bindings=refused))\n    need(len(set(owner_roots))==2,\"two distinct actual cold Owner packet journals\")\n    reference=family[\"reference\"][\"complete_observations\"][\"complete_component_result\"]\n    need(reference[\"schema\"]==\"heptatorch.permute.fixed27.profiled-reference.v1\"\n        and reference[\"complete\"] is True and reference[\"defaults_restored\"] is True\n        and reference[\"profile\"][\"num_threads\"]==1\n        and reference[\"profile\"][\"reported_CPU_capability\"]==\"AVX2\"\n        and reference[\"complete_observations\"][\"torch_version\"]==\"2.15.0+cpu\",\n        \"complete original profiled fixed Torch reference with defaults restored\")\n    receipt=family[\"complete_result_receipt\"]\n    need(Path(receipt[\"path\"])==out/\"population-results\"/\"permute-fixed27.json\",\n        \"actual complete family result physical path\")\n    saved=decode(whole(receipt[\"path\"],receipt[\"identity\"])[0])\n    need(saved=={k:v for k,v in family.items() if k!=\"complete_result_receipt\"},\n        \"whole persisted population equals the entire returned native/reference/comparison family\")\n    custody_raw,custody_fact=whole(out/\"custody.json\")\n    custody=decode(custody_raw)\n    need(custody[\"schema\"]==\"heptatorch.permute.fixed27.complete-actual-custody.v1\"\n        and custody[\"self_exclusions\"]==[\"custody.json\"],\n        \"complete original output custody excludes only itself\")\n    physical=[]\n    for path in sorted(out.rglob(\"*\")):\n        need(not path.is_symlink() and (path.is_dir() or path.is_file()),\n            \"regular complete output path \"+path.relative_to(out).as_posix())\n        if path.is_file() and path!=out/\"custody.json\":\n            physical.append(path.relative_to(out).as_posix())\n    files=custody[\"complete_files\"]\n    need(sorted(files)==sorted(physical) and custody[\"files\"]==len(files),\n        \"all actual original output files and no omitted failure or process streams\")\n    total=0\n    for name,row in files.items():\n        relative=PurePosixPath(name)\n        need(not relative.is_absolute() and str(relative)==name\n            and all(part not in (\"\",\".\",\"..\") for part in relative.parts),\n            \"canonical complete custody path \"+name)\n        data,identity=whole(out/name,row[\"identity\"])\n        total+=len(data)\n    need(total==custody[\"bytes\"],\"all complete raw packet/process/reference output bytes re-read\")\n    gate.update(status=\"PASS_FIXED27_ACTUAL_COMPLETE_COMPARISON\",\n        actual_diagnostic_native_complete=True,actual_diagnostic_Torch_complete=True,\n        complete_source=report[\"source\"],complete_native=report[\"native\"],\n        complete_source_owned_counts=COUNTS,actual_comparisons=54,actual_processes=3,\n        complete_expected_refusal_bindings=refusal_receipts,\n        complete_original_custody_identity=custody_fact,\n        complete_output_files=len(files),complete_output_bytes=total)\nexcept BaseException as error:\n    gate[\"complete_primary\"]=dict(type_module=type(error).__module__,\n        type_name=type(error).__qualname__,message=str(error),repr=repr(error),\n        notes=list(getattr(error,\"__notes__\",[])),complete_traceback=traceback.format_exc())\n    raise\nfinally:\n    encoded=(json.dumps(gate,sort_keys=True,indent=2,allow_nan=False)+\"\\n\").encode(\"utf-8\")\n    with gate_path.open(\"xb\") as stream:\n        assert stream.write(encoded)==len(encoded)\n        stream.flush()\n        os.fsync(stream.fileno())\n    assert whole(gate_path)[0]==encoded\n    print(\"COMPLETE_FIXED27_ACTUAL_OBSERVATION \"+json.dumps(dict(\n        status=gate[\"status\"],checks=len(gate[\"checks\"]),report=gate[\"complete_report_identity\"],\n        actual_diagnostic_native_complete=gate[\"actual_diagnostic_native_complete\"],\n        actual_diagnostic_Torch_complete=gate[\"actual_diagnostic_Torch_complete\"],\n        numeric_qualified=False,full_PyTorch_qualified=False),sort_keys=True,allow_nan=False),flush=True)\n";return (function buildNativeAddon(I,B,H,F,GATE){
"use strict";
const checks=[],literalEdits=[],jsonEdits=[];
function need(v,label){if(!v)throw Error(label);checks.push({label,passed:true});}
const clone=x=>JSON.parse(JSON.stringify(x)),encode=x=>JSON.stringify(x,null,2)+"\n";
const normalized=v=>Array.isArray(v)?v.map(normalized):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,normalized(v[k])])):v;
const eq=(a,b)=>JSON.stringify(normalized(a))===JSON.stringify(normalized(b));
const same=(a,b)=>a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
const only=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const safe=p=>typeof p==="string"&&!p.startsWith("/")&&!p.split("/").some(x=>!x||x==="."||x==="..");
function read(role){return JSON.parse(B[role]);}
need(I.schema==="heptatorch.permute.fixed27.native-workflow-input.v1","exact actual native gate builder input");
need(eq(Object.keys(I.inputs).sort(),Object.keys(B).sort()),"all complete physical input bodies supplied");
for(const[role,p]of Object.entries(I.inputs)){
 need(p&&safe(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0,"complete physical input "+role);
 need(typeof B[role]==="string"&&same(H.identity(B[role]),p),"whole input identity "+role);
}
for(const[role,p]of Object.entries(F.base))need(eq(I.inputs["before_"+role],p),"exact completed R9 base64 output "+role);
for(const role of ["base_program","base_input","base_return_manifest","public","scalar","diagnostic","source_checker","independent_SOURCE"])need(eq(I.inputs[role],F[role]),"fixed actual completed input "+role);
const manifest=read("base_return_manifest");
need(manifest.schema==="heptatorch.permute-r9-workflow.complete-physical-parts.v1"&&manifest.logical_aggregate_blob_created===false&&manifest.logical_aggregate_GET_permitted===false&&manifest.complete_ordered_parts.length===3,"complete immutable base-generation physical return manifest");
let parentRaw="",parentBytes=0;
for(const[n,p]of manifest.complete_ordered_parts.entries()){
 need(eq(only(p),I.inputs["base_return_part"+n])&&p.ordinal===n&&p.start===parentBytes&&p.end_exclusive===p.start+p.bytes,"complete contiguous parent result part "+n);
 parentRaw+=B["base_return_part"+n];parentBytes=p.end_exclusive;
}
need(parentBytes===manifest.whole.bytes&&same(H.identity(parentRaw),manifest.whole),"whole previous3016-check generator return from all physical parts");
const parent=JSON.parse(parentRaw);
need(parent.schema==="heptatorch.permute-r9-workflow-result.v1"&&parent.status==="COMPLETE_SOURCE_IDENTITY_SUCCESSOR_NO_ACTUAL_EXECUTION"&&parent.check_count===parent.checks.length&&parent.check_count===3016,"actual finite R9 base64 generation and full return census");
need(eq(parent.inputs,read("base_input")),"whole fixed parent execution input preserved");
for(const[role,key]of [["combined64","combined"],["downstream","downstream"],["publicSOURCE10","public_SOURCE"]]){
 const row=parent.outputs.find(x=>x.role===role);
 need(row&&eq(only(row),F.base[key])&&row.content===B["before_"+key],"whole parent output body "+role);
}
const P=read("public"),E=read("scalar"),D=read("diagnostic"),oldMap=read("before_downstream");
need(D.schema==="heptatorch.permute.fixed27.execution-source.v1"&&eq(D.counts,F.counts)&&D.process_seconds===600,"complete actual fixed27 diagnostic declaration");
need(eq(D.public_installation_contract,I.inputs.public)&&eq(D.parent_scalar_execution,I.inputs.scalar)&&eq(E.public_installation_contract,I.inputs.public),"exact same-image actual diagnostic and scalar parent inputs");
need(eq(D.candidate_source,P.candidate_source)&&eq(D.candidate_source,E.candidate_source),"same actual complete SOURCE image pair");
need(Object.keys(D.basis_files).length===12&&Object.keys(D.production_files).length===2,"all12 exact diagnostic basis and two whole process sources");
for(const[role,p]of Object.entries(D.basis_files))need(eq(I.inputs["basis_"+role],p),"whole actual diagnostic basis role "+role);
for(const[role,p]of Object.entries(D.production_files))need(eq(I.inputs["production_"+role],p),"whole actual diagnostic process role "+role);
need(D.numeric_qualified===false&&D.full_PyTorch_qualified===false&&D.old_image_qualification_transferred===false,"no source declaration qualifies actual numerics");
need(encode(oldMap)===B.before_downstream&&oldMap.source_files_count===434&&oldMap.source_files.length===434&&oldMap.archive_requested_roots===444,"complete actual R9 base SOURCE union and archive census");
need(oldMap.workflow.after_steps===64&&oldMap.workflow.path===F.base.combined.path,"actual original64 workflow metadata");
const sourceRows=clone(oldMap.source_files),byPath=new Map(sourceRows.map(p=>[p.path,p])),added=[];
need(byPath.size===434,"complete unique R9 base SOURCE union");
const desired=[I.inputs.public,I.inputs.scalar,I.inputs.diagnostic,I.inputs.source_checker,...Object.values(D.basis_files),...Object.values(D.production_files)];
for(const p of desired){
 const prior=byPath.get(p.path);
 if(prior)need(prior.bytes===p.bytes&&prior.sha256===p.sha256&&(!prior.blob_sha||prior.blob_sha===p.blob_sha),"current direct diagnostic SOURCE identity "+p.path);
 else{const q=only(p);sourceRows.push(q);byPath.set(q.path,q);added.push(q);}
}
need(added.length===8&&sourceRows.length===442,"exact eight new fixed27 direct executable dependencies");
need(!byPath.has(P.native_contract.path),"mutable active canonical native contract excluded from immutable SOURCE union");
const outMap=clone(oldMap);
function field(key,value,reason){jsonEdits.push({path:[key],before:clone(outMap[key]),after:clone(value),reason});outMap[key]=clone(value);}
field("source_files",sourceRows,"all434 original R9 inputs plus eight actual fixed27 direct sources");
field("source_files_count",442,"exact final complete SOURCE union");
field("archive_requested_roots",452,"same ten original archive parents plus all442 current physical sources");
field("workflow",{...oldMap.workflow,before_steps:64,after_steps:67},"original64 steps plus actual fixed27 execution and full archive/upload");
const provenance={schema:"heptatorch.permute.fixed27.actual-workflow-integration.v1",
 base_generation:{program:F.base_program,input:F.base_input,complete_return_manifest:F.base_return_manifest},
 before_combined:F.base.combined,before_downstream:F.base.downstream,
 diagnostic:F.diagnostic,source_checker:F.source_checker,independent_SOURCE_workflow:F.independent_SOURCE,
 public_installation_contract:F.public,parent_scalar_execution:F.scalar,
 source_publication_commit:D.source_publication_commit,candidate_source:D.candidate_source,counts:F.counts,
 steps_before:64,steps_after:67,source_files_before:434,source_files_after:442,
 archive_roots_before:444,archive_roots_after:452,added_complete_direct_sources:added,
 original64_names_order_numerical_commands_and_timeout_limits_preserved:true,
 original_dtype20886_and21000_per_run_limit_preserved:true,
 actual_native_command_uses_original_two_cold_Owners_and_fixed_Torch_reference:true,
 all54_exact_case_matches_required:true,all_five_expected_nonzero116_frames_per_cold_required:true,
 original_complete_PAX_pack_and_full_mode_owner_mtime_payload_readback_reused:true,
 actual_CPython:false,actual_native:false,actual_Torch:false,numeric_qualification:false,
 execution_pending:true,original_qualifications_or_failures_not_reclassified:true};
need(!Object.hasOwn(outMap,"permute_fixed27_actual_execution_gate"),"one new actual execution wiring record");
outMap.permute_fixed27_actual_execution_gate=provenance;
jsonEdits.push({path:["permute_fixed27_actual_execution_gate"],before_missing:true,after:clone(provenance),reason:"complete actual execution wiring provenance without claiming execution"});
const mapRaw=encode(outMap),mapPin={path:F.base.downstream.path,...H.identity(mapRaw)};
function replace(raw,before,after,reason,count){
 const offsets=[];let from=0,at;while((at=raw.indexOf(before,from))>=0){offsets.push(at);from=at+before.length;}
 need(offsets.length===count,"exact bookkeeping occurrence count "+reason);
 literalEdits.push({before,after,offsets,count,reason});
 return raw.split(before).join(after);
}
let prefix=B.before_combined;
prefix=replace(prefix,F.base.downstream.sha256,mapPin.sha256,"complete final downstream SHA256",3);
prefix=replace(prefix,"len(config_raw) == "+F.base.downstream.bytes,"len(config_raw) == "+mapPin.bytes,"complete downstream byte length",2);
prefix=replace(prefix,'config["source_files_count"] == len(config["source_files"]) == 434','config["source_files_count"] == len(config["source_files"]) == 442',"actual complete final SOURCE census",2);
prefix=replace(prefix,'len({pin["path"] for pin in config["source_files"]}) == 434','len({pin["path"] for pin in config["source_files"]}) == 442',"actual unique SOURCE census",1);
prefix=replace(prefix,"all434 fixed current public declarations","all442 fixed current public declarations","complete archive SOURCE scope",1);
function parts(raw){const chunks=raw.split(/(?=^      - name: )/m);return{header:chunks.shift(),steps:chunks.map(s=>({name:s.match(/^      - name: (.+)$/m)?.[1],raw:s,run:(s.match(/^        run: \|\n([\s\S]*)/m)?.[1]||"").split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n").replace(/\n+$/,"\n")}))};}
const before=parts(B.before_combined),current=parts(prefix);
need(before.steps.length===64&&current.steps.length===64&&before.header===current.header,"whole original64 header and steps retained");
need(eq(before.steps.map(s=>s.name),current.steps.map(s=>s.name)),"whole original64 names and exact order retained");
need(before.steps[1].raw===current.steps[1].raw&&before.steps[22].raw===current.steps[22].raw,"whole original initial24 checkout and20886 dtype step unchanged");
for(let n=45;n<=55;n++)need(before.steps[n-1].raw===current.steps[n-1].raw,"whole actual original numerical command unchanged "+n);
const gate=GATE.replace("@PINS@",JSON.stringify(JSON.stringify({public:F.public,scalar:F.scalar,diagnostic:F.diagnostic}))).replace("@COUNTS@",JSON.stringify(JSON.stringify(F.counts)));
need(!gate.includes("@PINS@")&&!gate.includes("@COUNTS@"),"complete final actual report checker has no placeholders");
const pinLines=desired.map(p=>"          "+p.sha256+"  "+p.path);
need(new Set(desired.map(p=>p.path)).size===desired.length,"unique complete actual process prerequisites");
const runLines=[
"      - name: Execute all fixed27 permute cases in two actual cold Owners and fixed Torch",
"        id: permute27",
"        if: "+"$"+"{{ always() && !cancelled() && steps.public_installation.outcome == 'success' }}",
"        shell: bash","        run: |","          set -euo pipefail",
'          cd "$GITHUB_WORKSPACE/.frontend"',
"          sha256sum --check <<'PERMUTE_PINS'",...pinLines,"          PERMUTE_PINS",
"          python3.12 -I -S -B tests/public_tensor_permute_native_v1/permute_run.py \\",
"            --contract-sha256 "+F.public.sha256+" \\",
"            --execution-sha256 "+F.scalar.sha256+" \\",
"            --diagnostic-sha256 "+F.diagnostic.sha256+" \\",
'            --installation "$MSE4005_PUBLIC_SCOPE/installation/installation.json" \\',
'            --build "$MSE4005_SCOPE/native" \\',
'            --dtype-runtime "$MSE4005_DTYPE_RUNTIME" \\',
'            --repository "$GITHUB_WORKSPACE/.native-active" \\',
'            --reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \\',
'            --output "$MSE4005_PUBLIC_SCOPE/permute27-diagnostic" \\',
'            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/permute27-diagnostic.console"',
"          python3.12 -I -S -B - <<'PERMUTE_ACTUAL'",
...gate.trimEnd().split("\n").map(s=>"          "+s),"          PERMUTE_ACTUAL",""];
const actualStep=runLines.join("\n");
need(current.steps[61].name==="Archive the complete native and public outputs with unchanged PAX custody","original full PAX archive step identified");
const archiveBefore=current.steps[61].raw;
const oldArchiveName="      - name: Archive the complete native and public outputs with unchanged PAX custody";
const newArchiveName="      - name: Archive all fixed27 results and complete original evidence with full PAX readback";
const oldTarget='"hia-training4005-scalar-public-archive-"',newTarget='"hia-permute27-complete-archive-"';
need(archiveBefore.split(oldArchiveName).length===2&&archiveBefore.split(oldTarget).length===2,"two exact archive extension spans");
const archiveStep=archiveBefore.replace(oldArchiveName,newArchiveName).replace(oldTarget,newTarget);
need(archiveStep.replace(newArchiveName,oldArchiveName).replace(newTarget,oldTarget)===archiveBefore,"entire original archive executable body inverse");
const upload=[
"      - name: Preserve every complete fixed27 actual output and full PAX archive including failures",
"        if: always()",
"        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
"        with:",
"          name: unified4005-permute27-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}",
"          path: |",
"            "+"$"+"{{ runner.temp }}/hia-training4005-scalar-public/",
"            "+"$"+"{{ runner.temp }}/hia-permute27-complete-archive-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}/",
"          if-no-files-found: error","          retention-days: 7","          compression-level: 0","          include-hidden-files: true",""].join("\n");
const addition=actualStep+archiveStep+upload,workflow=prefix+addition,after=parts(workflow);
need(after.steps.length===67&&after.header===before.header,"complete actual combined67 with original unchanged workflow header");
need(after.steps.slice(0,64).map(s=>s.raw).join("")===current.steps.map(s=>s.raw).join(""),"all original64 are exact final bookkept prefix");
const lengths=after.steps.map(s=>s.run.length);
need(lengths.every(n=>n<=21000)&&Math.max(...lengths)===20886,"unchanged20886 maximum and21000 per-run ceiling including actual27 step");
need(parts(B.before_public_SOURCE).steps.length===10,"original separate public SOURCE10 remains complete");
let reverse=prefix;
for(const e of literalEdits.slice().reverse()){
 const delta=e.after.length-e.before.length;
 for(let j=e.offsets.length-1;j>=0;j--){
  const at=e.offsets[j]+j*delta;
  need(reverse.slice(at,at+e.after.length)===e.after,"complete exact original64 reverse span "+e.reason);
  reverse=reverse.slice(0,at)+e.before+reverse.slice(at+e.after.length);
 }
}
need(workflow.slice(prefix.length)===addition&&workflow.slice(0,prefix.length)===prefix&&reverse===B.before_combined,"whole combined67-to-base64 inverse");
const inverse=clone(outMap);
for(const e of jsonEdits.slice().reverse()){
 const key=e.path[0];need(eq(inverse[key],e.after),"whole JSON reverse field "+key);
 if(e.before_missing)delete inverse[key];else inverse[key]=clone(e.before);
}
need(encode(inverse)===B.before_downstream,"whole complete final SOURCE map inverse");
return{schema:"heptatorch.permute.fixed27.native-workflow-return.v1",status:"READY_ACTUAL_FIXED27_EXECUTION_WITH_FULL_ORIGINAL64_PRESERVED",inputs:I,
 outputs:[{role:"combined67",path:F.base.combined.path,...H.identity(workflow),content:workflow},{role:"downstream",...mapPin,content:mapRaw},{role:"publicSOURCE10",...F.base.public_SOURCE,content:B.before_public_SOURCE}],
 complete_original64_literal_inverse:literalEdits,complete_JSON_inverse:jsonEdits,complete_added_steps:{content:addition,...H.identity(addition),steps:after.steps.slice(64).map((s,i)=>({ordinal:65+i,name:s.name,characters:s.run.length,...H.identity(s.raw)}))},
 complete_archive_inverse:{before:{...H.identity(archiveBefore),content:archiveBefore},after:{...H.identity(archiveStep),content:archiveStep},only_changes:[{before:oldArchiveName,after:newArchiveName},{before:oldTarget,after:newTarget}]},
 complete_actual_result_checker:{...H.identity(gate),content:gate},
 original64_step_evidence:current.steps.map((s,i)=>({ordinal:i+1,name:s.name,before:H.identity(before.steps[i].raw),after:H.identity(s.raw),unchanged:before.steps[i].raw===s.raw})),
 complete_SOURCE_union:sourceRows,added_complete_direct_sources:added,checks,check_count:checks.length,
 actual_CPython:false,actual_native:false,actual_Torch:false,numeric_qualification:false,refs_written:false};
})(I,B,H,F,GATE);}
