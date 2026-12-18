function buildCurrent3394LeafFillComponent(input){
 const identity=new Function(input.identityCode)().identity,need=(x,m)=>{if(!x)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),donor=input.definitions.stridedchain2414_incoming_valid;
 need(eq(identity(donor),input.donorIdentity),"complete original census body pin");
 const header='fn stridedchain2414_incoming_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)\n';
 const prelude=`fn ranknf32fill3394_candidate(fill_s:mutbuf,fill_node:u64) -> (u64) effects(read,write,trap) entry(fill_start)
block fill_start(fill_s:mutbuf,fill_node:u64)
  fill_original:u64 = call(fill_s,fill_node) {"function":"f64ranknfill3219_candidate"}
  fill_one:u64 = const() {"value":1}
  fill_was_admitted:bool = compare.eq(fill_original,fill_one)
  branch fill_was_admitted fill_yes() fill_live(fill_s,fill_node)
block fill_live(fill_live_s:mutbuf,fill_live_node:u64)
  fill_live_value:u64 = call(fill_live_s,fill_live_node) {"function":"f64ranknfill3219_readonly_rankn_previous_valid"}
  fill_live_one:u64 = const() {"value":1}
  fill_live_ok:bool = compare.eq(fill_live_value,fill_live_one)
  branch fill_live_ok fill_dtype(fill_live_s,fill_live_node) zero()
block fill_dtype(fill_dtype_s:mutbuf,fill_dtype_node:u64)
  fill_p:u64 = call(fill_dtype_s,fill_dtype_node) {"function":"dptr"}
  fill_rank:u64 = call(fill_dtype_s,fill_p) {"function":"getw"}
  fill_four:u64 = const() {"value":4}
  fill_high:bool = compare.gt(fill_rank,fill_four)
  fill_off576:u64 = const() {"value":576}
  fill_dtype_at:u64 = int.add.wrap(fill_p,fill_off576)
  fill_dtype_code:u64 = call(fill_dtype_s,fill_dtype_at) {"function":"getw"}
  fill_zero:u64 = const() {"value":0}
  fill_f32:bool = compare.eq(fill_dtype_code,fill_zero)
  fill_selected:bool = bool.and(fill_high,fill_f32)
  branch fill_selected fill_leaf(fill_dtype_s,fill_dtype_node) zero()
block fill_leaf(fill_leaf_s:mutbuf,fill_leaf_node:u64)
  fill_leaf_value:u64 = call(fill_leaf_s,fill_leaf_node) {"function":"ranknmmad3128_leaf"}
  fill_leaf_one:u64 = const() {"value":1}
  fill_leaf_ok:bool = compare.eq(fill_leaf_value,fill_leaf_one)
  branch fill_leaf_ok start(fill_leaf_s,fill_leaf_node) zero()
block fill_yes()
  fill_answer:u64 = const() {"value":1}
  ret(fill_answer)
`;
 const edits=[{before:header,after:prelude},{before:"  v9:bool = compare.eq(v7,v8)\n",after:"  v9:bool = compare.eq(v7,v4)\n"}];let helper=donor;const stages=[];
 for(const [index,edit] of edits.entries()){need(helper.split(edit.before).length===2,"sole complete census edit "+index);const prior=helper,at=helper.indexOf(edit.before);helper=helper.replace(edit.before,edit.after);need(helper.slice(0,at)+edit.before+helper.slice(at+edit.after.length)===prior,"whole helper coordinate inverse "+index);need(helper.split(edit.after).length===2&&helper.replace(edit.after,edit.before)===prior,"whole helper global inverse "+index);stages.push({index,offset:at,...edit,original:identity(prior),derived:identity(helper),whole_global_inverse:true,whole_coordinate_inverse:true});}
 let restored=helper;for(const stage of [...stages].reverse()){need(restored.slice(stage.offset,stage.offset+stage.after.length)===stage.after,"helper inverse coordinate binding");restored=restored.slice(0,stage.offset)+stage.before+restored.slice(stage.offset+stage.after.length);}need(restored===donor,"entire census donor restored");
 const wrappers={},wrapperStages=[];for(const name of ["ranknf64prefix_previous_u1524_rankn_fill_lookup","ranknf64prefix_previous_u1524_rankn_fill_admit"]){const original=input.definitions[name],before='{"function":"f64ranknfill3219_candidate"}',after='{"function":"ranknf32fill3394_candidate"}';need(original.split(before).length===2&&!original.includes(after),"one whole wrapper candidate call "+name);const body=original.replace(before,after);need(body.replace(after,before)===original,"whole wrapper inverse "+name);wrappers[name]=body;wrapperStages.push({name,complete_original:original,complete_derived:body,original:identity(original),derived:identity(body),before,after,offset:original.indexOf(before),whole_global_inverse:true,whole_coordinate_inverse:true});}
 return{helper,wrappers,donor,helper_derivation:stages,wrapper_derivations:wrapperStages,all_helper_donor_inverse:true};
}
