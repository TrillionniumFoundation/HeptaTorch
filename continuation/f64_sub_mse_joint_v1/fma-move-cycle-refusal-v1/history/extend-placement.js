"use strict";
function createJointSubMsePlacement(U,T){
 const encode=x=>JSON.stringify(x,null,2)+"\n",same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&a.blob_sha===b.blob_sha;
 function extend(I,raws,records,parentRecords,capture){
  if(typeof capture!=="function")throw Error("complete capture required");
  const checks=[],need=(v,m)=>{if(!v)throw Error("joint placement: "+m);checks.push(m);};
  for(const role of ["placement","source","plan","sub","mse","fma"]){need(typeof raws[role]==="string"&&same(U.identity(raws[role]),I[role]),"whole fixed input "+role);}
  const K=JSON.parse(raws.placement),S=JSON.parse(raws.source),P=JSON.parse(raws.plan),sub=JSON.parse(raws.sub),mse=JSON.parse(raws.mse),fma=JSON.parse(raws.fma);
  need(encode(K)===raws.placement&&encode(S)===raws.source&&encode(P)===raws.plan,"original JSON serialization retained");
  need(K.replacements.length===8&&K.additions.length===0&&K.moves.length===1&&K.replacements.reduce((n,r)=>n+r.edits.length,0)===12,"exact published cumulative8/12/1 baseline");
  need(S.complete_counts.core_functions===4005&&S.complete_counts.native_definitions===4033&&S.complete_units.length===64&&records.length===64&&parentRecords.length===64,"exact4005/4033 and both whole64 records");
  const baseline=new Map(records.map(r=>[r.name,r])),parent=new Map(parentRecords.map(r=>[r.name,r])),parsed=new Map(),parentParsed=new Map();
  for(let i=0;i<records.length;i++)need(records[i].name===S.complete_units[i].name&&same(U.identity(records[i].raw),S.complete_units[i]),"whole current unit "+records[i].name);
  const parseCurrent=name=>{if(!parsed.has(name)){const r=baseline.get(name);need(!!r,"current provider "+name);parsed.set(name,T.parse(r.raw));}return parsed.get(name);};
  const parseParent=name=>{if(!parentParsed.has(name)){const r=parent.get(name);need(!!r,"original provider "+name);parentParsed.set(name,T.parse(r.raw));}return parentParsed.get(name);};
  need(JSON.stringify(sub.changed_functions)===JSON.stringify(["binary","f64binaryad_node_valid","f64binaryad_backward"])&&sub.added_functions.length===0&&sub.complete_replacements.length===3,"complete one-sided subtraction3/0 author population");
  need(mse.replacements.length===4&&mse.additions.length===0&&mse.moves.length===0&&JSON.stringify(mse.replacements.map(r=>r.name))===JSON.stringify(["mse_f64_v1_operand_valid","mse_f64_v1_check","mse_f64_v1_edges","mse_f64_v1_apply"]),"complete final inline MSE4/0 population");
  need(fma.replacements.length===0&&fma.additions.length===0&&fma.moves.length===1&&fma.moves[0].name==="native_elu_fma64"&&fma.moves[0].from_unit==="main_callforward_3908_v1_15"&&fma.moves[0].to_unit==="main_callforward_3908_v1_27","one exact whole FMA relocation");
  const out=JSON.parse(raws.placement),updated=[],added=[],editCounts=[];
  const authors=[...sub.complete_replacements.map(r=>({role:"sub",name:r.name,unit:r.whole_unit.name,pin:r.whole_unit,start:r.start,end:r.end,before:r.complete_before,after:r.complete_after,edits:r.literal_edits})),...mse.replacements.map(r=>({role:"mse",name:r.name,unit:r.unit_name,pin:r.whole_unit,start:r.start,end:r.end,before:r.complete_before,after:r.complete_after,edits:r.literal_edits}))];
  need(new Set(authors.map(r=>r.name)).size===7,"disjoint actual seven function replacements");
  for(const a of authors){
   const raw=baseline.get(a.unit)?.raw,cp=parseCurrent(a.unit),beforeRow=cp.rows.find(r=>!r.external&&r.name===a.name);
   need(typeof raw==="string"&&same(U.identity(raw),a.pin)&&beforeRow&&raw.slice(beforeRow.offset,beforeRow.end)===a.before&&a.start===beforeRow.offset&&a.end===beforeRow.end,"complete current function/range "+a.name);
   let body=a.before;const normalized=[];
   for(const e of a.edits){need(body.split(e.before).length===2,"unique full forward edit "+a.name+"/"+e.label);normalized.push({offset:body.indexOf(e.before),before:e.before,after:e.after,before_identity:U.identity(e.before),after_identity:U.identity(e.after)});body=body.replace(e.before,e.after);}
   need(body===a.after,"whole authored after "+a.name);
   for(const e of normalized.slice().reverse()){need(body.split(e.after).length===2,"unique full reverse edit "+a.name);body=body.replace(e.after,e.before);}
   need(body===a.before,"whole authored before restored "+a.name);
   const afterParsed=T.parse("hia-asm.v1 hepta.hia.program.v8 candidate\n"+a.after,false);
   need(afterParsed.rows.length===1&&afterParsed.rows[0].name===a.name&&encode(afterParsed.rows[0].ABI)===encode(beforeRow.ABI),"unchanged real parsed ABI "+a.name);
   const existing=out.replacements.find(r=>r.name===a.name);
   if(existing){
    need(a.role==="sub"&&existing.after===a.before&&existing.unit===a.unit,"exact next layer of previous subtraction "+a.name);
    updated.push({name:a.name,index:out.replacements.indexOf(existing),original_edit_count:existing.edits.length,original_after_identity:existing.after_identity});
    existing.after=a.after;existing.after_identity=U.identity(a.after);existing.edits.push(...normalized);out.body_map[a.name]=a.after;
   }else{
    need(a.role==="mse","new cumulative replacement is one of four MSE bodies");
    const pr=parent.get(a.unit),pp=parseParent(a.unit),old=pp.rows.find(r=>!r.external&&r.name===a.name);
    need(old&&pr.raw.slice(old.offset,old.end)===a.before&&encode(old.ABI)===encode(beforeRow.ABI),"whole immutable scalar before remains same "+a.name);
    const oldPin=I.parent_units.find(p=>p.name===a.unit);
    need(oldPin&&same(U.identity(pr.raw),oldPin),"whole original parent provider "+a.name);
    out.replacements.push({name:a.name,unit:a.unit,source_unit:oldPin,source_range:[old.offset,old.end],before:a.before,after:a.after,before_identity:U.identity(a.before),after_identity:U.identity(a.after),edits:normalized,ABI:beforeRow.ABI});
    out.body_map[a.name]=a.after;added.push(a.name);
   }
   editCounts.push({name:a.name,exact_edits:normalized.length,role:a.role});
  }
  const fm=fma.moves[0],fp=parseCurrent(fm.from_unit),fr=fp.rows.find(r=>!r.external&&r.name===fm.name);
  need(fr&&baseline.get(fm.from_unit).raw.slice(fr.offset,fr.end)===fm.body&&same(U.identity(fm.body),fm.identity)&&encode(fr.ABI)===encode(fm.ABI),"exact unchanged FMA full current body/ABI");
  need(parent.get(fm.from_unit).raw===baseline.get(fm.from_unit).raw&&parent.get(fm.to_unit).raw===baseline.get(fm.to_unit).raw,"FMA source and destination whole current units equal original scalar");
  need(!out.replacements.some(r=>r.name===fm.name)&&!out.moves.some(r=>r.name===fm.name),"whole relocation does not overlap any replacement or prior move");
  out.moves.push(JSON.parse(JSON.stringify(fm)));
  out.joint_revision={schema:"heptatorch.view44.one-sided-sub-mse-binary-fma.corrective-revision.v1",canonical_before_commit:I.canonical_before_commit,source_publication_commit:I.source_publication_commit,current_source_contract:I.source,current_source:S.source,current_plan:I.plan,current_plan_manifest:I.plan_manifest,current_published_units:S.complete_units,previous_placement:I.placement,exact_replacement_names:authors.map(r=>r.name),updated_cumulative_replacements:updated.map(r=>r.name),new_cumulative_replacements:added,exact_edits:editCounts.reduce((n,r)=>n+r.exact_edits,0),additions:[],new_moves:[{name:fm.name,from_unit:fm.from_unit,to_unit:fm.to_unit,identity:fm.identity}],expected_changed_current_units:["main_callforward_3908_v1_15","main_callforward_3908_v1_27","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_52"],original_function_count_preserved:4005,qualification_transferred:false};
  out.joint_component_sources=[{role:"sub",pin:I.sub},{role:"mse",pin:I.mse},{role:"fma",pin:I.fma}];
  out.complete_joint_inverse={schema:"heptatorch.view44.joint-placement-complete-inverse.v1",placement_before:I.placement,original_replacement_count:K.replacements.length,original_move_count:K.moves.length,updated_rows:updated,added_body_map_keys:added,removed_keys:["joint_revision","joint_component_sources","complete_joint_inverse"]};
  const restored=JSON.parse(encode(out));
  for(const row of restored.complete_joint_inverse.updated_rows){
   const r=restored.replacements[row.index];need(r.name===row.name,"exact prior placement row "+row.name);
   let body=r.after;
   for(const e of r.edits.slice(row.original_edit_count).reverse()){need(body.split(e.after).length===2,"unique cumulative row inverse "+row.name);body=body.replace(e.after,e.before);}
   need(same(U.identity(body),row.original_after_identity),"exact original cumulative after "+row.name);
   r.after=body;r.after_identity=row.original_after_identity;r.edits=r.edits.slice(0,row.original_edit_count);restored.body_map[row.name]=body;
  }
  restored.replacements=restored.replacements.slice(0,restored.complete_joint_inverse.original_replacement_count);restored.moves=restored.moves.slice(0,restored.complete_joint_inverse.original_move_count);
  for(const name of restored.complete_joint_inverse.added_body_map_keys)delete restored.body_map[name];
  for(const key of out.complete_joint_inverse.removed_keys)delete restored[key];
  need(encode(restored)===raws.placement,"entire previous placement restored exactly including all original layers");
  const census={replacements:out.replacements.length,exact_edits:out.replacements.reduce((n,r)=>n+r.edits.length,0),additions:out.additions.length,moves:out.moves.length};
  need(census.replacements===12&&census.exact_edits===26&&census.additions===0&&census.moves===2,"actual cumulative12/26/0/2 from complete placement");
  need(out.joint_revision.exact_edits===14&&updated.length===3&&added.length===4,"actual immediate3 updated plus4 new replacements/14 edits");
  const result={schema:"heptatorch.view44.joint-placement-derivation.v1",status:"PASS_FINITE_SOURCE_PLACEMENT_ONLY",checks:checks.length,complete_checks:checks,inputs:I,component:U.identity(encode(out)),cumulative_inverse_census:census,immediate_edit_counts:editCounts,entire_previous_placement_inverse:true,complete_previous_placement_identity:U.identity(encode(restored)),actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,whole_graph_executed:false};
  capture("complete-placement",encode(out));capture("complete-result",encode(result));
  return result;
 }
 return Object.freeze({extend});
}
