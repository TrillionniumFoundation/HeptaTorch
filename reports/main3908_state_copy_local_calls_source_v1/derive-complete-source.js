async function deriveStateCopyLocalCallsSource(I,io,U,T,G,S,SHA,Rewrite) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error(m);},id=x=>U.identity(x),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),reads=[];
 async function read(p,label){const raw=await io.read(p,label);need(typeof raw==="string"&&id(raw).bytes===p.bytes&&id(raw).sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"complete source "+label);reads.push({label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;}
 const before=await read(I.parent_unit,"parent-unit60"),fixedAfter=await read(I.candidate_unit,"candidate-unit60"),derived=Rewrite.compose(before);
 need(derived.after===fixedAfter,"complete generated unit same as frozen candidate");
 const b=S.parse(before),a=S.parse(fixedAfter),bm=new Map(b.rows.filter(r=>!r.external).map(r=>[r.name,S.body(before,r)])),am=new Map(a.rows.filter(r=>!r.external).map(r=>[r.name,S.body(fixedAfter,r)]));
 const prior=JSON.parse(await read(I.parent_derivation,"original-state-copy-unit-derivation")),router=prior.router,kernels=prior.kernels,previous=prior.previous_command;
 const original=SHA.create(),parent=SHA.create(),current=SHA.create();
 let pending="",first=true,header="",originalNames=new Set(),parentNames=new Set(),currentNames=new Set(),parentFunctions=0,parentBlocks=0,parentInstructions=0,seenUnit=new Set(),position=0,originalPosition=0,parentPosition=0,currentPosition=0;
 const changes=[],chunks=[];
 function addParent(name,raw,origin){
  need(!parentNames.has(name),"unique whole parent definition "+name);parentNames.add(name);parentFunctions++;
  if(bm.has(name)){need(raw===bm.get(name),"complete parent aggregate/unit body "+name);seenUnit.add(name);}
  const out=am.get(name)||raw;need(!currentNames.has(name),"unique whole successor definition "+name);currentNames.add(name);
  parent.update(T.encode(raw));current.update(T.encode(out));
  parentBlocks+=(raw.match(/^block /gm)||[]).length;parentInstructions+=(raw.match(/ = /g)||[]).length;
  if(raw!==out)changes.push({name,origin,parent_offset:parentPosition,candidate_offset:currentPosition,before:id(raw),after:id(out),inverse_in_complete_unit:true});
  parentPosition+=raw.length;currentPosition+=out.length;
 }
 for(let ordinal=0;ordinal<I.original_parts.length;ordinal++){
  const p=I.original_parts[ordinal];need(p.ordinal===ordinal&&p.offset===position,"all contiguous original source parts");const raw=await read(p,"original-aggregate-part-"+ordinal);
  need(!/[^\x00-\x7f]/.test(raw),"original source ASCII");position+=raw.length;original.update(T.encode(raw));pending+=raw;
  if(first){const m=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(pending);need(m,"complete original aggregate header");header=m[0];pending=pending.slice(header.length);first=false;originalPosition=parentPosition=currentPosition=header.length;parent.update(T.encode(header));current.update(T.encode(header));}
  let count=0,end;
  while((end=pending.indexOf("\nend\n"))>=0){
   const body=pending.slice(0,end+5);pending=pending.slice(end+5);const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n/.exec(body);
   need(m&&!originalNames.has(m[1]),"one complete original core body");originalNames.add(m[1]);
   if(m[1]==="command")need(body===prior.old_command,"whole original command before unchanged parent route");
   addParent(m[1],m[1]==="command"?router:body,"original");originalPosition+=body.length;count++;
  }
  chunks.push({ordinal,original:{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},complete_original_functions_consumed:count,carry_bytes:pending.length});
 }
 need(pending===""&&originalNames.size===3908&&originalPosition===position,"complete original aggregate EOF and all3908");
 const append=S.parse("hia-asm.v1 hepta.hia.program.v8 appended\n"+kernels+previous,false);
 for(const row of append.rows){need(!row.external,"complete appended implementation");addParent(row.name,S.body("hia-asm.v1 hepta.hia.program.v8 appended\n"+kernels+previous,row),"state-copy-parent");}
 need(parentFunctions===3917&&seenUnit.size===57,"all parent3917 and whole changed unit57 source bodies");
 for(const raw of Rewrite.newBodies){const name=/^fn ([^(]+)\(/.exec(raw)[1];need(!currentNames.has(name),"new successor function absent");currentNames.add(name);current.update(T.encode(raw));changes.push({name,origin:"new-forwarder",parent_offset:null,candidate_offset:currentPosition,before:null,after:id(raw),inverse_in_complete_unit:true});currentPosition+=raw.length;}
 const originalIdentity=original.finish(),parentIdentity=parent.finish(),candidateIdentity=current.finish();
 need(eq(originalIdentity,I.original_source)&&eq(parentIdentity,I.parent_source),"whole original and complete parent aggregate identities");
 need(candidateIdentity.bytes===12858143&&currentNames.size===3919&&parentBlocks===42432&&parentInstructions===178979,"bounded full successor source population");
 const gm=JSON.parse(await read(I.parent_graph_manifest,"parent-typed-graph-manifest"));let graphRaw="",at=0;
 for(const p of gm.parts){need(p.start===at&&p.end-p.start===p.bytes,"ordered complete graph parts");graphRaw+=await read(p,"parent-typed-graph-part-"+p.ordinal);at=p.end;}
 need(id(graphRaw).bytes===gm.whole.bytes&&id(graphRaw).sha256===gm.whole.sha256&&G.gitBlob(T.encode(graphRaw))===gm.whole.blob_sha,"whole typed graph");
 const old=JSON.parse(graphRaw);graphRaw=null;
 need(old.all_calls===43647&&old.external_calls===32756&&old.complete_core_definitions.length===3917&&old.complete_units.length===64,"complete parent graph population");
 const definitions=[],seen=new Set(),unitName=b.name;
 for(let ix=0;ix<old.complete_core_definitions.length;ix++){
  const r=old.complete_core_definitions[ix];need(!seen.has(r.name),"global unique prior definition");seen.add(r.name);
  if(r.unit===unitName){const br=b.rows.find(x=>x.name===r.name&&!x.external),ar=a.rows.find(x=>x.name===r.name&&!x.external);need(br&&ar&&eq(r.ABI,br.ABI)&&eq(r.identity,br.identity)&&eq(br.ABI,ar.ABI),"full original and new ABI/provider "+r.name);definitions.push({...r,identity:ar.identity});}
  else definitions.push(r);
  if(r.unit===unitName&&old.complete_core_definitions[ix+1]?.unit!==unitName){for(const raw of Rewrite.newBodies){const ar=S.parse("hia-asm.v1 hepta.hia.program.v8 one\n"+raw,false).rows[0];need(!seen.has(ar.name),"new global definition unique");seen.add(ar.name);definitions.push({name:ar.name,identity:ar.identity,ABI:ar.ABI,unit:unitName});}}
 }
 const oldUnit=old.complete_units.find(r=>r.name===unitName);need(oldUnit&&eq(oldUnit.identity,b.identity)&&oldUnit.calls===b.calls&&oldUnit.external_calls===b.external_calls,"whole exact prior unit in global graph");
 const graph={...old,schema:"heptatorch.state-copy60200.local-forwarders.complete-unit-graph.v1",all_calls:43649,external_calls:32545,complete_core_definitions:definitions,complete_units:old.complete_units.map(r=>r.name!==unitName?r:{name:unitName,identity:a.identity,functions:59,signatures:a.rows.length,blocks:a.blocks,instructions:a.instructions,calls:a.calls,external_calls:a.external_calls}),native_executed:false};
 need(definitions.length===3919&&seen.size===3919&&graph.complete_units.reduce((s,r)=>s+r.calls,0)===43649&&graph.complete_units.reduce((s,r)=>s+r.external_calls,0)===32545&&32545<32768,"all64 complete graph exact successor census");
 const done=new Set();while(done.size<64){const ready=Object.keys(graph.complete_module_dependencies).filter(n=>!done.has(n)&&graph.complete_module_dependencies[n].every(d=>done.has(d)));need(ready.length>0,"unchanged complete acyclic module graph");ready.forEach(n=>done.add(n));}
 const providerProof=[];
 for(const item of I.provider_units){
  const raw=await read(item,"whole-original-target-provider/"+item.name),p=S.parse(raw);
  for(const target of Object.keys(Rewrite.targets))if(p.exports.includes(target)){
   const r=p.rows.find(r=>r.name===target&&!r.external),local=a.rows.find(r=>r.name===Rewrite.targets[target]&&!r.external);
   need(r&&local&&eq(r.ABI,local.ABI),"actual whole provider typed ABI "+target);
   const reachable=new Set(),todo=[p.name];while(todo.length){const n=todo.pop();if(reachable.has(n))continue;reachable.add(n);need(n!==unitName,"original target cannot recurse through changed unit");todo.push(...graph.complete_module_dependencies[n]);}
   providerProof.push({target,forwarder:local.name,complete_provider:{unit:p.name,source:item,header:r.header,ABI:r.ABI,body:S.body(raw,r),body_identity:r.identity,calls:r.calls},provider_module_transitive_dependencies:[...reachable].sort(),cannot_reenter_changed_unit:true,additional_active_local_frame_upper_bound:1});
  }
 }
 need(providerProof.length===4,"all four complete original target providers");
 const manifest=JSON.parse(await read(I.parent_manifest,"parent-manifest"));
 manifest.name="main3908-state-copy60200-local-forwarders-v1";manifest.runtime={...manifest.runtime,sha256:candidateIdentity.sha256,functions:3919,blocks:42434,instructions:178981};
 for(const r of manifest.units)if(r.name===unitName)r.sha256=a.identity.sha256;
 return{schema:"heptatorch.state-copy60200.local-forwarders.complete-source-derivation.v1",status:"PASS_SOURCE_ONLY",original_source:originalIdentity,parent_source:parentIdentity,candidate_source:candidateIdentity,complete_original_part_receipts:chunks,whole_header:header,original_functions:3908,parent_functions:3917,candidate_functions:3919,complete_changed_definition_rows:changes,complete_original_body_inverse_association:I.unit_derivation,complete_source_order_preserved:true,new_forwarders_appended_only:true,complete_graph:graph,candidate_manifest:manifest,complete_original_provider_proofs:providerProof,complete_source_reads:reads,qualification_probe_calls:{all_calls:43657,external_calls:32552,strict_limit:32768},stack_source_bound:{extra_active_local_frames_max:1,exact_machine_bytes:null,actual_original_stack_inspector_required:true},native_executed:false,performance_measurement:null};
}
