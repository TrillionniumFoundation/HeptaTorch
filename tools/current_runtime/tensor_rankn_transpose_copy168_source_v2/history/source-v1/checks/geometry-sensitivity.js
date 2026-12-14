return function checkGeometrySensitivity(input,modelSource,h){
 const need=(v,m)=>{if(!v)throw Error(m);},run=new Function(modelSource)();
 const edits=[
 {name:"unswapped-source-axis",body:"offset",before:"  relative_d:u64 = int.mul.wrap(tc_source_axis,eight_d)\n",after:"  relative_d:u64 = int.mul.wrap(axis_d,eight_d)\n"},
 {name:"duplicate-first-output-shape",body:"shape",before:'  wrote0:u64 = call(s,target0,size1) {"function":"putw"}\n',after:'  wrote0:u64 = call(s,target0,size0) {"function":"putw"}\n'},
 {name:"inverted-stride-bound",body:"offset",before:"  outside:bool = compare.gt(vstride,stride_limit)\n",after:"  outside:bool = compare.lt(vstride,stride_limit)\n"},
 {name:"wrong-signed-normalization-selection",body:"normalizer",before:"  normalized:u64 = select(negative,wrapped,dim)\n",after:"  normalized:u64 = select(negative,dim,wrapped)\n"}
 ];const results=[];
 for(const edit of edits){const original=input.bodies[edit.body];need(original.split(edit.before).length===2,"one sensitivity mutation");const changed=original.replace(edit.before,edit.after);need(changed.split(edit.after).length===2&&changed.replace(edit.after,edit.before)===original,"whole mutation inverse");
   const candidate={...input,bodies:{...input.bodies,[edit.body]:changed}};let refusal=null;try{run(candidate,h);}catch(e){refusal=String(e);}need(refusal!==null,"bad model mutation unexpectedly accepted");
   results.push({...edit,before_pin:h.pin(original),after_pin:h.pin(changed),whole_inverse_equal:true,actual_refusal:refusal});
 }
 return{schema:"heptatorch.transpose-copy168.geometry-model-sensitivity.v1",status:"PASS_FOUR_DISTINCT_GEOMETRY_DEFECTS_REJECTED",model_pin:h.pin(modelSource),original_function_bodies_unchanged:true,mutants:results,H_executed:false,compiler_executed:false,Tensor_executed:false,Oracle_executed:false};
};