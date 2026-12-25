async function prepareClientSuccessionPatch(IO,H) {
  const FIXED = {
  "M": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "a4c343a53be146e4946c4a8b9578b2811a1e215e",
    "bytes": 37394,
    "sha256": "c136efc410b02fd94249195d96fc767d87bedb78eb4a61c2ab36c985f141e7c6"
  },
  "Q": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "612d1849f1df95c21b968cdba1a427a7c50fc3a2",
    "bytes": 50735,
    "sha256": "6f3d94a67c11a958e78cff20735cf77c03b9375dc680fd488739d110eb4ddb93"
  },
  "functions": {
    "path": "continuation/main64_nll_public_api_source_cold_v1/client-succession-authoring-v1/client_succession_functions.py",
    "blob_sha": "f1a7f51144cc85bd9df7c3f07282103df250b94b",
    "bytes": 12520,
    "sha256": "58af1f6724ca5e94786b150cd7c77c09dc4f6b910735a8e9ea5201d3083e8584"
  },
  "before_source_input": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/input.json",
    "blob_sha": "67e25af8816efbea0dadfa3ebdf8d6d8a1870e6a",
    "bytes": 324959,
    "sha256": "45b860969ceca83e76a42411d54cca09a76a007b406d562e1c183e07accba6eb"
  },
  "component_derivation": {
    "path": "continuation/main64_nll_public_api_component_v1/complete-component-derivation.json",
    "blob_sha": "3967d6f80efacd588a521079845eaf48d9a21195",
    "bytes": 480940,
    "sha256": "57b3c8babd76d8626f3075ac25cd862ad99e4f1d053bb3b268eb103a69204a64"
  }
};
  const need=(ok,message)=>{if(!ok)throw Error("NLL client succession: "+message);};
  const identity=raw=>H.identity(raw);
  const canon=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
  const same=(a,b,message)=>need(canon(a)===canon(b),message);
  const reads=[];
  async function whole(pin){
    const raw=await IO.read(pin);
    same(identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},"whole3ID "+pin.path);
    reads.push(pin);
    return raw;
  }
  const Mraw=await whole(FIXED.M),Qraw=await whole(FIXED.Q);
  const fragment=await whole(FIXED.functions);
  const beforeI=JSON.parse(await whole(FIXED.before_source_input));
  const component=JSON.parse(await whole(FIXED.component_derivation));
  same(component.fixed_current_source_input,FIXED.before_source_input,"fixed original4400 input");
  const changed=["heptatorch/_functional.py","heptatorch/_tensor.py","heptatorch/nn.py"];
  same(component.clients.map(r=>r.path),changed,"exact three ordered client rows");
  same(Object.keys(beforeI.client14).sort(),Object.keys(component.complete_client14_after).sort(),"same14 current-client paths");
  need(Object.keys(beforeI.client14).length===14,"current14 full domain");
  same(Object.keys(beforeI.client14).filter(p=>canon(beforeI.client14[p])!==canon(component.complete_client14_after[p])).sort(),changed,"three changed, eleven unchanged");
  const definitions=raw=>{
    const matches=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)];
    const result={};
    for(let i=0;i<matches.length;i++){
      const name=matches[i][1],start=matches[i].index,end=i+1<matches.length?matches[i+1].index:raw.length;
      need(!(name in result),"one top-level definition "+name);
      result[name]=raw.slice(start,end);
    }
    return result;
  };
  const oldM=definitions(Mraw),oldQ=definitions(Qraw);
  need(Object.keys(oldM).length===13&&Object.keys(oldQ).length===17,"actual complete original definition domains");
  const editsM=[],editsQ=[];
  const one=(raw,before,after,label)=>{
    need(typeof before==="string"&&before.length>0&&raw.indexOf(before)>=0&&raw.indexOf(before,raw.indexOf(before)+1)<0,label+" exact once");
    const next=raw.replace(before,after);
    need(next.indexOf(after)>=0&&next.indexOf(after,next.indexOf(after)+1)<0,label+" inverse exact once");
    need(next.replace(after,before)===raw,label+" complete inverse");
    return next;
  };
  const change=(body,before,after,label)=>one(body,before,after,label);
  let sourceContract=oldM.source_contract;
  sourceContract=change(sourceContract,
    '    before, after = I["source82_before"], I["source82_after"]\n',
    '    before, after = I["source82_before"], I["source82_after"]\n    before_source_input = batch_binding[4][8][2][3][4]\n    client_contract = nll_client_contract(\n        repository, P, custody, before_source_input["client14"], I["client14"], before,\n        before_source_input=before_source_input)\n',
    "M source_contract complete old/new client metadata");
  sourceContract=change(sourceContract,
    '            and P.same(I["client14"], old_binding[3]["client14"])\n',
    '            and P.same(client_contract["before_client14"], old_binding[3]["client14"])\n            and P.same(client_contract["after_client14"], I["client14"])\n',
    "M source_contract separate historical and final maps");
  sourceContract=change(sourceContract,
    '            "actual final82 before-map and all original14 merged clients")',
    '            "actual final82, complete historical4400 client14 and exact NLL successor14")',
    "M source_contract accurate contract message");
  let parentSource=oldM.parent_source;
  parentSource=change(parentSource,
    '    P, custody = old[2], old[11]\n',
    '    P, custody = old[2], old[11]\n    before_source_input = batch_binding[4][8][2][3][4]\n    client_contract = nll_client_contract(\n        repository, P, custody, before_source_input["client14"], I["client14"],\n        I["source82_before"], before_source_input=before_source_input)\n',
    "M parent_source same fixed transition metadata");
  parentSource=change(parentSource,
    '            and P.same(original["complete_merged_client14"], I["client14"]),',
    '            and P.same(original["complete_merged_client14"], old_binding[3]["client14"])\n            and P.same(original["complete_merged_client14"], client_contract["before_client14"]),',
    "M original Conv read retains its exact historical client14");
  parentSource=change(parentSource,
    '    clients = old_M.whole_tree(P, custody, client, I["client14"])\n',
    '    clients = old_M.whole_tree(P, custody, client, I["client14"])\n    client_readback = nll_read_client_succession(\n        old_M, P, custody, client_contract, parent_output, originals, clients)\n',
    "M complete physical client14 and source13 forward/inverse read");
  parentSource=change(parentSource,
    '    return original, batch_read, final_read, source, client, originals, clients\n',
    '    return original, batch_read, final_read, source, client, originals, clients, client_readback\n',
    "M preserve all seven parent results and append transition proof");
  let calculate=oldM.calculate;
  calculate=change(calculate,
    '    original, batch_read, final_read, original_root, client_root, originals, clients = (\n',
    '    original, batch_read, final_read, original_root, client_root, originals, clients, client_readback = (\n',
    "M calculate explicit eighth parent return");
  calculate=change(calculate,
    '        whole_client14=I["client14"], source82_changed=[BUILDER], source82_unchanged=81,\n',
    '        whole_client14=I["client14"], client14_succession=client_readback,\n        source82_changed=[BUILDER], source82_unchanged=81,\n',
    "M admission preserves complete client transition proof");
  calculate=change(calculate,
    '    custody.stable()\n    facts = {path: custody.files[path] for path in sorted(selected)}\n',
    '    historical_root = parent_output / "nll-public-4400-history/shared-ua-entry"\n    selected.update(str(historical_root / "client14" / name)\n                    for name in client_readback["contract"]["before_client14"])\n    selected.update(str(historical_root / "source82" / name)\n                    for name in client_readback["contract"]["before_source_client13"])\n    selected.add(str(historical_root / "source82/CLIENT_INPUTS.json"))\n    custody.stable()\n    facts = {path: custody.files[path] for path in sorted(selected)}\n',
    "M retains every newly read historical client fact");
  let readSource=oldM.read_source;
  readSource=change(readSource,
    '        whole_client14=I["client14"],\n',
    '        whole_client14=I["client14"],\n        client14_succession=value["client14_succession"],\n',
    "M independent read exports its recomputed transition proof");
  const knownStart=Mraw.indexOf("KNOWN = "),knownEnd=Mraw.indexOf("\nBATCH = ",knownStart);
  need(knownStart>=0&&knownEnd>knownStart,"whole KNOWN block locator");
  const knownBefore=Mraw.slice(knownStart,knownEnd);
  const known=JSON.parse(knownBefore.slice("KNOWN = ".length).trim());
  need(!("nll_client_before_input" in known)&&!("nll_client_component_derivation" in known),"new explicit roles do not collide");
  known.nll_client_before_input=FIXED.before_source_input;
  known.nll_client_component_derivation=FIXED.component_derivation;
  const knownAfter="KNOWN = "+JSON.stringify(known,null,4);
  editsM.push({role:"complete-known-roles",before:knownBefore,after:knownAfter});
  for(const [name,after] of [["source_contract",sourceContract],["parent_source",parentSource],["calculate",calculate],["read_source",readSource]])
    editsM.push({role:"complete-function-"+name,before:oldM[name],after});
  const anchor="def source_contract(repository, old_M, old_binding, batch, batch_binding, O, I):\n";
  editsM.push({role:"four-complete-client-functions",before:anchor,after:fragment+anchor});
  let sourceState=oldQ.source_state;
  const stateAnchor='    source82, final_read = admission["source82"], admission["complete_final_SOURCE"]\n';
  const stateAfter=stateAnchor+
    '    before_source_input = binding[4][4][8][2][3][4]\n'+
    '    client_contract = M.nll_client_contract(\n'+
    '        repository, P, custody, original["complete_merged_client14"],\n'+
    '        FI["client14"], FI["source82"], before_source_input=before_source_input)\n'+
    '    client_readback = admission["client14_succession"]\n'+
    '    require(P.same(client_readback, M.nll_expected_client_readback(client_contract, output))\n'+
    '            and P.same(client_readback, admission["report"]["value"]["client14_succession"]),\n'+
    '            "entire independently recomputed old14/new14 and SOURCE13 client succession")\n';
  sourceState=change(sourceState,stateAnchor,stateAfter,"Q independently binds complete client proof");
  sourceState=change(sourceState,
    '            and P.same(admission["whole_client14"], original["complete_merged_client14"])\n',
    '            and P.same(original["complete_merged_client14"], client_contract["before_client14"])\n            and P.same(admission["whole_client14"], client_contract["after_client14"])\n',
    "Q original Conv/client14 and final NLL/client14 stay separate");
  sourceState=change(sourceState,
    '                complete_merged_client14=admission["whole_client14"],\n',
    '                complete_merged_client14=admission["whole_client14"],\n                client14_succession=client_readback,\n',
    "Q retains whole transition proof in complete source state");
  editsQ.push({role:"complete-function-source_state",before:oldQ.source_state,after:sourceState});
  const apply=(raw,edits,label)=>edits.reduce((s,e)=>one(s,e.before,e.after,label+" "+e.role),raw);
  const inverse=(raw,edits,label)=>edits.slice().reverse().reduce((s,e)=>one(s,e.after,e.before,label+" "+e.role),raw);
  const Mnext=apply(Mraw,editsM,"M"),Qnext=apply(Qraw,editsQ,"Q");
  need(inverse(Mnext,editsM,"M inverse")===Mraw,"whole M inverse");
  need(inverse(Qnext,editsQ,"Q inverse")===Qraw,"whole Q inverse");
  const newM=definitions(Mnext),newQ=definitions(Qnext),changedM=["source_contract","parent_source","calculate","read_source"];
  same(Object.keys(newM).filter(n=>!(n in oldM)),["nll_client_contract","nll_apply_client_literals","nll_expected_client_readback","nll_read_client_succession"],"exact four helper definitions");
  same(Object.keys(newQ),Object.keys(oldQ),"Q original17 definitions preserved");
  for(const name of Object.keys(oldM)) if(!changedM.includes(name))need(oldM[name]===newM[name],"M untouched whole definition "+name);
  for(const name of Object.keys(oldQ)) if(name!=="source_state")need(oldQ[name]===newQ[name],"Q untouched whole definition "+name);
  need(oldM.run_source===newM.run_source,"all cold-absence/write/read/retention code remains whole unchanged");
  need(newM.source_contract.includes("return final_I, D, ready, OI"),"source_contract keeps exact four-value API");
  need(newM.run_source.includes("parent_source(repository, old_M, old_binding, batch, batch_binding, O, I, parent_output)"),"run ignores added returned proof without argument change");
  need(newQ.final_source_authority.includes("actual_I, actual_D, actual_ready, object_input = M.source_contract(*binding[:7])"),"Q source_contract4 arity unchanged");
  return {
    schema:"heptatorch.nll-client-succession.semantic-patch-plan.v1",
    status:"COMPLETE_TEXT_DELTA_ONLY_REQUIRES_REAL_4403_RUNTIME_BINDING",
    fixed:FIXED,reads,
    edits:{M:editsM,Q:editsQ},
    logical_unbound_text_identities:{M:identity(Mnext),Q:identity(Qnext)},
    original_whole_function_identities:{M:Object.fromEntries(Object.entries(oldM).map(([n,s])=>[n,identity(s)])),Q:Object.fromEntries(Object.entries(oldQ).map(([n,s])=>[n,identity(s)]))},
    successor_whole_function_identities:{M:Object.fromEntries(Object.entries(newM).map(([n,s])=>[n,identity(s)])),Q:Object.fromEntries(Object.entries(newQ).map(([n,s])=>[n,identity(s)]))},
    changed_existing_functions:{M:changedM,Q:["source_state"]},
    new_M_functions:["nll_client_contract","nll_apply_client_literals","nll_expected_client_readback","nll_read_client_succession"],
    unchanged_existing_function_counts:{M:9,Q:16},
    source_contract_return_count:4,materializer_bind_return_count:8,materializer_run_read_argument_count:10,
    parent_source_return_count:8,parent_source_callers:{calculate:"destructures all8",run_source:"same call and ignores result"},
    required_binding:{
      actual_final_SOURCE:["program","input","derivation","ready","manifest","source82","client14","after_runtime","after_counts","whole_complete_parent4400_readback"],
      actual_Batch:["program","input","index8 PNLL six-slot binding","PNLL -> P70 -> P5012 -> P2025 complete explicit chain","natural22/stage21 args preserved","nll-public-4400-history/shared-ua-entry complete old4400 history"],
      actual_before_input_slot:{M:"batch_binding[4][8][2][3][4]",Q:"binding[4][4][8][2][3][4]",whole_equal_to:FIXED.before_source_input},
      actual_OI:"unchanged c2b739 helper bound to real final source82/manifest/runtime/authority; partition dynamically22/30/12/42",
      actual_M_and_MI:["new PREFIX/PROFILE/source_profile","BATCH pins","FINAL_SOURCE pins","ORIGINAL_OBJECT_INPUT pin","MI.fixed KNOWN two added roles","complete runtime union","new14/source13/full aggregate/census descriptors"],
      actual_Q_and_QI:["new PREFIX/PROFILE/M/B/final source pins","three explicit4400 numeric/report gates to actual4403","complete runtime union","all five census fields from real final D","same derived22 original object map","newclient14 bytes351053"],
      actual_Outer_PF_W:["explicit4400 counts to actual4403","same actual M profile across strict equality","new whole pins and exact union","complete original budget/roles/required retained"],
      executable_programs_created:false,full_SOURCE_constructed:false,no_placeholder_pins:true
    },
    preserved:{
      original_Conv_SOURCE_state_and_old14:true,current14_three_complete_changes_eleven_unchanged:true,
      embedded_SOURCE13_three_complete_replacements_ten_historical:true,CLIENT_INPUTS13_schema:true,
      original52_object_helper_unchanged:true,original_all14_limits:true,original_roles_and_required:true,
      original_timers_and_600_seconds:true,physical_source82_and_two_builder_gates:true,
      old_parent_reports_unmodified:true,whole_report_write_read_and_failure_retention:true
    },
    execution:{Python:false,HIA:false,fixture:false,SOURCE:false,closed_entry:false,actual:false,Actions:false,refs:false}
  };
}
