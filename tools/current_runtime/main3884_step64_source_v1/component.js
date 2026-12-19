function buildMain3884Step64Component(input, identity) {
  let checks=0;
  const need=(v,m)=>{checks++;if(!v)throw Error("main3884 step64 component: "+m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=raw=>identity(raw);
  const ident=x=>({bytes:(x.identity??x.pin??x).bytes,sha256:(x.identity??x.pin??x).sha256});
  const enc=x=>JSON.stringify(x,null,2)+"\n";
  need(input.schema==="heptatorch.current3884-step64.component-inputs.v1","exact input schema");
  need(input.parent_publication==="9dcf7638f34aed44f97ab37365f894eec74dbba0"&&input.donor_publication==="b9fce978e015a616e846d98bddafaba52b2df14b","fixed parent and later donor");
  need(input.source_namespace==="tools/current_runtime/main3884_step64_source_v1","independent namespace");
  need(same(pin(input.parent_source_index.raw),{bytes:2890,sha256:"58316afe7bd408e189a22787ee0b4dbd56dac25e62b8df17eaf8f4ab3c0419e1"}),"complete parent index");
  const parent=JSON.parse(input.parent_source_index.raw);
  need(same(parent.source,{bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"})&&parent.functions===3870,"exact3870 source");
  need(same(ident(input.parent_facts),{bytes:3838139,sha256:"39c1ac14a8b5ec2d773cfdcd39bfc16d95dcf6ee29cbe9f4e3e2dcca84030659"}),"complete parent fact pin");
  need(input.original_source_header==="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n","original header preserved");
  const donor=input.complete_donor_files;
  need(Object.keys(donor).length===39,"complete selected donor39 sources");
  for(const [path,row]of Object.entries(donor)){
    need(row.path===path&&row.ref===input.donor_publication,"donor path/commit "+path);
    need(same(pin(row.raw),ident(row))&&/^[0-9a-f]{40}$/.test(row.blob_sha),"whole donor identity "+path);
  }
  const raw=path=>{need(Object.hasOwn(donor,path),"complete donor "+path);return donor[path].raw;};
  const body=name=>raw("source-v3/functions/"+name+".hepta");
  const old=name=>raw("source-v3/basis-functions/"+name+".hepta");
  need(same(pin(input.original_scoped_parser.raw),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"original scoped parser");
  const P=new Function(input.original_scoped_parser.raw+"\nreturn createScopedSupportReview;")()(identity);
  const parseOne=b=>{const p=P.parse(input.original_source_header+b),ns=Object.keys(p.definitions);need(ns.length===1&&p.definitions[ns[0]]===b,"one complete function");return p;};
  const before=input.parent_complete_basis;
  need(Object.keys(before).length===19,"all19 current basis");
  for(const [name,row]of Object.entries(before)){
    need(row.raw===old(name)&&same(pin(row.raw),ident(row)),"current whole body equals donor basis "+name);
    const p=parseOne(row.raw),f=row.complete_parent_fact;
    need(f.name===name&&same(f.body,pin(row.raw))&&same(f.ABI,p.signatures[name]),"current body/ABI bound to3870 facts "+name);
  }
  function changed(original,changes,label){
    let current=original;const trace=[];
    for(const [ordinal,e]of changes.entries()){
      need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after&&Number.isInteger(e.count)&&e.count>0,"explicit edit "+label);
      const beforeRaw=current,ats=[];let p=0;
      while((p=current.indexOf(e.before,p))>=0){ats.push(p);p+=e.before.length;}
      need(ats.length===e.count,"exact before population "+label+" "+ordinal);
      current=current.split(e.before).join(e.after);
      const afterAts=ats.map((x,i)=>x+i*(e.after.length-e.before.length));
      let cursor=0,rev=[];
      for(const at of afterAts){need(current.slice(at,at+e.after.length)===e.after,"exact edited range "+label);rev.push(current.slice(cursor,at),e.before);cursor=at+e.after.length;}
      rev.push(current.slice(cursor));
      need(rev.join("")===beforeRaw,"coordinate inverse "+label+" "+ordinal);
      need(current.split(e.after).length-1===e.count&&current.split(e.after).join(e.before)===beforeRaw,"global inverse "+label+" "+ordinal);
      trace.push({ordinal,...e,before_source:pin(beforeRaw),after_source:pin(current),before_offsets:ats,after_offsets:afterAts,global_inverse:true,coordinate_inverse:true});
    }
    let inverse=current;
    for(const e of [...trace].reverse()){need(same(pin(inverse),e.after_source),"reverse pin "+label);inverse=inverse.split(e.after).join(e.before);need(same(pin(inverse),e.before_source),"restored pin "+label);}
    need(inverse===original,"whole reverse "+label);return{raw:current,complete_before:original,complete_after:current,edits:trace,global_inverse:true,coordinate_inverse:true};
  }
  const ledger=JSON.parse(raw("source-v3/function-inverses.json"));
  const order=["adam_scalar67_frame_valid","adam_scalar67_versioned_entry","adam_scalar67_ua_entry","adam_scalar67_optimizer_command","adam_scalar67_command","adam_scalar67_step","adam_scalar67_step_loop","adam_scalar67_apply","adam_scalar67_config","adam_scalar67_previous_entry","adam_scalar67_previous_frame_valid","adam_scalar67_power_word","adam_scalar67_exponent_word_valid","adam_scalar67_step_word"];
  const basisNames=["adam_scalar66_frame_valid","adam_scalar66_versioned_entry","adam_scalar66_ua_entry","adam_scalar66_optimizer_command","adam_scalar66_command","adam_scalar66_step","adam_scalar66_step_loop","adam_scalar66_apply","adam_scalar65_config","entry","frame_valid","powcompat_power"];
  const additions={},derivations=[];
  need(Object.keys(ledger.clones).length===12,"all12 donor whole derivations");
  for(let i=0;i<12;i++){
    const target=order[i],basis=basisNames[i],l=ledger.clones[target];
    need(l&&same(pin(old(basis)),l.original),"original derivation pin "+target);
    const d=changed(old(basis),l.changes,target);
    need(d.raw===body(target)&&same(pin(d.raw),l.derived),"complete donor successor "+target);
    additions[target]=d.raw;derivations.push({name:target,basis,donor_path:"source-v3/functions/"+target+".hepta",...d});
  }
  const compose=raw("compose.py");
  for(const [name,label]of [["adam_scalar67_exponent_word_valid","VALIDATOR"],["adam_scalar67_step_word","STEP_WORD"]]){
    const token=label+'="""',start=compose.indexOf(token);
    need(start>=0&&compose.lastIndexOf(token)===start,"complete literal "+label);
    const at=start+token.length,end=compose.indexOf('"""',at);
    need(end>at&&compose.slice(at,end)===body(name),"original HIA literal "+label);
    additions[name]=body(name);derivations.push({name,complete_after:body(name),donor_path:"source-v3/functions/"+name+".hepta",literal_source:pin(compose),literal_offset:at,literal_bytes:end-at,whole_literal_equal:true});
  }
  const replacements={},dispatch=[];
  for(const name of ["entry","frame_valid"]){
    const d=changed(old(name),ledger[name].changes,name);
    need(d.raw===body(name)&&same(pin(d.raw),ledger[name].derived),"complete dispatcher "+name);
    replacements[name]=d.raw;dispatch.push({name,...d});
    const alias="adam_scalar67_previous_"+name;
    need(additions[alias].replace("fn "+alias+"(","fn "+name+"(")===old(name),"complete previous dispatcher retained "+name);
  }
  need(Object.keys(additions).length===14&&same(Object.keys(additions),order),"exact14 append order");
  const fragment=order.map(n=>additions[n]).join("");
  need(same(pin(fragment),ledger.appended),"entire68001-byte donor suffix");
  const candidate=P.parse(input.original_source_header+[replacements.entry,replacements.frame_valid,fragment].join(""));
  need(candidate.functions===16,"two wrappers plus14 helpers");
  const direct=[...new Set(Object.values(candidate.calls).flat().filter(n=>!Object.hasOwn(candidate.definitions,n)))].sort();
  const deps=input.parent_direct_dependency_facts;
  need(deps.length===68&&same([...deps.map(x=>x.name)].sort(),direct),"all68 direct dependency facts");
  const sigs=Object.fromEntries(deps.map(x=>[x.name,x.ABI]));
  for(const [n,s]of Object.entries(candidate.signatures))sigs[n]=s;
  const callRows=[];
  for(const [name,b]of Object.entries(candidate.definitions)){
    const types=P.signatureTypes(b),calls=[];
    for(const line of b.split("\n")){
      if(!line.includes(" = call("))continue;
      const m=/^  (.+) = call\(([^)]*)\) \{"function":"([^"]+)"\}$/.exec(line);
      need(m&&sigs[m[3]],"declared target "+name);
      const args=m[2]?m[2].split(","):[],results=m[1].split(",").map(x=>x.split(":")[1]);
      need(args.every(x=>Object.hasOwn(types,x))&&same(args.map(x=>types[x]),sigs[m[3]][0])&&same(results,sigs[m[3]][1]),"call argument/result ABI "+name+" -> "+m[3]);
      calls.push({instruction:line,target:m[3],ABI:sigs[m[3]]});
    }
    need(calls.length===b.split(" = call(").length-1,"complete calls "+name);
    callRows.push({name,body:pin(b),ABI:candidate.signatures[name],calls});
  }
  for(const name of ["entry","frame_valid"])need(same(candidate.signatures[name],parseOne(old(name)).signatures[name]),"public ABI preserved "+name);
  const validator=additions.adam_scalar67_exponent_word_valid;
  need(validator.includes("effects(trap)")&&validator.includes('{"value":1075}')&&validator.includes('{"value":9218868437227405312}'),"checked shifts and positive finite integral bound");
  const h=input.complete_donor_effect_history;
  for(const x of Object.values(h))need(same(pin(x.raw),ident(x)),"whole original donor failure/fix source");
  const trim=x=>x.slice(x.indexOf("\nfn ")+1);
  need(trim(h.corrected.raw)===validator&&trim(h.original.raw).replace("effects()","effects(trap)")===validator,"only missing-effect declaration corrected in donor history");
  const effect=JSON.parse(h.report.raw);
  need(effect.rows[0].exit_code===2&&effect.rows[0].object.bytes===0&&effect.rows[1].exit_code===0&&effect.native_program_executed===false,"original donor failure preserved");
  for(const [name,row]of Object.entries(input.fixed_torch))need(same(pin(row.raw),ident(row)),"complete fixed Torch source "+name);
  const torch=input.fixed_torch.adam.raw,start=torch.indexOf("def _single_tensor_adam("),end=torch.indexOf("\ndef _multi_tensor_adam(",start);
  need(start>=0&&end>start,"complete single-tensor Adam source");
  const single=torch.slice(start,end);
  for(const t of ["step_t += 1","step = _get_value(step_t)","bias_correction1 = 1 - beta1**step","bias_correction2 = 1 - beta2**step"])need(single.includes(t),"fixed Torch order "+t);
  need(single.indexOf("step_t += 1")<single.indexOf("step = _get_value(step_t)")&&single.slice(single.indexOf("step = _get_value(step_t)")).indexOf("bias_correction1 = 1 - beta1**step")>0,"floating step precedes eager scalar power");
  need(input.fixed_torch.optimizer.raw.includes("return x.item() if isinstance(x, torch.Tensor) else x")&&input.fixed_torch.adamw.raw.includes("class AdamW(Adam)"),"fixed scalar extraction/AdamW");
  need(same(pin(input.complete_Owner.raw),parent.Owner_source)&&same(pin(input.complete_RNG.raw),parent.RNG_source),"unchanged complete Owner/RNG");
  need(same(pin(input.original_four_platform_differences.raw),input.prior_four_platform_math_differences_identity),"four original platform differences preserved");
  const manifest={schema:"heptatorch.current3884-step64.component.v1",parent:parent.source,parent_functions:3870,functions:3884,new_protocol:"HTOPT067",protocol_magic_decimal:"3978420459511174216",legacy_protocols_unchanged:["HTOPT064","HTOPT065","HTOPT066"],old_header_preserved:input.original_source_header,complete_old_dispatchers:{entry:old("entry"),frame_valid:old("frame_valid")},complete_replacements:replacements,complete_additions:additions,append_order:order,append_identity:pin(fragment),complete_derivations:derivations,complete_dispatch_edits:dispatch,complete_original_basis_identities:Object.fromEntries(Object.entries(before).map(([n,v])=>[n,pin(v.raw)])),complete_direct_dependency_facts:deps,complete_call_ABI_rows:callRows,donor_publication:input.donor_publication,donor_files:Object.fromEntries(Object.entries(donor).map(([p,v])=>[p,{blob_sha:v.blob_sha,...pin(v.raw)}])),fixed_torch:{commit:JSON.parse(input.fixed_torch.origin.raw).commit,files:Object.fromEntries(Object.entries(input.fixed_torch).map(([n,v])=>[n,pin(v.raw)])),single_tensor_adam_source:pin(single)},step_domain:{parameter_dtype_codes:[0,4],step_dtype_codes:[0,4],actual_post_add_word:"F32 addf then exact widen32; F64 rmsprop_math_step_word, no integer conversion",optimizer_accepts:"actual updated positive finite integral binary64 word",component_exponent_accepts:"+0 or positive finite integral binary64 word",component_negative_zero_accepted:false,fractional_or_nonfinite_updated_steps_accepted:false,unbounded_integer_step_counter_claimed:false,unchanged_none_gradient_short_circuit:true,unchanged_nonwide_handle_fallback:true,unchanged_error_3_7_9_paths:true},Owner_source:parent.Owner_source,RNG_source:parent.RNG_source,original_native_limits:input.original_native_limits,original_packing_limits:input.original_packing_limits,prior_four_platform_math_differences_identity:input.prior_four_platform_math_differences_identity,original_48_8_cases_changed:false,original_Adam16_gates_changed:false,full_parent_composition_executed:false,complete_parent_body_closure_checked:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,native_image:null,qualification:"HOLD"};
  const report={schema:"heptatorch.current3884-step64.component-review.v1",status:"PASS_EXACT_DONOR_COMPONENT_SOURCE_AND_BIDIRECTIONAL_DERIVATIONS_ONLY",checks,parent:parent.source,new_functions:14,changed_original_functions:["entry","frame_valid"],all19_current_basis_bytes_equal:true,all14_complete_donor_bodies_equal:true,two_complete_original_dispatcher_aliases_preserved:true,all68_current_direct_dependency_ABIs_bound:true,new_call_sites:callRows.reduce((n,x)=>n+x.calls.length,0),original_compiler_failure_preserved:true,donor_numeric_or_native_qualification_transferred:false,complete_donor_suffix:pin(fragment),complete_component:pin(enc(manifest)),full_source_review_pending:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
  return{component:manifest,fragment,dispatchers:replacements,report};
}