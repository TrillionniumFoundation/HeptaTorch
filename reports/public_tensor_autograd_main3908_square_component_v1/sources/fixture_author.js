function createSquareFixtureAdditions() {
"use strict";
function hex(values){const a=new Uint8Array(values.length*4),d=new DataView(a.buffer);values.forEach((v,i)=>{if(!Number.isFinite(v)||!Object.is(Math.fround(v),v))throw Error("exact finite binary32 fixture literal");d.setFloat32(i*4,v,true);});return Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");}
function expected(shape,values,requires_grad){let stride=1;const strides=Array(shape.length);for(let i=shape.length-1;i>=0;i--){strides[i]=stride;stride*=shape[i];}return{shape,values,requires_grad,strides:shape.includes(0)?null:strides,values_binary32_hex:hex(values)};}
function create(id,shape,values,req){return{op:"create",id,shape,values,requires_grad:req,expected:expected(shape,values,req)};}
function sq(id,input,shape,values,req){return{op:"square",id,input,expected:expected(shape,values,req)};}
function grad(id,target,shape,values,extra={}){return{op:"grad",id,target,expected:expected(shape,values,false),...extra};}
function capture(target,shape,values,req=false){return{op:"capture",target,expected:expected(shape,values,req)};}
const back=(root,seed=null,retain_graph=false)=>({op:"backward",root,seed,retain_graph});
const same=(target,existing)=>({op:"same_grad",target,existing}), close=(...targets)=>({op:"close",targets});
const none=(id,target)=>({op:"grad",id,target,expected:null});
const sum=(id,input,value)=>({op:"sum",id,input,expected:expected([],[value],true)});
const cases=[
{name:"square_scalar_native_backward_and_held_gradient",actions:[
create("x",[],[-2],true),sq("y","x",[],[4],true),back("y"),grad("g","x",[],[-4]),same("x","g"),
{op:"clear",target:"x",method:"assignment"},none("after-clear","x"),capture("g",[],[-4]),
close("y","x"),capture("g",[],[-4]),close("g")]},
{name:"square_signed_zero_input_and_upstream_words",actions:[
create("x",[4],[-0,0,-2,2],true),sq("y","x",[4],[0,0,4,4],true),
create("seed",[4],[-1,-1,-0,-0],false),back("y","seed"),
grad("g","x",[4],[0,-0,0,-0]),same("x","g"),
close("y","seed","x"),capture("g",[4],[0,-0,0,-0]),close("g")]},
{name:"square_rank2_mixed_upstream_exact_product_order",actions:[
create("x",[2,2],[-1.5,0.5,2,-4],true),sq("y","x",[2,2],[2.25,0.25,4,16],true),
create("seed",[2,2],[2,-2,0.25,-0.5],false),back("y","seed"),
grad("g","x",[2,2],[-6,-2,1,4]),same("x","g"),
close("x","y","seed"),capture("g",[2,2],[-6,-2,1,4]),close("g")]},
{name:"square_rank3_untracked_double_square_no_new_grad_scope",actions:[
create("x",[1,2,2],[-0.5,-0,2,-4],false),sq("y","x",[1,2,2],[0.25,0,4,16],false),
sq("z","y",[1,2,2],[0.0625,0,16,256],false),none("x-none","x"),none("y-none","y"),
close("x","y"),capture("z",[1,2,2],[0.0625,0,16,256]),close("z")]},
{name:"square_rank4_finite_rounding_subnormal_and_extremes",actions:[
create("x",[1,1,2,4],[2**-63,-(2**-63),2**-74,-(2**-74),1+2**-23,-(1+2**-23),2**63,-(2**63)],true),
sq("y","x",[1,1,2,4],[2**-126,2**-126,2**-148,2**-148,1+2**-22,1+2**-22,2**126,2**126],true),
create("seed",[1,1,2,4],[0.5,-0.5,0.5,-0.5,0.5,-0.5,2**-64,-(2**-64)],false),back("y","seed"),
grad("g","x",[1,1,2,4],[2**-63,2**-63,2**-74,2**-74,1+2**-23,1+2**-23,1,1]),same("x","g"),
close("x","y","seed"),capture("g",[1,1,2,4],[2**-63,2**-63,2**-74,2**-74,1+2**-23,1+2**-23,1,1]),close("g")]},
{name:"square_empty_shape_backward_and_held_empty_gradient",actions:[
create("x",[2,0,3],[],true),sq("y","x",[2,0,3],[],true),sum("loss","y",0),back("loss"),
grad("g","x",[2,0,3],[]),same("x","g"),{op:"clear",target:"x",method:"zero_grad"},none("after-clear","x"),
close("loss","y","x"),capture("g",[2,0,3],[]),close("g")]},
{name:"square_clear_rebind_keeps_prior_gradient_generation",actions:[
create("x",[2],[-1,2],true),sq("y","x",[2],[1,4],true),sum("loss","y",5),
back("loss",null,true),grad("old","x",[2],[-2,4]),same("x","old"),
{op:"clear",target:"x",method:"assignment"},none("after-clear","x"),capture("old",[2],[-2,4]),
back("loss"),grad("new","x",[2],[-2,4],{distinct_gradient_from:"old"}),same("x","new"),capture("old",[2],[-2,4]),
close("loss","y","x"),capture("new",[2],[-2,4]),capture("old",[2],[-2,4]),close("new","old")]},
{name:"square_saved_intermediate_survives_public_wrapper_collection",actions:[
create("x",[2],[-3,0.5],true),sq("y","x",[2],[9,0.25],true),sq("z","y",[2],[81,0.0625],true),sum("loss","z",81.0625),
{op:"forget",target:"y"},{op:"collect"},back("loss"),grad("g","x",[2],[-108,0.5]),same("x","g"),
close("loss","z","x"),capture("g",[2],[-108,0.5]),close("g")]}
];
return{
schema:"heptatorch.public.tensor-main3908.square-additions.v1",
scope:"Finite fixture literals and source expectations only; native, Torch, and lifetime execution remain pending.",
cases,
host_rejections:[
{name:"closed_square_method",type:"RuntimeError"},
{name:"square_extra_argument",type:"TypeError"},
{name:"square_out_keyword",type:"TypeError"}
],
native_refusals_added:0,
new_explicit_none_observations_are_leaves_or_untracked:true,
new_intentional_tracked_nonleaf_warning_events:0,
forward_expected_order:"mulf(input,input)",
backward_expected_order:"mulf(upstream,mulf(0x40000000,input))",
production_arithmetic_implemented_in_Python:false,
actual_native_executed:false,actual_Torch_executed:false,actual_lifecycle_qualified:false
};
}