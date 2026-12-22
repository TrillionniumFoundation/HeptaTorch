function buildR5PermuteRuntimeSuccessor(I,B,U){
  const checks=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true,classification:"SOURCE"});}
  function bound(role){const r=B[role],p=I.inputs[role];need(typeof r==="string"&&p,"complete "+role);const g=U.identity(r);for(const k of ["blob_sha","bytes","sha256"])need(g[k]===p[k],"whole "+role+" "+k);return r;}
  function swap(s,a,b,label){const at=s.indexOf(a);need(at>=0&&s.indexOf(a,at+a.length)<0,label+" unique");return {raw:s.slice(0,at)+b+s.slice(at+a.length),offset:at};}
  need(I.schema==="heptatorch.permute.r5-runtime-successor-input.v1","input schema");
  const before=bound("runtime"),O=JSON.parse(bound("original_runtime_inverse"));
  for(const role of Object.keys(I.inputs))if(!["runtime","original_runtime_inverse"].includes(role))bound(role);
  need(I.inputs.runtime.blob_sha==="f2980849381e689fbf02c1855b81c02f79363a3b","exact R5 Runtime");
  need(I.inputs.original_runtime_inverse.blob_sha==="48623d4019e9fb1a9dc4d1172bd78f43c8aa30d8","exact published insertion proof");
  need(O.unique_literal_edits.length===2,"exact two insertions");
  for(const [s,p]of [[O.complete_before,O.before],[O.complete_after,O.after]])for(const k of ["blob_sha","bytes","sha256"])need(U.identity(s)[k]===p[k],"whole original embedded Runtime "+k);
  let s=O.complete_before;
  for(const [i,e]of O.unique_literal_edits.entries())s=swap(s,e.before,e.after,"original forward "+i).raw;
  need(s===O.complete_after,"whole original replay");
  for(const [i,e]of [...O.unique_literal_edits].reverse().entries())s=swap(s,e.after,e.before,"original inverse "+i).raw;
  need(s===O.complete_before,"whole original inverse");
  const a=O.complete_before.split("\n"),b=before.split("\n"),d=[];
  need(a.length===b.length,"parent line count");
  for(let i=0;i<a.length;i++)if(a[i]!==b[i])d.push({line:i+1,before:a[i],after:b[i]});
  need(d.length===2&&d[0].before.startsWith("_SPEC = ")&&d[0].after.startsWith("_SPEC = "),"R5 protected Spec line");
  need(d[1].before==='              and self._proof["actual_ELF_relocation_rows_per_cold"] == 32570'&&d[1].after==='              and self._proof["actual_ELF_relocation_rows_per_cold"] == 31700',"R5 strict 31700 relocation guard");
  s=before;const edits=[];
  for(const [i,e]of O.unique_literal_edits.entries()){const r=swap(s,e.before,e.after,"R5 insertion "+i);edits.push({before:e.before,after:e.after,offset:r.offset});s=r.raw;}
  const after=s;
  for(const [i,e]of [...edits].reverse().entries())s=swap(s,e.after,e.before,"R5 inverse "+i).raw;
  need(s===before,"entire R5 inverse preserves every prior byte");
  let commuting=O.complete_after;
  for(const [i,x]of d.entries())commuting=swap(commuting,x.before+"\n",x.after+"\n","protected parent line "+i).raw;
  need(commuting===after,"complete candidate commutes with both protected R5 changes");
  for(const m of JSON.parse(B.entry_evidence).complete_runtime_methods.methods)need(after.includes(m.complete_body),"complete entry method preserved "+m.name);
  const patch={schema:"heptatorch.permute.r5-runtime-successor-component.v1",status:"SOURCE_CANDIDATE_PENDING_NEW_IMAGE",inputs:I.inputs,before:I.inputs.runtime,candidate:{path:I.output_path,...U.identity(after)},complete_before:before,complete_after:after,unique_literal_edits:edits,protected_parent_differences:d,whole_inverse_equal:true,actual_python:false,actual_Torch:false,actual_native:false,installable:false};
  return {schema:"heptatorch.permute.r5-runtime-successor-complete-return.v1",runtime:after,component:patch,checks,check_count:checks.length};
}
