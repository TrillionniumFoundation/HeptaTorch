function deriveArgReduceFrontend(I,B,H) {
  "use strict";
  const checks=[];
  function need(ok,message){if(!ok)throw new Error(message);checks.push(message);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function read(pin){
    need(pin&&typeof pin.path==="string"&&typeof B[pin.blob_sha]==="string","whole input available: "+pin.path);
    const raw=B[pin.blob_sha],id=H.identity(raw);
    need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"three complete identities: "+pin.path);
    return raw;
  }
  need(I.schema==="heptatorch.public.arg-reduce.fixed-frontend-input.v1","fixed source-only input schema");
  const before=read(I.before),sourceRaw=read(I.source_contract),F=JSON.parse(read(I.authored_insertions));
  const S=JSON.parse(sourceRaw);
  need(Array.isArray(S.complete_units)&&S.complete_units.length===64,"the actual complete SOURCE contract is bound");
  need(F.schema==="heptatorch.public.arg-reduce.authored-python-insertions.v1"&&F.edits.length===2,"exact two authored complete insertion blocks");
  need(F.qualification.actual_CPython===false&&F.qualification.actual_Torch===false&&F.qualification.actual_native===false&&F.qualification.canonical_runtime_replaced===false,"generation grants no actual runtime qualification");
  need(F.scope.native_opcode===60017&&F.scope.native_actions.argmin===1&&F.scope.native_actions.argmax===2,"exact reviewed original command and actions");
  let current=before;const edits=[];
  for(const x of F.edits){
    need(typeof x.anchor==="string"&&typeof x.after==="string"&&x.after.length>0,"complete authored insertion strings");
    need(current.split(x.anchor).length===2,"unique actual current anchor: "+x.anchor.trim());
    const at=current.indexOf(x.anchor),offset=H.utf8(current.slice(0,at)).length;
    const edit={kind:"insert",anchor:x.anchor,before:"",after:x.after,offset_in_current_before_bytes:offset};
    edits.push(edit);current=current.slice(0,at)+x.after+current.slice(at);
  }
  need(current.includes("    def argmin(self, dim=None, keepdim=False):\n")&&current.includes("    def argmax(self, dim=None, keepdim=False):\n")&&current.includes("    def _arg_reduce(self, value, action, dim=None, keepdim=False):\n"),"the three exact public/runtime signatures are present");
  let inverse=current;
  for(const e of [...edits].reverse()){
    need(inverse.split(e.after).length===2,"unique complete inverse insertion");
    const at=inverse.indexOf(e.after);
    need(H.utf8(inverse.slice(0,at)).length===e.offset_in_current_before_bytes,"recorded byte offset holds in reverse order");
    inverse=inverse.slice(0,at)+inverse.slice(at+e.after.length);
  }
  need(inverse===before,"complete whole-file inverse equals actual canonical Runtime");
  const after={path:I.candidate_path,...H.identity(current)};
  const component={schema:"heptatorch.public.arg-reduce.frontend-component.v1",status:"PENDING_ACTUAL_SOURCE_NATIVE_AND_TORCH",before:I.before,after,edits,whole_inverse:H.identity(inverse),whole_original_runtime_bytes_preserved:true,source_contract:I.source_contract,scope:F.scope,qualification:F.qualification};
  const componentRaw=JSON.stringify(component,null,2)+"\n";
  need(same(after,I.expected_candidate),"actual generated candidate equals its fixed saved identity");
  need(same(H.identity(componentRaw),I.expected_component),"whole generated component equals its fixed saved identity");
  return {schema:"heptatorch.public.arg-reduce.complete-frontend-generation.v1",status:"PASS_COMPLETE_FINITE_SOURCE_DERIVATION",inputs:[I.before,I.source_contract,I.authored_insertions],checks,check_count:checks.length,outputs:[{path:I.candidate_path,...H.identity(current),complete_utf8:current},{path:I.component_path,...H.identity(componentRaw),complete_utf8:componentRaw}],complete_original_runtime_utf8:before,complete_inverse_utf8:inverse,actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false};
}
