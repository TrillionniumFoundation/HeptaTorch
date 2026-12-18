function makeExplicitRetain3424Fixtures(baseCases,referenceCode,identity){
 const need=(v,m)=>{if(!v)throw Error("retain fixture: "+m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x)),reference=eval("("+referenceCode+")"),out=[];
 need(baseCases.length===2,"shared high-rank and all-rank2 only");
 function encode(values){const b=new Uint8Array(values.length*4),v=new DataView(b.buffer);values.forEach((x,i)=>v.setFloat32(4*i,x,true));return Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");}
 for(let index=0;index<baseCases.length;index++){
 const original=baseCases[index],c=clone(original);need(c.dtype===0&&c.initial_slots===64&&c.initial_pool===131072&&!c.forward_refusal&&!c.pre_backward_mutation&&!c.backward_expected_error,"exact successful F32 baseline");
 const edits=[];function change(key,value){edits.push({key,before_present:Object.hasOwn(c,key),before:Object.hasOwn(c,key)?clone(c[key]):null,after:clone(value)});c[key]=value;}
 change("name",original.name+"-explicit-nonleaf-retain-three-cycles");
 change("clear_first_binding_while_public_gradient_held",false);change("freeing_second_cycle",false);
 change("explicit_nonleaf_retain",true);change("retain_nonleaf_names",c.operations.map(x=>x.name));
 change("retained_second_cycle",true);change("freeing_third_cycle",true);
 change("clear_leaf_bindings_after_first",true);change("clear_all_bindings_after_second",true);
 change("duplicate_public_gradient_target","m");change("expected_backward_retention",[1,1,0]);
 need(same(c.inputs,original.inputs)&&same(c.operations,original.operations)&&same(c.seed,original.seed)&&same(c.wrong_seed,original.wrong_seed),"all literal numeric and wrong-seed inputs unchanged");
 const reverse=clone(c);for(const e of [...edits].reverse()){if(e.before_present)reverse[e.key]=clone(e.before);else delete reverse[e.key];}
 need(same(reverse,original),"whole fixture inverse");
 const ref=reference(c),base=reference(original);need(same(ref,base),"whole finite forward/backward reference unchanged");
 const first={};for(const[n,x]of Object.entries(ref.leaf_gradients))if(x)first[n]=clone(x);
 for(const[n,x]of Object.entries(ref.mathematical_intermediate_gradients_not_runtime_retain_grad_qualification))first[n]=clone(x);
 const second=clone(first);for(const n of c.retain_nonleaf_names){const x=first[n],values=x.values.map(y=>Math.fround(Math.fround(y)+Math.fround(y)));second[n]={shape:[...x.shape],values,logical_hex:encode(values)};}
 out.push({index,case:c,reference:ref,expected_gradient_cycles:[clone(first),second,clone(first)],fixture_identity:identity(JSON.stringify(c)),reference_identity:identity(JSON.stringify(ref)),complete_parent_case:clone(original),complete_field_derivation:edits,complete_parent_identity:identity(JSON.stringify(original)),all_original_tensor_inputs_operations_seed_unchanged:true,whole_fixture_inverse:true,arithmetic_scope:"Unchanged finite reference for g; only nonleaf cycle2 uses exact IEEE754 F32 g+g. Leaves were cleared after cycle1."});
 }
 return {schema:"heptatorch3424.explicit-retain-fixtures.v1",cases:out,original_runner_changed:false,original_six_cases_changed:false,HIA_executed:false,native_executed:false,Torch_executed:false};
}