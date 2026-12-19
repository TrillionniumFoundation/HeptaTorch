function extractFixedEntryClosure(raw, expected, roots, identity, primitives) {
  const need=(v,m)=>{if(!v)throw Error("fixed complete entry closure: "+m);};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  need(typeof raw==="string"&&eq(identity(raw),expected),"whole exact source identity");
  const parsed=primitives.strictSource(raw);
  need(Array.isArray(roots)&&roots.length===new Set(roots).size&&roots.every(n=>Object.hasOwn(parsed.definitions,n)),"complete unique root population");
  const records={},fullCalls={};let cursor=raw.indexOf("\n")+1;
  for(const name of parsed.order){
    const body=parsed.definitions[name];
    need(raw.slice(cursor,cursor+body.length)===body,"whole source contiguous function "+name);
    const sites=[...body.matchAll(/\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}/g)].map(m=>({callee:m[2],arguments:m[1]?m[1].split(",").length:0,offset_in_function:m.index}));
    records[name]={offset:cursor,...identity(body),signature:parsed.signatures[name],callees:parsed.calls[name],calls:sites};
    fullCalls[name]=parsed.calls[name];cursor+=body.length;
  }
  need(cursor===raw.length,"complete source EOF");
  const seen=new Set(),external=new Set(),active=new Set(),order=[];
  function visit(n){if(seen.has(n))return;need(!active.has(n),"DAG cycle "+n);if(!Object.hasOwn(records,n)){external.add(n);return;}active.add(n);for(const callee of records[n].callees)visit(callee);active.delete(n);seen.add(n);order.push(n);}
  for(const root of roots)visit(root);
  const complete={};for(const name of parsed.order)if(seen.has(name)){const body=parsed.definitions[name];primitives.originalFunctionChecks(name,body);complete[name]=body;}
  const perRoot={};for(const root of roots){const reach=new Set(),todo=[root];while(todo.length){const n=todo.pop();if(reach.has(n)||!Object.hasOwn(records,n))continue;reach.add(n);todo.push(...records[n].callees);}perRoot[root]={functions:reach.size,body_bytes:[...reach].reduce((n,k)=>n+records[k].bytes,0),names:parsed.order.filter(n=>reach.has(n))};}
  return {schema:"heptatorch.fixed-seven-entry-complete-source-extraction.v1",status:"COMPLETE_FIXED_SOURCE_CLOSURE_EXTRACTED",source:expected,roots,source_function_count:parsed.order.length,source_order:parsed.order,complete_function_metadata:records,complete_entry_closure:complete,closure_topological_order:order,per_root:perRoot,external:[...external].sort(),whole_source_EOF:true,all_selected_function_structure_checked:true,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false};
}