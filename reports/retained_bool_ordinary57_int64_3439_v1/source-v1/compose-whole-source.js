function composeRetainedBoolOrdinary57Int64Exact3439(input){
"use strict";
const identity=new Function(input.identity_program)().identity;
const primitives=new Function(input.source_parser+";return makeRetainProductionReviewPrimitives;")()(identity);
const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("exact retained+Bool+ordinary57+Int643439: "+m);checks.push(m);};
const expected={parent:{bytes:11299471,sha256:"e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894"},before:{bytes:1976,sha256:"a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2"},after:{bytes:2474,sha256:"6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17"},Owner:{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"},parser:{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"}};
for(const[name,key]of [["parent","parent"],["before","before"],["after","after"],["Owner","Owner_source"],["parser","source_parser"]])need(typeof input[key]==="string"&&same(identity(input[key]),expected[name]),"complete fixed input "+name);
const target="ranknmm_restore_v1_previous_argument",retained=input.retained_lock,component=input.Int64_component_lock;
need(component.target===target&&same(component.before,expected.before)&&same(component.after,expected.after),"entire published one-function Int64 graft identities");
need(same(retained.source,expected.parent)&&same(retained.Owner,expected.Owner)&&Object.keys(retained.complete_retained_closure).length===532,"complete current3439 retained/Owner source binding");
need(!Object.hasOwn(retained.complete_retained_closure,target),"target outside all532 retained helper dependencies");
const parent=primitives.strictSource(input.parent);
need(parent.functions===3439&&parent.definitions[target]===input.before,"actual whole parent target and3439 function population");
const at=input.parent.indexOf(input.before);need(at>=0&&input.parent.split(input.before).length-1===1,"unique complete original target function occurrence");
const source=input.parent.slice(0,at)+input.after+input.parent.slice(at+input.before.length);
need(identity(source).bytes===11299969,"exact current one-body delta498 bytes");
need(source.split(input.after).length-1===1&&source.replace(input.after,input.before)===input.parent,"entire global source inverse");
need(source.slice(at,at+input.after.length)===input.after&&source.slice(0,at)+input.before+source.slice(at+input.after.length)===input.parent,"entire coordinate source inverse");
const current=primitives.strictSource(source);
need(current.functions===3439&&same(current.order,parent.order),"every original function/order retained");
need(current.definitions[target]===input.after&&same(current.signatures[target],parent.signatures[target]),"exact published candidate body and unchanged ABI/effects");
const function_rows=[],structure={};
for(const name of parent.order){
 need(same(current.signatures[name],parent.signatures[name]),"whole original ABI "+name);
 if(name!==target)need(current.definitions[name]===parent.definitions[name],"whole unchanged original body "+name);
 structure[name]=primitives.originalFunctionChecks(name,current.definitions[name]);
 function_rows.push({name,original:identity(parent.definitions[name]),current:identity(current.definitions[name]),changed:name===target,signature:current.signatures[name],highest_slot:structure[name].highest_slot});
}
const call_graph=primitives.callGraph(parent.definitions,current.definitions);
need(call_graph.functions===3439&&call_graph.acyclic,"all current call arities/original external interfaces and acyclic graph");
const actualRetained={};for(const name of Object.keys(retained.complete_retained_closure).sort()){
 need(Object.hasOwn(current.definitions,name),"entire retained dependency exists "+name);
 const p=identity(current.definitions[name]);need(same(p,retained.complete_retained_closure[name]),"complete fixed retained dependency "+name);actualRetained[name]=p;
}
for(const[name,p]of Object.entries(component.preserved_current_bodies)){need(Object.hasOwn(current.definitions,name),"current Int64 original dependency exists "+name);need(same(identity(current.definitions[name]),p),"all bound original Int64 kernel/admission/geometry bodies preserved "+name);}
const ownedImports=[];
for(const m of input.Owner_source.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) external\(\)$/gm)){
 const signature=[m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
 need(Object.hasOwn(current.signatures,m[1])&&same(current.signatures[m[1]],signature),"whole literal Owner import ABI/effects "+m[1]);ownedImports.push({name:m[1],signature});
}
need(ownedImports.length===20,"all20 unchanged complete Owner imports");
const targetBeforeHeader=input.before.slice(0,input.before.indexOf("\n")),targetAfterHeader=input.after.slice(0,input.after.indexOf("\n"));need(targetBeforeHeader===targetAfterHeader,"target full declaration unchanged");
const newCalls=current.calls[target].filter(x=>!parent.calls[target].includes(x));need(same(newCalls,["dptr","getw"]),"exact two already-existing direct rank-reader dependencies");
need(same(current.signatures.dptr,parent.signatures.dptr)&&same(current.signatures.getw,parent.signatures.getw),"both additional callees preserve complete current ABI");
const report={schema:"heptatorch.retained-bool-ordinary57-int64.exact3439-source-composition.v1",status:"PASS_WHOLE_SOURCE_ONLY_EXACT_ONE_BODY_COMPOSITION",
 parent:expected.parent,source:identity(source),functions:3439,unchanged_other_functions:3438,target,before:expected.before,after:expected.after,offset:at,
 whole_global_inverse:true,whole_coordinate_inverse:true,complete_function_rows:function_rows,all_original_function_order_preserved:true,
 original_structure_checks:structure,complete_call_graph:call_graph,new_direct_callees:newCalls,complete_retained_dependencies:actualRetained,complete_retained_dependency_count:532,
 complete_Int64_preserved_body_count:Object.keys(component.preserved_current_bodies).length,Owner_source:identity(input.Owner_source),complete_Owner_imports:ownedImports,
 checks:checks.length,complete_checks:checks,
 source_publications:{parent:"bf1772c55ff1570befaeae525362a3ad15b74296",Int64_component:"5cbc0e1d910c1854fd89be87b27d3513b4bfceb7",retained_Owner:"da81643e8d434088d0860efbd09c96bdebb9b9b4"},
 pending3439_native_run_unchanged:true,qualification_not_transferred:true,partition_generated:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,application_executed:false,qualification:"HOLD"};
return{source,report};
}