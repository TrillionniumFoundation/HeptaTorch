/* Separate MSE binary20 workflow integration; no numeric calculation or process execution. */
const MSE20_FIXED={
  "workflow_path": ".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml",
  "map_path": "tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json",
  "diagnostic_path": "tools/public_tensor_mse_binary_queue_v1/diagnostic.json",
  "code_ready": {
    "path": "continuation/mse_f64_binary_queue_v1/diagnostic-producer-v1/CODE_READY.json",
    "blob_sha": "817ce160d95b923ecdeab59d5f066da7ce20ca1a",
    "bytes": 8652,
    "sha256": "21a8e105ddd44ff8fe5a29e438ebe75921f2ea29c2e2d88e4eab5a0d62ae2b02"
  },
  "code_roster": {
    "path": "continuation/mse_f64_binary_queue_v1/diagnostic-producer-v1/complete-publication-body-roster.json",
    "blob_sha": "7400a924e1b353c0d5da4c52a657fa512db25499",
    "bytes": 4943,
    "sha256": "6dc450b70adc845ea1a8592cd0dc5d883cc8b4490798cda77fd38b6e97174668"
  },
  "integration": {
    "path": "continuation/mse_f64_binary_queue_v1/diagnostic-producer-v1/integration-map.json",
    "blob_sha": "3c78c7e77539b2da12cc5ecc4a3d26f65690c7a4",
    "bytes": 10662,
    "sha256": "881aa062cccfb1a5ad739be86f3fbdefd95d3f1808ebb9b8f935fca48bab462f"
  },
  "production": {
    "cases": {
      "path": "tests/public_tensor_mse_binary_queue_v1/cases.py",
      "blob_sha": "e07cbaec66d2eada4cf1df235323d9b85b16b942",
      "bytes": 29641,
      "sha256": "895654d4207986a576065cdbed564c4d74d505ffc3fab63626feb0a46ea77063"
    },
    "common": {
      "path": "tests/public_tensor_mse_binary_queue_v1/common.py",
      "blob_sha": "9108a03c805ee66d22180231f8a311d604c45133",
      "bytes": 13064,
      "sha256": "1473f073b294bd74ebcf326b9d779bd83b0a39893004d11a5fa11aea030f16c1"
    },
    "worker": {
      "path": "tests/public_tensor_mse_binary_queue_v1/worker.py",
      "blob_sha": "8e4c322930ace283f1a0c2d7e6e34049b0f3bc41",
      "bytes": 9696,
      "sha256": "09960d3f55e280adcaf89fa8b3452611e0713e9fea289661d28a3457ec0b7285"
    },
    "readback": {
      "path": "tests/public_tensor_mse_binary_queue_v1/readback.py",
      "blob_sha": "b384c5abea31cd340ab3ffbb63057fcbe6e389b4",
      "bytes": 18391,
      "sha256": "8160507d48ea473c77298b99ae60314c70f97c91103bc5879f5233de4b659b38"
    },
    "run": {
      "path": "tests/public_tensor_mse_binary_queue_v1/run.py",
      "blob_sha": "0befb23eff291784849abed2fdbdccb93b1e2fff",
      "bytes": 12128,
      "sha256": "62d300d6da1a3fa91dce4ae56977e7bd2781e27d82b21fa12fe2fea351ec54b9"
    },
    "check_source": {
      "path": "tests/public_tensor_mse_binary_queue_v1/check_source.py",
      "blob_sha": "f652850e120510edb9d94240cfb26c1c2f55645b",
      "bytes": 14927,
      "sha256": "3679d4f76fd7953837637e687e7b0558b5d94e8295a145240694299a611b159c"
    },
    "reference_profile": {
      "path": "tests/public_tensor_mse_binary_queue_v1/reference_profile.py",
      "blob_sha": "e4beb88dd95c5e699562f233635d64eec4a28e25",
      "bytes": 5725,
      "sha256": "e60bc50733af3476550ce840f4f427d3dcaebc3072736dc98b5a67780b182a9d"
    },
    "plan": {
      "path": "tests/public_tensor_mse_binary_queue_v1/cases.json",
      "blob_sha": "28d728cb286ffdc1d30c66b552bb4be334cdeaf5",
      "bytes": 54332,
      "sha256": "f45856876c185216aa362740a67891a457d0af6ee3d5721ea2efff17b8c2efd7"
    },
    "builder": {
      "path": "tools/public_tensor_mse_binary_queue_v1/build_diagnostic.js",
      "blob_sha": "adfabe280300aba12bf00b5b8f3ce2aeee9b56da",
      "bytes": 17513,
      "sha256": "f8f629c89400f5e793dd13c07d146f8666e56f249c1ec8dc99bfea60d401eae9"
    },
    "protocol": {
      "path": "tools/public_tensor_mse_binary_queue_v1/diagnostic-input-protocol.json",
      "blob_sha": "93c67e08ea0256eac2df6b41fe74082a4461bcd7",
      "bytes": 10924,
      "sha256": "127abc877ed065e06df9f593eb002d9459555b79c0b0b68e8f638aa71b206f17"
    }
  },
  "logger": {
    "path": "tools/public_tensor_training4005_view44_workflow_v1/emit_public_diagnostics.py",
    "blob_sha": "ad3072820c4a03556f4570b4f74ed0122dea4a54",
    "bytes": 9166,
    "sha256": "9c188d003e6f8bab9b553063f9225f5dc8333598b8eb1c4a9fda64a819a69f4c"
  },
  "expected_base_steps": 62,
  "output_steps": 64,
  "run_scalar_limit": 21000,
  "source_relative": "mse-binary20-SOURCE",
  "actual_relative": "mse-binary20-diagnostic",
  "actual_condition": "${{ always() && !cancelled() && steps.public_installation.outcome == 'success' }}"
};


