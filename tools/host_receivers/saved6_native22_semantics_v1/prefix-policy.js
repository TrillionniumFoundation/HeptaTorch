function createSaved6PrefixDataReview(D){
"use strict";
const {need,eq,same,safe,bigint,identity,Memory,FIELDS}=D;
function selected(item){const p=item.saved6_prefix_contract;if(item.plan.index!==13&&item.plan.index!==21){need(p===undefined,"no implicit prefix policy");return null;}need(p&&p.case_index===item.plan.index&&p.name===item.recipe.name&&p.policy==="audited-Saved6-prefix-leaf-commit"&&p.expected_status===6&&p.opcode===57&&p.retain===1&&item.recipe.backward_expected_error===6&&item.recipe.no_gradient_committed_on_refusal===false,"exact two named Saved6 cases");return p;}
function snapshot(raw,handles,item){
 const p=selected(item);need(p!==null,"selected prefix snapshot");const m=new Memory(raw);
 need([0,80,96,104,3968,3976].every(a=>m.q(a)===0n)&&(m.q(4088)&255n)===0n,"clean committed header/scratch/GC");
 const roles=[...Object.keys(item.recipe.inputs),"seed",...item.recipe.operations.map(r=>r.name),...(item.recipe.wrong_seed?["wrong-seed"]:[])];
 eq(Object.keys(handles).sort(),roles.slice().sort(),"all original role names");need(new Set(Object.values(handles).map(String)).size===roles.length,"distinct actual original handles");
 const tensors={},saved={},nodes={},bindings={};for(const n of roles){tensors[n]=m.capture(handles[n]).complete;need(tensors[n].complete_descriptor_words[52]==="0","all original marks zero");}
 for(const op of item.recipe.operations){const d=tensors[op.name].complete_descriptor_words.map(BigInt);need(d[5]===25n&&d[41]===0n&&d[20]===0n&&d[32]===0n&&d[35]!==0n&&d[36]!==0n,"retained op25 and no legacy work");saved[op.name]={};for(const [side,t]of[["a",d[35]],["b",d[36]]]){const sr=m.row(5,t),vr=m.row(3,sr[3]);saved[op.name][side]={token:String(t),complete_Saved_row:sr.map(String),complete_Version_row:vr.map(String),current_version:String(vr[2]),expected_version:String(sr[4]),fresh:vr[2]===sr[4]};}}
 for(let n=1;n<safe(m.q(8),"node count");n++){const d=m.node(n);if(d[38]){need(d[52]===0n&&d[20]===0n&&d[32]===0n,"every live descriptor mark/work zero");nodes[String(n)]=d.map(String);}}
 for(const [n,row]of Object.entries(item.recipe.inputs))if(row.requires){const d=tensors[n].complete_descriptor_words;need(d[5]==="0"&&d[4]==="1"&&d[6]==="0","owning required input with no legacy binding");bindings[n]={node:d[48],incarnation:d[49],flag:d[45]};}
 return{schema:"heptatorch.saved6-prefix.actual-boundary.v1",owner:identity(raw),original_role_tensors:tensors,complete_graph_Saved:saved,complete_required_leaf_bindings:bindings,complete_live_nodes:nodes,complete_eight_live_tables:m.liveTables(),slot_capacity:m.slots,pool_capacity:m.pool,all_live_marks_and_legacy_work_zero:true};
}
function transition(before,after,p){
 need(before.schema===after.schema&&before.schema==="heptatorch.saved6-prefix.actual-boundary.v1"&&!same(before.owner,after.owner),"actual changed Owner");eq(Object.keys(before.complete_required_leaf_bindings),["a","b","c"],"before leaf population");eq(Object.keys(after.complete_required_leaf_bindings),["a","b","c"],"after leaf population");
 const empty={node:"0",incarnation:"0",flag:"0"};for(const row of Object.values(before.complete_required_leaf_bindings))eq(row,empty,"all original bindings empty");for(const n of["a","b"])eq(after.complete_required_leaf_bindings[n],empty,"uncommitted ancestor "+n);
 const binding=after.complete_required_leaf_bindings.c,node=binding.node;need(binding.flag==="1"&&node!=="0"&&binding.incarnation!=="0","one c binding");const bn=before.complete_live_nodes,an=after.complete_live_nodes;
 eq(Object.keys(an).filter(n=>!Object.hasOwn(bn,n)),[node],"one new live bound gradient");need(Object.keys(bn).every(n=>Object.hasOwn(an,n)),"no old live node retired");
 const g=an[node].map(BigInt);need(String(g[40])===binding.incarnation&&[4,5,25,45,48,49].every(i=>g[i]===0n)&&g[26]===1n&&g[50]===1n,"exact unpublished private gradient");
 const cnode=after.original_role_tensors.c.node;for(const [n,old]of Object.entries(bn)){const want=old.slice();if(n===cnode){need([45,48,49].every(i=>want[i]==="0"),"old c binding");want[45]="1";want[48]=node;want[49]=binding.incarnation;}eq(an[n],want,"every original descriptor word "+n);}
 for(const [n,old]of Object.entries(before.original_role_tensors))for(const field of Object.keys(old))if(field!=="complete_descriptor_words")eq(after.original_role_tensors[n][field],old[field],"unchanged role Tensor/Storage/Version/data "+n+"/"+field);
 eq(after.complete_graph_Saved,before.complete_graph_Saved,"all Saved and Version rows retained");need(before.complete_graph_Saved.m.a.fresh===false,"actual stale m.a");for(const [n,row]of Object.entries(before.complete_graph_Saved))for(const [side,v]of Object.entries(row))if(n!=="m"||side!=="a")need(v.fresh===true,"all other Saved fresh");
 const bt=before.complete_eight_live_tables,at=after.complete_eight_live_tables;for(const [k,rows]of Object.entries(bt))for(const [t,row]of Object.entries(rows))eq(at[k][t],row,"all pre-existing object rows");
 eq(at["5"],bt["5"],"whole Saved table");const hold=String(g[13]);eq(Object.keys(at["6"]).filter(t=>!Object.hasOwn(bt["6"],t)),[hold],"only one new geometry Hold");need(g[0]>4n&&Object.keys(bt["6"]).every(t=>Object.hasOwn(at["6"],t)),"all original Holds remain");eq(at["6"][hold].slice(3).map(BigInt),[1n,4n,BigInt(node),g[40],64n+16n*g[0]],"no heap/work Hold survives");
 return{policy:p.policy,before,after,actual_partial_gradient_node:node,all_original_Saved_retained:true,all_original_inputs_and_complete_object_rows_preserved:true,one_new_live_gradient_only:true,work_Holds_released:true};
}
function gradient(v,p){const got=Object.fromEntries(FIELDS.map(k=>[k,v[k]]));eq(got,p.expected_tensor,"all14 prefix fields and finite c bits");need(v.grad_fn===null,"prefix no history");return got;}
function cleared(before,after,held,p){
 const e={node:"0",incarnation:"0",flag:"0"};for(const v of Object.values(after.complete_required_leaf_bindings))eq(v,e,"all bindings cleared");
 eq(after.original_role_tensors,before.original_role_tensors,"all original tensors restored after clear");eq(after.complete_graph_Saved,before.complete_graph_Saved,"all original Saved restored after clear");
 const d=held.complete_descriptor_words;need(d[25]==="1"&&d[26]==="0"&&d[50]==="0","held public gradient no private bindings");
 return{all_required_bindings_empty:true,original_inputs_and_Saved_exact:true,actual_held_gradient_handle:held.handle,independent_math:p.independent_math};
}
return Object.freeze({selected,snapshot,transition,gradient,cleared});
}return createSaved6PrefixDataReview;
