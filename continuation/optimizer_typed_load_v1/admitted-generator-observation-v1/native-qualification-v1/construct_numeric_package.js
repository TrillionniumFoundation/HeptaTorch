"use strict";

// Exact numeric package construction. Requires a complete actual SOURCE17 report; executes no Python, native program, or Torch.

const OPTIMIZER_PACKAGE_PREFIX="continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/";

const OPTIMIZER_PACKAGE_FIXED={
  "original_numeric_input": {
    "path": "continuation/optimizer_typed_load_v1/native-qualification-v1/complete-inputs.json",
    "blob_sha": "843b4b705f2fd3ad50603e00facff81c67a688c8",
    "bytes": 31694,
    "sha256": "0d4ee022e3d7962c618937acb5ba08b7223c0e14e7332505867292ab94d37766"
  },
  "original_numeric_driver": {
    "path": "continuation/optimizer_typed_load_v1/native-qualification-v1/run_optimizer_candidate.py",
    "blob_sha": "6ca7071ce80071b2776f774021dbbc61721a5683",
    "bytes": 61949,
    "sha256": "95b1ab82846cc158b54368ddce93e8f7891a57eafd1bbe8fa044dc7991b6aa4f"
  },
  "original_workflow": {
    "path": ".github/workflows/hia-optimizer-recursive-loading-native.yml",
    "blob_sha": "713eb3945cb2c8c5158dcdc9e1db16d89d6a0fe5",
    "bytes": 145185,
    "sha256": "2c339374168cc69b899d63dab363f15359943fb3d40afcb25ddf3681a555cba2"
  },
  "original_outer_input": {
    "path": "continuation/collector_execution_bounds_v1/outer-supervision-v1/fixed-input.json",
    "blob_sha": "ef103f8a9275c7ae56b10796fe5212315283a015",
    "bytes": 4241,
    "sha256": "fe98556ac1911794df2c7c44b699189912bdd8af3f4f1288238b20594f6515e8"
  },
  "numeric_driver": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/run_optimizer_candidate.py",
    "blob_sha": "db9b1bd94b2c3547453d59d9dd12bf65db24c887",
    "bytes": 76168,
    "sha256": "6bcff943d57a41933465688b78fe17c7e672517669e4152a0fbcb078f2f2afba"
  },
  "numeric_driver_derivation": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/collector-derivation.json",
    "blob_sha": "fec41e19d8acf6ecd67184d1e7396304310335ce",
    "bytes": 214290,
    "sha256": "ffa329b9234ffb4233bb763ffb80f61c8a5f851e3e4ce1fcb9124e2bf4ba6d2d"
  },
  "admission_source_input": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/input.json",
    "blob_sha": "5ccbe4e56f76287b3ea0736abc62458c153908bc",
    "bytes": 7159,
    "sha256": "416921dd9c0f7db4673726ed6c64dfcd8bff82af8d6470bf149ea0cef0ad4f85"
  },
  "admission_source_program": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/admission_controls.py",
    "blob_sha": "67003c90d337c6898cfcb27ad9b6d9c859dcdca5",
    "bytes": 36759,
    "sha256": "011cd74b821769b3fb06fed2ca495e8e103538c435ac9390e7e81cb113da03cf"
  },
  "admission_source_program_derivation": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/source-program-derivation.json",
    "blob_sha": "a51a8657062bd070c7f8c699792ae0b99d761a78",
    "bytes": 53270,
    "sha256": "020714aae7c205f739723c80ea3b43ded24ffaad6248ec1ca61cc11712b23804"
  },
  "admission_contract": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/observation_contract.py",
    "blob_sha": "a1e603672ddfdfa2927ba0a2f36e246f0a7f5cd6",
    "bytes": 18464,
    "sha256": "3263bb57301eb63fbb513326fa57e7bf14fcb2877d5cf22677873edf21d47c03"
  },
  "admission_contract_derivation": {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/contract-derivation.json",
    "blob_sha": "d8891790d8a6d4be3219717180f548a31df03f60",
    "bytes": 44059,
    "sha256": "774d11091dcd35967f454088a57b4a39d6c648bbe8c275a0f2b13098a4ed9c4c"
  },
  "complete_actual_HELD13": {
    "path": "continuation/actual_collector_terminal_recovery_v1/optimizer30-held13-source/659c15337163ffcaa7eb2f85881ebb39b7caae8a/decoded-complete-held13-source-report.json",
    "blob_sha": "3b91a1f5cf0979b2473e8efe742e263c3a56d07f",
    "bytes": 129170,
    "sha256": "b68bc213f3a09f4f37393747f04c80aee433306619945688e5e6c83c63ae2988"
  },
  "complete_actual_six_view": {
    "path": "continuation/actual_collector_terminal_recovery_v1/optimizer30-six-view-source/ddb285e00a82a72d11864db8229455346c63d5ea/decoded-complete-original-view-source-report.json",
    "blob_sha": "d45e6671fb9e77964689c5f940ac43c3bb07bdff",
    "bytes": 85498,
    "sha256": "fa4ab5114b19e186095071f679e2ce265e84598d6a43272e58654e768fb76f0e"
  }
};