function mse20Canonical(v){if(Array.isArray(v))return v.map(mse20Canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,mse20Canonical(v[k])]));return v;}

function mse20Same(a,b){return JSON.stringify(mse20Canonical(a))===JSON.stringify(mse20Canonical(b));}

function mse20Triple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}

function mse20Path(p){return typeof p==="string"&&/^[A-Za-z0-9_./-]+$/.test(p)&&!p.startsWith("/")&&!p.split("/").some(x=>x===""||x==="."||x==="..");}

function mse20Steps(raw){const a=[...raw.matchAll(/^      - name: (.+)$/gm)];return a.map((m,i)=>({name:m[1],start:m.index,end:i+1<a.length?a[i+1].index:raw.length,body:raw.slice(m.index,i+1<a.length?a[i+1].index:raw.length)}));}

function mse20RunSize(step,H){const a=step.body.split("\n"),at=a.indexOf("        run: |");if(at<0)return 0;const out=[];for(let i=at+1;i<a.length;i++){if(a[i]!==""&&!a[i].startsWith("          "))break;out.push(a[i].slice(10));}return H.identity(out.join("\n").replace(/\n*$/,"\n")).bytes;}



function mse20Base(rawWorkflow,rawMap,H,need){
  need(typeof rawWorkflow==="string"&&typeof rawMap==="string"&&!rawWorkflow.includes("\r"),"complete LF workflow and map");
  const M=JSON.parse(rawMap),steps=mse20Steps(rawWorkflow),header=rawWorkflow.slice(0,steps[0]?.start||0);
  need(JSON.stringify(M,null,2)+"\n"===rawMap,"complete map reversible serialization");
  need(steps.length===62&&new Set(steps.map(s=>s.name)).size===62,"exact sixty-two distinct base steps");
  need(M.schema==="heptatorch.training4005.view44-canonical-workspace-workflow-inputs.v1"&&M.status==="SOURCE_BOUND_EXECUTABLE_ROLES_NO_ACTUAL_QUALIFICATION","actual map schema/status");
  need(M.workflow.path===MSE20_FIXED.workflow_path&&M.workflow.after_steps===62&&M.workflow.cancel_in_progress===false,"production path and concurrency");
  need(M.actual_native===false&&M.actual_Torch===false&&M.old_gate_replacement===false,"no transferred qualification");
  need(M.repository_roles.active==="$GITHUB_WORKSPACE/.native-active"&&M.repository_roles.immutable_public==="$GITHUB_WORKSPACE/.frontend"&&M.repository_roles.canonical_workspace==="$GITHUB_WORKSPACE","actual repository roots");
  need(M.repository_roles.outputs==="$RUNNER_TEMP/hia-training4005-scalar-public/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"&&M.repository_roles.private_reference==="$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12","actual output/reference roles");
  need(header.includes("    timeout-minutes: 360\n")&&header.includes("  cancel-in-progress: false\n")&&header.includes("  actions: read\n"),"job limits and permissions");
  need(Array.isArray(M.source_files)&&M.source_files_count===M.source_files.length&&new Set(M.source_files.map(p=>p.path)).size===M.source_files.length,"whole unique base source table");
  for(const p of M.source_files)need(mse20Path(p.path)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256)&&(!("blob_sha"in p)||/^[0-9a-f]{40}$/.test(p.blob_sha)),"source row "+p.path);
  const anchors={17:"Bind the immutable public checkout and exact downstream declarations",
    18:"Check the independent Sub12 SOURCE declaration",
    19:"Check the independent Sub18 one-sided SOURCE declaration",
    44:"Install one qualified scalar-broadcast image package after the complete original dtype gate",
    51:"Observe five nonzero and empty view cases independently of population success",
    52:"Observe Sub12 independently after exact same-image installation",
    53:"Observe Sub18 one-sided gradients independently after exact same-image installation",
    54:"Emit bounded complete public diagnostics including Sub12",
    60:"Archive the complete native and public outputs with unchanged PAX custody"};
  for(const [n,name]of Object.entries(anchors))need(steps[Number(n)-1].name===name,"actual anchor "+n);
  need(!rawWorkflow.includes("id: mse_binary20_")&&!Object.hasOwn(M,"mse_binary20_workflow_extension"),"MSE20 not already inserted");
  need(M.sub18_workflow_extension?.inserted_steps===2&&M.sub18_workflow_extension?.complete_base_steps_preserved===60,"complete actual Sub18 predecessor extension");
  need(steps[43].body.includes("        id: public_installation\n")&&steps[51].body.includes("        if: "+MSE20_FIXED.actual_condition+"\n")&&steps[52].body.includes("        if: "+MSE20_FIXED.actual_condition+"\n"),"real installation id and both original independent conditions");
  need(steps[18].body.includes('cd "$GITHUB_WORKSPACE/.frontend"')&&steps[52].body.includes('cd "$GITHUB_WORKSPACE/.frontend"'),"immutable entry roots");
  const S=M.separate_F64_sub_diagnostic,L=M.separate_F64_sub_one_sided_diagnostic;
  need(S.population===12&&S.comparisons===24&&S.processes===4&&mse20Same(S.timeouts,{source:600,native:600,reference:600}),"original Sub12 unchanged");
  need(L.population===18&&L.comparisons===36&&L.processes===4&&mse20Same(L.timeouts,{source:600,native:600,reference:600}),"separate original Sub18 unchanged");
  need(M.exact_populations.original135.comparisons===270&&M.exact_populations.typed126.comparisons===252&&M.exact_populations.MSE_shared.comparisons===32&&M.reductions19_counts.comparisons===38&&M.scalar61_counts.comparisons===122,"all original population counts");
  need(mse20Same(M.public_diagnostics_logger.source,MSE20_FIXED.logger)&&M.public_diagnostics_logger.sub_relative==="f64-sub12-diagnostic/report.json"&&steps[53].body.includes("--sub-relative f64-sub12-diagnostic/report.json"),"unchanged real Sub12 logger receives no MSE20 report");
  const archive=steps[59].body,requested=archive.match(/          requested = \[\n([\s\S]*?)\]\n          config_path =/);
  need(!!requested,"complete archive parent list");const roots=requested[1].split("\n").filter(x=>x.trim()!=="");
  need(roots.length===10&&M.archive_requested_roots===10+M.source_files_count,"ten archive parents and complete source rows");
  need(roots[0].trim()==='"runner-temp/"+root.relative_to(runner).as_posix(),'&&archive.includes('root = Path(os.environ["MSE4005_PUBLIC_SCOPE"])')&&archive.includes('requested.append("workspace/.frontend/"+pin["path"])'),"new descendants covered by existing public parent");
  need(archive.includes('failed_computation_reclassified=False')&&archive.includes('qualification="transport-only"')&&archive.includes('manifest = helper.pack(target,roots,includes)')&&archive.includes('assert len(seen) == len(sequence)'),"original PAX and failure scope");
  const id=H.identity(rawMap),n=M.source_files_count,bindings=[
    [id.sha256+"  "+MSE20_FIXED.map_path,1],
    ['assert len(config_raw) == '+id.bytes+' and hashlib.sha256(config_raw).hexdigest() == "'+id.sha256+'"',2],
    ['assert config["source_files_count"] == len(config["source_files"]) == '+n,2],
    ['assert len({pin["path"] for pin in config["source_files"]}) == '+n,1],
    ['complete_source_input_scope="all'+n+' fixed current public declarations and their direct bound physical sources"',1]];
  for(const [text,count]of bindings)need(rawWorkflow.split(text).length-1===count,"exact base binding occurrences "+count+" "+text.slice(0,60));
  const runs=steps.map((s,i)=>({ordinal:i+1,name:s.name,bytes:mse20RunSize(s,H)})).filter(x=>x.bytes>0);
  need(runs.length>0&&runs.every(r=>r.bytes<=21000),"all base run scalars bounded");
  need(steps[2].body.includes("path: .native-active")&&steps[5].body.includes("path: .frontend")&&steps[2].body.includes("tools")&&steps[5].body.includes("/tests/")&&steps[5].body.includes("/tools/")&&steps[5].body.includes("/continuation/"),"complete sparse checkouts include every new physical source namespace");
  return {M,steps,header,runs,archive_root_rows:roots,map_identity:id};
}

