function verify(input, C) {
 const pin = raw => ({bytes:C.utf8(raw).length,sha256:C.sha256(C.utf8(raw))});
 const same = (a,b) => a.bytes===b.bytes && a.sha256===b.sha256;
 const need = (v,m) => { if(!v) throw new Error(m); };
 const records=[];
 function whole(label, original, derived, edits, proof) {
  let current=original;
  for (const e of edits) {
   const n=e.count ?? e.occurrences;
   need(typeof e.before==="string"&&e.before.length>0,"nonempty forward "+label);
   need(current.split(e.before).length-1===n,"forward census "+label);
   current=current.split(e.before).join(e.after);
  }
  need(current===derived,"whole forward "+label);
  let restored=derived;
  for(const e of [...edits].reverse()){
   const n=e.count ?? e.occurrences;
   need(e.after.length>0,"nonempty inverse "+label);
   need(restored.split(e.after).length-1===n,"inverse census "+label);
   restored=restored.split(e.after).join(e.before);
  }
  need(restored===original,"whole inverse "+label);
  if(proof){need(same(pin(original),proof.original||proof.basis),"original pin "+label);need(same(pin(derived),proof.derived),"derived pin "+label);}
  records.push({label,edits:edits.length,original:pin(original),derived:pin(derived),complete_forward:true,complete_inverse:true});
 }
 const N=input.native,R=input.reference;
 const f32=JSON.parse(N["f32-observer-inverse.json"]);
 whole("native F32 all16",N["basis-retained16.py"],N["probe.py"],f32.edits,f32);
 const partial=JSON.parse(N["partial58-probe-inverse.json"]);
 whole("original retained16 partial58",N["basis-partial58-probe.py"],N["basis-retained16.py"],partial.edits,partial);
 for(const [label,q] of Object.entries(input.requests)){
  whole(label+" controller",q.controller_inverse.basis,q.request.args.at(-1),q.controller_inverse.edits);
 }
 const data=JSON.parse(input.requests.strict.request.stdin);
 need(data.code===input.comparator&&data.basis===input.basisComparator,"complete current comparator and recorded basis");
 whole("strict all14 comparator",data.basis,data.code,data.edits);
 const dtype=JSON.parse(R["dtype-observer-inverse.json"]);
 for(const name of ["original-reference.py","worker.py"]){const p=dtype.files[name];whole("reference actual dtype "+name,R["basis-f32-v1-"+name],R[name],p.edits,p);}
 const coord=JSON.parse(R["coordinator-dtype-inverse.json"]);
 whole("reference dtype coordinator",R["basis-f32-v2-run.py"],R["run.py"],coord.edits,coord);
 const before=JSON.parse(R["f32-source-inverse.json"]);
 for(const [name,derivedName] of [["driver.py","driver.py"],["run.py","basis-f32-v2-run.py"],["worker.py","basis-f32-v1-worker.py"]]){
  const p=before.files[name];whole("reference F32 population "+name,R["basis-f64-"+name],R[derivedName],p.edits,p);
 }
 const ownerEdits=[
  ["        if prior[0]<=4 and prior[4]:\n            return super().tensor(token)\n",""],
  ['q=self.one((147,1,2,token))["payload"]','q=self.one((202,1,2,token))["payload"]'],
  ['data=self.one((147,1,3,token))','data=self.one((202,1,3,token))']
 ];
 let owner=N["observer-basis/probe.py"],changed=owner,spans=[];
 for(const [before,after] of ownerEdits){need(changed.split(before).length-1===1,"owner whole callsite");const at=changed.indexOf(before);spans.push({at,before,after});changed=changed.slice(0,at)+after+changed.slice(at+before.length);}
 let restored=changed;for(const e of [...spans].reverse()){need(restored.slice(e.at,e.at+e.after.length)===e.after,"owner exact inverse span");restored=restored.slice(0,e.at)+e.before+restored.slice(e.at+e.after.length);}
 need(restored===owner,"whole original Owner observer");
 records.push({label:"complete Owner 202 query path",edits:3,original:pin(owner),derived:pin(changed),complete_forward:true,complete_inverse:true});
 const nativeIndex=input.nativeIndex;
 need(Object.keys(N).sort().join("\n")===Object.keys(nativeIndex).sort().join("\n"),"all31 source files");
 for(const [name,wanted] of Object.entries(nativeIndex))need(same(pin(N[name]),wanted),"whole source "+name);
 const refIndex=JSON.parse(R["source-index.json"]);
 need(Object.keys(R).sort().join("\n")===[...Object.keys(refIndex.files),"source-index.json"].sort().join("\n"),"all22 reference files");
 for(const [name,wanted] of Object.entries(refIndex.files))need(same(pin(R[name]),wanted),"whole reference "+name);
 need(N["cases.json"]===R["cases.json"],"complete same literal cases");
 const plan=JSON.parse(N["cases.json"]);
 const population=plan.cases.map(c=>[c.rank,c.unary_operation,c.order,c.backward_opcode].join("/")).sort();
 const expected=[];for(const r of [5,64])for(const u of [14,15])for(const d of ["prefix","suffix"])for(const b of [57,58])expected.push([r,u,d,b].join("/"));
 need(plan.cases.length===16 && population.join("\n")===expected.sort().join("\n"),"complete16 Cartesian population");
 need(plan.cases.every(c=>c.seed.dtype===0 && Object.values(c.inputs).every(x=>x.dtype===0&&x.requires===1)),"all F32 actual two-parent literals");
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"];
 const block=input.comparator.slice(input.comparator.indexOf("FIELDS = ("),input.comparator.indexOf("def need"));
 const extracted=[...block.matchAll(/"([^"]+)"/g)].map(m=>m[1]);need(extracted.join("/")===fields.join("/"),"all14 field definition");
 const old=input.oldStrict;
 need(old.status==="FAIL_STRICT_NUMERICS"&&old.cases_observed===16&&old.field_comparisons===2688&&old.tensor_snapshots===192,"original actual strict population");
 need(old.differences.length===72&&new Set(old.differences.map(x=>x.name)).size===8&&old.differences.every(x=>x.name.includes("_tanh_")&&["logical_hex","storage_hex"].includes(x.field)),"all original72 tanh differences");
 return {schema:"heptatorch.original-f32-nonleaf16.readonly-entry-check.v1",status:"PASS_COMPLETE_SOURCE_AND_ORIGINAL_INVERSES_ONLY",records,whole_edit_count:records.reduce((n,x)=>n+x.edits,0),native_source_files:31,reference_source_files:22,literal_cases:16,fields,original_failed_cases:8,original_differences:72,native_executed:false,Torch_executed:false,new_candidate_profile_bound:false,new_numerical_qualification:false};
}
