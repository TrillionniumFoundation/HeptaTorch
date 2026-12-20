function reviewGenerator64Composition(report, restoration, contract, originalPlan, S, U) {
  "use strict";
  const begin=S.audit.check_count, {need,equal,keys}=S;
  keys(report,["schema","source_only","native_qualification","complete_sources","original_module_line_unchanged","exports_before","exports_after","complete_copy_ranges","complete_probe_external_decisions","complete_coordinate_inverses","complete_whole_body_inverses","all10_Owner_bodies_equal","complete_probe_body_equal","all11_ABIs_and_calls_equal","joint_import_ABIs","original_Owner_import_ABIs","original_probe_import_ABIs","original_probe_step_calls","original_four_probe_name_edits"],"complete composition report");
  need(report.schema==="heptatorch.main3908.generator-probe64.composition.v1"&&report.source_only===true&&report.native_qualification==="HOLD","composition source-only schema");
  keys(report.complete_sources,["frozen_probe","owners","probe","joint"],"all four complete composition sources");
  for(const [name,value] of Object.entries(report.complete_sources)){keys(value,["complete_text","identity"],"composition source "+name);need(typeof value.complete_text==="string"&&/^[\x00-\x7f]*$/.test(value.complete_text),"entire ASCII "+name);equal(U.identity(value.complete_text),value.identity,"whole source identity "+name);}
  const raw=Object.fromEntries(Object.entries(report.complete_sources).map(([k,v])=>[k,v.complete_text]));
  equal(report.complete_sources.owners.identity,contract.Owner_source,"original Owner full identity");
  equal(report.complete_sources.probe.identity,contract.original_generator.probe,"original probe full identity");
  equal(report.complete_sources.frozen_probe.identity,{bytes:contract.original_generator.frozen_probe.bytes,sha256:contract.original_generator.frozen_probe.sha256},"frozen probe full identity");
  const edits=[];let cursor=0,delta=0;const pieces=[];
  for(const m of raw.frozen_probe.matchAll(/\bputw\b/g)){pieces.push(raw.frozen_probe.slice(cursor,m.index),"cg_putw");edits.push({before:"putw",after:"cg_putw",before_start:m.index,before_end:m.index+4,after_start:m.index+delta,after_end:m.index+delta+7});cursor=m.index+4;delta+=3;}
  pieces.push(raw.frozen_probe.slice(cursor));need(edits.length===4,"exact four original probe name changes");
  equal(pieces.join(""),raw.probe,"complete frozen-to-original probe forward");
  let inverse=raw.probe;for(const edit of edits.slice().reverse()){equal(inverse.slice(edit.after_start,edit.after_end),edit.after,"exact probe inverse coordinate");inverse=inverse.slice(0,edit.after_start)+edit.before+inverse.slice(edit.after_end);}
  equal(inverse,raw.frozen_probe,"complete frozen probe inverse");
  equal(edits,report.original_four_probe_name_edits,"all four composition edits");equal(edits,restoration.only_four_probe_name_edits,"all four restoration edits");
  equal(restoration.complete_probe_inverse,U.identity(inverse),"restoration complete probe inverse pin");
  const owner=S.hia(raw.owners,"owners","units/owners.hepta"),probe=S.hia(raw.probe,"original_standalone_probe","source/probe.hia"),joint=S.hia(raw.joint,"owners_probe","source/owners_probe.hepta");
  equal(owner.row,originalPlan.unit_roster[63],"entire independently parsed original Owner facts");
  equal(owner.row.exports,["step","close"],"Owner original export order");need(owner.row.functions===10&&Object.keys(owner.imports).length===21,"original10 Owner /21 imports");
  equal(Object.keys(probe.definitions),["probe"],"one original probe body");equal(probe.row.exports,["probe"],"one original probe export");
  for(const name of Object.keys(probe.definitions))need(!S.has(owner.definitions,name)&&!S.has(owner.imports,name),"new probe cannot alter original Owner name resolution");
  need(S.has(probe.imports,"step")&&probe.targets.probe.includes("step"),"original real step call");
  const retained=[],decisions=[],removed=[];
  for(const r of probe.records.filter(r=>r.kind==="external")){
    let action;
    if(S.has(owner.definitions,r.name)){equal(r.ABI,owner.signatures[r.name],"local provider ABI "+r.name);removed.push(r.name);action="local_definition_replaces_external";}
    else if(S.has(owner.imports,r.name)){equal(r.ABI,owner.imports[r.name],"shared original ABI "+r.name);action="equal_ABI_shared_external";}
    else {retained.push(r);action="new_external_copied_verbatim";}
    decisions.push({name:r.name,action,complete_original_declaration:r.raw,source_start:r.start,source_end:r.end,ABI:r.ABI});
  }
  equal(removed,["step"],"only step external becomes local");
  const chunks=[],copyRanges=[];let offset=0;
  function append(value,origin,label,start=null,end=null){copyRanges.push({output_start:offset,output_end:offset+value.length,origin,label,source_start:start,source_end:end,identity:U.identity(value)});chunks.push(value);offset+=value.length;}
  append(owner.module,"owners","module",0,owner.module.length);append("exports(step,close,probe)\n","generated","exports");
  for(const r of owner.records.filter(r=>r.kind==="external"))append(r.raw,"owners",r.name,r.start,r.end);
  for(const r of retained)append(r.raw,"probe",r.name,r.start,r.end);
  for(const [name,part] of [["owners",owner],["probe",probe]])for(const r of part.records.filter(r=>r.kind==="definition"))append(r.raw,name,r.name,r.start,r.end);
  equal(chunks.join(""),raw.joint,"independent whole joint source reconstruction");
  equal(copyRanges,report.complete_copy_ranges,"all contiguous joint-source coordinate rows");
  equal(decisions,report.complete_probe_external_decisions,"every complete original external decision");
  equal(owner.module,joint.module,"original Owner module line");
  equal(report.exports_before,owner.exportsRaw,"original export line");equal(report.exports_after,joint.exportsRaw,"joint complete export line");
  equal(joint.row.exports,["step","close","probe"],"joint export order");
  equal(Object.keys(joint.definitions),Object.keys(owner.definitions).concat(["probe"]),"all11 full function order");
  for(const source of [owner,probe])for(const [name,body] of Object.entries(source.definitions)){equal(joint.definitions[name],body,"entire unchanged HIA body "+name);equal(joint.signatures[name],source.signatures[name],"all original ABI "+name);equal(joint.targets[name],source.targets[name],"all ordered original call targets "+name);}
  const expectedImports=Object.assign(Object.create(null),owner.imports);for(const r of retained)expectedImports[r.name]=r.ABI;
  equal(joint.imports,expectedImports,"every merged import ABI");need(!S.has(joint.imports,"step"),"step is genuinely local");
  equal(report.original_Owner_import_ABIs,owner.imports,"all21 Owner import ABIs");equal(report.original_probe_import_ABIs,probe.imports,"all original probe import ABIs");equal(report.joint_import_ABIs,joint.imports,"all joint imports");
  equal(report.original_probe_step_calls,probe.targets.probe.filter(n=>n==="step").length,"all original step call sites");need(report.original_probe_step_calls===1,"one exact step site");
  const coordinate=Object.create(null),whole=Object.create(null);
  for(const [name,source] of [["owners",owner],["probe",probe]]){
    const parts=[source.module,source.exportsRaw];
    for(const r of source.records){const matches=copyRanges.filter(p=>p.origin===name&&p.source_start===r.start&&p.source_end===r.end);
      if(matches.length){need(matches.length===1,"unique inverse coordinate "+name+"/"+r.name);const p=matches[0],value=raw.joint.slice(p.output_start,p.output_end);equal(value,r.raw,"entire inverse segment "+name+"/"+r.name);parts.push(value);}
      else {need(name==="probe"&&r.kind==="external"&&!retained.some(x=>x.name===r.name),"only redundant original external omitted");const saved=decisions.find(x=>x.name===r.name);equal(saved.complete_original_declaration,r.raw,"omitted external retained in full");parts.push(saved.complete_original_declaration);}
    }
    const restored=parts.join("");equal(restored,raw[name],"complete source coordinate inverse "+name);coordinate[name]=U.identity(restored);
    const prefix=source.module+source.exportsRaw+source.records.filter(r=>r.kind==="external").map(r=>r.raw).join("");
    const bodies=[];for(const r of source.records.filter(r=>r.kind==="definition")){const start=raw.joint.indexOf(r.raw);need(start>=0&&start===raw.joint.lastIndexOf(r.raw),"unique entire body inverse "+name+"/"+r.name);bodies.push(raw.joint.slice(start,start+r.raw.length));}
    const rebuilt=prefix+bodies.join("");equal(rebuilt,raw[name],"complete whole-body inverse "+name);whole[name]=U.identity(rebuilt);
  }
  equal(coordinate,report.complete_coordinate_inverses,"entire coordinate inverse results");equal(whole,report.complete_whole_body_inverses,"entire whole-body inverse results");
  for(const k of ["original_module_line_unchanged","all10_Owner_bodies_equal","complete_probe_body_equal","all11_ABIs_and_calls_equal"])need(report[k]===true,"recomputed composition assertion "+k);
  need(raw.joint.length===28887&&joint.row.functions===11&&joint.row.signatures===33&&joint.row.blocks===74&&joint.row.instructions===309,"actual complete joint size and cost");
  const result={complete_sources:Object.fromEntries(Object.entries(report.complete_sources).map(([k,v])=>[k,v.identity])),copy_ranges:copyRanges.length,exact_probe_edits:edits,complete_coordinate_inverses:coordinate,complete_whole_body_inverses:whole,owner:{unit:owner.row,calls:owner.calls,bodies:owner.bodies},probe:{unit:probe.row,calls:probe.calls,bodies:probe.bodies},joint:{unit:joint.row,calls:joint.calls,bodies:joint.bodies},complete_composition_identity:U.identity(S.canonical(report)+"\n")};
  return S.stage("complete source composition and two independent inverses",begin,result);
}