function inspectMSE20Base62(rawWorkflow,rawMap,H){
  const checks=[];function need(ok,name){if(!ok)throw Error("MSE20 base62: "+name);checks.push(name);}
  const B=mse20Base(rawWorkflow,rawMap,H,need);
  return {schema:"heptatorch.mse-binary-queue.base62-interface-review.v1",status:"FINITE_SOURCE_INTERFACE_ONLY",
    workflow:H.identity(rawWorkflow),downstream:H.identity(rawMap),step_count:B.steps.length,
    source_files_count:B.M.source_files_count,archive_requested_roots:B.M.archive_requested_roots,
    complete_step_identities:B.steps.map((s,i)=>({ordinal:i+1,name:s.name,...H.identity(s.body)})),
    complete_header_identity:H.identity(B.header),run_scalars:B.runs,maximum_run_bytes:Math.max(...B.runs.map(x=>x.bytes)),
    checks,check_count:checks.length,actual_CPython:false,actual_Actions:false,actual_native:false,late_MSE20_declaration_generated:false};
}



function mse20Inputs(input,bodies,H,need,reads){
  function pinOK(p){return p&&mse20Path(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256);}
  function read(p){need(pinOK(p),"complete input pin "+p?.path);const raw=bodies[p.path];need(typeof raw==="string"&&mse20Same(H.identity(raw),mse20Triple(p)),"whole input "+p.path);reads.push(p);return raw;}
  function eq(a,b){return a&&b&&a.path===b.path&&mse20Same(mse20Triple(a),mse20Triple(b));}
  need(input.schema==="heptatorch.mse-binary-queue.workflow-extension-input.v1","exact input schema");
  need(mse20Same(Object.keys(input.roles).sort(),["base_downstream","base_workflow","binding","diagnostic","public","typed"]),"exact six late roles");
  const R=input.roles,F=MSE20_FIXED;
  need(R.base_workflow.path===F.workflow_path&&R.base_downstream.path===F.map_path&&R.diagnostic.path===F.diagnostic_path,"actual three production destinations");
  const rawWorkflow=read(R.base_workflow),rawMap=read(R.base_downstream),base=mse20Base(rawWorkflow,rawMap,H,need),M=base.M;
  const D=JSON.parse(read(R.diagnostic)),P=JSON.parse(read(R.public)),T=JSON.parse(read(R.typed)),B=JSON.parse(read(R.binding));
  const ready=JSON.parse(read(F.code_ready)),roster=JSON.parse(read(F.code_roster)),integration=JSON.parse(read(F.integration));
  need(eq(ready.publication_body_roster,F.code_roster)&&eq(ready.integration,F.integration),"actual final MSE20 CODE_READY and complete roster");
  need(ready.population.cases===20&&ready.population.planned_case_comparisons===40&&ready.processes.total===4&&ready.Python_sources===7&&roster.body_count===17,"frozen separate twenty-case source package");
  for(const p of Object.values(F.production)){read(p);need(roster.files.some(r=>eq(r,p))&&integration.production.some(r=>eq(r,p)),"final production member "+p.path);}
  need(D.schema==="heptatorch.mse-binary-queue.actual-diagnostic.v1"&&D.status==="BOUND_SOURCE_NOT_EXECUTED"&&D.pending_image===false,"real final D not a pending draft");
  need(D.population===20&&D.comparisons===40&&D.processes===4&&D.numeric_processes===3&&mse20Same(D.timeouts,{source:600,native:600,reference:600}),"20 cases40 comparisons4 supervised/3 numerical processes600 seconds");
  need(D.actual_native_qualification===null&&D.actual_Torch_qualification===null&&D.original126_replaced===false&&D.original_sub12_replaced===false&&D.original_sub18_replaced===false&&D.full_PyTorch_qualification===false,"no qualification or old population replacement");
  need(mse20Same(D.process_order,["SOURCE","mse-binary20-reference","mse-binary20-a","mse-binary20-b"])&&D.output_status==="PASS_FINITE_MSE_BINARY20_TWO_COLD_FIXED_REFERENCE","actual process order and terminal status");
  need(D.boundaries.dtype===4&&D.boundaries.rank_min===0&&D.boundaries.rank_max===4&&D.boundaries.max_numel===256&&D.boundaries.exactly_equal_shapes===true&&D.boundaries.no_broadcasting===true&&D.boundaries.no_arbitrary_nested_DAG===true&&D.boundaries.leaf_or_original_permutation_view_binary_parents===true&&D.boundaries.root_retention_not_added===true,"unchanged finite leaf/view binary-to-MSE selector");
  need(mse20Same(D.boundaries.binary_operations,["add","sub","mul"])&&mse20Same(D.boundaries.MSE_reductions,["mean","sum","none"])&&mse20Same(D.boundaries.per_backend,{binary_nodes:20,MSE_nodes:20,backward_calls:21,explicit_seeds:10,permutation_views:2,no_grad_copies:2}),"all actual per-cold operation counts");
  need(D.boundaries.Saved_refusals===2&&D.boundaries.Saved_expectation_checked_after_all_complete_observations===true&&D.boundaries.constant_gradient_must_be_null===true&&D.boundaries.shared_parent_is_same_actual_node===true,"complete actual gradients and Saved/refusal obligations are retained");
  need(mse20Same(D.function_components,integration.function_components)&&eq(D.population_plan,F.production.plan)&&D.required_functions.length===7&&D.unchanged_saved_check.name==="f64binaryad_saved_check","both fixed components and all current exact HIA obligations");
  need(eq(D.public_installation_contract,R.public)&&eq(D.typed_gate_contract,R.typed)&&eq(D.image_binding,R.binding),"real new diagnostic contract roles");
  need(eq(M.public_installation_contract,R.public)&&eq(M.typed_contract,R.typed)&&eq(M.image_binding,R.binding),"new diagnostic on the exact same image as fresh base62");
  need(/^[0-9a-f]{40}$/.test(D.source_publication_commit)&&D.source_publication_commit===M.source_publication_commit&&B.source_publication_commit===D.source_publication_commit,"one supplied actual source publication");
  need(eq(P.source_contract,D.source_contract)&&eq(P.native_contract,D.native_contract)&&eq(P.native_template,D.native_template)&&eq(B.public_contract,R.public)&&eq(B.source_contract,D.source_contract)&&eq(B.native_contract,D.native_contract),"public source native template binding chain");
  need(eq(T.required_current_image.source_contract,D.source_contract)&&eq(T.required_current_image.native_contract,D.native_contract)&&mse20Same(T.required_current_image.source,D.candidate_source)&&mse20Same(P.candidate_source,D.candidate_source),"typed/public exact candidate source");
  need(P.native_execution_enabled===false&&P.actual_native_qualification===null&&P.actual_Torch_qualification===null&&P.old_image_qualification_transferred===false&&T.actual_native_qualification===null&&T.actual_Torch_qualification===null&&T.current_image_binding===null&&B.old_image_qualification_transferred===false,"metadata grants no inherited qualification");
  need(T.combined_population.cases===126&&T.combined_population.total_comparisons===252&&T.combined_population.fresh_supervised_processes===10&&mse20Same(T.timeouts,D.timeouts)&&mse20Same(B.required_HIA_bodies,T.required_HIA_bodies),"all original typed126 obligations");
  need(D.native_template.path!==D.native_contract.path&&mse20Same(mse20Triple(D.native_template),mse20Triple(D.native_contract)),"immutable package template separately binds active native bytes");
  need(Object.keys(D.production_files).length===7,"seven diagnostic Python files");
  for(const role of ["cases","common","worker","readback","run","check_source","reference_profile"])need(eq(D.production_files[F.production[role].path],F.production[role]),"exact Python member "+role);
  for(const [role,name]of Object.entries({observer:"cases",common:"common",worker:"worker",readback:"readback",run:"run",check_source:"check_source",reference_profile:"reference_profile"}))need(eq(D.module_roles[role],F.production[name]),"actual module role "+role);
  need(D.output_contract.report==="report.json"&&D.output_contract.custody==="custody.json"&&D.output_contract.complete_observations_before_equality==="comparisons/complete40-before-equality.json","complete report and all40 pre-comparison observations");
  return {R,F,base,rawWorkflow,rawMap,D,P,T,B,ready};
}