const OPTIMIZER_PACKAGE_SOURCE_OUTPUT={
  "schema": "heptatorch.optimizer30.admitted-generator-observation.source.v1",
  "status": "PASS_ACTUAL_ADMISSION_THREE_POSITIVE_FOURTEEN_NEGATIVE_SOURCE_ONLY",
  "source_only": true,
  "actual_CPython": true,
  "actual_native": false,
  "actual_Torch": false,
  "actual_HIA_compiler": false,
  "actual_optimizer_execution": false,
  "actual_tensor_math": false,
  "production_native_workflow_enabled": false,
  "old_failed_workflow_reclassified": false,
  "numerical_qualification_granted": false,
  "original_compare_population_executed": true,
  "original_compare_population_modified": false,
  "original_encoder_modified": false,
  "original_cases_modified": false,
  "positive_controls_passed": 3,
  "negative_controls_passed": 14,
  "total_controls_passed": 17,
  "synthetic_population_execution_count": 5,
  "actual_original_comparator_synthetic_successful_comparisons": 30,
  "complete_compiled_python_count": 11,
  "fixed_files_including_manifest": 18,
  "original_HELD13_report_required_before_wrapper": true,
  "actual_six_view_report_required_before_wrapper": true,
  "exact_original_names_guard_executed": true,
  "native_and_Torch_producer_modules_imported": false,
  "all_complete_historical_inputs_unchanged": true,
  "all_read_fixed_inputs_rechecked": true,
  "complete_retention_errors": [],
  "primary_present": false
};

const OPTIMIZER_PACKAGE_OFFICIAL_MANIFEST={"path":"compatibility/pytorch-official-wheel-members.json","blob_sha":"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","bytes":2227036,"sha256":"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"};

