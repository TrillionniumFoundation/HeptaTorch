function assemble3884OriginalAdam16(I,U){
 const checks=[],ledgers=[];
 function need(x,m){if(!x)throw Error(m);checks.push({label:m,ok:true});}
 const clone=x=>JSON.parse(JSON.stringify(x)),enc=x=>JSON.stringify(x,null,2)+"\n",id=s=>U.identity(s);
 function count(s,a){return s.split(a).length-1;}
 function derive(name,before,pairs){
  let current=before;const edits=[];
  for(const [a,b,n=1] of pairs){
   need(typeof a==="string"&&a.length&&typeof b==="string"&&b.length&&a!==b,"nonempty distinct edit "+name);
   need(count(current,a)===n,"exact forward occurrence "+name+" "+JSON.stringify(a.slice(0,160))+" actual="+count(current,a));
   const positions=[];let at=0;while((at=current.indexOf(a,at))>=0){positions.push(at);at+=a.length;}
   const prior=current;current=current.split(a).join(b);
   edits.push({before:a,after:b,occurrences:n,positions,byte_offsets:positions.map(p=>U.utf8(prior.slice(0,p)).length),before_source:id(prior),after_source:id(current)});
  }
  let global=current,coordinate=current;
  for(const e of [...edits].reverse()){
   need(count(global,e.after)===e.occurrences,"exact global inverse occurrence "+name);
   global=global.split(e.after).join(e.before);
   for(const p of [...e.positions].reverse()){
    const adjusted=p;
    need(coordinate.slice(adjusted,adjusted+e.after.length)===e.after,"complete coordinate inverse context "+name);
    coordinate=coordinate.slice(0,adjusted)+e.before+coordinate.slice(adjusted+e.after.length);
   }
  }
  need(global===before&&coordinate===before,"complete two inverses "+name);
  const row={name,before_identity:id(before),after_identity:id(current),complete_before:before,complete_after:current,edits};
  ledgers.push(row);return current;
 }
 // Multiple-occurrence coordinate edits require new offsets, so use complete unique contexts in this derivation.
 const oldC=JSON.parse(I.old_contract),baseC=JSON.parse(I.current_contract),nativeC=JSON.parse(I.native_contract),source=baseC.source;
 need(source.sha256==="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"&&source.bytes===12706504,"exact published3884 source");
 need(nativeC.candidate.sha256===source.sha256&&nativeC.functions===3884&&nativeC.units===63,"whole current native source/units");
 need(JSON.stringify(baseC.comparison)===JSON.stringify(oldC.comparison),"identical original exact numerical policy");
 for(const [n,p] of Object.entries(oldC.files))need(JSON.stringify(id(I.old_files[n]))===JSON.stringify(p),"whole original16 source "+n);
 for(const [n,p] of Object.entries(baseC.local_inputs))need(JSON.stringify(id(I.current_files[n]))===JSON.stringify(p),"whole original32 source "+n);
 const ns="tests/main3884_step64_public16x2_v1",sub=ns+"/original16",nn="tools/current_runtime/main3884_step64_native_v1";
 const files={};for(const [n,r]of Object.entries(I.current_files))files[n]=r;
 const of={...I.old_files};
 of["build_admission.py"]=derive("original16/build_admission.py",of["build_admission.py"],[
 ['SOURCE = dict(bytes=12195074,sha256="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53")','SOURCE = dict(bytes=12706504,sha256="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6")'],
 ['NAMESPACE = "tools/current_runtime/main3777_adam_order_native_v1"','NAMESPACE = "'+nn+'"'],
 ['COMMON = {"bytes":6162,"sha256":"96c205a4f429e899aaa443382268402545cab978417b2686e16abcc0a4d70465"}','COMMON = '+JSON.stringify(nativeC.local_inputs["common.py"])],
 ['contract["functions"]==3777','contract["functions"]==3884'],
 ['actual["functions"]==3777','actual["functions"]==3884'],
 ['PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY','PASS_COMPLETE_MAIN3884_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY'],
 ['PASS_EXACT_MAIN3777_ADAM_ORDER_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY','PASS_EXACT_MAIN3884_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY'],
 ['heptatorch.main3777-adam-order.same-workspace-cold-binding.v1','heptatorch.main3884-original-adam16.same-workspace-cold-binding.v1']
 ]);
 const bpin=id(of["build_admission.py"]),oldBinding='BINDING={"bytes":13308,"sha256":"3f2a34d73fabcbb436594ab67ef9bdae623036e9c45fbbdc145592bff0d64fbe"}';
 of["native.py"]=derive("original16/native.py",of["native.py"],[
 ["SOURCE={'bytes':12195074,'sha256':'c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53'}","SOURCE={'bytes':12706504,'sha256':'d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6'}"],
 ["schema='heptatorch.main3777-adam-order.public16-native-observation.v1'","schema='heptatorch.main3884-original-adam16.public16-native-observation.v1'"],
 ["build_report_kind='current3777_run_and_complete63_cold'","build_report_kind='current3884_run_and_complete63_cold'"]
 ]);
 of["controller.py"]=derive("original16/controller.py",of["controller.py"],[
 ['"""Run the entire original Adam16 population separately on both current cold images."""','"""Run the unchanged original Adam16 population on the same two current3884 cold images."""'],
 ['ROOT=HERE.parents[1]','ROOT=HERE.parents[2]'],
 [oldBinding,"BINDING="+JSON.stringify(bpin)],
 ['    need(producer==ROOT and not output.exists() and output.parent.resolve(strict=True)==output.parent\n         and not output.is_relative_to(producer) and not output.is_relative_to(gate)\n         and not gate.is_relative_to(output),"fresh separate current application output")',
  '    need(producer==ROOT and HERE==producer/"'+sub+'" and not output.exists()\n         and output.parent.resolve(strict=True)==output.parent and not output.is_relative_to(producer)\n         and output==gate/"applications/step16x2/original-adam16",\n         "one fresh original16 output below the existing current3884 application archive")'],
 ['schema="heptatorch.main3777-adam-order.actual-double-cold-public16.v1"','schema="heptatorch.main3884-original-adam16.actual-double-cold-public16.v1"']
 ]);
 of["archive.py"]=derive("original16/archive.py",of["archive.py"],[
 [oldBinding,"BINDING="+JSON.stringify(bpin)],
 ['schema="heptatorch.main3777-adam-order.complete-application-archive.v1"','schema="heptatorch.main3884-original-adam16.complete-application-archive.v1"']
 ]);
 const oldReadme=of["README.md"];
 of["README.md"]=derive("original16/README.md",oldReadme,[[oldReadme,
 "# Original Adam16 on current3884\n\nThis subprofile preserves the entire original 16 F32-parameter cases, public wire, resource runner, complete saved-frame reader, exact comparator and seven complete historical fixed-Torch reports from a7a029babf953cef2336aef795b95ece3a129156. The original c55d failure is not changed. The reference remains 2,234,928 bytes / afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1, and it is not reexecuted.\n\nThe original cold reader changes only its fixed source/namespace/common identity, function count, phase status and schema bindings to the existing3884 producer. All source/ABI/63-unit/130-product/128-child/8-tool-child/physical predicates remain. Native observation, all field comparisons, numerical tolerances, signed-zero checks, cleanup and process budgets are unchanged. The full native observe body is exact; the original complete comparator and wire are exact files. Legacy schema labels inside the unchanged comparator/resource report are preserved and are bounded by the returned exact3884 source and current image identities.\n\nThe existing outer controller calls this subcontroller in process, preserving its complete official outer environment. Each original native/reader child still uses the original supervisor and timeouts. The original inner context bridge remains: its complete outer context is carried in the manifest-pinned production binding and matched to the full current run/cold identities. This does not substitute ambient environment for the stored proof.\n\nEvery side runs all16 cases and saves failures independently. The original mode-preserving archive always runs once an original run record exists, and the entire subprofile and archive remain beneath the current3884 application tree. Source preparation is not new native or numerical qualification.\n"]]);
 const subC=clone(oldC);
 subC.schema="heptatorch.main3884-original-adam16.complete-application-contract.v1";
 subC.namespace=sub;subC.native_namespace=nn;subC.source=clone(source);
 subC.source_publication=nativeC.source_publication_commit;
 subC.source_preflight_publication=nativeC.source_preflight_actual_receipt.publication;
 subC.native_contract=id(I.native_contract);subC.actual_source_preflight=clone(nativeC.source_preflight_actual_receipt);
 subC.actual_runtime_image=null;subC.native_producer_files={};
 for(const [n,p]of Object.entries(nativeC.local_inputs))subC.native_producer_files[nn+"/"+n]=clone(p);
 subC.native_producer_files[nn+"/contract.json"]=id(I.native_contract);
 subC.files={};for(const n of Object.keys(oldC.files))subC.files[n]=id(of[n]);
 subC.workflow_path=nativeC.workflow_path;subC.qualification="ORIGINAL16_SOURCE_READY_NEW_CURRENT3884_OBSERVATIONS_PENDING";
 subC.original_profile_publication="a7a029babf953cef2336aef795b95ece3a129156";
 subC.original_profile_contract=id(I.old_contract);
 subC.current_HIA_source_changed=false;subC.original_c55d_failure_reclassified=false;
 const subContract=enc(subC);
 for(const [n,r]of Object.entries(of))files["original16/"+n]=r;
 files["original16/contract.json"]=subContract;
 files["original16_source.py"]=I.source_helper;
 const hook=I.hook;
 const controllerPairs=[
 ['        report["expected_populations"]=c["expected_populations"]',
  '        report["expected_original_step32_populations"]=c["expected_populations"]\n        report["expected_populations"]=c["combined_expected_populations"]'],
 ['"""Run both original F32/F64 step16 suites on both current3884 cold images and retain every outcome."""','"""Run the original32 F64-parameter and original16 F32-parameter cases on both current3884 images."""'],
 ['schema="heptatorch.step3884.actual-double-cold-float-step32.v1"','schema="heptatorch.step3884.actual-double-cold-original48.v1"'],
 ['        B=G.module(HERE/"build_admission.py","step3884_final_whole_cold_rebind",c["local_inputs"]["build_admission.py"])',hook+'        B=G.module(HERE/"build_admission.py","step3884_final_whole_cold_rebind",c["local_inputs"]["build_admission.py"])'],
 ['        complete=len(successes)==4 and all(x["status"]=="PASS_COMPLETE_CURRENT_IMAGE_PUBLIC_SCOPE" for x in successes)',
  '        complete=(len(successes)==4 and all(x["status"]=="PASS_COMPLETE_CURRENT_IMAGE_PUBLIC_SCOPE" for x in successes)\n                  and report["original_adam16"]["status"]=="PASS_ORIGINAL_ADAM16_CURRENT_PAIR")'],
 ['            report.update(status="PASS_CURRENT3884_ORIGINAL_F32STEP16_AND_F64STEP16_ON_BOTH_COLD_IMAGES",',
  '            report["actual_original_step32_populations"]=dict(totals)\n            original16_counts=report["original_adam16"]["actual_counts"]\n            totals={key:totals[key]+original16_counts[key] for key in totals}\n            G.need(totals==c["combined_expected_populations"]["both_images"],"all original48 cases on both current images")\n            report.update(status="PASS_CURRENT3884_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES",']
 ];
 files["controller.py"]=derive("controller.py",files["controller.py"],controllerPairs);
 const sourcePairs=[
 ['        for row in provenance["complete_derived_files"]:\n            actual=inputs.read(HERE/row["name"]).decode("utf-8","strict")',
  '        extension=G.decode(inputs.read(HERE/"original16-source-provenance.json"))\n        check(extension["schema"]=="heptatorch.step3884.original-adam16.complete-source-extension.v1"\n              and extension["source"]==G.SOURCE,"complete additive original16 derivation")\n        for row in provenance["complete_derived_files"]:\n            actual=inputs.read(HERE/row["name"]).decode("utf-8","strict")\n            if row["name"] in extension["changed_existing_sources"]:\n                extra=extension["changed_existing_sources"][row["name"]]\n                check(actual==extra["complete_after"]\n                      and apply(extra["complete_before"],extra["edits"])==actual\n                      and invert(actual,extra["edits"])==extra["complete_before"],\n                      "complete additive source inverse "+row["name"])\n                actual=invert(actual,extra["edits"])'],
 ['        report.update(status="PASS_COMPLETE_STEP32_APPLICATION_SOURCE_ONLY",checks=checks,check_count=len(checks),',
  '        E=G.module(HERE/"original16_source.py","step3884_original16_source_admission",c["local_inputs"]["original16_source.py"])\n        original16_source=E.admit(HERE,G,c,inputs,check,extension)\n        report["complete_original16_source_admission"]=original16_source\n        report.update(status="PASS_COMPLETE_STEP32_AND_ORIGINAL_ADAM16_APPLICATION_SOURCE_ONLY",checks=checks,check_count=len(checks),']
 ];
 files["check_source.py"]=derive("check_source.py",files["check_source.py"],sourcePairs);
 const appendix="\n## Additional original16 F32-parameter cases\n\nThe same18-step pipeline now appends the entire original Adam16 population on each current3884 image after both existing floating-step profiles. All existing32 cases and their full implementations remain unchanged. The added original16 cases use F32 parameters and independently vary lazy step dtype through the original public default-scalar commands. This is the missing population from the c55d A01 failure: expectation dtype4 remains dtype4; no expected result or native response is rewritten.\n\nThe added original compare.py (49,558 bytes), public_wire.py (8,001 bytes), resource wrapper, case file (50,144 bytes) and all fixed reference/source files are exact originals from a7a029babf953cef2336aef795b95ece3a129156. Only the cold-reader lineage, observer source declaration, controller output location and archive pin/schema are adapted. Its inner original context bridge, current run/cold whole-file checks and all source/ABI/image/physical gates remain. The outer controller invokes the subcontroller in process to preserve the official context and restores argv in finally; native/reference comparison children retain all original supervisors and budgets.\n\nThe original16 mode-preserving archive runs after either a successful or failed original16 attempt. Both its output and all raw case/wire/resource/reference bytes are included recursively in the unchanged current native archive. Across both images the complete48-per-image plan is96 cases,768 cycles,18,880 snapshots,226,560 public-field comparisons and75,968 frames. The old32 totals remain separately recorded and checked. Fresh numerical qualification requires all existing and added results to pass. Historical c55d failures and original reference custody remain historical; no native or Torch execution occurred during this source preparation.\n";
 files["README.md"]=derive("README.md",files["README.md"],[[files["README.md"],files["README.md"]+appendix]]);
 const extension={schema:"heptatorch.step3884.original-adam16.complete-source-extension.v1",source:clone(source),
  original_profile_publication:"a7a029babf953cef2336aef795b95ece3a129156",current_profile_publication:"9ea6ece4e8ac9aa06e9c48578039ada68a08b23b",
  complete_original_contract:I.old_contract,original_contract_identity:id(I.old_contract),
  complete_original_file_bindings:I.old_origins,
  derived_original16_sources:ledgers.filter(x=>x.name.startsWith("original16/")),
  changed_existing_sources:Object.fromEntries(ledgers.filter(x=>["controller.py","check_source.py"].includes(x.name)).map(x=>[x.name,x])),
  all_current_HIA_source_unchanged:true,all_original32_case_files_unchanged:true,all_original16_case_files_unchanged:true,
  original_reference_rerun:false,actual_new16_on3884_qualification:"PENDING",source_width_review:I.source_width_review};
 files["original16-source-provenance.json"]=enc(extension);
 const c=clone(baseC);c.local_inputs={};for(const[n,r]of Object.entries(files))c.local_inputs[n]=id(r);
 c.original_adam16_replay={schema:"heptatorch.step3884.additional-original16.v1",namespace:sub,contract:id(subContract),
  fixed_case_source:clone(oldC.fixed_case_source),fixed_reference:clone(oldC.fixed_reference),
  original_source_publication:"a7a029babf953cef2336aef795b95ece3a129156",original_reference_source_commit:oldC.original_reference_source_commit,
  historical_reference_only:true,original_parameters_dtype:0,original_case_count:16,original_cycles:128,original_snapshots:3104,
  current_HIA_source_changed:false,original_source_width_review:I.source_width_review,
  expected_both_images:{cases:32,cycles:256,snapshots:6208,fields:74496,frames:25024},
  complete_reference_restoration:"Copy all seven exact original files; compare preserves full historical predicates and eleven provenance checks.",
  source_preparation_runtime_qualified:false};
 c.combined_expected_populations={per_image:{cases:48,cycles:384,snapshots:9440,fields:113280,frames:37984},
  both_images:{cases:96,cycles:768,snapshots:18880,fields:226560,frames:75968},
  independent_native_case_processes:96,runtime_compiler_linker_children:128,separate_fresh_linker_children:8};
 c.original_Adam16_gate_unchanged=true;c.old_Adam16_result_inherited=false;
 files["contract.json"]=enc(c);
 const originalWf=I.workflow;
 let wf=originalWf;
 const p0=wf.indexOf("          pins = {");need(p0>=0,"first full workflow pin map");
 const start=p0+"          pins = ".length;
 let end=start,depth=0,inString=false,esc=false;
 for(;end<wf.length;end++){const ch=wf[end];if(inString){if(esc)esc=false;else if(ch==="\\")esc=true;else if(ch==='"')inString=false;}else if(ch==='"')inString=true;else if(ch==="{")depth++;else if(ch==="}"&&--depth===0){end++;break;}}
 const oldPinsText=wf.slice(start,end),pins=JSON.parse(oldPinsText),oldCount=Object.keys(pins).length;
 for(const [name,r]of Object.entries(files)){
  const path=ns+"/"+name;
  if(pins[path]!==undefined){
   const oldRaw=name==="contract.json"?I.current_contract:I.current_files[name];
   need(typeof oldRaw==="string"&&JSON.stringify(pins[path])===JSON.stringify(id(oldRaw)),"original whole workflow local pin "+name);
  }
  pins[path]=id(r);
 }
 const newPinsText=JSON.stringify(pins,null,2).replace(/\n/g,"\n          ");
 const wfPairs=[
 [oldPinsText,newPinsText],
 ['          print(json.dumps({\'status\':\'PASS_COMPLETE_MAIN3884_STEP64_NATIVE_AND_ORIGINAL32_PRODUCTION_PINS\',\'files\':len(pins),\'native_executed\':False},sort_keys=True))',
  '          assert len(pins) == '+Object.keys(pins).length+'\n'+
  '          assert application["combined_expected_populations"]["both_images"] == '+JSON.stringify(c.combined_expected_populations.both_images)+'\n'+
  '          assert application["original_adam16_replay"]["fixed_case_source"] == '+JSON.stringify(oldC.fixed_case_source)+'\n'+
  '          assert application["original_adam16_replay"]["fixed_reference"] == '+JSON.stringify(oldC.fixed_reference)+'\n'+
  '          print(json.dumps({\'status\':\'PASS_COMPLETE_MAIN3884_STEP64_NATIVE_AND_ORIGINAL48_PRODUCTION_PINS\',\'files\':len(pins),\'native_executed\':False},sort_keys=True))'],
 ['name: "HIA current3884 double-cold and complete original F32-step16 F64-step16 applications"','name: "HIA current3884 double-cold and complete original48 applications"'],
 ['name: "Run both unchanged original step16 suites on both newly built3884 images and compare every original field"','name: "Run all original32 plus original Adam16 cases on both newly built3884 images"'],
 ['--contract-sha256 '+id(I.current_contract).sha256,'--contract-sha256 '+id(files["contract.json"]).sha256]
 ];
 wf=derive(".github/workflows/hia-main3884-step64-native.yml",wf,wfPairs);
 const changed={};for(const[n,r]of Object.entries(files)){if(I.current_files[n]!==r||n==="contract.json")changed[ns+"/"+n]=r;}
 changed[".github/workflows/hia-main3884-step64-native.yml"]=wf;
 for(const n of ["f32step16/cases.json","f64step16/cases.json","f32step16/native.py","f64step16/native.py","f32step16/reader.py","f64step16/reader.py","f32step16/compare_component.py","f64step16/compare_component.py","f32step16/public_wire.py","f64step16/public_wire.py"])need(files[n]===I.current_files[n],"entire existing32 production unchanged "+n);
 for(const n of ["compare.py","public_wire.py","run_native.py","cases.json","basis-resource.py","basis-supervisor.py"])need(files["original16/"+n]===I.old_files[n],"entire original16 production unchanged "+n);
 const history=Object.keys(oldC.files).filter(n=>n.startsWith("reference-"));
 for(const n of history)need(files["original16/"+n]===I.old_files[n],"whole original history source/data unchanged "+n);
 const observer=s=>s.slice(s.indexOf("def observe("),s.indexOf("\ndef main(",s.indexOf("def observe(")));
 need(observer(files["original16/native.py"])===observer(I.old_files["native.py"]),"full native observe function remains exact");
 need((wf.match(/^      -$/gm)||[]).length===(I.workflow.match(/^      -$/gm)||[]).length&& (wf.match(/^      -$/gm)||[]).length===18,"complete18 workflow steps retained");
 return {schema:"heptatorch.step3884.original16.additive-source-assembly.v1",status:"PASS_SOURCE_ASSEMBLY_ONLY",
  check_count:checks.length,checks,complete_production_changes:changed,
  complete_all_application_files:files,complete_workflow:wf,complete_source_edits:ledgers,
  baseline_current_contract:id(I.current_contract),baseline_original16_contract:id(I.old_contract),
  application_contract:id(files["contract.json"]),original16_contract:id(subContract),workflow:id(wf),
  final_local_file_count:Object.keys(c.local_inputs).length,changed_production_file_count:Object.keys(changed).length,
  original_workflow_pin_count:oldCount,current_workflow_pin_count:Object.keys(pins).length,
  original32_case_bytes_preserved:true,original16_case_bytes_preserved:true,original_reference_bytes_preserved:true,
  current_HIA_source_unchanged:true,original_resource_limits_unchanged:true,actual_application_qualification:"PENDING",
  Python_executed:false,native_executed:false,Torch_executed:false};
}
