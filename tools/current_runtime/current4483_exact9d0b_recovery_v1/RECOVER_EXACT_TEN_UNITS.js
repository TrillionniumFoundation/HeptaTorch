function recoverChangedUnits(inputs, deps) {
  "use strict";
  const { parent_index, current_index, relation, parent_bodies } = inputs;
  const { bytes, sha256, gitBlobSHA1, crc32 } = deps;
  function requireTrue(value, label) { if (!value) throw Error(label); }
  function pin(text) { const b=bytes(text); return {bytes:b.length,sha256:sha256(b),git_blob_sha:gitBlobSHA1(b),CRC:crc32(b)}; }
  function match(text, expected, label) {
    requireTrue(typeof text==="string",label+": complete text");
    const got=pin(text);
    for (const k of ["bytes","sha256","git_blob_sha","CRC"]) if (expected[k]!==undefined) requireTrue(got[k]===expected[k],label+": "+k);
    return got;
  }
  function replaceOne(text, oldBody, newBody, label) {
    const at=text.indexOf(oldBody);
    requireTrue(at>=0 && text.indexOf(oldBody,at+1)<0,label+": unique complete function");
    return {text:text.slice(0,at)+newBody+text.slice(at+oldBody.length),offset_utf8:bytes(text.slice(0,at)).length};
  }
  const parent=new Map(parent_index.members.map(x=>[x.path,x]));
  const current=new Map(current_index.members.map(x=>[x.path,x]));
  requireTrue(parent.size===113&&current.size===113,"exact 113 member inventories");
  requireTrue([...parent.keys()].every(k=>current.has(k)),"same complete path population");
  requireTrue(relation.schema==="heptatorch.nonentry-dead-parameter-complete-source-relation.v1","relation schema");
  requireTrue(relation.functions.length===12 && relation.units.length===64,"exact 12 functions / 64 units");
  requireTrue(new Set(relation.functions.map(x=>x.function)).size===12,"unique twelve functions");
  requireTrue(new Set(relation.units.map(x=>x.name)).size===64,"unique 64 units");
  const runtimePath="source82/tools/current_runtime/source/runtime.hepta";
  for (const [p,w] of [[parent.get(runtimePath),relation.runtime_before],[current.get(runtimePath),relation.runtime_after]]) {
    requireTrue(p.bytes===w.bytes && p.sha256===w.sha256,"whole runtime identity in relation");
  }
  let edits=0,removedParameters=0,removedIncoming=0;
  for (const f of relation.functions) {
    match(f.complete_before_utf8,f.before,"before function "+f.function);
    match(f.complete_after_utf8,f.after,"after function "+f.function);
    requireTrue(f.complete_before_utf8.startsWith("fn "+f.function+"(")&&f.complete_after_utf8.startsWith("fn "+f.function+"("),"exact named function "+f.function);
    requireTrue(f.complete_before_utf8.endsWith("\nend\n")&&f.complete_after_utf8.endsWith("\nend\n"),"complete function terminator "+f.function);
    removedParameters+=f.removed_nonentry_parameters;removedIncoming+=f.removed_incoming_argument_slots;
  }
  requireTrue(removedParameters===89&&removedIncoming===138,"exact removed-slot census");
  const bodies={},rows=[];
  for (const u of relation.units) {
    const path="source82/tools/current_runtime/source/units/"+u.name+".hepta";
    const p=parent.get(path),n=current.get(path);
    requireTrue(p&&n,"unit appears in both complete inventories: "+u.name);
    requireTrue(p.bytes===u.before.bytes&&p.sha256===u.before.sha256,"unit before identity "+u.name);
    requireTrue(n.bytes===u.after.bytes&&n.sha256===u.after.sha256,"unit after identity "+u.name);
    const fs=relation.functions.filter(f=>f.unit===u.name);
    requireTrue(fs.length===u.changed_functions,"unit changed-function census "+u.name);
    if (fs.length===0) {
      requireTrue(p.bytes===n.bytes&&p.sha256===n.sha256&&p.git_blob_sha===n.git_blob_sha&&p.CRC===n.CRC,"unchanged whole unit "+u.name);
      rows.push({path,changed_functions:0,before:p,after:n,exact_inventory_identity:true});
      continue;
    }
    const before=parent_bodies[p.git_blob_sha];match(before,p,"parent complete unit "+u.name);
    let after=before;const locations=[];
    for (const f of fs) {
      const r=replaceOne(after,f.complete_before_utf8,f.complete_after_utf8,u.name+"/"+f.function);
      after=r.text;locations.push({function:f.function,forward_offset_utf8:r.offset_utf8,before:f.before,after:f.after});edits++;
    }
    const actual=match(after,n,"recovered complete unit "+u.name);
    let inverse=after;
    for (const f of [...fs].reverse()) inverse=replaceOne(inverse,f.complete_after_utf8,f.complete_before_utf8,"inverse "+u.name+"/"+f.function).text;
    requireTrue(inverse===before,"entire unit inverse "+u.name);
    bodies[path]=after;rows.push({path,changed_functions:fs.length,before:p,after:actual,locations,whole_inverse_equal:true});
  }
  requireTrue(edits===12&&Object.keys(bodies).length===10,"exact ten changed complete units and twelve replacements");
  requireTrue(rows.length===64,"all64 unit relation checked");
  return {bodies,report:{status:"PASS_EXACT_TEN_UNIT_RECOVERY_AND_COMPLETE_64_INVENTORY_RELATION",unit_population:64,changed_units:10,changed_functions:12,removed_nonentry_parameters:removedParameters,removed_incoming_argument_slots:removedIncoming,rows,native_executed:false,H_process_started:false,full_SOURCE_admission:null,semantic_qualification_added:false}};
}