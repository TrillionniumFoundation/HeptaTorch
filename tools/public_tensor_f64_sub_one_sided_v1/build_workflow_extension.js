/* Separate Sub18 workflow integration; no numerical calculation or process execution. */
const SUB18_FIXED={
  "workflow_path": ".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml",
  "map_path": "tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json",
  "diagnostic_path": "tools/public_tensor_f64_sub_one_sided_v1/diagnostic.json",
  "code_ready": {
    "path": "continuation/f64_sub_one_sided_v1/diagnostic-v1/CODE_READY.json",
    "blob_sha": "574b4bf6528ae28505b11ae5453f91f6ca810579",
    "bytes": 6343,
    "sha256": "5559682a5c8809b7773f6d6c9ddaea1e04b96f7559335be0ed5d014776aa4989"
  },
  "code_roster": {
    "path": "continuation/f64_sub_one_sided_v1/diagnostic-v1/complete-publication-body-roster.json",
    "blob_sha": "48865a77017d72e63fb94418819016b5a671a737",
    "bytes": 4605,
    "sha256": "975479d46ea6baf30d74f3021fe6f145a8e38ad19363f587941d543ea7cb3394"
  },
  "integration": {
    "path": "continuation/f64_sub_one_sided_v1/diagnostic-v1/integration-map.json",
    "blob_sha": "c3d663d46aef5c25877e8ff72e27f3a3f7071d36",
    "bytes": 7689,
    "sha256": "b3640abe1eb2eaf6e86d7284bc0cec7ebfee37891c158874de898a84c5f9238f"
  },
  "production": {
    "cases": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/cases.py",
      "blob_sha": "552c8ada9975e2beae7cb313bac19683da39c2f7",
      "bytes": 20125,
      "sha256": "8b9f3521e2953e533113b49ceeb80797ec19e516b91ac8fdd62cdc3955c8aea1"
    },
    "common": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/common.py",
      "blob_sha": "effd1f0e2d0f73979e47c2f7c5580cf390f8b641",
      "bytes": 11873,
      "sha256": "e06b1aeaec0f8babdca4c358d149493d419ec19ccc39a42d8c051e054bb04d2f"
    },
    "worker": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/worker.py",
      "blob_sha": "83e08f4c38ae152796b8d0e867d0a3fedce07274",
      "bytes": 8773,
      "sha256": "bf46d8c15d6080f91fdc56b498188d28a7fff7c319d30b498a8c8e2ec61d012b"
    },
    "readback": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/readback.py",
      "blob_sha": "6f2a1fc72e35186ee82918359e3e8f3d222eebf9",
      "bytes": 16217,
      "sha256": "3e5197ffc316b05416bde00c470a0526ebec0daa40f8d65a6e856d609dfa6829"
    },
    "run": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/run.py",
      "blob_sha": "972196a2ecaf1a3b62ec062f43d5e6b448216f3d",
      "bytes": 12080,
      "sha256": "45037904f6eef6f6b23a5a9410365286b3cd467adc5c774ef1d6e888d92538d0"
    },
    "check_source": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/check_source.py",
      "blob_sha": "b94c3401aa0c08aaedb3d198d7677b4064ddb03e",
      "bytes": 13671,
      "sha256": "e055073aa588035a86bc552d4ea3a27767d54781045029991ddc9ef15e327a65"
    },
    "plan": {
      "path": "tests/public_tensor_f64_sub_one_sided_v1/cases.json",
      "blob_sha": "a3fcffe4346a16cac728f6819a5cbd6a20908d9c",
      "bytes": 23742,
      "sha256": "79250897fcae2ff3a1b09ef1f99013894504ebe75c7f67ea0b6274231a3df9ce"
    },
    "builder": {
      "path": "tools/public_tensor_f64_sub_one_sided_v1/build_diagnostic.js",
      "blob_sha": "6d773e1b165141ef589fc60bbb569e7e0e5e5e5b",
      "bytes": 14807,
      "sha256": "3187c98d1f6ea31ad02afba12a61797cec61bfab5eb7bb64cdeba4464f743217"
    },
    "protocol": {
      "path": "tools/public_tensor_f64_sub_one_sided_v1/builder-input-protocol.json",
      "blob_sha": "230eea18ed4ac17e4788ac3607701b53f3e0fc61",
      "bytes": 7003,
      "sha256": "272fe818bea006315eeac93a586aad86eb744841f67ca81dc1e23bd2f2bba5cf"
    }
  },
  "logger": {
    "path": "tools/public_tensor_training4005_view44_workflow_v1/emit_public_diagnostics.py",
    "blob_sha": "ad3072820c4a03556f4570b4f74ed0122dea4a54",
    "bytes": 9166,
    "sha256": "9c188d003e6f8bab9b553063f9225f5dc8333598b8eb1c4a9fda64a819a69f4c"
  },
  "expected_base_steps": 60,
  "output_steps": 62,
  "run_scalar_limit": 21000,
  "source_relative": "sub18-SOURCE",
  "actual_relative": "f64-sub18-diagnostic",
  "actual_condition": "${{ always() && !cancelled() && steps.public_installation.outcome == 'success' }}"
};

