"use strict";
function normalizePostscanComponent106(A,C,P,T,U) {
 const checks=[],need=(v,s)=>{if(!v)throw Error(s);checks.push(s);};
 need(A.schema==="heptatorch.f64-postscan.backward.function-component.v1"&&A.status==="SOURCE_COMPONENT_NATIVE_PENDING","exact SOURCE author schema");
 need(A.actual_CPython===false&&A.actual_native===false&&A.actual_Torch===false&&A.refs_written===false,"original pending execution and ref flags");
 need(A.replacements.length===1&&A.additions.length===0&&A.moves.length===1,"exact one replacement one unchanged body move");
 const replacements=A.replacements.map(r=>{
  const parsed=T.parse("hia-asm.v1 hepta.hia.program.v8 component\n"+r.after,false);
  need(parsed.rows.length===1&&parsed.rows[0].name===r.name,"complete replacement function");
  need(JSON.stringify(parsed.rows[0].ABI)===JSON.stringify(P.complete_provider_ABIs[r.name].ABI),"original ABI derived from exact parent plan");
  let body=r.before;
  const edits=r.edits.map((e,i)=>{
   need(body.slice(e.offset,e.offset+e.before.length)===e.before&&body.split(e.before).length===2,"exact unique author edit offset "+i);
   const before=U.identity(body);need(before.bytes===e.stage_before_identity.bytes&&before.sha256===e.stage_before_identity.sha256,"complete edit before "+i);
   body=body.slice(0,e.offset)+e.after+body.slice(e.offset+e.before.length);
   const after=U.identity(body);need(after.bytes===e.stage_after_identity.bytes&&after.sha256===e.stage_after_identity.sha256,"complete edit after "+i);
   return {label:"author-edit-"+i+"-at-"+e.offset,before:e.before,after:e.after};
  });
  need(body===r.after,"whole author replacement forward");
  for(const e of edits.slice().reverse()){need(body.split(e.after).length===2,"unique entire inverse");body=body.replace(e.after,e.before);}
  need(body===r.before,"whole author replacement inverse");
  return {name:r.name,complete_before:r.before,complete_after:r.after,before_identity:r.before_identity,after_identity:r.after_identity,ABI:parsed.rows[0].ABI,edits};
 });
 const moves=A.moves.map(m=>{
  need(Number.isInteger(m.from_unit)&&Number.isInteger(m.to_unit),"original numeric unit labels");
  const from="main_callforward_3908_v1_"+String(m.from_unit).padStart(2,"0"),to="main_callforward_3908_v1_"+String(m.to_unit).padStart(2,"0");
  need(from===m.original_location.unit.name&&C.complete_units.some(r=>r.name===from)&&C.complete_units.some(r=>r.name===to),"numeric labels resolve to exact existing units");
  return {name:m.name,from_unit:from,to_unit:to,complete_body:m.complete_body,identity:m.identity,ABI:m.ABI};
 });
 return {schema:"heptatorch.root106.postscan-normalized-composer-input.v1",source_only:true,author_component:U.identity(JSON.stringify(A,null,2)+"\n"),normalization_checks:checks,replacements,additions:[],moves,scope:A.scope};
}