function mse20OutputGuard(relative){
  if(![MSE20_FIXED.source_relative,MSE20_FIXED.actual_relative].includes(relative))throw Error("unrecognized MSE binary20 output root");
  return [
    "          python3.12 -I -S -B - <<'PY'",
    "          import os",
    "          from pathlib import Path",
    '          runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)',
    '          root = Path(os.environ["MSE4005_PUBLIC_SCOPE"])',
    '          expected = runner/"hia-training4005-scalar-public"/(os.environ["GITHUB_RUN_ID"]+"-"+os.environ["GITHUB_RUN_ATTEMPT"])',
    "          assert root.is_absolute() and root.resolve(strict=True) == root == expected",
    "          assert root.is_relative_to(runner) and root != runner",
    '          for relative in ("'+relative+'","'+relative+'.console"):',
    "              destination = root/relative",
    "              assert destination.parent == root and destination.resolve() == destination",
    "              assert not os.path.lexists(destination)",
    "          PY"
  ].join("\n")+"\n";
}

function mse20AdditionalSteps(Dpin){
  const F=MSE20_FIXED.production;
  const source=[
    "      - name: Check the independent MSE binary20 queue SOURCE declaration",
    "        id: mse_binary20_source","        shell: bash","        run: |",
    "          set -euo pipefail",'          cd "$GITHUB_WORKSPACE/.frontend"',
    "          sha256sum --check <<'PINS'",
    "          "+Dpin.sha256+"  "+Dpin.path,"          "+F.check_source.sha256+"  "+F.check_source.path,"          PINS",
    mse20OutputGuard(MSE20_FIXED.source_relative).trimEnd(),
    "          python3.12 -I -S -B "+F.check_source.path+" \\",
    "            --diagnostic-sha256 "+Dpin.sha256+" \\",
    '            --output "$MSE4005_PUBLIC_SCOPE/mse-binary20-SOURCE" \\',
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/mse-binary20-SOURCE.console"',"",""].join("\n");
  const actual=[
    "      - name: Observe MSE binary20 binary gradients independently after exact same-image installation",
    "        id: mse_binary20_actual","        if: "+MSE20_FIXED.actual_condition,"        shell: bash","        run: |",
    "          set -euo pipefail",'          cd "$GITHUB_WORKSPACE/.frontend"',
    "          sha256sum --check <<'PINS'",
    "          "+Dpin.sha256+"  "+Dpin.path,"          "+F.run.sha256+"  "+F.run.path,"          "+F.worker.sha256+"  "+F.worker.path,"          PINS",
    mse20OutputGuard(MSE20_FIXED.actual_relative).trimEnd(),
    "          python3.12 -I -S -B "+F.run.path+" \\",
    "            --diagnostic-sha256 "+Dpin.sha256+" \\",
    '            --installation "$MSE4005_PUBLIC_SCOPE/installation/installation.json" \\',
    '            --build "$MSE4005_SCOPE/native" \\',
    '            --dtype-runtime "$MSE4005_DTYPE_RUNTIME" \\',
    '            --repository "$GITHUB_WORKSPACE/.native-active" \\',
    '            --reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \\',
    '            --output "$MSE4005_PUBLIC_SCOPE/mse-binary20-diagnostic" \\',
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/mse-binary20-diagnostic.console"',"",""].join("\n");
  return {source,actual};
}


function mse20Union(M,D,T,R,need){
  const rows=M.source_files.map(p=>JSON.parse(JSON.stringify(p))),initial=new Map(rows.map(p=>[p.path,JSON.parse(JSON.stringify(p))])),index=new Map(rows.map((p,i)=>[p.path,i])),added=[],updated=[];
  function add(p,key){
    const row=JSON.parse(JSON.stringify(p));if(!("path"in row))row.path=key;
    need(row.path===key&&mse20Path(row.path)&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&/^[0-9a-f]{64}$/.test(row.sha256)&&(!("blob_sha"in row)||/^[0-9a-f]{40}$/.test(row.blob_sha)),"complete SOURCE row "+key);
    need(row.path!==D.native_contract.path,"exclude active canonical native SOURCE path");
    if(index.has(key)){
      const old=rows[index.get(key)];
      for(const [field,value]of Object.entries(row))need(!(field in old)||mse20Same(old[field],value),"no identity/metadata conflict "+key+" "+field);
      rows[index.get(key)]={...old,...row};
    }else{index.set(key,rows.length);rows.push(row);added.push(key);}
  }
  for(const table of [D.production_files,D.basis_files,T.production_files,T.basis_files]){
    need(table&&typeof table==="object"&&!Array.isArray(table),"complete immutable declaration table");
    for(const [path,p]of Object.entries(table))add(p,path);
  }
  add(R.diagnostic,R.diagnostic.path);
  for(const p of Object.values(MSE20_FIXED.production))add(p,p.path);
  for(const p of rows)if(initial.has(p.path)&&!mse20Same(initial.get(p.path),p))updated.push({path:p.path,before:initial.get(p.path),after:p});
  const newRows=rows.slice(M.source_files.length).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  const union=[...rows.slice(0,M.source_files.length),...newRows];
  need(new Set(union.map(p=>p.path)).size===union.length&&!union.some(p=>p.path===D.native_contract.path),"unique entire union excludes mutable native descriptor");
  return {union,initial,added,updated,newRows};
}


function buildMSE20WorkflowExtension(input,bodies,H){
  const checks=[],reads=[];
  function need(ok,name){if(!ok)throw Error("MSE20 workflow extension: "+name);checks.push(name);}
  const X=mse20Inputs(input,bodies,H,need,reads),{R,F,base,rawWorkflow,rawMap,D,T}=X,M=base.M;
  const {union,initial,added,updated,newRows}=mse20Union(M,D,T,R,need);
  need(!Object.hasOwn(M,"separate_MSE_binary_queue_diagnostic"),"independent MSE20 metadata absent before extension");
  const out=JSON.parse(JSON.stringify(M)),mapEdits=[];
  function set(key,value){mapEdits.push({key,present:Object.hasOwn(out,key),before:out[key],after:value});out[key]=value;}
  out.source_files=union;
  set("source_files_count",union.length);set("archive_requested_roots",10+union.length);
  set("workflow",{...M.workflow,before_steps:62,after_steps:64});
  set("independent_after_installation",[...M.independent_after_installation,F.actual_relative]);
  set("separate_MSE_binary_queue_diagnostic",{
    CODE_READY:F.code_ready,complete_code_roster:F.code_roster,interface:F.integration,diagnostic:R.diagnostic,
    source_checker:F.production.check_source,runner:F.production.run,worker:F.production.worker,
    population:20,comparisons:40,processes:4,numeric_processes:3,timeouts:D.timeouts,per_backend:D.boundaries.per_backend,
    source_output:"$MSE4005_PUBLIC_SCOPE/"+F.source_relative,actual_output:"$MSE4005_PUBLIC_SCOPE/"+F.actual_relative,
    source_after_base_step:19,actual_after_base_step:53,prerequisite:F.actual_condition,
    original_population_success_required:false,complete_same_image_admission_required:true,
    complete_failure_owner_streams_and_40_comparisons_preserved:true,actual_qualification:null});
  set("mse_binary20_workflow_extension",{
    schema:"heptatorch.mse-binary-queue.workflow-extension.v1",base_workflow:R.base_workflow,base_downstream:R.base_downstream,
    inserted_steps:2,complete_base_steps_preserved:62,maximum_run_scalar_bytes:21000,
    canonical_active_native_SOURCE_read_added:false,complete_original_logger_unchanged:true,
    output_parent:"$MSE4005_PUBLIC_SCOPE",additional_archive_parent_roots:0,
    source_relative:F.source_relative,actual_relative:F.actual_relative,
    complete_output_tree_covered_by_existing_PAX:true,archive_success_never_changes_runner_failure:true});
  const mapRaw=JSON.stringify(out,null,2)+"\n",mapPin={path:F.map_path,...H.identity(mapRaw)},edits=[];
  let workflow=rawWorkflow;
  function edit(before,after,count,label){need(workflow.split(before).length-1===count,"exact workflow edit "+label);workflow=workflow.split(before).join(after);edits.push({label,before,after,count});}
  const old=H.identity(rawMap),n=M.source_files_count;
  edit(old.sha256+"  "+F.map_path,mapPin.sha256+"  "+F.map_path,1,"downstream sha256sum row");
  edit('assert len(config_raw) == '+old.bytes+' and hashlib.sha256(config_raw).hexdigest() == "'+old.sha256+'"','assert len(config_raw) == '+mapPin.bytes+' and hashlib.sha256(config_raw).hexdigest() == "'+mapPin.sha256+'"',2,"two complete downstream byte/hash checks");
  edit('assert config["source_files_count"] == len(config["source_files"]) == '+n,'assert config["source_files_count"] == len(config["source_files"]) == '+union.length,2,"two source censuses");
  edit('assert len({pin["path"] for pin in config["source_files"]}) == '+n,'assert len({pin["path"] for pin in config["source_files"]}) == '+union.length,1,"unique source census");
  edit('complete_source_input_scope="all'+n+' fixed current public declarations and their direct bound physical sources"','complete_source_input_scope="all'+union.length+' fixed current public declarations and their direct bound physical sources"',1,"archive exact SOURCE scope");
  const extra=mse20AdditionalSteps(R.diagnostic),mid=mse20Steps(workflow);
  const insertions=[{after_base_ordinal:19,offset:mid[18].end,body:extra.source},{after_base_ordinal:53,offset:mid[52].end,body:extra.actual}];
  for(const row of [...insertions].reverse())workflow=workflow.slice(0,row.offset)+row.body+workflow.slice(row.offset);
  const finalSteps=mse20Steps(workflow);
  need(finalSteps.length===64&&new Set(finalSteps.map(s=>s.name)).size===64,"sixty-four distinct steps");
  need(finalSteps[19].body===extra.source&&finalSteps[54].body===extra.actual,"exact SOURCE and actual insertion positions");
  need(finalSteps[55].body===base.steps[53].body,"complete existing logger unchanged");
  let inverseText=workflow;
  for(const row of [...insertions].reverse()){need(inverseText.split(row.body).length-1===1,"unique inserted whole step inverse");inverseText=inverseText.replace(row.body,"");}
  for(const row of [...edits].reverse()){need(inverseText.split(row.after).length-1===row.count,"inverse metadata occurrence "+row.label);inverseText=inverseText.split(row.after).join(row.before);}
  need(inverseText===rawWorkflow,"entire original62 workflow inverse byte equality");
  const inverseMap=JSON.parse(mapRaw),addedSet=new Set(added);
  inverseMap.source_files=inverseMap.source_files.filter(p=>!addedSet.has(p.path)).map(p=>initial.has(p.path)?initial.get(p.path):p);
  for(const row of [...mapEdits].reverse()){if(row.present)inverseMap[row.key]=row.before;else delete inverseMap[row.key];}
  need(JSON.stringify(inverseMap,null,2)+"\n"===rawMap,"entire original downstream map inverse byte equality");
  const runs=finalSteps.map((s,i)=>({ordinal:i+1,name:s.name,bytes:mse20RunSize(s,H)})).filter(x=>x.bytes>0);
  need(runs.every(x=>x.bytes<=21000),"all final run scalars at most21000 bytes");
  need(workflow.slice(0,finalSteps[0].start)===base.header,"all trigger permission concurrency and timeout header bytes unchanged");
  const oldSteps=finalSteps.filter(s=>s.body!==extra.source&&s.body!==extra.actual);
  for(let i=0;i<62;i++){let text=oldSteps[i].body;for(const row of [...edits].reverse())text=text.split(row.after).join(row.before);need(text===base.steps[i].body,"whole base step "+(i+1));}
  return {schema:"heptatorch.mse-binary-queue.workflow-extension-result.v1",status:"GENERATED_SOURCE_BOUND_WORKFLOW_ONLY",
    workflow:{path:F.workflow_path,...H.identity(workflow)},downstream:mapPin,
    complete_workflow_utf8:workflow,complete_downstream_utf8:mapRaw,
    complete_input_reads:reads,checks,check_count:checks.length,
    source_union:{before_count:n,after_count:union.length,added:newRows,enriched:updated,all_original_paths_preserved:true},
    inverse:{workflow_literal_edits:edits,complete_inserted_steps:insertions.map(({after_base_ordinal,body})=>({after_base_ordinal,body})),
      downstream_field_edits:mapEdits,source_union_added_paths:added,source_union_enriched_before_after:updated,
      complete_original_workflow_identity:H.identity(inverseText),complete_original_downstream_identity:H.identity(rawMap),
      whole_workflow_equal:true,whole_downstream_equal:true},
    complete_run_scalar_sizes:runs,maximum_run_bytes:Math.max(...runs.map(x=>x.bytes)),
    preserved_original_steps:62,new_steps:2,source_files_count:union.length,archive_requested_roots:10+union.length,
    actual_CPython:false,actual_Actions:false,actual_Torch:false,actual_native:false,no_qualification_transfer:true};
}