function sub18Canonical(v){if(Array.isArray(v))return v.map(sub18Canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sub18Canonical(v[k])]));return v;}

function sub18Same(a,b){return JSON.stringify(sub18Canonical(a))===JSON.stringify(sub18Canonical(b));}

function sub18Triple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}

function sub18Path(p){return typeof p==="string"&&/^[A-Za-z0-9_./-]+$/.test(p)&&!p.startsWith("/")&&!p.split("/").some(x=>x===""||x==="."||x==="..");}

function sub18Steps(raw){const a=[...raw.matchAll(/^      - name: (.+)$/gm)];return a.map((m,i)=>({name:m[1],start:m.index,end:i+1<a.length?a[i+1].index:raw.length,body:raw.slice(m.index,i+1<a.length?a[i+1].index:raw.length)}));}

function sub18RunSize(step,H){const a=step.body.split("\n"),at=a.indexOf("        run: |");if(at<0)return 0;const out=[];for(let i=at+1;i<a.length;i++){if(a[i]!==""&&!a[i].startsWith("          "))break;out.push(a[i].slice(10));}return H.identity(out.join("\n").replace(/\n*$/,"\n")).bytes;}

function sub18Base(rawWorkflow,rawMap,H,need){
  need(typeof rawWorkflow==="string"&&typeof rawMap==="string"&&!rawWorkflow.includes("\r"),"complete LF workflow and map");
  const M=JSON.parse(rawMap),steps=sub18Steps(rawWorkflow),header=rawWorkflow.slice(0,steps[0]?.start||0);
  need(JSON.stringify(M,null,2)+"\n"===rawMap,"complete map reversible serialization");
  need(steps.length===60&&new Set(steps.map(s=>s.name)).size===60,"exact sixty distinct base steps");
  need(M.schema==="heptatorch.training4005.view44-canonical-workspace-workflow-inputs.v1"&&M.status==="SOURCE_BOUND_EXECUTABLE_ROLES_NO_ACTUAL_QUALIFICATION","actual map schema/status");
  need(M.workflow.path===SUB18_FIXED.workflow_path&&M.workflow.after_steps===60&&M.workflow.cancel_in_progress===false,"production path and concurrency");
  need(M.actual_native===false&&M.actual_Torch===false&&M.old_gate_replacement===false,"no transferred qualification");
  need(M.repository_roles.active==="$GITHUB_WORKSPACE/.native-active"&&M.repository_roles.immutable_public==="$GITHUB_WORKSPACE/.frontend"&&M.repository_roles.canonical_workspace==="$GITHUB_WORKSPACE","actual repository roots");
  need(M.repository_roles.outputs==="$RUNNER_TEMP/hia-training4005-scalar-public/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"&&M.repository_roles.private_reference==="$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12","actual output/reference roles");
  need(header.includes("    timeout-minutes: 360\n")&&header.includes("  cancel-in-progress: false\n")&&header.includes("  actions: read\n"),"job limits and permissions");
  need(Array.isArray(M.source_files)&&M.source_files_count===M.source_files.length&&new Set(M.source_files.map(p=>p.path)).size===M.source_files.length,"whole unique base source table");
  for(const p of M.source_files)need(sub18Path(p.path)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256)&&(!("blob_sha"in p)||/^[0-9a-f]{40}$/.test(p.blob_sha)),"source row "+p.path);
  const anchors={17:"Bind the immutable public checkout and exact downstream declarations",18:"Check the independent Sub12 SOURCE declaration",43:"Install one qualified scalar-broadcast image package after the complete original dtype gate",50:"Observe five nonzero and empty view cases independently of population success",51:"Observe Sub12 independently after exact same-image installation",52:"Emit bounded complete public diagnostics including Sub12",58:"Archive the complete native and public outputs with unchanged PAX custody"};
  for(const [n,name]of Object.entries(anchors))need(steps[Number(n)-1].name===name,"actual anchor "+n);
  need(!rawWorkflow.includes("id: sub18_")&&!Object.hasOwn(M,"sub18_workflow_extension"),"Sub18 not already inserted");
  need(steps[42].body.includes("        id: public_installation\n")&&steps[50].body.includes("        if: "+SUB18_FIXED.actual_condition+"\n"),"real installation id/independent condition");
  need(steps[17].body.includes('cd "$GITHUB_WORKSPACE/.frontend"')&&steps[50].body.includes('cd "$GITHUB_WORKSPACE/.frontend"'),"immutable entry roots");
  const S=M.separate_F64_sub_diagnostic;
  need(S.population===12&&S.comparisons===24&&S.processes===4&&sub18Same(S.timeouts,{source:600,native:600,reference:600}),"original Sub12 unchanged");
  need(M.exact_populations.original135.comparisons===270&&M.exact_populations.typed126.comparisons===252&&M.exact_populations.MSE_shared.comparisons===32&&M.reductions19_counts.comparisons===38&&M.scalar61_counts.comparisons===122,"all original population counts");
  need(sub18Same(M.public_diagnostics_logger.source,SUB18_FIXED.logger)&&M.public_diagnostics_logger.sub_relative==="f64-sub12-diagnostic/report.json"&&steps[51].body.includes("--sub-relative f64-sub12-diagnostic/report.json"),"unchanged real Sub12 logger");
  const archive=steps[57].body,requested=archive.match(/          requested = \[\n([\s\S]*?)\]\n          config_path =/);
  need(!!requested,"complete archive parent list");const roots=requested[1].split("\n").filter(x=>x.trim()!=="");
  need(roots.length===10&&M.archive_requested_roots===10+M.source_files_count,"ten archive parents and complete source rows");
  need(roots[0].trim()==='"runner-temp/"+root.relative_to(runner).as_posix(),'&&archive.includes('root = Path(os.environ["MSE4005_PUBLIC_SCOPE"])')&&archive.includes('requested.append("workspace/.frontend/"+pin["path"])'),"new descendants covered by existing public parent");
  need(archive.includes('failed_computation_reclassified=False')&&archive.includes('qualification="transport-only"')&&archive.includes('manifest = helper.pack(target,roots,includes)')&&archive.includes('assert len(seen) == len(sequence)'),"original PAX and failure scope");
  const id=H.identity(rawMap),n=M.source_files_count,bindings=[
    [id.sha256+"  "+SUB18_FIXED.map_path,1],
    ['assert len(config_raw) == '+id.bytes+' and hashlib.sha256(config_raw).hexdigest() == "'+id.sha256+'"',2],
    ['assert config["source_files_count"] == len(config["source_files"]) == '+n,2],
    ['assert len({pin["path"] for pin in config["source_files"]}) == '+n,1],
    ['complete_source_input_scope="all'+n+' fixed current public declarations and their direct bound physical sources"',1]];
  for(const [text,count]of bindings)need(rawWorkflow.split(text).length-1===count,"exact base binding occurrences "+count+" "+text.slice(0,60));
  const runs=steps.map((s,i)=>({ordinal:i+1,name:s.name,bytes:sub18RunSize(s,H)})).filter(x=>x.bytes>0);
  need(runs.length>0&&runs.every(r=>r.bytes<=21000),"all base run scalars bounded");
  need(steps[2].body.includes("path: .native-active")&&steps[5].body.includes("path: .frontend")&&steps[2].body.includes("tools")&&steps[5].body.includes("tests"),"current sparse checkouts cover both namespaces");
  return {M,steps,header,runs,archive_root_rows:roots,map_identity:id};
}

