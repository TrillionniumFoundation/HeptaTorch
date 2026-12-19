function adamActualReviewContext(input,U,parseJSON){
"use strict";
const records=[],counts={};let checks=0;
const id=x=>U.identity(x),own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k);
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
const eq=(a,b)=>canonical(a)===canonical(b);
function need(ok,stage,label){if(!ok)throw Error("Adam actual "+stage+": "+label);checks++;counts[stage]=(counts[stage]||0)+1;}
function test(a,b,stage,label){need(eq(a,b),stage,label);}
function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object"){const o={};for(const k of Object.keys(v).sort())o[k]=sorted(v[k]);return o;}return v;}
function pretty(v){return JSON.stringify(sorted(v),null,2)+"\n";}
const S=input.sources,raw=input.reports;
const ns="tools/current_runtime/main3777_adam_order_source_v1",parent="tools/current_runtime/main3777_streamed_linker_source_v1";
const Mraw=S[ns+"/preflight-inputs.json"];
test(id(Mraw),{bytes:41198,sha256:"53cb5bdc9b98761d88db7b2f7358248618bc2eb169813e9ab1d49e0f305ec7be"},"fixed","complete source-preflight manifest");
const M=parseJSON(Mraw).value;
const extras={
[ns+"/preflight-inputs.json"]:{bytes:41198,sha256:"53cb5bdc9b98761d88db7b2f7358248618bc2eb169813e9ab1d49e0f305ec7be"},
[ns+"/preflight.py"]:{bytes:27780,sha256:"a672708110de6a80fac8f4be7533338d778fff10f78445027772f1472c9b37e8"},
[".github/workflows/hia-main3777-adam-order-source-preflight.yml"]:{bytes:22986,sha256:"f655fa384f2df9732ebfc7502cd1f558db0d62aa706f8e2e9a2cc021b5439348"},
[M.original_input_manifest.path]:M.original_input_manifest.identity};
const staticPins={};
for(const[path,value]of Object.entries(S)){const pin=M.inputs[path]||extras[path];need(!!pin&&typeof value==="string","fixed","declared entire static source "+path);test(id(value),pin,"fixed","full static source SHA "+path);staticPins[path]=pin;}
need(Object.keys(S).length===21,"fixed","exact finite21 full source inputs");
test(id(input.transport_report),{bytes:103123,sha256:"073092e85b2ac9038e779dc976c2e9c96539297d3e8a369bb3c8996296c7ad89"},"fixed","entire original actual transport report");
const T=parseJSON(input.transport_report).value;
need(T.status==="PASS_COMPLETE_ACTUAL_SOURCE_REPORT_TRANSPORT_ONLY"&&T.actual_files===20&&T.actual_streams===28&&T.actual_chunks===123&&T.actual_total_report_bytes===10868211,"fixed","full received population");
test(Object.keys(raw).sort(),T.files.map(x=>x.path).sort(),"fixed","no missing or extra actual report");
const D={},actualPins={};
for(const f of T.files){test(id(raw[f.path]),f.identity,"fixed","whole original report "+f.path);D[f.path]=parseJSON(raw[f.path]).value;actualPins[f.path]=f.identity;}
const parsePath=p=>parseJSON(S[p]).value;
const C=parsePath(M.source_contract.path),P=parsePath(parent+"/complete-plan.json"),L=parsePath(parent+"/source-lock.json"),BF=parsePath(parent+"/facts.json"),orig=parsePath(M.original_input_manifest.path);
const patchContract=parsePath(ns+"/patch/contract.json"),derivations=parsePath(ns+"/patch/derivations.json"),sourceIndex=parsePath(ns+"/source-index.json");
test(C.source,M.source,"fixed","current c55d source");test(C.parent_source,M.parent_source,"fixed","original038670 source");test(C.Owner_source,M.Owner_source,"fixed","exact26483 Owner");
test(M.source,{bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"},"fixed","actual intended successor");
test(M.parent_source,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"},"fixed","independent original parent");
test(M.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"fixed","unchanged entire Owner");
const B=D["input-custody-before.json"],E=D["input-custody-after.json"],A=D["source/source-admission.json"],AA=D["ancestor/source-admission.json"],AC=D["ancestor/composition.json"],CO=D["source/composition.json"],H=D["source/reference-composition.json"],F=D["source/facts.json"],Q=D["source/partition.json"],build=D["independent/build.json"],res=D["result.json"],ctx=D["workflow-context.json"],patch=D["focused-patch.json"],manifest=D["source/manifest.json"];
const official={GITHUB_JOB:"source_preflight",GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:"50467371758",GITHUB_SHA:"2c5eaa3896d196dfab99487bf7d9fb116ec9c217",GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/.github/workflows/hia-main3777-adam-order-source-preflight.yml@refs/heads/hia/continuation-20261215"};
for(const[p,v]of[["before",B],["after",E],["result",res],["workflow",ctx]])test(v.official_context,official,"custody","entire official context "+p);
test(B.manifest,id(Mraw),"custody","before fixed source manifest");test(E.manifest,id(Mraw),"custody","after fixed source manifest");
need(B.phase==="before"&&E.phase==="after"&&B.Python_sources_compiled===9&&B.actual_native_execution===false&&E.all_inputs_unchanged===true,"custody","exact before/after execution boundary");
const physicalKeys=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
function exactInt(v){if(Number.isSafeInteger(v))return String(v);if(v&&typeof v==="object"&&Object.keys(v).length===1&&typeof v.exact_integer==="string"&&/^(?:0|[1-9][0-9]*)$/.test(v.exact_integer))return v.exact_integer;throw Error("nonexact physical integer");}
function physical(p,pin,stage,label){
test(Object.keys(p).sort(),physicalKeys.slice().sort(),stage,"all7 physical fields "+label);
need(physicalKeys.every(k=>typeof p[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(p[k]))&&p.st_size===String(pin.bytes)&&p.st_nlink==="1"&&(BigInt(p.st_mode)&0xf000n)===0x8000n,stage,"exact whole regular single-link physical "+label);
}
test(Object.keys(B.complete_inputs).sort(),Object.keys(M.inputs).sort(),"custody","entire185 input names");test(E.complete_inputs,B.complete_inputs,"custody","every before/after full identity and physical field unchanged");
let inputBytes=0,python=0;
for(const[p,pin]of Object.entries(M.inputs)){const row=B.complete_inputs[p];test(row.identity,pin,"custody","complete actual input SHA "+p);physical(row.physical,pin,"custody",p);inputBytes+=pin.bytes;if(p.endsWith(".py"))python++;}
need(Object.keys(M.inputs).length===185&&M.input_count===185&&inputBytes===82843097&&M.input_bytes===inputBytes&&python===9&&M.Python_source_count===9,"custody","185 whole inputs total82843097 and9 Python");
need(Object.keys(orig.inputs).length===99&&Object.values(orig.inputs).reduce((n,x)=>n+x.bytes,0)===52262375,"custody","entire immutable99 ancestor census");
for(const[p,pin]of Object.entries(orig.inputs))test(M.inputs[p],pin,"custody","original99 pin preserved "+p);
function inputRows(report,allowed,stage){
for(const[p,row]of Object.entries(report.complete_inputs)){
need(own(allowed,p)&&row.path===p,"custody",stage+" exact source path "+p);test(row.identity,allowed[p],"custody",stage+" source pin "+p);
const q=row.physical;test(Object.keys(q).sort(),["device","inode","mode","links","bytes","mtime_ns","ctime_ns"].sort(),"custody",stage+" complete original physical fields "+p);
const normalized={st_dev:exactInt(q.device),st_ino:exactInt(q.inode),st_mode:exactInt(q.mode),st_nlink:exactInt(q.links),st_size:exactInt(q.bytes),st_mtime_ns:exactInt(q.mtime_ns),st_ctime_ns:exactInt(q.ctime_ns)};
test(normalized,B.complete_inputs[p].physical,"custody",stage+" exact nanoseconds and other7 physical fields "+p);
}}
inputRows(AA,orig.inputs,"ancestor");inputRows(A,M.inputs,"successor");
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8388608-4096,stack_bytes:8388608,stack_reserve_bytes:4096};
const packing={functions:65,instructions:3600,blocks:1000};
for(const[label,value]of[["manifest",M.original_builder_limits],["contract",C.original_builder_limits],["parent",L.original_builder_limits],["plan",P.unchanged_original_builder_limits],["admission",A.original_builder_limits],["build",build.limits]])test(value,limits,"limits","entire original builder budget "+label);
for(const[label,value]of[["manifest",M.original_packing_limits],["contract",C.original_packing_limits],["parent",L.original_packing_limits],["plan",P.unchanged_original_packing_limits],["admission",A.original_packing_limits]])test(value,packing,"limits","entire original packing budget "+label);
test(id(S[parent+"/facts.json"]),{bytes:C.baseline_facts.bytes,sha256:C.baseline_facts.sha256},"fixed","whole frozen parent facts");test(id(S[parent+"/complete-plan.json"]),{bytes:C.baseline_plan.bytes,sha256:C.baseline_plan.sha256},"fixed","whole frozen parent63 plan");
test(id(raw["source/facts.json"]),{bytes:C.complete_expected_facts.bytes,sha256:C.complete_expected_facts.sha256},"fixed","whole current frozen facts");test(id(raw["source/reference-composition.json"]),{bytes:C.complete_composition_report.bytes,sha256:C.complete_composition_report.sha256},"fixed","entire existing hosted composition report");
test(id(raw["source/manifest.json"]),{bytes:C.complete_expected_manifest.bytes,sha256:C.complete_expected_manifest.sha256},"fixed","entire fixed current manifest");
test(raw["source/manifest.json"],raw["independent/manifest.json"],"fixed","whole independent manifest byte equality");
test(C.changed_functions,M.changed_functions,"fixed","exact two changed names");test(M.changed_functions,["owned_adam_element","owned_amsgrad_element4"],"fixed","only Adam and AMSGrad tail bodies");
return{input,U,parseJSON,id,eq,test,need,canonical,pretty,exactInt,physical,raw,S,M,C,P,L,BF,orig,patchContract,derivations,sourceIndex,D,T,B,E,A,AA,AC,CO,H,F,Q,build,res,ctx,patch,manifest,official,limits,packing,ns,parent,staticPins,actualPins,records,counts,getChecks:()=>checks};
}