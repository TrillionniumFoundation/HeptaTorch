function deriveRetainedPermuteCompleteUnits(I,B,H){
 const checks=[],need=(b,m)=>{checks.push({check:m,passed:!!b});if(!b)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function read(p){const r=B[p.blob_sha],q=H.identity(r);for(const k of ["blob_sha","bytes","sha256"])need(q[k]===p[k],"whole "+p.path+" "+k);return r;}
 const C=JSON.parse(read(I.literal_component)),S=JSON.parse(read(I.base_source)),outputs=[],rows=[],changed=[];
 function parse(raw){const head=/^hia-asm[^\n]*\nexports\(([^\n]*)\)\n/.exec(raw);need(!!head,"whole unit header");let at=head[0].length;const defs={},order=[],ext={},imports=[],headers={};while(at<raw.length){const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* (external\(\)|entry\([^)]+\))\n/.exec(raw.slice(at));need(!!m,"full fn envelope");headers[m[1]]=m[0];if(m[2]==="external()"){ext[m[1]]=m[0];imports.push(m[1]);at+=m[0].length;}else{const end=raw.indexOf("\nend\n",at);need(end>=at,"whole function end");defs[m[1]]=raw.slice(at,end+5);order.push(m[1]);at=end+5;}}return{header:head[0].slice(0,head[0].indexOf("\n")+1),exports:head[1].split(","),defs,order,ext,imports,headers};}
 const call=b=>[...b.matchAll(/"function"\s*:\s*"([^"]+)"/g)].map(m=>m[1]);
 for(const r of C.rows){
  const before=read(r.unit_before),p=parse(before);need(p.defs[r.name]===r.complete_before,"exact original function "+r.name);const b={...p.defs,[r.name]:r.complete_after};
  const active=new Set(),done=new Set(),order=[];function visit(n){if(done.has(n))return;need(!active.has(n),"acyclic local DFS "+n);active.add(n);for(const c of call(b[n]))if(c in b)visit(c);active.delete(n);done.add(n);order.push(n);}p.order.forEach(visit);
  const imports=[...new Set(order.flatMap(n=>call(b[n])).filter(n=>!(n in b)))].sort();need(imports.every(n=>typeof p.ext[n]==="string"),"all actual new external headers already fixed");
  const after=p.header+"exports("+p.exports.join(",")+")\n"+imports.map(n=>p.ext[n]).join("")+order.map(n=>b[n]).join("");
  const restored={...b,[r.name]:r.complete_before},inverse=p.header+"exports("+p.exports.join(",")+")\n"+p.imports.map(n=>p.ext[n]).join("")+p.order.map(n=>restored[n]).join("");
  need(inverse===before,"whole inverse restores actual original unit");
  for(const n of p.order)if(n!==r.name)need(b[n]===p.defs[n],"whole other body unchanged "+n);
  const afterpin={path:I.candidate_prefix+"/"+r.unit_before.name+".hepta",...H.identity(after)};
  outputs.push({pin:afterpin,raw:after});rows.push({name:r.unit_before.name,production_path:r.unit_before.path,before:{blob_sha:r.unit_before.blob_sha,bytes:r.unit_before.bytes,sha256:r.unit_before.sha256},after:afterpin});
  changed.push({name:r.name,unit:r.unit_before.name,before:{source:r.complete_before,...H.identity(r.complete_before)},after:{source:r.complete_after,...H.identity(r.complete_after)},literal_edits:r.literal_edits,original_unit_order:p.order,canonical_after_order:order,original_imports:p.imports,canonical_after_imports:imports,original_exports:p.exports,unit_inverse_identity:H.identity(inverse),all_other_functions_unchanged:true});
 }
 const component={schema:"heptatorch.permute-retained-layout.canonical-component.v1",status:"EXACT_TWO_FUNCTION_SOURCE_CANDIDATE",base_source:I.base_source,literal_component:I.literal_component,changed_functions:changed,added_functions:[],moves:[],candidate_units:rows,scope:C.scope,first_gradient_original_policy2:true,repeated_gradient_original_add_body:true,old_all_other_node_kinds_unchanged:true,old_comparator_and_failure_unchanged:true,actual_CPython:false,actual_native:false};
 return {schema:"heptatorch.permute-retained-layout.complete-canonical-units-return.v1",checked:checks.length,checks,component,outputs};
}