function inspectSub18Base60(rawWorkflow,rawMap,H){
  const checks=[];function need(ok,name){if(!ok)throw Error("Sub18 base60: "+name);checks.push(name);}
  const B=sub18Base(rawWorkflow,rawMap,H,need);
  return {schema:"heptatorch.f64-sub-one-sided.base60-interface-review.v1",status:"FINITE_SOURCE_INTERFACE_ONLY",
    workflow:H.identity(rawWorkflow),downstream:H.identity(rawMap),step_count:B.steps.length,
    source_files_count:B.M.source_files_count,archive_requested_roots:B.M.archive_requested_roots,
    complete_step_identities:B.steps.map((s,i)=>({ordinal:i+1,name:s.name,...H.identity(s.body)})),
    complete_header_identity:H.identity(B.header),run_scalars:B.runs,maximum_run_bytes:Math.max(...B.runs.map(x=>x.bytes)),
    checks,check_count:checks.length,actual_CPython:false,actual_Actions:false,actual_native:false,late_Sub18_declaration_generated:false};
}

function sub18OutputGuard(relative){
  if(![SUB18_FIXED.source_relative,SUB18_FIXED.actual_relative].includes(relative))throw Error("unrecognized Sub18 output root");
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

function sub18AdditionalSteps(Dpin){
  const F=SUB18_FIXED.production;
  const source=[
    "      - name: Check the independent Sub18 one-sided SOURCE declaration",
    "        id: sub18_source","        shell: bash","        run: |",
    "          set -euo pipefail",'          cd "$GITHUB_WORKSPACE/.frontend"',
    "          sha256sum --check <<'PINS'",
    "          "+Dpin.sha256+"  "+Dpin.path,"          "+F.check_source.sha256+"  "+F.check_source.path,"          PINS",
    sub18OutputGuard(SUB18_FIXED.source_relative).trimEnd(),
    "          python3.12 -I -S -B "+F.check_source.path+" \\",
    "            --diagnostic-sha256 "+Dpin.sha256+" \\",
    '            --output "$MSE4005_PUBLIC_SCOPE/sub18-SOURCE" \\',
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/sub18-SOURCE.console"',"",""].join("\n");
  const actual=[
    "      - name: Observe Sub18 one-sided gradients independently after exact same-image installation",
    "        id: sub18_actual","        if: "+SUB18_FIXED.actual_condition,"        shell: bash","        run: |",
    "          set -euo pipefail",'          cd "$GITHUB_WORKSPACE/.frontend"',
    "          sha256sum --check <<'PINS'",
    "          "+Dpin.sha256+"  "+Dpin.path,"          "+F.run.sha256+"  "+F.run.path,"          "+F.worker.sha256+"  "+F.worker.path,"          PINS",
    sub18OutputGuard(SUB18_FIXED.actual_relative).trimEnd(),
    "          python3.12 -I -S -B "+F.run.path+" \\",
    "            --diagnostic-sha256 "+Dpin.sha256+" \\",
    '            --installation "$MSE4005_PUBLIC_SCOPE/installation/installation.json" \\',
    '            --build "$MSE4005_SCOPE/native" \\',
    '            --dtype-runtime "$MSE4005_DTYPE_RUNTIME" \\',
    '            --repository "$GITHUB_WORKSPACE/.native-active" \\',
    '            --reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \\',
    '            --output "$MSE4005_PUBLIC_SCOPE/f64-sub18-diagnostic" \\',
    '            2>&1 | tee "$MSE4005_PUBLIC_SCOPE/f64-sub18-diagnostic.console"',"",""].join("\n");
  return {source,actual};
}

function sub18Inputs(input,bodies,H,need,reads){
  function pinOK(p){return p&&sub18Path(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{64}$/.test(p.sha256);}
  function read(p){need(pinOK(p),"complete input pin "+p?.path);const raw=bodies[p.path];need(typeof raw==="string"&&sub18Same(H.identity(raw),sub18Triple(p)),"whole input "+p.path);reads.push(p);return raw;}
  function eq(a,b){return a&&b&&a.path===b.path&&sub18Same(sub18Triple(a),sub18Triple(b));}
  need(input.schema==="heptatorch.f64-sub-one-sided.workflow-extension-input.v1","exact input schema");
  need(sub18Same(Object.keys(input.roles).sort(),["base_downstream","base_workflow","binding","diagnostic","public","typed"]),"exact six late roles");
  const R=input.roles,F=SUB18_FIXED;
  need(R.base_workflow.path===F.workflow_path&&R.base_downstream.path===F.map_path&&R.diagnostic.path===F.diagnostic_path,"actual three production destinations");
  const rawWorkflow=read(R.base_workflow),rawMap=read(R.base_downstream),base=sub18Base(rawWorkflow,rawMap,H,need),M=base.M;
  const D=JSON.parse(read(R.diagnostic)),P=JSON.parse(read(R.public)),T=JSON.parse(read(R.typed)),B=JSON.parse(read(R.binding));
  const ready=JSON.parse(read(F.code_ready)),roster=JSON.parse(read(F.code_roster)),integration=JSON.parse(read(F.integration));
  need(eq(ready.publication_roster,F.code_roster)&&eq(ready.integration,F.integration),"actual final CODE_READY and48865 roster");
  need(ready.population.cases===18&&ready.population.comparisons===36&&ready.population.processes===4&&roster.body_count===16,"frozen separate eighteen-case code package");
  for(const p of Object.values(F.production)){read(p);need(roster.files.some(r=>eq(r,p))&&integration.production_files.some(r=>eq(r,p)),"final production member "+p.path);}
  need(D.schema==="heptatorch.f64-sub-one-sided.actual-diagnostic.v1"&&D.status==="BOUND_SOURCE_NOT_EXECUTED"&&D.pending_image===false,"real final D not pending draft");
  need(D.population===18&&D.comparisons===36&&D.processes===4&&sub18Same(D.timeouts,{source:600,native:600,reference:600}),"18 cases36 comparisons4 processes600 seconds");
  need(D.actual_native_qualification===null&&D.actual_Torch_qualification===null&&D.original126_replaced===false&&D.original_sub12_replaced===false&&D.full_PyTorch_qualification===false,"no qualification or old population replacement");
  need(sub18Same(D.process_order,["SOURCE","sub18-reference","sub18-a","sub18-b"])&&D.output_status==="PASS_FINITE_F64_SUB18_TWO_COLD_FIXED_REFERENCE","actual process order and terminal status");
  need(D.boundaries.exactly_one_tracked===true&&D.boundaries.constant_gradient_must_be_null===true&&D.boundaries.dtype===4&&D.boundaries.rank_min===0&&D.boundaries.rank_max===4&&D.boundaries.max_numel===256&&D.boundaries.exact_same_shape===true&&D.boundaries.no_broadcasting===true&&D.boundaries.explicit_seed_only===true,"unchanged finite one-sided selector");
  need(sub18Same(D.boundaries.per_backend,ready.population.per_backend),"all actual per-cold operation counts");
  need(eq(D.component,ready.component)&&eq(D.population_plan,F.production.plan),"complete fixed component and plan");
  need(eq(D.public_installation_contract,R.public)&&eq(D.typed_gate_contract,R.typed)&&eq(D.image_binding,R.binding),"real new diagnostic contract roles");
  need(eq(M.public_installation_contract,R.public)&&eq(M.typed_contract,R.typed)&&eq(M.image_binding,R.binding),"new diagnostic on exact same image as fresh base60");
  need(/^[0-9a-f]{40}$/.test(D.source_publication_commit)&&D.source_publication_commit===M.source_publication_commit&&B.source_publication_commit===D.source_publication_commit,"one supplied actual source publication");
  need(eq(P.source_contract,D.source_contract)&&eq(P.native_contract,D.native_contract)&&eq(P.native_template,D.native_template)&&eq(B.public_contract,R.public)&&eq(B.source_contract,D.source_contract)&&eq(B.native_contract,D.native_contract),"public source native template binding chain");
  need(eq(T.required_current_image.source_contract,D.source_contract)&&eq(T.required_current_image.native_contract,D.native_contract)&&sub18Same(T.required_current_image.source,D.candidate_source)&&sub18Same(P.candidate_source,D.candidate_source),"typed/public exact candidate source");
  need(P.native_execution_enabled===false&&P.actual_native_qualification===null&&P.actual_Torch_qualification===null&&P.old_image_qualification_transferred===false&&T.actual_native_qualification===null&&T.actual_Torch_qualification===null&&T.current_image_binding===null&&B.old_image_qualification_transferred===false,"metadata grants no inherited qualification");
  need(T.combined_population.cases===126&&T.combined_population.total_comparisons===252&&T.combined_population.fresh_supervised_processes===10&&sub18Same(T.timeouts,D.timeouts)&&sub18Same(B.required_HIA_bodies,T.required_HIA_bodies),"all original typed126 obligations");
  need(D.native_template.path!==D.native_contract.path&&sub18Same(sub18Triple(D.native_template),sub18Triple(D.native_contract)),"immutable package template separately binds active native bytes");
  need(Object.keys(D.production_files).length===6,"six diagnostic Python files");
  for(const role of ["cases","common","worker","readback","run","check_source"])need(eq(D.production_files[F.production[role].path],F.production[role]),"exact Python member "+role);
  for(const [role,name]of Object.entries({sub:"cases",common:"common",worker:"worker",readback:"readback",run:"run",check_source:"check_source"}))need(eq(D.module_roles[role],F.production[name]),"actual module role "+role);
  need(D.output_contract.report==="report.json"&&D.output_contract.custody==="custody.json"&&D.output_contract.complete_observations_before_equality==="comparisons/complete36-before-equality.json","complete report and all36 pre-comparison observations");
  return {R,F,base,rawWorkflow,rawMap,D,P,T,B,ready};
}

function sub18Union(M,D,T,R,need){
  const rows=M.source_files.map(p=>JSON.parse(JSON.stringify(p))),initial=new Map(rows.map(p=>[p.path,JSON.parse(JSON.stringify(p))])),index=new Map(rows.map((p,i)=>[p.path,i])),added=[],updated=[];
  function add(p,key){
    const row=JSON.parse(JSON.stringify(p));if(!("path"in row))row.path=key;
    need(row.path===key&&sub18Path(row.path)&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&/^[0-9a-f]{64}$/.test(row.sha256)&&(!("blob_sha"in row)||/^[0-9a-f]{40}$/.test(row.blob_sha)),"complete SOURCE row "+key);
    need(row.path!==D.native_contract.path,"exclude active canonical native SOURCE path");
    if(index.has(key)){
      const old=rows[index.get(key)];
      for(const [field,value]of Object.entries(row))need(!(field in old)||sub18Same(old[field],value),"no identity/metadata conflict "+key+" "+field);
      rows[index.get(key)]={...old,...row};
    }else{index.set(key,rows.length);rows.push(row);added.push(key);}
  }
  for(const table of [D.production_files,D.basis_files,T.production_files,T.basis_files]){
    need(table&&typeof table==="object"&&!Array.isArray(table),"complete immutable declaration table");
    for(const [path,p]of Object.entries(table))add(p,path);
  }
  add(R.diagnostic,R.diagnostic.path);
  for(const p of Object.values(SUB18_FIXED.production))add(p,p.path);
  for(const p of rows)if(initial.has(p.path)&&!sub18Same(initial.get(p.path),p))updated.push({path:p.path,before:initial.get(p.path),after:p});
  const newRows=rows.slice(M.source_files.length).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  const union=[...rows.slice(0,M.source_files.length),...newRows];
  need(new Set(union.map(p=>p.path)).size===union.length&&!union.some(p=>p.path===D.native_contract.path),"unique entire union excludes mutable native descriptor");
  return {union,initial,added,updated,newRows};
}

function buildSub18WorkflowExtension(input,bodies,H){
  const checks=[],reads=[];
  function need(ok,name){if(!ok)throw Error("Sub18 workflow extension: "+name);checks.push(name);}
  const X=sub18Inputs(input,bodies,H,need,reads),{R,F,base,rawWorkflow,rawMap,D,T}=X,M=base.M;
  const {union,initial,added,updated,newRows}=sub18Union(M,D,T,R,need);
  need(!Object.hasOwn(M,"separate_F64_sub_one_sided_diagnostic"),"independent Sub18 metadata absent before extension");
  const out=JSON.parse(JSON.stringify(M)),mapEdits=[];
  function set(key,value){mapEdits.push({key,present:Object.hasOwn(out,key),before:out[key],after:value});out[key]=value;}
  out.source_files=union;
  set("source_files_count",union.length);set("archive_requested_roots",10+union.length);
  set("workflow",{...M.workflow,before_steps:60,after_steps:62});
  set("independent_after_installation",[...M.independent_after_installation,F.actual_relative]);
  set("separate_F64_sub_one_sided_diagnostic",{
    CODE_READY:F.code_ready,complete_code_roster:F.code_roster,interface:F.integration,diagnostic:R.diagnostic,
    source_checker:F.production.check_source,runner:F.production.run,worker:F.production.worker,
    population:18,comparisons:36,processes:4,timeouts:D.timeouts,per_backend:D.boundaries.per_backend,
    source_output:"$MSE4005_PUBLIC_SCOPE/"+F.source_relative,actual_output:"$MSE4005_PUBLIC_SCOPE/"+F.actual_relative,
    source_after_base_step:18,actual_after_base_step:51,prerequisite:F.actual_condition,
    original_population_success_required:false,complete_same_image_admission_required:true,
    complete_failure_owner_streams_and_36_comparisons_preserved:true,actual_qualification:null});
  set("sub18_workflow_extension",{
    schema:"heptatorch.f64-sub-one-sided.workflow-extension.v1",base_workflow:R.base_workflow,base_downstream:R.base_downstream,
    inserted_steps:2,complete_base_steps_preserved:60,maximum_run_scalar_bytes:21000,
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
  const extra=sub18AdditionalSteps(R.diagnostic),mid=sub18Steps(workflow);
  const insertions=[{after_base_ordinal:18,offset:mid[17].end,body:extra.source},{after_base_ordinal:51,offset:mid[50].end,body:extra.actual}];
  for(const row of [...insertions].reverse())workflow=workflow.slice(0,row.offset)+row.body+workflow.slice(row.offset);
  const finalSteps=sub18Steps(workflow);
  need(finalSteps.length===62&&new Set(finalSteps.map(s=>s.name)).size===62,"sixty-two distinct steps");
  need(finalSteps[18].body===extra.source&&finalSteps[52].body===extra.actual,"exact SOURCE and actual insertion positions");
  need(finalSteps[53].body===base.steps[51].body,"complete existing logger unchanged");
  let inverseText=workflow;
  for(const row of [...insertions].reverse()){need(inverseText.split(row.body).length-1===1,"unique inserted whole step inverse");inverseText=inverseText.replace(row.body,"");}
  for(const row of [...edits].reverse()){need(inverseText.split(row.after).length-1===row.count,"inverse metadata occurrence "+row.label);inverseText=inverseText.split(row.after).join(row.before);}
  need(inverseText===rawWorkflow,"entire original60 workflow inverse byte equality");
  const inverseMap=JSON.parse(mapRaw),addedSet=new Set(added);
  inverseMap.source_files=inverseMap.source_files.filter(p=>!addedSet.has(p.path)).map(p=>initial.has(p.path)?initial.get(p.path):p);
  for(const row of [...mapEdits].reverse()){if(row.present)inverseMap[row.key]=row.before;else delete inverseMap[row.key];}
  need(JSON.stringify(inverseMap,null,2)+"\n"===rawMap,"entire original downstream map inverse byte equality");
  const runs=finalSteps.map((s,i)=>({ordinal:i+1,name:s.name,bytes:sub18RunSize(s,H)})).filter(x=>x.bytes>0);
  need(runs.every(x=>x.bytes<=21000),"all final run scalars at most21000 bytes");
  need(workflow.slice(0,finalSteps[0].start)===base.header,"all trigger permission concurrency and timeout header bytes unchanged");
  const oldSteps=finalSteps.filter(s=>s.body!==extra.source&&s.body!==extra.actual);
  for(let i=0;i<60;i++){let text=oldSteps[i].body;for(const row of [...edits].reverse())text=text.split(row.after).join(row.before);need(text===base.steps[i].body,"whole base step "+(i+1));}
  return {schema:"heptatorch.f64-sub-one-sided.workflow-extension-result.v1",status:"GENERATED_SOURCE_BOUND_WORKFLOW_ONLY",
    workflow:{path:F.workflow_path,...H.identity(workflow)},downstream:mapPin,
    complete_workflow_utf8:workflow,complete_downstream_utf8:mapRaw,
    complete_input_reads:reads,checks,check_count:checks.length,
    source_union:{before_count:n,after_count:union.length,added:newRows,enriched:updated,all_original_paths_preserved:true},
    inverse:{workflow_literal_edits:edits,complete_inserted_steps:insertions.map(({after_base_ordinal,body})=>({after_base_ordinal,body})),
      downstream_field_edits:mapEdits,source_union_added_paths:added,source_union_enriched_before_after:updated,
      complete_original_workflow_identity:H.identity(inverseText),complete_original_downstream_identity:H.identity(rawMap),
      whole_workflow_equal:true,whole_downstream_equal:true},
    complete_run_scalar_sizes:runs,maximum_run_bytes:Math.max(...runs.map(x=>x.bytes)),
    preserved_original_steps:60,new_steps:2,source_files_count:union.length,archive_requested_roots:10+union.length,
    actual_CPython:false,actual_Actions:false,actual_Torch:false,actual_native:false,no_qualification_transfer:true};
}