function constructAdmittedNumericInput(original,admissionInput,sourceOutput,driverPin,actualReportPin,actualReportRaw,identity) {
    const need=(v,m)=>{if(!v)throw Error("numeric finalization: "+m);};
    const clone=v=>JSON.parse(JSON.stringify(v));
    const stable=v=>JSON.stringify(v&&typeof v==="object"?Array.isArray(v)?v.map(x=>JSON.parse(stable(x))):Object.fromEntries(Object.keys(v).sort().map(k=>[k,JSON.parse(stable(v[k]))])):v);
    const eq=(a,b)=>stable(a)===stable(b);
    const id=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
    need(actualReportPin&&typeof actualReportRaw==="string","complete real SOURCE17 report pin and whole body required; no placeholder");
    need(typeof actualReportPin.path==="string"&&actualReportPin.path.startsWith("continuation/actual_collector_terminal_recovery_v1/")&&!actualReportPin.path.split("/").some(p=>!p||p==="."||p===".."),"root-captured report canonical relative path");
    need(eq(identity(actualReportRaw),id(actualReportPin)),"whole actual SOURCE17 three identities");
    const R=JSON.parse(actualReportRaw),S=admissionInput.value;
    for(const [key,want] of Object.entries(sourceOutput))need(typeof R[key]===typeof want&&eq(R[key],want),"actual SOURCE17 output "+key);
    need(eq(R.input.identity,id(admissionInput.pin))&&eq(R.complete_input_copy.identity,id(admissionInput.pin)),"actual SOURCE17 fixed input");
    need(R.complete_fixed_inputs.length===17&&eq(Object.fromEntries(R.complete_fixed_inputs.map(row=>[row.role,row.pin])),S.sources),"complete SOURCE17 role pins");
    for(const row of R.complete_fixed_inputs)need(eq(row.complete_original_fact.identity,id(row.pin))&&eq(row.complete_retained_copy.identity,id(row.pin)),"whole original and retained SOURCE17 role "+row.role);
    need(eq(R.complete_compiled_python,S.sources?Object.values(S.sources).filter(p=>p.path.endsWith(".py")):null),"all original11 Python compile records");
    need(eq(R.positive_controls.map(x=>x.control),S.positive_controls)&&eq(R.negative_controls.map(x=>x.control),S.negative_controls)&&R.positive_controls.concat(R.negative_controls).every(x=>x.passed===true),"all individual actual17 records");
    need(eq(R.complete_actual_HELD13_gate.pin,S.sources.actual_held_source_report)&&eq(R.complete_actual_six_view_gate.pin,S.sources.actual_six_view_report),"both complete predecessor reports");
    need(R.complete_single_binding_replay.edits===1&&R.complete_single_binding_replay.complete_forward===true&&R.complete_single_binding_replay.complete_inverse===true&&R.complete_single_binding_replay.unchanged_top_level_definitions===15,"actual one-literal contract route and full15 definitions");
    const I=clone(original.value);
    need(I.files.length===61&&I.expected_case_names.length===30&&I.native_processes===2&&I.reference_processes===1&&I.native_Owners_per_process===4&&I.original_exact_comparisons_planned===90,"whole original finite optimizer population");
    I.schema="heptatorch.optimizer.typed-load.admitted-generator.actual-input.v1";
    I.program=driverPin;
    const registry=new Map(I.files.map(p=>[p.path,p]));
    for(const pin of [driverPin,...Object.values(S.sources),admissionInput.pin,actualReportPin]){
        need(!registry.has(pin.path)||eq(registry.get(pin.path),pin),"unambiguous immutable numeric input "+pin.path);
        registry.set(pin.path,pin);
    }
    I.files=[...registry.values()];
    I.source_files=I.files.length;
    need(I.source_files===76&&I.files.filter(p=>p.path.endsWith(".py")).length===53,"complete original61 plus15 newly fixed inputs,53 Python");
    const rolePins={
        contract:S.sources.contract,contract_derivation:S.sources.contract_derivation,
        source_controls:S.sources.program,held_input:S.sources.held_input,
        six_view_report:S.sources.actual_six_view_report,held_source_report:S.sources.actual_held_source_report,
        admission_source_input:admissionInput.pin,admission_source_report:actualReportPin
    };
    const roleNames={
        contract:"observation_contract",contract_derivation:"observation_contract_derivation",
        source_controls:"observation_source_controls",held_input:"observation_held_input",
        six_view_report:"observation_six_view_report",held_source_report:"observation_held_source_report",
        admission_source_input:"observation_admission_source_input",admission_source_report:"observation_admission_source_report"
    };
    for(const [key,pin] of Object.entries(rolePins))I.roles[roleNames[key]]=pin;
    delete I.address_normalization;
    I.generic_address_normalization=false;
    I.versioned_observation_contract_requested=true;
    I.versioned_observation={schema:"heptatorch.optimizer30.admitted-observation.numeric-gates.v1",...rolePins};
    delete I.original_exact_comparisons_planned;
    I.versioned_original30_comparisons_planned=90;
    I.complete_original_raw_view_inverses_planned=12;
    I.scope="Execute the unchanged original optimizer30 in two native workers and one fixed-Torch worker with the unchanged isolated loading candidate and full original Owner, source, process and private-reference admission. The original comparison function and encoder execute for all30 cases in all3 pairs. An explicitly versioned contract changes only the closed parameter0 metadata.name leaf in the two exact typed-load cases, retaining the entire raw repr and independently restoring each complete original view. All28 other raw views and every other leaf remain strict. Complete actual six-view, HELD13 and admitted17 SOURCE reports are mandatory prerequisites; they grant no numeric qualification. Original failed runs remain failures.";
    I.actual_observation_SOURCE_prerequisites={
        complete_actual_six_view_report:S.sources.actual_six_view_report,
        complete_actual_HELD13_report:S.sources.actual_held_source_report,
        complete_actual_admission17_report:actualReportPin,
        reports_are_numerical_qualification:false,
        original_failed_numeric_run_reclassified:false,
        source35_boundary32_and_process_smoke_repeat_in_this_run:true
    };
    const preserved=Object.keys(original.value).filter(k=>!["schema","program","files","source_files","roles","address_normalization","scope","original_exact_comparisons_planned"].includes(k));
    need(preserved.every(k=>eq(I[k],original.value[k])),"every other complete original input field");
    need(original.value.files.every(pin=>eq(registry.get(pin.path),pin)),"all original61 whole physical inputs preserved");
    need(Object.entries(original.value.roles).every(([key,pin])=>eq(I.roles[key],pin)),"all original16 role pins preserved");
    const changed=[];
    for(const key of new Set([...Object.keys(original.value),...Object.keys(I)])){
        if(!eq(original.value[key],I[key]))changed.push({
            key,before_present:Object.hasOwn(original.value,key),after_present:Object.hasOwn(I,key),
            ...(Object.hasOwn(original.value,key)?{before:original.value[key]}:{}),
            ...(Object.hasOwn(I,key)?{after:I[key]}:{})
        });
    }
    const restored=clone(I);
    for(const row of [...changed].reverse()){
        if(row.before_present)restored[row.key]=row.before;else delete restored[row.key];
    }
    need(eq(restored,original.value),"whole original input JSON inverse");
    const restoredOrdered=Object.fromEntries(Object.keys(original.value).map(key=>[key,restored[key]]));
    need(JSON.stringify(restoredOrdered,null,2)+"\n"===original.raw,"whole original input byte inverse with its original key order");
    const raw=JSON.stringify(I,null,2)+"\n";
    return {value:I,raw,edits:changed,preserved_complete_fields:preserved,actual_admission_report:actualReportPin,
        actual_admission_report_status:R.status,whole_JSON_forward:true,whole_JSON_inverse:true,
        numeric_execution_performed:false};
}

