function deriveOptimizerActualQualification(I, readWhole, H) {
  const checks=[], reads={};
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function canonical(v){return Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;}
  function same(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
  function pin(raw,p){const h=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>h[k]===p[k]),"complete three identities "+p.path);return h;}
  function read(p){const raw=readWhole(p);pin(raw,p);reads[p.path]=p;return raw;}
  function functions(raw){const ms=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];return Object.fromEntries(ms.map((m,n)=>[m[1],raw.slice(m.index,n+1<ms.length?ms[n+1].index:raw.indexOf("if __name__",m.index)>0?raw.indexOf("if __name__",m.index):raw.length)]));}
  function steps(raw){const ms=[...raw.matchAll(/^      - name: (.*)$/gm)];return ms.map((m,n)=>({index:n+1,name:m[1],raw:raw.slice(m.index,n+1<ms.length?ms[n+1].index:raw.length)}));}
  function apply(before,edits,label){
    let raw=before;
    for(const [n,e] of edits.entries()){
      need(e.before.length>0&&e.after.length>0,label+" nonempty literal "+n);
      const at=raw.indexOf(e.before);
      need(at>=0&&raw.indexOf(e.before,at+1)<0,label+" one complete original literal "+n);
      need(H.utf8(raw.slice(0,at)).length===e.offset_in_current_before_bytes,label+" sequential byte offset "+n);
      raw=raw.slice(0,at)+e.after+raw.slice(at+e.before.length);
    }
    const after=raw;
    for(const [n,e] of [...edits].reverse().entries()){
      const at=raw.indexOf(e.after);
      need(at>=0&&raw.indexOf(e.after,at+1)<0,label+" one complete inverse literal "+n);
      need(H.utf8(raw.slice(0,at)).length===e.offset_in_current_before_bytes,label+" inverse byte offset "+n);
      raw=raw.slice(0,at)+e.before+raw.slice(at+e.after.length);
    }
    need(raw===before,label+" whole original byte inverse");
    return {complete_before:before,complete_after:after,complete_restored:raw,literal_edits:edits,
      before_identity:H.identity(before),after_identity:H.identity(after),restored_identity:H.identity(raw)};
  }
  need(I.schema==="heptatorch.optimizer.typed-load.actual-qualification-construction-input.v1","fixed input schema");
  const d=apply(read(I.driver.before),I.driver.edits,"driver");pin(d.complete_after,I.driver.after);
  need(read(I.driver.after)===d.complete_after,"actual immutable complete driver");
  const oldF=functions(d.complete_before),newF=functions(d.complete_after);
  for(const name of I.driver.unchanged_original_functions)need(oldF[name]===newF[name],"whole original function "+name);
  need(oldF.child.replace("def child(","def reference_child(")===newF.reference_child,"complete original private reference child body");
  const w=apply(read(I.workflow.before),I.workflow.edits,"workflow");pin(w.complete_after,I.workflow.after);
  need(read(I.workflow.after)===w.complete_after,"actual immutable complete workflow");
  const oldS=steps(w.complete_before),newS=steps(w.complete_after);
  need(oldS.length===50&&newS.length===50,"same complete50 workflow steps");
  for(const n of I.workflow.unchanged_steps)need(oldS[n-1].raw===newS[n-1].raw,"whole original workflow step "+n);
  need(I.workflow.unchanged_steps.length===46,"exact46 unchanged workflow steps");
  const archive=apply(oldS[47].raw,I.workflow.archive_edits,"archive");
  need(archive.complete_after===newS[47].raw,"archive only seven exact scope and identity substitutions");
  const fixtureRaw=read(I.fixture),F=JSON.parse(fixtureRaw);
  need(F.schema==="heptatorch.optimizer.typed-load.actual-input.v1","actual input schema");
  need(F.program.path===I.driver.after.path&&["blob_sha","bytes","sha256"].every(k=>F.program[k]===I.driver.after[k]),"exact actual program binding");
  need(F.source_files===61&&F.files.length===61&&new Set(F.files.map(p=>p.path)).size===61,"complete61 unique actual inputs");
  for(const p of F.files)read(p);
  need(F.files.filter(p=>p.path.endsWith(".py")).length===46,"all46 actual Python sources compiled by source gate");
  for(const [role,p] of Object.entries(F.roles))need(same(F.files.find(x=>x.path===p.path),p),"complete actual module role "+role);
  need(F.population==="optimizer"&&F.population_count===30&&F.expected_case_names.length===30,"unchanged original optimizer30");
  need(F.native_processes===2&&F.reference_processes===1&&F.supervisor_timeout_seconds===600,"two native and one private reference original600s");
  need(F.native_Owners_per_process===4&&F.original_exact_comparisons_planned===90,"eight original Tensor Owners and90 unchanged comparisons");
  need(F.original_comparator_modified===false&&F.address_normalization===false&&F.original_scenarios_modified===false&&F.original_names_guard_modified===false,"all original semantic guards retained");
  need(F.canonical_installation_modified===false&&F.candidate_installation_admitted===false&&F.full_Optimizer_qualified===false,"candidate declares no qualification");
  need(F.source_controls.count===35&&F.original_private_boundary_SOURCE_controls===32,"real SOURCE35 plus original boundary32");
  const ci=JSON.parse(read(F.source_controls.input));
  need(same(ci.program,F.source_controls.program)&&same(ci.expected_case_names,F.source_controls.expected_case_names),"whole frozen SOURCE35 interface");
  const pathBlock=w.complete_after.slice(w.complete_after.indexOf("    paths:\n"),w.complete_after.indexOf("  workflow_dispatch:"));
  const actualPaths=[...pathBlock.matchAll(/^      - (.+)$/gm)].map(m=>m[1]);
  need(same(actualPaths,I.workflow.triggers)&&new Set(actualPaths).size===actualPaths.length,"exact complete trigger paths without globs");
  for(const p of [...F.files,I.fixture,I.workflow.after])need(actualPaths.includes(p.path),"actual input trigger "+p.path);
  need(w.complete_after.startsWith("name: Unified4005 F64 MSE scalar view44 native\n"),"strict original activation display name");
  need(w.complete_after.includes("  native:\n")&&w.complete_after.includes("    timeout-minutes: 360\n"),"original native job and360minute bound");
  for(const index of [6,46]) {
    const s=newS[index].raw;
    need(s.includes(F.program.sha256+"  "+F.program.path)&&s.includes(I.fixture.sha256+"  "+I.fixture.path),"both complete entry sha gates "+index);
    need(s.includes("--input-sha256 "+I.fixture.sha256)&&s.includes("--input \"$GITHUB_WORKSPACE/.frontend/"+I.fixture.path+"\""),"exact CLI input "+index);
    need(s.includes("set -euo pipefail")&&s.includes("2>&1 | tee"),"unmasked exit and full console "+index);
  }
  need(newS[46].raw.includes('--installation "$MSE4005_PUBLIC_SCOPE/installation/installation.json"'),"unchanged real installation report");
  need(newS[47].raw.includes("if: always()")&&newS[48].raw.includes("if: always()")&&newS[49].raw.includes("if: always()"),"all original archives remain unconditional");
  return {schema:"heptatorch.optimizer.typed-load.actual-qualification-construction-return.v1",
    status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",checks:checks.length,complete_checks:checks,
    complete_reads:reads,driver:d,workflow:w,archive,complete_input:fixtureRaw,
    fixture_identity:H.identity(fixtureRaw),actual_CPython:false,actual_native:false,actual_Torch:false,
    canonical_installation_modified:false,full_Optimizer_qualified:false};
}
