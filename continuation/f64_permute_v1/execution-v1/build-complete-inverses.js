function createPermuteDeclarationInverse(H){
 const encode=x=>JSON.stringify(x,null,2)+"\n",copy=x=>JSON.parse(JSON.stringify(x)),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const counts={E:105,T:35,B:19,pending:0,R19:17,scalar:19,saved:13,view:19,sub12:34,sub18:34,mse20:34};
 const roots={E:["candidate_source","source_population","packing_strategy","complete_lowlevel_interface","native_contract","native_template","runtime_source","installed_package","production_files","basis_files","optimizer_sources","source_contract","f64_mse_mean","cumsum126_gate","f64_mse_reductions","f64_mse_scalar_broadcast","public_installation_contract"],T:["basis_files","complete_component_provenance","required_current_image"],B:["source_publication_commit","source_contract","native_contract","public_contract","installed_roles"],pending:[],R19:["public_installation_contract","source_publication_commit","candidate_source","source_contract","native_contract","runtime_profile","basis_files"],scalar:["public_installation_contract","source_publication_commit","candidate_source","source_contract","native_contract","runtime_profile","basis_files"],saved:["public_installation_contract","parent_scalar_execution","source_publication_commit","candidate_source","native_contract","runtime_profile"],view:["public_installation_contract","parent_scalar_execution","source_publication_commit","candidate_source","native_contract","runtime_profile","basis_files"]};
 for(const role of ["sub12","sub18","mse20"])roots[role]=["source_publication_commit","public_installation_contract","source_contract","native_contract","native_template","candidate_source","typed_gate_contract","image_binding","basis_files"];
 const updates={"source_population/all_calls":[45256,45297],"source_population/changed_units":[13,15],"source_population/external_calls":[31701,31738],"source_population/whole_unchanged_units":[51,49],"packing_strategy/whole_unchanged_units":[51,49],"required_current_image/complete_counts/all_calls":[45256,45297],"required_current_image/complete_counts/changed_units":[13,15],"required_current_image/complete_counts/external_calls":[31701,31738],"required_current_image/complete_counts/whole_unchanged_units":[51,49],"required_current_image/qualification_only_counts/all_calls":[45264,45305],"required_current_image/qualification_only_counts/external_calls":[31708,31745]};
 const additions={"continuation/f64_permute_v1/public-runtime-functional-v1/complete-runtime-functional-component.json":{blob_sha:"6419c9b89bd641bd552d940abc7ea2393569400a",bytes:261627,sha256:"8d8f89baef9482a416f4bb08f8db40ce7daf91f5216797e5734cd94a1d8f8acb"},"continuation/f64_permute_v1/r8-source-rebase-v1/rebased-function-component.json":{blob_sha:"7ae3ccb310372dc6c1bd2b383052c59956ff43d9",bytes:81427,sha256:"7d7d1a0a81ab81a6702605c930163cc8603189759e4462f4e504b51196613d07"},"continuation/f64_permute_v1/public-runtime-functional-v1/profile.json":{blob_sha:"bd9de22d10cd5cb36829c7a21084393c6696debe",bytes:1043,sha256:"a75cd3c20843ced1e1eee060005197fdeec5984376c431d1f98bd0f668230786"}};
 function compare(a,b,path,edits,orders){
  if(same(a,b))return;
  if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){
   const ak=Object.keys(a),bk=Object.keys(b);if(!same(ak,bk))orders.push({path,before_keys:ak,after_keys:bk});
   for(const key of new Set([...ak,...bk])){const pa=Object.hasOwn(a,key),pb=Object.hasOwn(b,key);if(pa&&pb)compare(a[key],b[key],[...path,key],edits,orders);else edits.push({path:[...path,key],before_present:pa,after_present:pb,...(pa?{before:a[key]}:{}),...(pb?{after:b[key]}:{})});}return;
  }
  if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length){for(let k=0;k<a.length;k++)compare(a[k],b[k],[...path,k],edits,orders);return;}
  edits.push({path,before_present:true,after_present:true,before:a,after:b});
 }
 function get(root,path){for(const k of path)root=root[k];return root;}
 function apply(root,edits,orders,forward,need){
  root=copy(root);const source=forward?"before":"after",target=forward?"after":"before";
  for(const e of forward?edits:[...edits].reverse()){const obj=get(root,e.path.slice(0,-1)),key=e.path.at(-1);need(Object.hasOwn(obj,key)===e[source+"_present"]&&(!e[source+"_present"]||same(obj[key],e[source])),"exact edit precondition "+e.path.join("/"));if(e[target+"_present"])obj[key]=copy(e[target]);else delete obj[key];}
  for(const order of orders){const obj=get(root,order.path),keys=order[target+"_keys"];need(same(Object.keys(obj).sort(),[...keys].sort()),"exact ordered object key population");const reordered=Object.fromEntries(keys.map(k=>[k,obj[k]]));if(order.path.length)get(root,order.path.slice(0,-1))[order.path.at(-1)]=reordered;else root=reordered;}return root;
 }
 function build(role,beforeRaw,afterRaw,beforePin,afterPin){
  const checks=[],need=(x,s)=>{if(!x)throw Error(role+": "+s);checks.push(s);};
  need(Object.hasOwn(counts,role),"fixed production role");
  for(const[raw,p,label]of [[beforeRaw,beforePin,"before"],[afterRaw,afterPin,"after"]]){const actual=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>actual[k]===p[k]),"whole physical "+label+" identity");need(encode(JSON.parse(raw))===raw,"complete canonical "+label+" JSON bytes");}
  const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),edits=[],orders=[];compare(before,after,[],edits,orders);
  need(edits.length===counts[role],"exact fixed changed-leaf count");
  for(const e of edits){
   need(roots[role].includes(e.path[0]),"only declared SOURCE identity container "+e.path[0]);
   const path=e.path.join("/"),last=e.path.at(-1);
   if(!e.before_present||!e.after_present){need(role==="E"&&e.path.length===2&&e.path[0]==="basis_files"&&!e.before_present&&e.after_present&&same(e.after,additions[e.path[1]]),"only three fixed new complete permute dependencies");continue;}
   if(["blob_sha","bytes","sha256"].includes(last)){need(last==="bytes"?Number.isSafeInteger(e.before)&&Number.isSafeInteger(e.after)&&e.before>0&&e.after>0:(last==="blob_sha"?/^[a-f0-9]{40}$/:/^[a-f0-9]{64}$/).test(e.before)&&(last==="blob_sha"?/^[a-f0-9]{40}$/:/^[a-f0-9]{64}$/).test(e.after),"complete current identity leaf");continue;}
   if(last==="source_publication_commit"){need(e.before==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80"&&e.after==="1ebef4628e0cc59b9d06803c79077cc79edc4188","exact actual consecutive SOURCE snapshot identities");continue;}
   if(role==="E"&&path==="packing_strategy/changed_units"){const nums=[15,61,19,27,33,48,49,50,51,52,53,54,57],newnums=[15,61,19,27,33,41,48,49,50,51,52,53,54,55,57];need(same(e.before,nums.map(n=>"main_callforward_3908_v1_"+n))&&same(e.after,newnums.map(n=>"main_callforward_3908_v1_"+n)),"exact scalar-relative SOURCE provider population");continue;}
   need((role==="E"||role==="T")&&Object.hasOwn(updates,path)&&same([e.before,e.after],updates[path]),"exact current SOURCE count and no numerical population edit");
  }
  need(orders.length===(role==="E"?1:0),"only one E basis key-order extension");
  if(orders.length)need(same(orders[0].path,["basis_files"])&&orders[0].before_keys.length===252&&orders[0].after_keys.length===255&&same(orders[0].after_keys.filter(k=>!Object.hasOwn(additions,k)),orders[0].before_keys),"all 252 old basis entries preserve their order");
  const forward=encode(apply(before,edits,orders,true,need)),inverse=encode(apply(after,edits,orders,false,need));need(forward===afterRaw&&inverse===beforeRaw,"whole exact UTF8 forward and immediate inverse");
  return {schema:"heptatorch.permute.execution-declaration-complete-inverse.v1",role,before:beforePin,after:afterPin,complete_before_utf8:beforeRaw,complete_after_utf8:afterRaw,complete_inverse_utf8:inverse,complete_identity_and_source_edits:edits,complete_key_order_edits:orders,checks:checks.length,complete_checks:checks,all_original_numerical_controls_and_execution_obligations_preserved:true,actual_CPython:false,actual_native:false,actual_Torch:false};
 }
 return {build};
}
