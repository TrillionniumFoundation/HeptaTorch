"use strict";
const fs=require("fs"),path=require("path"),vm=require("vm"),crypto=require("crypto");
const base=__dirname;
const read=n=>fs.readFileSync(path.join(base,n),"utf8");
const enc=x=>JSON.stringify(x,null,2)+"\n";
const pin=b=>{b=Buffer.from(b);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha:crypto.createHash("sha1").update(Buffer.concat([Buffer.from("blob "+b.length+"\0"),b])).digest("hex")}};
const need=(v,m)=>{if(!v)throw Error(m)};
const save=(n,b)=>{b=Buffer.from(b);const p=path.join(base,n);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,b,{flag:"wx"});need(fs.readFileSync(p).equals(b),"whole output "+n);return pin(b)};
const physical=JSON.parse(read("FIXED_INPUTS.json"));
need(pin(read("FIXED_INPUTS.json")).sha256==="d1b03f8c012ca09fd7271f0ac292a9ecc1e835854e9fb5909a451b6e8af40230","fixed current4512 extraction");
const inputs={schema:"heptatorch.rankn.v4.f64_sort_cache.fixed_inputs.v1",parent_runtime:physical.runtime,
original_functions:Object.fromEntries(Object.entries(physical.functions).filter(([n])=>n.startsWith("rankn_f64_binary_"))),
v4_callers:Object.fromEntries(Object.entries(physical.functions).filter(([n])=>n.startsWith("r56_")))};
need(Object.keys(inputs.original_functions).length===6&&Object.keys(inputs.v4_callers).length===2,"six plus two exact population");
for(const [n,r]of Object.entries(physical.functions))need(JSON.stringify(pin(r.source))===JSON.stringify(r.pin)||Object.keys(r.pin).every(k=>pin(r.source)[k]===r.pin[k]),"whole original function "+n);
const old32=JSON.parse(fs.readFileSync(path.join(base,"../f32-layout-cache-v1/FIXED_INPUTS.json"),"utf8"));
const relations=[];
for(const [n,r]of Object.entries(inputs.original_functions)){
const n32=n.replace("f64","f32");let restored=old32.original_functions[n32].source.replaceAll("rankn_f32_binary_","rankn_f64_binary_");
if(n.endsWith("_byte_stride"))restored=restored.replace('four:u64 = const() {"value":4}\n  bytes:u64 = int.mul.wrap(elements,four)','eight:u64 = const() {"value":8}\n  bytes:u64 = int.mul.wrap(elements,eight)');
need(restored===r.source,"original complete F32/F64 correspondence "+n);
relations.push({function:n,whole_name_and_byte_width_correspondence:true,original_f32:old32.original_functions[n32].pin,original_f64:r.pin});
}
vm.runInThisContext(read("BUILD_SOURCES.js"),{filename:"BUILD_SOURCES.js"});
vm.runInThisContext(read("CHECK_SOURCE_RELATION.js"),{filename:"CHECK_SOURCE_RELATION.js"});
const derived=buildF64CachedSources(inputs),metadata=JSON.parse(read("COMPLETE_METADATA_CLOSURE.json"));
need(process.argv.length===3,"usage: node PREPARE_SOURCE_RELATION.js current4512-unit24.hepta");
const unit=fs.readFileSync(process.argv[2],"utf8");
need(pin(unit).sha256==="5e3a086bb7400196868665e4fe474cd5ea6d9479718c8465cb8d7a7e3006f88d","whole current4512 unit24");
const abis=[unit,...Object.values(inputs.original_functions).map(x=>x.source),...Object.values(inputs.v4_callers).map(x=>x.source)];
const report=checkF64CacheSources(inputs,derived,metadata,abis);
report.original_f32_f64_correspondence=relations;
report.fixed_current4512_inputs=pin(read("FIXED_INPUTS.json"));
const rep=save("actual-source-relation/REPORT.json",enc(report));
const mutantResults=[];
for(const m of JSON.parse(read("PREDECLARED_SOURCE_MUTANTS.json")).cases){
 const changed=JSON.parse(JSON.stringify(derived));const before=changed[m.scope][m.function];
 need(before.split(m.before).length===2,"one mutant edit "+m.id);
 const after=before.replace(m.before,m.after);changed[m.scope][m.function]=after;
 let failure=null;try{checkF64CacheSources(inputs,changed,metadata,abis)}catch(e){failure=String(e.message)}
 need(failure!==null,"mutant must be rejected "+m.id);
 mutantResults.push({...m,original_whole_source:before,mutated_whole_source:after,rejected:true,actual_rejection:failure});
}
save("actual-source-mutants/REPORT.json",enc({schema:"heptatorch.rankn.f64-cache.actual-15-source-mutants.v1",status:"PASS_ALL_15_REJECTED",mutants:mutantResults,native_executed:false,source_VM_executed:false}));
for(const [n,s]of Object.entries({...derived.functions,...derived.callers}))save("source/"+n+".hepta",s);
save("DERIVED_SOURCES.json",enc(derived));
save("SOURCE_INPUTS.json",enc(inputs));
console.log(JSON.stringify({status:report.status,functions:Object.keys(derived.functions).length,callers:Object.keys(derived.callers).length,mutants_rejected:mutantResults.length,typed:report.typed,report:rep}));
