function createFixedTorchOracleWorkflow(U) {
const T={"header":"name: Fixed Torch retained deep Saved reference oracle\non:\n  push:\n    branches:\n      - hia/continuation-20261215\n    paths:\n      - .github/workflows/hia-f64-binary-deep-saved-reference.yml\n      - tests/f64_binary_dag_retained_saved_reference_v1/**\n      - tools/f64_binary_dag_retained_saved_reference_v1/**\n  workflow_dispatch: {}\n\npermissions:\n  contents: read\n\nconcurrency:\n  group: hia-fixed-torch-deep-saved-reference-@GH@ github.ref }}\n  cancel-in-progress: false\n\njobs:\n  reference:\n    if: github.repository == 'TrillionniumFoundation/HeptaTorch' && github.ref == 'refs/heads/hia/continuation-20261215'\n    runs-on: ubuntu-24.04\n    timeout-minutes: 90\n    env:\n      PYTHONDONTWRITEBYTECODE: \"1\"\n      ATEN_CPU_CAPABILITY: avx2\n      OMP_NUM_THREADS: \"1\"\n      MKL_NUM_THREADS: \"1\"\n      OPENBLAS_NUM_THREADS: \"1\"\n    steps:\n      - name: Check out only the actual new oracle sources\n        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803\n        with:\n          ref: @GH@ github.sha }}\n          persist-credentials: false\n          sparse-checkout-cone-mode: false\n          sparse-checkout: |\n@CURRENT_SPARSE@\n      - name: Check out the complete fixed reference preparation and custody sources\n        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803\n        with:\n          ref: 0597247e0f8b606d5de68a4c2769cb1db875c846\n          path: .fixed-torch-basis\n          persist-credentials: false\n          sparse-checkout-cone-mode: false\n          sparse-checkout: |\n@BASIS_SPARSE@\n      - name: Bind every complete source and exercise the real pure loaders\n        shell: bash\n        run: |\n          set -euo pipefail\n          test \"$(git rev-parse HEAD)\" = \"$GITHUB_SHA\"\n          test \"$(git -C .fixed-torch-basis rev-parse HEAD)\" = \"0597247e0f8b606d5de68a4c2769cb1db875c846\"\n          scope=\"$RUNNER_TEMP/hia-binary-deep-saved-reference-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT\"\n          test ! -e \"$scope\"\n          mkdir -p \"$scope\" .fixed-torch-basis/build\n          echo \"ORACLE_SCOPE=$scope\" >> \"$GITHUB_ENV\"\n          sha256sum --check <<'PINS'\n@BASIS_PINS@\n@CURRENT_PINS@\n          PINS\n          python3.12 -I -S -B tests/f64_binary_dag_retained_saved_reference_v1/check_source.py \\\n            --contract-sha256 @CONTRACT_SHA@ --output \"$scope/SOURCE\"\n","actual":"      - name: Execute the four real fixed Torch observations under original custody\n        id: oracle\n        shell: bash\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B tests/f64_binary_dag_retained_saved_reference_v1/run.py \\\n            --contract-sha256 @CONTRACT_SHA@ \\\n            --reference-python \"$ORACLE_SCOPE/preparation/private-reference/bin/python3.12\" \\\n            --copied-manifest \"$ORACLE_SCOPE/preparation/evidence/private-copy-manifest.json\" \\\n            --output \"$ORACLE_SCOPE/actual\" 2>&1 | tee \"$ORACLE_SCOPE/oracle-driver.console\"\n","tail":"      - name: Preserve every complete oracle record including failed execution\n        id: archive\n        if: always()\n        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02\n        with:\n          name: fixed-torch-deep-saved-reference-@GH@ github.run_id }}-@GH@ github.run_attempt }}\n          path: |\n            @GH@ runner.temp }}/hia-binary-deep-saved-reference-archive-@GH@ github.run_id }}-@GH@ github.run_attempt }}/\n            @GH@ runner.temp }}/hia-binary-deep-saved-reference-@GH@ github.run_id }}-@GH@ github.run_attempt }}/SOURCE/\n            @GH@ runner.temp }}/hia-binary-deep-saved-reference-@GH@ github.run_id }}-@GH@ github.run_attempt }}/actual/report.json\n            @GH@ runner.temp }}/hia-binary-deep-saved-reference-@GH@ github.run_id }}-@GH@ github.run_attempt }}/oracle-driver.console\n            @GH@ runner.temp }}/hia-binary-deep-saved-reference-@GH@ github.run_id }}-@GH@ github.run_attempt }}/archive-source-custody.json\n          if-no-files-found: error\n          retention-days: 7\n          compression-level: 0\n          include-hidden-files: true\n      - name: Require the complete evidence artifact without changing the oracle outcome\n        if: always()\n        shell: bash\n        run: |\n          set -euo pipefail\n          test -n \"@GH@ steps.archive.outputs.artifact-id }}\"\n          test -n \"@GH@ steps.archive.outputs.artifact-digest }}\"\n","archive_prefix":"      - name: Archive the complete private inputs and outputs with original PAX custody\n        if: always()\n        shell: bash\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B - <<'PY'\n          import hashlib, importlib.util, json, os, stat, tarfile, traceback\n          from decimal import Decimal\n          from pathlib import Path, PurePosixPath\n          workspace = Path(os.environ[\"GITHUB_WORKSPACE\"]).resolve()\n          runner = Path(os.environ[\"RUNNER_TEMP\"]).resolve()\n          root = runner/(\"hia-binary-deep-saved-reference-\"+os.environ[\"GITHUB_RUN_ID\"]+\"-\"+os.environ[\"GITHUB_RUN_ATTEMPT\"])\n          root.mkdir(parents=True, exist_ok=True)\n          helper_path = workspace/\".fixed-torch-basis/tools/archive_evidence.py\"\n          helper_raw = helper_path.read_bytes()\n          assert hashlib.sha256(helper_raw).hexdigest() == \"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796\"\n          spec = importlib.util.spec_from_file_location(\"original_complete_evidence_archive\",helper_path)\n          helper = importlib.util.module_from_spec(spec)\n          exec(compile(helper_raw,str(helper_path),\"exec\",dont_inherit=True,optimize=0),helper.__dict__)\n          roots = {\"runner-temp\":runner,\"workspace\":workspace}\n          config_path = workspace/\"tools/f64_binary_dag_retained_saved_reference_v1/contract.json\"\n          config_raw = config_path.read_bytes()\n          assert len(config_raw) == @CONTRACT_BYTES@ and hashlib.sha256(config_raw).hexdigest() == \"@CONTRACT_SHA@\"\n          config = json.loads(config_raw)\n          assert config[\"schema\"] == \"heptatorch.f64-binary-deep-saved.fixed-reference-contract.v1\"\n          assert len(config[\"basis_files\"]) == 19 and len(config[\"production_files\"]) == 5\n          requested = [\n              \"runner-temp/\"+root.relative_to(runner).as_posix(),\n              \"workspace/.fixed-torch-basis/build\",\n              \"workspace/tools/f64_binary_dag_retained_saved_reference_v1/contract.json\",\n              \"workspace/.github/workflows/hia-f64-binary-deep-saved-reference.yml\"]\n          for field,prefix in ((\"basis_files\",\"workspace/.fixed-torch-basis/\"),(\"production_files\",\"workspace/\")):\n              for pin in config[field]:\n                  relative = PurePosixPath(pin[\"path\"])\n                  assert not relative.is_absolute() and str(relative) == pin[\"path\"]\n                  assert all(part not in (\"\",\".\",\"..\") for part in relative.parts)\n                  requested.append(prefix+pin[\"path\"])\n"};

function need(value,message){if(!value)throw Error(message);}
function pair(pin){return {bytes:pin.bytes,sha256:pin.sha256};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function run(input,read){
 const reads=[];
 function whole(pin){
   const raw=read(pin);need(typeof raw==="string","whole immutable UTF8");
   const got=U.identity(raw);need(got.blob_sha===pin.blob_sha&&same(pair(got),pair(pin)),"all three source identities");
   reads.push(pin);return raw;
 }
 const original=whole(input.fixed_workflow),contractRaw=whole(input.contract),D=JSON.parse(contractRaw);
 need(input.fixed_workflow.blob_sha==="c2c0b3b53135b25c61821dca3feb58dde95dca11"
   &&D.fixed_reference_publication==="0597247e0f8b606d5de68a4c2769cb1db875c846"
   &&D.population.graphs===2&&D.population.total_observations===4&&D.native_execution_enabled===false
   &&D.basis_files.length===19&&D.production_files.length===5,"fixed original workflow and independent reference scope");
 function step(label){const marker="      - name: "+label,a=original.indexOf(marker);need(a>=0&&original.indexOf(marker,a+1)<0,"one original step");const b=original.indexOf("\n      - name:",a+1);return original.slice(a,b<0?original.length:b);}
 const oldPrep=step("Prepare and verify the original complete private reference environment");
 const oldRoles=step("Prepare exact original wheel entities and same-execution installation report roles");
 const oldArchive=step("Archive the complete native and public outputs with unchanged PAX custody");
 const edits=[];
 function change(raw,before,after,label){
   const count=raw.split(before).length-1;need(count>0,"complete required edit "+label);
   need(!raw.includes(after),"new exact after literal absent "+label);
   const out=raw.split(before).join(after);
   need(out.split(after).length-1===count&&out.split(after).join(before)===raw,"whole unique inverse "+label);
   edits.push({label,before,after,count});return out;
 }
 let prep=change(oldPrep,"working-directory: .native-active","working-directory: .fixed-torch-basis","preparation-root");
 prep=change(prep,"$RUNNER_TEMP/hia-dtype-properties-runtime","$ORACLE_SCOPE/preparation","independent-environment-scope");
 let roles=change(oldRoles,"working-directory: .native-active","working-directory: .fixed-torch-basis","role-root");
 roles=change(roles,'pathlib.Path(os.environ["RUNNER_TEMP"])/"hia-dtype-properties-runtime/evidence/pytorch-install.json"','pathlib.Path(os.environ["ORACLE_SCOPE"])/"preparation/evidence/pytorch-install.json"',"same-execution-pip-report");
 roles=change(roles,'output = pathlib.Path(os.environ["MSE4005_AUX_SCOPE"])/"reference-original-role-copies.json"','output = pathlib.Path(os.environ["ORACLE_SCOPE"])/"reference-original-role-copies.json"',"role-copy-report");
 roles=change(roles,"$MSE4005_AUX_SCOPE","$ORACLE_SCOPE","role-output-scopes");
 roles=change(roles,"$RUNNER_TEMP/hia-dtype-properties-runtime","$ORACLE_SCOPE/preparation","same-private-environment");
 roles=change(roles,"$GITHUB_WORKSPACE/.native-active","$GITHUB_WORKSPACE/.fixed-torch-basis","actual-private-repository");
 let suffix=oldArchive.slice(oldArchive.indexOf("          assert len(requested) == len(set(requested))"));
 need(suffix.startsWith("          assert"),"complete original PAX continuation");
 suffix=change(suffix,"heptatorch.training4005.workflow-archive-source-custody.v1","heptatorch.deep-saved-reference.archive-custody.v1","archive-schema");
 suffix=change(suffix,"all377 fixed current public declarations and their direct bound physical sources","all19 fixed reference basis files and all5 new oracle sources; no native qualification","archive-source-scope");
 suffix=change(suffix,"source_ancestry_retained_by_existing_SOURCE_outputs=True","fixed_reference_sources_preserved=True","archive-scope-marker");
 suffix=change(suffix,"hia-training4005-scalar-public-archive-","hia-binary-deep-saved-reference-archive-","archive-target");
 const current=D.production_files.map(p=>p.path).concat([input.contract.path,
   ".github/workflows/hia-f64-binary-deep-saved-reference.yml"]).sort();
 const substitutions={
  "@CURRENT_SPARSE@":current.map(p=>"            "+p).join("\n"),
  "@BASIS_SPARSE@":D.basis_files.map(p=>"            "+p.path).join("\n"),
  "@BASIS_PINS@":D.basis_files.map(p=>"          "+p.sha256+"  .fixed-torch-basis/"+p.path).join("\n"),
  "@CURRENT_PINS@":D.production_files.concat([input.contract]).map(p=>"          "+p.sha256+"  "+p.path).join("\n"),
  "@CONTRACT_SHA@":input.contract.sha256,"@CONTRACT_BYTES@":String(input.contract.bytes),"@GH@":"$"+"{{"};
 function fill(raw){for(const [before,after]of Object.entries(substitutions))raw=raw.split(before).join(after);return raw;}
 const archive=fill(T.archive_prefix)+suffix;
 const workflow=[fill(T.header).trimEnd(),prep,roles,fill(T.actual).trimEnd(),archive,fill(T.tail).trimEnd(),""].join("\n");
 need(!workflow.includes("@CONTRACT_")&&!workflow.includes("@GH@")&&!workflow.includes(".native-active"),"all actual paths and identities resolved");
 const stepCount=(workflow.match(/^      - name:/gm)||[]).length;
 const runs=[...workflow.matchAll(/^        run: \|\n((?:          .*\n|\n)*)/gm)].map(m=>m[1]);
 need(stepCount===9&&runs.length===6&&runs.every(r=>r.length<=21000),"nine steps/six bounded exact run blocks");
 const file={path:".github/workflows/hia-f64-binary-deep-saved-reference.yml",...U.identity(workflow),raw:workflow};
 return {schema:"heptatorch.deep-saved-reference.workflow-generation.v1",
   file,complete_input_reads:reads,derivation:{original_preparation_steps:[oldPrep,oldRoles,oldArchive],
   derived_preparation_steps:[prep,roles,archive],literal_edits:edits,
   original_PAX_readback_suffix_preserved:true},source_files:{basis:D.basis_files,production:D.production_files},
   step_count:stepCount,run_scalar_count:runs.length,maximum_run_scalar_bytes:Math.max(...runs.map(r=>r.length)),
   actual_Python:false,actual_Torch:false,actual_native:false};
}
return {run};
}
