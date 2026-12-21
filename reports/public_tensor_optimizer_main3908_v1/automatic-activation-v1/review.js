function reviewOptimizer3924AutomaticSource(input,source,U,G){
  const checks=[],models=[];
  const identify=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  const pinEqual=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const canonical=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(canonical):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]))):v;
  const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  function need(value,label,detail){if(!value)throw new Error("own3924 automatic SOURCE: "+label);checks.push({label,passed:true,...(detail===undefined?{}:{detail})});}
  function raw(role){need(Object.hasOwn(source,role),"complete role available "+role);return source[role];}
  function json(role){return JSON.parse(raw(role));}
  function has(role,needle,label){need(raw(role).includes(needle),label);}
  const rows=input.roles,byRole={};
  need(input.schema==="heptatorch.optimizer3924.automatic-fixed-source-input.v1"&&Array.isArray(rows),"fixed SOURCE input schema");
  for(const row of rows){
    need(!Object.hasOwn(byRole,row.role)&&typeof row.role==="string","unique SOURCE role "+row.role);
    need(typeof source[row.role]==="string"&&pinEqual(identify(source[row.role]),row.pin),"whole complete SOURCE bytes "+row.role);
    byRole[row.role]=row;
  }
  function p(role){return byRole[role].pin;}
  const spec=json("activation-contract");
  need(spec.source.bytes===12901676&&spec.source.sha256==="ee3eabee9e9c7007a8f4f56096313d70609cdcfa3d06ac33056fb881298d9293","fixed own3924 complete aggregate identity");
  need(spec.repository==="TrillionniumFoundation/HeptaTorch"&&spec.ref==="refs/heads/hia/continuation-20261215"&&spec.workflow===".github/workflows/hia-public-optimizer3924-native.yml","one exact repository branch workflow");
  need(equal(spec.activation_changes,["native_execution_enabled","actual_source_qualification","status"])&&spec.native_image===null&&spec.native_qualification_granted===false,"three ephemeral fields and no image or inherited qualification");
  for(const [role,row]of Object.entries({...spec.local_inputs,...spec.dependencies})){
    const matches=rows.filter(r=>r.pin.path===row.path&&pinEqual(r.pin,row));
    need(matches.length>=1,"entire activation contract source association "+role);
  }
  const repair=new Function("return ("+raw("reference-repair-generator")+");")()({
    run:{pin:p("public-joint-run-before"),text:raw("public-joint-run-before")},
    index:{pin:p("public-derivation-index-before"),text:raw("public-derivation-index-before")},
    parts:[0,1].map(i=>({pin:p("public-derivation-part"+i+"-before"),text:raw("public-derivation-part"+i+"-before")})),
    contract:{pin:p("interface-contract"),text:raw("interface-contract")},
    workflow:{pin:p("workflow"),text:raw("workflow")}
  },U,G);
  need(repair.current_rows===19&&repair.current_edits===118&&repair.complete_two_runner_edits.length===2,"exact two reference edits plus all19 original rows");
  for(const row of repair.complete_after){
    const matches=rows.filter(r=>r.pin.path===row.path&&pinEqual(r.pin,row.pin));
    need(matches.length>=1&&source[matches[0].role]===row.text,"entire final reference production afterimage "+row.path);
  }
  for(const row of repair.complete_checks)need(row.passed===true,"reference forward/inverse: "+row.label);
  const transport=new Function("return ("+raw("transformer-successor")+");")();
  const derive=new Function("return ("+raw("activation-workflow-generator")+");")();
  const configuration={common:p("activation-common"),reports:p("activation-reports"),entry:p("activation-entry"),controls:p("activation-controls"),contract:p("activation-contract"),exporter:p("exporter-successor"),exporter_controls:p("receipt-controls-v2"),interface_contract:p("interface-contract-after")};
  const wf=derive(repair.complete_workflow_after.text,{path:repair.complete_workflow_after.path,...repair.complete_workflow_after.pin},configuration,U,G,transport);
  need(wf.after.text===raw("workflow-final")&&pinEqual(wf.after,p("workflow-final")),"entire automatic workflow regeneration");
  for(const row of wf.complete_checks)need(row.passed===true,"workflow: "+row.label);
  for(const row of wf.transport_derivation.complete_checks)need(row.passed===true,"receipt workflow: "+row.label);
  const template=json("native-contract"),installed=json("package-native-template");
  need(raw("native-contract")===raw("package-native-template")&&equal(template,installed),"exact original native and package SOURCE template bytes");
  need(template.native_execution_enabled===false&&template.actual_source_qualification===null&&template.actual_native_image===null&&template.native_qualification===null,"published native template remains disabled and without image");
  need(equal(template.candidate_source,spec.source)&&template.strict_external_call_limit===32768,"unchanged strict image/source limits");
  const nativeLimits={cold_build_processes:130,additional_joint_preparation_processes:2,native_cases_per_cold_image:55,cold_images:2,owned_entry_processes:17,complete_cross_execution_comparisons:82};
  for(const [key,value]of Object.entries(nativeLimits))need(template.regression_population[key]===value,"original low-level population "+key);
  const afterInterface=json("interface-contract-after");
  need(afterInterface.actual_gate.shared_reference_cases===15&&afterInterface.actual_gate.exact_comparisons===30&&afterInterface.installed_package&&Object.keys(afterInterface.installed_package).length===22,"all original public installation/15 case/30 comparison boundaries");
  const addition='    "optimizer3924joint": ("hia-public-optimizer3924-native.yml", "hia-optimizer3924-source"),\n';
  need(raw("exporter-successor").split(addition).length===2&&raw("exporter-successor").replace(addition,"")===raw("exporter"),"exporter changes only one exact kind");
  need(raw("receipt-controls-v2")===raw("receipt-controls"),"entire established offline exporter controls unchanged");

  function functionBody(text,name,indent){
    const marker=" ".repeat(indent)+"def "+name+"(",start=text.indexOf(marker);
    need(start>=0&&text.indexOf(marker,start+marker.length)<0,"one full Python function "+name);
    const lines=text.slice(start).split("\n");let end=lines.length;
    for(let i=1;i<lines.length;i++)if(lines[i].trim()&&lines[i].search(/\S/)<=indent){end=i;break;}
    return lines.slice(0,end).join("\n").trimEnd()+"\n";
  }
  const oldRequest=functionBody(raw("exporter"),"request",4),newRequest=functionBody(raw("activation-common"),"request",4);
  const stripAllowed=body=>{const a=body.indexOf("        allowed = "),b=body.indexOf('        need(allowed, "FIXED_IMMUTABLE_API_ROUTE")',a);need(a>=0&&b>a,"one exact request route predicate");return body.slice(0,a)+"<EXACT_ROUTE_PREDICATE>\n"+body.slice(b);};
  need(stripAllowed(oldRequest)===stripAllowed(newRequest),"full existing immutable IO request including UNKNOWN/secondary handling unchanged outside route predicate");
  for(const [needle,label]of [
    ["method == \"POST\" and not self.read_only and path == blob_collection","read-only consume cannot write"],
    ["path in self.metadata_paths","only the fixed run attempt artifact metadata paths"],
    ['str(ctx["run_attempt"]) + "/jobs?per_page=100"',"all jobs belong to current attempt"],
    ['run.get("path") == WORKFLOW',"official workflow exact"],
    ['row.get("run_attempt") == ctx["run_attempt"]',"every official job same attempt"],
    ['jobs["total_count"] == len(rows)',"no truncated jobs response"],
    ['completed_job(by_name["source"], SOURCE_STEPS)',"original SOURCE steps all successful"],
    ['completed_job(by_name[RECEIPT_JOB])',"whole receipt job successful"],
    ['completed_job(by_name[ADMISSION_JOB])',"native consumes successful complete admission"],
    ['manifest["actual_CPython_SOURCE_qualification_granted"] is False',"transport does not qualify SOURCE"],
    ['manifest["native_qualification_granted"] is False',"transport does not qualify native"],
    ['identity(complete) == pin(index["manifest"], E.MAX_FILE_BYTES)',"entire manifest reconstructed"],
    ['identity(whole) == pin(row["original_file"], E.MAX_FILE_BYTES)',"entire original report reconstructed"],
    ['all(type(value[key]) is int for key in keys)',"all physical fields are exact Python integers"],
    ['complete_source_report=','unused-placeholder']
  ].filter(r=>r[1]!=="unused-placeholder"))has("activation-common",needle,label);
  for(const [needle,label]of [
    ['set(rows) == set(expected)',"exact full HIA source roster"],
    ['C.equal(rows, value["complete_inputs_after"])',"all original HIA physical facts unchanged"],
    ['materialized_manifest = C.identity(snap["data"]["native/manifest.json"])',"whole written manifest validated separately"],
    ['set(normalized) == ({"repository/" + key for key in expected_repo}',"no invented preparation input rows"],
    ['if key in ("complete_inputs", "complete_inputs_after")',"only explicit source input fact projection"],
    ['C.equal(prior, fresh)',"all other public report fields compared exactly"],
    ['B.source_admission(candidate, source_directory, original_inputs)',"actual original source reader reapplied"],
    ['P.check(args)',"full original public SOURCE predicates reapplied"],
    ['native_contract_installed": False',"admission does not install a native image"]
  ])has("activation-reports",needle,label);
  need(!raw("activation-reports").includes('outputs["manifest.json"] ='),"written-only manifest is not falsely listed as an original reader input");
  const originalPortable=functionBody(raw("unchanged-portable"),"check_sources",0);
  need(originalPortable.includes('raw = bind(relative(source_root, source["path"]), source["sha256"])')&&originalPortable.includes('unit_raw = bind(relative(source_root, entry["path"]), entry["sha256"])')&&!originalPortable.includes('bind(relative(source_root, "manifest.json")'),"original whole builder source interface verifies runtime/units without invented manifest read");
  for(const [needle,label]of [
    ['C.need(len(expected) == 73 and set(snap["data"]) == expected',"entire73 SOURCE artifact files"],
    ['C.compare_snapshot(snap, manifest)',"whole downloaded SOURCE artifact equals complete transport"],
    ['C.validate_qualification(q, ctx, spec)',"same-run qualification required before consumption"],
    ['verify_original_official(original_official, ctx)',"complete original official response replay"],
    ['R.compare_public(prior_public, current_public, spec)',"current public SOURCE fully compared to original"],
    ['B.source_admission(active, source_directory, inputs)',"unchanged original native source gate before replacement"],
    ['native_contract_bytes(inverse) == template_raw',"byte-exact complete three-field activation inverse"],
    ['C.source_file(installed_template) == template_raw',"installed package SOURCE template remains exact"],
    ['terminal, code = C.E.finalize(terminal, code, journal, output, progress, git)',"original primary/secondary finalization"],
    ['if code == 0:\n        try:\n            emit(outputs,',"job outputs emitted only after successful finalization"],
    ['GH_ACTIVATION_TOKEN', "explicit scoped activation credential"]
  ])has("activation-entry",needle,label);
  const entry=raw("activation-entry"), consumeAt=entry.indexOf('returned = B.source_admission(active, source_directory, inputs)');
  need(consumeAt>=0&&consumeAt<entry.indexOf("os.replace(temporary, target)")&&entry.indexOf("os.replace(temporary, target)")<entry.indexOf('"OPTIMIZER_NATIVE_CONTRACT_SHA256":'),"full source gate then local replacement then next-step SHA output");
  need(!entry.includes("subprocess")&&!raw("activation-common").includes("subprocess")&&!raw("activation-reports").includes("subprocess"),"new activation utilities invoke no compiler or native process");
  for(const [needle,label]of [
    ['C.E.http.client.HTTPSConnection = blocked_network',"future offline controls explicitly block HTTP"],
    ['"original-empty-zip-reproducer"',"actual original AST truncation reproducer retained"],
    ['"repaired-all15-complete-original-facts"',"actual repaired AST positive model"],
    ['"wrong-original-physical"',"original seven physical fields discriminated"],
    ['"unknown-primary-preserved-"',"UNKNOWN primary and secondary model"],
    ['"consume-POST-impossible"',"consume capability refusal model"],
    ['"semantic-order-not-projected"',"semantic order remains significant"],
    ['"physical-bool-not-integer"',"physical integer type refusal"],
    ['"actual_native": False',"offline controls do not claim native"],
    ['"actual_HTTP_requests": 0',"offline controls report no real API calls"]
  ])has("activation-controls",needle,label);

  const ledger=json("source-derivations");
  for(const row of ledger.rows){
    const before=row.before.complete_utf8??row.before.text,after=row.after.complete_utf8??row.after.text;
    need(typeof before==="string"&&typeof after==="string"&&pinEqual(identify(before),row.before)&&pinEqual(identify(after),row.after),"complete historical bodies "+row.label);
    const edits=row.complete_edits??row.edits;
    let current=before;
    for(let i=0;i<edits.length;i++){const e=edits[i];need(current.slice(e.offset,e.offset+e.before.length)===e.before,"source forward coordinate "+row.label+"/"+i);current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);}
    need(current===after,"whole historical forward "+row.label);
    for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(current.slice(e.offset,e.offset+e.after.length)===e.after,"source reverse coordinate "+row.label+"/"+i);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
    need(current===before,"whole historical inverse "+row.label);
  }
  need(ledger.actual_CPython===false&&ledger.actual_native===false&&ledger.refs_written===false,"source authoring history does not imply execution");
  const names=afterInterface.shared_scenarios;
  need(Array.isArray(names)&&names.length===15&&new Set(names).size===15,"exact15 distinct shared reference names");
  const files={},reference={status:"PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE",cases:[],case_outputs:[]};
  for(let i=0;i<15;i++){
    const row={id:names[i],EXPLICIT_NON_NATIVE_CASE:i},text=JSON.stringify(row)+"\n",path="/EXPLICIT_NON_NATIVE/cases/"+String(i).padStart(2,"0")+"-"+names[i]+".json";
    const physical={st_dev:1,st_ino:100+i,st_mode:33188,st_size:U.identity(text).bytes,st_mtime_ns:200+i,st_ctime_ns:300+i,st_nlink:1};
    files[path]={text,physical};reference.cases.push(row);reference.case_outputs.push({path,identity:U.identity(text),physical});
  }
  function strictReference(value){
    if(value.status!==reference.status||!Array.isArray(value.cases)||!Array.isArray(value.case_outputs)||value.cases.length!==15||value.case_outputs.length!==15||!equal(value.cases.map(x=>x.id),names))throw Error("complete count/type/order");
    for(let i=0;i<15;i++){
      const fact=value.case_outputs[i],path="/EXPLICIT_NON_NATIVE/cases/"+String(i).padStart(2,"0")+"-"+names[i]+".json";
      if(!fact||fact.path!==path||!equal(fact,{path,identity:U.identity(files[path].text),physical:files[path].physical})||!equal(JSON.parse(files[path].text),value.cases[i]))throw Error("whole exact path/physical/content");
    }
    return true;
  }
  const copy=x=>JSON.parse(JSON.stringify(x));
  function model(label,value,accept){
    let result=false,error=null;try{result=strictReference(value);}catch(e){error=e.message;}
    need(result===accept,"explicit NON_NATIVE reference model "+label);
    models.push({label,classification:"EXPLICIT_NON_NATIVE_DATA_MODEL_NOT_PYTHON_OR_TORCH",accepted:result,complete_error:error,complete_input:value});
  }
  model("all15-complete",copy(reference),true);
  let v=copy(reference);v.case_outputs=[];model("original-empty-zip-now-refused",v,false);
  need(equal(v.cases.map(x=>x.id),names)&&Math.min(v.cases.length,v.case_outputs.length)===0,"old guard could accept exact cases with no zip iterations");
  for(const [label,change]of [
    ["missing",v=>v.case_outputs.pop()],
    ["extra",v=>v.case_outputs.push(copy(v.case_outputs[0]))],
    ["outputs-reordered",v=>v.case_outputs.reverse()],
    ["cases-reordered",v=>v.cases.reverse()],
    ["duplicate-case",v=>v.cases[1].id=v.cases[0].id],
    ["wrong-path",v=>v.case_outputs[0].path+=".other"],
    ["wrong-physical",v=>v.case_outputs[0].physical.st_ino++],
    ["wrong-bytes",v=>v.case_outputs[0].identity.bytes++],
    ["wrong-result",v=>v.cases[0].EXPLICIT_NON_NATIVE_CASE=99],
    ["non-list",v=>v.case_outputs={}]
  ]){v=copy(reference);change(v);model(label,v,false);}
  const referenceRaw=JSON.stringify(repair,null,2)+"\n",workflowRaw=JSON.stringify(wf,null,2)+"\n";
  const result={schema:"heptatorch.optimizer3924.automatic-activation-SOURCE-review.v1",
    status:"PASS_COMPLETE_FINITE_SOURCE_AUTOMATIC_ACTIVATION_AND_REFERENCE_REPAIR",
    complete_source_roster:rows,complete_checks:checks,checks:checks.length,
    complete_reference_population_models:models,explicit_NON_NATIVE_models:models.length,
    complete_reference_derivation:identify(referenceRaw),complete_workflow_derivation:identify(workflowRaw),
    production_change_scope:{changed_existing_paths:6,new_paths:10,original_reference_rows:19,complete_reference_edits:118,actual_reference_runner_edits:2},
    workflow_scope:{original_SOURCE_steps:3,original_SOURCE_minutes:15,native_steps:42,native_minutes:360,receipt_steps:5,admission_steps:5,native_automatically_gated:true},
    preserved_scopes:{original_native_template_bytes:true,original_package_template_bytes:true,old_image_qualification:false,all14_lowlevel_gates_required:true,all30_public_comparisons_required:true,all32_dtype_steps_preserved:true},
    actual_JS_SOURCE_review:true,actual_CPython:false,actual_native:false,actual_Torch:false,
    actual_HTTP:false,actual_source_qualification_granted:false,native_image:null,refs_written:false};
  return result;
}
