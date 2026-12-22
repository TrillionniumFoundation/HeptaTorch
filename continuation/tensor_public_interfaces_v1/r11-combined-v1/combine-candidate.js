"use strict";
function createCombinedPublicInterfaceCandidate(H) {
  async function run(I, readWhole, capture) {
    const checks = [], reads = [];
    function need(ok, label) { if (!ok) throw new Error(label); checks.push(label); }
    function same(a,b) { return JSON.stringify(a) === JSON.stringify(b); }
    function id(raw) { return H.identity(raw); }
    function triple(pin) { return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}; }
    async function get(role,pin) {
      const raw=await readWhole(pin);
      need(typeof raw==="string" && same(id(raw),triple(pin)),role+" complete three identities");
      reads.push({role,pin});
      return raw;
    }
    function one(raw,old,value,label) {
      need(typeof old==="string" && old.length>0 && raw.split(old).length===2,label+" unique old literal");
      return raw.replace(old,value);
    }
    need(I.schema==="heptatorch.public-interfaces.combined-candidate-input.v1","fixed input schema");
    const base=await get("current_runtime",I.current_runtime);
    const spec=await get("current_spec",I.current_spec);
    const old=await get("historical_runtime",I.historical_runtime);
    const tc=JSON.parse(await get("transpose_component",I.transpose_component));
    const mc=JSON.parse(await get("metadata_component",I.metadata_component));
    const tCandidate=await get("transpose_candidate",I.transpose_candidate);
    const mCandidate=await get("metadata_candidate",I.metadata_candidate);
    need(tc.schema==="heptatorch.tensor.transpose-aliases.complete-frontend-component.v1"
      && mc.schema==="heptatorch.tensor-metadata.complete-frontend-component.v1","exact original component schemas");
    need(tc.complete_before===old && mc.complete_before===old,"both original candidates share entire historical runtime");
    need(tc.complete_after===tCandidate && mc.complete_after===mCandidate,"both complete embedded afters equal actual saved candidates");
    need(same(tc.before,id(old)) && same(tc.after,id(tCandidate))
      && same(triple(mc.source_parent),id(old)) && same(triple(mc.candidate),id(mCandidate)),
      "all original runtime identities match complete actual bytes");
    need(tc.unique_literal_edits.length===1 && mc.literal_edits.length===1,"two original single insertions");
    const oldSpec=old.match(/^_SPEC = (.+)$/m), newSpec=base.match(/^_SPEC = (.+)$/m);
    need(oldSpec && newSpec && old.split(oldSpec[0]).length===2 && base.split(newSpec[0]).length===2,
      "one complete source Spec constant per historical/current runtime");
    const specPair={bytes:I.current_spec.bytes,sha256:I.current_spec.sha256};
    need(same(JSON.parse(newSpec[1]),specPair),"current Runtime Spec equals complete current Spec file");
    need(one(old,oldSpec[0],newSpec[0],"historical to current Spec")===base,
      "entire current base differs from historical base only in one exact Spec literal");
    need(JSON.parse(spec).source!==undefined,"whole source Spec parsed");
    const te=tc.unique_literal_edits[0], me=mc.literal_edits[0];
    need(te.count===1 && te.after.endsWith(te.before),"transpose original literal is one pure insertion");
    const tText=te.after.slice(0,te.after.length-te.before.length);
    need(me.old==="" && mc.anchor==="    def numel(self):\n"
      && old.slice(me.utf8_offset,me.utf8_offset+mc.anchor.length)===mc.anchor,"metadata original empty insertion has exact anchor");
    const mText=me.new;
    need(one(old,te.before,te.after,"original transpose forward")===tCandidate
      && one(tCandidate,te.after,te.before,"original transpose inverse")===old,"original transpose full forward and inverse");
    need(one(old,mc.anchor,mText+mc.anchor,"original metadata forward")===mCandidate
      && one(mCandidate,mText+mc.anchor,mc.anchor,"original metadata inverse")===old,"original metadata full forward and inverse");
    need(H.utf8(base).length===base.length && H.utf8(tText).length===tText.length
      && H.utf8(mText).length===mText.length,"complete byte offsets use verified ASCII source");
    const anchorT=base.indexOf(te.before),anchorM=base.indexOf(mc.anchor);
    need(anchorM>=0 && anchorM<anchorT && base.split(mc.anchor).length===2
      && base.split(te.before).length===2,"two distinct unique current Tensor method anchors");
    let after=one(base,mc.anchor,mText+mc.anchor,"current metadata insertion");
    after=one(after,te.before,tText+te.before,"current transpose insertion");
    const other=one(one(base,te.before,tText+te.before,"alternate transpose first"),
      mc.anchor,mText+mc.anchor,"alternate metadata second");
    need(after===other,"both actual insertion orders commute byte-for-byte");
    let inverse=one(after,tText+te.before,te.before,"combined transpose inverse");
    inverse=one(inverse,mText+mc.anchor,mc.anchor,"combined metadata inverse");
    need(inverse===base,"complete combined reverse returns current original runtime");
    need(after.match(/^_SPEC = .+$/m)[0]===newSpec[0],"current Spec constant preserved verbatim");
    need(id(after).bytes===126140 && tText.length===1670 && mText.length===995,
      "only the exact1670-byte and995-byte original additions");
    const edits=[
      {role:"metadata7",before_byte_offset:anchorM,anchor:mc.anchor,old:"",new:mText},
      {role:"transpose4",before_byte_offset:anchorT,anchor:te.before,old:"",new:tText}
    ];
    const segments=[
      {before_start:0,before_end:anchorM,after_start:0},
      {before_start:anchorM,before_end:anchorT,after_start:anchorM+mText.length},
      {before_start:anchorT,before_end:base.length,after_start:anchorT+mText.length+tText.length}
    ].map(row=>{
      const original=base.slice(row.before_start,row.before_end);
      const actual=after.slice(row.after_start,row.after_start+original.length);
      need(actual===original,"entire unchanged original source segment "+row.before_start);
      return {...row,after_end:row.after_start+original.length,identity:id(original),whole_equal:true};
    });
    const names=["dim","ndimension","ndim","element_size","itemsize","nbytes","storage_offset",
                 "transpose","swapaxes","swapdims","t"];
    for(const name of names) {
      const token="    def "+name+"(";
      need(base.split(token).length===1 && after.split(token).length===2,
        "one new public Tensor interface and no prior override "+name);
    }
    const candidate={path:I.output_prefix+"candidate-tensors.py",...id(after)};
    const component={
      schema:"heptatorch.public-interfaces.combined-complete-component.v1",
      status:"ISOLATED_SOURCE_CANDIDATE_REQUIRES_ACTUAL_NATIVE_AND_FIXED_TORCH",
      intended_production_path:I.current_runtime.path,
      current_runtime:I.current_runtime,current_spec:I.current_spec,
      parent_components:{transpose:I.transpose_component,metadata:I.metadata_component},
      complete_before:base,complete_after:after,before:id(base),after:id(after),
      candidate,unique_pure_insertions:edits,complete_original_segments:segments,
      complete_inverse_identity:id(inverse),complete_inverse_equals_complete_before:true,
      added_public_interfaces:names.map(name=>"Tensor."+name),
      properties:["Tensor.ndim","Tensor.itemsize","Tensor.nbytes"],
      other_functions_and_globals_preserved_byte_for_byte:true,
      current_Spec_literal_preserved:newSpec[0],
      original_Runtime_load_native_admission_Owner_and_EventJournal_unchanged:true,
      no_HIA_or_native_ABI_changes:true,
      native_commands_retained:{metadata:[13,96],permutation:116},
      source_population_test_scope:{transpose:47,metadata:1097},
      actual_combined_CPython:false,actual_combined_Torch:false,actual_combined_native:false,
      public_production_qualification:false
    };
    const componentRaw=JSON.stringify(component,null,2)+"\n";
    const componentPin={path:I.output_prefix+"complete-combined-component.json",...id(componentRaw)};
    await capture("candidate",candidate,after);
    await capture("component",componentPin,componentRaw);
    return {schema:"heptatorch.public-interfaces.combined-generation.v1",
      checks,check_count:checks.length,complete_read_order:reads,
      candidate,component:componentPin,two_insertions:edits,
      whole_inverse_equals_current_runtime:true,current_spec_preserved:true,
      added_public_interfaces:component.added_public_interfaces,
      actual_CPython:false,actual_Torch:false,actual_native:false};
  }
  return {run};
}
