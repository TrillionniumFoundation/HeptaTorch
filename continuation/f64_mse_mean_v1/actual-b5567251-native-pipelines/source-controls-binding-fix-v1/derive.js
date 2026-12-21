async function derive3963ImportsControlBinding(input,readWhole,onCapture,U,G) {
  const checks=[],raws={},reads=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function identity(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
  function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function same(pin,raw){const p=identity(raw);return p.blob_sha===pin.blob_sha&&p.bytes===pin.bytes&&p.sha256===pin.sha256;}
  need(input.schema==="heptatorch.actual3963.import-controls-binding-fix-input.v1","exact finite input schema");
  need(input.parent_head==="b5567251bbc6f07fbdf4f3b246c7f697a5de0b4a","exact failed current head");
  need(input.source_only===true&&input.refs_written===false,"SOURCE only and no refs");
  need(input.inputs.length===20&&new Set(input.inputs.map(r=>r.role)).size===20,"twenty unique bounded input roles");
  for(const row of input.inputs){
    const raw=await readWhole(row.pin,row.role);
    need(typeof raw==="string"&&same(row.pin,raw),"whole exact input "+row.role);
    raws[row.role]=raw;reads.push({role:row.role,pin:row.pin});
  }
  const byRole=Object.fromEntries(input.inputs.map(r=>[r.role,r.pin]));
  const controls=raws.controls,workflow=raws.workflow;
  const match=/^PINS = (.+)$/m.exec(controls);
  need(match!==null,"one complete original PINS declaration");
  const declared=JSON.parse(match[1]),roles=Object.keys(declared);
  need(eq(roles,["before","after","parent_before","parent_after","reports","parent_reports","portable","fixture","public_checker"]),"unchanged nine inputs and order");
  const mismatches=[];
  for(const role of roles){if(!same(declared[role],raws["current_"+role]))mismatches.push(role);}
  need(eq(mismatches,["reports"]),"the one actual stale source identity is reports");
  need(same(declared.reports,raws.historical_reports),"whole preserved historical reports");
  const current=byRole.current_reports;
  need(declared.reports.path===current.path,"same explicit producer path");
  function wholeFunction(raw,name){
    const marker="def "+name+"(";
    need(raw.split(marker).length===2,"one full function "+name);
    const start=raw.indexOf(marker),next=raw.indexOf("\ndef ",start+marker.length);
    return raw.slice(start,next<0?raw.length:next+1);
  }
  const historicalHia=wholeFunction(raws.historical_reports,"hia_report");
  const currentHia=wholeFunction(raws.current_reports,"hia_report");
  need(historicalHia===currentHia,"whole hia_report byte preservation, including strict census");
  const label='"ALL64_REPORTED_CENSUS_ASSOCIATIONS"';
  need(raws.historical_reports.split(label).length===2&&raws.current_reports.split(label).length===2,
       "exactly one unchanged census predicate still selected by actual AST controls");
  const beforePin=JSON.stringify(declared.reports),afterPin=JSON.stringify(current);
  need(controls.split(beforePin).length===2,"one whole stale pin literal");
  const controlOffset=controls.indexOf(beforePin);
  const controlAfter=controls.replace(beforePin,afterPin);
  need(controlAfter.replace(afterPin,beforePin)===controls,"complete control inverse");
  const newDeclared=JSON.parse(/^PINS = (.+)$/m.exec(controlAfter)[1]);
  need(eq(Object.keys(newDeclared),roles),"same nine-role order");
  for(const role of roles)need(same(newDeclared[role],raws["current_"+role]),"new actual source pin bound "+role);
  need(controls.slice(controls.indexOf("\nEDITS = "))===controlAfter.slice(controlAfter.indexOf("\nEDITS = ")),
       "all producer inverses, functions, finite cases, negative predicates and original run unchanged");
  const controlPin={path:byRole.controls.path,...identity(controlAfter)};
  need(workflow.split(byRole.controls.sha256).length===2,"one original workflow controls SHA");
  const workflowOffset=workflow.indexOf(byRole.controls.sha256);
  const workflowAfter=workflow.replace(byRole.controls.sha256,controlPin.sha256);
  need(workflowAfter.replace(controlPin.sha256,byRole.controls.sha256)===workflow,"complete single workflow SHA inverse");
  const workflowPin={path:byRole.workflow.path,...identity(workflowAfter)};
  const scans=[];
  for(const row of input.inputs.filter(r=>r.role.startsWith("scan_"))){
    const raw=raws[row.role];
    need(!raw.includes(byRole.controls.path)&&!raw.includes(byRole.controls.blob_sha)&&!raw.includes(byRole.controls.sha256),
         "no extra control identity dependency in complete "+row.role);
    scans.push({role:row.role,pin:row.pin,whole_control_path_blob_sha_and_sha256_absent:true});
  }
  need(scans.length===8,"eight complete scoped contract/input/workflow dependency scans");
  const rows=[
    {path:controlPin.path,before:byRole.controls,after:controlPin,
     complete_before:controls,complete_after:controlAfter,
     edits:[{ordinal:0,offset_kind:"UTF16_CODE_UNITS",offset:controlOffset,before:beforePin,after:afterPin}]},
    {path:workflowPin.path,before:byRole.workflow,after:workflowPin,
     complete_before:workflow,complete_after:workflowAfter,
     edits:[{ordinal:0,offset_kind:"UTF16_CODE_UNITS",offset:workflowOffset,before:byRole.controls.sha256,after:controlPin.sha256}]}
  ];
  const result={schema:"heptatorch.actual3963.import-controls-binding-fix-result.v1",
    status:"PASS_FINITE_SOURCE_DERIVATION_ONLY",parent_head:input.parent_head,
    actual_failure:input.actual_failure,complete_inputs:reads,production:rows,
    complete_unchanged_hia_report:currentHia,scoped_dependency_scans:scans,
    source_checks:checks.length,complete_source_checks:checks,
    original_failed_run_restarted:false,old_failure_reclassified:false,
    actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false,
    new_controls_require_actual_CPython_CI:true};
  if(onCapture)await onCapture({phase:"complete-result-before-return",complete_result:result});
  return result;
}
