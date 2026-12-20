function original3908DivisionCases() {
"use strict";
const cases=[];
function hex(values){const b=new ArrayBuffer(values.length*4),d=new DataView(b);values.forEach((x,i)=>d.setFloat32(i*4,x,true));return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");}
function f32(word){const b=new ArrayBuffer(4),d=new DataView(b);d.setUint32(0,word,true);return d.getFloat32(0,true);}
function expected(shape,values,requires_grad){let stride=1;const strides=Array(shape.length);for(let i=shape.length-1;i>=0;i--){strides[i]=stride;stride*=shape[i];}return{shape:[...shape],values:[...values],requires_grad,strides:shape.includes(0)?null:strides,values_binary32_hex:hex(values)};}
const create=(id,shape,values,requires_grad)=>({op:"create",id,shape:[...shape],values:[...values],requires_grad,expected:expected(shape,values,requires_grad)});
const div=(id,left,right,shape,values,requires_grad,method="method")=>({op:"div",id,left,right,method,expected:expected(shape,values,requires_grad)});
const sum=(id,input,value)=>({op:"sum",id,input,expected:expected([],[value],true)});
const backward=(root,seed=null,retain_graph=false)=>({op:"backward",root,seed,retain_graph});
const grad=(id,target,shape,values)=>({op:"grad",id,target,expected:expected(shape,values,false)});
const absent=(id,target)=>({op:"grad",id,target,expected:null});
const capture=(target,shape,values,requires_grad=false)=>({op:"capture",target,expected:expected(shape,values,requires_grad)});
const same=(target,existing)=>({op:"same_grad",target,existing});
const clear=(target,method="assignment")=>({op:"clear",target,method});
const close=(...targets)=>({op:"close",targets});
cases.push({name:"div_scalar_method_operator_operand_orientation",actions:[
create("x",[],[8],true),create("y",[],[2],true),
div("method","x","y",[],[4],true),div("operator","y","x",[],[0.25],true,"operator"),
backward("method"),grad("gx","x",[],[0.5]),grad("gy","y",[],[-2]),
same("x","gx"),same("y","gy"),clear("x"),clear("y","zero_grad"),
absent("absent-x","x"),absent("absent-y","y"),close("operator","method","x","y"),
capture("gx",[],[0.5]),capture("gy",[],[-2]),close("gx","gy")]});
cases.push({name:"div_signed_zero_pairs_and_signed_upstream",actions:[
create("x",[4],[0,-0,0,-0],true),create("y",[4],[2,2,-2,-2],true),
div("quotient","x","y",[4],[0,-0,-0,0],true),
create("seed",[4],[1,-1,0,-0],false),backward("quotient","seed"),
grad("gx","x",[4],[0.5,-0.5,-0,0]),grad("gy","y",[4],[-0,-0,-0,-0]),
same("x","gx"),same("y","gy"),clear("x"),clear("y"),
absent("absent-x","x"),absent("absent-y","y"),
capture("gx",[4],[0.5,-0.5,-0,0]),capture("gy",[4],[-0,-0,-0,-0]),
close("seed","quotient","x","y"),capture("gx",[4],[0.5,-0.5,-0,0]),
capture("gy",[4],[-0,-0,-0,-0]),close("gx","gy")]});
cases.push({name:"div_rank2_bidirectional_trailing_broadcast",actions:[
create("x",[2,1],[4,8],true),create("y",[1,3],[2,-4,8],true),
div("quotient","x","y",[2,3],[2,-1,0.5,4,-2,1],true,"operator"),
sum("loss","quotient",4.5),backward("loss"),
grad("gx","x",[2,1],[0.375,0.375]),grad("gy","y",[1,3],[-3,-0.75,-0.1875]),
same("x","gx"),same("y","gy"),close("loss","quotient","x","y"),
capture("gx",[2,1],[0.375,0.375]),capture("gy",[1,3],[-3,-0.75,-0.1875]),close("gx","gy")]});
cases.push({name:"div_rank3_reverse_broadcast_mixed_seed",actions:[
create("x",[1,2,1],[2,-4],true),create("y",[2,1,2],[2,-2,4,-4],true),
div("quotient","x","y",[2,2,2],[1,-1,-2,2,0.5,-0.5,-1,1],true),
create("seed",[2,2,2],[1,2,-1,-2,0.5,-0.5,2,-2],false),backward("quotient","seed"),
grad("gx","x",[1,2,1],[-0.25,1.5]),grad("gy","y",[2,1,2],[-1.5,-3,0.4375,-0.4375]),
same("x","gx"),clear("y","zero_grad"),absent("absent-y","y"),
close("seed","quotient","x","y"),capture("gx",[1,2,1],[-0.25,1.5]),
capture("gy",[2,1,2],[-1.5,-3,0.4375,-0.4375]),close("gx","gy")]});
cases.push({name:"div_rank4_finite_subnormal_rounding_and_extremes",actions:[
create("x",[1,2,2,2],[f32(0x00800000),f32(0x80800000),f32(1),f32(0x80000001),f32(2),f32(0x80000002),f32(0x7f7fffff),f32(0xff7fffff)],false),
create("y",[1,1,1,1],[2],false),
div("method","x","y",[1,2,2,2],[f32(0x00400000),f32(0x80400000),0,-0,f32(1),f32(0x80000001),f32(0x7effffff),f32(0xfeffffff)],false),
div("operator","x","y",[1,2,2,2],[f32(0x00400000),f32(0x80400000),0,-0,f32(1),f32(0x80000001),f32(0x7effffff),f32(0xfeffffff)],false,"operator"),
absent("absent-x","x"),absent("absent-y","y"),absent("absent-method","method"),absent("absent-operator","operator"),
close("operator","method","x","y")]});
cases.push({name:"div_empty_trailing_broadcast_backward",actions:[
create("x",[2,0],[],true),create("y",[1,0],[],true),
div("quotient","x","y",[2,0],[],true,"operator"),sum("loss","quotient",0),backward("loss"),
grad("gx","x",[2,0],[]),grad("gy","y",[1,0],[]),same("x","gx"),same("y","gy"),
close("loss","quotient","x","y"),capture("gx",[2,0],[]),capture("gy",[1,0],[]),close("gx","gy")]});
cases.push({name:"div_shared_operand_cancellation_clear_and_generation",actions:[
create("x",[2],[2,-4],true),div("quotient","x","x",[2],[1,1],true),
sum("loss","quotient",2),backward("loss",null,true),grad("g","x",[2],[0,0]),same("x","g"),
backward("loss"),grad("current","x",[2],[0,0]),same("x","current"),clear("x"),
absent("absent-x","x"),capture("current",[2],[0,0]),close("loss","quotient"),
div("fresh","x","x",[2],[1,1],true,"operator"),sum("fresh-loss","fresh",2),backward("fresh-loss"),
Object.assign(grad("fresh-gradient","x",[2],[0,0]),{distinct_gradient_from:"current"}),
same("x","fresh-gradient"),capture("current",[2],[0,0]),close("fresh-loss","fresh","x"),
capture("fresh-gradient",[2],[0,0]),close("fresh-gradient","current","g")]});
cases.push({name:"div_shape_refusal_then_released_saved_divisor",actions:[
create("x",[2],[4,-8],true),create("wrong",[3],[0.5,1,2],true),
{op:"div_refusal",left:"x",right:"wrong",native_status:2,torch_exception:"RuntimeError",complete_Owner_rollback:true},
capture("x",[2],[4,-8],true),capture("wrong",[3],[0.5,1,2],true),
create("divisor",[2],[2,-4],false),div("quotient","x","divisor",[2],[2,2],true),
sum("loss","quotient",4),absent("absent-divisor","divisor"),close("divisor"),
{op:"forget",target:"quotient"},{op:"collect"},backward("loss"),
grad("gx","x",[2],[0.5,-0.25]),same("x","gx"),close("loss","wrong","x"),
capture("gx",[2],[0.5,-0.25]),close("gx")]});
const host_rejections=[
{name:"non_tensor_div",type:"TypeError"},{name:"non_tensor_div_operator",type:"TypeError"},
{name:"closed_div_left",type:"RuntimeError"},{name:"closed_div_right",type:"RuntimeError"},
{name:"cross_Owner_div",type:"ValueError"},{name:"closed_div_operator",type:"RuntimeError"}];
return{schema:"heptatorch.public.tensor-main3908.division-case-additions.v1",cases,host_rejections,
scope:{SOURCE_only:true,request:[2,4],graph_kind:4,finite_binary32_case_values_only:true,
all_new_expected_words_explicit:true,zero_signs_normalized:false,original_56_cases_unchanged:true,
original_baseline_8_unchanged:true,original_seven_native_refusals_unchanged:true,
new_incompatible_shape_refusal_status:2,new_warning_expectations:0,new_retain_grad_targets:false,new_matmul_operands:false,
nonfinite_native_source_separately_bound:true,nonfinite_Torch_word_equivalence_claimed:false,
actual_native_executed:false,actual_Torch_executed:false,lifecycle_qualified:false}};
}