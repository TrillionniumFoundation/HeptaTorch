function buildBool25ReceiptLoaderRepair(inputs, identity) {
  function need(x,m){if(!x)throw Error(m);}
  const base="tests/bool_not25_existing_images3435_v1/";
  const wfPath=".github/workflows/hia-bool-not3435-existing-images-native25.yml";
  const original=inputs.files, output={}, ledgers={}, checks=[];
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function check(x,label){need(x,label);checks.push({label,pass:true});}
  function replace(name,edits){
    let raw=original[base+name];need(typeof raw==="string","complete original "+name);
    const ledger={original:identity(raw),edits:[]};
    for(const [before,after] of edits){
      const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+1)<0,"unique edit "+name);
      const prior=raw;raw=raw.slice(0,at)+after+raw.slice(at+before.length);
      ledger.edits.push({at,before,after,before_source:identity(prior),after_source:identity(raw)});
    }
    ledger.current=identity(raw);
    let global=raw,coordinate=raw;
    for(const x of ledger.edits.slice().reverse()){
      const at=global.indexOf(x.after);need(at>=0&&global.indexOf(x.after,at+1)<0,"unique global inverse "+name);
      global=global.slice(0,at)+x.before+global.slice(at+x.after.length);
      need(coordinate.slice(x.at,x.at+x.after.length)===x.after,"coordinate inverse "+name);
      coordinate=coordinate.slice(0,x.at)+x.before+coordinate.slice(x.at+x.after.length);
    }
    check(global===coordinate&&global===original[base+name],"both full source inverses "+name);
    output[base+name]=raw;ledgers[name]=ledger;return raw;
  }
  replace("receipt_materialize.py",[
    ["def official(R, admission, token, output, label):",inputs.complete_loader+"def official(R, admission, token, output, label):"],
    ['    R, rcode = G.local("receipt_download.py")','    R, rcode = load_download()']
  ]);
  replace("check.py",[['        cases, _ = G.local("cases.py")',inputs.complete_admission]]);
  replace("README.md",[["Source preparation is not application success.",inputs.readme_addition+"\n\nSource preparation is not application success."]]);
  const oldContract=JSON.parse(original[base+"contract.json"]),contract=JSON.parse(original[base+"contract.json"]),provenance=JSON.parse(original[base+"source-provenance.json"]);
  for(const [name,ledger] of Object.entries(ledgers)){
    check(!Object.prototype.hasOwnProperty.call(provenance.complete_source_derivations,name),"new repair has no previous derivation "+name);
    check(same(provenance.complete_new_literal_files[name].identity,identity(original[base+name]))&&provenance.complete_new_literal_files[name].content===original[base+name],"whole original literal "+name);
    provenance.complete_original_files[name]=original[base+name];
    provenance.complete_source_derivations[name]=[ledger];
    delete provenance.complete_new_literal_files[name];
    contract.local_inputs[name]=identity(output[base+name]);
  }
  const repair={schema:"heptatorch.bool25.exact-downloader-loader-repair.v1",original_failed_run:50434553475,original_failed_job:155615893807,original_failed_head:"18f0367eec1feb33136857abf5932028988214ad",failure:"unchanged original plain class",exact_unchanged_downloader:contract.local_inputs["receipt_download.py"],generic_loader_unchanged:true,original_plain_class_refusal_reproduced_by_source_gate:true,only_new_inherited_base:"urllib.request.HTTPRedirectHandler",all19_function_and_method_code_fields_checked_at_runtime:true,complete_definition_and_class_population_checked:true,whole_file_and_physical_identity_rechecked:true,original25_commands_unchanged:true,original14_tensor_fields_unchanged:true,compiler_or_linker_reexecuted:false,Python_executed_by_this_builder:false,native_executed_by_this_builder:false,Torch_executed_by_this_builder:false,original_failure_reclassified:false,qualification:"HOLD"};
  provenance.complete_receipt_loader_repair=repair;
  output[base+"source-provenance.json"]=JSON.stringify(provenance,null,2)+"\n";
  contract.source_provenance=contract.local_inputs["source-provenance.json"]=identity(output[base+"source-provenance.json"]);
  contract.receipt_loader_repair=repair;
  output[base+"contract.json"]=JSON.stringify(contract,null,2)+"\n";
  const wf=JSON.parse(original[wfPath]),oldWF=JSON.parse(original[wfPath]);
  const pins=wf.jobs.native.steps.find(x=>x.id==="bool_not25_pins");
  const match=pins.run.match(/^expected = (\{[^\n]+\})$/m);need(match,"complete workflow pins assignment");
  const expected=JSON.parse(match[1]),newExpected=JSON.parse(match[1]);
  for(const [path,raw] of Object.entries(output)){
    check(same(expected[path],identity(original[path])),"workflow prior whole pin "+path);
    newExpected[path]=identity(raw);
  }
  pins.run=pins.run.replace(match[0],"expected = "+JSON.stringify(newExpected));
  output[wfPath]=JSON.stringify(wf,null,2)+"\n";
  for(let k=0;k<oldWF.jobs.native.steps.length;k++){
    const before=oldWF.jobs.native.steps[k],after=wf.jobs.native.steps[k];
    check(before.id==="bool_not25_pins" ? after.run.replace("expected = "+JSON.stringify(newExpected),match[0])===before.run : same(before,after),"complete workflow step unchanged except exact receiving pins "+k);
  }
  let unchanged=0;
  for(const [name,pin] of Object.entries(contract.local_inputs)){
    const raw=output[base+name]===undefined?original[base+name]:output[base+name];
    check(typeof raw==="string"&&same(identity(raw),pin),"complete final local input "+name);
    if(!ledgers[name]&&name!=="source-provenance.json"){
      check(same(pin,oldContract.local_inputs[name]),"unchanged original local pin "+name);unchanged++;
    }
  }
  for(const key of ["source","original69_ABI","planned_population","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs","producer_inputs","existing_image_reuse","workflow_integration"])
    check(same(oldContract[key],contract[key]),"complete preserved contract field "+key);
  for(const name of Object.keys(expected).filter(x=>!Object.prototype.hasOwnProperty.call(output,x)))
    check(same(expected[name],newExpected[name]),"unchanged workflow received input "+name);
  check(Object.keys(expected).length===Object.keys(newExpected).length&&Object.keys(contract.local_inputs).length===28,"original complete input populations unchanged");
  check(original[base+"receipt_download.py"].includes("class NoRedirect(urllib.request.HTTPRedirectHandler):\n    def redirect_request(self, request, fp, code, message, headers, target):\n        return None\n"),"complete original redirect method");
  check(!output[base+"receipt_materialize.py"].includes('R, rcode = G.local("receipt_download.py")'),"receipt application uses dedicated exact entry");
  check(original["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"].includes('need(not node.bases and not node.keywords, "unchanged original plain class")'),"original generic class guard retained");
  return {files:output,ledgers,report:{schema:"heptatorch.bool25.fixed-downloader-loader-source-review.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_ONLY",checks:checks.length,complete_checks:checks,changed_files:Object.fromEntries(Object.entries(output).map(([p,s])=>[p,identity(s)])),unchanged_local_files:unchanged,whole_local_inputs:28,whole_workflow_inputs:Object.keys(expected).length,complete_original_failure:inputs.actual_failure,repair,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
}