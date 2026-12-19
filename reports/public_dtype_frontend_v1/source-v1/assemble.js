function buildPublicDtypeFrontend(input, U) {
  const need=(ok,why)=>{if(!ok)throw Error("public dtype assembly: "+why);};
  const identity=raw=>U.identity(raw), same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  need(input.schema==="heptatorch.public-dtype-frontend.source-input.v1","fixed input schema");
  const files={...input.complete_new_sources}, old=input.complete_original_sources;
  need(Object.keys(files).length===13 && Object.keys(old).length===29,"complete source populations");
  for(const [path,row] of Object.entries(old)) {
    need(same(identity(row.raw),{bytes:row.origin.bytes,sha256:row.origin.sha256}),"whole original "+path);
  }
  const wfPath=".github/workflows/hia-public-dtype-frontend.yml";
  const oldPath=".github/workflows/hia-public-dtype-object.yml";
  const original=old[oldPath].raw;
  need(same(identity(original),{bytes:72238,sha256:"722725747f1fd8f04966458d6eb5347cd2c10fe02031027391871eb8dc8342af"}),"entire original workflow");
  const pins={};
  for(const name of ["properties_runtime_pins","object_runtime_pins","pins","shared_pins"]) {
    const m=original.match(new RegExp("^          "+name+" = (\\{[^\\n]+\\})$","m"));
    need(m,"full old pin dictionary "+name);
    for(const [path,digest] of Object.entries(JSON.parse(m[1]))) {
      need(!pins[path]||pins[path]===digest,"repeated original full pin");
      pins[path]=digest;
    }
  }
  need(Object.keys(pins).length===165,"whole inherited source-lock population");
  for(const [path,row] of Object.entries(old))need(path===oldPath||pins[path]===identity(row.raw).sha256,"original selected source belongs to original workflow");
  const contract={
    schema:"heptatorch.public-dtype-frontend.source.v1",
    original_source_commit:"670904d2fa16aa29a18d986ae4f2b7d1a0842bf4",
    original_upstream_commit:"f33d8da316de8fdf27b504371f1a5310997ff548",
    complete_original_workflow_steps:27,
    original_workflow:{path:oldPath,...identity(original)},
    original_workflow_complete_sha256_pins:pins,
    original_files:Object.fromEntries(Object.entries(old).map(([p,r])=>[p,identity(r.raw)])),
    production_files:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,identity(r)])),
    current_workflow_path:wfPath,
    original_reference_population:30186, original_argument_calls_per_cold:361866,
    original_properties_per_cold:329, original_object_controls_per_cold:1252,
    original_partial_construction_controls_per_cold:6, original_surviving_owner_modes_per_cold:4,
    additional_serialization_value_protocol_pairs_per_cold:342,
    additional_serialization_type_protocol_pairs_per_cold:6,
    new_owned_processes:6, seconds_per_owned_process:180, original_cleanup_seconds:3,
    runtime_profile_source_owned:true, published_profile_pending:true,
    old_global_gates_reclassified:false, candidate_or_expected_dtype_tables_added:false,
    original_HIA_and_C_adapter_modified:false,
    ordinary_package_import:"from heptatorch import values",
    public_entry:"heptatorch.values.load_dtype(runtime, *, receipts, profile='public_dtype_object_v1')",
    serialization_entry:"heptatorch.values.pickle_context(namespace)",
    original_namespace_and_reducers_preserved:true,
    public_loader_receipt_is_external_to_exact_original_lifetime_inventory:true,
    source_only_before_actual_workflow:true, native_execution_claimed_by_this_source_package:false,
    full_Python_Tensor_frontend_qualified:false, canonical_manifest_changed:false,
    acceptance_registry_changed:false
  };
  const contractPath="tools/public_dtype_frontend_v1/source-contract.json";
  files[contractPath]=JSON.stringify(contract,null,2)+"\n";
  const sourcePins=Object.fromEntries(Object.entries(files).map(([p,r])=>[p,identity(r)]));
  let current=original;
  const edits=[];
  function edit(label,before,after,count=1) {
    need(before!==after&&current.split(before).length-1===count,label+" exact occurrence count");
    const prior=current,positions=[];let at=0;
    for(let i=0;i<count;i++){at=prior.indexOf(before,at);positions.push(at);at+=before.length;}
    current=prior.split(before).join(after);
    edits.push({label,before,after,count,positions,original:identity(prior),current:identity(current)});
  }
  edit("new workflow name",
    "name: Native HIA dtype objects with complete public arguments and ownership readback\n",
    "name: Public HeptaTorch dtype entry with complete original native regression\n");
  edit("independent exact source trigger paths",
    "    paths:\n      - .github/workflows/hia-public-dtype-object.yml\n      - tools/current_runtime/public_dtype_object_v1/**\n      - tools/current_runtime/public_dtype_object_runtime_v1/**\n      - tools/public_dtype_object_v1/**\n      - tests/public_dtype_object_v1/**\n",
    "    paths:\n      - .github/workflows/hia-public-dtype-frontend.yml\n      - heptatorch/**\n      - tools/public_dtype_frontend_v1/**\n      - tests/public_dtype_frontend_v1/**\n");
  edit("independent concurrency",
    "  group: hia-public-dtype-object-${{ github.ref }}\n",
    "  group: hia-public-dtype-frontend-${{ github.ref }}\n");
  edit("fixed whole original source checkout",
    "        with:\n          persist-credentials: false\n          fetch-depth: 1\n          filter: blob:none\n          sparse-checkout-cone-mode: false\n",
    "        with:\n          ref: 670904d2fa16aa29a18d986ae4f2b7d1a0842bf4\n          persist-credentials: false\n          fetch-depth: 1\n          filter: blob:none\n          sparse-checkout-cone-mode: false\n");
  const sourceSteps=[
"      - name: Check out the complete current normal package and receiving sources",
"        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
"        with:",
"          ref: ${{ github.sha }}",
"          path: .frontend",
"          persist-credentials: false",
"          fetch-depth: 1",
"          filter: blob:none",
"          sparse-checkout-cone-mode: false",
"          sparse-checkout: |",
"            /heptatorch/",
"            /tools/public_dtype_frontend_v1/",
"            /tests/public_dtype_frontend_v1/",
"            /.github/workflows/hia-public-dtype-frontend.yml",
"",
"      - name: Bind every current source and the exact original observation adapter",
"        run: |",
"          set -euo pipefail",
"          python3.12 -I -S -B - <<'PY'",
"          import ast, hashlib, json",
"          from pathlib import Path",
"          root = Path('.frontend').resolve()",
"          pins = "+JSON.stringify(sourcePins),
"          for name, expected in pins.items():",
"              path = root / name",
"              raw = path.read_bytes()",
"              assert dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected, name",
"              if name.endswith('.py'):",
"                  ast.parse(raw, filename=str(path))",
"                  compile(raw, str(path), 'exec', dont_inherit=True, optimize=0)",
"          print(json.dumps(dict(status='PASS_COMPLETE_CURRENT_PUBLIC_DTYPE_SOURCE_PINS', files=len(pins), native_executed=False), sort_keys=True))",
"          PY",
"          python3.12 -I -S -B .frontend/tests/public_dtype_frontend_v1/check.py \\",
"            --legacy-root \"$GITHUB_WORKSPACE\" \\",
"            --output \"$RUNNER_TEMP/hia-public-dtype-frontend/source.json\"",
"",
""].join("\n");
  const originalReference="      - name: Authenticate the entire original30186 ZIP and re-evaluate its complete frozen pure qualifier\n";
  edit("insert current source-only admission after original complete source gates",originalReference,sourceSteps+originalReference);
  const applicationSteps=[
"      - name: Install the source owned public dtype profile from both complete qualified cold records",
"        run: |",
"          set -euo pipefail",
"          python3.12 -I -S -B .frontend/tools/public_dtype_frontend_v1/profile.py \\",
"            --legacy-root \"$GITHUB_WORKSPACE\" \\",
"            --application \"$RUNNER_TEMP/hia-public-dtype-object/application\" \\",
"            --qualification \"$RUNNER_TEMP/hia-public-dtype-object/qualification.json\" \\",
"            --output \"$RUNNER_TEMP/hia-public-dtype-frontend/installation\"",
"",
"      - name: Run every original public dtype case and lifetime through the normal package",
"        run: |",
"          set -euo pipefail",
"          python3.12 -I -S -B .frontend/tests/public_dtype_frontend_v1/run.py \\",
"            --legacy-root \"$GITHUB_WORKSPACE\" \\",
"            --upstream \"$GITHUB_WORKSPACE/upstream\" \\",
"            --installation \"$RUNNER_TEMP/hia-public-dtype-frontend/installation/installation.json\" \\",
"            --output \"$RUNNER_TEMP/hia-public-dtype-frontend/application\"",
"",
"      - name: Independently read every public entry result full original journal and scoped pickle",
"        run: |",
"          set -euo pipefail",
"          python3.12 -I -S -B .frontend/tests/public_dtype_frontend_v1/readback.py \\",
"            --legacy-root \"$GITHUB_WORKSPACE\" \\",
"            --upstream \"$GITHUB_WORKSPACE/upstream\" \\",
"            --installation \"$RUNNER_TEMP/hia-public-dtype-frontend/installation/installation.json\" \\",
"            --application \"$RUNNER_TEMP/hia-public-dtype-frontend/application\" \\",
"            --output \"$RUNNER_TEMP/hia-public-dtype-frontend/qualification.json\"",
"",
""].join("\n");
  const archive="      - name: Archive every source, original ZIP and actual cold stream with mode-preserving complete readback\n";
  edit("insert new public execution only after full original native and independent pure qualification",archive,applicationSteps+archive);
  const extraArchive=[
"          public_output = runner / \"hia-public-dtype-frontend\"",
"          public_output.mkdir(parents=True, exist_ok=True)",
"          includes += [\"runner-temp/hia-public-dtype-frontend\"]",
"          public_source_paths = [\".frontend/heptatorch\", \".frontend/tools/public_dtype_frontend_v1\",",
"              \".frontend/tests/public_dtype_frontend_v1\", \".frontend/.github/workflows/hia-public-dtype-frontend.yml\",",
"              \"heptatorch\"]",
"          public_present = [name for name in public_source_paths if (workspace / name).exists()]",
"          public_missing = [name for name in public_source_paths if not (workspace / name).exists()]",
"          includes += [\"workspace/\" + name for name in public_present]",
"          (public_output / \"archive-source-custody.json\").write_text(json.dumps(dict(",
"              schema=\"heptatorch.public.dtype-archive-source-custody.v1\",",
"              present_complete_paths=public_present, absent_paths_preserved=public_missing,",
"              qualification=\"transport-only\", failed_computation_reclassified=False),",
"              sort_keys=True, separators=(\",\", \":\"), allow_nan=False) + \"\\n\")",
""].join("\n");
  edit("extend whole original archive with full current source installed profile and failure evidence",
    "          upstream = workspace / \"upstream\"\n",extraArchive+"          upstream = workspace / \"upstream\"\n");
  edit("independent finalized artifact names",
    "          name: hia-public-dtype-object-${{ github.run_id }}-${{ github.run_attempt }}",
    "          name: hia-public-dtype-frontend-${{ github.run_id }}-${{ github.run_attempt }}",2);
  let back=current;
  for(const row of [...edits].reverse()){
    need(back.split(row.after).length-1===row.count,"whole inverse occurrence: "+row.label);
    back=back.split(row.after).join(row.before);
    need(same(identity(back),row.original),"whole inverse identity: "+row.label);
  }
  need(back===original,"entire original workflow recovered");
  const stepNames=[...current.matchAll(/^      - name: (.*)$/gm)].map(m=>m[1]);
  const oldNames=[...original.matchAll(/^      - name: (.*)$/gm)].map(m=>m[1]);
  need(stepNames.length===32&&oldNames.length===27,"all old27 and new5 steps");
  need(stepNames.filter(x=>oldNames.includes(x)).join("\n")===oldNames.join("\n"),"all original step order retained");
  need(current.includes("timeout-minutes: 360")&&!/^[ ]{6}[^ \n]+:.*runner\.temp/m.test(current),"original job limit and valid context placement");
  files[wfPath]=current;
  const report={
    schema:"heptatorch.public-dtype-frontend.complete-source-assembly.v1",
    status:"PASS_COMPLETE_SOURCE_ASSEMBLY_ONLY",
    complete_production_count:Object.keys(files).length,
    complete_production:Object.entries(files).map(([path,raw])=>({path,...identity(raw)})),
    complete_original_sources:Object.entries(old).map(([path,row])=>({path,...identity(row.raw),origin:row.origin})),
    complete_original_workflow_pins:pins,
    complete_workflow_derivation:{original:identity(original),current:identity(current),edits,
      whole_forward:true,whole_inverse:true,old_step_names:oldNames,current_step_names:stepNames,
      original_steps:27,new_steps:5,current_steps:32,original_step_order_preserved:true},
    complete_reader_argv_derivations:JSON.parse(files["tests/public_dtype_frontend_v1/reader-edits.json"]),
    public_profile_pending:true,
    actual_new_Python_executed:false,actual_new_native_executed:false,actual_new_Torch_executed:false,
    native_binary_identities:null,full_frontend_qualified:false,
    old_success_transferred:false,canonical_manifest_changed:false,acceptance_registry_changed:false
  };
  return {complete_files:files,complete_contract:contract,complete_report:report};
}