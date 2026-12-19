function repairAdamNativeRosterInterface(I,U) {
 const checks=[],need=(ok,label)=>{if(!ok)throw new Error(label);checks.push({label,pass:true});};
 const id=s=>U.identity(s),dump=o=>JSON.stringify(o,null,2)+"\n";
 const clone=o=>JSON.parse(JSON.stringify(o));
 const stable=o=>Array.isArray(o)?o.map(stable):o&&typeof o==="object"?Object.fromEntries(Object.keys(o).sort().map(k=>[k,stable(o[k])])):o;
 const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 const N="tools/current_runtime/main3777_adam_order_native_v1",A="tests/main3777_adam_order_public16_v1",W=".github/workflows/hia-main3777-adam-order-native16.yml";
 const ledger=[];
 function edit(path,s,before,after,label,count=1) {
  const positions=[];let at=-1;while((at=s.indexOf(before,at+1))>=0)positions.push(at);
  need(before.length>0 && positions.length===count && !s.includes(after),label+" exact original occurrences");
  let t=s;for(let k=positions.length-1;k>=0;k--)t=t.slice(0,positions[k])+after+t.slice(positions[k]+before.length);
  need(t.split(after).join(before)===s,label+" entire global inverse");
  let reverse=t;for(let k=positions.length-1;k>=0;k--){const target=positions[k]+k*(after.length-before.length);need(reverse.slice(target,target+after.length)===after,label+" current coordinate");reverse=reverse.slice(0,target)+before+reverse.slice(target+after.length);}
  need(reverse===s,label+" entire coordinate inverse");ledger.push({path,label,positions,before,after,before_source:id(s),after_source:id(t)});return t;
 }
 need(eq(id(I.source),{bytes:37993,sha256:"be86d4e9a318545e84b066e2e07016a9fd92041818c2ed5633dbf6701cf6fd43"}),"exact previously frozen source.py");
 const nc=JSON.parse(I.native_contract),ac=JSON.parse(I.application_contract),p=JSON.parse(I.current_plan),old=JSON.parse(I.parent_plan),cfg=JSON.parse(I.source_contract),hosted=JSON.parse(I.hosted_report);
 need(dump(nc)===I.native_contract&&dump(ac)===I.application_contract,"original exact contract serialization");
 need(eq(id(I.source_contract),nc.repository_inputs[nc.source_composition_contract_path]),"whole fixed composition contract");
 need(eq(id(I.parent_plan),nc.repository_inputs[nc.ancestor_plan_path]),"whole fixed parent ABI plan");
 need(eq(id(I.current_plan),nc.repository_inputs[nc.source_plan_path]),"whole fixed current ABI plan");
 need(eq(id(I.hosted_report),{bytes:cfg.complete_composition_report.bytes,sha256:cfg.complete_composition_report.sha256}),"whole hosted composition report");
 need(eq(id(I.producer),{bytes:34956,sha256:"5485cdf23728f22d8159b82daa6403c4b771cbf0172c18f76c317d1409252de9"}),"whole actual producer source");
 need(I.producer.includes('expected_units.append(dict(name=entry["name"], path=entry["path"], source=expected, changed=ordinal == 39))')
   && I.producer.includes('complete_topological_function_order=current_topology, complete_unit_roster=expected_units,')
   && I.producer.includes('need(actual == wanted, "all full original unit ABI and cost fields " + entry["name"])'),"actual simplified composition and separate complete ABI outputs");
 need(p.unit_roster.length===63&&old.unit_roster.length===63&&hosted.complete_unit_roster.length===63,"all63 whole ordered records");
 need(eq(p.unit_roster[39],cfg.current_unit_group38)&&eq(old.unit_roster[39],cfg.original_unit_group38),"complete parent/current group38 ABI rows");
 const expected=p.unit_roster.map((row,ordinal)=>({name:row.name,path:row.path,source:row.source,changed:ordinal===39}));
 const changed=[];
 for(let j=0;j<63;j++){
  const a=p.unit_roster[j],b=old.unit_roster[j],h=hosted.complete_unit_roster[j];
  need(eq(Object.keys(a).sort(),["name","path","source","functions","signatures","blocks","instructions","exports","imports","complete_defined_function_order"].sort()),"all ten ABI fields retained "+j);
  need(eq(Object.keys(h).sort(),["name","path","source","changed"].sort()),"all four composition fields retained "+j);
  need(!eq(h,a),"original erroneous full-row equality is false "+j);
  need(eq(h,expected[j]),"whole actual-compatible projection "+j);
  need(a.name===b.name&&a.path===b.path,"exact parent/current unit order "+j);
  if(!eq(a,b))changed.push(j);
 }
 need(eq(changed,[39])&&cfg.changed_unit==="main_saved6_3777_v1_38","only original ordinal39/group38 changed");
 need(eq(Object.keys(p.unit_roster[39]).filter(k=>!eq(p.unit_roster[39][k],old.unit_roster[39][k])).sort(),["instructions","source"]),"all group38 ABIs/imports/exports/blocks preserved");
 need(p.unit_roster[39].source.bytes===old.unit_roster[39].source.bytes+168&&p.unit_roster[39].instructions===old.unit_roster[39].instructions+2,"exact whole affected source and instruction deltas");
 const block='    need(report["complete_body_checks"] == hosted["complete_body_checks"]\n';
 const inserted='    parent_plan_path = contract["ancestor_plan_path"]\n'+
 '    parent_plan = decode(inputs.read(common.relative(common.ROOT, parent_plan_path),\n'+
 '                                     contract["repository_inputs"][parent_plan_path]))\n'+
 '    need(parent_plan["source"] == contract["parent_source"]\n'+
 '         and len(plan["unit_roster"]) == len(parent_plan["unit_roster"]) == 63\n'+
 '         and cfg["changed_unit"] == cfg["original_unit_group38"]["name"] ==\n'+
 '             cfg["current_unit_group38"]["name"] == "main_saved6_3777_v1_38"\n'+
 '         and cfg["original_unit_group38"] == parent_plan["unit_roster"][39]\n'+
 '         and [ordinal for ordinal, (previous, current) in enumerate(\n'+
 '             zip(parent_plan["unit_roster"], plan["unit_roster"])) if previous != current] == [39],\n'+
 '         "complete fixed parent/current63 ABI records differ only at original ordinal39")\n'+
 '    expected_units = [dict(name=row["name"], path=row["path"], source=row["source"], changed=ordinal == 39)\n'+
 '                      for ordinal, row in enumerate(plan["unit_roster"])]\n';
 let source=edit(N+"/source.py",I.source,block,inserted+block,"bind complete parent/current roster before four-field projection");
 source=edit(N+"/source.py",source,
 '         and report["complete_unit_roster"] == hosted["complete_unit_roster"] == plan["unit_roster"]\n',
 '         and report["complete_unit_roster"] == hosted["complete_unit_roster"] == expected_units\n',
 "compare both complete composition summaries to exact producer projection");
 for(const fragment of [
  'and cfg["current_unit_group38"] == plan["unit_roster"][39]',
  'and literal_partition["complete_unit_roster"] == plan["unit_roster"]',
  'all_frozen_unit_identities_and_ABIs_reparsed',
  'all original ancestor, focused source, exact63-unit and SSA gates',
  'entire unchanged independent portable check_sources; old tools were not executed'])
  need(source.includes(fragment)&&I.source.includes(fragment),"original full ABI/source gate preserved: "+fragment);
 const native=clone(nc);native.local_inputs["source.py"]=id(source);
 const nativeRaw=dump(native),app=clone(ac);
 app.native_contract=id(nativeRaw);app.native_producer_files[N+"/source.py"]=id(source);app.native_producer_files[N+"/contract.json"]=id(nativeRaw);
 const appRaw=dump(app);
 let workflow=I.workflow;
 for(const[path,b,a]of[[N+"/source.py",id(I.source),id(source)],[N+"/contract.json",id(I.native_contract),id(nativeRaw)],[A+"/contract.json",id(I.application_contract),id(appRaw)]]){
  const fragment=(p,q)=>JSON.stringify(p)+': {\n              "bytes": '+q.bytes+',\n              "sha256": '+JSON.stringify(q.sha256)+'\n            }';
  workflow=edit(W,workflow,fragment(path,b),fragment(path,a),"complete workflow input pin "+path);
 }
 workflow=edit(W,workflow,"--contract-sha256 "+id(I.native_contract).sha256,"--contract-sha256 "+id(nativeRaw).sha256,"native archive exact contract CLI",1);
 workflow=edit(W,workflow,"--contract-sha256 "+id(I.application_contract).sha256,"--contract-sha256 "+id(appRaw).sha256,"application controller/archive exact contract CLI",2);
 need(workflow.includes('    if: "false"\n')&&native.native_execution_enabled===false&&app.execution_enabled===false,"disabled workflow and both contracts retained");
 need(native.actual_source_preflight===null&&app.actual_source_preflight===null&&native.actual_runtime_native_identity===null&&app.actual_runtime_image===null,"no premature actual preflight/native activation");
 const files={[N+"/source.py"]:source,[N+"/contract.json"]:nativeRaw,[A+"/contract.json"]:appRaw,[W]:workflow};
 const contractEdits=[
 {path:N+"/contract.json",field:["local_inputs","source.py"],before:nc.local_inputs["source.py"],after:native.local_inputs["source.py"]},
 {path:A+"/contract.json",field:["native_contract"],before:ac.native_contract,after:app.native_contract},
 {path:A+"/contract.json",field:["native_producer_files",N+"/source.py"],before:ac.native_producer_files[N+"/source.py"],after:app.native_producer_files[N+"/source.py"]},
 {path:A+"/contract.json",field:["native_producer_files",N+"/contract.json"],before:ac.native_producer_files[N+"/contract.json"],after:app.native_producer_files[N+"/contract.json"]}];
 for(const[path,original,current]of[[N+"/contract.json",nc,native],[A+"/contract.json",ac,app]]){
  const back=clone(current);for(const e of contractEdits.filter(e=>e.path===path)){let x=back;for(const k of e.field.slice(0,-1))x=x[k];need(eq(x[e.field.at(-1)],e.after),"new contract field "+e.field.join("/"));x[e.field.at(-1)]=e.before;}
  need(dump(back)===(path===N+"/contract.json"?I.native_contract:I.application_contract),"entire contract inverse "+path);
 }
 const result={schema:"heptatorch.adam-native16.composition-roster-interface-correction.v1",status:"PASS_MINIMAL_SOURCE_INTERFACE_CORRECTION_ONLY",
  original_draft_preserved:true,original_source_only_review_pass_is_not_runtime_pass:true,old_shape_rejection_proven:true,
  old_shape_rejection_observed_in_native:false,checks:checks.length,complete_checks:checks,
  old_full_plan_roster_identity:id(JSON.stringify(p.unit_roster)+"\n"),complete_expected_composition_rows:expected,
  complete_changed_unit_ordinals:changed,original_complete_ABI_gates_unchanged:true,source_edits:ledger.filter(x=>x.path===N+"/source.py"),
  complete_text_edits:ledger,complete_contract_edits:contractEdits,complete_output_pins:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,id(s)])),
  unchanged_production_files:38,changed_production_files:4,Python_executed:false,native_executed:false,Torch_executed:false,
  activation_enabled:false,qualification:"HOLD"};
 return {files,report:result};
}