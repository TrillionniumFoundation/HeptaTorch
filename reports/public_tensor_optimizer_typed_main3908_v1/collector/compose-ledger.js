async function composeTypedPublicLedger(I,readWhole,U,G){
 const checks=[],reads=[];
 function need(v,m){if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});}
 async function get(pin){const raw=await readWhole(pin);need(G(raw,U)===pin.blob_sha&&U.identity(raw).bytes===pin.bytes&&U.identity(raw).sha256===pin.sha256,"whole input "+pin.path);reads.push(pin);return JSON.parse(raw);}
 const B=await get(I.binding),N=await get(I.native),C=await get(I.collector),T=await get(I.controls);
 const rows=[],unchanged=[],id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 function add(label,path,before,after,provided,whole=false){
  need(typeof before==="string"&&typeof after==="string","whole before/after "+path);
  if(before===after){unchanged.push({path,whole_before_and_after:id(before)});return;}
  const edits=[];let text=before;
  if(whole)edits.push({ordinal:0,label:"entire exact JSON before/after",offset:0,before,after}),text=after;
  else if(provided&&provided.length&&provided.every(e=>Number.isInteger(e.offset))){
   for(const e of provided){need(text.slice(e.offset,e.offset+e.before.length)===e.before,"input coordinate "+path+"/"+e.ordinal);edits.push({...e,ordinal:edits.length});text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);}
  }else{
   for(const e of provided||[]){let at=0,n=0;while((at=text.indexOf(e.before,at))>=0){
    edits.push({ordinal:edits.length,label:e.label,offset:at,before:e.before,after:e.after});
    text=text.slice(0,at)+e.after+text.slice(at+e.before.length);at+=e.after.length;n++;
   }need(n===(e.count===undefined?1:e.count),"exact complete literal multiplicity "+path+"/"+e.label);}
  }
  need(text===after,"entire forward "+path);
  for(const e of [...edits].reverse()){need(text.slice(e.offset,e.offset+e.after.length)===e.after,"entire inverse coordinate "+path+"/"+e.ordinal);text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}
  need(text===before,"entire inverse "+path);
  rows.push({label,path,current:true,before:{...id(before),complete_utf8:before},after:{...id(after),complete_utf8:after},complete_edits:edits});
 }
 const prefix="tools/public_tensor_optimizer_typed_main3908_v1/package/";
 for(const [name,after] of Object.entries(B.output)){
  let before,edits=[],label="typed package "+name,whole=false;
  if(name.startsWith("heptatorch/_optimizer/")||name==="heptatorch/optim.py"){
   const key=name==="heptatorch/optim.py"?"optim":name.split("/").at(-1).replace(".py","");
   before=B.complete_before.optimizer[key];edits=B.complete_optimizer_edits.filter(e=>e.name===key);
  }else if(name==="heptatorch/tensors.py"){before=B.complete_before.runtime;edits=B.complete_edits.filter(e=>e.name===name);label="own3924 Runtime to typed3924 Runtime";}
  else if(name==="heptatorch/_optimizer_admit.py"){before=B.complete_before.admit;edits=B.complete_edits.filter(e=>e.name===name);}
  else if(name==="heptatorch/profiles/optimizer-state-source-spec.json"){before=B.complete_before.spec;whole=true;}
  else if(name==="heptatorch/profiles/optimizer-state-runtime.json"){before=B.complete_before.pending;whole=true;}
  else if(name==="heptatorch/profiles/optimizer-native-source-contract.json"){before=N.complete_contract_before;whole=true;}
  else before=after;
  add(label,prefix+name,before,after,edits,whole);
 }
 for(const [name,after] of Object.entries(N.output)){
  const before=name==="contract.json"?N.complete_contract_before:N.complete_before[name];
  add("typed native "+name,"tools/current_runtime/main3908_optimizer_typed_native_v1/"+name,before,after,N.complete_edits.filter(e=>e.name===name),name==="contract.json");
 }
 for(const r of C.rows)add(r.label,r.path,r.before.complete_utf8,r.after.complete_utf8,r.complete_edits);
 add("typed explicit interface models","tests/public_tensor_optimizer_typed_main3908_v1/interface_controls.py",T.before.complete_utf8,T.after.complete_utf8,T.complete_edits);
 need(new Set([...rows,...unchanged].map(r=>r.path)).size===rows.length+unchanged.length,"unique complete ledger paths");
 return {schema:"heptatorch.optimizer3924.typed-state.public-native-complete-derivations.v1",scope:"SOURCE_ONLY",actual_Python:false,actual_native:false,actual_Torch:false,rows,unchanged_complete_files:unchanged,complete_checks:checks,checks:checks.length,complete_inputs:reads,metadata_rule:"JSON beforeimages are complete; no source array order is treated as interchangeable."};
}