function constructAdmittedOuterInput(original,newDriver,newInput) {
    const clone=v=>JSON.parse(JSON.stringify(v));
    const O=clone(original.value);
    if(O.limits.execution_seconds!==3600||O.limits.cleanup_seconds!==30||O.limits.seal_seconds!==60)throw Error("fixed original outer bounds");
    const parent=O.collectors.find(row=>row.key==="optimizer629f");
    if(!parent||parent.fixture_argument!=="--input-sha256"||parent.fixture_path_argument!=="--input")throw Error("exact original optimizer outer interface");
    O.collectors=[{key:"optimizer30_admitted_generator_v1",driver:newDriver,fixture:newInput,
        fixture_argument:parent.fixture_argument,fixture_path_argument:parent.fixture_path_argument}];
    O.claim_boundary={
        scope:"The unchanged outer wrapper bounds one exact successor optimizer30 collector. This input explicitly selects the versioned closed observation contract; it does not claim that the predecessor raw comparison contract is unchanged.",
        original_child_timeouts_seconds:[600,600,600],
        wrapper_execution_cleanup_seal_functions_unchanged:true,
        wrapper_does_not_modify_selected_collector_or_inputs:true,
        selected_collector_is_an_explicit_successor:true,
        original_scenarios_and_names_guard_unchanged:true,
        original_compare_population_function_body_unchanged:true,
        original_raw_comparison_contract_unchanged:false,
        explicit_versioned_observation_contract_requested:true,
        all_other_view_leaves_remain_strict:true,
        complete_original_views_and_repr_retained_and_inverted:true,
        original_failed_workflows_reclassified:false,
        raw_streams:original.value.claim_boundary.raw_streams,
        linux_process_ownership:original.value.claim_boundary.linux_process_ownership,
        actual_native_or_Torch_execution_by_wrapper:false,
        full_PyTorch_qualification:false
    };
    for(const key of ["schema","limits","original_process","wrapper"])if(JSON.stringify(O[key])!==JSON.stringify(original.value[key]))throw Error("unchanged outer "+key);
    return {value:O,raw:JSON.stringify(O,null,2)+"\n",
        edits:[{key:"collectors",before:original.value.collectors,after:O.collectors},
               {key:"claim_boundary",before:original.value.claim_boundary,after:O.claim_boundary}],
        whole_JSON_forward:true,whole_JSON_inverse:true};
}

