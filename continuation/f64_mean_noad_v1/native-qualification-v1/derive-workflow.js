"use strict";
function deriveF64MeanWorkflow(I,B,H){
  const checks=[];
  function need(ok,name){if(!ok)throw new Error(name);checks.push({name,passed:true});}
  function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256&&a.blob_sha===b.blob_sha;}
  function whole(p){const s=B[p.blob_sha];need(typeof s==="string","complete fixed input present "+p.path);need(same(H.identity(s),p),"complete fixed input identity "+p.path);return s;}
  function one(s,a,b,name){need(a!==b&&s.split(a).length===2,"one exact original span "+name);return s.replace(a,b);}
  function parts(s){const ms=[...s.matchAll(/^      - name:.*$/gm)];return {header:s.slice(0,ms[0].index),steps:ms.map((m,i)=>s.slice(m.index,ms[i+1]?.index??s.length))};}
  need(I.schema==="heptatorch.f64.mean-noad.workflow-derivation-input.v1","workflow derivation input schema");
  const before=whole(I.before),base=parts(before),F=JSON.parse(whole(I.fixture));
  const contract=JSON.parse(whole(I.source_context.contract)),activate=whole(I.source_context.activator);
  const programs={};
  for(const role of ["driver","prepare","build","gate"])programs[role]=whole(I.programs[role]);
  need(base.steps.length===52,"complete original52 steps");
  need(F.files.length===138&&new Set(F.files.map(p=>p.path)).size===138,"138 unique complete fixture files");
  need(F.paired_cases===36&&F.native_only_controls===12&&F.full_comparisons_planned===72
       &&F.actual_native_only_controls_planned===24&&F.complete_empty_Owner_proofs_planned===2,"fixed actual36 plus12 per cold");
  for(const role of ["driver","prepare","build","gate"])need(JSON.stringify(F.programs[role])===JSON.stringify(I.programs[role]),"fixture selected program "+role);
  const name=before.split("\n")[0];
  need(name==="name: "+contract.workflow_name,"complete actual SOURCE workflow name");
  need(activate.includes('GITHUB_WORKFLOW')&&activate.includes('workflow_name')&&activate.includes('GITHUB_JOB'),"original context validator binds name and job");
  need(base.header.includes("  native:\n")&&base.header.includes("MSE4005_SCOPE:")&&base.header.includes("MSE4005_AUX_SCOPE:"),"original native job and SOURCE scopes retained");
  const pathStart=base.header.indexOf("    paths:\n")+"    paths:\n".length;
  const pathEnd=base.header.indexOf("\npermissions:",pathStart);
  need(pathStart>=11&&pathEnd>pathStart,"one complete existing push paths section");
  const oldPaths=base.header.slice(pathStart,pathEnd).trimEnd().split("\n").map(s=>{need(s.startsWith("      - "),"literal trigger path line");return s.slice(8);});
  const newPaths=[...new Set(oldPaths.filter(p=>p!==I.before.path&&!p.includes("/version-seed-alias-native-v1/")&&!p.includes("/version-seed-alias-pressure-v1/"))
      .concat(F.files.map(p=>p.path),I.fixture.path,I.target_path))].sort();
  need(newPaths.every(p=>!p.includes("\n")&&!p.includes("'")&&!p.includes("\"")&&!p.includes("..")),"literal relative trigger paths");
  let header=base.header.slice(0,pathStart)+newPaths.map(p=>"      - "+p).join("\n")+"\n"+base.header.slice(pathEnd);
  header=one(header,"group: hia-permute-gradient-version-native-${{ github.ref }}","group: hia-f64-mean-noad-native-${{ github.ref }}","independent concurrency group");
  need(header.split("\n")[0]===name,"SOURCE name preserved exactly");
  need(header.slice(header.indexOf("\npermissions:")).replace("hia-f64-mean-noad-native-","hia-permute-gradient-version-native-")
      ===base.header.slice(base.header.indexOf("\npermissions:")),"all original permissions job environment and timeout unchanged");
  const changes=[];
  function replaceStep(index,fn){const previous=base.steps[index],source=fn(previous);need(source!==previous,"changed step "+index);changes.push({original_index:index,before:H.identity(previous),after:H.identity(source),complete_before:previous,complete_after:source});return source;}
  function retarget(s){
    s=s.replaceAll("VERSION_PERMUTE_SCOPE","F64_MEAN_SCOPE").replaceAll("hia-permute-gradient-version-","hia-f64-mean-noad-")
      .replaceAll("permute_version_source","f64_mean_source").replaceAll("permute_version_build","f64_mean_build").replaceAll("permute_version_actual","f64_mean_actual");
    for(const role of ["driver","prepare","build","gate"]){
      const old=I.original_programs[role],next=I.programs[role];
      s=s.replaceAll(old.path,next.path).replaceAll(old.sha256,next.sha256);
    }
    return s.replaceAll(I.original_fixture.path,I.fixture.path).replaceAll(I.original_fixture.sha256,I.fixture.sha256);
  }
  const steps=base.steps.slice();
  steps[6]=replaceStep(6,s=>{
    s=one(s,"fixture="+JSON.stringify(I.original_fixture),"fixture="+JSON.stringify(I.fixture),"whole fixture literal");
    s=one(s,'assert len(rows)==len({p["path"] for p in rows})==118','assert len(rows)==len({p["path"] for p in rows})==139',"complete dual-checkout row count");
    return retarget(s);
  });
  steps[15]=replaceStep(15,s=>retarget(one(s,
    "Reconstruct the exact retained-layout and gradient-Version candidate with full original SOURCE guards",
    "Reconstruct the complete F64 mean noAD candidate with full original SOURCE guards","candidate reconstruction name")));
  steps[16]=replaceStep(16,s=>retarget(one(s,
    "Build both new64 object images and prepare the unchanged original Owner probe",
    "Build both complete64 F64 mean images and prepare the unchanged original Owner probe","two cold build name")));
  for(const index of [33,38])steps[index]=replaceStep(index,s=>one(s,
    "VERSION_PERMUTE_SCOPE","F64_MEAN_SCOPE","complete original transport output scope "+index));
  steps[45]=replaceStep(45,s=>{
    s=one(s,"Execute all original27 permute cases on both new cold images and require all54 strict comparisons",
      "Execute all36 F64 mean cases and12 controls per cold and require all72 strict comparisons","actual mean step name");
    const start=s.indexOf('          assert report["status"]=='),end=s.lastIndexOf("          PY\n");
    need(start>0&&end>start,"complete old actual verdict region");
    s=s.slice(0,start)+I.actual_verdict+s.slice(end);
    return retarget(s);
  });
  steps[49]=replaceStep(49,s=>{
    s=one(s,"Archive all permute gradient-Version inputs and actual outputs with original complete PAX readback",
      "Archive complete F64 mean inputs and actual outputs with original complete PAX readback","mean archive name");
    s=one(s,"assert len(interface_fixture_raw) == 55276","assert len(interface_fixture_raw) == "+I.fixture.bytes,"whole archive fixture byte length");
    s=one(s,"all447 original fixed sources and the complete isolated retained-permute source, new64 build, fixture, source copy and actual outputs",
      "all447 original fixed sources and complete isolated F64 mean source, all64 build units, fixture, package copy, all72 comparisons,24 controls,two empty Owner proofs and complete actual outputs","archive custody scope");
    return retarget(s);
  });
  steps[51]=replaceStep(51,s=>retarget(one(s,"name: permute-gradient-version-actual-","name: f64-mean-noad-actual-","actual archive name")));
  const removed=[46,47,48];
  const kept=steps.map((s,i)=>({s,i})).filter(({i})=>!removed.includes(i));
  const source=header+kept.map(({s})=>s).join("");
  need(parts(source).steps.length===49,"49 complete steps in new workflow");
  const unchanged=[];
  for(const {s,i}of kept)if(!changes.some(c=>c.original_index===i)){
    need(s===base.steps[i],"complete prerequisite step unchanged "+i);
    unchanged.push({original_index:i,...H.identity(s),name:s.split("\n")[0].slice(14)});
  }
  need(unchanged.length===41,"41 original steps byte identical");
  need(changes.map(c=>c.original_index).join(",")==="6,15,16,33,38,45,49,51","eight scoped step transformations only");
  need(steps[6].includes("==139")&&steps[6].includes(JSON.stringify(I.fixture)),"139 whole exact dual-checkout input rows");
  for(const index of [6,15,16,33,38,45,49,51])need(!steps[index].includes("VERSION_PERMUTE_SCOPE")&&!steps[index].includes("hia-permute-gradient-version-"),"mean scoped outputs "+index);
  need(steps[45].includes('--build "$F64_MEAN_SCOPE/native"')&&steps[16].includes('--output "$F64_MEAN_SCOPE/native/build"'),"collector parent and real build/result.json align");
  need(steps[16].includes("--child-report result.json")&&steps[16].includes('--gate-output "$F64_MEAN_SCOPE/native/build-gate"'),"original supervised build outputs align");
  need(steps[45].includes("steps.f64_mean_source.outcome == 'success'")&&steps[45].includes("steps.f64_mean_build.outcome == 'success'")&&steps[45].includes("steps.dtype_qualification.outcome == 'success'"),"all real prerequisites for mean actual collection");
  const cli=["--repository","--fixture-sha256","--output","--python","--dtype-package","--dtype-installation","--dtype-qualification","--native-repository","--build","--source","--base-source","--original-native","--active-native-sha256","--source-report"];
  for(const flag of cli)need(steps[45].includes(flag),"complete actual collector flag "+flag);
  for(const role of ["driver","prepare","build","gate"])need(source.includes(I.programs[role].path)&&source.includes(I.programs[role].sha256),"selected complete hashed program "+role);
  need(programs.driver.includes('report["actual_native_paired_cases"]=72')&&programs.driver.includes('report["actual_native_only_controls"]=24')
      &&programs.driver.includes('report["complete_original_empty_Owner_proofs"]=2'),"actual driver emits72/24/2");
  need(steps[45].includes('len(report["complete_comparison_reports"])==2')&&steps[45].includes('len(compared["complete_comparisons"])==36'),"both complete strict comparison reports checked");
  need(steps[45].includes('compared["tolerance_used"] is False')&&steps[45].includes('report["actual_cold_paired_observations_equal"] is True'),"strict original values and two cold observations");
  need(steps[49].includes('for pin in interface_fixture["files"]+')&&steps[49].includes("interface_scope.relative_to(runner)")
      &&steps[49].includes('for pin in config["source_files"]:'),"full fixture plus all447 and single complete output root");
  const tail=base.steps[49].slice(base.steps[49].indexOf("          manifest = helper.pack"));
  need(steps[49].slice(steps[49].indexOf("          manifest = helper.pack"))===tail,"complete original PAX payload mode ownership time link and full archive checks unchanged");
  need(steps[51].includes("if: always()")&&steps[51].includes("if-no-files-found: error")&&steps[51].includes("compression-level: 0"),"complete failed and successful outputs uploaded");
  need(!source.includes("VERSION_PERMUTE_SCOPE"),"all transported source and candidate outputs use declared mean scope");
  for(const index of [33,38])need(steps[index].replace("F64_MEAN_SCOPE","VERSION_PERMUTE_SCOPE")===base.steps[index],"original source transport preserved except output scope "+index);
  need(!source.includes('id: permute_version_')&&!source.includes("PASS_ISOLATED_PERMUTE_GRADIENT_VERSION_ORIGINAL27X2_STRICT_COMPARISON"),"new workflow selected mean verdict only");
  const reversed=kept.map(({s,i})=>({s:changes.find(c=>c.original_index===i)?.complete_before??s,i}));
  for(const i of removed)reversed.push({s:base.steps[i],i});
  reversed.sort((a,b)=>a.i-b.i);
  const restored=base.header+reversed.map(r=>r.s).join("");
  need(restored===before&&same(H.identity(restored),I.before),"complete inverse restores original workflow byte for byte");
  need(source.endsWith("\n"),"complete newline terminated workflow");
  return {schema:"heptatorch.f64.mean-noad.complete-workflow-forward-inverse.v1",
    status:"COMPLETE_SOURCE_WORKFLOW_DERIVED_PENDING_ACTUAL_CI",
    before:I.before,after:{path:I.target_path,...H.identity(source)},
    source_context:I.source_context,fixture:I.fixture,programs:I.programs,
    complete_before_source:before,complete_after_source:source,
    header:{complete_before:base.header,complete_after:header,before:H.identity(base.header),after:H.identity(header)},
    complete_step_transformations:changes,complete_removed_steps:removed.map(i=>({original_index:i,identity:H.identity(base.steps[i]),source:base.steps[i]})),
    complete_unchanged_steps:unchanged,complete_restored:H.identity(restored),complete_trigger_paths:newPaths,
    complete_checks:checks,check_count:checks.length,
    actual_Hosted_JavaScript_literal_replay:true,actual_YAML_runner:false,actual_CPython:false,
    actual_HIA_compilation:false,actual_native:false,actual_Torch:false,qualification_granted:false};
}
