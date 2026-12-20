function createMain3908SqrtFixtureAdditions(M){
"use strict";
function expected(shape,values,requires_grad){let stride=1;const strides=Array(shape.length);for(let i=shape.length-1;i>=0;i--){strides[i]=stride;stride*=shape[i];}return{shape,values,requires_grad,strides:shape.includes(0)?null:strides,values_binary32_hex:M.hexWords(values.map(M.bits))};}
const create=(id,shape,values,req)=>({op:"create",id,shape,values,requires_grad:req,expected:expected(shape,values,req)});
const sqrt=(id,input,shape,values,req)=>({op:"sqrt",id,input,expected:expected(shape,values,req)});
const grad=(id,target,shape,values,extra={})=>({op:"grad",id,target,expected:expected(shape,values,false),...extra});
const capture=(target,shape,values,req=false)=>({op:"capture",target,expected:expected(shape,values,req)});
const back=(root,seed=null,retain_graph=false)=>({op:"backward",root,seed,retain_graph});
const same=(target,existing)=>({op:"same_grad",target,existing}),close=(...targets)=>({op:"close",targets});
const none=(id,target)=>({op:"grad",id,target,expected:null});
const sum=(id,input,value)=>({op:"sum",id,input,expected:expected([],[value],true)});
const roots=values=>values.map(v=>M.value(M.sqrtWord(M.bits(v))));
const derivative=(values,seeds)=>values.map((v,i)=>M.value(M.divWord(M.bits(seeds[i]),M.mulWord(0x40000000,M.sqrtWord(M.bits(v))))));
const extremes=[2**-149,2**-148,2**-126,1+2**-23,2,3,2**126,(2-2**-23)*2**127];
const seeds=[-1,1,2**-63,-0,2,-2,2**63,-(2**63)],extremeRoots=roots(extremes),extremeGrad=derivative(extremes,seeds);
const cases=[
{name:"sqrt_scalar_exact_backward_and_held_gradient",actions:[
create("x",[],[16],true),sqrt("y","x",[],[4],true),back("y"),grad("g","x",[],[0.125]),same("x","g"),
{op:"clear",target:"x",method:"assignment"},none("after-clear","x"),capture("g",[],[0.125]),
close("y","x"),capture("g",[],[0.125]),close("g")]},
{name:"sqrt_signed_zero_forward_untracked_domain",actions:[
create("x",[4],[-0,0,0.25,4],false),sqrt("y","x",[4],[-0,0,0.5,2],false),
none("x-none","x"),none("y-none","y"),close("x"),capture("y",[4],[-0,0,0.5,2]),close("y")]},
{name:"sqrt_rank2_mixed_signed_seed_and_exact_division_order",actions:[
create("x",[2,2],[0.25,4,9,16],true),sqrt("y","x",[2,2],[0.5,2,3,4],true),
create("seed",[2,2],[-0,0,-3,2],false),back("y","seed"),
grad("g","x",[2,2],[-0,0,-0.5,0.25]),same("x","g"),
close("x","y","seed"),capture("g",[2,2],[-0,0,-0.5,0.25]),close("g")]},
{name:"sqrt_rank3_shared_branch_retained_graph_accumulation",actions:[
create("x",[1,2,2],[1,4,16,64],true),sqrt("y","x",[1,2,2],[1,2,4,8],true),
{op:"add",id:"shared",left:"y",right:"y",expected:expected([1,2,2],[2,4,8,16],true)},
sum("loss","shared",30),back("loss",null,true),grad("g","x",[1,2,2],[1,0.5,0.25,0.125]),
back("loss"),grad("current","x",[1,2,2],[2,1,0.5,0.25]),same("x","current"),
{op:"clear",target:"x",method:"zero_grad"},none("absent-x","x"),capture("current",[1,2,2],[2,1,0.5,0.25]),
close("loss","shared","y","x"),capture("current",[1,2,2],[2,1,0.5,0.25]),close("current","g")]},
{name:"sqrt_rank4_correct_rounding_subnormal_and_extremes",actions:[
create("x",[1,2,2,2],extremes,true),sqrt("y","x",[1,2,2,2],extremeRoots,true),
create("seed",[1,2,2,2],seeds,false),back("y","seed"),
grad("g","x",[1,2,2,2],extremeGrad),same("x","g"),
close("x","y","seed"),capture("g",[1,2,2,2],extremeGrad),close("g")]},
{name:"sqrt_empty_shape_backward_and_held_empty_gradient",actions:[
create("x",[2,0,3],[],true),sqrt("y","x",[2,0,3],[],true),sum("loss","y",0),back("loss"),
grad("g","x",[2,0,3],[]),same("x","g"),{op:"clear",target:"x",method:"zero_grad"},none("after-clear","x"),
close("loss","y","x"),capture("g",[2,0,3],[]),close("g")]},
{name:"sqrt_clear_rebind_keeps_prior_gradient_generation",actions:[
create("x",[2],[1,4],true),sqrt("y","x",[2],[1,2],true),sum("loss","y",3),
back("loss",null,true),grad("old","x",[2],[0.5,0.25]),same("x","old"),
{op:"clear",target:"x",method:"assignment"},none("after-clear","x"),capture("old",[2],[0.5,0.25]),
back("loss"),grad("new","x",[2],[0.5,0.25],{distinct_gradient_from:"old"}),same("x","new"),
capture("old",[2],[0.5,0.25]),close("loss","y","x"),
capture("new",[2],[0.5,0.25]),capture("old",[2],[0.5,0.25]),close("new","old")]},
{name:"sqrt_saved_output_survives_intermediate_public_wrapper_collection",actions:[
create("x",[2],[16,256],true),sqrt("y","x",[2],[4,16],true),sqrt("z","y",[2],[2,4],true),sum("loss","z",6),
{op:"forget",target:"y"},{op:"collect"},back("loss"),grad("g","x",[2],[0.03125,0.00390625]),same("x","g"),
close("loss","z","x"),capture("g",[2],[0.03125,0.00390625]),close("g")]}
];
return{schema:"heptatorch.public.tensor-main3908.sqrt-additions.v1",
scope:"Finite binary32 fixtures and independently checkable source expectations only; no native, Torch, or lifecycle execution.",
cases,
host_rejections:[{name:"closed_sqrt_method",type:"RuntimeError"},{name:"sqrt_extra_argument",type:"TypeError"},{name:"sqrt_out_keyword",type:"TypeError"}],
native_refusals_added:0,
new_explicit_none_observations_are_leaves_or_untracked:true,
new_intentional_tracked_nonleaf_warning_events:0,
forward_expected_order:"sqrtf(input): isqrt64 and original packf, signed zero preserved",
backward_expected_order:"divf(upstream,mulf(0x40000000,output)); original output rounding occurs before multiply and divide",
zero_input_backward_cases:0,nonfinite_cases:0,
production_arithmetic_implemented_in_Python:false,
actual_native_executed:false,actual_Torch_executed:false,actual_lifecycle_qualified:false};
}
