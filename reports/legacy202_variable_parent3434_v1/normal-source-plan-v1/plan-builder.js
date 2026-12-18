function buildLegacy202VariableParentPlan(fixture,identity){
"use strict";
const need=(v,m)=>{if(!v)throw Error("variable-parent plan: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
function bytes32(values){const b=new Uint8Array(values.length*4),d=new DataView(b.buffer);values.forEach((v,i)=>d.setFloat32(4*i,v,true));return b;}
function exact(values){return {values,logical_hex:hex(bytes32(values))};}
need(fixture.schema==="heptatorch.legacy202-variable-parent3434.normal-public-fixture.v1","schema");
need(eq(fixture.source,{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}),"whole3434 immutable identity");
need(eq(fixture.initialization,{slots:64,pool_bytes:131072,original_growth_policy:true}),"original initialization/growth");
need(eq(fixture.inputs,{a:{shape:[2],values:[1,2],requires_grad:1},b:{shape:[2],values:[3,4],requires_grad:1}}),"literal owning F32 leaves");
need(eq(fixture.operations,[{name:"cat",public_opcode:34,internal_operation:37,axis:0,parents:["a","b","a"]},{name:"stack",public_opcode:35,internal_operation:38,axis:0,parents:["a","b","a"]}]),"two original public variable-list operations");
need(eq(fixture.seeds,{cat:{shape:[6],values:[1,2,3,4,5,6],requires_grad:0},stack:{shape:[3,2],values:[2,-1,3,0,-2,5],requires_grad:0}}),"independent nonuniform seeds");
const events=[],captureBoundaries=[],roles=new Set(),reference={forward:{},gradients:{},inputs:{},seeds:{}};
function event(label,words,options={}){
 need(words.length===8,"eight public words");const out={index:events.length,label,words:words.map(String),payload:{kind:"none"},expected_status:"0",expected_value:"0",...options};
 need(!events.some(x=>x.label===label),"unique label");events.push(out);return out;
}
function newRole(role){need(!roles.has(role),"unique role");roles.add(role);}
function token(role){need(roles.has(role),"prior returned role");return "$"+"{"+role+"}";}
function factory(role,spec){
 newRole(role);need(spec.shape.length<=4&&spec.shape.reduce((n,x)=>n*x,1)===spec.values.length,"factory geometry/data");
 const ds=spec.shape.concat(Array(4-spec.shape.length).fill(0));
 event("create:"+role,[1,spec.shape.length,spec.requires_grad,...ds,96],{bind_result:role,expected_value:"nonzero-public-Tensor",payload:{kind:"literal-f32",hex:hex(bytes32(spec.values))},expected_tensor:{dtype:0,shape:spec.shape,requires_grad:spec.requires_grad,...exact(spec.values)},original_public_constructor:1,all_actual_public_handles_bound_from_responses:true});
}
function query(role,route,label,expected){
 const t=token(role);
 event(label+":query",[route,1,2,t,0,0,0,0],{expected_value:t,expected_payload:"complete rankn_write_query fields",whole_owner_unchanged:true,expected_tensor:expected});
 event(label+":read",[route,1,3,t,0,0,0,0],{expected_value:t,expected_payload_hex:expected.logical_hex,whole_owner_unchanged:true,expected_tensor:expected});
}
function audit(label){event(label,[53,0,0,0,0,0,0,0],{expected_value:"1",whole_owner_unchanged:true});}
function boundary(label,requirements){captureBoundaries.push({after_event:events.length-1,label,requirements});}
function drop(role,route){event("release:"+role,[route,1,route===202?4:5,token(role),0,0,0,0],{expected_value:"1",public_reference_delta:-1,released_role:role});}
function getGradient(parent,phase){
 const role=phase+"_grad_"+parent;newRole(role);event("get-gradient:"+role,[91,token(parent),0,0,0,0,0,0],{bind_result:role,expected_value:"nonzero-public-Tensor",private_binding_owner:parent,new_public_references:1});return role;
}
function clear(phase){for(const p of ["a","b"])event("clear:"+phase+":"+p,[92,token(p),0,0,0,0,0,0],{expected_value:"1",gradient_binding_after:"absent",private_gradient_reference_delta:-1});}
for(const [name,spec]of Object.entries(fixture.inputs))reference.inputs[name]={dtype:0,shape:spec.shape,requires_grad:1,...exact(spec.values)};
for(const [name,spec]of Object.entries(fixture.seeds))reference.seeds[name]={dtype:0,shape:spec.shape,requires_grad:0,...exact(spec.values)};
for(const op of fixture.operations){
 const values=op.parents.flatMap(p=>fixture.inputs[p].values),shape=op.name==="cat"?[values.length]:[op.parents.length,2];reference.forward[op.name]={dtype:0,shape,requires_grad:1,...exact(values)};
 const grads={a:[0,0],b:[0,0]};op.parents.forEach((p,i)=>fixture.seeds[op.name].values.slice(i*2,i*2+2).forEach((v,j)=>{grads[p][j]+=v;}));
 reference.gradients[op.name]=Object.fromEntries(["a","b"].map(p=>[p,{dtype:0,shape:[2],requires_grad:0,...exact(grads[p])}]));
}
audit("initial-owner-audit");
factory("a",fixture.inputs.a);factory("b",fixture.inputs.b);factory("seed_cat",fixture.seeds.cat);factory("seed_stack",fixture.seeds.stack);
for(const p of ["a","b"])query(p,147,"initial-input:"+p,reference.inputs[p]);
for(const p of ["cat","stack"])query("seed_"+p,147,"initial-seed:"+p,reference.seeds[p]);
boundary("all-literal-inputs-before-graphs",{inputs_bitwise_equal:true,input_private_parent_refs:{a:0,b:0},input_captured_leaf_edges:{a:0,b:0},input_epoch:0,input_binding:"absent"});
for(const op of fixture.operations){
 newRole(op.name);event("forward:"+op.name,[op.public_opcode,op.axis,96,0,0,0,0,0],{bind_result:op.name,expected_value:"nonzero-public-Tensor",payload:{kind:"public-handle-list",count:op.parents.length,roles:op.parents},expected_tensor:reference.forward[op.name],parent_occurrences:op.parents,internal_operation:op.internal_operation});
 query(op.name,147,"forward-result:"+op.name,reference.forward[op.name]);
}
audit("owner-after-both-forward-tables");
boundary("both-variable-parent-tables-live",{tables:{cat:{operation:37,storage_bytes:56,private_hold_count:1,count:3,parent_roles:["a","b","a"],captured_flags:[1,1,1]},stack:{operation:38,storage_bytes:56,private_hold_count:1,count:3,parent_roles:["a","b","a"],captured_flags:[1,1,1]}},input_private_parent_refs:{a:4,b:2},input_captured_leaf_edges:{a:4,b:2},ordinary_saved_tokens_280_288_296:{cat:[0,0,0],stack:[0,0,0]},input_values_storage_version_unchanged:true});
const held=[];
for(const op of fixture.operations){
 event("backward:"+op.name,[57,token(op.name),token("seed_"+op.name),0,0,0,0,0],{expected_value:"1",retain_graph:0,ordinary_original57:true});
 for(const p of ["a","b"])query(p,202,"active-leaf:"+op.name+":"+p,reference.inputs[p]);
 boundary("active-binding-and-tables:"+op.name,{input_binding:"active",input_epoch:{positive:true,increments_per_original_backward:1},table_guard_coverage_required:true,all_table_contents_unchanged:true,input_private_parent_refs:{a:4,b:2},input_captured_leaf_edges:{a:4,b:2},all_query_read_full_owner_unchanged:true});
 for(const p of ["a","b"]){const role=getGradient(p,op.name);held.push({role,expected:reference.gradients[op.name][p]});query(role,147,"gradient:"+role,reference.gradients[op.name][p]);}
 audit("owner-active-bindings:"+op.name);clear(op.name);
 for(const p of ["a","b"])query(p,202,"cleared-leaf:"+op.name+":"+p,reference.inputs[p]);
 for(const h of held)query(h.role,147,"held-after-clear:"+op.name+":"+h.role,h.expected);
 audit("owner-cleared-held-gradients:"+op.name);
 boundary("cleared-binding-and-tables:"+op.name,{input_binding:"absent",held_gradients_full_values_storage_version_unchanged:true,all_table_contents_unchanged:true,input_private_parent_refs:{a:4,b:2},input_captured_leaf_edges:{a:4,b:2},ordinary_saved_tokens_280_288_296:{cat:[0,0,0],stack:[0,0,0]},no_matmul_freed_marker_assumption:true});
}
drop("cat",147);for(const p of ["a","b"])query(p,202,"leaf-after-cat-release:"+p,reference.inputs[p]);audit("owner-after-cat-release");
boundary("one-table-remains",{retired_table_roles:["cat"],live_table_roles:["stack"],retired_table_original_Hold_and_Storage_generations_invalid:true,input_private_parent_refs:{a:2,b:1},input_captured_leaf_edges:{a:2,b:1}});
drop("stack",147);for(const p of ["a","b"])query(p,202,"leaf-after-stack-release:"+p,reference.inputs[p]);audit("owner-after-stack-release");
boundary("both-tables-released",{retired_table_roles:["cat","stack"],retired_table_original_Hold_and_Storage_generations_invalid:true,input_private_parent_refs:{a:0,b:0},input_captured_leaf_edges:{a:0,b:0},input_epoch_still_positive:true,input_binding:"absent"});
drop("a",202);drop("b",202);for(const h of held)query(h.role,147,"held-after-leaf-release:"+h.role,h.expected);
for(const h of held)drop(h.role,147);drop("seed_cat",147);drop("seed_stack",147);audit("final-owner-audit");
boundary("complete-final-empty-owner",{original_empty_owner_predicate:true,all_public_references_released:true,no_live_variable_parent_table:true,no_gradient_binding:true,no_Saved_or_Version_or_Tensor_leak:true,permanent_page_private_hold_exception_only_original:true});
function encode(event,handles){
 const bytes=event.payload.kind==="none"?new Uint8Array():event.payload.kind==="literal-f32"?Uint8Array.from(event.payload.hex.match(/../g)||[],x=>parseInt(x,16)):new Uint8Array(8+8*event.payload.count);
 const resolve=x=>{const m=/^\$\{([^}]+)\}$/.exec(x);if(!m)return BigInt(x);need(Object.hasOwn(handles,m[1]),"actual returned handle missing "+m[1]);const v=BigInt(handles[m[1]]);need(v>0n&&(v>>32n)>0n&&((v>>24n)&255n)===1n&&(v&0xffffffn)>0n&&(v&0xffffffn)<=65536n,"normal public Tensor token format");return v;};
 if(event.payload.kind==="public-handle-list"){const d=new DataView(bytes.buffer);d.setBigUint64(0,BigInt(event.payload.count),true);event.payload.roles.forEach((p,i)=>d.setBigUint64(8+8*i,resolve("$"+"{"+p+"}"),true));}
 const wire=new Uint8Array(96+bytes.length),dv=new DataView(wire.buffer);wire.set(Array.from("HTORCH03",x=>x.charCodeAt(0)));dv.setBigUint64(8,1n,true);dv.setBigUint64(16,BigInt(wire.length),true);dv.setBigUint64(24,0n,true);
 event.words.forEach((x,i)=>dv.setBigUint64(32+8*i,resolve(x),true));wire.set(bytes,96);return wire;
}
return {schema:"heptatorch.legacy202-variable-parent3434.complete-normal-public-plan.v1",status:"SOURCE_PLAN_NOT_EXECUTED",fixture_identity:identity(JSON.stringify(fixture)),source:fixture.source,events,capture_boundaries:captureBoundaries,reference,counts:{public_commands:events.length,public_reference_acquisitions:roles.size,public_reference_releases:events.filter(e=>e.released_role).length,created_tensor_factories:4,original_join_outputs:2,gradient_publications:4,ordinary57_calls:2,variable_parent_tables:2,parent_table_entries:6,parent_occurrences:{a:4,b:2},query_read_pairs:events.filter(e=>e.label.endsWith(":query")).length,owner53_calls:events.filter(e=>e.words[0]==="53").length},qualification:{HIA_VM_executed:false,native_executed:false,Torch_executed:false,malformed_Owner_created:false,source_changed:false,original17_or22_modified:false,original_runtime_budgets_unchanged:true},encode_public_frame:encode};
}