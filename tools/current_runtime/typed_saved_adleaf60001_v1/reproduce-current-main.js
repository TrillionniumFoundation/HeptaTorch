function reproduceMainCensus(input, H) {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const pin=t=>({bytes:H.utf8(t).length,sha256:H.sha256(H.utf8(t)),git_blob_sha1:H.gitBlob(H.utf8(t))});
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const body=text=>Object.fromEntries([...text.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
  const rename=(text,oldName,newName)=>{const a="fn "+oldName+"(";need(text.startsWith(a)&&text.split(a).length===2,"one declaration");return text.replace(a,"fn "+newName+"(");};
  const once=(text,a,b)=>{need(text.split(a).length===2,"one full old fragment");const n=text.replace(a,b);need(n.split(b).length===2&&n.replace(b,a)===text,"full literal inverse");return n;};
  need(input.schema==="heptatorch.saved-adleaf60001.current-main-census-inputs.v2","input schema");
  need(input.main==="fa111912acc9165225b956e16284feefad056a53","fixed main");
  const old=JSON.parse(input.previous_census_text), oldInputs=JSON.parse(input.previous_routing_inputs_text);
  need(equal(pin(input.previous_census_text),{bytes:1797232,sha256:"65b615db55d61167aa72c2c98f1c5277e8b8231284a8b00665718d6af7e5f979",git_blob_sha1:"cb4bf5b7411f852f7c804c3aff5e7bceaf011c0a"}),"complete old actual census");
  need(equal(pin(input.previous_routing_inputs_text),{bytes:1818800,sha256:"80397c63a17fed560655ae07ca30bfbb479c578bff2f3b149bb7e45fe6b62489",git_blob_sha1:"0e6c4cd7143e8fe4fea3ec0f295aafd17a49dcab"}),"complete old routing input");
  need(old.main===oldInputs.main&&old.main==="0fbcdd8246794b6fac5c4ac77bce7baaa0b5e64d","old fixed main");
  const current=input.current_inputs, prefix="tools/current_runtime/";
  need(Object.keys(oldInputs.current_inputs).length===54&&Object.keys(current).length===80,"complete current eighty");
  for(const[n,t]of Object.entries(oldInputs.current_inputs))need(current[n]===t,"all fifty-four prior source bodies unchanged "+n);
  const beforeDir=Object.fromEntries(input.previous_directory_entries.map(x=>[x.name,x]));
  const afterDir=Object.fromEntries(input.current_directory_entries.map(x=>[x.name,x]));
  need(Object.keys(afterDir).length===input.current_directory_entries.length&&input.current_directory_entries.length===588,"complete current directory census");
  need(Object.keys(beforeDir).every(n=>afterDir[n]),"no lost previous package");
  const changed=Object.keys(afterDir).filter(n=>!beforeDir[n]||afterDir[n].sha!==beforeDir[n].sha).sort();
  const expected=["layout_actual_corrections_v1","rankn_roll_actual_v1","rankn_rot90_v1","typed_backward_chain_v1","typed_empty_backward_v1","typed_sgd_ieee_v1","typed_training_v1","typed_view_readonly_v1","unified_autograd_v1"].sort();
  need(equal(changed,expected)&&equal(Object.keys(input.changed_trees).sort(),expected),"all nine changed/new main packages");
  const selected=[];
  for(const name of changed){
    const tree=input.changed_trees[name];
    need(tree.sha===afterDir[name].sha&&tree.truncated===false,"whole current subtree "+name);
    for(const e of tree.tree){
      if(e.type!=="blob"||/^(upstream|reports|evidence)\//.test(e.path)||!/\.(py|js|hepta)$/.test(e.path))continue;
      const p=prefix+name+"/"+e.path;
      need(typeof current[p]==="string"&&pin(current[p]).git_blob_sha1===e.sha&&pin(current[p]).bytes===e.size,"whole current tree source "+p);
      selected.push(p);
    }
  }
  need(selected.length===32&&new Set(selected).size===32,"all selected changed-package code");
  need(equal([...new Set([...Object.keys(oldInputs.current_inputs),...selected])].sort(),Object.keys(current).sort()),"exact full eighty-source population");
  const registry=JSON.parse(current["tools/protocol_extensions_v1/registry.json"]);
  need(pin(current["tools/protocol_extensions_v1/registry.json"]).git_blob_sha1==="10cd5cd50596f41f318f5b8ce51bff6a70a68555","entire current original registry");
  need(equal(registry.scope,[225,226,227,228,229])&&registry.unlisted_opcodes_allocated===false,"registry scope");
  need(registry.extensions.find(x=>x.opcode===228).handler==="rankn_roll228_command"&&registry.extensions.find(x=>x.opcode===229).handler==="tsgd229_command","retained 228/229 owners");
  const routes={};
  for(const[n,r]of Object.entries(old.all_route_entries)){
    need(equal(pin(r.text),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1}),"old complete route identity "+n);
    routes["prior/"+n]=r.text;
  }
  const base=Object.fromEntries(Object.entries(old.all_route_entries).filter(([n])=>n.startsWith("unified2191/")).map(([n,r])=>[n.slice("unified2191/".length),r.text]));
  const sgd=Object.fromEntries(Object.entries(old.all_route_entries).filter(([n])=>n.startsWith("typed_sgd229/")).map(([n,r])=>[n.slice("typed_sgd229/".length),r.text]));
  need(Object.keys(base).length===217&&Object.keys(sgd).length===219,"full previous command populations");
  const target="u1542_rankn_adview_command", command=sgd[target];
  need(pin(command).bytes===6990&&pin(command).sha256==="34089ec29b5eec5d6cf35a25af570b461bdd03bf513ffa7a2851807c7b171478","exact inherited211");
  const ro=current[prefix+"typed_view_readonly_v1/compose.py"];
  const a='  lnode:u64 = call(ls,lhandle) {"function":"u1542_rankn_adview_lookup"}';
  const b='  lnode:u64 = call(ls,lhandle,laction) {"function":"view_ro211_lookup"}';
  need(ro.includes("old=b'"+a+"'")&&ro.includes("new=b'"+b+"'")&&ro.includes('changed==[target]')&&ro.includes('complete byte-for-byte parent inverse'),"full current readonly change declaration");
  const training={...sgd,[target]:once(command,a,b),view_ro211_previous_command:rename(command,target,"view_ro211_previous_command")};
  need(Object.keys(training).length===220,"whole current readonly command population");
  for(const[n,t]of Object.entries(training))routes["typed-training2203-and-empty2210/"+n]=t;
  const roll=body(current[prefix+"rankn_roll_actual_v1/command.hepta"]).command;
  const oldRoll=body(current[prefix+"rankn_roll_v1/command.hepta"]).command;
  const corrected=once(once(oldRoll,'{"function":"rankn_roll228_command"}','{"function":"rankn_roll_actual228_command"}'),
    '{"function":"rankn_roll228_previous_command"}','{"function":"rankn_roll_actual228_previous_command"}');
  need(corrected===roll,"actual roll router retains complete inherited form");
  routes["roll-actual2130/command"]=roll;
  routes["roll-actual2130/rankn_roll_actual228_previous_command"]=rename(oldRoll,"command","rankn_roll_actual228_previous_command");
  const oldHandler=body(current[prefix+"rankn_roll_v1/rankn_roll228_command.hepta"]).rankn_roll228_command;
  const newHandler=body(current[prefix+"rankn_roll_actual_v1/rankn_roll_actual228_command.hepta"]).rankn_roll_actual228_command;
  need(once(rename(oldHandler,"rankn_roll228_command","rankn_roll_actual228_command"),'{"function":"rankn_roll228_tensor"}','{"function":"rankn_roll_actual228_tensor"}')===newHandler,"complete actual roll handler derivation");
  routes["roll-actual2130/rankn_roll_actual228_command"]=newHandler;
  const changes=body(current[prefix+"typed_empty_backward_v1/changes.hepta"]), extras=body(current[prefix+"typed_empty_backward_v1/kernels.hepta"]);
  need(equal(Object.keys(changes),["tb220_grad_valid","tb221_contiguous","tb220_backward","tb221_vjp_tensor","tb221_vjp_admit","tsgd229_step"]),"all six empty changes");
  need(Object.keys(extras).length===7&&!Object.keys({...changes,...extras}).some(n=>/command|family/.test(n)),"empty successor changes no command or family body");
  need(current[prefix+"typed_empty_backward_v1/compose.py"].includes("new_opcodes=[]"),"empty declaration no new opcode");
  const ieee=current[prefix+"typed_sgd_ieee_v1/compose.py"];
  need(ieee.includes('changed==["tsgd229_value","tsgd229_finite"]')&&ieee.includes("wire_router_and_response=True"),"IEEE changes only numeric bodies");
  const authored={};
  for(const[p,t]of Object.entries(current))if(p.endsWith(".hepta"))for(const[n,b]of Object.entries(body(t)))if(/command|emit/.test(n))authored[p+"::"+n]=b;
  for(const[n,t]of Object.entries(authored))routes["current-authored/"+n]=t;
  for(const[p,t]of Object.entries(current)){
    need(!/\{"value"\s*:\s*60001\}/.test(t),"unallocated selected opcode in source "+p);
    need(!/saved_adleaf60001_|HTAD6001|0x3130303644415448|3544385916372079688/.test(t),"selected namespace and Hold magic absent "+p);
  }
  for(const[n,t]of Object.entries(routes))need(!/\{"value"\s*:\s*60001\}/.test(t),"selected opcode absent in complete route "+n);
  need(input.original_registry_sdk_content===current["tools/protocol_extensions_v1/registry.json"],"fresh current-registry complete read");
  return {schema:"heptatorch.saved-adleaf60001.current-main-command-census.v2",status:"PASS_FIXED_MAIN_COMPLETE_ROUTE_SOURCE_CENSUS",
    main:input.main,previous_main:old.main,original_registry:pin(current["tools/protocol_extensions_v1/registry.json"]),
    prior_sources_unchanged:54,current_complete_sources:80,changed_packages:changed,changed_package_source_members:32,
    inherited_unified_commands:217,inherited_sgd_commands:219,current_typed_training_commands:220,
    original_roll228_retained:true,actual_roll228_three_complete_derivations:true,empty_changes_without_new_routes:Object.keys(changes),
    selected_wire:60001,selected_namespace:"saved_adleaf60001_",selected_hold_magic:"3544385916372079688",
    all_route_entries:Object.fromEntries(Object.entries(routes).map(([n,t])=>[n,{...pin(t),text:t}])),
    all_current_source_identities:Object.fromEntries(Object.entries(current).map(([n,t])=>[n,pin(t)])),
    complete_directory_roots:{previous_entries:input.previous_directory_entries.length,current_entries:588},
    partial_compare_API_not_used_to_claim_complete_tree:true,
    current_main_numerical_kernels_not_compiled_or_executed:true,current_main_image16_not_inherited:true,
    registered_source:{bytes:6749142,sha256:"7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25",git_blob_sha1:"db859d68c290705431888422c8eaa18e17787748"},
    actual_saved_candidate_image_limit_bytes:8388608,
    scope:"Full previously constructed command populations, complete current authored routers and complete read-only/roll command derivations at the fixed main, with whole source/tree identities. Allocation does not merge the Saved candidate with current main or claim current-main numeric qualification.",
    future_main_requires_new_check:true};
}
