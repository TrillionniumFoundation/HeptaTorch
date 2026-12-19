function generateMain3884StepWordApplicationWorkflow(input,U){
 const need=(x,m)=>{if(!x)throw Error("3884 step32 workflow: "+m);},id=x=>U.identity(x),copy=x=>JSON.parse(JSON.stringify(x));
 need(input.schema==="heptatorch.main3884.step32.workflow-input.v1","fixed complete input");
 const parent=input.native_workflow,app=input.application,C=app.contract,ns=C.native_producer.namespace,appns=C.namespace;
 const before=parent.complete_current_workflow,old=parent.complete_steps;
 need(old.length===15&&before.endsWith(old.join("")),"entire native-only15 source workflow retained");
 need(C.workflow_path===parent.workflow_path&&C.source.sha256==="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6","fixed source and single final workflow");
 need(C.execution_enabled===true&&C.current_runtime_image===null&&C.runtime_qualified===false,"source admission active, runtime qualification pending");
 const q=x=>JSON.stringify(x),step=(name,body)=>"      -\n        name: "+q(name)+"\n"+body;
 const rows=[],changed={};
 function editStep(index,edits){
  const original=old[index];let raw=original;
  for(const e of edits){
   const actual=raw.split(e.before).length-1;
   need(e.before.length>0&&actual===e.count,"exact forward count "+index+" "+e.reason);
   raw=raw.split(e.before).join(e.after);
  }
  let reverse=raw;
  for(const e of [...edits].reverse()){
   need(e.after.length>0&&reverse.split(e.after).length-1===e.count,"exact reverse count "+index+" "+e.reason);
   reverse=reverse.split(e.after).join(e.before);
  }
  need(reverse===original,"complete step reverse "+index);
  const row={old_index:index,complete_before:original,complete_after:raw,before_identity:id(original),after_identity:id(raw),complete_edits:edits,complete_reverse_equal:true};
  rows.push(row);changed[index]=raw;return raw;
 }
 const headBefore=before.slice(0,before.length-old.join("").length);
 let header=headBefore;
 const nameBefore='name: "HIA current3884 complete floating step-word double-cold native build"\n';
 const nameAfter='name: "HIA current3884 double-cold and complete original F32-step16 F64-step16 applications"\n';
 need(header.split(nameBefore).length===2,"exact original header name");
 header=header.replace(nameBefore,nameAfter);
 const sourcePath="      - "+q(input.native_contract.source_namespace+"/**")+"\n";
 need(header.split(sourcePath).length===2,"one complete source trigger path");
 header=header.replace(sourcePath,sourcePath+"      - "+q(appns+"/**")+"\n");
 const checkoutNeedle="            "+input.native_contract.source_namespace+"\n";
 const checkout=editStep(0,[
  {before:'name: "Check out exact3884 source, complete original source qualification and independent controller"',after:'name: "Check out exact3884 source, complete original source qualification, controller and both step applications"',count:1,reason:"complete application producer checkout"},
  {before:checkoutNeedle,after:checkoutNeedle+"            "+appns+"\n",count:1,reason:"new application namespace is fully materialized"}]);
 const pins=copy(parent.complete_source_pins);
 need(JSON.stringify(pins[ns+"/contract.json"])===JSON.stringify(app.complete_native_contract_derivation.before_identity),"parent native contract pin");
 pins[ns+"/contract.json"]=app.complete_native_contract_derivation.after_identity;
 for(const[name,source]of Object.entries(app.files)){
  need(!(appns+"/"+name in pins),"new namespace does not overwrite another source");
  pins[appns+"/"+name]=id(source);
 }
 const ordered=Object.fromEntries(Object.entries(pins).sort(([a],[b])=>a.localeCompare(b)));
 need(Object.keys(ordered).length===228&&Object.keys(C.local_inputs).length===26,"complete201 native and27 application pins");
 const yamlInline = s => s.split("\n").map((line,i)=>i===0?line:"          "+line).join("\n");
 const oldPins=yamlInline("pins = "+JSON.stringify(parent.complete_source_pins,null,2));
 const newPins=yamlInline("pins = "+JSON.stringify(ordered,null,2));
 const nativeLine="assert contract['current_runtime_image'] is None and contract['runtime_qualified'] is False";
 const appChecks=[
 nativeLine,
 "assert contract['step_word_application_entry_pending'] is False",
 "application = json.loads(Path("+q(appns+"/contract.json")+").read_bytes())",
 "assert application['execution_enabled'] is True",
 "assert application['source'] == contract['candidate']",
 "assert application['native_producer']['contract'] == "+JSON.stringify(C.native_producer.contract),
 "assert application['current_runtime_image'] is None and application['runtime_qualified'] is False",
 "assert application['old_image_qualification_inherited'] is False",
 "assert application['expected_populations']['both_images'] == "+JSON.stringify(C.expected_populations.both_images)
 ].map((x,i)=>i===0?x:"          "+x).join("\n");
 const source=editStep(3,[
  {before:oldPins,after:newPins,count:1,reason:"all current whole files including exact updated native contract"},
  {before:nativeLine,after:appChecks,count:1,reason:"source-only application activation and null new image remain explicit"},
  {before:"PASS_COMPLETE_MAIN3884_STEP64_PRODUCTION_PINS",after:"PASS_COMPLETE_MAIN3884_STEP64_NATIVE_AND_ORIGINAL32_PRODUCTION_PINS",count:1,reason:"complete228 pinned production population"}]);
 const checkoutHistorical=step("Check out the fixed complete original F32-step16 and F64-step16 sources and reference transports",
 '        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"\n        with:\n          ref: '+q(C.historical_publication)+'\n          path: ".toolchain/step3884-historical-reference"\n          persist-credentials: false\n          fetch-depth: 1\n          filter: "blob:none"\n          sparse-checkout: |\n'+C.historical_sparse_paths.map(x=>"            "+x+"\n").join(""));
 need(C.historical_publication==="b9fce978e015a616e846d98bddafaba52b2df14b"&&C.historical_sparse_paths.length===4,"fixed independent original checkout");
 const historicalBody=[
 "set -euo pipefail",
 "python3.12 -I -S -B - <<'PY'",
 "import ast, hashlib, json",
 "from pathlib import Path",
 'root = Path(".toolchain/step3884-historical-reference").absolute()',
 "assert root.resolve(strict=True) == root and root.is_dir()",
 "pins = "+JSON.stringify(C.historical_inputs,null,2),
 "for name, pin in pins.items():",
 "    path = root.joinpath(*name.split('/'))",
 "    assert path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), name",
 "    raw = path.read_bytes()",
 "    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin, name",
 "    if name.endswith('.py'):",
 "        ast.parse(raw, filename=name)",
 "        compile(raw, name, 'exec', dont_inherit=True, optimize=0)",
 "assert len(pins) == 135",
 "print(json.dumps({'status':'PASS_COMPLETE_FIXED_ORIGINAL_STEP16X2_SOURCE_PINS','files':len(pins),'archive_restored':False,'Torch_executed':False},sort_keys=True))",
 "PY"
 ].join("\n");
 const historical=step("Verify all135 complete historical source and encoded reference inputs",
 '        id: "historical"\n        run: |\n'+historicalBody.split("\n").map(x=>"          "+x+"\n").join(""));
 const application=step("Run both unchanged original step16 suites on both newly built3884 images and compare every original field",
 '        id: "application"\n        if: "always() && steps.cold.outcome == \'success\' && steps.historical.outcome == \'success\'"\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B '+appns+'/controller.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$RUNNER_TEMP/hia-main3884-step64" --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --historical-root "$GITHUB_WORKSPACE/.toolchain/step3884-historical-reference" --output "$RUNNER_TEMP/hia-main3884-step64/applications/step16x2" --contract-sha256 '+id(app.files["contract.json"]).sha256+'\n');
 const archive=editStep(11,[{before:"--contract-sha256 "+app.complete_native_contract_derivation.before_identity.sha256,
  after:"--contract-sha256 "+app.complete_native_contract_derivation.after_identity.sha256,count:1,reason:"whole native archive exact updated contract"}]);
 const output=[checkout,old[1],old[2],checkoutHistorical,source,historical,...old.slice(4,10),application,old[10],archive,...old.slice(12)];
 need(output.length===18,"one final18-step workflow");
 const mapping={0:0,1:1,2:2,3:4,4:6,5:7,6:8,7:9,8:10,9:11,10:13,11:14,12:15,13:16,14:17};
 const unchanged=[];
 for(const[index,newIndex]of Object.entries(mapping)){
  const i=Number(index);need(output[newIndex]===(changed[i]||old[i]),"complete mapped step "+i);
  if(!Object.prototype.hasOwnProperty.call(changed,i))unchanged.push({old_index:i,new_index:newIndex,identity:id(old[i])});
 }
 need(unchanged.length===12,"all12 other native workflow steps exact");
 for(const row of rows)row.new_index=mapping[row.old_index];
 const final=header+output.join("");
 need(!/^    env:\r?$/m.test(final),"no invalid job-level environment context");
 need(final.includes("timeout-minutes: 360")&&final.includes('continue-on-error: true'),"original job and upload failure behavior");
 need(output.filter(x=>x.includes('if: "always()"')).length===4,"four unchanged always custody/archive/upload/finalize steps");
 need(output[16].includes("steps.upload.outcome == 'failure'")&&!application.includes("continue-on-error"),"one original upload retry; actual application failure propagates");
 for(const name of ["source","linker_source","toolchain","streamed_a","streamed_b","linker_bind","cold"])need(output.filter(x=>x.includes('id: "'+name+'"')).length===1,"all seven original native stages "+name);
 need(output[12]===application&&output[13]===old[10],"applications before final custody without reordering native stages");
 let inverseHeader=header.replace(sourcePath+"      - "+q(appns+"/**")+"\n",sourcePath).replace(nameAfter,nameBefore);
 need(inverseHeader===headBefore,"complete header reverse");
 const inverse=Array(15);for(const[i,j]of Object.entries(mapping))inverse[Number(i)]=rows.find(x=>x.old_index===Number(i))?.complete_before||output[j];
 need(inverseHeader+inverse.join("")===before,"complete final workflow reverse to frozen15-step parent");
 return{schema:"heptatorch.main3884.step32.complete-workflow-source-derivation.v1",workflow_path:C.workflow_path,
  complete_parent_workflow:before,complete_current_workflow:final,before_identity:id(before),after_identity:id(final),
  complete_steps:output,complete_source_pins:ordered,complete_historical_pins:copy(C.historical_inputs),
  complete_step_edits:rows,unchanged_parent_steps:unchanged,
  complete_header_edit:{complete_before:headBefore,complete_after:header,before_identity:id(headBefore),after_identity:id(header),complete_reverse_equal:true},
  complete_new_steps:[{new_index:3,kind:"fixed-original-checkout",complete_after:checkoutHistorical},{new_index:5,kind:"complete-original-source-pins",complete_after:historical},{new_index:12,kind:"original-two16-application",complete_after:application}],
  complete_parent_reverse_equal:true,native_limits_changed:false,original_fixture_or_comparator_changed:false,
  actual_new_native_image:null,workflow_dispatched:false,application_executed:false,Torch_executed:false,
  qualification:"SOURCE_ONLY_COMPLETE_FINAL_WORKFLOW_READY_FOR_ROOT_REVIEW"};
}