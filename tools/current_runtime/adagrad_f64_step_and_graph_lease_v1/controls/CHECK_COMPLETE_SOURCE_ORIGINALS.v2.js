function checkSourceOriginals(C,carrierRaw,leaseRaw,stepRaw,parentRaw) {
 const need=C.need,pin=s=>C.pin(C.bytes(s));
 function decode(row) {
  const z=C.b64(row.data_base64||row.encoded.base64),want=row.original,compressed=row.compressed||row.encoded;
  need(Object.entries(C.pin(z)).every(([k,v])=>compressed[k]===v),"compressed full pin");
  need(z.length>6&&(z[0]&15)===8&&((z[0]<<8)+z[1])%31===0&&(z[1]&32)===0,"original zlib header");
  const d=C.inflate(z.subarray(2,z.length-4),want.bytes);need(Math.ceil(d.consumed_bits/8)===z.length-6,"whole DEFLATE EOF");
  let a=1,b=0;for(const x of d.bytes){a=(a+x)%65521;b=(b+a)%65521;}
  need((((b<<16)|a)>>>0)===(z[z.length-4]*16777216+z[z.length-3]*65536+z[z.length-2]*256+z[z.length-1])>>>0,"Adler32");
  need(Object.entries(C.pin(d.bytes)).every(([k,v])=>want[k]===v),"all original bytes SHA/Git");
  const s=C.string(d.bytes);need(pin(s).sha256===want.sha256,"exact UTF8");return s;
 }
 const q=JSON.parse(carrierRaw),rows={};
 need(q.files.length===16,"exact16 source records");
 for(const row of q.files){need(!Object.hasOwn(rows,row.path),"unique original path");rows[row.path]={raw:decode(row),pin:row.original,mode:row.mode};}
 const relation=JSON.parse(rows["complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json"].raw);
 const lease=JSON.parse(decode(JSON.parse(leaseRaw))),step=JSON.parse(stepRaw),parent=JSON.parse(parentRaw);
 const profile=JSON.parse(rows["complete113-v1/package/PROFILE.json"].raw);
 need(relation.all113.length===113&&relation.all113.filter(x=>x.changed).length===6,"full113 and exact six changes");
 need(relation.units.length===3&&relation.runtime.changes.length===2&&Object.keys(relation.runtime.appended_helpers).length===2,"three units/two bodies/two helpers");
 const byPath=Object.fromEntries(relation.all113.map(x=>[x.path,x]));
 const beforeRows=Object.fromEntries(parent.all113.map(x=>[x.path,x.after]));
 need(Object.keys(byPath).length===113&&Object.keys(beforeRows).length===113,"unique full member inventories");
 for(const [path,row]of Object.entries(byPath))need(JSON.stringify(row.before)===JSON.stringify(beforeRows[path]),"complete original parent113 "+path);
 for(const u of relation.units) {
  for(const side of ["before","after"]){need(["bytes","sha256","git_blob_sha"].every(k=>pin(u[side+"_utf8"])[k]===u[side][k]),"complete unit "+side);need(u[side+"_census"].declarations===u[side+"_utf8"].split("\n").filter(s=>s.startsWith("fn ")).length&&u[side+"_census"].declarations<=256,"all declarations including externals");}
  if(u.path.endsWith("scan3920v1_26.hepta")){
   need(u.before_utf8.split(step.complete_before).length===2&&u.before_utf8.replace(step.complete_before,step.complete_after)===u.after_utf8,"complete single bind body forward");
   need(u.after_utf8.replace(step.complete_after,step.complete_before)===u.before_utf8,"complete unit26 inverse");
   need(u.before_census.declarations===256&&u.after_census.declarations===256,"unit26 original256");
  }else{
   const original=lease.units.find(x=>x.path===u.path);
   need(original&&original.before===u.before_utf8&&original.after===u.after_utf8,"whole frozen donor unit pair");
  }
  need(JSON.stringify(u.before)===JSON.stringify(byPath[u.path].before)&&JSON.stringify(u.after)===JSON.stringify(byPath[u.path].after),"unit/all113 join");
 }
 const old=Object.fromEntries(parent.runtime.all4727_body_pins.map(x=>[x.name,x.after]));
 need(relation.runtime.all_prior_body_pins.length===4727,"all4727 original bodies");
 const changed=[];
 for(const row of relation.runtime.all_prior_body_pins){
  need(JSON.stringify(row.before)===JSON.stringify(old[row.name]),"full prior aggregate body pin");
  if(row.before.sha256!==row.after.sha256)changed.push(row.name);
 }
 need(changed.sort().join(",")==="adagrad_public_state_bind_v1,halfclone2806_global_dtype_audit","only two old aggregate bodies");
 const sb=relation.runtime.changes.find(x=>x.name===step.function),lb=relation.runtime.changes.find(x=>x.name==="halfclone2806_global_dtype_audit"),ld=lease.runtime.changes[0];
 need(sb.before_body===step.complete_before&&sb.after_body===step.complete_after,"exact step pair");
 need(lb.before_body===ld.before.text&&lb.after_body===ld.after.text,"exact graph audit pair");
 need(JSON.stringify(relation.runtime.appended_helpers)===JSON.stringify(lease.runtime.appended_helpers),"whole fixed two helpers");
 need(relation.runtime.exact_appended_suffix===Object.keys(relation.runtime.appended_helpers).sort().map(n=>relation.runtime.appended_helpers[n]).join(""),"exact adjacent complete helpers");
 for(const m of relation.metadata){need(pin(m.before_utf8).sha256===m.before.sha256&&pin(m.after_utf8).sha256===m.after.sha256,"complete metadata pair");need(rows["complete113-v1/package/"+m.path].raw===m.after_utf8,"physical original metadata join");}
 const e=relation.entry;need(e.before_utf8.replace(e.edit.before,e.edit.after)===e.after_utf8&&e.after_utf8.replace(e.edit.after,e.edit.before)===e.before_utf8,"whole ENTRY forward/inverse");
 need(e.after_utf8===rows["complete113-v1/ENTRY.py"].raw,"physical ENTRY join");
 need(profile.source_counts.functions===4729&&profile.source_counts.blocks===45835&&profile.source_counts.instructions===217867&&profile.source_counts.units_planned===64,"new complete source census");
 const gate=JSON.parse(rows["source-gate-process-v1/stdout"].raw),terminal=JSON.parse(rows["source-gate-process-v1/TERMINAL.json"].raw),prepare=JSON.parse(rows["prepare-process-v1/TERMINAL.json"].raw);
 need(gate.status==="PASS_COMPLETE110_SOURCE_ONLY"&&gate.source.complete_core_bodies_matched===4729&&gate.all_inputs_unchanged===true,"actual original full source gate");
 for(const t of [terminal,prepare])need(t.status==="PASS"&&t.exit_code===0&&t.stdout_EOF&&t.stderr_EOF&&t.actual_observed_resource_pass&&t.child_total_cpu_seconds<=10&&t.wall_seconds<=20,"actual original10CPU terminal");
 need(relation.client16.length===16&&relation.client16.every(x=>x.changed===false&&JSON.stringify(x.before)===JSON.stringify(x.after)),"current16 client remains exact");
 return {schema:"heptatorch.adagrad-step-lease.complete-source-transport-check.v1",status:"PASS_COMPLETE16_ORIGINALS_THREE_UNIT_INVERSES_AND_ORIGINAL_GATE_JOIN",carrier:pin(carrierRaw),complete_relation:rows["complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json"].pin,
 all113_parent_pins:true,original_bodies:4727,unchanged_original_bodies:4725,changed_old_bodies:changed,added_functions:2,unit_declarations:relation.units.map(u=>({path:u.path,before:u.before_census.declarations,after:u.after_census.declarations})),source_counts:profile.source_counts,imported_calls:relation.imported_calls_after,current_client16_unchanged:true,original_prepare_CPU:prepare.child_total_cpu_seconds,original_prepare_wall:prepare.wall_seconds,original_gate_CPU:terminal.child_total_cpu_seconds,original_gate_wall:terminal.wall_seconds,aggregate_whole_byte_inverse:"performed in captured original constructor; this V8 reader independently checks all complete unit pairs and all original aggregate body pins",native_executed:false,Torch_executed:false,source_VM_executed:false,original_JSON_bytes_unchanged:true};
}