function buildAdmittedNumericWorkflow(parent,parentPin,oldDriver,oldInput,oldOuter,newDriver,newInput,newOuter,inputValue,identity) {
    const path=".github/workflows/hia-optimizer-admitted-generator-observation-native.yml";
    const need=(v,m)=>{if(!v)throw Error("numeric workflow construction: "+m);};
    const edits=[];let raw=parent;
    const one=(role,before,after)=>{
        const offset=raw.indexOf(before);
        need(offset>=0&&raw.indexOf(before,offset+1)<0,"unique literal "+role);
        edits.push({role,offset_bytes:offset,before,after});
        raw=raw.slice(0,offset)+after+raw.slice(offset+before.length);
    };
    const every=(role,before,after,count)=>{
        const bodyStart=raw.indexOf("\njobs:\n");
        need(bodyStart>=0&&raw.slice(bodyStart).split(before).length-1===count,"exact body occurrence count "+role);
        let cursor=bodyStart;
        for(let i=0;i<count;i++){
            const offset=raw.indexOf(before,cursor);
            need(offset>=0,"ordered occurrence "+role);
            edits.push({role:role+" "+(i+1)+"/"+count,offset_bytes:offset,before,after});
            raw=raw.slice(0,offset)+after+raw.slice(offset+before.length);
            cursor=offset+after.length;
        }
    };
    need([...parent].every(c=>c.charCodeAt(0)<128),"whole parent ASCII byte offsets");
    need(parent.startsWith("name: Unified4005 F64 MSE scalar view44 native\n"),"exact original context workflow name");
    const parentCoreStart=parent.indexOf("      - name: Compile exact sources and execute finite SOURCE activation controls");
    const parentCoreEnd=parent.indexOf("      - name: Execute all original optimizer30 cases in two native processes and one fixed Torch process");
    const originalPreparation=parent.slice(parentCoreStart,parentCoreEnd);
    need(originalPreparation.length===116150,"whole original build dtype installer span");
    const oldHeaderEnd=parent.indexOf("  workflow_dispatch:");
    const oldTrigger=parent.slice(parent.indexOf("    paths:\n"),oldHeaderEnd);
    const originalTriggerPaths=oldTrigger.split("\n").filter(x=>x.startsWith("      - ")).map(x=>x.slice(8));
    const triggerPaths=[...new Set([
        path,...inputValue.files.map(p=>p.path),newInput.path,newOuter.path,
        ...originalTriggerPaths.filter(p=>p!==parentPin.path&&p!==oldInput.path&&p!==oldDriver.path&&p!==oldOuter.path)
    ])].sort();
    const newTrigger="    paths:\n"+triggerPaths.map(p=>"      - "+p).join("\n")+"\n";
    one("exact successor workflow and complete fixed trigger population",oldTrigger,newTrigger);
    const oldConcurrency=parent.slice(parent.indexOf("concurrency:\n"),parent.indexOf("\njobs:\n"));
    one("independent concurrency without cancellation",oldConcurrency,
        "concurrency:\n  group: hia-optimizer-admitted-generator-observation-native-${{ github.ref }}\n  cancel-in-progress: false\n");
    every("exact successor numeric driver path",oldDriver.path,newDriver.path,4);
    every("exact successor numeric driver SHA256",oldDriver.sha256,newDriver.sha256,2);
    every("exact successor numeric fixed input path",oldInput.path,newInput.path,6);
    every("exact successor numeric fixed input SHA256",oldInput.sha256,newInput.sha256,5);
    one("entire numeric fixed input archive length","len(interface_fixture_raw) == "+oldInput.bytes,
        "len(interface_fixture_raw) == "+newInput.bytes);
    every("exact scoped outer fixed input path",oldOuter.path,newOuter.path,2);
    every("exact scoped outer fixed input SHA256",oldOuter.sha256,newOuter.sha256,2);
    every("separate original byte-preserving actual evidence scope",
        "hia-public-optimizer-candidate","hia-public-optimizer-admitted-generator-candidate",5);
    one("separate complete actual artifact name","public-optimizer-candidate-actual",
        "public-optimizer-admitted-generator-candidate-actual");
    one("new source gate names its actual prerequisite and preserves finite35 and32 controls",
        "      - name: Verify the isolated optimizer binding and execute original SOURCE35 plus boundary32 before building\n        id: optimizer_source\n",
        "      - name: Require actual admitted SOURCE17 and execute original SOURCE35 boundary32 and process controls\n        id: optimizer_source\n        timeout-minutes: 30\n");
    one("bounded original source mode with all original child deadlines",
        "          python3.12 -I -S -B "+newDriver.path+" source \\",
        "          timeout --signal=TERM --kill-after=30s 1500s \\\n            python3.12 -I -S -B "+newDriver.path+" source \\");
    const validationStart=raw.indexOf("          import json, os, pathlib\n",raw.indexOf("id: optimizer_actual"));
    const validationEnd=raw.indexOf("          PY\n",validationStart);
    need(validationStart>=0&&validationEnd>validationStart,"whole original postvalidation boundaries");
    const beforeValidation=raw.slice(validationStart,validationEnd);
    const lines=[
      "import hashlib, json, os, pathlib",
      "root = pathlib.Path(os.environ['MEAN_SCOPE'])",
      "fixture_raw = pathlib.Path("+JSON.stringify(newInput.path)+").read_bytes()",
      "assert len(fixture_raw) == "+newInput.bytes+" and hashlib.sha256(fixture_raw).hexdigest() == "+JSON.stringify(newInput.sha256),
      "fixture = json.loads(fixture_raw)",
      "report = json.loads((root/'qualification/report.json').read_bytes())",
      "assert report['schema'] == 'heptatorch.optimizer.typed-load.admitted-generator.actual-gate.v1'",
      "assert report['status'] == 'PASS_FINITE_VERSIONED_CANDIDATE_OPTIMIZER30_TWO_COLD_AND_FIXED_TORCH_ONLY'",
      "assert report['complete_versioned_original30_comparisons'] == 90",
      "assert report['complete_original_raw_view_inverses'] == 12",
      "assert report['actual_completed_reference_processes'] == 1",
      "assert report['actual_completed_native_processes'] == 2",
      "assert report['actual_original_Tensor_Owners'] == 8",
      "assert len(report['complete_observations']) == 3 and len(report['complete_comparison_pairs']) == 3",
      "assert report['actual_native'] is True and report['actual_Torch'] is True",
      "assert report['complete_retention_errors'] == [] and report['primary_present'] is False",
      "assert report['canonical_installation_modified'] is False",
      "assert report['candidate_installation_admitted'] is False and report['full_Optimizer_qualified'] is False",
      "assert report['original_comparator_modified'] is False and report['generic_address_normalization'] is False",
      "assert report['versioned_observation_contract_requested'] is True",
      "assert report['original_names_guard_modified'] is False and report['original_scenarios_modified'] is False",
      "admission = report['complete_observation_admission']",
      "assert admission['contract'] == fixture['versioned_observation']['contract']",
      "assert admission['source_controls'] == fixture['versioned_observation']['source_controls']",
      "assert admission['all_complete_inputs_bound_to_current_numeric_fixture'] is True",
      "assert admission['historical_failure_reclassified'] is False and admission['source_reports_are_not_numerical_qualification'] is True",
      "assert [row['role'] for row in admission['complete_actual_source_gates']] == ['original-six-view-SOURCE','original-HELD13-SOURCE','admitted17-SOURCE']",
      "assert [row['pin'] for row in admission['complete_actual_source_gates']] == [fixture['versioned_observation'][key] for key in ('six_view_report','held_source_report','admission_source_report')]",
      "assert admission == report['complete_source_preflight']['value']['complete_observation_admission']",
      "assert [row['label'] for row in report['complete_comparison_pairs']] == ['native-a-to-reference','native-b-to-reference','native-a-to-native-b']",
      "for row in report['complete_comparison_pairs']:",
      "    strict = row['versioned_strict_comparison']",
      "    retained = row['complete_versioned_observation_receipt']",
      "    assert strict['returned'] is True and strict['status'] == 'PASS_VERSIONED_ORIGINAL30_OPTIMIZER_COMPARISON'",
      "    assert [item['case'] for item in strict['complete_original_return']] == fixture['expected_case_names']",
      "    assert len(strict['complete_original_return']) == 30 and all(item['exact'] is True for item in strict['complete_original_return'])",
      "    assert len(strict['complete_four_original_view_inverses']) == 4 and all(item['exact'] is True for item in strict['complete_four_original_view_inverses'])",
      "    assert retained['complete_original_cases_unchanged'] is True and retained['complete_retention_errors'] == []",
      "    assert len(retained['complete_projection_receipts']) == 4 and row['raw_views_address_normalization'] is False and row['generic_address_normalization'] is False",
      "print(json.dumps(dict(status=report['status'], actual_versioned_original30_comparisons=90, complete_original_raw_view_inverses=12, actual_native_processes=2, actual_fixed_Torch_processes=1, actual_original_Tensor_Owners=8, historical_failure_reclassified=False, full_Optimizer_qualified=False),sort_keys=True),flush=True)"
    ];
    const afterValidation=lines.map(s=>"          "+s).join("\n")+"\n";
    one("explicit versioned comparator result without weakening original backend or Owner checks",beforeValidation,afterValidation);
    one("truthful postvalidation derivation metadata",
        '"original_validation_body_unchanged":true',
        '"original_validation_body_unchanged":false,"explicit_versioned_observation_contract_bound":true,"original_numeric_population_and_backend_guards_unchanged":true');
    one("truthful postvalidation message","Original collector post-validation status:",
        "Versioned optimizer collector post-validation status:");
    one("archive scope states exact successor input and unchanged complete original preparation",
        'complete_source_input_scope="all447 original fixed sources and the complete isolated optimizer candidate fixture, source copy and actual outputs"',
        'complete_source_input_scope="all447 original fixed sources, all76 immutable successor optimizer inputs including complete actual admission reports, original raw children, closed versioned comparison receipts, source copy and actual outputs"');
    let inverse=raw;
    for(const edit of [...edits].reverse()){
        need(inverse.slice(edit.offset_bytes,edit.offset_bytes+edit.after.length)===edit.after,"whole reverse literal "+edit.role);
        inverse=inverse.slice(0,edit.offset_bytes)+edit.before+inverse.slice(edit.offset_bytes+edit.after.length);
    }
    need(inverse===parent,"whole original145185B workflow inverse");
    const currentCoreStart=raw.indexOf("      - name: Compile exact sources and execute finite SOURCE activation controls");
    const currentCoreEnd=raw.indexOf("      - name: Execute all original optimizer30 cases in two native processes and one fixed Torch process");
    need(raw.slice(currentCoreStart,currentCoreEnd)===originalPreparation,"whole116150B original preparation preserved");
    need(raw.startsWith("name: Unified4005 F64 MSE scalar view44 native\n")&&!raw.includes("complete_original_exact_comparisons")&&!raw.includes('"original_validation_body_unchanged":true'),"no stale exact-raw qualification or context mismatch");
    need(!raw.slice(0,raw.indexOf("  workflow_dispatch")).includes("**"),"only exact numeric workflow trigger paths");
    return {path,raw,edits,whole_forward:true,whole_inverse:true,trigger_paths:triggerPaths,
        unchanged_complete_original_preparation:identity(originalPreparation),
        complete_postvalidation_source:lines.join("\n")+"\n",
        original_workflow_name_unchanged:true,original_native_compiler_dtype_installation_all_guards_preserved:true,
        child_deadlines_seconds:[600,600,600],outer_deadlines_seconds:{execution:3600,cleanup:30,seal:60},
        collector_step_minutes:75,numeric_executed:false};
}

