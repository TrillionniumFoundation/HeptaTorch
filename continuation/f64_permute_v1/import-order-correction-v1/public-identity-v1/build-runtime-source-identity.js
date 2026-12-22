function buildRuntimeSourceIdentity(inputRaw,B,H){
 const I=JSON.parse(inputRaw),checks=[],need=(ok,label)=>{checks.push({check:label,passed:!!ok});if(!ok)throw Error(label);};
 const enc=x=>JSON.stringify(x,null,2)+"\n",copy=x=>JSON.parse(JSON.stringify(x));
 const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b)),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),pair=p=>({bytes:p.bytes,sha256:p.sha256});
 const raws={};for(const[k,p]of Object.entries(I.inputs)){const raw=B[p.blob_sha];need(typeof raw==="string"&&eq(H.identity(raw),id(p)),"whole fixed "+k);raws[k]=raw;}
 const P=JSON.parse(raws.public),S=JSON.parse(raws.source),N=JSON.parse(raws.native),M=JSON.parse(raws.map),spec=JSON.parse(raws.spec),profile=JSON.parse(raws.profile);
 need(eq(P.candidate_source,S.source)&&eq(S.source,N.candidate_source)&&eq(S.complete_counts,P.source_population)&&eq(S.qualification_only_counts,P.qualification_only_counts)&&eq(S.packing_strategy,P.packing_strategy),"unchanged exact source pair, complete counts and packing");
 need(eq(N.source_contract,I.inputs.source)&&eq(M.source_contract,I.inputs.source)&&eq(M.native_contract,I.inputs.native),"complete current source/native/map joins");
 need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&S.native_execution_enabled===false&&S.native_image===null,"no inherited source or native qualification");
 need(S.source_composition.physical_import_order_correction.changed_function_bodies===0&&S.source_composition.physical_import_order_correction.changed_ABIs===0,"one physical source order correction only");
 need(enc(spec)===raws.spec&&enc(profile)===raws.profile,"whole original JSON writers");
 const paths=[["native_contract_template","identity"],["complete_lowlevel_interface"],["publication","own_MSE_source_contract"],["publication","view44_SOURCE","complete_interface"],["publication","view44_SOURCE","source_interface"]];
 const values=[pair(I.inputs.native),I.inputs.map,I.inputs.source,I.inputs.map,S.source_interface],edits=[],newSpec=copy(spec);
 for(let i=0;i<paths.length;i++){let obj=newSpec;for(const k of paths[i].slice(0,-1)){need(obj&&typeof obj==="object"&&k in obj,"existing whole specification parent");obj=obj[k];}const k=paths[i].at(-1);need(k in obj,"existing exact identity field");edits.push({path:paths[i],before:copy(obj[k]),after:copy(values[i])});obj[k]=copy(values[i]);}
 const specAfterRaw=enc(newSpec),specAfter={...I.inputs.spec,...H.identity(specAfterRaw)},revSpec=copy(newSpec);
 for(const e of [...edits].reverse()){let obj=revSpec;for(const k of e.path.slice(0,-1))obj=obj[k];need(eq(obj[e.path.at(-1)],e.after),"complete exact specification inverse field");obj[e.path.at(-1)]=copy(e.before);}
 need(enc(revSpec)===raws.spec,"whole original specification restored after exactly five identity fields");
 const old="_SPEC = "+JSON.stringify(pair(I.inputs.spec)),neu="_SPEC = "+JSON.stringify(pair(specAfter)),runtime=raws.runtime;
 need(runtime.split(old).length===2&&(runtime.match(/^_SPEC = /gm)||[]).length===1,"exact single original SPEC assignment");
 const after=runtime.replace(old,neu),runtimeAfter={...I.inputs.runtime,...H.identity(after)};
 need(after.split(neu).length===2&&after.replace(neu,old)===runtime&&after.replace(neu,"")===runtime.replace(old,""),"one complete SPEC literal forward/inverse, every other Runtime byte unchanged");
 const offset=H.utf8(runtime.slice(0,runtime.indexOf(old))).length;
 const profileAfter=copy(profile);need(eq(profile.spec,pair(I.inputs.spec))&&profile.activation===null&&profile.native===null,"original pending profile binds old SPEC without active image");profileAfter.spec=pair(specAfter);
 const profileAfterRaw=enc(profileAfter),profilePin={...I.inputs.profile,...H.identity(profileAfterRaw)};profileAfter.spec=copy(profile.spec);need(enc(profileAfter)===raws.profile,"whole pending profile inverse");
 const component={schema:"heptatorch.public.runtime.source-import-order-identity-component.v1",status:"SOURCE_ONLY_NO_IMAGE",canonical_parent_commit:"6db683cf0d09b29b0ae16fd56ebdf4c7956c7868",SOURCE_snapshot:I.SOURCE_snapshot,source_before:P.source_contract,source_after:I.inputs.source,native_before:P.native_contract,native_after:I.inputs.native,map_before:P.source_native_consumer_map,map_after:I.inputs.map,original_public:I.inputs.public,before:id(I.inputs.runtime),after:id(runtimeAfter),complete_before:runtime,complete_after:after,spec_before:I.inputs.spec,spec_after:specAfter,complete_spec_before:raws.spec,complete_spec_after:specAfterRaw,complete_spec_field_edits:edits,unique_literal_edits:[{before:old,after:neu,occurrences:1,source_byte_offset:offset}],unchanged_source:S.source,whole_other_Runtime_bytes_unchanged:true,whole_SPEC_and_Runtime_inverse:true,production_path:I.inputs.runtime.path,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false,constructor:I.program,constructor_input:{path:I.own_path,...H.identity(inputRaw)}};

 need(I.SOURCE_snapshot==="a24b1caec67232f57cc04624359bfe0aac4e1707"&&I.inputs.runtime.blob_sha==="49f9113ece098da52cabaa15c5c8dd61de3b093d"&&I.inputs.spec.blob_sha==="93edd16cd314cc5ddd1fd4d71d70bb9171f11e81","fixed actual parent and current SOURCE snapshot");
 const specKey="heptatorch/profiles/training-source-spec.json";
 const currentPublic=copy(P);currentPublic.installed_package[specKey]=specAfter;currentPublic.source_contract=I.inputs.source;currentPublic.native_contract=I.inputs.native;currentPublic.source_native_consumer_map=I.inputs.map;currentPublic.complete_lowlevel_interface=S.source_interface;
 function parentView(c,p){const q=copy(p);q.installed_package[specKey]=copy(c.spec_before);return q;}
 function validate(c,p,q){
  const require=(ok,label)=>{if(!ok)throw Error(label);};
  require(c.spec_before.blob_sha===I.inputs.spec.blob_sha&&eq(c.before,id(I.inputs.runtime)),"fixed original identities");
  require(eq(H.identity(c.complete_before),c.before)&&eq(H.identity(c.complete_after),c.after),"whole Runtime identities");
  require(eq(H.identity(c.complete_spec_before),id(c.spec_before))&&eq(H.identity(c.complete_spec_after),id(c.spec_after)),"whole specification identities");
  require(c.complete_before===raws.runtime&&c.complete_spec_before===raws.spec,"fixed original bytes");
  require(eq(c.spec_after,p.installed_package[specKey]),"current installed specification identity");
  require(eq(c.complete_spec_field_edits.map(e=>e.path),paths),"exact five allowed specification paths");
  const v=JSON.parse(c.complete_spec_before);
  for(let i=0;i<paths.length;i++){const e=c.complete_spec_field_edits[i];let o=v;for(const k of e.path.slice(0,-1)){require(o&&typeof o==="object"&&k in o,"existing parent");o=o[k];}const k=e.path.at(-1);require(eq(o[k],e.before)&&eq(e.after,values[i]),"exact before and current identity");o[k]=copy(e.after);}
  require(enc(v)===c.complete_spec_after,"whole five-field specification forward");
  for(const e of [...c.complete_spec_field_edits].reverse()){let o=v;for(const k of e.path.slice(0,-1))o=o[k];require(eq(o[e.path.at(-1)],e.after),"exact inverse after");o[e.path.at(-1)]=copy(e.before);}
  require(enc(v)===c.complete_spec_before,"whole specification inverse");
  const a="_SPEC = "+JSON.stringify(pair(c.spec_before)),b="_SPEC = "+JSON.stringify(pair(c.spec_after));
  require(eq(c.unique_literal_edits,[{before:a,after:b,occurrences:1,source_byte_offset:H.utf8(c.complete_before.slice(0,c.complete_before.indexOf(a))).length}]),"one exact SPEC literal declaration");
  require(c.complete_before.split(a).length===2&&c.complete_after.split(b).length===2&&(c.complete_before.match(/^_SPEC = /gm)||[]).length===1&&(c.complete_after.match(/^_SPEC = /gm)||[]).length===1,"unique original and current SPEC");
  require(c.complete_before.replace(a,b)===c.complete_after&&c.complete_after.replace(b,a)===c.complete_before,"whole one-literal Runtime inverse");
  require(eq(q.installed_package[specKey],I.inputs.spec),"fixed parent view specification identity");
  const back=copy(q);back.installed_package[specKey]=copy(p.installed_package[specKey]);require(eq(back,p),"parent view changes no other field");
  return true;
 }

 need(validate(component,currentPublic,parentView(component,currentPublic)),"positive strict identity tail and historical view");
 const controls=[];
 function reject(name,mutate){const c=copy(component),p=copy(currentPublic),q=parentView(c,p);mutate(c,p,q);let failure=null;try{validate(c,p,q);}catch(e){failure=String(e.message||e);}need(failure!==null,"rehash negative: "+name);controls.push({name,rejected:true,failure,current_Runtime_identity:H.identity(c.complete_after),current_SPEC_identity:H.identity(c.complete_spec_after)});}
 reject("additional Runtime method body bytes",(c)=>{c.complete_after=c.complete_after.replace('raise RuntimeError("HeptaTorch Tensor: " + message)','raise ValueError("HeptaTorch Tensor: " + message)');c.after=H.identity(c.complete_after);});
 reject("second SPEC assignment",(c)=>{c.complete_after+="\n_SPEC = "+JSON.stringify(pair(c.spec_after))+"\n";c.after=H.identity(c.complete_after);});
 reject("sixth specification field",(c,p)=>{const x=JSON.parse(c.complete_spec_after);x.unapproved_identity_field=true;c.complete_spec_after=enc(x);c.spec_after={...c.spec_after,...H.identity(c.complete_spec_after)};p.installed_package[specKey]=copy(c.spec_after);const b="_SPEC = "+JSON.stringify(pair(c.spec_after));c.unique_literal_edits[0].after=b;c.complete_after=c.complete_before.replace(c.unique_literal_edits[0].before,b);c.after=H.identity(c.complete_after);});
 reject("wrong parent public specification identity",(c,p,q)=>{q.installed_package[specKey]={...q.installed_package[specKey],bytes:q.installed_package[specKey].bytes+1};});
 reject("extra change in historical public view",(c,p,q)=>{q.profile=q.profile+"-forbidden";});
 reject("altered original Runtime with fresh identities",(c)=>{c.complete_before+="\n";c.before=H.identity(c.complete_before);});
 const componentRaw=enc(component),componentPin={path:I.prefix+"complete-runtime-source-identity-component.json",...H.identity(componentRaw)};
 const captures=[{role:"runtime",before:I.inputs.runtime,pin:runtimeAfter,raw:after},{role:"spec",before:I.inputs.spec,pin:specAfter,raw:specAfterRaw},{role:"pending",before:I.inputs.profile,pin:profilePin,raw:profileAfterRaw},{role:"native_template",before:P.native_template,pin:{...P.native_template,...H.identity(raws.native)},raw:raws.native},{role:"component",before:null,pin:componentPin,raw:componentRaw}];
 return {schema:"heptatorch.public.source-identity.complete-construction-return.v1",actual_CPython:false,actual_native:false,actual_Torch:false,checks,check_count:checks.length,rehash_negative_controls:controls,component:componentPin,captures};
}
