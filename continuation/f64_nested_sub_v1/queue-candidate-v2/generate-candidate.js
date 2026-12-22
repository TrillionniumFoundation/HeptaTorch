function buildNestedSubQueueCandidate(I,B,P,H) {
 "use strict";
 const checks=[];
 function need(x,label){if(!x)throw Error("nested-sub candidate: "+label);checks.push(label);}
 const identity=H.identity;
 function eqpin(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
 function extract(raw) {
  const out={};
  for(const m of raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\bentry\([^\n]*\)\n/gm)){
   const end=raw.indexOf("\nend\n",m.index)+5;need(end>m.index,"complete body "+m[1]);
   need(!out[m[1]],"unique body "+m[1]);out[m[1]]=raw.slice(m.index,end);
  }
  return out;
 }
 function metrics(raw) {
  const headers=[...raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*$/gm)];
  const defs=new Set(headers.filter(m=>/\bentry\(/.test(m[0])).map(m=>m[1]));
  const calls=[...raw.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]);
  return {bytes:identity(raw).bytes,definitions:defs.size,signatures:headers.length,
   blocks:(raw.match(/^block /gm)||[]).length,
   instructions:(raw.match(/^  [^ \n]/gm)||[]).length,
   all_calls:calls.length,external_calls:calls.filter(n=>!defs.has(n)).length};
 }
 need(I.schema==="heptatorch.f64.nested-sub.queue-candidate-input.v1","fixed input schema");
 need(I.production_commit==="6db683cf0d09b29b0ae16fd56ebdf4c7956c7868","actual R10 production baseline");
 need(P.schema==="heptatorch.f64.nested-sub.exact-edits.v1","exact patch schema");
 need(eqpin(identity(JSON.stringify(P,null,2)+"\n"),I.patch_spec),"whole patch three identities");
 const units={},original={},owner={},current={};
 for(const row of I.units) {
  need(typeof B[row.name]==="string","full source "+row.name);
  need(eqpin(identity(B[row.name]),row),"whole source identities "+row.name);
  units[row.name]=B[row.name];
  for(const[n,s]of Object.entries(extract(B[row.name]))) {
   need(!original[n],"unique concrete function "+n);original[n]=s;owner[n]=row.name;current[n]=s;
  }
 }
 for(const e of P.edits) {
  need(current[e.function]!==undefined,"existing edit function "+e.function);
  need(e.before.length>0&&e.before!==e.after,"nonempty edit "+e.label);
  need(current[e.function].split(e.before).length===2,"unique exact edit "+e.label);
  current[e.function]=current[e.function].replace(e.before,e.after);
 }
 for(const a of P.additions) {
  need(!current[a.name],"new function "+a.name);
  need(a.raw.startsWith("fn "+a.name+"(")&&a.raw.endsWith("\nend\n"),"complete addition "+a.name);
  current[a.name]=a.raw;
 }
 const flat=P.additions.find(x=>x.name==="f64binaryad_flat_node_valid_v1");
 need(flat.raw.replace("fn f64binaryad_flat_node_valid_v1(","fn f64binaryad_node_valid(")===original.f64binaryad_node_valid,
   "whole original flat validator preserved by sole header rename");
 const changed=[...new Set(P.edits.map(x=>x.function))];
 const rows=changed.map(name=>{
  const edits=P.edits.filter(x=>x.function===name);let inverse=current[name];
  for(const e of edits.slice().reverse()){need(inverse.split(e.after).length===2,"unique reverse "+e.label);inverse=inverse.replace(e.after,e.before);}
  need(inverse===original[name],"whole function inverse "+name);
  return {name,unit:owner[name],before:{identity:identity(original[name]),source:original[name]},
   after:{identity:identity(current[name]),source:current[name]},edits,inverse_source:inverse};
 });
 for(const name of P.unchanged_queue_functions)need(current[name]===original[name],"whole original queue/math "+name);
 const unitChanges=[],headers={},home={...I.provider_units};
 for(const unitRaw of Object.values(units)) {
  for(const m of unitRaw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*$/gm)){
   const line=m[0]+"\n",name=m[1],decl=line.replace(/ entry\([^)]*\)\n$/," external()\n");
   if(!headers[name])headers[name]=decl;
   else need(headers[name]===decl,"complete canonical import header "+name);
  }
 }
 for(const a of P.additions){headers[a.name]=a.raw.slice(0,a.raw.indexOf("\n")+1).replace(/ entry\([^)]*\)\n$/," external()\n");home[a.name]=a.unit;}
 for(const m of P.moves){need(owner[m.name]===m.from_unit,"actual whole-function move origin "+m.name);home[m.name]=m.to_unit;}
 const ordinal=Object.fromEntries(I.physical_unit_order.map((n,i)=>[n,i]));
 const completeBodies={...current};
 for(const row of I.units) {
  const before=units[row.name],oldFns=extract(before),oldOrder=Object.keys(oldFns);
  const outgoing=P.moves.filter(m=>m.from_unit===row.name).map(m=>m.name);
  const incoming=P.moves.filter(m=>m.to_unit===row.name).map(m=>m.name);
  const added=P.additions.filter(a=>a.unit===row.name).map(a=>a.name);
  const roots=oldOrder.filter(n=>!outgoing.includes(n)).concat(added,incoming);
  const oldExports=/^exports\(([^\n]+)\)\n/m.exec(before)[1].split(",");
  const exports=oldExports.filter(n=>!outgoing.includes(n)).concat(added,incoming);
  const local=new Set(roots),visiting=new Set(),finished=new Set(),order=[];
  function visit(name){
   if(finished.has(name))return;
   need(!visiting.has(name),"acyclic local complete dependencies "+name);
   visiting.add(name);
   for(const m of completeBodies[name].matchAll(/"function":"([^"]+)"/g))if(local.has(m[1]))visit(m[1]);
   visiting.delete(name);finished.add(name);order.push(name);
  }
  for(const n of roots){need(home[n]===row.name,"exact candidate function home "+n);visit(n);}
  const external=[...new Set(roots.flatMap(n=>[...completeBodies[n].matchAll(/"function":"([^"]+)"/g)].map(m=>m[1])).filter(n=>!local.has(n)))].sort();
  for(const name of external){need(headers[name]!==undefined,"complete imported declaration "+name);need(ordinal[home[name]]<ordinal[row.name],"strict earlier complete provider "+name+" in "+row.name);}
  const raw=before.slice(0,before.indexOf("\n")+1)+"exports("+exports.join(",")+")\n"+
   external.map(n=>headers[n]).join("")+order.map(n=>completeBodies[n]).join("");
  const newFns=extract(raw);
  need(Object.keys(newFns).join("\n")===order.join("\n"),"exact actual local DFS output "+row.name);
  for(const[name,body]of Object.entries(oldFns))if(!changed.includes(name)&&!outgoing.includes(name))need(newFns[name]===body,"whole unchanged neighbor "+name);
  for(const name of incoming)need(newFns[name]===current[name],"complete moved after body "+name);
  const oldMetrics=metrics(before),newMetrics=metrics(raw);
  need(newMetrics.bytes<1048576&&newMetrics.signatures<=256&&newMetrics.definitions<=256&&newMetrics.blocks<=2560&&newMetrics.instructions<=8192,"unit compiler caps "+row.name);
  for(const[name,body]of Object.entries(newFns))need((body.match(/^block /gm)||[]).length<=256,"function block cap "+name);
  need(oldMetrics.all_calls===I.unit_baseline_metrics[row.name].all_calls&&oldMetrics.external_calls===I.unit_baseline_metrics[row.name].external_calls,"published source call counts "+row.name);
  const originalHeaders=[...before.matchAll(/^fn [^\n]* external\(\)\n/gm)].map(m=>m[0]);
  const restoredBodies={...newFns};
  for(const name of incoming)delete restoredBodies[name];
  for(const name of added)delete restoredBodies[name];
  for(const name of outgoing)restoredBodies[name]=original[name];
  for(const r of rows.filter(r=>r.unit===row.name))restoredBodies[r.name]=r.inverse_source;
  const inverse=before.slice(0,before.indexOf("\n")+1)+"exports("+oldExports.join(",")+")\n"+originalHeaders.join("")+oldOrder.map(n=>restoredBodies[n]).join("");
  need(inverse===before,"whole exact complete-unit inverse "+row.name);
  unitChanges.push({name:row.name,path:row.path,before:{identity:identity(before),source:before},
   after:{identity:identity(raw),source:raw},whole_layout:{before_definition_order:oldOrder,after_definition_order:order,
    before_exports:oldExports,after_exports:exports,before_import_headers:originalHeaders,after_imports:external,
    before_roots:oldOrder,candidate_roots:roots,incoming,outgoing,added,original_local_DFS_and_sorted_imports_reused:true},
   inverse_source:inverse,before_metrics:oldMetrics,after_metrics:newMetrics});
 }
 const delta=unitChanges.reduce((a,r)=>({all_calls:a.all_calls+r.after_metrics.all_calls-r.before_metrics.all_calls,
  external_calls:a.external_calls+r.after_metrics.external_calls-r.before_metrics.external_calls,
  definitions:a.definitions+r.after_metrics.definitions-r.before_metrics.definitions}),{all_calls:0,external_calls:0,definitions:0});
 const budget={baseline:I.baseline_counts,delta,
  candidate:{core_functions:I.baseline_counts.core_functions+delta.definitions,all_calls:I.baseline_counts.all_calls+delta.all_calls,external_calls:I.baseline_counts.external_calls+delta.external_calls},
  qualification_probe:{all_calls:I.baseline_probe.all_calls+delta.all_calls,external_calls:I.baseline_probe.external_calls+delta.external_calls},
  actual_ELF_and_stack_qualification:false};
 need(budget.candidate.external_calls<32768&&budget.qualification_probe.external_calls<32768,"strict external-call cap");
 need(delta.definitions===2,"exact two added validators");
 return {schema:"heptatorch.f64.nested-sub.queue-candidate.v1",status:"SOURCE_ONLY_CANDIDATE_NOT_PRODUCTION",
  canonical_before_commit:I.production_commit,source_contract:I.source_contract,source_plan:I.source_plan,
  patch_spec:I.patch_spec,scope:P.scope,changed_functions:rows,added_functions:P.additions.map(a=>({...a,identity:identity(a.raw)})),
  whole_original_queue_bodies:P.unchanged_queue_functions.map(name=>({name,identity:identity(original[name]),source:original[name]})),
  unit_changes:unitChanges,budget,checks_count:checks.length,checks};
}
