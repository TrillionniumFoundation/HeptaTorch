return async function reviewFiveCapacityPreimages(IO,H,C) {
  const checks=[], facts=[], raws=new Map();
  const ok=(v,m)=>{if(!v)throw Error(m); checks.push(m);};
  const sortValue=v=>Array.isArray(v)?v.map(sortValue):(v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sortValue(v[k])])):v);
  const same=(a,b)=>JSON.stringify(sortValue(a))===JSON.stringify(sortValue(b));
  const three=v=>({blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256});
  const expected=v=>Object.fromEntries(Object.keys(v).filter(k=>["blob_sha","bytes","sha256"].includes(k)).map(k=>[k,v[k]]));
  const matches=(actual,descriptor)=>Object.keys(expected(descriptor)).every(k=>actual[k]===descriptor[k]);
  const list=[...C.metadata,...C.function_files.map(x=>x.pin),...C.units.flatMap(x=>x.physical),C.baseline.input,C.baseline.derivation,C.pool.derivation,C.pool.unit,C.recovery_input,C.export_manifest];
  ok(list.length===74,"74 complete logical source inputs are declared");
  ok(new Set(list.map(p=>p.path)).size===74,"all logical source paths are unique");
  for(let at=0;at<list.length;at+=4){
    const batch=list.slice(at,at+4);
    const got=await Promise.all(batch.map(async p=>{const r=await IO.read(p);return typeof r==="string"?r:r.raw;}));
    for(let j=0;j<batch.length;j++){
      const p=batch[j],raw=got[j];
      ok(typeof raw==="string","whole UTF8 source: "+p.path);
      const id=H.identity(raw);ok(same(id,three(p)),"three exact identities: "+p.path);
      raws.set(p.path,raw);facts.push({...p});
    }
  }
  const json=p=>JSON.parse(raws.get(p.path));
  const I=json(C.baseline.input),D=json(C.baseline.derivation),PD=json(C.pool.derivation),RI=json(C.recovery_input),EM=json(C.export_manifest);
  ok(same(I.source82,D.source82_after),"MODE input and derivation declare the same complete source82");
  ok(Object.keys(I.source82).length===82,"MODE exact source82 descriptor population");
  ok(same(PD.parent_input,C.baseline.input)&&same(PD.parent_derivation,C.baseline.derivation),"Pool directly binds the fixed MODE input and derivation");
  ok(same(PD.source82_before,D.source82_after),"Pool complete before source82 equals MODE after source82");
  ok(same(PD.client14,D.client14),"Pool preserves the entire separate client14 descriptor domain");
  const parse=(raw,label)=>{
    const re=/^fn ([^\s(]+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm;
    const out={},order=[];
    for(const m of raw.matchAll(re)){
      ok(!Object.prototype.hasOwnProperty.call(out,m[1]),"unique full definition: "+label+"/"+m[1]);
      out[m[1]]={body:m[0],header:m[0].slice(0,m[0].indexOf("\n")),offset:H.utf8(raw.slice(0,m.index)).length};
      order.push(m[1]);
    }
    ok(order.length===(raw.match(/^fn [^\n]* entry\([^\n]*\)$/gm)||[]).length,"all full definitions parsed: "+label);
    return {out,order};
  };
  const U={},unitFacts=[];
  for(const u of C.units){
    const raw=u.physical.map(p=>raws.get(p.path)).join("");
    ok(same(H.identity(raw),u.identity),"selected whole unit exactly reconstructed: "+u.name);
    ok(matches(u.identity,D.source82_after[u.source_path]),"selected whole unit matches MODE source82: "+u.name);
    for(const p of u.physical)ok(I.files.some(f=>same(f,p)),"selected unit carrier occurs in complete MODE input: "+p.path);
    if(u.physical.length>1){
      const er=EM.domains.parent82[u.source_path];
      ok(same(three(er.original),u.identity),"original export declares unit20 complete identity");
      ok(er.parts.length===u.physical.length,"unit20 complete part population");
      let offset=0;
      er.parts.forEach((part,i)=>{
        ok(part.offset===offset&&same(three(part),three(u.physical[i])),"unit20 exact complete part and offset "+i);
        ok(same(RI.parts[part.blob_sha],u.physical[i]),"unit20 part is a fixed original recovery input "+i);
        offset+=part.bytes;
      });
      ok(offset===u.identity.bytes,"unit20 parts exactly cover its whole body");
    }
    U[u.name]={...parse(raw,u.name),raw};
    unitFacts.push({name:u.name,source_path:u.source_path,identity:u.identity,physical:u.physical,complete_defined_functions:U[u.name].order.length});
  }
  ok(C.units.length===6&&unitFacts.reduce((s,u)=>s+u.complete_defined_functions,0)===620,"six whole MODE units contain 620 parsed definitions");
  const meta=new Map(C.metadata.map(p=>[p.path,p]));
  const capsuleVariants=[],endpoints=new Map();
  for(const row of C.function_files){
    const root="tools/current_runtime/"+row.capsule+"/",raw=raws.get(row.pin.path);
    ok(row.pin.path===root+row.desc.path,"endpoint exact capsule-relative path "+row.pin.path);
    ok(matches(H.identity(raw),row.desc),"endpoint original source descriptor "+row.pin.path);
    const parsed=parse(raw,"endpoint:"+row.pin.path);
    ok(parsed.order.length===1&&parsed.order[0]===row.name&&parsed.out[row.name].body===raw,"complete single function with no omitted prefix or suffix "+row.pin.path);
    if(row.capsule==="ordinary_f32_capacity_forward_clone_r46_v1"){
      const M=json(meta.get(root+"PUBLIC_MANIFEST.json"));
      ok(same(expected(M.files[row.desc.path]),expected(row.desc)),"forward-clone complete public manifest endpoint "+row.pin.path);
    }else{
      const S=json(meta.get(root+"SOURCE_INDEX.json")),V=S.variants[row.variant];
      const declaration=row.kind==="new"?V.added[row.name].definition:V.changed[row.name][row.kind];
      const owner=row.kind==="new"?V.added[row.name].owner:V.changed[row.name].owner;
      ok(same(declaration,row.desc)&&owner===row.owner,"original source index whole endpoint and owner "+row.pin.path);
    }
    endpoints.set(row.capsule+"/"+row.variant+"/"+row.name+"/"+row.kind,row);
  }
  ok(C.function_files.length===45,"all 45 original complete endpoint files were read");
  const comparisons=[];
  for(const e of C.expected_comparison){
    const key=e.capsule+"/"+e.variant+"/"+e.name,group=C.function_files.filter(x=>x.capsule===e.capsule&&x.variant===e.variant&&x.name===e.name);
    const row=k=>group.find(x=>x.kind===k);
    const before=row("before"),after=row("after"),added=row("new"),current=U[e.owner].out[e.name];
    const B=before?raws.get(before.pin.path):null,A=after?raws.get(after.pin.path):null,N=added?raws.get(added.pin.path):null;
    let state;
    if(!current)state="not-defined-in-declared-owner";
    else if(before&&current.body===B)state="before";
    else if(after&&current.body===A)state="after";
    else if(added&&current.body===N)state="after-added";
    else state="neither";
    ok(state===e.state,"whole-function classification "+key+" = "+state);
    if(current)ok(same(H.identity(current.body),e.current),"whole current function exact identity "+key);
    for(const [kind,item] of [["before",before],["after",after],["added",added]])if(item)ok(same(item.pin,e[kind]),"complete "+kind+" pin "+key);
    const endpointHeaders=group.map(x=>raws.get(x.pin.path).split("\n")[0]);
    if(before&&after)ok(endpointHeaders.every(x=>x===endpointHeaders[0]),"original endpoint header unchanged "+key);
    if(current&&(state==="before"||state==="after"||state==="after-added"))ok(current.header===endpointHeaders[0],"matched current complete header "+key);
    comparisons.push({
      capsule:e.capsule,variant:e.variant,name:e.name,owner:e.owner,state,
      current:current?{...H.identity(current.body),offset:current.offset,header:current.header}:null,
      before:before?.pin||null,after:after?.pin||null,added:added?.pin||null,
      declared_owner_full_definition_count:U[e.owner].order.length,
      current_name_token_occurrences:U[e.owner].raw.split(e.name).length-1,
      scope:state==="not-defined-in-declared-owner"?"No definition in the complete declared owner unit; no global aggregate absence claim.":"Exact complete function text comparison in the declared current unit."
    });
  }
  const counts=comparisons.reduce((a,x)=>(a[x.state]=(a[x.state]||0)+1,a),{});
  ok(same(counts,C.expected_counts.states),"all 24 classification states match the exact expected distribution");
  ok(new Set(comparisons.map(x=>x.name)).size===22,"24 variant rows contain 22 distinct target names");
  ok(new Set(comparisons.map(x=>x.capsule+"/"+x.variant)).size===7,"five directories contain seven inspected variants");
  const helperName="capacity_f32_elu_celu_gelu_forward_r46_v1";
  const shared=comparisons.filter(x=>x.name===helperName);
  ok(shared.length===3,"one helper overlaps forward introduction and two later candidates");
  const helperRaw=U.scan3920v1_16.out[helperName].body;
  const shrink=shared.find(x=>x.variant==="unit16-shrink"),pure=shared.find(x=>x.variant==="pure"),forward=shared.find(x=>x.variant==="forward");
  ok(helperRaw===raws.get(shrink.before.path)&&helperRaw===raws.get(pure.before.path)&&helperRaw===raws.get(forward.added.path),"common 7868-byte helper is forward's new body and both later candidate preimages");
  ok(raws.get(shrink.after.path)!==raws.get(pure.after.path),"shrink and pure replace the same complete helper with distinct bodies");
  const forwarding=U.silu_inplace_f32_forward_v1.out.capacity_f32_pointwise_forward_r46_v1;
  ok(forwarding.body.includes('{"function":"capacity_f32_pointwise_parameter_forward_r46_v1"}'),"current shared-forward helper delegates to the later parameterized helper");
  ok(H.identity(forwarding.body).bytes===390,"current forwarding helper whole body is 390 bytes");
  const parameterized=U.silu_inplace_f32_forward_v1.out.capacity_f32_pointwise_parameter_forward_r46_v1;
  ok(!!parameterized,"complete later parameterized helper is defined in the same fully read unit");
  const poolRaw=raws.get(C.pool.unit.path),poolParsed=parse(poolRaw,"Pool_after_unit19"),before19=U.scan3920v1_19;
  ok(same(H.identity(poolRaw),three(C.pool.unit))&&matches(H.identity(poolRaw),PD.source82_after["tools/current_runtime/source/units/scan3920v1_19.hepta"]),"Pool whole unit19 matches its declared after source82");
  ok(same(before19.order,poolParsed.order),"Pool preserves all complete unit19 function names and order");
  const changed=before19.order.filter(name=>before19.out[name].body!==poolParsed.out[name].body);
  ok(same(changed,["pool2d"]),"Pool changes exactly pool2d among all 105 whole unit19 definitions");
  ok(same(H.identity(before19.out.pool2d.body),PD.changed_function.before)&&same(H.identity(poolParsed.out.pool2d.body),PD.changed_function.after),"Pool whole-function before and after identities");
  ok(before19.raw.replace(before19.out.pool2d.body,poolParsed.out.pool2d.body)===poolRaw,"Pool whole unit19 exact forward replacement");
  ok(poolRaw.replace(poolParsed.out.pool2d.body,before19.out.pool2d.body)===before19.raw,"Pool whole unit19 exact inverse replacement");
  const sourceChanges=Object.keys(PD.source82_before).filter(k=>!same(PD.source82_before[k],PD.source82_after[k]));
  ok(same(sourceChanges.sort(),["tools/current_runtime/source/manifest.json","tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/units/scan3920v1_19.hepta"].sort()),"Pool declared source82 differs only in runtime, manifest and unit19");
  for(const c of comparisons){
    if(c.owner==="scan3920v1_19"){
      const m=before19.out[c.name],p=poolParsed.out[c.name];
      ok((!m&&!p)||(!!m&&!!p&&m.body===p.body),"Pool carries forward this complete located target unchanged: "+c.name);
    }else{
      const path=C.units.find(u=>u.name===c.owner).source_path;
      ok(same(PD.source82_before[path],PD.source82_after[path]),"Pool retains this selected whole unit identity: "+path);
    }
  }
  for(const cap of C.fixed_main.capsules){
    const root="tools/current_runtime/"+cap.name+"/";
    if(cap.name==="ordinary_f32_capacity_forward_clone_r46_v1"){
      const Q=json(meta.get(root+"QUALIFICATION.json")),B=json(meta.get(root+"SOURCE_BUNDLE.json"));
      capsuleVariants.push({capsule:cap.name,variants:["clone","forward"],declared_parent_native:Q.parent,declared_parent_runtime:B.files["parent/basis/tools/current_runtime/source/runtime.hepta"],source_only_metadata:Q.behavior_qualified===false,qualification_transferred:false});
    }else{
      const S=json(meta.get(root+"SOURCE_INDEX.json"));
      capsuleVariants.push({capsule:cap.name,variants:Object.keys(S.variants),declared_parent:S.parent,source_only_metadata:S.behavior_qualified===false,qualification_transferred:false});
    }
  }
  const independentCandidateGroups=[
    {capsule:"ordinary_f32_capacity_unit16_shrink_r46_v1",variant:"unit16-shrink",whole_before_matches:2,ready_to_apply:false,reason:"Both exact complete preimages are present; shared helper overlaps the pure candidate. Caller/effect/import/combined-source gates have not been executed here."},
    {capsule:"ordinary_f32_capacity_pure_shared_forward_r46_v1",variant:"pure",whole_before_matches:4,ready_to_apply:false,reason:"All four exact complete preimages are present; the unit16 helper overlaps shrink and has a different replacement."},
    {capsule:"ordinary_f32_capacity_gather_concat_r46_v1",variant:"gather-concat-cfg",whole_before_matches:2,ready_to_apply:false,reason:"Both exact complete preimages are present and target names are disjoint from shrink/pure. This is source location, not a new execution or caller/effect qualification."}
  ];
  const definitionsRead=unitFacts.reduce((s,u)=>s+u.complete_defined_functions,0)+poolParsed.order.length;
  return {
    schema:"heptatorch.f32-five-capacity-preimage-review.findings.v1",
    status:"PASS_COMPLETE_SELECTED_SOURCE_PREIMAGE_LOCATION_ONLY",
    baseline:{input:C.baseline.input,derivation:C.baseline.derivation,source_runtime:I.source_runtime,declared_source_counts:I.source_counts,scope:"MODE/POST source82 descriptors plus six complete selected source units; not a reconstructed complete aggregate."},
    pool_carry_forward:{derivation:C.pool.derivation,unit:C.pool.unit,only_changed_definition:"pool2d",complete_unit19_forward_and_inverse_equal:true,all_inspected_targets_unchanged:true,other_unit_bodies_not_reread:true},
    fixed_main:C.fixed_main,
    whole_input_facts:facts,
    whole_input_summary:{logical_files:facts.length,logical_bytes:facts.reduce((s,p)=>s+p.bytes,0),unique_blobs:new Set(facts.map(p=>p.blob_sha)).size,unique_bytes:[...new Map(facts.map(p=>[p.blob_sha,p])).values()].reduce((s,p)=>s+p.bytes,0)},
    selected_units:unitFacts,complete_selected_definitions_including_pool_after:definitionsRead,
    original_capsule_domains:capsuleVariants,comparisons,state_counts:counts,available_preimage_groups:independentCandidateGroups,
    duplicate_or_diverged:[
      {variant:"forward-clone/forward",state:"Already present: three complete after functions and two complete added helpers.",repeat_application:false},
      {variant:"forward-clone/clone",state:"Already present: complete clone after function.",repeat_application:false},
      {variant:"pure-shared/shared-forward",state:"Six complete entry functions equal after bodies; the added helper has a later 390-byte forwarding implementation.",repeat_application:false,current_helper:{identity:H.identity(forwarding.body),body:forwarding.body},callee:{name:"capacity_f32_pointwise_parameter_forward_r46_v1",identity:H.identity(parameterized.body),header:parameterized.header}},
      {variant:"pool-dropout-cfg",state:"None of the three original target definitions occurs in its declared current owner unit.",repeat_application:false,global_absence_proved:false}
    ],
    overlap:{name:helperName,current:H.identity(helperRaw),introduced_by:forward.added,shrink_before:shrink.before,pure_before:pure.before,shrink_after:shrink.after,pure_after:pure.after,complete_before_equal:true,complete_after_equal:false,savings_may_be_summed:false},
    qualification:C.qualification,limits:C.limits,
    provenance_boundary:"Capsule parent metadata represents different source/native domains. No historical image savings, native pass, semantic/effect/caller pass, or candidate capacity qualification is inherited.",
    checks_complete:checks,check_count:checks.length
  };
};
