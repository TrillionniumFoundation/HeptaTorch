function composeMain3884Step64Source(parentSource, componentRaw, factsRaw, identity) {
  let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("main3884 complete composition: "+m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=raw=>identity(raw);
  need(same(pin(componentRaw),{bytes:477385,sha256:"593acf9679854b60b679a2cb0cbd19b288fcbf56390f432ca3393e8bef1a6e9a"}),"frozen complete component");
  need(same(pin(factsRaw),{bytes:3838139,sha256:"39c1ac14a8b5ec2d773cfdcd39bfc16d95dcf6ee29cbe9f4e3e2dcca84030659"}),"frozen complete original facts");
  const C=JSON.parse(componentRaw),F=JSON.parse(factsRaw);
  need(same(pin(parentSource),C.parent)&&same(F.source,C.parent),"complete original parent source");
  need(/^[\x00-\x7f]*$/.test(parentSource)&&parentSource.startsWith(C.old_header_preserved),"complete original ASCII/header");
  function parse(raw){
    const h=raw.slice(0,raw.indexOf("\n")+1);need(h===C.old_header_preserved,"unchanged complete original header");
    const matches=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n/gm)],map={};let cursor=h.length;
    for(const m of matches){need(m.index===cursor&&!Object.hasOwn(map,m[1]),"complete disjoint unique named body "+m[1]);map[m[1]]={raw:m[0],offset:m.index};cursor=m.index+m[0].length;}
    need(cursor===raw.length&&matches.length>0,"all whole source bytes parsed");return map;
  }
  const before=parse(parentSource),names=Object.keys(before);
  need(names.length===3870&&same(names,F.core.map(x=>x.name)),"all3870 parent bodies in original order");
  const facts=Object.fromEntries(F.core.map(x=>[x.name,x]));
  for(const n of names)need(same(pin(before[n].raw),facts[n].body),"complete original fact "+n);
  need(Object.keys(C.complete_additions).length===14&&same(Object.keys(C.complete_additions),C.append_order),"exact14 appended donors");
  for(const n of C.append_order)need(!before[n],"no original name collision "+n);
  const edits=Object.entries(C.complete_replacements).map(([name,after])=>{
    const old=C.complete_old_dispatchers[name],r=before[name];need(r&&r.raw===old,"exact old public dispatcher "+name);
    need(parentSource.indexOf(old)===r.offset&&parentSource.lastIndexOf(old)===r.offset,"unique complete old dispatcher "+name);
    return{name,before:old,after,before_offset:r.offset};
  }).sort((a,b)=>a.before_offset-b.before_offset);
  need(edits.length===2,"two and only two original replacements");
  let cursor=0,delta=0;const segments=[],coordinates=[];
  for(const e of edits){need(e.before_offset>=cursor,"disjoint original edit ranges");segments.push(parentSource.slice(cursor,e.before_offset),e.after);
    coordinates.push({...e,after_offset:e.before_offset+delta,before_identity:pin(e.before),after_identity:pin(e.after)});
    cursor=e.before_offset+e.before.length;delta+=e.after.length-e.before.length;}
  segments.push(parentSource.slice(cursor));const changed=segments.join(""),fragment=C.append_order.map(n=>C.complete_additions[n]).join("");
  need(same(pin(fragment),C.append_identity),"whole donor appended suffix");
  const source=changed+fragment,after=parse(source);
  need(Object.keys(after).length===3884&&same(Object.keys(after),names.concat(C.append_order)),"all3884 functions and exact order");
  const preserved=[];
  for(const n of names){const row=after[n];need(row,"all original functions retained "+n);
    if(C.complete_replacements[n])need(row.raw===C.complete_replacements[n],"exact complete changed body "+n);else need(row.raw===before[n].raw,"original complete body unchanged "+n);
    preserved.push({name:n,before_offset:before[n].offset,after_offset:row.offset,before:pin(before[n].raw),after:pin(row.raw),unchanged:row.raw===before[n].raw,ABI: facts[n].ABI});}
  for(const n of C.append_order)need(after[n].raw===C.complete_additions[n],"entire donor appended body "+n);
  for(const [n,expected]of Object.entries(C.complete_original_basis_identities))need(same(pin(before[n].raw),expected),"all19 entire current basis "+n);
  const suffixOffset=changed.length;need(source.slice(suffixOffset)===fragment,"exact appended range");
  let globalInverse=source.slice(0,suffixOffset);
  for(const e of [...coordinates].reverse()){need(globalInverse.split(e.after).length-1===1,"one complete inverse body "+e.name);globalInverse=globalInverse.replace(e.after,e.before);}
  need(globalInverse===parentSource,"entire global source inverse");
  let offset=0;const inverseParts=[];
  for(const e of coordinates){need(changed.slice(e.after_offset,e.after_offset+e.after.length)===e.after,"complete coordinate changed body");inverseParts.push(changed.slice(offset,e.after_offset),e.before);offset=e.after_offset+e.after.length;}
  inverseParts.push(changed.slice(offset));need(inverseParts.join("")===parentSource,"entire coordinate source inverse");
  const direct=[];
  for(const row of C.complete_direct_dependency_facts){need(before[row.name]&&same(pin(before[row.name].raw),row.body)&&same(row.ABI,facts[row.name].ABI),"complete actual direct dependency body/ABI "+row.name);
    direct.push({name:row.name,original_whole_offset:before[row.name].offset,current_whole_offset:after[row.name].offset,complete_current_body:after[row.name].raw,body:pin(after[row.name].raw),ABI:row.ABI,complete_direct_calls:row.calls,original_body_unchanged:after[row.name].raw===before[row.name].raw});}
  const proof={schema:"heptatorch.current3884-step64.whole-composition.v1",status:"PASS_COMPLETE_PARENT_AND_DONOR_BODIES_WHOLE_BIDIRECTIONAL_COMPOSITION_ONLY",
    parent:pin(parentSource),source:pin(source),component:pin(componentRaw),facts:pin(factsRaw),parent_functions:3870,functions:3884,original_header_unchanged:true,
    changed_original_functions:edits.map(x=>x.name),unchanged_original_functions:3868,added_functions:C.append_order,
    complete_dispatch_body_coordinates:coordinates,complete_original_body_bindings:preserved,complete_current_direct_dependency_bodies:direct,
    whole_global_inverse:true,whole_coordinate_inverse:true,whole_inverse:pin(globalInverse),suffix_offset:suffixOffset,suffix:pin(fragment),
    complete_new_body_offsets:C.append_order.map(n=>({name:n,offset:after[n].offset,body:pin(after[n].raw)})),
    Owner_source:C.Owner_source,RNG_source:C.RNG_source,Owner_changed:false,RNG_changed:false,
    original_native_limits:C.original_native_limits,original_packing_limits:C.original_packing_limits,prior_four_platform_math_differences_identity:C.prior_four_platform_math_differences_identity,
    original_48_8_cases_changed:false,original_Adam16_gates_changed:false,original_python_checkers_executed:false,compiler_executed:false,linker_executed:false,
    HIA_executed:false,native_executed:false,Torch_executed:false,native_image:null,complete_typed_CFG_SSA_review_pending:true,partition_pending:true,qualification:"HOLD",checks};
  return{source,proof};
}