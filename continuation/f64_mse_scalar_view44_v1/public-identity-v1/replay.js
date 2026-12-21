async function replayView44Public(I, readWhole, capture, U, G) {
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("view44 replay: "+label);checks.push(label);};
const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)}), J=v=>JSON.stringify(v,null,2)+"\n";
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const fixed={
 core:{program:"51ed97f01738798f2fb5a5a961878a0b086e4392",entry:"generateView44PublicCore",schema:"heptatorch.mse-scalar-view44.public-core-input.v1",input_count:11,checks:149},
 checker:{program:"44054aec7a873cbf5b8bb4983399cb347f9c2d44",entry:"generateView44PublicChecker",schema:"heptatorch.mse-scalar-view44.public-checker-input.v1",input_count:3,checks:22},
 contract:{program:"dddb849795374cbb5f2e5f796a2f48cd173e1385",entry:"generateView44PublicContract",schema:"heptatorch.mse-scalar-view44.public-contract-input.v1",input_count:5,checks:95}
};
need(I.schema==="heptatorch.mse-scalar-view44.public-cold-replay-input.v1","exact replay schema");
need(typeof readWhole==="function"&&typeof capture==="function","whole reader and complete before-comparison capture required");
need(Array.isArray(I.stages)&&I.stages.map(x=>x.name).join(",")==="core,checker,contract","fixed ordered stages");
const cache=new Map(),reads=[],results=[],publications=new Map();
async function read(pin) {
 need(pin&&typeof pin.path==="string"&&!pin.path.startsWith("/")&&!pin.path.split("/").includes("..")
       &&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)
       &&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete physical input pin");
 let raw=cache.get(pin.blob_sha);
 if(raw===undefined){raw=await readWhole(pin);need(typeof raw==="string","complete UTF8 callback");cache.set(pin.blob_sha,raw);reads.push({path:pin.path,...ident(raw)});}
 need(same(ident(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole input identity: "+pin.path);
 return raw;
}
async function expected(storage) {
 if(storage.kind==="whole")return await read(storage.pin);
 need(storage.kind==="ordered-parts","explicit expected storage kind");
 const m=JSON.parse(await read(storage.manifest));
 need(m.schema==="heptatorch.complete-utf8-return-parts.v1"&&m.logical_GET_permitted===false&&m.parts.length===2,"explicit physical return parts only");
 let raw="",offset=0;
 for(let i=0;i<m.parts.length;i++){const p=m.parts[i];need(p.ordinal===i+1&&p.offset===offset,"exact contiguous return parts");const s=await read(p);raw+=s;offset+=p.bytes;}
 need(same(ident(raw),m.logical_identity)&&offset===m.logical_identity.bytes,"complete original return reconstruction");
 return raw;
}
for(const stage of I.stages){
 const f=fixed[stage.name];need(stage.program.blob_sha===f.program&&stage.entry===f.entry&&stage.input_schema===f.schema&&stage.inputs.length===f.input_count,"fixed real generator stage "+stage.name);
 const code=await read(stage.program),inputs=[];
 for(const pin of stage.inputs)inputs.push({...pin,complete_utf8:await read(pin)});
 const value=new Function(code+";return "+f.entry+";")()({schema:f.schema,inputs},U,G);
 need(value.checks===f.checks&&value.actual_CPython===false&&value.actual_native===false&&value.actual_Torch===false&&value.qualification===false,"bounded SOURCE-only result "+stage.name);
 const raw=J(value);
 await capture({stage:stage.name,phase:"complete_return_before_comparison",identity:ident(raw),complete_utf8:raw});
 const wanted=await expected(stage.expected);
 need(raw===wanted,"complete exact original return: "+stage.name);
 const bodies=value.complete_files?value.complete_files.map(x=>x.after):value.complete_output_files;
 for(const body of bodies){const stored=await read(body);need(stored===body.complete_utf8,"entire generated physical body "+body.path);const old=publications.get(body.path);need(!old||same(old,{path:body.path,...ident(stored)}),"unambiguous publication path");publications.set(body.path,{path:body.path,...ident(stored)});}
 results.push({stage:stage.name,checks:value.checks,complete_return_identity:ident(raw),whole_exact_original_return:true,complete_output_bodies:bodies.length});
}
need(results.reduce((s,x)=>s+x.checks,0)===266,"all three authored SOURCE populations");
need(publications.size===19,"nine canonical replacements, nine full historical aliases and one identity manifest");
return {schema:"heptatorch.mse-scalar-view44.public-cold-replay-result.v1",status:"PASS_THREE_COMPLETE_SOURCE_GENERATORS_EXACT_ORIGINAL_RETURNS",
 stages:results,whole_physical_callbacks:reads,unique_callback_count:reads.length,complete_output_files:[...publications.values()],
 checks:checks.length,complete_checks:checks,complete_before_comparison_captures:3,
 actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false,ref_write:false};
}
