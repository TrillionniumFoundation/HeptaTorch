function makeStateCopyFixture(){
"use strict";
const widths={0:4,1:1,2:8,4:8,5:2,6:2},words={
0:["00000000","80000000","3f800000","bf800000","7fc12345","7f800000","ff800000","00000001"],
1:["00","01"],
2:["0000000000000000","ffffffffffffffff","8000000000000000","7fffffffffffffff"],
4:["0000000000000000","8000000000000000","3ff0000000000000","bff0000000000000","7ff8123456789abc","7ff0000000000000","fff0000000000000","0000000000000001"],
5:["0000","8000","3c00","bc00","7e21","7c00","fc00","0001"],
6:["0000","8000","3f80","bf80","7fc1","7f80","ff80","0001"]};
const prod=a=>a.reduce((a,b)=>a*b,1),contiguous=shape=>{let s=1,out=[];for(let i=shape.length-1;i>=0;i--){out.unshift(s);s*=shape[i];}return out;};
const little=w=>w.match(/../g).reverse().join("");
function root(dtype,shape,offset=0,strides=contiguous(shape),storage=null,shift=0,requires=false){
 const count=prod(shape),last=offset+shape.reduce((s,n,i)=>s+(n? n-1:0)*strides[i],0);
 const size=storage===null?(count?last+1:0):storage;
 return{dtype,shape,strides,offset,storage_elements:size,physical_hex:Array.from({length:size},(_,i)=>little(words[dtype][(i+shift)%words[dtype].length])).join(""),requires_grad:requires};
}
function addresses(r){const out=[],coords=new Array(r.shape.length).fill(0);function walk(d){if(d===r.shape.length){out.push(r.offset+coords.reduce((v,n,i)=>v+n*r.strides[i],0));return;}for(let i=0;i<r.shape[d];i++){coords[d]=i;walk(d+1);}}walk(0);return out;}
function expected(roots,destination,source,status){
 const d=roots[destination],s=roots[source],w=widths[d.dtype],di=addresses(d),si=addresses(s),physical=d.physical_hex.match(/../g)||[],src=s.physical_hex.match(/../g)||[];
 if(!status)for(let i=0;i<di.length;i++)for(let b=0;b<w;b++)physical[di[i]*w+b]=src[si[i]*w+b];
 return{destination_physical_hex:physical.join(""),destination_logical_hex:di.flatMap(i=>physical.slice(i*w,(i+1)*w)).join(""),source_logical_before_hex:si.flatMap(i=>src.slice(i*widths[s.dtype],(i+1)*widths[s.dtype])).join(""),version_delta:status?0:1,whole_owner_changed_only_at_destination_and_shared_version:!status,whole_owner_and_pointer_unchanged_on_refusal:!!status};
}
const cases=[];
function add(id,roots,destination="dst",source="src",status=0,extra={}){cases.push({id,kind:"copy",roots,destination,source,status,packet:{version:1,action:1,no_grad:1,reserved:[0,0]},expected:expected(roots,destination,source,status),...extra});}
for(const dtype of [0,1,2,4,5,6]){
 add("dtype-"+dtype+"-scalar",{dst:root(dtype,[],0,[],1,1),src:root(dtype,[],0,[],1,0)});
 add("dtype-"+dtype+"-all-raw-words",{dst:root(dtype,[words[dtype].length],0,undefined,null,1),src:root(dtype,[words[dtype].length])});
 const r=root(dtype,[2],0,undefined,2,0);add("dtype-"+dtype+"-same-tensor",{dst:r},"dst","dst");
}
for(const shape of [[2],[2,2],[1,2,2],[1,2,1,2]])add("rank-"+shape.length,{dst:root(0,shape,0,undefined,null,2),src:root(0,shape)});
add("source-transpose",{dst:root(0,[2,2],0,[2,1],4,3),src:root(0,[2,2],0,[1,2])});
add("destination-transpose",{dst:root(0,[2,2],0,[1,2],4,3),src:root(0,[2,2])});
add("both-noncontiguous-offset",{dst:root(0,[2,2],1,[3,1],7,3),src:root(0,[2,2],2,[1,3],8)});
add("broadcast-source-read",{dst:root(0,[2,2],0,[2,1],4,3),src:root(0,[2,2],0,[0,1],2)});
add("broadcast-destination-refused",{dst:root(0,[2,2],0,[0,1],2,3),src:root(0,[2,2])},"dst","src",7);
for(const [dtype,shape]of[[0,[0]],[2,[2,0,3]],[4,[0,2]]])add("empty-"+dtype,{dst:root(dtype,shape),src:root(dtype,shape)});
for(const dtype of[0,4])add("tracked-leaf-destination-"+dtype,{dst:root(dtype,[],0,[],1,2,true),src:root(dtype,[],0,[],1,3)});
add("tracked-source-is-not-new-edge",{dst:root(0,[],0,[],1,3),src:root(0,[],0,[],1,2,true)});
add("empty-tracked-leaf",{dst:root(0,[0],0,[1],0,0,true),src:root(0,[0])});
add("self-tracked-leaf",{dst:root(0,[],0,[],1,1,true)},"dst","dst");
add("wrong-shape-same-count",{dst:root(0,[2,2]),src:root(0,[1,4])},"dst","src",2);
add("wrong-rank",{dst:root(0,[4]),src:root(0,[2,2])},"dst","src",2);
add("wrong-count",{dst:root(0,[3]),src:root(0,[4])},"dst","src",2);
add("wrong-dtype-no-conversion",{dst:root(0,[2]),src:root(4,[2])},"dst","src",5);
for(const [id,patch]of[["missing-no-grad",{no_grad:0}],["noncanonical-no-grad",{no_grad:2}],["wrong-version",{version:2}],["wrong-action",{action:2}],["reserved-six",{reserved:[1,0]}],["reserved-seven",{reserved:[0,1]}]]){
 add(id,{dst:root(0,[2]),src:root(0,[2])},"dst","src",7,{packet:{version:1,action:1,no_grad:1,reserved:[0,0],...patch}});
}
add("invalid-source-handle",{dst:root(0,[2]),src:root(0,[2])},"dst","src",1,{invalid_source:0});
add("invalid-destination-handle",{dst:root(0,[2]),src:root(0,[2])},"dst","src",1,{invalid_destination:0});
for(const [id,dstart,sstart,length,status]of[["disjoint-shared-storage",0,4,2,0],["same-mapping-different-view",1,1,3,0],["partial-overlap-refused",0,1,3,7]]){
 const base=root(0,[6]),d={...base,shape:[length],strides:[1],offset:dstart},s={...base,shape:[length],strides:[1],offset:sstart};
 cases.push({id,kind:"views",roots:{root:base},views:[{name:"dst",parent:"root",dimension:0,start:dstart,length},{name:"src",parent:"root",dimension:0,start:sstart,length}],destination:"dst",source:"src",status,packet:{version:1,action:1,no_grad:1,reserved:[0,0]},expected:expected({dst:d,src:s},"dst","src",status)});
}
const ad=[
{id:"existing-leaf-gradient-unchanged",kind:"existing_gradient",destination_word:"40000000",source_word:"80000000",gradient_word:"3f800000"},
{id:"nonleaf-history-preserved",kind:"nonleaf",leaf_word:"40000000",source_word:"40e00000",expected_leaf_gradient:"bf800000"},
{id:"parameter-like-detached-alias",kind:"parameter_alias",leaf_word:"3f800000",source_word:"80000000",detach_opcode:19,leaf_tracking_opcode:90},
{id:"saved-source-version-stale",kind:"saved_version",leaf_word:"40000000",source_word:"40400000",backward_status:6},
{id:"held-gradient-survives-copy-and-clear",kind:"held_gradient",destination_word:"40000000",source_word:"40400000",gradient_word:"3f800000"}];
return{schema:"heptatorch.state-copy60200.fixed-cases.v1",opcode:60200,wire:"HTORCH03",state_copy_cases:cases,AD_lifetime_cases:ad,owned_entry_cases:{original_probe:"cpu_generator_qualification_probe",input_header_words:4,entropy_hex:"",capacity_refusals:[0,31,32,63],minimum_success_capacity:64,version_overflow_status:8,late_failure_status:4,invalid_geometry_status:9,nonempty_and_empty_overflow:true},dtype_widths:widths,expected_values:"literal raw words and independent finite byte-address enumeration; no floating arithmetic",source_only:true,actual_native:false,full_copy_or_load_state_dict:false};
}