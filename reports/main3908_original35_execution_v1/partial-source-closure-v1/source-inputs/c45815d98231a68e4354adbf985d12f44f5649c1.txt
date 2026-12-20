function deriveOriginal35ExecutionWorkflow(result,U,gitBlob) {
  "use strict";
  const need=(ok,label)=>{if(!ok)throw Error("original35 native workflow: "+label);};
  const ns="tools/current_runtime/main3908_original35_execution_v1",path=".github/workflows/hia-main3908-original35-native.yml";
  const spec=result.complete_contract,contract=result.complete_identities[ns+"/contract.json"];
  need(spec.execution_enabled===(spec.actual_source_activation!==null),"explicit whole source activation");
  const pins={};for(const name of Object.keys(result.complete_workflow_input_pins).sort()){
    const row=result.complete_workflow_input_pins[name];
    need(!name.startsWith("/")&&!name.includes("\\")&&name.split("/").every(x=>x&&x!=="."&&x!==".."),"fixed relative pin");
    pins[name]={bytes:row.bytes,sha256:row.sha256};
  }
  const dirs=["tools/runtime_cli","tests/runtime_cli",
    "tools/current_runtime/linker_image16_object_stream_native_v1",
    "tools/current_runtime/linker_image16_object_stream_v1",
    "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification",
    "tools/current_runtime/main3870_wide_adam_source_v1/source",
    "tools/current_runtime/main3884_call_forwarders_native_v1",
    "tools/current_runtime/main3884_call_forwarders_preflight_v1",
    "tools/current_runtime/main3884_call_forwarders_source_v1",
    "tools/current_runtime/main3884_step64_preflight_v1","tools/current_runtime/main3884_step64_source_v1",
    "reports/main3884_call_forwarders_source_v1/actual-50535865227-v1",
    "tests/main3884_call_forwarders_public48_v1","tests/main3884_step64_public16x2_v1",
    "tools/current_runtime/main3908_original48_application_gate_v1"];
  const lines=['name: "Main3908 complete original35 and separate F64 on one explicit image"',
    'on:','  workflow_dispatch: {}','  push:','    branches:','      - "main"','      - "hia/continuation-20261215"',
    '    paths:','      - "'+ns+'/**"','      - "tests/main3908_original35_candidate_v1/**"',
    '      - "tools/current_runtime/main3908_generator131_v1/**"','      - "'+path+'"',
    'permissions:','  contents: read','jobs:','  native:','    if: '+(spec.execution_enabled?'true':'false'),
    '    runs-on: "ubuntu-24.04"','    timeout-minutes: 360','    steps:'];
  function checkout(name,destination,ref,items,repository){
    lines.push('      - name: '+JSON.stringify(name),'        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"','        with:');
    if(repository)lines.push('          repository: '+JSON.stringify(repository));
    lines.push('          ref: '+JSON.stringify(ref),'          path: '+JSON.stringify(destination),'          persist-credentials: false',
      '          fetch-depth: 1','          filter: "blob:none"','          sparse-checkout-cone-mode: false','          sparse-checkout: |');
    for(const item of items)lines.push('            /'+item);
  }
  checkout("Read every complete execution/source input","current35","$"+"{{ github.sha }}",
    [...new Set([...Object.keys(pins),...dirs.map(x=>x+"/")])]);
  checkout("Read the fixed original toolchain and215 inputs","baseline",spec.baseline_commit,
    ["tools/","tests/","validation/","compatibility/",".github/workflows/",
     "reports/cross_family_add_v2/","reports/f32_factory_explicit_modes_v1/","reports/legacy_autograd_session_v1/",
     "reports/public_leaf_canonical_handle_v1/","reports/scoped_common2778_source_recovery_v1/",
     "reports/scoped_common2778_union_v1/","reports/scoped_complete2487_v1/"]);
  checkout("Read the exact upstream HIA compiler","hepta",spec.upstream_commit,
    ["hepta/","tools/","examples/hia_bootstrap/","docs/"],spec.upstream_repository);
  checkout("Read the unchanged canonical800 source beforeimages","canonical-parent",spec.canonical_parent_commit,
    ["tests/qualify_current_runtime.py","tools/current_runtime/qualification.py","validation/current-runtime800/qualification-plan.json"]);
  function run(name,body,always){
    lines.push('      - name: '+JSON.stringify(name));if(always)lines.push('        if: always()');
    lines.push('        shell: bash','        run: |','          set -euo pipefail');
    for(const line of body.split("\n"))lines.push('          '+line);
  }

  run("Bind every frozen source and complete runtime asset",[
    "python3.12 -I -S -B - <<'PY'","import hashlib,json,os,stat","from pathlib import Path",
    'root=Path(os.environ["GITHUB_WORKSPACE"])/"current35"',"pins = "+JSON.stringify(pins,null,2),
    "for name,pin in pins.items():","    path=root/name",
    "    assert path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),name",
    "    before=path.stat(); raw=path.read_bytes(); after=path.stat()",
    '    keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")',
    "    assert all(getattr(before,key)==getattr(after,key) for key in keys) and before.st_nlink==1,name",
    '    assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==pin,name',
    'print(json.dumps({"status":"PASS_COMPLETE_FIXED_EXECUTION_INPUTS","files":len(pins)}),flush=True)',"PY"].join("\n"),false);
  const repo='"$GITHUB_WORKSPACE/current35"',entry=repo+'"/'+ns+'/run.py"';
  const args=' --repository '+repo+' --baseline "$GITHUB_WORKSPACE/baseline" --upstream "$GITHUB_WORKSPACE/hepta"'+
    ' --canonical-parent "$GITHUB_WORKSPACE/canonical-parent" --reference-environment "$RUNNER_TEMP/main3908-original35-private-environment"'+
    ' --output "$RUNNER_TEMP/main3908-original35-execution" --execution-source-report "$RUNNER_TEMP/main3908-original35-execution-source/report.json"'+
    ' --contract-sha256 '+contract.sha256;
  run("Compile the complete new entry and actual F64 proof boundary controls",
    'python3.12 -I -S -B '+repo+'"/'+ns+'/check_source.py" --repository '+repo+
    ' --contract-sha256 '+contract.sha256+' --output "$RUNNER_TEMP/main3908-original35-execution-source"',false);
  for(const phase of ["receipts","active-source","reference","cold","inputs","generator-source","generator-prepare","f64","original35"])
    run("Complete original35 phase: "+phase,'python3.12 -I -S -B '+entry+' --phase '+phase+args,false);
  run("Preserve the complete execution terminal including failures",'python3.12 -I -S -B '+entry+' --phase finalize'+args,true);
  run("Archive and fully read back every original output including failures",
    'python3.12 -I -S -B '+repo+'"/'+ns+'/archive.py" --repository '+repo+
    ' --output "$RUNNER_TEMP/main3908-original35-execution" --destination "$RUNNER_TEMP/main3908-original35-artifact"'+
    ' --contract-sha256 '+contract.sha256,true);
  lines.push('      - name: "Preserve the complete original35 archive and source outcome"','        if: always()',
    '        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"','        with:',
    '          name: "hia-main3908-original35-$'+'{{ github.run_id }}-$'+'{{ github.run_attempt }}"','          path: |',
    '            $'+'{{ runner.temp }}/main3908-original35-artifact/','            $'+'{{ runner.temp }}/main3908-original35-execution-source/',
    '          include-hidden-files: true','          if-no-files-found: "error"','          retention-days: 14','          compression-level: 6');
  const raw=lines.join("\n")+"\n";
  need((raw.match(/^    if: /gm)||[]).length===1&&raw.includes('    if: '+(spec.execution_enabled?'true':'false')),
       "one exact activation guard");
  return {schema:"heptatorch.main3908.original35.execution-workflow-generation.v1",
    path,complete_source:raw,identity:{blob_sha:gitBlob(raw),...U.identity(raw)},
    complete_source_pins:pins,source_pin_count:Object.keys(pins).length,
    exact_step_count:lines.filter(x=>x.startsWith("      - name:")).length,
    execution_enabled:spec.execution_enabled,workflow_dispatched:false,native_executed:false,Torch_executed:false};
}
