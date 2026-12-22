"use strict";
/* Deterministic SOURCE-only extension. Complete inputs are read once by the caller.
 * No Git writes, network, processes, YAML evaluator or native qualification.
 */
function extendCombined57Sub12(input, readWhole, U, G) {
  const checks = [];
  function need(ok, label) { if (!ok) throw Error(label); checks.push(label); }
  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  function encode(x) { return JSON.stringify(x, null, 2) + "\n"; }
  function equal(a,b) { return JSON.stringify(a) === JSON.stringify(b); }
  function relative(p) {
    return typeof p === "string" && /^[A-Za-z0-9_./-]+$/.test(p) &&
      !p.startsWith("/") && p.split("/").every(x => x && x !== "." && x !== "..");
  }
  function pin(p, requireGit=true) {
    need(p && relative(p.path) && Number.isSafeInteger(p.bytes) && p.bytes > 0 &&
      /^[0-9a-f]{64}$/.test(p.sha256) &&
      (!requireGit && p.blob_sha === undefined || /^[0-9a-f]{40}$/.test(p.blob_sha)),
      "complete physical pin " + (p && p.path));
    const q = {path:p.path};
    if (p.blob_sha !== undefined) q.blob_sha=p.blob_sha;
    q.bytes=p.bytes; q.sha256=p.sha256;
    return q;
  }
  function same(a,b,label) {
    const p=pin(a),q=pin(b); need(equal(p,q), label);
  }
  function identity(path,raw) {
    return {path,blob_sha:G(raw,U),...U.identity(raw)};
  }
  function table(value,label) {
    need(value && typeof value==="object" && !Array.isArray(value),label+" object");
    return Object.entries(value).map(([path,row])=>{
      need(!row.path || row.path===path,label+" physical key "+path);
      return pin({path,...row});
    });
  }
  function parseSteps(raw) {
    need(!raw.includes("\r"),"LF workflow");
    const matches=[...raw.matchAll(/^      - name: (.*)\n/gm)];
    need(matches.length>0,"native step blocks");
    return {header:raw.slice(0,matches[0].index),
      steps:matches.map((m,i)=>({name:m[1],raw:raw.slice(m.index,
        i+1<matches.length?matches[i+1].index:raw.length)}))};
  }
  function runs(parsed) {
    const rows=[];
    parsed.steps.forEach((step,index)=>{
      const lines=step.raw.split("\n"),at=lines.indexOf("        run: |");
      if(at<0) return;
      need(lines.filter(x=>x==="        run: |").length===1,"one run scalar "+step.name);
      const body=[];
      for(let k=at+1;k<lines.length;k++){
        if(lines[k]===""){body.push("");continue;}
        if(!lines[k].startsWith("          "))break;
        body.push(lines[k].slice(10));
      }
      while(body.length && body[body.length-1]==="")body.pop();
      const raw=body.join("\n")+"\n",n=U.identity(raw).bytes;
      need(n<=21000,"run scalar within unchanged 21000-byte gate "+step.name);
      rows.push({ordinal:index+1,name:step.name,bytes:n,sha256:U.identity(raw).sha256});
    });
    return rows;
  }
  need(input && input.schema==="heptatorch.combined57-sub12-wrapper-input.v1",
       "wrapper input schema");
  const order=["base_workflow","base_map","integration","diagnostic","logger","typed_contract"];
  need(Array.isArray(input.roles) && equal(input.roles.map(x=>x.role),order),
       "six exact whole input roles");
  const raw={},pins={};
  for(const row of input.roles){
    const p=pin(row); const s=readWhole(row);
    need(typeof s==="string","whole UTF8 supplied "+row.role);
    same(identity(p.path,s),p,"whole Git/bytes/SHA identity "+row.role);
    raw[row.role]=s;pins[row.role]=p;
  }
  same(pins.integration,{path:"continuation/f64_mse_scalar_view44_v1/consumer-inverse-census-fix-v1/sub12/integration-interface.json",
    blob_sha:"adbafae66c4c4978130e058de5175b037cd2a42d",bytes:29506,
    sha256:"4470e5abb52599456738e752ae224b1adb13a3829a6e3781ab5fe22d199f8eeb"},
    "fixed final Sub12 code and declaration interface");
  same(pins.logger,{path:"tools/public_tensor_training4005_view44_workflow_v1/emit_public_diagnostics.py",
    blob_sha:"ad3072820c4a03556f4570b4f74ed0122dea4a54",bytes:9166,
    sha256:"9c188d003e6f8bab9b553063f9225f5dc8333598b8eb1c4a9fda64a819a69f4c"},
    "fixed complete diagnostics transporter");
  need(pins.base_workflow.path===".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml" &&
    pins.base_map.path==="tools/public_tensor_training4005_view44_workflow_v1/downstream-inputs.json",
    "canonical workflow and map output roles");
  const M=JSON.parse(raw.base_map),I=JSON.parse(raw.integration),
    D=JSON.parse(raw.diagnostic),T=JSON.parse(raw.typed_contract);
  need(encode(M)===raw.base_map,"complete base map canonical encoding");
  need(M.schema==="heptatorch.training4005.view44-canonical-workspace-workflow-inputs.v1" &&
    M.status==="SOURCE_BOUND_EXECUTABLE_ROLES_NO_ACTUAL_QUALIFICATION",
    "existing workspace map schema/status");
  need(M.actual_CPython===false && M.actual_native===false && M.actual_Torch===false,
    "base map grants no execution qualification");
  need(M.repository_roles.active==="$GITHUB_WORKSPACE/.native-active" &&
    M.repository_roles.immutable_public==="$GITHUB_WORKSPACE/.frontend" &&
    M.repository_roles.outputs==="$RUNNER_TEMP/hia-training4005-scalar-public/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT" &&
    M.repository_roles.private_reference==="$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12",
    "actual immutable/active/private/output root contracts");
  need(I.schema==="heptatorch.f64-sub.actual-diagnostic-interface.v2" &&
    I.declaration_generated===true &&
    I.status==="FINAL_DECLARATION_READY_ACTUAL_EXECUTION_PENDING","final actual declaration interface");
  need(D.schema==="heptatorch.f64-sub.actual-diagnostic.v1" &&
    D.status==="BOUND_SOURCE_NOT_EXECUTED" && D.pending_image===false &&
    D.actual_native_qualification===null && D.actual_Torch_qualification===null &&
    D.population===12 && D.comparisons===24 && D.processes===4 &&
    equal(D.timeouts,{source:600,native:600,reference:600}) &&
    D.original126_replaced===false && D.full_PyTorch_qualification===false,
    "independent Sub12 domain and pending actual qualification");
  same(I.diagnostic,pins.diagnostic,"final interface names complete actual D");
  same(D.public_installation_contract,M.public_installation_contract,"same actual public contract");
  same(D.typed_gate_contract,M.typed_contract,"same actual typed contract");
  same(D.image_binding,M.image_binding,"same exact image binding");
  same(D.typed_gate_contract,pins.typed_contract,"whole inherited typed dependency source");
  same(D.source_contract,T.required_current_image.source_contract,"same current source contract");
  same(D.native_contract,T.required_current_image.native_contract,"same current native template declaration");
  need(equal(D.candidate_source,T.required_current_image.source),"same logical source pair");
  need(/^[0-9a-f]{40}$/.test(D.source_publication_commit) &&
    D.source_publication_commit===M.source_publication_commit &&
    D.source_publication_commit===I.source_publication_commit,
    "same actual source publication commit");
  need(D.native_template.path!==D.native_contract.path &&
    D.native_template.blob_sha===D.native_contract.blob_sha &&
    D.native_template.bytes===D.native_contract.bytes &&
    D.native_template.sha256===D.native_contract.sha256,
    "immutable package template identity distinct from active canonical native path");
  need(equal(D.production_files,I.exact_source_inputs.production_files) &&
    equal(D.basis_files,I.exact_source_inputs.basis_files) &&
    equal(D.original_module_roles,I.unchanged_original_modules),
    "final interface complete production and basis objects");
  need(I.exact_source_inputs.current_active_native_contract_excluded===true,
    "explicit active native SOURCE exclusion");
  same(I.exact_source_inputs.inherited_typed_files.contract,pins.typed_contract,
    "exact inherited typed input set");
  need(equal(I.exact_source_inputs.inherited_typed_files.fields,["production_files","basis_files"]),
    "both complete inherited typed fields");
  need(M.exact_populations.original135.comparisons===270 &&
    M.exact_populations.typed126.comparisons===252 &&
    M.exact_populations.MSE_shared.comparisons===32 &&
    M.reductions19_counts.comparisons===38 && M.scalar61_counts.comparisons===122,
    "all existing numerical populations remain independent and unchanged");
  need(equal(I.cli.check_source.python_flags,["-I","-S","-B"]) &&
    equal(I.cli.check_source.required,["--diagnostic-sha256","--output"]) &&
    equal(I.cli.run.python_flags,["-I","-S","-B"]) &&
    equal(I.cli.run.required,["--diagnostic-sha256","--installation","--build","--dtype-runtime",
      "--repository","--reference-python","--output"]),
    "actual source and runner complete CLI tokens");
  need(I.cli.check_source.script===D.module_roles.check_source.path &&
    I.cli.run.script===D.module_roles.run.path &&
    I.cli.check_source.terminal==="PASS_F64_SUB12_CPYTHON_SOURCE_ONLY" &&
    I.cli.run.terminal===D.output_status &&
    D.output_status==="PASS_FINITE_F64_SUB12_TWO_COLD_FIXED_REFERENCE",
    "actual scripts and terminal categories");
  const old=parseSteps(raw.base_workflow);
  need(old.steps.length===57 && M.workflow.after_steps===57,"complete fresh base57");
  const sourceAnchor="Bind the immutable public checkout and exact downstream declarations";
  const viewAnchor="Observe five nonzero and empty view cases independently of population success";
  const archiveAnchor="Archive the complete native and public outputs with unchanged PAX custody";
  need(old.steps[16].name===sourceAnchor && old.steps[48].name===viewAnchor &&
    old.steps[54].name===archiveAnchor,"three exact original step anchors");
  const condition="        if: \u0024{{ always() && !cancelled() && steps.public_installation.outcome == 'success' }}\n";
  need(old.steps[48].raw.includes(condition) && old.steps[47].raw.includes(condition),
    "unchanged independent installed-image condition");
  need(old.steps[41].raw.includes("        id: public_installation\n"),
    "actual original installation step id");
  need(!raw.base_workflow.includes("sub12-SOURCE") &&
    !raw.base_workflow.includes("f64-sub12-diagnostic") &&
    !M.separate_F64_sub_diagnostic,"extension not already applied");
  const oldRuns=runs(old);
  const B=clone(M),oldFileCount=M.source_files_count;
  need(Array.isArray(M.source_files) && M.source_files.length===oldFileCount &&
    M.archive_requested_roots===oldFileCount+10,"original source and archive-root census");
  const index=new Map();
  for(const p0 of M.source_files){
    const p=pin(p0,false);
    need(!index.has(p.path),"unique original physical source "+p.path);
    index.set(p.path,p0);
  }
  const inherited=table(T.production_files,"typed production")
    .concat(table(T.basis_files,"typed basis"));
  for(const p of inherited){
    const q=index.get(p.path);
    need(q && q.bytes===p.bytes && q.sha256===p.sha256 &&
      (!q.blob_sha || q.blob_sha===p.blob_sha),
      "whole inherited typed file already preserved "+p.path);
  }
  const required=I.production.map(p=>pin(p))
    .concat(table(D.production_files,"Sub12 production"),
      table(D.basis_files,"Sub12 basis"),Object.values(D.original_module_roles).map(p=>pin(p)),
      inherited,[pins.diagnostic,pins.logger]);
  const additions=new Map();
  for(const p of required){
    need(p.path!==D.native_contract.path,"active canonical native contract never enters SOURCE");
    const q=index.get(p.path)||additions.get(p.path);
    if(q){
      need(q.bytes===p.bytes && q.sha256===p.sha256 && (!q.blob_sha||q.blob_sha===p.blob_sha),
        "union has no conflicting physical source "+p.path);
      need(q.blob_sha!==undefined,"new dependency does not weaken a pair-only historical source "+p.path);
    } else additions.set(p.path,p);
  }
  need(!index.has(D.native_contract.path),"base SOURCE excludes active canonical native contract");
  const added=[...additions.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  B.source_files=M.source_files.concat(added);
  B.source_files_count=B.source_files.length;
  B.archive_requested_roots=M.archive_requested_roots+added.length;
  need(new Set(B.source_files.map(p=>p.path)).size===B.source_files_count,
    "complete union is unique");
  const sortedNames=B.source_files.map(p=>p.path).sort();
  need(sortedNames.every((p,i)=>!i||!p.startsWith(sortedNames[i-1]+"/")),
    "all immutable source archive roots are disjoint");
  B.workflow={...B.workflow,before_steps:57,after_steps:60};
  B.independent_after_installation=M.independent_after_installation.concat(["f64-sub12-diagnostic"]);
  B.separate_F64_sub_diagnostic={
    interface:pins.integration,diagnostic:pins.diagnostic,
    source_checker:pin(D.module_roles.check_source),runner:pin(D.module_roles.run),
    population:12,comparisons:24,processes:4,timeouts:clone(D.timeouts),
    source_output:"$MSE4005_PUBLIC_SCOPE/sub12-SOURCE",
    actual_output:"$MSE4005_PUBLIC_SCOPE/f64-sub12-diagnostic",
    source_after_original_step:17,actual_after_original_step:49,
    prerequisite:"always() && !cancelled() && steps.public_installation.outcome == 'success'",
    original126_success_required:false,complete_new_image_admission_required:true,
    original_populations_changed:false,actual_qualification:null
  };
  B.public_diagnostics_logger={
    source:pins.logger,scope:"$MSE4005_PUBLIC_SCOPE",
    sub_relative:"f64-sub12-diagnostic/report.json",condition:"always()",
    complete_original_reports_preserved:true,qualification_granted:false
  };
  B.sub12_workflow_extension={
    schema:"heptatorch.combined57-sub12-extension.v1",
    complete_base_workflow:pins.base_workflow,complete_base_map:pins.base_map,
    added_steps:3,old_steps_preserved:57,map_binding_edit_groups:3,
    source_files_added:added.length,archive_parent_roots_added:0,
    inherited_complete_typed_contract:pins.typed_contract,
    actual_CPython:false,actual_native:false,actual_Torch:false
  };
  const mapRaw=encode(B),mapPin=identity(pins.base_map.path,mapRaw);
  const groups=[
    {name:"complete downstream map SHA256",edits:[{before:pins.base_map.sha256,after:mapPin.sha256,count:3}]},
    {name:"complete downstream map byte count",edits:[{before:"len(config_raw) == "+pins.base_map.bytes+" and",
      after:"len(config_raw) == "+mapPin.bytes+" and",count:2}]},
    {name:"exact immutable source census",edits:[
      {before:'len(config["source_files"]) == '+oldFileCount,
       after:'len(config["source_files"]) == '+B.source_files_count,count:2},
      {before:'len({pin["path"] for pin in config["source_files"]}) == '+oldFileCount,
       after:'len({pin["path"] for pin in config["source_files"]}) == '+B.source_files_count,count:1},
      {before:"all"+oldFileCount+" fixed current public declarations and their direct bound physical sources",
       after:"all"+B.source_files_count+" fixed current public declarations and their direct bound physical sources",count:1}
    ]}
  ];
  function replace(raw,from,to,count,label){
    need(from!==to && raw.split(from).length-1===count,label+" exact occurrences");
    return raw.split(from).join(to);
  }
  let bound=raw.base_workflow;
  for(const group of groups)for(const edit of group.edits)
    bound=replace(bound,edit.before,edit.after,edit.count,group.name);
  const boundSteps=parseSteps(bound);
  old.steps.forEach((s,i)=>{
    if(i!==16 && i!==54)need(s.raw===boundSteps.steps[i].raw,"unchanged complete original step "+(i+1));
  });
  function step(name,fields,commands){
    return "      - name: "+name+"\n"+fields+
      "        shell: bash\n        run: |\n"+
      commands.map(s=>"          "+s+"\n").join("")+"\n";
  }
  const sha=D=>D.sha256+"  "+D.path;
  const sourceStep=step("Check the independent Sub12 SOURCE declaration","        id: sub12_source\n",[
    "set -euo pipefail",'cd "$GITHUB_WORKSPACE/.frontend"',
    "sha256sum --check <<'PINS'",sha(pins.diagnostic),sha(D.module_roles.check_source),"PINS",
    "python3.12 -I -S -B "+I.cli.check_source.script+" \\",
    "  --diagnostic-sha256 "+pins.diagnostic.sha256+" \\",
    '  --output "$MSE4005_PUBLIC_SCOPE/sub12-SOURCE" \\',
    '  2>&1 | tee "$MSE4005_PUBLIC_SCOPE/sub12-SOURCE.console"'
  ]);
  const actualStep=step("Observe Sub12 independently after exact same-image installation",
    "        id: sub12_actual\n"+condition,[
    "set -euo pipefail",'cd "$GITHUB_WORKSPACE/.frontend"',
    "sha256sum --check <<'PINS'",sha(pins.diagnostic),sha(D.module_roles.run),
    sha(D.module_roles.worker),"PINS",
    "python3.12 -I -S -B "+I.cli.run.script+" \\",
    "  --diagnostic-sha256 "+pins.diagnostic.sha256+" \\",
    '  --installation "$MSE4005_PUBLIC_SCOPE/installation/installation.json" \\',
    '  --build "$MSE4005_SCOPE/native" \\',
    '  --dtype-runtime "$MSE4005_DTYPE_RUNTIME" \\',
    '  --repository "$GITHUB_WORKSPACE/.native-active" \\',
    '  --reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \\',
    '  --output "$MSE4005_PUBLIC_SCOPE/f64-sub12-diagnostic" \\',
    '  2>&1 | tee "$MSE4005_PUBLIC_SCOPE/f64-sub12-diagnostic.console"'
  ]);
  const loggerStep=step("Emit bounded complete public diagnostics including Sub12",
    "        id: public_diagnostics\n        if: always()\n",[
    "set -euo pipefail",'cd "$GITHUB_WORKSPACE/.frontend"',
    "sha256sum --check <<'PINS'",sha(pins.logger),"PINS",
    "python3.12 -I -S -B "+pins.logger.path+" \\",
    '  --scope "$MSE4005_PUBLIC_SCOPE" \\',
    "  --sub-relative f64-sub12-diagnostic/report.json"
  ]);
  const inserted=[
    {after_original_step:17,complete_utf8:sourceStep},
    {after_original_step:49,complete_utf8:actualStep},
    {after_original_step:49,complete_utf8:loggerStep}
  ];
  let workflow=boundSteps.header;
  boundSteps.steps.forEach((s,i)=>{
    workflow+=s.raw;
    for(const row of inserted)if(row.after_original_step===i+1)workflow+=row.complete_utf8;
  });
  const final=parseSteps(workflow);
  need(final.steps.length===60 && final.header===old.header,"exact60 steps and original complete header");
  const allNames=final.steps.map(s=>s.name);
  need(new Set(allNames).size===60,"all step names unique");
  need(final.steps[17].raw===sourceStep &&
    final.steps[49].name===viewAnchor &&
    final.steps[50].raw===actualStep && final.steps[51].raw===loggerStep,
    "SOURCE after17, Sub12 after view5, logger immediately afterward");
  const ids=[...workflow.matchAll(/^        id: (.+)$/gm)].map(m=>m[1]);
  need(new Set(ids).size===ids.length,"unique actual workflow ids");
  const finalRuns=runs(final);
  need(finalRuns.length===oldRuns.length+3,"exactly three added run scalars");
  let inverse=workflow;
  for(const row of [...inserted].reverse())
    inverse=replace(inverse,row.complete_utf8,"",1,"remove complete added step");
  need(inverse===bound,"remove three steps recovers whole map-bound original57");
  for(const group of [...groups].reverse())for(const edit of [...group.edits].reverse())
    inverse=replace(inverse,edit.after,edit.before,edit.count,"inverse "+group.name);
  need(inverse===raw.base_workflow,"whole57 workflow byte-equal inverse");
  const recovered=parseSteps(inverse);
  const stepProof=old.steps.map((s,i)=>{
    need(recovered.steps[i].raw===s.raw,"complete inverse block "+(i+1));
    return {original_ordinal:i+1,name:s.name,
      before:U.identity(s.raw),inverse:U.identity(recovered.steps[i].raw),
      original_run_text_modified_only_for_map_binding:i===16||i===54};
  });
  const mapChanged=["source_files_count","archive_requested_roots","workflow",
    "independent_after_installation","separate_F64_sub_diagnostic",
    "public_diagnostics_logger","sub12_workflow_extension"];
  const mapFieldLedger=mapChanged.map(key=>({key,before_present:Object.prototype.hasOwnProperty.call(M,key),
    before:Object.prototype.hasOwnProperty.call(M,key)?clone(M[key]):null,after:clone(B[key])}));
  const reverseMap=clone(B);
  need(equal(reverseMap.source_files.slice(0,oldFileCount),M.source_files),
    "all original complete source rows preserved in original order");
  need(equal(reverseMap.source_files.slice(oldFileCount),added),"exact complete appended source rows");
  reverseMap.source_files=reverseMap.source_files.slice(0,oldFileCount);
  for(const row of mapFieldLedger){
    if(row.before_present)reverseMap[row.key]=clone(row.before);else delete reverseMap[row.key];
  }
  need(encode(reverseMap)===raw.base_map,"whole original map byte-equal inverse");
  const oldArchive=old.steps[54].raw, newArchive=final.steps.find(s=>s.name===archiveAnchor).raw;
  let restoredArchive=newArchive;
  for(const group of [...groups].reverse())for(const edit of [...group.edits].reverse()){
    const n=restoredArchive.split(edit.after).length-1;
    if(n)restoredArchive=restoredArchive.split(edit.after).join(edit.before);
  }
  need(restoredArchive===oldArchive,"complete original PAX archive step preserved");
  need(B.archive_requested_roots===B.source_files_count+10 &&
    !B.source_files.some(p=>p.path===D.native_contract.path),
    "final archive census and active contract exclusion");
  return {
    schema:"heptatorch.combined57-sub12-wrapper-result.v1",
    status:"PASS_FINITE_SOURCE_TRANSFORMATION_ONLY",
    input_pins:order.map(role=>({role,...pins[role]})),
    outputs:[
      {pin:mapPin,complete_utf8:mapRaw},
      {pin:identity(pins.base_workflow.path,workflow),complete_utf8:workflow}
    ],
    inverse:{
      schema:"heptatorch.combined57-sub12-complete-inverse.v1",
      complete_original_workflow:pins.base_workflow,complete_original_map:pins.base_map,
      inserted_steps:inserted,map_binding_edit_groups:groups,
      map_field_edits:mapFieldLedger,appended_source_rows:added,
      complete_inverse_workflow:identity(pins.base_workflow.path,inverse),
      complete_inverse_map:identity(pins.base_map.path,encode(reverseMap)),
      complete_original_step_proofs:stepProof,
      algorithm:"Remove the three exact inserted step strings in reverse; reverse all three map-binding groups. For JSON, remove the exact appended source suffix and reverse the listed top-level fields, then encode with JSON.stringify(value,null,2)+LF.",
      all_original_57_steps_recovered:true,all_original_source_rows_preserved:true
    },
    summary:{
      before_steps:57,after_steps:60,before_source_files:oldFileCount,
      after_source_files:B.source_files_count,new_physical_source_files:added.length,
      before_archive_roots:M.archive_requested_roots,after_archive_roots:B.archive_requested_roots,
      old_run_scalars:oldRuns.length,new_run_scalars:finalRuns.length,
      max_run_bytes:Math.max(...finalRuns.map(x=>x.bytes)),
      old_population_comparisons:[270,252,32,38,122],
      independent_Sub12_comparisons:24,private_processes:4,
      all_existing_headers_permissions_timeouts_failures_and_archive_preserved:true,
      active_native_contract_in_SOURCE:false,
      actual_CPython:false,actual_bash:false,actual_native:false,actual_Torch:false,
      original_actual_failures_repaired_by_this_wrapper:false
    },
    run_scalar_census:finalRuns,checks,check_count:checks.length
  };
}
