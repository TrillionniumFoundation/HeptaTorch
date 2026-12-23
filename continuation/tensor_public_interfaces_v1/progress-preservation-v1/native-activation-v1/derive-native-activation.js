"use strict";
function derivePublic11ProgressNativeActivation(I, B, H) {
  const checks = [];
  function need(ok, name) { if (!ok) throw Error(name); checks.push({name, status:"PASS"}); }
  function same(a,b) { return JSON.stringify(a) === JSON.stringify(b); }
  function ident(raw,pin) { const a=H.identity(raw); return a.blob_sha===pin.blob_sha && a.bytes===pin.bytes && a.sha256===pin.sha256; }
  function read(pin) { const raw=B[pin.blob_sha]; need(typeof raw==="string" && ident(raw,pin),"whole input "+pin.path); return raw; }
  function count(raw,part) { return raw.split(part).length-1; }
  function steps(raw) {
    const rows=Array.from(raw.matchAll(/^      - name: (.+)$/gm),m=>({name:m[1],start:m.index}));
    return {header:raw.slice(0,rows[0].start),rows:rows.map((r,n)=>({name:r.name,body:raw.slice(r.start,n+1<rows.length?rows[n+1].start:raw.length)}))};
  }
  need(I.schema==="heptatorch.public11.progress-native-activation.input.v1","input schema");
  const before=read(I.workflow_before), oldFixtureRaw=read(I.fixture_before);
  const driverRaw=read(I.driver_after), fixtureRaw=read(I.fixture_after), proofRaw=read(I.progress_derivation);
  const oldFixture=JSON.parse(oldFixtureRaw), fixture=JSON.parse(fixtureRaw), proof=JSON.parse(proofRaw);
  need(proof.driver.before===proof.driver.inverse && ident(proof.driver.before,I.driver_before),"original complete driver inverse");
  need(proof.driver.after===driverRaw && same(proof.outputs.driver,I.driver_after),"frozen complete progress driver");
  need(proof.fixture.before===oldFixtureRaw && proof.fixture.inverse===oldFixtureRaw && proof.fixture.after===fixtureRaw,"frozen complete fixture inverse");
  need(same(proof.outputs.fixture,I.fixture_after),"frozen fixture three identities");
  need(proof.unchanged_original_helpers.length===21,"original helper retention evidence");
  need(typeof proof.original_complete_comparison_body==="string" && proof.original_complete_comparison_body.length>0 &&
       proof.driver.before.includes(proof.original_complete_comparison_body) &&
       driverRaw.includes(proof.original_complete_comparison_body),"original complete comparison body retained");
  const expectedFixture=JSON.parse(oldFixtureRaw);
  need(same(expectedFixture.programs.driver,I.driver_before) && same(expectedFixture.files[8],I.driver_before),"two original fixture driver roles");
  expectedFixture.programs.driver=I.driver_after;
  expectedFixture.files[8]=I.driver_after;
  need(same(expectedFixture,fixture),"fixture differs only in two driver roles");
  for(const [key,value] of Object.entries({paired_cases:76,native_only_controls:2,per_child_timeout_seconds:600,
      actual_reference_processes_planned:1,actual_native_Runtime_processes_planned:2,full_comparisons_planned:152,
      complete_empty_Owner_proofs_planned:6})) need(fixture[key]===value,"unchanged fixture "+key);
  need(fixture.files.length===36 && new Set(fixture.files.map(x=>x.path)).size===36,"36 unique fixed inputs");
  need(fixture.schema==="heptatorch.public-interfaces.actual-fixture.v1","unchanged runtime fixture schema");
  need(driverRaw.includes('PREFIX="continuation/tensor_public_interfaces_v1/progress-preservation-v1/"'),"driver reads progress fixture prefix");
  need(/^[\x00-\x7f]*$/.test(before),"workflow byte offsets are ASCII");
  const replacements=[
    {name:"driver path",before:I.driver_before.path,after:I.driver_after.path,count:5},
    {name:"fixture path",before:I.fixture_before.path,after:I.fixture_after.path,count:5},
    {name:"driver SHA256",before:I.driver_before.sha256,after:I.driver_after.sha256,count:2},
    {name:"fixture SHA256",before:I.fixture_before.sha256,after:I.fixture_after.sha256,count:5},
    {name:"archive fixture complete length",before:"len(interface_fixture_raw) == "+I.fixture_before.bytes,
      after:"len(interface_fixture_raw) == "+I.fixture_after.bytes,count:1}
  ];
  let after=before;
  const edits=[];
  for(const rule of replacements) {
    need(count(after,rule.before)===rule.count,"exact population "+rule.name);
    let start=0;
    for(let n=0;n<rule.count;n++) {
      const at=after.indexOf(rule.before,start);
      need(at>=0,"literal "+rule.name+" "+(n+1));
      after=after.slice(0,at)+rule.after+after.slice(at+rule.before.length);
      edits.push({ordinal:edits.length+1,name:rule.name,occurrence:n+1,
        offset_in_current_before_bytes:at,offset_in_current_after_bytes:at,before:rule.before,after:rule.after});
      start=at+rule.after.length;
    }
    need(!after.includes(rule.before),"no stale "+rule.name);
  }
  need(edits.length===18,"18 sequential literal edits");
  let restored=after;
  for(const e of edits.slice().reverse()) {
    need(restored.slice(e.offset_in_current_after_bytes,e.offset_in_current_after_bytes+e.after.length)===e.after,
      "inverse literal "+e.ordinal);
    restored=restored.slice(0,e.offset_in_current_after_bytes)+e.before+restored.slice(e.offset_in_current_after_bytes+e.after.length);
  }
  need(restored===before && ident(restored,I.workflow_before),"complete exact workflow inverse");
  const bs=steps(before),as=steps(after),changed=[];
  need(bs.rows.length===50 && as.rows.length===50,"50 original workflow steps");
  for(let n=0;n<50;n++) {
    need(bs.rows[n].name===as.rows[n].name,"step name "+n);
    if(bs.rows[n].body!==as.rows[n].body) changed.push(n);
    else need(bs.rows[n].body===as.rows[n].body,"unchanged complete step "+n);
  }
  need(same(changed,[6,46,47]),"only source actual archive steps changed");
  const headerExpected=bs.header.split(I.driver_before.path).join(I.driver_after.path).split(I.fixture_before.path).join(I.fixture_after.path);
  need(as.header===headerExpected,"header changes only two exact input triggers");
  const source=as.rows[6].body,actual=as.rows[46].body,archive=as.rows[47].body;
  for(const [name,body,mode] of [["source",source,"source"],["actual",actual,"collect"]]) {
    need(body.includes("python3.12 -I -S -B "+I.driver_after.path+" "+mode+" \\"),"actual CLI "+name);
    need(body.includes(I.driver_after.sha256+"  "+I.driver_after.path) &&
         body.includes(I.fixture_after.sha256+"  "+I.fixture_after.path),"complete PINS "+name);
    need(body.includes("--fixture-sha256 "+I.fixture_after.sha256),"fixed fixture CLI "+name);
  }
  const scriptMarker="          python3.12 -I -S -B - <<'PY'\n";
  need(actual.slice(actual.indexOf(scriptMarker))===bs.rows[46].body.slice(bs.rows[46].body.indexOf(scriptMarker)),
       "all original actual-result assertions byte identical");
  for(const fragment of [
    'report["complete_comparisons"])==152',
    'report["native_only_controls_passed"]==4',
    'report["complete_original_empty_Owner_proofs"]==6',
    'report["complete_retention_errors"]==[]',
    'report["Tensor_methods_simulated"] is False'
  ]) need(actual.includes(fragment),"unchanged strict result "+fragment);
  need(archive.includes('interface_fixture_path = public/"'+I.fixture_after.path+'"') &&
       archive.includes("len(interface_fixture_raw) == "+I.fixture_after.bytes) &&
       archive.includes(I.fixture_after.sha256),"archive exact current fixture");
  need(archive.includes('for pin in interface_fixture["files"]') &&
       archive.includes('requested.append("runner-temp/"+interface_scope.relative_to(runner).as_posix())'),
       "archive preserves whole progress scope and fixed source closure");
  for(const index of [2,5]) need(as.rows[index].body.includes("/continuation/"),"existing whole continuation checkout "+index);
  need(driverRaw.includes("retain_child_progress") && driverRaw.includes("suite-progress.json") &&
       driverRaw.includes("class ProgressRecorder") && driverRaw.includes("class ObservedSuiteAPI"),"frozen progress implementation present");
  return {
    schema:"heptatorch.public11.progress-native-activation.complete-forward-inverse.v1",
    status:"PASS_EXACT_SOURCE_DERIVATION_ONLY",check_count:checks.length,checks,
    inputs:I,output:{path:I.workflow_before.path,...H.identity(after)},
    complete_before:before,complete_after:after,complete_restored:restored,edits,
    unchanged_step_indices:Array.from({length:50},(_,n)=>n).filter(n=>!changed.includes(n)),
    changed_step_indices:changed,
    preserved:{interface_groups:11,paired_per_backend:76,full_comparisons:152,native_only_controls:4,
      complete_empty_Owner_proofs:6,per_child_timeout_seconds:600,total_steps:50,original_complete_steps:47,
      original_suite:fixture.programs.suite,original_native_adapter:fixture.programs.native_adapter,
      driver_and_fixture_modified:false,original_result_assertions_byte_identical:true},
    execution:{hosted_JavaScript_derivation:true,actual_CPython:false,actual_native:false,actual_Torch:false,
      new_workflow_run:false,branch_ref_written:false},
    scope:"Activate the already published progress-only driver and fixture. Original suite, values, Runtime, comparison body, child deadlines, private-reference custody, archive checks, and result gates remain frozen. Existing SOURCE13 evidence is separate; this derivation is not a native qualification."
  };
}
