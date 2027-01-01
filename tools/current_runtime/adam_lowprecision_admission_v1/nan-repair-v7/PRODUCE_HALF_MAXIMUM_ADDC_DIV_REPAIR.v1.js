function produceV7(input){
const out=Object.assign({},input.additions),relations=[];
function edit(name,edits){const before=out[name];if(typeof before!=="string")throw Error("complete old private function");let after=before;for(const [old,neu]of edits){if(after.split(old).length!==2)throw Error("unique original source edit");after=after.replace(old,neu);}let inverse=after;for(const[old,neu]of edits.slice().reverse()){if(inverse.split(neu).length!==2)throw Error("unique inverse");inverse=inverse.replace(neu,old);}if(inverse!==before)throw Error("full inverse");out[name]=after;relations.push({name,before,after,edits:edits.map(([before,after])=>({before,after}))});}
edit("adam_lowp_inline_update_v1",[['call(sum32_original_v6,parameter32,quotient32,parameter32,sum32_arity_v6,dtype)','call(sum32_original_v6,quotient32,parameter32,parameter32,sum32_arity_v6,dtype)']]);
edit("adam_lowp_inline_element_v1",[
['  max_wide:u64 = call(old_wide,square_wide) {"function":"owned_amsgrad_maximum"}','  max_wide_original_v7:u64 = call(old_wide,square_wide) {"function":"owned_amsgrad_maximum"}'],
['  max_value:u64 = call(max_wide,max_dtype,max_lane,max_inner) {"function":"adam_lowp_inline_round_v1"}','  max_wide:u64 = call(max_wide_original_v7,old_wide,square_wide,max_dtype,max_lane,max_inner) {"function":"adam_lowp_half_maximum_result_v7"}\n  max_value:u64 = call(max_wide,max_dtype,max_lane,max_inner) {"function":"adam_lowp_inline_round_v1"}']
]);
if("adam_lowp_half_maximum_result_v7"in out)throw Error("fresh helper");
out.adam_lowp_half_maximum_result_v7=input.new_helper;
if(Object.keys(input.additions).length!==40||Object.keys(out).length!==41)throw Error("full unchanged private population");
for(const n of Object.keys(input.additions))if(!relations.some(x=>x.name===n)&&out[n]!==input.additions[n])throw Error("untouched private body");
return{additions:out,relations,new_function:input.new_helper,old_count:40,new_count:41};
}
