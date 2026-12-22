function buildParameterPermuteRuntimeSuccessor(I,B,U){
  const checks=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true,classification:"SOURCE"});}
  function bound(role){const r=B[role],p=I.inputs[role];need(typeof r==="string"&&p,"complete "+role);const g=U.identity(r);for(const k of ["blob_sha","bytes","sha256"])need(g[k]===p[k],"whole "+role+" "+k);return r;}
  function swap(s,a,b,label){const at=s.indexOf(a);need(at>=0&&s.indexOf(a,at+a.length)<0,label+" unique");return {raw:s.slice(0,at)+b+s.slice(at+a.length),offset:at};}
  need(I.schema==="heptatorch.permute.parameter-runtime-successor-input.v1","input schema");
  const before=bound("runtime"),O=JSON.parse(bound("original_runtime_inverse"));
  for(const role of Object.keys(I.inputs))if(!["runtime","original_runtime_inverse"].includes(role))bound(role);
  need(I.inputs.runtime.blob_sha==="a45c299e4f0102c9ec97ddf6d49581c07c646782","exact Parameter Runtime");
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
  const exact_parent_lines=[{"line":30,"before":"_SPEC = {\"bytes\":22385,\"sha256\":\"8b07f2fed4bedef7c68440564c4cdc6fe0c9da16b3f0e23e47f185abd7f87659\"}","after":"_SPEC = {\"bytes\":28761,\"sha256\":\"aeae424737e5aa007226cd8b31181f9e0802224b04970a1871211e90eba12610\"}"},{"line":525,"before":"              and spec[\"source\"] == {\"bytes\":13317010,\"sha256\":\"043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb\"}","after":"              and spec[\"source\"] == {\"bytes\":13317100,\"sha256\":\"be4e137f02607c316b6b38cf9beda9d53a08656d416e997639a3e35c0c98490c\"}"},{"line":588,"before":"              and self._proof[\"actual_ELF_relocation_rows_per_cold\"] == 32570","after":"              and self._proof[\"actual_ELF_relocation_rows_per_cold\"] == 31701"},{"line":590,"before":"              and self._proof[\"all_source_call_sites\"] == 45255,","after":"              and self._proof[\"all_source_call_sites\"] == 45256,"}];
  need(JSON.stringify(d)===JSON.stringify(exact_parent_lines),"four exact current Parameter specification, aggregate and main-call guards");
  s=before;const edits=[];
  for(const [i,e]of O.unique_literal_edits.entries()){const r=swap(s,e.before,e.after,"Parameter insertion "+i);edits.push({before:e.before,after:e.after,offset:r.offset});s=r.raw;}
  const after=s;
  for(const [i,e]of [...edits].reverse().entries())s=swap(s,e.after,e.before,"Parameter inverse "+i).raw;
  need(s===before,"entire Parameter inverse preserves every prior byte");
  let commuting=O.complete_after;
  for(const [i,x]of d.entries())commuting=swap(commuting,x.before+"\n",x.after+"\n","protected parent line "+i).raw;
  need(commuting===after,"complete candidate commutes with all four protected Parameter changes");
  for(const m of JSON.parse(B.entry_evidence).complete_runtime_methods.methods)need(after.includes(m.complete_body),"complete entry method preserved "+m.name);
  const patch={schema:"heptatorch.permute.parameter-runtime-successor-component.v1",status:"SOURCE_CANDIDATE_PENDING_NEW_IMAGE",inputs:I.inputs,before:I.inputs.runtime,candidate:{path:I.output_path,...U.identity(after)},complete_before:before,complete_after:after,unique_literal_edits:edits,protected_parent_differences:d,whole_inverse_equal:true,actual_python:false,actual_Torch:false,actual_native:false,installable:false};
  return {schema:"heptatorch.permute.parameter-runtime-successor-complete-return.v1",runtime:after,component:patch,checks,check_count:checks.length};
}
