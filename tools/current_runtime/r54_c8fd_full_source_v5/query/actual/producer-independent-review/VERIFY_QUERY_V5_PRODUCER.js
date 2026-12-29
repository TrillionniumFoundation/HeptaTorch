function reviewQueryV5Producer(files,queryFiles,rootIO,settingsRaw,B,E,decodeUTF8){
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 function change(raw,offset,before,after){
  const all=B.utf8(raw),old=B.utf8(before),next=B.utf8(after);need(Number.isSafeInteger(offset)&&offset>=0&&offset+old.length<=all.length,"complete exact byte edit extent");
  for(let i=0;i<old.length;i++)need(all[offset+i]===old[i],"exact original fragment at frozen offset");
  const result=new Uint8Array(all.length-old.length+next.length);result.set(all.subarray(0,offset));result.set(next,offset);result.set(all.subarray(offset+old.length),offset+next.length);return decodeUTF8(result);
 }
 const pairs=[["CURRENT_ASSETS_INVERSE.json","CURRENT_ASSETS.json",1],["Core_INVERSE.json","FULL_SEMANTIC_CORE_CURRENT.py",13],["CoreTask_INVERSE.json","CORE_GROUP_TASK_CURRENT.py",5],["SUPPORT_INVERSE.json","CURRENT_SOURCE_SUPPORT.py",5],["SOURCE_CURRENT_INVERSE.json","SOURCE_CURRENT.py",3]];
 const inverses=[];
 for(const [recordName,sourceName,count]of pairs){
  const r=JSON.parse(files[recordName]);need(r.edits.length===count&&same(B.pin(r.before.whole_utf8),r.before)&&same(B.pin(r.after.whole_utf8),r.after),"full original and current endpoints");
  let raw=r.before.whole_utf8;const checkpoints=[];
  for(const e of r.edits){need(same(B.pin(raw),e.input),"entire forward input");raw=change(raw,e.offset_utf8,e.before,e.after);need(same(B.pin(raw),e.output),"entire forward output");checkpoints.push(B.pin(raw));}
  need(raw===r.after.whole_utf8&&raw===files[sourceName],"entire executed producer equals reconstructed endpoint");
  for(const e of [...r.edits].reverse()){need(same(B.pin(raw),e.output),"entire reverse input");raw=change(raw,e.offset_utf8,e.after,e.before);need(same(B.pin(raw),e.input),"entire reverse output");}
  need(raw===r.before.whole_utf8,"entire original recovered");
  inverses.push({record:recordName,source:sourceName,before:B.pin(raw),after:B.pin(files[sourceName]),edits:count,checkpoints,whole_forward_inverse:true});
 }
 const c=JSON.parse(files["OUTER_PRODUCER_CONTRACT.json"]),q=JSON.parse(queryFiles["PRODUCER_CONTRACT.prepared.json"]),packet=JSON.parse(queryFiles["PAGE_CURSOR_QUERY_INPUTS.json"]),binding=JSON.parse(queryFiles["QUERY_ASSET_BINDING.expected.json"]),rows=JSON.parse(files["CURRENT_INPUT_ROWS.json"]),rel=JSON.parse(files["CURRENT_INPUT_ROWS_RELATION.json"]),settings=JSON.parse(settingsRaw);
 need(c.ready===false&&c.original_resource.timeout_seconds===180&&c.original_resource.memory_max_bytes===2147483648,"source still pending with original resource");
 need(c.unit===q.unit&&c.stage_name===q.stage_name&&q.stage_name==="r54-c8fd-source-v5","one exact v5 source identity");
 need(E(c.query_v5.integration)===E(q.integration)&&E(c.query_v5.task)===E(q.child)&&E(c.query_v5.packet)===E(q.packet)&&E(c.query_v5.binding)===E(q.binding_expected),"all four exact Query entry rows");
 need(c.current_query_asset_count===22&&c.current_query_complete_asset_bytes===575611&&c.current_query_complete_input_count===26&&c.current_query_complete_input_bytes===963887,"producer full Query populations and byte totals");
 need(q.final_query_inputs.length===26&&q.final_query_inputs.reduce((n,r)=>n+r.bytes,0)===963887&&new Set(q.final_query_inputs.map(r=>r.path)).size===26,"complete unique26 Query plan");
 need(Object.keys(binding.assets).length===22&&Object.values(binding.assets).reduce((n,r)=>n+r.bytes,0)===575611,"complete unique22 asset manifest");
 need(E(packet.current_endpoint)===E(binding.current_endpoint)&&E(packet.page_inputs)===E(binding.page_inputs)&&E(packet.resource)===E(q.resource)&&packet.unit===binding.unit&&packet.unit===q.unit,"packet/binding current endpoint identity");
 need(rows.rows.length===187&&rows.count===187&&rows.total_bytes===119878683&&rows.rows.reduce((n,r)=>n+r.bytes,0)===119878683,"all187 exact current input rows and sum");
 need(settings.current_input_count===187&&settings.current_input_bytes===119878683&&E(settings.current_inputs)===E(rows.rows),"whole root187 fixed settings relation");
 const byPath=Object.fromEntries(rows.rows.map(r=>[r.path,r]));need(Object.keys(byPath).length===187,"unique current read whitelist");
 const new28=[...q.final_query_inputs,q.packet,q.binding_expected];need(new Set(new28.map(r=>r.path)).size===28,"26 plus two explicit entry records");
 for(const r of new28)need(E(byPath[r.path])===E(r),"entire Query read row in187 whitelist");
 need(same(B.pin(rel.before.whole_utf8),rel.before)&&same(B.pin(rel.after.whole_utf8),rel.after)&&rel.after.whole_utf8===files["CURRENT_INPUT_ROWS.json"],"full current-input metadata endpoints");
 const oldRows=JSON.parse(rel.before.whole_utf8).rows,oldMap=Object.fromEntries(oldRows.map(r=>[r.path,r]));
 need(oldRows.length===187&&rel.preserved159.length===159&&rel.rebound28.length===28,"whole prior187 population split");
 const unchanged=oldRows.filter(r=>byPath[r.path]&&E(r)===E(byPath[r.path]));
 need(E(unchanged)===E(rel.preserved159),"all159 entire unchanged rows");
 const usedOld=new Set(unchanged.map(r=>r.path)),usedNew=new Set(usedOld),oldRoot=q.query_root.replace("controls-v5","controls-v4");
 for(const r of rel.rebound28){
  need(E(oldMap[r.before.path])===E(r.before)&&E(byPath[r.after.path])===E(r.after)&&!usedOld.has(r.before.path)&&!usedNew.has(r.after.path),"complete unique changed row endpoints");
  need(r.before.path===oldRoot+"/"+r.relative_name&&r.after.path===q.query_root+"/"+r.relative_name,"exact relative role preserved");
  need(r.whole_byte_identity_unchanged===same(r.before,r.after),"whole byte change flag");
  need(new28.some(x=>E(x)===E(r.after)),"only declared Query28 row changed");usedOld.add(r.before.path);usedNew.add(r.after.path);
 }
 need(usedOld.size===187&&usedNew.size===187,"no dropped added or unaccounted current inputs");
 const support=files["CURRENT_SOURCE_SUPPORT.py"];
 const take=' for name in("source_index","original_index","member_path_map","current_parent_index","current_composition"):\n  take(modules["query"].K[name])';
 need(support.includes(take),"five actual loaded endpoint reads retained");
 const K=JSON.parse(queryFiles["CURRENT_QUERY_INTEGRATION.py"].match(/K=json\.loads\(r'''([\s\S]*?)'''\)/)[1]);
 for(const n of ["source_index","original_index","member_path_map","current_parent_index","current_composition"])need(E(byPath[K[n].path])===E(K[n]),"each of five exact endpoint rows in complete whitelist");
 need(support.includes('sum(r["bytes"]for r in query_rows)==963887')&&support.includes('len(asset_rows)==22 and sum(r["bytes"]for r in asset_rows)==575611'),"full original Query read totals enforced");
 need(support.includes(JSON.stringify({bytes:17040,sha256:q.binding_expected.sha256})),"whole actual Query asset binding enforced");
 need(queryFiles["CURRENT_QUERY_INTEGRATION.py"].includes(c.complete_query_result_constructor),"complete current Query result constructor unchanged");
 need(c.original_initial_reads===566&&c.original_final_reads===587&&c.original_final_bytes===111614472&&c.original_core_collection_roles_retained===77,"all original SOURCE populations retained");
 need(c.current_core_collection_roles===123&&c.current_core_asset_unique_input_count===38&&c.core_result_keys.length===40&&new Set(c.core_result_keys).size===40,"current123 collection and original40 top-level result fields");
 const coreInv=JSON.parse(files["Core_INVERSE.json"]),taskInv=JSON.parse(files["CoreTask_INVERSE.json"]);
 need(same(coreInv.edits[10].output,{bytes:102966,sha256:"ad1f305657c3987a41553f3a4ddca0be2b836269ae3d014727e597a5dba7b69c"})&&same(taskInv.edits[2].output,{bytes:39865,sha256:"1249bf6024cc245f639758f42988ce9851867579158a7a076a128544a8b148b9"}),"full focused-getter checkpoint before v5 identities");
 need(coreInv.edits.slice(-2).every(e=>e.label.includes("unit")||e.label.includes("manifest"))&&taskInv.edits.slice(-2).every(e=>e.label.includes("unit")||e.label.includes("manifest")),"post-getter two identity edits only");
 const parent=files["SOURCE_CURRENT.py"];
 need(parent.includes(JSON.stringify({path:settings.stage_root+"/AI_SOURCE_IO.py",...B.pin(rootIO)}))&&parent.includes(JSON.stringify({path:settings.stage_root+"/IO_BINDINGS.json",...B.pin(settingsRaw)})),"full root IO and settings executing identities");
 return {schema:"r54.c8fd.query-v5-producer-independent-interface-review.v1",status:"PASS_COMPLETE_STATIC_INTERFACE_AND_WHOLE_INVERSES",whole_inverse_replays:inverses,current_input_rows:187,current_input_bytes:119878683,unchanged_full_rows:159,rebound_Query_rows:28,Query22_bytes:575611,Query26_bytes:963887,all28_full_rows_equal:true,five_endpoint_reads_and_composition_whitelisted:true,complete_Query_result_constructor_byte_identical:true,original_read_populations:[566,587],original_final_bytes:111614472,original_Core_collection_roles:77,current_Core_collection_roles:123,Core_result_keys:40,focused_getter_checkpoints_exact:true,post_getter_changes_unit_manifest_only:true,original_SOURCE_resource:q.resource,Python_AST_or_model_or_SOURCE_executed_by_this_review:false,SOURCE_admission:null};
}