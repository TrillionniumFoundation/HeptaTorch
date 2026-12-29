function runSharedAuditCut(program,fixture){
const mask=(1n<<64n)-1n,trace=[],blocks=[],node=17n,p=BigInt(fixture.pointer||"10000"),gp=BigInt(fixture.gradientPointer||"20000");let stateError=BigInt(fixture.error||"0"),steps=0;
const word=x=>typeof x==="bigint"?x.toString():x,F=(n,d="0")=>BigInt(fixture[n]===undefined?d:fixture[n]);
function external(name,args){
const row={ordinal:trace.length+1,function:name,args:args.map(word)};trace.push(row);
if(fixture.faultCall===trace.length){row.injected_cut_failure=true;throw Error("CUT_CALLEE_FAILURE");}
let result;
if(name==="rankn_previous_valid")result=F("valid","1");
else if(name==="dptr"){if(args[1]===node)result=p;else if(args[1]===F("gradient","19"))result=gp;else throw Error("unbound dptr "+args[1]);}
else if(name==="getw"){
const a=args[1],key=a.toString(),memory=new Map();
for(const [offset,name,def]of [[0,"rank","5"],[8,"numel","2"],[576,"dtype","5"],[32,"requires","1"],[40,"kind","0"],[664,"view","0"],[384,"gradient","19"]])memory.set(((p+BigInt(offset))&mask).toString(),F(name,def));
memory.set(((gp+576n)&mask).toString(),F("gradientDtype",fixture.dtype||"5"));memory.set(((gp+400n)&mask).toString(),F("bindings","2"));memory.set(((gp+600n)&mask).toString(),F("gradientRoots","0"));
if(a===0n)result=stateError;else if(memory.has(key))result=memory.get(key);else throw Error("unbound read "+key);
}else if(name==="normalization_cast_graph_r46_v1"){result=F("normalization");stateError=F("graphError",stateError.toString());}
else {const fields={rankn_descriptor_valid:"descriptor",normalization_cast_complex32_leaf_r47_v1:"complexLeaf",normalization_cast_fp8_leaf_r47_v1:"fp8Leaf",scanad3845_leaf_strict:"leaf",rankn_as_strided_vjp_nonoverlap:"nonoverlap",strided60015_gradient_structure:"gradientStructure",rankn_i64_default_dense:"dense",rankn_half_binding_count_r54_v1:"actual",ranknshared3230_binding_count:"legacyActual"};if(!(name in fields))throw Error("unbound external "+name);result=F(fields[name],["actual","legacyActual"].includes(fields[name])?"2":"1");}
row.result=result.toString();return result;
}
let current=program.entry,values=["state",node];
try{while(true){if(++steps>128)throw Error("finite control bound");const b=program.blocks[current];blocks.push(current);const env={};b.parameters.forEach((x,i)=>env[x.name]=values[i]);let next=false;
for(const x of b.instructions){if(x.kind==="ret")return{kind:"return",value:word(env[x.name]),state_error:stateError.toString(),trace,blocks};
if(x.kind==="jump"||x.kind==="branch"){const e=x.kind==="jump"?x.edge:x.edges[env[x.condition]?0:1];current=e[0];values=e[1].map(n=>env[n]);next=true;break;}
const a=x.args.map(n=>env[n]);let v;
if(x.op==="const")v=BigInt(x.attr.value);
else if(x.op==="call")v=external(x.attr.function,a);
else if(x.op==="int.add.wrap")v=(a[0]+a[1])&mask;
else if(x.op==="int.sub.wrap")v=(a[0]-a[1])&mask;
else if(x.op==="bit.or")v=a[0]|a[1];
else if(x.op==="bit.and")v=a[0]&a[1];
else if(x.op==="bool.and")v=a[0]&&a[1];
else if(x.op==="bool.or")v=a[0]||a[1];
else if(x.op==="bool.not")v=!a[0];
else if(x.op==="select")v=a[0]?a[1]:a[2];
else if(x.op.startsWith("compare."))v=({eq:()=>a[0]===a[1],ne:()=>a[0]!==a[1],lt:()=>a[0]<a[1],le:()=>a[0]<=a[1],gt:()=>a[0]>a[1],ge:()=>a[0]>=a[1]})[x.op.slice(8)]();
else throw Error("unsupported VM op "+x.op);env[x.name]=v;
}if(!next)throw Error("missing successor");}
}catch(e){if(e.message!=="CUT_CALLEE_FAILURE")throw e;return{kind:"injected_cut_failure",value:null,state_error:stateError.toString(),trace,blocks};}
}