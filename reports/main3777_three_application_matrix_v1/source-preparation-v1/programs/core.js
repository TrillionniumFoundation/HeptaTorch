function generateMain3777ApplicationCore(input, U) {
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const need = (x,m) => { if (!x) throw Error(m); };
  need(input.schema === "heptatorch.main3777.application-core-source-input.v1", "fixed input schema");
  need(same(input.source,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}), "fixed current3777 source");
  const outputs={}, reviews=[], ledger=[];
  const count=(s,x)=>s.split(x).length-1;
  function change(key, label, before, after) {
    const raw=outputs[key];
    need(typeof raw==="string" && before!==after && count(raw,before)===1,"one full edit "+key+":"+label);
    const at=raw.indexOf(before), next=raw.slice(0,at)+after+raw.slice(at+before.length);
    need(count(next,after)===1 && next.replace(after,before)===raw && next.slice(0,at)+before+next.slice(at+after.length)===raw,"both full inverses "+key+":"+label);
    ledger.push({key,label,at,before,after,original:U.identity(raw),current:U.identity(next),global_inverse:true,coordinate_inverse:true});
    outputs[key]=next;
  }
  const currentDict='dict(bytes='+input.source.bytes+', sha256="'+input.source.sha256+'")';
  const currentLiteral=JSON.stringify(input.source);
  for(const profile of [1,2]){
    const namespace=profile===1?"bool25":"saved6_22", prior=input.originals[profile];
    for(const [name,row] of Object.entries(prior)){
      need(U.identity(row.raw).bytes===row.origin.bytes && U.identity(row.raw).sha256===row.origin.sha256, "complete historical file "+name);
      outputs[namespace+"/"+name]=row.raw;
    }
    outputs[namespace+"/common.py"]=input.common[profile].raw;
    outputs[namespace+"/source_binding.py"]=input.source_binding;
    outputs[namespace+"/source-binding.json"]=input.source_binding_input;
    const commonOld=U.identity(prior["common.py"].raw).sha256, commonNew=U.identity(input.common[profile].raw).sha256;
    for(const role of ["native.py","replay.py","reference.py","stage.py","qualify.py","archive.py","failure.py"]){
      const key=namespace+"/"+role;
      if(outputs[key].includes('COMMON_SHA = "'+commonOld+'"')){
        change(key,"only pinned current common",'COMMON_SHA = "'+commonOld+'"','COMMON_SHA = "'+commonNew+'"');
      }
    }
    const observer=namespace+"/observer.py";
    const oldSource=profile===1?'dict(bytes=11275915, sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")':'dict(bytes=11342766, sha256="79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932")';
    change(observer,"actual current source only","SOURCE = "+oldSource,"SOURCE = "+currentDict);
    const oldNeed=profile===1?"entire exact3435 literal, never a historical whitelist override":"entire exact3424 literal, never a historical whitelist override";
    change(observer,"exact current source label",oldNeed,"entire exact3777 literal, never a historical whitelist override");
    change(observer,"whole current record declaration","\n\ndef validate_source(raw, complete_fixed_abi=None):","\n\nCURRENT_RECORD = "+JSON.stringify(input.current_record.raw)+"\n\ndef validate_source(raw, complete_fixed_abi=None):");
    change(observer,"one complete record extension pin","    proof = {}\n    for name, text in complete_fixed_abi.items():",
      "    need(identity(CURRENT_RECORD.encode(\"ascii\")) == "+JSON.stringify(input.current_record.identity)+",\n         \"whole current record extension; original69 literal map remains immutable\")\n    proof = {}\n    for name, text in complete_fixed_abi.items():");
    change(observer,"only complete record source provider","        body = text.encode(\"ascii\")\n        need(raw.count(","        body = (CURRENT_RECORD if name == \"record_body\" else text).encode(\"ascii\")\n        need(raw.count(");
    need(outputs[observer].slice(outputs[observer].indexOf("\nclass Memory:")) === prior["observer.py"].raw.slice(prior["observer.py"].raw.indexOf("\nclass Memory:")), "entire Memory class unchanged");
    reviews.push({profile:namespace,original_69_literal_map_unchanged:true,changed_current_observer_body:"record_body",entire_Memory_class_unchanged:true,record_extension_checked_by_shared_source_bridge:true});
  }
  const boolKey="bool25/cases.py";
  const inputPin=U.identity(input.source_binding_input), modulePin=U.identity(input.source_binding);
  change(boolKey,"current source pin",'SOURCE = dict(bytes=11275915, sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")',"SOURCE = "+currentDict);
  change(boolKey,"full current and historical source proof input",'SOURCE_CONTRACT = {"bytes":48607,"sha256":"1b557e57ce09305a859d35cc39aaf3a71507f860edcf5ecd111c1c0c5b0771a4"}',"SOURCE_CONTRACT = "+JSON.stringify(inputPin));
  change(boolKey,"fixed complete source module loader","import struct\n","import struct\nimport types\n");
  const boolStart=outputs[boolKey].indexOf("def validate_source("), boolEnd=outputs[boolKey].indexOf("\ndef planned_command(",boolStart);
  const boolOld=outputs[boolKey].slice(boolStart,boolEnd);
  const boolNew=[
    "def validate_source(raw, contract_raw):",
    "    need(identity(raw) == SOURCE and identity(contract_raw) == SOURCE_CONTRACT,",
    "         \"complete actual3777 source and immutable three-application source bridge\")",
    "    path = HERE / \"source_binding.py\"",
    "    bridge_raw = path.read_bytes()",
    "    need(identity(bridge_raw) == "+JSON.stringify(modulePin)+",",
    "         \"entire fixed current source-binding module\")",
    "    bridge = types.ModuleType(\"main3777_bool25_complete_source_bridge\")",
    "    bridge.__file__ = str(path)",
    "    exec(compile(bridge_raw, str(path), \"exec\", dont_inherit=True, optimize=0), bridge.__dict__)",
    "    need(path.read_bytes() == bridge_raw and bridge.SOURCE == SOURCE",
    "         and bridge.INPUT == SOURCE_CONTRACT, \"same complete loaded source module\")",
    "    definitions = bridge.functions(raw)",
    "    need(len(definitions) == 3777, \"whole current source function population and EOF\")",
    "    return bridge.bool_source(definitions, bridge.parse(contract_raw))",
    ""
  ].join("\n");
  change(boolKey,"current Bool source closure; original complete validator retained in bridge",boolOld,boolNew);
  outputs["bool25/source-contract.json"]=input.source_binding_input;
  need(outputs[boolKey].slice(outputs[boolKey].indexOf("def planned_command(")) === input.originals[1]["cases.py"].raw.slice(input.originals[1]["cases.py"].raw.indexOf("def planned_command(")), "complete Bool25 physical request and execution code unchanged");
  const sk="saved6_22/cases.py";
  change(sk,"current created-leaf physical source only",
    '    source = dict(bytes=11342766, sha256="79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932")',
    "    source = "+currentDict);
  change(sk,"current actual observer source only",
    '    need(run.memory.SOURCE == {"bytes": 11342766, "sha256": "79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},',
    "    need(run.memory.SOURCE == "+currentLiteral+",");
  for(const [role, before, after] of [
    ["native.py","source_binding.bind(source, source_binding_raw)","source_binding.bind_received(source, source_binding_raw, binding[\"complete_donor_source_files\"], reads.bind)"],
    ["replay.py","source_binding.bind(source, source_binding_raw)","source_binding.bind_received(source, source_binding_raw, binding[\"complete_donor_source_files\"], reads.bind)"]]){
      change("saved6_22/"+role,"re-read four actual immutable donor parts",before,after);
  }
  for(const [p,files] of [[1,["fixtures.json","torch_case.py","source-public-events.json","original-reference.py","receipt-admission.json","original-diagnostic.json"]],[2,["fixtures.json","prefix-policy.py","fixture_lineage.py","plan.py","torch_case.py"]]]){
    const ns=p===1?"bool25":"saved6_22";
    for(const name of files)need(outputs[ns+"/"+name]===input.originals[p][name].raw,"complete unchanged fixture/math/policy "+ns+"/"+name);
  }
  for(const [key,value] of Object.entries(outputs)){
    if(!input.originals[key.startsWith("bool25/")?1:2][key.split("/")[1]])continue;
    const prior=input.originals[key.startsWith("bool25/")?1:2][key.split("/")[1]].raw;
    if(key.endsWith("/common.py"))continue;
    let restored=value;
    for(const row of ledger.filter(x=>x.key===key).reverse()){
      need(count(restored,row.after)===1, "full unique final inverse "+key);
      restored=restored.replace(row.after,row.before);
    }
    need(restored===prior,"all final complete original files recovered "+key);
  }
  return {schema:"heptatorch.main3777.application-core-source-result.v1",source:input.source,complete_files:outputs,
    complete_source_edits:ledger,complete_source_reviews:reviews,
    original_case_objects_and_entire_fixtures_unchanged:true,
    entire_original_Saved6_prefix_policy_unchanged:true,
    prefix_policy_SOURCE_is_historical_fixture_origin:true,
    actual_current_source_bound_by_observer_cold_and_bridge:true,
    complete_original_Bool_failed_first_observation_replay_preserved:true,
    actual_current_image_a:null,actual_current_image_b:null,
    Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}