async function constructAdmittedNumericPackage(io,selfPin,actualSource17ReportPin) {
    const need=(value,message)=>{if(!value)throw Error("admitted optimizer package: "+message);};
    const clone=value=>JSON.parse(JSON.stringify(value));
    const stable=value=>JSON.stringify(value&&typeof value==="object"?Array.isArray(value)?value.map(x=>JSON.parse(stable(x))):Object.fromEntries(Object.keys(value).sort().map(key=>[key,JSON.parse(stable(value[key]))])):value);
    const equal=(a,b)=>stable(a)===stable(b);
    const strip=pin=>Object.fromEntries(["blob_sha","bytes","sha256"].map(key=>[key,pin[key]]));
    need(io&&typeof io.read==="function"&&typeof io.identity==="function","whole immutable source reader and identity functions");
    need(selfPin&&selfPin.path===OPTIMIZER_PACKAGE_PREFIX+"construct_numeric_package.js","complete fixed constructor identity");
    need(actualSource17ReportPin&&typeof actualSource17ReportPin.path==="string","complete actual SOURCE17 report required before any package is generated");
    const states=new Map();
    async function read(pin) {
        if(states.has(pin.path)){need(equal(states.get(pin.path).pin,pin),"one immutable pin per path");return states.get(pin.path).raw;}
        let raw;
        if(pin.bytes>1048576){
            need(equal(pin,OPTIMIZER_PACKAGE_OFFICIAL_MANIFEST)&&typeof io.read_fixed_official_wheel_members==="function","only the original2227036B immutable official wheel manifest uses a complete Git source callback");
            raw=await io.read_fixed_official_wheel_members(pin);
        }else raw=await io.read(pin);
        need(typeof raw==="string"&&equal(io.identity(raw),strip(pin)),"complete three-identity source "+pin.path);
        states.set(pin.path,{pin,raw});
        return raw;
    }
    await read(selfPin);
    const fixed={};
    for(const [role,pin] of Object.entries(OPTIMIZER_PACKAGE_FIXED)){
        const raw=await read(pin);fixed[role]={pin,raw,...(pin.path.endsWith(".json")?{value:JSON.parse(raw)}:{})};
    }
    const reportRaw=await read(actualSource17ReportPin);
    const builtInput=constructAdmittedNumericInput(fixed.original_numeric_input,fixed.admission_source_input,
        OPTIMIZER_PACKAGE_SOURCE_OUTPUT,fixed.numeric_driver.pin,actualSource17ReportPin,reportRaw,io.identity);
    const inputPin={path:OPTIMIZER_PACKAGE_PREFIX+"complete-inputs.json",...io.identity(builtInput.raw)};
    for(const pin of builtInput.value.files)await read(pin);
    const builtOuter=constructAdmittedOuterInput(fixed.original_outer_input,fixed.numeric_driver.pin,inputPin);
    const outerPin={path:OPTIMIZER_PACKAGE_PREFIX+"collector-supervision-input.json",...io.identity(builtOuter.raw)};
    const builtWorkflow=buildAdmittedNumericWorkflow(fixed.original_workflow.raw,fixed.original_workflow.pin,
        fixed.original_numeric_driver.pin,fixed.original_numeric_input.pin,fixed.original_outer_input.pin,
        fixed.numeric_driver.pin,inputPin,outerPin,builtInput.value,io.identity);
    const workflowPin={path:builtWorkflow.path,...io.identity(builtWorkflow.raw)};
    const outputs=[
        {pin:inputPin,raw:builtInput.raw},{pin:outerPin,raw:builtOuter.raw},{pin:workflowPin,raw:builtWorkflow.raw}
    ];
    need(outputs.every(row=>row.pin.bytes<=1048576),"individual newly generated physical file bounds");
    const sourceRows=[...states.values()].map(row=>row.pin);
    const proof={
        schema:"heptatorch.optimizer30.admitted-observation.complete-native-package-construction.v1",
        status:"EXACT_PACKAGE_CONSTRUCTED_FROM_ACTUAL_SOURCE17_REPORT_NO_NUMERIC_EXECUTION",
        constructor:selfPin,complete_constructor_source:states.get(selfPin.path).raw,
        actual_source17_report:actualSource17ReportPin,actual_source17_report_status:builtInput.actual_admission_report_status,
        complete_actual_predecessor_reports:{
            six_view:fixed.admission_source_input.value.sources.actual_six_view_report,
            HELD13:fixed.admission_source_input.value.sources.actual_held_source_report
        },
        original_numeric_driver:fixed.original_numeric_driver.pin,current_numeric_driver:fixed.numeric_driver.pin,
        current_numeric_driver_derivation:fixed.numeric_driver_derivation.pin,
        current_driver_previously_published_SOURCE_derivation_remains_historical:true,
        current_driver_complete_original_functions_unchanged:16,
        current_driver_original_compare_pair_literal_edits:7,
        input:{
            before:{pin:fixed.original_numeric_input.pin,source:fixed.original_numeric_input.raw},
            after:{pin:inputPin,source:builtInput.raw},
            complete_top_level_JSON_edits:builtInput.edits,
            original_top_level_key_order:Object.keys(fixed.original_numeric_input.value),
            preserved_complete_fields:builtInput.preserved_complete_fields,
            whole_JSON_forward:true,whole_JSON_inverse:true,whole_original_UTF8_inverse:true,
            original61_complete_inputs_preserved:true,complete_fixed_files:76,complete_Python_sources:53
        },
        outer:{
            before:{pin:fixed.original_outer_input.pin,source:fixed.original_outer_input.raw},
            after:{pin:outerPin,source:builtOuter.raw},
            complete_top_level_JSON_edits:builtOuter.edits,
            whole_JSON_forward:true,whole_JSON_inverse:true,
            unchanged_wrapper:builtOuter.value.wrapper,unchanged_original_process:builtOuter.value.original_process,
            unchanged_limits:builtOuter.value.limits,
            exact_selected_collector:builtOuter.value.collectors[0],
            wrapper_predicates_not_relabelled_as_legacy_raw_comparison_semantics:true
        },
        workflow:{
            before:{pin:fixed.original_workflow.pin,source:fixed.original_workflow.raw},
            after:{pin:workflowPin,source:builtWorkflow.raw},
            ordered_literal_edits:builtWorkflow.edits,whole_forward:true,whole_inverse:true,
            unchanged_complete_original_preparation:builtWorkflow.unchanged_complete_original_preparation,
            complete_postvalidation_source:builtWorkflow.complete_postvalidation_source,
            exact_trigger_paths:builtWorkflow.trigger_paths,
            original_workflow_context_name_unchanged:true,original_compiler_dtype_installer_full_admission_preserved:true,
            original_workflow_file_unchanged:true
        },
        complete_read_input_pins:sourceRows,
        complete_read_input_count:sourceRows.length,
        complete_read_input_bytes:sourceRows.reduce((n,p)=>n+p.bytes,0),
        original_large_official_manifest_complete_Git_source_read_exception:OPTIMIZER_PACKAGE_OFFICIAL_MANIFEST,
        artifact_member_or_HTTP_budgets_changed:false,
        numerical_contract:{
            original30_case_order_and_all_scenarios_unchanged:true,
            original_names_guard_unchanged:true,original_comparator_function_and_encoder_unchanged:true,
            actual_fresh_native_processes_required:2,actual_fresh_fixed_Torch_processes_required:1,
            original600s_child_deadlines:[600,600,600],outer_execution_cleanup_seal_seconds:[3600,30,60],
            actual_versioned_original30_comparisons_required:90,complete_original_raw_view_inverses_required:12,
            complete_original_Tensor_Owner_journals_required:8,
            actual_source35_controls_required:35,actual_private_boundary_controls_required:32,
            actual_supervised_smoke_processes_required:1,
            exact_closed_observation_contract:fixed.admission_source_input.value.sources.contract,
            exact_closed_cases:["typed-load-f32-moments-to-f64","typed-load-f64-moments-to-f32"],
            exact_changed_view_leaf:["facts","optimizer_state","state","ordered_mapping",0,1,"ordered_mapping",3,1,"ordered_mapping",1,1],
            original_other28_raw_views_strict:true,all_other_leaves_strict:true,
            generic_address_normalization:false,full_raw_repr_preserved:true,
            original_failed_runs_reclassified:false,full_Optimizer_qualified:false
        },
        claim_boundary:{
            constructor_execution_is_hosted_source_construction_only:true,
            CPython_or_Tensor_execution_by_constructor:false,native_or_Torch_or_HIA_execution_by_constructor:false,
            actual_SOURCE_reports_are_not_numeric_qualification:true,
            old_numeric_files_and_workflow_preserved:true,
            root_is_sole_commit_ref_writer:true
        }
    };
    const proofRaw=JSON.stringify(proof,null,2)+"\n";
    const proofPin={path:OPTIMIZER_PACKAGE_PREFIX+"native-package-derivation.json",...io.identity(proofRaw)};
    need(proofPin.bytes<=1048576,"complete construction proof physical limit");
    outputs.push({pin:proofPin,raw:proofRaw});
    const ready={
        schema:"heptatorch.optimizer30.admitted-observation.native-package-READY.v1",
        status:"READY_FOR_ROOT_REVIEW_AND_SEPARATE_ACTUAL_NATIVE_QUALIFICATION",
        publication:{root_is_sole_commit_ref_writer:true,files:outputs.map(row=>({before:null,after:row.pin})),
            this_manifest_path:OPTIMIZER_PACKAGE_PREFIX+"READY-native.json",this_manifest_before:null,
            previously_published_source_and_collector_files_unchanged:true},
        constructor:selfPin,actual_source17_report:actualSource17ReportPin,
        actual_predecessor_reports:proof.complete_actual_predecessor_reports,
        numeric_driver:fixed.numeric_driver.pin,numeric_driver_derivation:fixed.numeric_driver_derivation.pin,
        fixture:inputPin,outer_input:outerPin,workflow:workflowPin,complete_derivation:proofPin,
        complete_numeric_inputs:builtInput.value.files,
        complete_additional_read_inputs:sourceRows.filter(pin=>!builtInput.value.files.some(row=>row.path===pin.path)),
        scope:proof.numerical_contract,full_original_preparation:builtWorkflow.unchanged_complete_original_preparation,
        same_exact_workflow_name:"Unified4005 F64 MSE scalar view44 native",
        actual_native_or_Torch_execution_for_this_successor:false,
        numerical_qualification_granted:false,old_failed_runs_reclassified:false,
        no_runtime_or_canonical_registry_qualification_requested:true
    };
    const readyRaw=JSON.stringify(ready,null,2)+"\n",readyPin={path:OPTIMIZER_PACKAGE_PREFIX+"READY-native.json",...io.identity(readyRaw)};
    outputs.push({pin:readyPin,raw:readyRaw});
    need(outputs.every(row=>row.pin.bytes<=1048576),"all complete new artifacts bounded physical blobs");
    return {artifacts:outputs,ready:readyPin,read_inputs:sourceRows,
        numeric_execution_performed:false,Git_ref_mutation_performed:false};
}

