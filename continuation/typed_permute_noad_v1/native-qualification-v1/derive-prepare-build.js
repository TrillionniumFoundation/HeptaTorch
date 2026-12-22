function deriveTypedPermutePrepareBuild(I,B,H) {
 const checks=[],need=(v,s)=>{checks.push({check:s,passed:!!v});if(!v)throw Error(s);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 need(I.schema==="heptatorch.typed-permute.noad.prepare-build-fixed-input.v1"&&I.rows.length===2,"fixed prepare and build derivation");
 const result=[];
 for(const row of I.rows) {
  const before=B[row.before.blob_sha];need(typeof before==="string"&&same(H.identity(before),id(row.before)),"whole fixed "+row.role+" before");
  let after=before;
  for(const edit of row.edits){need(after.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"exact ordered original span "+row.role);after=after.slice(0,edit.offset)+edit.after+after.slice(edit.offset+edit.before.length);}
  let restored=after;
  for(const edit of row.edits.slice().reverse()){need(restored.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact inverse span "+row.role);restored=restored.slice(0,edit.offset)+edit.before+restored.slice(edit.offset+edit.after.length);}
  need(restored===before,"whole file byte inverse "+row.role);
  need(!after.includes("heptatorch.f64.nested-sub.")&&!after.includes("45405")&&!after.includes("31775")&&!after.includes("45413")&&!after.includes("31782"),"no stale candidate schema/call budget "+row.role);
  need(after.includes("32768")&&after.includes("8384512")===before.includes("8384512"),"original actual native limits kept "+row.role);
  if(row.role==="prepare"){
   const begin=before.indexOf("                structural.check_function(name, body)"),end=before.indexOf("        calls = typed.scoped_calls(modules)",begin);
   need(begin>=0&&end>begin&&after.includes(before.slice(begin,end)),"whole original structure/header-entry/SSA checks unchanged");
   need(after.includes('len(structure_rows) == len(calls) == 4033')&&after.includes('typed = module(_typed_original_pin, "typed_permute_original_typed_calls")'),"actual original4033 typed checker directly retained");
  }else{
   const begin=before.indexOf("def native("),end=before.indexOf("\ndef main()",begin);
   need(begin>=0&&end>begin&&after.includes(before.slice(begin,end)),"entire original native tool call/limits/failure retention unchanged");
   need(after.includes('actual_cold_processes=130')&&after.includes('object_sets[0] == object_sets[1]'),"two complete actual cold object/image comparisons");
  }
  result.push({role:row.role,before:{...row.before,source:before},after:{path:row.path,...H.identity(after),source:after},edits:row.edits,whole_forward_inverse:true});
 }
 return {schema:"heptatorch.typed-permute.noad.prepare-build-generation-return.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION",checked:checks.length,checks,rows:result,base_source:I.base_source,candidate_component:I.candidate_component,source_construction:I.source_construction,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
