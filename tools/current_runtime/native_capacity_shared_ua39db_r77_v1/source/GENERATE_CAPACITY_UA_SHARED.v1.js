function buildCapacityPatch(C, unit, parentPin) {
  const need=C.need;const bodies=new Map([...unit.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
  const sharedName="adam_scalar65_66_67_shared_ua_entry_v1",before=bodies.get(sharedName);need(before,"shared body");
  const blocks=new Map([...before.matchAll(/^block ([A-Za-z0-9_]+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)].map(m=>[m[1],{text:m[0],name:m[1],params:m[2].split(",").filter(Boolean).map(x=>{const[n,t]=x.split(":");return{n,t};}),lines:m[3].trimEnd().split("\n")}]));
  let after=before;const appended=[];const mutations=[];
  function substitute(raw,map){return raw.replace(/\b[A-Za-z_][A-Za-z0-9_]*\b/g,x=>map[x]??x);}
  function makeBlock(label,params,lines){return "block "+label+"("+params.map(x=>x.n+":"+x.t).join(",")+")\n"+lines.join("\n")+"\n";}
  function copied(label,source,transform){const ps=source.params.map((x,i)=>({n:label+"_a"+i,t:x.t}));const map=Object.fromEntries(source.params.map((x,i)=>[x.n,ps[i].n]));return{label,ps,map,body:makeBlock(label,ps,transform(map,ps))};}
  function replaceBlock(name,replacement){const old=blocks.get(name).text;need(after.split(old).length===2,"unique old block "+name);after=after.replace(old,replacement);mutations.push({block:name,before:old,after:replacement});}
  const f=blocks.get("sh_b2_case67");need(f.lines.length===2&&f.lines[0].includes('"function":"adam_scalar67_frame_valid"'),"old final frame block");
  const Fargs=f.params.map(x=>x.n).join(","),fm=f.params.at(-1).n;
  replaceBlock(f.name,makeBlock(f.name,f.params,[
    '  cap_frame64_code:u64 = const() {"value":3}',
    "  cap_frame64_selected:bool = compare.eq("+fm+",cap_frame64_code)",
    "  branch cap_frame64_selected cap_frame64("+Fargs+") cap_frame_plain_test("+Fargs+")"
  ]));
  for(const [label,callee]of[["cap_frame64","adam_scalar64_frame_valid"],["cap_frame_plain","frame_valid"],["cap_frame67","adam_scalar67_frame_valid"]]){
    const b=copied(label,f,(map)=>f.lines.map(l=>substitute(l,map).replace("sh_b2_case67_result",label+"_result").replace('"function":"adam_scalar67_frame_valid"','"function":"'+callee+'"')));
    appended.push(b.body);
  }
  const fp=copied("cap_frame_plain_test",f,(map,ps)=>[
    '  cap_frame_plain_low:u64 = const() {"value":4}',
    '  cap_frame_plain_high:u64 = const() {"value":6}',
    "  cap_frame_plain_above:bool = compare.ge("+map[fm]+",cap_frame_plain_low)",
    "  cap_frame_plain_below:bool = compare.le("+map[fm]+",cap_frame_plain_high)",
    "  cap_frame_plain_selected:bool = bool.and(cap_frame_plain_above,cap_frame_plain_below)",
    "  branch cap_frame_plain_selected cap_frame_plain("+ps.map(x=>x.n).join(",")+") cap_frame67("+ps.map(x=>x.n).join(",")+")"
  ]);appended.push(fp.body);
  const o=blocks.get("sh_b27_case67");need(o.lines.length===2&&o.lines[0].includes('"function":"adam_scalar67_optimizer_command"'),"old final optimizer block");
  const Oargs=o.params.map(x=>x.n).join(","),om=o.params.at(-1).n;
  replaceBlock(o.name,makeBlock(o.name,o.params,[
    '  cap_optimizer_low:u64 = const() {"value":3}',
    '  cap_optimizer_high:u64 = const() {"value":6}',
    "  cap_optimizer_above:bool = compare.ge("+om+",cap_optimizer_low)",
    "  cap_optimizer_below:bool = compare.le("+om+",cap_optimizer_high)",
    "  cap_optimizer_selected:bool = bool.and(cap_optimizer_above,cap_optimizer_below)",
    "  branch cap_optimizer_selected cap_optimizer_owned("+Oargs+") cap_optimizer67("+Oargs+")"
  ]));
  for(const label of ["cap_optimizer_owned","cap_optimizer67"]){
    const b=copied(label,o,(map)=>{
      let first=substitute(o.lines[0],map).replace("sh_b27_case67_result",label+"_result");
      if(label==="cap_optimizer_owned"){first=first.replace(","+map.sh_b27_case67_v369+') {"function":"adam_scalar67_optimizer_command"}',') {"function":"owned_optimizer_command"}');need(first.includes('"function":"owned_optimizer_command"'),"owned six args");}
      return[first,substitute(o.lines[1],map).replace("sh_b27_case67_result",label+"_result")];
    });appended.push(b.body);
  }
  const t=blocks.get("b23");need(t.lines.length===6&&t.lines[4].includes('"function":"typed_command"'),"old typed block");
  const tp=[...t.params,{n:"v321",t:"u64"}],Targs=tp.map(x=>x.n).join(","),tm=t.params.at(-1).n;
  replaceBlock(t.name,makeBlock(t.name,t.params,[...t.lines.slice(0,4),
    '  cap_inspect_code:u64 = const() {"value":5}',
    "  cap_inspect_selected:bool = compare.eq("+tm+",cap_inspect_code)",
    "  branch cap_inspect_selected cap_typed_inspect("+Targs+") cap_typed_storage_test("+Targs+")"
  ]));
  const typedSource={params:tp,lines:t.lines.slice(4)};
  for(const[label,callee]of[["cap_typed_inspect","publicinspect_typed_dispatch_v1"],["cap_typed_storage","publicstorage_typed_dispatch_v1"],["cap_typed_plain","typed_command"]]){
    const b=copied(label,typedSource,(map)=>typedSource.lines.map(l=>substitute(l,map).replace(/\bv322\b/g,label+"_result").replace('"function":"typed_command"','"function":"'+callee+'"')));appended.push(b.body);
  }
  const ts=copied("cap_typed_storage_test",typedSource,(map,ps)=>[
    '  cap_storage_code:u64 = const() {"value":6}',
    "  cap_storage_selected:bool = compare.eq("+map[tm]+",cap_storage_code)",
    "  branch cap_storage_selected cap_typed_storage("+ps.map(x=>x.n).join(",")+") cap_typed_plain("+ps.map(x=>x.n).join(",")+")"
  ]);appended.push(ts.body);
  need(after.endsWith("end\n"),"shared terminal");
  after=after.slice(0,-4)+appended.join("")+"end\n";
  const replacements=[{name:sharedName,before,after,mutated_blocks:mutations,appended_blocks:appended}];
  const wrapperTemplate=bodies.get("adam_scalar65_ua_entry");need(wrapperTemplate,"old wrapper");
  for(const[name,mode]of[["adam_scalar64_ua_entry",3],["ua2019_entry",4],["publicinspect_ua_entry_v1",5],["publicstorage_ua_entry_v1",6]]){
    const old=bodies.get(name);const next=wrapperTemplate.replace("fn adam_scalar65_ua_entry(","fn "+name+"(").replace('{"value":0}','{"value":'+mode+'}');
    need(old.split("\n")[0]===next.split("\n")[0],"wrapper ABI unchanged");replacements.push({name,mode,before:old,after:next});
  }
  let nextUnit=unit;for(const c of replacements){need(nextUnit.split(c.before).length===2,"whole unit unique "+c.name);nextUnit=nextUnit.replace(c.before,c.after);}
  let back=nextUnit;for(const c of [...replacements].reverse()){need(back.split(c.after).length===2,"whole inverse unique "+c.name);back=back.replace(c.after,c.before);}need(back===unit,"whole unit reverse");
  const originalMap=new Map(bodies);const newMap=new Map([...nextUnit.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
  need(newMap.size===originalMap.size,"same definitions");
  const selected=new Set(replacements.map(x=>x.name));const preserved=[];
  for(const[n,b]of originalMap)if(!selected.has(n)){need(newMap.get(n)===b,"unchanged full function "+n);preserved.push({name:n,body:C.pin(C.bytes(b))});}
  need(unit.split("\n").slice(0,2).join("\n")===nextUnit.split("\n").slice(0,2).join("\n"),"unit header exports unchanged");
  const ext=x=>x.split("\n").filter(l=>l.endsWith(" external()"));need(JSON.stringify(ext(unit))===JSON.stringify(ext(nextUnit)),"all externals unchanged");
  return{schema:"heptatorch.unit28.capacity.ua-shared-four-entries.v1",parent:parentPin,unit:"scan3920v1_28",changes:replacements,before_unit:C.pin(C.bytes(unit)),after_unit:C.pin(C.bytes(nextUnit)),complete_before_unit:unit,complete_after_unit:nextUnit,all_unchanged_original_function_bodies:preserved,definition_count:originalMap.size,external_declarations:ext(unit).length,no_new_function_or_import_or_export:true,complete_unit_forward_reverse_equal:true,old_shared_modes_preserved:[0,1,2],new_fixed_wrapper_modes:{adam_scalar64_ua_entry:3,ua2019_entry:4,publicinspect_ua_entry_v1:5,publicstorage_ua_entry_v1:6},new_native_execution:false};
}
