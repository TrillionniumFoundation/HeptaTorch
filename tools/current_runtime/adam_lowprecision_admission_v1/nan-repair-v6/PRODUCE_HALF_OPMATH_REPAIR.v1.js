function(input){
 const adds={...input.v5_additions},relations=[];
 function replaceBody(name,after,reason){const before=adds[name];if(typeof before!=="string"||before===after)throw Error("body "+name);relations.push({name,before,after,reason});adds[name]=after;}
 const repair="adam_lowp_half_result_v6";
 adds[repair]=`fn adam_lowp_half_result_v6(result:u64,left:u64,right:u64,addend:u64,arity:u64,dtype:u64) -> (u64) effects(read,write,trap) entry(start)
block start(result:u64,left:u64,right:u64,addend:u64,arity:u64,dtype:u64)
  half:u64 = const() {"value":5}
  selected:bool = compare.eq(dtype,half)
  branch selected first(result,left,right,addend,arity) done(result)
block first(first_result:u64,first_left:u64,first_right:u64,first_addend:u64,first_arity:u64)
  first_mask:u64 = const() {"value":2147483647}
  first_mag:u64 = bit.and(first_left,first_mask)
  first_inf:u64 = const() {"value":2139095040}
  first_nan:bool = compare.gt(first_mag,first_inf)
  branch first_nan nan(first_left) second(first_result,first_right,first_addend,first_arity)
block second(second_result:u64,second_right:u64,second_addend:u64,second_arity:u64)
  two:u64 = const() {"value":2}
  has_second:bool = compare.ge(second_arity,two)
  branch has_second second_value(second_result,second_right,second_addend,second_arity) checked(second_result)
block second_value(second_value_result:u64,second_value_right:u64,second_value_addend:u64,second_value_arity:u64)
  second_mask:u64 = const() {"value":2147483647}
  second_mag:u64 = bit.and(second_value_right,second_mask)
  second_inf:u64 = const() {"value":2139095040}
  second_nan:bool = compare.gt(second_mag,second_inf)
  branch second_nan nan(second_value_right) third(second_value_result,second_value_addend,second_value_arity)
block third(third_result:u64,third_addend:u64,third_arity:u64)
  three:u64 = const() {"value":3}
  has_third:bool = compare.eq(third_arity,three)
  branch has_third third_value(third_result,third_addend) checked(third_result)
block third_value(third_value_result:u64,third_value_addend:u64)
  third_mask:u64 = const() {"value":2147483647}
  third_mag:u64 = bit.and(third_value_addend,third_mask)
  third_inf:u64 = const() {"value":2139095040}
  third_nan:bool = compare.gt(third_mag,third_inf)
  branch third_nan nan(third_value_addend) checked(third_value_result)
block nan(nan_source:u64)
  quiet:u64 = const() {"value":4194304}
  quieted:u64 = bit.or(nan_source,quiet)
  word_mask:u64 = const() {"value":4294967295}
  nan_result:u64 = bit.and(quieted,word_mask)
  ret(nan_result)
block checked(checked_result:u64)
  checked_mask:u64 = const() {"value":2147483647}
  checked_mag:u64 = bit.and(checked_result,checked_mask)
  checked_inf:u64 = const() {"value":2139095040}
  invalid:bool = compare.gt(checked_mag,checked_inf)
  indefinite:u64 = const() {"value":4290772992}
  final:u64 = select(invalid,indefinite,checked_result)
  ret(final)
block done(done_result:u64)
  ret(done_result)
end
`;
 function repairCalls(body,dtype,operators){
  const changes=[];const after=body.replace(/^  (\w+):u64 = call\(([^\n]*)\) \{"function":"(\w+)"\}$/gm,(line,result,args,callee)=>{
   if(!operators.includes(callee))return line;
   const xs=args.split(",");if(xs.length<1||xs.length>3)throw Error("arity "+callee);
   const raw=result+"_original_v6",count=result+"_arity_v6",d=result+"_dtype_v6";
   const ds=dtype===null?d:dtype;
   const text="  "+raw+":u64 = call("+args+') {"function":"'+callee+'"}\n'+
    (dtype===null?"  "+d+':u64 = const() {"value":5}\n':"")+
    "  "+count+':u64 = const() {"value":'+xs.length+'}\n'+
    "  "+result+":u64 = call("+[raw,xs[0],xs[1]||xs[0],xs[2]||xs[0],count,ds].join(",")+') {"function":"'+repair+'"}';
   changes.push({before:line,after:text,result,callee,arity:xs.length,ordered_operands:xs});
   return text;
  });if(!changes.length)throw Error("no operations");return{after,changes};
 }
 for(const name of ["adam_lowp_inline_square_v1","adam_lowp_inline_denominator_v1","adam_lowp_inline_update_v1","adam_lowp_inline_decay_v1"]){
  const r=repairCalls(adds[name],"dtype",["mulf","divf","addf","fmaf","sqrtf"]);replaceBody(name,r.after,"retain each original opmath call; Half-only ordered NaN/invalid result repair");relations[relations.length-1].edits=r.changes;
 }
 const coreOriginal=input.original_lerpf;
 let core=coreOriginal.replace("fn lerpf(","fn adam_lowp_half_lerp_core_v6(");
 const coreChanges=repairCalls(core,null,["subf","fmaf"]);adds.adam_lowp_half_lerp_core_v6=coreChanges.after;relations.push({name:"adam_lowp_half_lerp_core_v6",before:coreOriginal,after:coreChanges.after,reason:"private clone of original lerpf with only definition name and ordered opmath repairs",edits:coreChanges.changes});
 let word=adds.adam_lowp_inline_lerp_word_v1.replace("fn adam_lowp_inline_lerp_word_v1(","fn adam_lowp_half_lerp_word_v6(").replace('{"function":"lerpf"}','{"function":"adam_lowp_half_lerp_core_v6"}');
 const wordChanges=repairCalls(word,null,["subf","fmaf"]);adds.adam_lowp_half_lerp_word_v6=wordChanges.after;relations.push({name:"adam_lowp_half_lerp_word_v6",before:adds.adam_lowp_inline_lerp_word_v1,after:wordChanges.after,reason:"private Half-only clone, original scalar weight-one tail correction retained",edits:wordChanges.changes});
 adds.adam_lowp_lerp_dispatch_v6=`fn adam_lowp_lerp_dispatch_v6(start_value:u64,end_value:u64,weight:u64,lane:u64,inner:u64,dtype:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_value:u64,end_value:u64,weight:u64,lane:u64,inner:u64,dtype:u64)
  half:u64 = const() {"value":5}
  selected:bool = compare.eq(dtype,half)
  branch selected half_path(start_value,end_value,weight,lane,inner) original_path(start_value,end_value,weight,lane,inner)
block half_path(half_start:u64,half_end:u64,half_weight:u64,half_lane:u64,half_inner:u64)
  half_result:u64 = call(half_start,half_end,half_weight,half_lane,half_inner) {"function":"adam_lowp_half_lerp_word_v6"}
  ret(half_result)
block original_path(original_start:u64,original_end:u64,original_weight:u64,original_lane:u64,original_inner:u64)
  original_result:u64 = call(original_start,original_end,original_weight,original_lane,original_inner) {"function":"adam_lowp_inline_lerp_word_v1"}
  ret(original_result)
end
`;
 const line='  result32:u64 = call(average32,gradient32,weight,lane,inner) {"function":"adam_lowp_inline_lerp_word_v1"}';
 const replacement='  result32:u64 = call(average32,gradient32,weight,lane,inner,dtype) {"function":"adam_lowp_lerp_dispatch_v6"}';
 if(adds.adam_lowp_inline_lerp_v1.split(line).length!==2)throw Error("lerp exact");replaceBody("adam_lowp_inline_lerp_v1",adds.adam_lowp_inline_lerp_v1.replace(line,replacement),"Half-only private lerp dispatch; BF16 original complete word body retained");
 if(Object.keys(adds).length!==40)throw Error("complete helper population");return{additions:adds,relations,original36:[...Object.keys(input.v5_additions)],new4:Object.keys(adds).filter(x=>!Object.hasOwn(input.v5_additions,x))};
}
