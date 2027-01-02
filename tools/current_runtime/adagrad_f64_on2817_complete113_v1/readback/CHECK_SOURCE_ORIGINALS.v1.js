function checkSourceOriginals(C,originals,clearRaw){
  const map=new Map(originals.map(x=>[x.path,x]));
  function need(x,m){C.need(x,m);}function same(a,b,m){need(a.bytes===b.bytes&&a.sha256===b.sha256&&a.git_blob_sha===b.git_blob_sha,m);}
  function rawPin(s,p,m){same(C.pin(C.bytes(s)),p,m);}
  function replace(s,a,b,m){need(s.split(a).length===2,m+" unique old");const n=s.replace(a,b);need(n.split(b).length===2&&n.replace(b,a)===s,m+" exact inverse");return n;}
  const rel=JSON.parse(map.get("complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json").raw),clear=JSON.parse(clearRaw);
  const gate=JSON.parse(map.get("source-gate-process-v1/stdout").raw),rep=JSON.parse(map.get("complete113-v1/REPORT.json").raw);
  need(rel.all113.length===113&&new Set(rel.all113.map(x=>x.path)).size===113,"all113");
  const changed=rel.all113.filter(x=>x.changed);need(changed.length===4,"exact four changed members");
  for(const row of rel.all113)need(row.changed===(row.before.sha256!==row.after.sha256),"declared member relation");
  need(rel.runtime.before.sha256==="2817d43678dee729796250d7e655ed88564d9450bfcccbbe7c8b80473ce40c33"&&rel.runtime.after.sha256==="dc5a9f6b29c0acc4514cd71f981a2ef92757bf8cda1393d7845039089cbd45b9","exact parent and candidate");
  need(rel.runtime.edits.length===2,"two HIA bodies");let unit=rel.unit.before_utf8;
  rawPin(unit,rel.unit.before,"whole old unit");rawPin(rel.unit.after_utf8,rel.unit.after,"whole new unit");
  for(const e of rel.runtime.edits){rawPin(e.before_body,e.before_pin,"whole old function");rawPin(e.after_body,e.after_pin,"whole new function");need(replace(e.before_body,e.before,e.after,e.function)===e.after_body,"single predicate body relation");unit=replace(unit,e.before_body,e.after_body,"whole unit "+e.function);}
  need(unit===rel.unit.after_utf8,"whole unit complete forward and reverse");
  need(rel.unit.before_census.declarations===256&&rel.unit.after_census.declarations===256&&rel.unit.before_census.definitions===119&&rel.unit.after_census.definitions===119&&rel.unit.after_census.imports===137,"unchanged full declaration cap");
  const bodyRows=rel.runtime.all4727_body_pins;need(bodyRows.length===4727&&new Set(bodyRows.map(x=>x.name)).size===4727,"all4727 body population");
  const bc=bodyRows.filter(x=>x.before.sha256!==x.after.sha256);need(bc.length===2,"only two body pins differ");
  for(const e of rel.runtime.edits){const b=bc.find(x=>x.name===e.function);need(b,"changed body mapped");same(b.before,e.before_pin,"body old pin");same(b.after,e.after_pin,"body new pin");}
  for(const e of clear.assembly_relation.patch.changed){const p=C.pin(C.bytes(e.after)),b=bodyRows.find(x=>x.name===e.name);same(b.before,p,"clear prior complete body");same(b.after,p,"clear current complete body");}
  for(const [name,u]of Object.entries(clear.assembly_relation.unit_relation)){const p=C.pin(C.bytes(u.after_content)),row=rel.all113.find(x=>x.path.endsWith("/"+name+".hepta"));same(row.before,p,"clear prior whole unit");same(row.after,p,"clear current whole unit");}
  for(const m of rel.metadata){rawPin(m.before_utf8,m.before,"old metadata");rawPin(m.after_utf8,m.after,"new metadata");const row=rel.all113.find(x=>x.path===m.path);same(row.before,m.before,"metadata member before");same(row.after,m.after,"metadata member after");}
  rawPin(rel.entry.before_utf8,rel.entry.before,"old entry");rawPin(rel.entry.after_utf8,rel.entry.after,"new entry");need(replace(rel.entry.before_utf8,rel.entry.edit.before,rel.entry.edit.after,"entry profile binding")===rel.entry.after_utf8,"entry full inverse");
  need(rel.client.all16.length===16&&rel.client.all16.filter(x=>x.changed).length===1,"current16 client");
  let client=rel.client.before_utf8;for(const e of rel.client.edits)client=replace(client,e.before,e.after,"client admission edit");
  need(client===rel.client.after_utf8,"complete client reverse");const opt=rel.client.all16.find(x=>x.path==="optim/__init__.py");rawPin(rel.client.before_utf8,opt.before,"client old optim");rawPin(client,opt.after,"client new optim");
  need(rel.client.all16.find(x=>x.path==="_tensor.py").after.sha256==="9ab52bc4741b816922597dbea6eb2948f2e405a35980ccf69d4c22cbb26f82f8","current tensor body retained");
  need(gate.status==="PASS_COMPLETE110_SOURCE_ONLY"&&gate.all_inputs_unchanged===true&&gate.native_tools_executed===false&&gate.runtime_qualified===false,"original SOURCE-only gate");
  for(const [k,v]of Object.entries({functions:4727,blocks:45815,instructions:217659,units_planned:64})){need(gate.source[k]===v&&rel.source_counts[k]===v,"complete original census "+k);}
  need(gate.source.source_sha256===rel.runtime.after.sha256&&gate.source.complete_core_bodies_matched===4727,"actual gate exact runtime");
  need(rep.all4725_other_original_bodies_unchanged===true&&rep.all63_other_units_unchanged===true,"original complete constructor preservation result");
  const terminals=[];
  for(const d of ["prepare-process-v1","source-gate-process-v1"]){
    const t=JSON.parse(map.get(d+"/TERMINAL.json").raw),q=map.get(d+"/REQUEST.json");
    same(t.request,q.pin,"actual request pin");same(t.stdout,map.get(d+"/stdout").pin,"actual stdout pin");same(t.stderr,map.get(d+"/stderr").pin,"actual stderr pin");
    need(t.status==="PASS"&&t.exit_code===0&&t.wait_returned===true&&t.stdout_EOF===true&&t.stderr_EOF===true&&t.timed_out===false,"original complete terminal");
    need(t.child_total_cpu_seconds<=10&&t.wall_seconds<=20&&t.limits.CPU_seconds===10&&t.limits.alarm_seconds===15&&t.limits.outer_seconds===20&&t.limits.AS_bytes===268435456&&t.limits.nice===19,"original actual resource observations");
    need(t.aggregate_cgroup_qualification===false&&t.native_tools_executed===false,"qualification scope");terminals.push({path:d+"/TERMINAL.json",pin:map.get(d+"/TERMINAL.json").pin,CPU_seconds:t.child_total_cpu_seconds,wall_seconds:t.wall_seconds,max_rss_kib:t.max_rss_kib});
  }
  return {status:"PASS_COMPLETE_SOURCE_ORIGINALS_BOUNDARY_AND_INVERSE_READBACK",source_only:true,original_programs_rerun:false,complete_changed_unit_and_two_body_reverse:true,preserved_clear_full_units_and_bodies:true,current_client16_complete_optim_reverse:true,all113_pins:113,unchanged_members:109,all_body_pin_rows:4727,changed_body_pin_rows:2,source_counts:rel.source_counts,runtime:rel.runtime.after,terminals,full_runtime_parse_not_repeated:true,actual_full_source_gate_original_stdout:map.get("source-gate-process-v1/stdout").pin,native_qualification:false,aggregate_cgroup_qualification:false};
}
