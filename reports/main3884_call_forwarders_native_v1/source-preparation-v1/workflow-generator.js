function buildMain3908IndependentNativeWorkflow(I,U) {
 const old=I.complete_parent_workflow,c=JSON.parse(I.complete_contract),ns=c.namespace;
 const starts=[...old.matchAll(/^      -\n/gm)].map(x=>x.index);
 if(starts.length!==18)throw Error("whole original18 workflow");
 const steps=starts.map((at,i)=>old.slice(at,starts[i+1]||old.length));
 const expected=["source","historical","linker_source","toolchain","streamed_a","streamed_b","linker_bind","cold","application","custody","archive","upload","retry"];
 const actual=steps.map(s=>s.match(/        id: "([^"]+)"/)?.[1]).filter(Boolean);
 if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error("original full step IDs");
 const pins={...c.repository_inputs};
 for(const [name,pin] of Object.entries(c.local_inputs))pins[ns+"/"+name]=pin;
 pins[ns+"/contract.json"]=U.identity(I.complete_contract);
 const sorted=Object.fromEntries(Object.keys(pins).sort().map(k=>[k,pins[k]]));
 const sourceProgram=[
 "import ast, hashlib, json",
 "from pathlib import Path",
 "pins = "+JSON.stringify(sorted,null,2),
 "for name,pin in pins.items():",
 "    path=Path(name);raw=path.read_bytes()",
 "    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==pin,name",
 "    if name.endswith('.py'):",
 "        ast.parse(raw,filename=name)",
 "        compile(raw,name,'exec',dont_inherit=True,optimize=0)",
 "contract=json.loads(Path("+JSON.stringify(ns+"/contract.json")+").read_bytes())",
 "assert contract['native_execution_enabled'] is True",
 "assert contract['candidate']=="+JSON.stringify(c.candidate),
 "assert contract['functions']==3908 and contract['units']==64",
 "assert contract['expected_application_compiler_linker_children']==130",
 "assert contract['source_preflight_actual_receipt']['actual_CPython_source_report_qualification'] is True",
 "assert contract['source_preflight_actual_receipt']['complete_reports_independently_received'] is True",
 "assert contract['source_preflight_actual_receipt']['status']=='PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY'",
 "assert contract['original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':32732,'accepted':True}",
 "assert contract['parent_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':40265,'accepted':False}",
 "assert contract['current_runtime_image'] is None and contract['runtime_qualified'] is False",
 "assert contract['behavior_qualification_pending'] is True and contract['performance_qualification_pending'] is True",
 "assert len(pins)=="+Object.keys(pins).length,
 "print(json.dumps({'status':'PASS_COMPLETE_MAIN3908_NATIVE_PRODUCTION_PINS','files':len(pins),'native_executed':False},sort_keys=True))"
 ].join("\n");
 const checkoutPaths=new Set([".github/workflows",
 "tools/current_runtime/linker_image16_object_stream_native_v1",
 "tools/current_runtime/linker_image16_object_stream_v1",
 "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification",
 "tools/current_runtime/main3870_wide_adam_source_v1/source",
 "tools/current_runtime/main3884_step64_source_v1",
 "tools/current_runtime/main3884_step64_preflight_v1",
 c.source_namespace,ns,"tools/current_runtime/main3884_call_forwarders_preflight_v1"]);
 for(const path of Object.keys(c.repository_inputs))if(path.startsWith("reports/"))checkoutPaths.add(path.split("/").slice(0,3).join("/"));
 const checkout='      -\n        name: "Check out exact3908 source, complete source qualification and independent native controller"\n        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"\n        with:\n          ref: "\u0024\u007b\u007b github.sha \u007d\u007d"\n          persist-credentials: false\n          fetch-depth: 1\n          filter: "blob:none"\n          sparse-checkout: |\n'+[...checkoutPaths].sort().map(x=>"            "+x+"\n").join("");
 const source='      -\n        name: "Admit all3908 bodies, complete actual source reports,64 units and unchanged21-import Owner"\n        id: "source"\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B - <<\'PY\'\n'+sourceProgram.split("\n").map(x=>"          "+x).join("\n")+'\n          PY\n          python3.12 -I -S -B '+ns+'/run.py --phase source --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3908-call-forwarders"\n';
 const kept=[0,1,2,4,6,7,8,9,10,11,13,14,15,16,17],rows=[],out=[];
 const replacements=[
 [I.parent_namespace,ns],
 ["hia-main3884-step64","hia-main3908-call-forwarders"],
 ["Compile and link both complete63-object main3884 images with all128 original child receipts","Compile and link two complete64-object3908 images and audit every relocation and stack path"],
 ["Upload complete main3884 streamed-linker native evidence","Upload complete3908 native, ELF, stack and failure evidence"],
 ["COMPLETE_MAIN3884_STEP64_EVIDENCE_UPLOAD_FINALIZED","COMPLETE_MAIN3908_NATIVE_EVIDENCE_UPLOAD_FINALIZED"],
 [U.identity(I.complete_parent_contract).sha256,U.identity(I.complete_contract).sha256]
 ];
 for(const ordinal of kept){
  let after=ordinal===0?checkout:ordinal===4?source:steps[ordinal];
  if(ordinal!==0&&ordinal!==4)for(const [a,b] of replacements)after=after.split(a).join(b);
  out.push(after);rows.push({original_ordinal:ordinal+1,original_identity:U.identity(steps[ordinal]),candidate_identity:U.identity(after),complete_before:steps[ordinal],complete_after:after});
 }
 const active=c.native_execution_enabled===true;
 const header='name: "HIA exact3908 original-limit double-cold ELF and stack gate"\non:\n  workflow_dispatch: {}\n  push:\n    branches:\n      - "main"\n      - "hia/continuation-20261215"\n    paths:\n      - "'+ns+'/**"\n      - "'+c.source_namespace+'/**"\n      - "'+c.workflow_path+'"\npermissions:\n  contents: "read"\njobs:\n  native:\n    if: "'+(active?"true":"false")+'"\n    runs-on: "ubuntu-24.04"\n    timeout-minutes: 360\n    steps:\n';
 const whole=header+out.join("");
 const removed=[3,5,12].map(i=>({original_ordinal:i+1,identity:U.identity(steps[i]),complete_source:steps[i],reason:"The unchanged original48 behavior application remains a separate qualification; this independent native gate does not execute or inherit it."}));
 if(whole.split("\n      -\n").length-1!==15||!whole.includes('if: "always()"'))throw Error("complete15 native workflow and custody");
 return {schema:"heptatorch.main3908.independent-native-workflow-derivation.v1",complete_workflow:whole,identity:U.identity(whole),complete_pins:sorted,complete_original_header:old.slice(0,starts[0]),complete_candidate_header:header,complete_step_derivations:rows,complete_removed_application_steps:removed,complete_parent_workflow:U.identity(old),disabled:!active,native_steps:15,original_seven_phases_preserved:true,original_base_and_upstream_checkout_steps_unchanged:out[1]===steps[1]&&out[2]===steps[2],native_executed:false};
}