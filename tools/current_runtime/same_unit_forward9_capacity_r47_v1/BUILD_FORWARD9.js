function buildExactForward9(input,selected,index,B){
 const need=(x,m)=>{if(!x)throw Error(m);},pin=t=>B.pin(t),count=t=>({assignments:(t.match(/^  [A-Za-z_][A-Za-z0-9_]*:\w+ = /gm)||[]).length,blocks:(t.match(/^block /gm)||[]).length});
 need(input.parent_index.bytes===39023&&input.parent_index.sha256==="bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452","fixed parent");
 need(Object.keys(input.complete_call_graph).length===4461&&input.call_instruction_count===input.call_attribute_count,"complete literal call graph");
 const graph=Object.fromEntries(Object.entries(input.complete_call_graph).map(([n,a])=>[n,[...a]]));
 function reach(start,target){const todo=[start],seen=new Set();while(todo.length){const n=todo.pop();need(graph[n]!==undefined,"reachable external target "+n);if(n===target)throw Error("new cycle "+target);if(seen.has(n))continue;seen.add(n);todo.push(...graph[n]);}return [...seen].sort();}
 function expectedAfter(name,before,canonical){
  const lines=before.split("\n"),header=lines[0],m=/^fn (\w+)\(([^)]*)\) -> \(u64\) effects\(([^)]*)\) entry\((\w+)\)$/.exec(header);
  need(m&&m[1]===name,"exact single-u64 ABI");need(lines[1]==="block "+m[4]+"("+m[2]+")","entry parameters");
  const args=m[2]?m[2].split(",").map(p=>p.split(":")[0]):[];need(!args.includes("r47_same_unit_result"),"fresh result");
  return {text:header+"\n"+lines[1]+"\n  r47_same_unit_result:u64 = call("+args.join(",")+') {"function":"'+canonical+'"}\n  ret(r47_same_unit_result)\nend\n',args};
 }
 function verifyRelation(name,f){
  for(const k of ["before","after","canonical_before"]){const p=pin(f[k].text);need(p.bytes===f[k].bytes&&p.sha256===f[k].sha256,"whole body pin "+name+" "+k);}
  const before=f.before.text,canonical=f.canonical_before.text;
  need(before.replace("fn "+name+"(","fn FUNCTION(")===canonical.replace("fn "+f.canonical+"(","fn FUNCTION("),"entire same-unit body equivalence");
  const e=expectedAfter(name,before,f.canonical);need(f.after.text===e.text,"exact one-call wrapper");
  const expanded=before.split("\n")[0]+"\n"+canonical.slice(canonical.indexOf("\n")+1);need(expanded===before,"complete one-call expansion");
  need(before.split("\n")[0]===f.after.text.split("\n")[0],"ABI and effects retained");
  return {argument_order:e.args,whole_expansion_identical:true,before:pin(before),after:pin(f.after.text),canonical:pin(canonical)};
 }
 const functions={},reviews=[],negative=[];let da=0,db=0;
 need(selected.length===9,"exact nine substitutions");
 for(const row of selected){
  const name=row.alias,a=input.functions[name],c=input.functions[row.canonical];need(a&&c,"whole input function");
  need(a.owner===row.owner&&c.owner===row.owner,"same physical unit");
  need(a.owner_input.bytes===c.owner_input.bytes&&a.owner_input.sha256===c.owner_input.sha256,"same whole physical owner");
  need(index.source82[row.owner].sha256===a.owner_input.sha256,"index owner binding");
  const after=expectedAfter(name,a.before.text,row.canonical).text,ac=count(a.before.text),bc=count(after);
  need(ac.assignments-bc.assignments===row.reduction,"exact discovered reduction");
  const f={canonical:row.canonical,owner:row.owner,owner_input:a.owner_input,before:a.before,after:{text:after,...pin(after)},canonical_before:c.before,exact_edits:[{before:a.before.text,after}],assignments_delta:bc.assignments-ac.assignments,blocks_delta:bc.blocks-ac.blocks,functions_delta:0,imports_delta:0,exports_delta:0,signature_and_effects_unchanged:true};
  const v=verifyRelation(name,f);f.before_canonical_reachable=reach(row.canonical,name);functions[name]=f;reviews.push({name,canonical:row.canonical,owner:row.owner,...v});da+=f.assignments_delta;db+=f.blocks_delta;
  const bad=[];
  bad.push(["self_call",after.replace('"function":"'+row.canonical+'"','"function":"'+name+'"')]);
  bad.push(["return_parameter",after.replace("ret(r47_same_unit_result)","ret("+v.argument_order[1]+")")]);
  bad.push(["extra_call",after.replace("  ret(r47_same_unit_result)","  r47_extra:u64 = call("+v.argument_order.join(",")+') {"function":"'+row.canonical+'"}\n  ret(r47_same_unit_result)')]);
  if(v.argument_order.length>1){const swapped=[...v.argument_order];[swapped[0],swapped[1]]=[swapped[1],swapped[0]];bad.push(["argument_permutation",after.replace("call("+v.argument_order.join(",")+")","call("+swapped.join(",")+")")]);}
  for(const [kind,text]of bad){let rejected=false;try{verifyRelation(name,{...f,after:{text,...pin(text)}});}catch{rejected=true;}need(rejected,"negative control rejected");negative.push({function:name,kind,rejected});}
  graph[name]=[row.canonical];
 }
 for(const [name,f]of Object.entries(functions))f.combined_canonical_reachable=reach(f.canonical,name);
 return {schema:"r47.same-unit-exact-forward9.candidate.v1",parent_index:input.parent_index,parent_runtime:input.parent_runtime,original_functions:4461,original_units:64,original_limits:index.limits,functions,delta:{functions:0,assignments:da,blocks:db,imports:0,exports:0,clients:0,units:0},reviews,negative_controls:negative,full_call_graph_entries:Object.keys(graph).length,whole_source_input_readback:input.all64_units_checked===64,scope:"Complete exact one-call unfolding and reachable call-graph checks only. Native instructions, stack use, compile/link output, numerical behavior and complete SOURCE require independent actual gates. No source has been installed by this generator.",qualifications:{structure:null,cold:null,native:null,SOURCE:null,byte_savings:null}};
}