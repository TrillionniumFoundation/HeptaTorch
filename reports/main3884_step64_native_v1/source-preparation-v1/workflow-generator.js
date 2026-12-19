function generateMain3884NativeWorkflow(input,U){
 const need=(x,m)=>{if(!x)throw Error(m);},id=x=>U.identity(x),C=input.controller.contract,ns=C.namespace;
 const parent=input.parent_workflow,blocks=input.parent_steps;
 need(blocks.length===18&&parent===input.parent_header+blocks.join(""),"entire18-step parent retained");
 const q=s=>JSON.stringify(s), step=(name,body)=>"      -\n        name: "+q(name)+"\n"+body;
 const header='name: "HIA current3884 complete floating step-word double-cold native build"\non:\n  workflow_dispatch: {}\n  push:\n    branches:\n      - "main"\n      - "hia/continuation-20261215"\n    paths:\n      - '+q(ns+"/**")+'\n      - '+q(C.source_namespace+"/**")+'\n      - '+q(C.workflow_path)+'\npermissions:\n  contents: "read"\njobs:\n  native:\n    runs-on: "ubuntu-24.04"\n    timeout-minutes: 360\n    steps:\n';
 const paths=[".github/workflows","tools/current_runtime/linker_image16_object_stream_native_v1","tools/current_runtime/linker_image16_object_stream_v1","tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification","tools/current_runtime/main3870_wide_adam_source_v1/source",ns,"tools/current_runtime/main3884_step64_preflight_v1",C.source_namespace,"reports/main3884_step64_v1/actual-source-50495080374-v1"];
 const checkout=step("Check out exact3884 source, complete original source qualification and independent controller",
 '        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"\n        with:\n          ref: "${{ github.sha }}"\n          persist-credentials: false\n          fetch-depth: 1\n          filter: "blob:none"\n          sparse-checkout: |\n'+paths.map(p=>"            "+p+"\n").join(""));
 const pins={...C.repository_inputs};for(const[n,r]of Object.entries(input.controller.files))pins[ns+"/"+n]=id(r);
 const ordered=Object.fromEntries(Object.entries(pins).sort(([a],[b])=>a.localeCompare(b)));
 need(Object.keys(ordered).length===201,"all201 new source, local producer and historical report pins");
 const body=[
 "set -euo pipefail",
 "python3.12 -I -S -B - <<'PY'",
 "import ast, hashlib, json",
 "from pathlib import Path",
 "pins = "+JSON.stringify(ordered,null,2),
 "for name, pin in pins.items():",
 "    path = Path(name)",
 "    assert path.is_file() and not path.is_symlink(), name",
 "    raw = path.read_bytes()",
 "    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin, name",
 "    if name.endswith('.py'):",
 "        ast.parse(raw, filename=name)",
 "        compile(raw, name, 'exec', dont_inherit=True, optimize=0)",
 "contract = json.loads(Path("+q(ns+"/contract.json")+").read_bytes())",
 "assert contract['native_execution_enabled'] is True",
 "assert contract['candidate'] == "+JSON.stringify(C.candidate),
 "assert contract['source_preflight_actual_receipt']['actual_CPython_source_report_qualification'] is True",
 "assert contract['current_runtime_image'] is None and contract['runtime_qualified'] is False",
 "print(json.dumps({'status':'PASS_COMPLETE_MAIN3884_STEP64_PRODUCTION_PINS','files':len(pins),'native_executed':False},sort_keys=True))",
 "PY",
 "set -euo pipefail",
 'python3.12 -I -S -B '+ns+'/run.py --phase source --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3884-step64"',
 ].join("\n");
 const source=step("Admit all3884 bodies, actual13 source reports,63 units and original21-import Owner",
 '        id: "source"\n        run: |\n'+body.split("\n").map(l=>"          "+l+"\n").join(""));
 const retain=[1,2,6,7,8,9,10,11,13,14,15,16,17],rows=[],output=[checkout,blocks[1],blocks[2],source];
 for(const oldIndex of [6,7,8,9,10,11,13,14,15,16,17]){
   let raw=blocks[oldIndex].replaceAll("tools/current_runtime/main3870_wide_adam_native_v1",ns)
      .replaceAll("hia-main3870-wide-adam","hia-main3884-step64").replaceAll("main3870","main3884")
      .replaceAll("COMPLETE_MAIN3870_WIDE_ADAM","COMPLETE_MAIN3884_STEP64");
   if(oldIndex===14){const before="--contract-sha256 "+input.parent_contract_identity.sha256;need(raw.includes(before),"old full archive contract CLI pin");raw=raw.replace(before,"--contract-sha256 "+id(input.controller.files["contract.json"]).sha256);}
   rows.push({old_index:oldIndex,new_index:output.length,complete_before:blocks[oldIndex],complete_after:raw,original:id(blocks[oldIndex]),current:id(raw)});
   output.push(raw);
 }
 need(output.length===15,"same complete native15-stage workflow without original-only application calls");
 const wf=header+output.join("");
 need(!/^    env:\r?$/m.test(wf)&&!wf.includes("tests/main3870_wide_adam_public48_8_v1/"),"no invalid job env or old-image application invocation");
 need(output[1]===blocks[1]&&output[2]===blocks[2],"complete fixed baseline215 and upstream checkout unchanged");
 need(output.filter(x=>x.includes('if: "always()"')).length===4&&output.find(x=>x.includes('id: "retry"')).includes("steps.upload.outcome == 'failure'"),"same original always custody/archive/upload/finalize and only failed-upload retry");
 for(const name of ["source","linker_source","toolchain","streamed_a","streamed_b","linker_bind","cold"])need(output.filter(x=>x.includes('id: "'+name+'"')).length===1,"all seven original build phases "+name);
 need(wf.includes("timeout-minutes: 360")&&!wf.includes("continue-on-error: true\n        run:"),"original finite job budget, no application failure suppression");
 for(const row of rows){let back=row.complete_after.replaceAll(ns,"tools/current_runtime/main3870_wide_adam_native_v1").replaceAll("hia-main3884-step64","hia-main3870-wide-adam").replaceAll("main3884","main3870").replaceAll("COMPLETE_MAIN3884_STEP64","COMPLETE_MAIN3870_WIDE_ADAM");if(row.old_index===14)back=back.replace("--contract-sha256 "+id(input.controller.files["contract.json"]).sha256,"--contract-sha256 "+input.parent_contract_identity.sha256);need(back===row.complete_before,"complete retained step reverse "+row.old_index);}
 return {schema:"heptatorch.main3884.native-workflow.complete-source-derivation.v1",workflow_path:C.workflow_path,
 complete_parent_workflow:parent,complete_current_workflow:wf,whole_original:id(parent),whole_current:id(wf),
 complete_steps:output,complete_source_pins:ordered,complete_step_edits:rows,
 unchanged_parent_steps:[{old_index:1,new_index:1,identity:id(blocks[1])},{old_index:2,new_index:2,identity:id(blocks[2])}],
 explicit_new_source_and_checkout_steps:[{new_index:0,complete_after:checkout},{new_index:3,complete_after:source}],
 preserved_parent_application_steps:[3,5,12].map(i=>({old_index:i,complete_before:blocks[i],identity:id(blocks[i]),reason:"Original3870 application remains unchanged in its fixed workflow. Independent3884 numerical adapter is a separate pending source component."})),
 all_original_native_limits_unchanged:true,workflow_dispatched:false,actual_native_image:null,application_executed:false,qualification:"SOURCE_ONLY_NATIVE_WORKFLOW_READY_FOR_ROOT_REVIEW"};
}