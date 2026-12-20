function original3908SubtractionCases() {
"use strict";
const cases = [];
function hex(values) { const b=new ArrayBuffer(values.length*4),d=new DataView(b); values.forEach((x,i)=>d.setFloat32(i*4,x,true)); return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join(""); }
function expected(shape,values,requires_grad) { let stride=1;const strides=Array(shape.length);for(let i=shape.length-1;i>=0;i--){strides[i]=stride;stride*=shape[i];} return {shape:[...shape],values:[...values],requires_grad,strides:shape.includes(0)?null:strides,values_binary32_hex:hex(values)}; }
const create=(id,shape,values,requires_grad)=>({op:"create",id,shape:[...shape],values:[...values],requires_grad,expected:expected(shape,values,requires_grad)});
const sub=(id,left,right,shape,values,requires_grad,method="method")=>({op:"sub",id,left,right,method,expected:expected(shape,values,requires_grad)});
const sum=(id,input,value)=>({op:"sum",id,input,expected:expected([],[value],true)});
const backward=(root,seed=null,retain_graph=false)=>({op:"backward",root,seed,retain_graph});
const grad=(id,target,shape,values)=>({op:"grad",id,target,expected:expected(shape,values,false)});
const absent=(id,target)=>({op:"grad",id,target,expected:null});
const capture=(target,shape,values,requires_grad=false)=>({op:"capture",target,expected:expected(shape,values,requires_grad)});
const same=(target,existing)=>({op:"same_grad",target,existing});
const clear=(target,method="assignment")=>({op:"clear",target,method});
const close=(...targets)=>({op:"close",targets});
cases.push({name:"sub_scalar_method_operator_orientation",actions:[
create("x",[],[2.5],true),create("y",[],[-1.5],true),
sub("method","x","y",[],[4],true),sub("operator","y","x",[],[-4],true,"operator"),
sub("loss","method","operator",[],[8],true,"operator"),backward("loss"),
grad("gx","x",[],[2]),grad("gy","y",[],[-2]),same("x","gx"),same("y","gy"),
clear("x"),clear("y","zero_grad"),absent("absent-x","x"),absent("absent-y","y"),
close("loss","operator","method","x","y"),capture("gx",[],[2]),capture("gy",[],[-2]),close("gx","gy")]});
cases.push({name:"sub_binary32_zero_pairs_and_signed_seed",actions:[
create("x",[8],[0,-0,0,-0,1,-1,-2,2],true),
create("y",[8],[0,0,-0,-0,-1,1,3,-3],true),
sub("difference","x","y",[8],[0,-0,0,0,2,-2,-5,5],true),
create("seed",[8],[0,-0,-2,3,4,-5,-0,0],false),
backward("difference","seed"),
grad("gx","x",[8],[0,-0,-2,3,4,-5,-0,0]),
grad("gy","y",[8],[-0,0,2,-3,-4,5,0,-0]),
same("x","gx"),same("y","gy"),clear("x"),clear("y"),
absent("absent-x","x"),absent("absent-y","y"),
capture("gx",[8],[0,-0,-2,3,4,-5,-0,0]),capture("gy",[8],[-0,0,2,-3,-4,5,0,-0]),
close("seed","difference","x","y"),capture("gx",[8],[0,-0,-2,3,4,-5,-0,0]),
capture("gy",[8],[-0,0,2,-3,-4,5,0,-0]),close("gx","gy")]});
cases.push({name:"sub_rank2_bidirectional_trailing_broadcast",actions:[
create("x",[2,1],[1,-2],true),create("y",[1,3],[0.5,-1,2],true),
sub("difference","x","y",[2,3],[0.5,2,-1,-2.5,-1,-4],true,"operator"),
sum("loss","difference",-6),backward("loss"),
grad("gx","x",[2,1],[3,3]),grad("gy","y",[1,3],[-2,-2,-2]),
same("x","gx"),same("y","gy"),close("loss","difference","x","y"),
capture("gx",[2,1],[3,3]),capture("gy",[1,3],[-2,-2,-2]),close("gx","gy")]});
cases.push({name:"sub_rank3_reverse_broadcast_explicit_mixed_seed",actions:[
create("x",[1,1,2],[1.5,-2],true),create("y",[2,2,1],[0.5,1,-1,2],true),
sub("difference","x","y",[2,2,2],[1,-2.5,0.5,-3,2.5,-1,-0.5,-4],true),
create("seed",[2,2,2],[1,-2,3,-4,5,-6,7,-8],false),backward("difference","seed"),
grad("gx","x",[1,1,2],[16,-20]),grad("gy","y",[2,2,1],[1,1,1,1]),
same("x","gx"),clear("y","zero_grad"),absent("absent-y","y"),
close("seed","difference","x","y"),capture("gx",[1,1,2],[16,-20]),
capture("gy",[2,2,1],[1,1,1,1]),close("gx","gy")]});
cases.push({name:"sub_rank4_untracked_signed_zero",actions:[
create("x",[1,1,2,2],[0,-0,3,-4],false),create("y",[1,1,2,2],[-0,0,1,2],false),
sub("method","x","y",[1,1,2,2],[0,-0,2,-6],false),
sub("operator","x","y",[1,1,2,2],[0,-0,2,-6],false,"operator"),
absent("absent-x","x"),absent("absent-y","y"),
absent("absent-method","method"),absent("absent-operator","operator"),
close("operator","method","x","y")]});
cases.push({name:"sub_empty_broadcast_backward",actions:[
create("x",[2,0],[],true),create("y",[1,0],[],true),
sub("difference","x","y",[2,0],[],true,"operator"),sum("loss","difference",0),backward("loss"),
grad("gx","x",[2,0],[]),grad("gy","y",[1,0],[]),same("x","gx"),same("y","gy"),
close("loss","difference","x","y"),capture("gx",[2,0],[]),capture("gy",[1,0],[]),close("gx","gy")]});
cases.push({name:"sub_shared_operand_cancellation_clear_and_generation",actions:[
create("x",[2],[1,-2],true),sub("difference","x","x",[2],[0,0],true),
sum("loss","difference",0),backward("loss",null,true),grad("g","x",[2],[0,0]),same("x","g"),
backward("loss"),grad("current","x",[2],[0,0]),same("x","current"),clear("x"),
absent("absent-x","x"),capture("current",[2],[0,0]),close("loss","difference"),
sub("fresh","x","x",[2],[0,0],true,"operator"),sum("fresh-loss","fresh",0),backward("fresh-loss"),
Object.assign(grad("fresh-gradient","x",[2],[0,0]),{distinct_gradient_from:"current"}),
same("x","fresh-gradient"),capture("current",[2],[0,0]),close("fresh-loss","fresh","x"),
capture("fresh-gradient",[2],[0,0]),close("fresh-gradient","current","g")]});
cases.push({name:"sub_shape_refusal_then_released_intermediate_backward",actions:[
create("x",[2],[1,-2],true),create("wrong",[3],[0.5,1,2],true),
{op:"sub_refusal",left:"x",right:"wrong",native_status:2,torch_exception:"RuntimeError",complete_Owner_rollback:true},
capture("x",[2],[1,-2],true),capture("wrong",[3],[0.5,1,2],true),
create("constant",[2],[3,-4],false),sub("difference","x","constant",[2],[-2,2],true),
{op:"neg",id:"negative",input:"difference",method:"operator",expected:expected([2],[2,-2],true)},
sum("loss","negative",0),{op:"forget",target:"difference"},{op:"collect"},backward("loss"),
grad("gx","x",[2],[-1,-1]),absent("absent-constant","constant"),same("x","gx"),
close("loss","negative","constant","wrong","x"),capture("gx",[2],[-1,-1]),close("gx")]});
const host_rejections = [
{name:"non_tensor_sub",type:"TypeError"},
{name:"non_tensor_sub_operator",type:"TypeError"},
{name:"closed_sub_left",type:"RuntimeError"},
{name:"closed_sub_right",type:"RuntimeError"},
{name:"cross_Owner_sub",type:"ValueError"},
{name:"closed_sub_operator",type:"RuntimeError"}];
return {schema:"heptatorch.public.tensor-main3908.subtraction-case-additions.v1",cases,host_rejections,
scope:{SOURCE_only:true,request:[2,2],graph_kind:2,finite_binary32_only:true,
all_new_expected_words_explicit:true,zero_signs_normalized:false,original_48_cases_unchanged:true,
original_baseline_8_unchanged:true,original_six_native_refusals_unchanged:true,
new_incompatible_shape_refusal_status:2,
new_warning_expectations:0,new_retain_grad_targets:false,new_matmul_operands:false,
actual_native_executed:false,actual_Torch_executed:false,lifecycle_qualified:false}};
}