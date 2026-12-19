async function bindOriginalFreedExclusionBodies(inputRaw,indexRaw,fetchBlob,identity,P,checkpoint) {
 const checks=[],need=(ok,label,details)=>{checks.push({label,pass:!!ok,...(details===undefined?{}:{details})});if(!ok)throw Error("original exclusion source: "+label);};
 need(P.eq(identity(inputRaw),{bytes:301930,sha256:"332c77ecf2d90f95dfa6ff561d50f59038ebe46e764d85261013632f410c298b"}),"complete fixed63 body input");
 need(P.eq(identity(indexRaw),{bytes:2063,sha256:"aa6e8384a17935c856e471cc85d9cf4bfa3e3712e7aa4cd989e1047e92c83e72"}),"exact complete donor source index");
 const x=JSON.parse(inputRaw),index=JSON.parse(indexRaw),bodies=x.complete_original_bodies;
 need(index.function_count===3435&&index.parts.length===4&&P.eq(index.source,x.original_source),"fixed donor identity and4 parts");
 need(bodies.length===63&&new Set(bodies.map(r=>r.name)).size===63,"exact63 unique full definitions");
 const defs={},occurrences={};let max=0;
 for(const row of bodies){
  need(P.eq(identity(row.complete_body),row.identity),"complete original body "+row.name);
  const parsed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 fixed_original_predicate\n"+row.complete_body);
  need(parsed.functions===1&&parsed.order[0]===row.name,"complete named definition "+row.name);
  P.originalFunctionChecks(row.name,row.complete_body);
  defs[row.name]=row.complete_body;occurrences[row.name]=new Set();max=Math.max(max,row.complete_body.length);
 }
 const graph=P.callGraph(defs,defs);
 need(Object.keys(graph.external).length===0&&graph.functions===63,"complete old transitive body closure no externals");
 let carry="",offset=0;const partReceipts=[];
 for(let n=0;n<index.parts.length;n++){
  const part=index.parts[n];need(part.part===n&&part.offset===offset,"ordered original part "+n);
  const raw=await fetchBlob(part.blob);
  need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw)&&P.eq(identity(raw),{bytes:part.bytes,sha256:part.sha256}),"complete original source part "+n);
  const combined=carry+raw,base=offset-carry.length;
  for(const row of bodies){
   let from=0;
   while(true){
    const at=combined.indexOf(row.complete_body,from);if(at<0)break;
    const absolute=base+at;
    if(absolute>=0&&absolute+row.complete_body.length>offset)occurrences[row.name].add(absolute);
    from=at+row.complete_body.length;
   }
  }
  offset+=raw.length;carry=combined.slice(-max);
  partReceipts.push({ordinal:n,offset:part.offset,blob_sha:part.blob,identity:{bytes:part.bytes,sha256:part.sha256},complete_remote_bytes_verified:true});
  if(typeof checkpoint==="function")checkpoint({part:n,complete_bytes:offset,unique_bodies_found:Object.values(occurrences).filter(s=>s.size===1).length});
 }
 need(offset===index.source.bytes,"all four physical parts exactly cover source length");
 const completeBound=[];
 for(const row of bodies){const positions=[...occurrences[row.name]].sort((a,b)=>a-b);
  need(positions.length===1,"one complete original source occurrence "+row.name);
  completeBound.push({...row,source_offset:positions[0],complete_callees:[...new Set([...row.complete_body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))]});
 }
 const parsed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 fixed_original_predicate\n"+bodies.map(r=>r.complete_body).join(""));
 const seen=new Set(),queue=[x.original_predicate_root];
 while(queue.length){const n=queue.pop();if(seen.has(n))continue;seen.add(n);need(!!defs[n],"all original reachable bodies present "+n);for(const t of parsed.calls[n])queue.push(t);}
 need(seen.size===63&&seen.size===bodies.length,"exact whole original transitive population");
 return {
  schema:"heptatorch.main3727.freed-original-exclusion-body-custody.v1",status:"PASS_COMPLETE_ORIGINAL63_BODY_SOURCE_BINDING",
  source:index.source,index:x.original_source_index,root:x.original_predicate_root,
  complete_original_functions:completeBound,complete_part_receipts:partReceipts,complete_call_graph:graph,
  complete_source_parts_hashes_verified:true,whole_source_reassembled_or_rehashed_in_this_scan:false,
  source_whole_hash_provenance:"The exact previously published source index binds four fully re-read part hashes; this bounded scan does not concatenate or rehash the whole donor.",
  checks:checks.length,complete_checks:checks,
  new_helpers_installed:false,new_Owner_installed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
 };
}
