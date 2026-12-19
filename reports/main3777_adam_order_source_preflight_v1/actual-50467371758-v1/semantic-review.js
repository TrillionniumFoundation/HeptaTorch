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

function adamActualReviewFacts(c){
const {need,test,eq,id,pretty,S,M,C,P,L,BF,patchContract,derivations,sourceIndex,D,A,AA,AC,CO,H,F,Q,patch,manifest,limits,packing,ns,parent}=c;
const names=M.changed_functions,changed=new Set(names),expectedPatch={};
for(const row of C.original_patch_inputs){const path=row.path,key=path.split("/patch/")[1],pin={bytes:row.bytes,sha256:row.sha256};need(typeof S[path]==="string","patch","full original patch member "+key);test(id(S[path]),pin,"patch","full original nine-file pin "+key);expectedPatch[key]=pin;}
test(patch.source_inputs,expectedPatch,"patch","actual original complete nine-file inputs");
need(Object.keys(expectedPatch).length===9&&patch.schema==="heptatorch.adam-addcdiv-order3700.patch-source.v1"&&patch.status==="PASS_FOCUSED_REVERSIBLE_PATCH_ONLY"&&patch.functions===3700,"patch","original focused historical3700 contract");
test(patch.parent,patchContract.parent,"patch","original3700 parent kept");test(patch.changed_functions,names,"patch","original changed names");test(patch.added_functions,[],"patch","no added patch functions");
const expectedControls=names.flatMap(name=>["restored_old_tail","changed_denominator"].map(label=>name+"/"+label));
test(patch.negative_controls.map(x=>x.name),expectedControls,"patch","all four actual original controls in order");
for(const x of patch.negative_controls)need(x.status==="REJECTED"&&x.error==="entire candidate body equals only declared tail edits","patch","original exact refusal "+x.name);
for(const k of ["all_inputs_unchanged","complete_common3700_inverse_required","original_all17_ancestor_gates_required","original_powuf_moment_denominator_bodies_preserved_by_complete_inverse"])need(patch[k]===true,"patch","preserved predicate "+k);
for(const k of ["complete_common3700_source_producer_executed","Torch_executed","native_compilation_executed","numerical_qualification_granted","full_PyTorch_rewrite_complete"])need(patch[k]===false,"patch","historical/source-only boundary "+k);
need(patch.original_global_patch_capacity===32768&&patch.expected_external_call_delta===2,"patch","unchanged capacity and exact call delta");
const one=(s,a,b,label)=>{need(s.split(a).length===2,"patch","unique full edit "+label);return s.replace(a,b);};
function callCounts(raw){const out={};for(const m of raw.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g))out[m[1]]=(out[m[1]]||0)+1;return Object.entries(out).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);}
const bodies={},bodyProof=[];
for(const name of names){
 const before=S[ns+"/patch/original/"+name+".hepta"],after=S[ns+"/patch/changed/"+name+".hepta"],d=derivations[name];
 test(id(before),{bytes:d.original.bytes,sha256:d.original.sha256},"patch","complete original body "+name);test(id(after),{bytes:d.derived.bytes,sha256:d.derived.sha256},"patch","complete changed body "+name);
 need(d.changes.length===5&&d.changes.every(x=>x.count===1)&&d.complete_original_file_inverse===true,"patch","only original five exact edits "+name);
 let f=before;for(const [i,e]of d.changes.entries())f=one(f,e.before,e.after,name+"/"+i);test(f,after,"patch","complete forward body "+name);
 let inv=after;for(const [i,e]of [...d.changes].reverse().entries())inv=one(inv,e.after,e.before,name+"/inverse/"+i);test(inv,before,"patch","complete original body inverse "+name);
 test(before.split("\n")[0],after.split("\n")[0],"patch","entire function ABI header "+name);test(before.split("  v42:u64 =")[0],after.split("  v42:u64 =")[0],"patch","entire gradient and moment prefix unchanged "+name);
 const oldCalls=Object.fromEntries(callCounts(before)),newCalls=callCounts(after);oldCalls.negf=(oldCalls.negf||0)+1;oldCalls.addf=(oldCalls.addf||0)+1;oldCalls.subf-=1;if(!oldCalls.subf)delete oldCalls.subf;
 test(newCalls,Object.entries(oldCalls).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0),"patch","only signed addcdiv call multiplicity delta "+name);
 bodies[name]={before,after,original:id(before),candidate:id(after),calls:newCalls};
 bodyProof.push({name,original:id(before),candidate:id(after),complete_forward:true,complete_inverse:true});
}
test(patch.whole_function_inverses,names.map(name=>({name,original:bodies[name].original,candidate:bodies[name].candidate,complete_original_file_inverse:true,added_call_sites:1})),"patch","all actual focused complete body outcomes");
need(F.schema==="heptatorch.complete-module-qualified-call-cost-facts.v1"&&F.core.length===3777&&BF.core.length===3777,"facts","complete current and original facts population");
test(F.source,M.source,"facts","current full source");test(BF.source,M.parent_source,"facts","parent full source");test(F.support,BF.support,"facts","entire RNG and Owner definitions/ABI/calls unchanged");
test(F.exact_original_scoped_parser,BF.exact_original_scoped_parser,"facts","same original scoped parser");test(F.exact_original_scoped_parser,L.original_scoped_parser,"facts","scoped parser bound to parent");
need(F.complete_body_bytes_preserved===true&&F.native_executed===false&&F.actual_ELF_relocation_rows_received===false,"facts","source-only complete facts");
test(id(pretty(F)),A.complete_rebuilt_facts,"facts","whole independently serialized rebuilt current facts");
test(id(pretty(BF)),AA.complete_rebuilt_facts,"facts","whole independently serialized rebuilt parent facts");
const core=new Map(),oldCore=new Map(),expectedRows=[],bindingRows=[];let blocks=0,instructions=0,coreCalls=0;
function checkFact(f,label){
 need(typeof f.name==="string"&&Number.isSafeInteger(f.ordinal)&&f.ordinal>=0&&Number.isSafeInteger(f.blocks)&&f.blocks>0&&f.blocks<=limits.blocks_per_function&&Number.isSafeInteger(f.instructions)&&f.instructions>=0&&Number.isSafeInteger(f.body.bytes)&&f.body.bytes>0&&/^[0-9a-f]{64}$/.test(f.body.sha256),"facts","whole bounded function fact "+label);
 const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([^\n]*)\)\n$/.exec(f.header);need(!!h&&h[1]===f.name,"facts","entire exact header "+label);
 const split=x=>x.trim()?x.split(",").map(y=>y.trim()):[],abi=[split(h[2]).map(x=>x.slice(x.indexOf(":")+1)),split(h[3]),split(h[4]).sort()];test(abi,f.ABI,"facts","complete header-derived ABI "+label);
 need(abi[0].length<=limits.parameters&&abi[1].length<=limits.results,"facts","original signature capacities "+label);
 need(Array.isArray(f.calls)&&f.calls.every(x=>Array.isArray(x)&&x.length===2&&typeof x[0]==="string"&&Number.isSafeInteger(x[1])&&x[1]>0)&&new Set(f.calls.map(x=>x[0])).size===f.calls.length,"facts","complete unique positive call multiplicities "+label);
 test(f.calls.map(x=>x[0]),f.calls.map(x=>x[0]).slice().sort(),"facts","original call-name order "+label);
 need(f.calls.reduce((n,x)=>n+x[1],0)===f.call_sites,"facts","whole call-site sum "+label);
}
for(let i=0;i<F.core.length;i++){
 const f=F.core[i],old=BF.core[i],name=f.name;need(!core.has(name)&&f.ordinal===i&&old.ordinal===i&&old.name===name,"facts","unique whole original core order "+i);core.set(name,f);oldCore.set(name,old);
 checkFact(f,name);test(f.ABI,old.ABI,"facts","entire original core ABI preserved "+name);test(f.header,old.header,"facts","original full header preserved "+name);
 const wanted=changed.has(name)?{...old,body:bodies[name].candidate,instructions:old.instructions+1,calls:bodies[name].calls,call_sites:old.call_sites+1}:old;
 test(f,wanted,"facts","all full original or exact changed fact fields "+name);
 const row={name,ordinal:i,original:old.body,candidate:f.body,changed:changed.has(name),complete_equal:!changed.has(name)};
 expectedRows.push(row);bindingRows.push({name,ordinal:i,original:old.body,candidate:f.body,changed:changed.has(name),call_sites:f.call_sites,highest_ssa_slot:A.complete_core_highest_ssa_slots[name]});
 blocks+=f.blocks;instructions+=f.instructions;coreCalls+=f.call_sites;
}
need(blocks===40065&&instructions===171458,"facts","all core block and instruction sums");test(F.aggregate,{functions:3777,blocks,instructions},"facts","full current aggregate counts");
test(CO.complete_body_checks,expectedRows,"facts","every actual3777 composition body row independently bound");test(H.complete_body_checks,expectedRows,"facts","every hosted3777 body row independently bound");test(H.complete_changes,bodyProof,"facts","all hosted exact changed-body inverses");
test(CO.complete_topological_function_order,P.whole_original_topological_function_order,"facts","entire original topology order");
need(CO.complete_topological_function_order.length===3777&&new Set(CO.complete_topological_function_order).size===3777,"facts","topology exact unique population");
const topo=new Map(CO.complete_topological_function_order.map((n,i)=>[n,i])),external=L.exact_external_interfaces;
test(A.exact_external_interfaces,external,"facts","exact nine original external interfaces");test(AA.exact_external_interfaces,external,"facts","same ancestor external interfaces");
for(const f of F.core)for(const[target,n]of f.calls){need(core.has(target)||ownExternal(target),"facts","declared full call target "+f.name+" -> "+target);if(core.has(target))need(topo.get(target)<topo.get(f.name),"facts","acyclic topological call edge "+f.name+" -> "+target);}
function ownExternal(n){return Object.prototype.hasOwnProperty.call(external,n);}
test(Object.keys(A.complete_core_highest_ssa_slots).sort(),[...core.keys()].sort(),"facts","all3777 SSA slot observations");
function highestSlot(body){
const h=/^fn [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\([A-Za-z_][A-Za-z_0-9]*\)\n/.exec(body);
need(!!h,"facts","complete original typed header for slot recount");
const names=new Set();
function add(raw){if(!raw)return;for(const part of raw.split(",")){const m=/^([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*)$/.exec(part.trim());need(!!m,"facts","original complete typed declaration");names.add(m[1]);}}
add(h[1]);
for(const line of body.slice(h[0].length).split(/\r?\n/)){
 if(line.startsWith("block ")){const m=/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/.exec(line);need(!!m,"facts","complete original block declaration");add(m[1]);}
 else if(line.startsWith("  ")&&line.includes(" = ")){let lhs=line.split(" = ",1)[0].trim();if(lhs==="_")continue;if(lhs.startsWith("(")){need(lhs.endsWith(")"),"facts","complete original multi-result declaration");lhs=lhs.slice(1,-1);}add(lhs);}
}
return Math.max(0,names.size-1);
}
test(id(S[L.basis_checker_paths.ssa]),M.inputs[L.basis_checker_paths.ssa],"facts","whole original named-declaration SSA checker");
for(const[name,slot]of Object.entries(A.complete_core_highest_ssa_slots)){
if(changed.has(name)){const beforeSlot=highestSlot(bodies[name].before),afterSlot=highestSlot(bodies[name].after);test(beforeSlot,AA.complete_core_highest_ssa_slots[name],"facts","complete original body SSA recount "+name);test(afterSlot,slot,"facts","complete changed body SSA recount "+name);need(afterSlot===beforeSlot+1,"facts","only one new named declaration "+name);}
else test(slot,AA.complete_core_highest_ssa_slots[name],"facts","unchanged original body SSA observation "+name);
}
for(const[n,slot]of Object.entries(A.complete_core_highest_ssa_slots))need(Number.isSafeInteger(slot)&&slot>=0&&slot<=2047,"facts","original2047 SSA limit "+n);
const supportMap=new Map(F.support.map(x=>[x.name,x]));test([...supportMap.keys()],["rng03","owners"],"facts","complete original support order");
for(const u of F.support){need(u.functions===u.definitions.length,"facts","support function population "+u.name);test(u.complete_defined_function_order,u.definitions.map(x=>x.name),"facts","full support order "+u.name);let b=0,i=0;for(const f of u.definitions){checkFact(f,u.name+"/"+f.name);b+=f.blocks;i+=f.instructions;}need(b===u.blocks&&i===u.instructions,"facts","full support cost "+u.name);test(Object.keys(A.complete_support_highest_ssa_slots[u.name]).sort(),u.definitions.map(x=>x.name).sort(),"facts","every support SSA observation "+u.name);for(const[n,s]of Object.entries(A.complete_support_highest_ssa_slots[u.name]))need(Number.isSafeInteger(s)&&s>=0&&s<=2047,"facts","support SSA limit "+u.name+"/"+n);}
test(A.complete_support_highest_ssa_slots,AA.complete_support_highest_ssa_slots,"facts","whole support SSA maps unchanged");
test(supportMap.get("owners").source,M.Owner_source,"facts","original whole Owner support source");need(supportMap.get("owners").functions===10&&Object.keys(supportMap.get("owners").imports).length===21,"facts","Owner ten functions and21 imports");test(supportMap.get("owners").exports,["step","close"],"facts","both original Owner exports");
test(A.complete_support_import_ABIs,Object.fromEntries(F.support.map(x=>[x.name,x.imports])),"facts","all recorded support import ABI maps");
test(A.complete_support_import_ABIs,AA.complete_support_import_ABIs,"facts","all21 Owner and RNG import interfaces unchanged");
need(AC.original_functions===3727&&AC.functions===3777&&AC.added.length===50&&AC.changed.length===8&&AC.complete_body_checks.length===3727,"ancestor","complete original3727-to3777 census");
test(AC.complete_body_checks.map(x=>x.name),BF.core.slice(0,3727).map(x=>x.name),"ancestor","complete3727 original order");
for(const row of AC.complete_body_checks){test(row.candidate,oldCore.get(row.name).body,"ancestor","whole original composed body "+row.name);need(row.unchanged===!AC.changed.includes(row.name)&&row.unchanged===eq(row.original,row.candidate),"ancestor","original exact eight change decisions "+row.name);}
test(AC.added,BF.core.slice(3727).map(x=>x.name),"ancestor","all50 original added functions");
need(AC.complete63_scope_mapping.length===63&&AC.complete60_missing_resolution.length===60&&AC.complete24_existing_original_aliases.length===24,"ancestor","entire old-domain source mapping populations");
const units=Q.complete_unit_roster;need(units.length===63&&P.unit_roster.length===63&&manifest.units.length===63,"units","all63 original unit populations");
test(C.original_unit_group38,P.unit_roster[39],"units","entire old affected group38 row");
test(C.current_unit_group38,{...C.original_unit_group38,source:{bytes:C.original_unit_group38.source.bytes+168,sha256:C.current_unit_group38.source.sha256},instructions:C.original_unit_group38.instructions+2},"units","only affected unit pin/168bytes/two instructions change");
const globalExports=new Map(),unitMaps=new Map(),coreOwners=new Map();let definitions=0,imports=0,exports=0;
for(let i=0;i<units.length;i++){
 const u=units[i],wanted=i===39?C.current_unit_group38:P.unit_roster[i],e=manifest.units[i];
 test(u,wanted,"units","every complete actual unit record "+u.name);test(e,{name:u.name,path:u.path,sha256:u.source.sha256},"units","whole manifest unit entry "+u.name);
 need(u.source.bytes<=limits.source_bytes&&u.functions<=limits.functions&&u.signatures<=limits.functions&&u.blocks<=limits.blocks&&u.instructions<=limits.instructions,"units","all original emitted source capacities "+u.name);
 const support=supportMap.get(u.name),local=new Map();const wantedFacts=support?support.definitions:u.complete_defined_function_order.map(n=>core.get(n));
 need(wantedFacts.every(Boolean)&&u.functions===wantedFacts.length&&new Set(u.complete_defined_function_order).size===u.functions,"units","whole local function membership "+u.name);
 test(u.complete_defined_function_order,wantedFacts.map(x=>x.name),"units","exact local definition order "+u.name);
 for(const f of wantedFacts){local.set(f.name,f);if(!support){need(!coreOwners.has(f.name),"units","each original core function emitted exactly once "+f.name);coreOwners.set(f.name,u.name);}}
 need(wantedFacts.reduce((s,f)=>s+f.blocks,0)===u.blocks&&wantedFacts.reduce((s,f)=>s+f.instructions,0)===u.instructions&&u.signatures===u.functions+Object.keys(u.imports).length,"units","all function/block/instruction/signature costs "+u.name);
 if(!support)for(const[k,n]of Object.entries(packing))need(u[k]<=n,"units","unchanged packing "+k+" "+u.name);
 if(support){test(u.source,support.source,"units","support whole identity "+u.name);test(u.imports,support.imports,"units","support complete imports "+u.name);test(u.exports,support.exports,"units","support complete exports "+u.name);}
 for(const name of u.exports){need(local.has(name)&&!globalExports.has(name),"units","unique scoped global export "+u.name+"/"+name);globalExports.set(name,{unit:u.name,ABI:local.get(name).ABI});}
 definitions+=u.functions;imports+=Object.keys(u.imports).length;exports+=u.exports.length;unitMaps.set(u.name,local);
}
need(coreOwners.size===3777&&definitions===3805&&imports===5513&&exports===3788&&globalExports.size===3788,"units","all3805 defs3777 original core5513 imports3788 exports");
const callRows=[],dependencies={};let calls=0,cross=0;
for(const u of units){
 const local=unitMaps.get(u.name),deps=new Set();let all=0,ext=0;
 for(const[name,ABI]of Object.entries(u.imports)){const target=globalExports.get(name);need(!!target&&!local.has(name),"units","resolved original whole import "+u.name+"/"+name);test(ABI,target.ABI,"units","complete actual import ABI "+u.name+"/"+name);deps.add(target.unit);}
 for(const f of local.values())for(const[target,n]of f.calls){need(local.has(target)||Object.prototype.hasOwnProperty.call(u.imports,target),"units","whole declared scoped call "+u.name+"/"+f.name+" -> "+target);all+=n;if(!local.has(target))ext+=n;}
 dependencies[u.name]=[...deps].sort();callRows.push({name:u.name,all_calls:all,external_calls:ext});calls+=all;cross+=ext;
}
test(callRows,Q.complete_unit_call_counts,"units","every actual unit call multiplicity reconstructed");test(dependencies,Q.module_dependencies,"units","entire current module graph reconstructed");test(dependencies,P.module_dependencies,"units","entire original module graph unchanged");
need(calls===42252&&cross===38028&&cross>=32768,"units","current42252/38028 actual source call census retains old global refusal");
test(CO.complete_unit_roster,units.map((u,i)=>({name:u.name,path:u.path,source:u.source,changed:i===39})),"units","entire Python comparison roster");test(H.complete_unit_roster,CO.complete_unit_roster,"units","entire hosted comparison roster");
const expectedManifest=c.parseJSON(P.manifest_raw).value;expectedManifest.name="main3777-adam-order-v1";expectedManifest.runtime.sha256=M.source.sha256;expectedManifest.runtime.instructions=171458;expectedManifest.units[39].sha256=C.current_unit_group38.source.sha256;
test(manifest,expectedManifest,"units","only four exact original manifest value edits");
c.derived={bodyProof,complete_body_bindings:bindingRows,core_calls:coreCalls,core_blocks:blocks,core_instructions:instructions,definitions,imports,exports,calls,cross,complete_unit_call_counts:callRows,complete_module_dependencies:dependencies,complete_unit_roster:units.map((u,i)=>({ordinal:i,name:u.name,source:u.source,functions:u.functions,signatures:u.signatures,blocks:u.blocks,instructions:u.instructions,changed:i===39})),support: F.support.map(x=>({name:x.name,source:x.source,functions:x.functions,imports:Object.keys(x.imports).length,exports:x.exports}))};
return c;
}

function adamActualReviewLinks(c){
const {need,test,id,eq,raw,S,M,C,P,L,BF,sourceIndex,D,A,AA,AC,CO,H,F,Q,build,res,ctx,patch,manifest,B,E,limits,packing,ns,parent}=c;
function flags(object,yes,no,stage){for(const k of yes)need(object[k]===true,stage,"actual true "+k);for(const k of no)need(object[k]===false,stage,"actual false "+k);}
need(AA.schema==="heptatorch.main3777.complete-literal-source-admission.v1"&&AA.status==="PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"&&AA.functions===3777&&AA.blocks===40065&&AA.instructions===171456&&AA.original_ssa_slot_limit===2047,"ancestor","complete actual ancestor schema/census");
test(AA.source,M.parent_source,"ancestor","actual parent identity");test(AA.Owner_source,M.Owner_source,"ancestor","actual parent Owner");test(AA.RNG_source,L.RNG_source,"ancestor","actual RNG identity");
test(AA.complete_composition_report,id(raw["ancestor/composition.json"]),"ancestor","entire original composition pin");test(AA.complete_original_facts,id(S[parent+"/facts.json"]),"ancestor","entire immutable baseline facts pin");test(AA.complete_plan,id(S[parent+"/complete-plan.json"]),"ancestor","entire original63 plan pin");test(AA.complete_preparation_lock,id(S[parent+"/source-lock.json"]),"ancestor","entire original source-lock pin");
flags(AA,["actual_two_parent_composition_executed","all348_main_added_bodies_unchanged","all3727_main_ABIs_unchanged","published_literal_parts_equal","complete_original_body_facts_equal","original_block_checker_executed","original_ssa_slot_checker_executed","original_call_DAG_and_arity_checked","all_inputs_unchanged","Python_executed"],["old_global_prediction_accepted","HIA_VM_executed","native_executed","Torch_executed","runtime_qualified"],"ancestor");
need(AA.qualification==="HOLD"&&AA.independent_support_definitions===28&&AA.unique_global_exports===3788,"ancestor","original support census and qualification");
need(AC.schema==="heptatorch.main3727-saved6.python-source-composition.v1"&&AC.status==="PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY","ancestor","actual original full composition schema");
test(AC.source,M.parent_source,"ancestor","original composition whole");test(AC.Owner_source,M.Owner_source,"ancestor","original composition Owner");test(AC.main_source,L.parents.main.source,"ancestor","complete original3727 parent");test(AC.donor_source,L.parents.donor.source,"ancestor","complete original3439 donor");test(AC.rng_source,L.RNG_source,"ancestor","complete original RNG");
flags(AC,["whole_global_forward","whole_global_inverse","whole_coordinate_inverse","all348_main_added_bodies_unchanged","all3727_main_ABIs_unchanged"],["runtime_qualified","native_executed","HIA_VM_executed","Torch_executed"],"ancestor");
need(AC.qualification==="HOLD","ancestor","ancestor remains source only");
function sourceParts(rows,pin,label){
let offset=0;for(let i=0;i<rows.length;i++){const row=rows[i];need(row.ordinal===i&&row.offset===offset&&row.bytes>0,"source-parts","ordered declared source range "+label+"/"+i);test(M.inputs[row.path],{bytes:row.bytes,sha256:row.sha256},"source-parts","every actual source part custody binding "+label+"/"+i);offset+=row.bytes;}
need(offset===pin.bytes,"source-parts","complete source declared EOF "+label);
}
sourceParts(L.source_parts.parts,M.parent_source,"parent3777");sourceParts(L.parents.main.parts,L.parents.main.source,"main3727");sourceParts(L.parents.donor.parts,L.parents.donor.source,"donor3439");
test(sourceIndex.parts,C.complete_expected_source_parts,"source-parts","all five exact published successor parts");sourceParts(sourceIndex.parts,M.source,"Adam3777");
need(sourceIndex.functions===3777&&sourceIndex.unchanged_functions===3775&&sourceIndex.whole_runtime_inverse===true&&sourceIndex.whole_unit_inverse===true,"source-parts","entire exact successor declaration");
test(sourceIndex.source,M.source,"source-parts","current source index");test(sourceIndex.parent_source,M.parent_source,"source-parts","current original parent index");
need(A.schema==="heptatorch.main3777-adam-order.complete-source-admission.v1"&&A.status==="PASS_COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_ADMISSION_ONLY"&&A.functions===3777&&A.blocks===40065&&A.instructions===171458,"admission","actual complete successor admission");
test(A.source,M.source,"admission","actual successor source");test(A.parent_source,M.parent_source,"admission","actual successor parent");test(A.Owner_source,M.Owner_source,"admission","actual unchanged Owner");test(A.RNG_source,L.RNG_source,"admission","actual unchanged RNG");
test(A.source_contract,M.source_contract.identity,"admission","fixed complete source contract");test(A.source_index,id(S[ns+"/source-index.json"]),"admission","full exact published source index");test(A.complete_original_plan,id(S[parent+"/complete-plan.json"]),"admission","original complete63 plan bound");
const links={complete_ancestor_admission:"ancestor/source-admission.json",complete_ancestor_composition:"ancestor/composition.json",complete_focused_patch_report:"focused-patch.json",complete_composition_report:"source/composition.json",complete_partition_report:"source/partition.json",complete_frozen_facts:"source/facts.json",complete_hosted_composition_report:"source/reference-composition.json"};
for(const[k,path]of Object.entries(links))test(A[k],id(raw[path]),"admission","whole actual link "+path);
flags(A,["original_ancestor_prepare_executed","original_patch_checker_executed","all3775_unmodified_bodies_equal","all3777_ABIs_unchanged","published_literal_parts_equal","complete_original_body_facts_equal","original_block_checker_executed","original_ssa_slot_checker_executed","original_call_DAG_and_arity_checked","all63_original_source_checks_executed","all_inputs_unchanged","Python_executed"],["HIA_VM_executed","compiler_executed","linker_executed","native_executed","Torch_executed","runtime_qualified","old_global_prediction_accepted","actual_ELF_relocation_rows_received"],"admission");
need(A.original_ssa_slot_limit===2047&&A.qualification==="HOLD"&&A.actual_new_native_image===null&&A.actual_original_patch_controls===4&&A.unchanged_complete_unit_count===62&&A.complete_source_call_sites===42252&&A.predicted_external_source_call_sites===38028&&A.independent_support_definitions===28&&A.unique_global_exports===3788,"admission","all limits/counts and no transferred native qualification");
need(CO.schema==="heptatorch.main3777-adam-order.python-composition.v1"&&CO.status==="PASS_EXACT_TWO_BODY_CPYTHON_COMPOSITION_ONLY"&&CO.functions===3777&&CO.unchanged_functions===3775,"composition","complete actual CPython two-body scope");
test(CO.source,M.source,"composition","complete current source");test(CO.parent_source,M.parent_source,"composition","entire original parent");test(CO.changed_functions,M.changed_functions,"composition","all exact changed functions");test(CO.complete_hosted_composition_report,id(raw["source/reference-composition.json"]),"composition","whole existing independent composition proof");
flags(CO,["whole_runtime_global_inverse","whole_runtime_coordinate_inverse","whole_unit_global_inverse","whole_unit_coordinate_inverse","complete_original_ABIs_unchanged","complete_original_order_unchanged","complete_original_topological_order_unchanged","Python_executed"],["native_executed","Torch_executed"],"composition");
need(CO.qualification==="HOLD","composition","no inherited runtime pass");
const oldMap=new Map(BF.core.map(x=>[x.name,x])),headerBytes=M.parent_source.bytes-BF.core.reduce((s,f)=>s+f.body.bytes,0);
need(headerBytes===51&&M.source.bytes-F.core.reduce((s,f)=>s+f.body.bytes,0)===headerBytes,"composition","unchanged whole aggregate prefix byte extent");
function ledger(rows,order,initial,final,prefix,label){
need(rows.length===2,"composition","exact two complete transactions "+label);let previous=initial,delta=0;
for(let i=0;i<2;i++){
const row=rows[i],name=M.changed_functions[i],old=oldMap.get(name),updated=F.core.find(x=>x.name===name),at=order.indexOf(name);
need(at>=0&&row.name===name,"composition","exact transaction name "+label+"/"+i);
test(row.before,old.body,"composition","complete transaction original "+label+"/"+name);test(row.after,updated.body,"composition","complete transaction successor "+label+"/"+name);test(row.whole_before,previous,"composition","whole transaction chain "+label+"/"+name);
const expectedOffset=prefix+order.slice(0,at).reduce((s,n)=>s+oldMap.get(n).body.bytes,0)+delta;
need(row.offset===expectedOffset&&row.whole_after.bytes===row.whole_before.bytes+updated.body.bytes-old.body.bytes&&/^[0-9a-f]{64}$/.test(row.whole_after.sha256),"composition","exact original-body-coordinate range "+label+"/"+name);
delta+=updated.body.bytes-old.body.bytes;previous=row.whole_after;
}
test(previous,final,"composition","whole final transaction identity "+label);
}
ledger(CO.complete_runtime_edits,BF.core.map(x=>x.name),M.parent_source,M.source,headerBytes,"runtime");
const oldUnit=C.original_unit_group38,unitPrefix=oldUnit.source.bytes-oldUnit.complete_defined_function_order.reduce((s,n)=>s+oldMap.get(n).body.bytes,0);
need(unitPrefix===14872&&C.current_unit_group38.source.bytes-C.current_unit_group38.complete_defined_function_order.reduce((s,n)=>s+F.core.find(x=>x.name===n).body.bytes,0)===unitPrefix,"composition","unchanged complete unit header/import byte extent");
ledger(CO.complete_unit38_edits,oldUnit.complete_defined_function_order,oldUnit.source,C.current_unit_group38.source,unitPrefix,"group38");
need(H.status==="PASS_EXACT_TWO_BODY_COMPOSITION_AND_FULL_SOURCE_GRAPH_ONLY"&&H.functions===3777&&H.unchanged_functions===3775&&H.blocks===40065&&H.instructions===171458&&H.core_call_sites_before===42145&&H.core_call_sites_after===42147&&H.complete_module_call_sites===42252&&H.predicted_external_call_sites===38028&&H.original_unit_count===63&&H.changed_unit_count===1&&H.unchanged_unit_count===62,"composition","entire hosted source census");
test(H.source,M.source,"composition","hosted current source");test(H.parent,M.parent_source,"composition","hosted original source");test(H.Owner_source,M.Owner_source,"composition","hosted unchanged Owner");
flags(H,["whole_runtime_inverse","whole_unit_inverse","whole_original_topological_order_equal","original_limits_unchanged"],["old_strict_32768_prediction_accepted","Python_executed","HIA_VM_executed","compiler_executed","linker_executed","native_executed","Torch_executed"],"composition");
need(H.same_reference_cases===16&&H.same_reference_cycles===128&&H.same_reference_snapshots===3104&&H.qualification==="HOLD_ACTUAL_NEW_SOURCE_BUILD_AND_ADAM16_REQUIRED","composition","fixed16 reference remains a future runtime gate");
for(const[role,r]of[["actual partition",Q],["actual independent build",build]]){
need(r.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&r.source_sha256===M.source.sha256&&r.functions===3777&&r.blocks===40065&&r.instructions===171458&&r.units_planned===63&&r.complete_core_bodies_matched===3777&&r.global_exports===3788,"check-only","complete source checker actual counts "+role);
test(r.module_dependencies,P.module_dependencies,"check-only","full original module DAG "+role);
}
flags(Q,["all_frozen_unit_identities_and_ABIs_reparsed","original_fixed_groups_unchanged"],["original_global_prediction_accepted","compiler_executed","runtime_executed","actual_ELF_relocation_rows_received"],"check-only");
need(Q.unchanged_unit_count===62&&Q.changed_unit_count===1&&Q.complete_source_call_sites===42252&&Q.predicted_external_source_call_sites===38028&&Q.original_strict_threshold===32768&&Q.actual_native_image===null&&Q.qualification==="HOLD","check-only","exact source-level rejected old32768 prediction and empty image");
test(build.processes,[],"check-only","no compiler or linker child");test(build.units,[],"check-only","no actual object build");
flags(build,["all_inputs_unchanged"],["objects_reused","historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete"],"check-only");
need(!Object.prototype.hasOwnProperty.call(build,"native_sha256"),"check-only","no inherited runtime native hash");
test(build.manifest_sha256,id(raw["source/manifest.json"]).sha256,"check-only","whole independent manifest pin");
const builderRaw=S[parent+"/build_portable.py"],compiler=/^COMPILER = "([0-9a-f]{64})"$/m.exec(builderRaw),linker=/^LINKER = "([0-9a-f]{64})"$/m.exec(builderRaw);
need(!!compiler&&!!linker,"check-only","full original builder literal source provenance");test(build.compiler_sha256,compiler[1],"check-only","original recorded compiler pin not execution");test(build.linker_sha256,linker[1],"check-only","original recorded linker pin not execution");
const builderPaths=Object.keys(build.inputs),builderPath=builderPaths.find(x=>x.endsWith("/"+parent+"/build_portable.py")),manifestPath=builderPaths.find(x=>x.endsWith("/source/manifest.json"));
need(!!builderPath&&!!manifestPath,"check-only","actual complete checker input root paths");
const root=manifestPath.slice(0,-"manifest.json".length),expectedInputs={[builderPath]:id(builderRaw),[manifestPath]:id(raw["source/manifest.json"]),[root+"runtime.hepta"]:M.source};
for(const unit of Q.complete_unit_roster)expectedInputs[root+unit.path]=unit.source;
test(build.inputs,expectedInputs,"check-only","all66 whole original check-only inputs and exact observed paths");
const wholeReports=["ancestor/composition.json","ancestor/source-admission.json","focused-patch.json","source/composition.json","source/source-admission.json","source/partition.json","source/manifest.json","source/facts.json","source/reference-composition.json","independent/build.json","independent/manifest.json"];
test(res.complete_reports,Object.fromEntries(wholeReports.map(p=>[p,id(raw[p])])),"result","entire11 original referenced report identities");
const indexNames=["ancestor/composition.json","ancestor/source-admission.json","source/composition.json","source/source-admission.json","source/partition.json"],sidecars=[];
for(const name of indexNames){
const bytes=c.U.utf8(raw[name]),idx=D[name+".parts.json"],basename=name.split("/").at(-1);need(idx.schema==="heptatorch.main3727-saved6.complete-report-parts.v1"&&idx.whole_path===basename&&idx.maximum_part_bytes===900000&&idx.full_report_preserved===true,"parts","original complete report sidecar "+name);test(idx.whole,id(bytes),"parts","whole report identity "+name);
let offset=0;for(let i=0;i<idx.parts.length;i++){
const row=idx.parts[i],piece=bytes.subarray(offset,offset+row.bytes);
need(row.ordinal===i&&row.offset===offset&&row.path===basename+".part-"+String(i).padStart(3,"0")+".json"&&row.bytes>0&&row.bytes<=900000&&piece.length===row.bytes,"parts","contiguous original sidecar range "+name+"/"+i);
test(id(piece),{bytes:row.bytes,sha256:row.sha256},"parts","whole original sidecar piece SHA "+name+"/"+i);offset+=row.bytes;
}
need(offset===bytes.length,"parts","entire original sidecar EOF "+name);sidecars.push({path:name+".parts.json",identity:id(raw[name+".parts.json"]),parts:idx.parts.length,whole:idx.whole});
}
test(AA.complete_composition_parts,D["ancestor/composition.json.parts.json"],"parts","whole ancestor embedded parts index");test(A.complete_composition_parts,D["source/composition.json.parts.json"],"parts","whole successor embedded composition index");test(A.complete_partition_parts,D["source/partition.json.parts.json"],"parts","whole successor embedded partition index");
test(res.complete_report_part_indexes,Object.fromEntries(indexNames.map(p=>[p,id(raw[p+".parts.json"])])),"parts","all five final sidecar references");
need(res.schema==="heptatorch.main3777-adam-order.python-source-preflight.result.v1"&&res.status==="PASS_COMPLETE_MAIN3777_ADAM_ORDER_PYTHON_SOURCE_PREFLIGHT_ONLY"&&res.complete_fixed_inputs===185&&res.original_fixed_input_count===99&&res.functions===3777&&res.complete_source_call_sites===42252&&res.predicted_external_source_call_sites===38028,"result","actual final full source preflight counts");
test(res.source,M.source,"result","final current source");test(res.parent_source,M.parent_source,"result","final original parent");test(res.Owner_source,M.Owner_source,"result","final unchanged Owner");test(res.source_publication,M.source_publication,"result","exact published successor source origin");
flags(res,["all_inputs_unchanged","original_ancestor_prepare_executed","original_four_patch_controls_executed","original_check_only_builder_executed"],["old_global_prediction_accepted","HIA_VM_executed","compiler_executed","linker_executed","native_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete"],"result");
need(res.qualification==="HOLD","result","runtime qualifications remain HOLD");
const expectedUnits=Q.complete_unit_roster.map((u,i)=>({name:u.name,source:u.source,complete_three_way_equal:true,unchanged_from_parent:i!==39}));
test(res.units,expectedUnits,"result","all63 reported frozen/prepared/independent whole-source comparisons");
for(let i=0;i<Q.complete_unit_roster.length;i++){const u=Q.complete_unit_roster[i];test(M.inputs[ns+"/"+u.path],u.source,"result","current immutable unit actual custody "+u.name);test(M.inputs[parent+"/"+u.path],P.unit_roster[i].source,"result","original unit actual custody "+u.name);}
const outputNames=["source/aggregate.hepta","source/runtime.hepta","independent/runtime.hepta"];test(res.complete_source_outputs.map(x=>x.path),outputNames,"result","all three actual whole source output paths");
for(const row of res.complete_source_outputs){test(row.identity,M.source,"result","full actual recorded source output SHA "+row.path);c.physical(row.physical,M.source,"result",row.path);}
need(ctx.schema==="heptatorch.main3777-adam-order.source-preflight.workflow-context.v1"&&ctx.result_exists===true&&ctx.native_executed===false&&ctx.qualification==="HOLD","result","original export context and actual result presence");test(ctx.source_publication,M.source_publication,"result","same frozen source export origin");
return{schema:"heptatorch.main3777-adam-order.actual-source-semantic-admission.v1",status:"PASS_COMPLETE_ACTUAL_ADAM_ORDER_CPYTHON_SOURCE_PREFLIGHT_ONLY",tuple:{run:50467371758,job:155720445999,attempt:1,head:"2c5eaa3896d196dfab99487bf7d9fb116ec9c217"},source:M.source,parent_source:M.parent_source,Owner_source:M.Owner_source,source_publication:M.source_publication,complete_report_identities:c.actualPins,complete_static_source_identities:c.staticPins,original_export_missing:c.T.original_missing,source_semantic_admission:true,native_executed_by_this_review:false,Python_executed_by_this_review:false,original_actual_CPython_source_preflight_executed:true,HIA_VM_executed:false,Torch_executed:false,compiler_or_linker_children:0,actual_new_native_image:null,runtime_qualification:false,numerical_qualification:false,qualification:"HOLD_NEW_NATIVE_BUILD_AND_ADAM16",original_limits:limits,original_packing_limits:packing,actual_input_count:185,actual_input_bytes:82843097,unchanged_original_input_count:99,actual_patch_controls:patch.negative_controls,actual_source_units:63,actual_changed_units:1,actual_unchanged_units:62,derived:c.derived,actual_runtime_and_unit_edit_records:{runtime:CO.complete_runtime_edits,group38:CO.complete_unit38_edits},complete_sidecar_checks:sidecars,actual_source_output_records:res.complete_source_outputs,checks:c.getChecks(),checks_by_stage:c.counts,scope:"Complete original20 JSON reports are received, hashed and independently cross-checked against all185 recorded input identities/physical custody, fixed source contracts, whole original facts, two body edits, all3777 facts/ABIs/calls,63 unit records, five sidecars and actual source-only results. This review does not re-read82MB runner inputs or12MB aggregate bytes, download the ZIP, recreate compiler processes, or grant native/Adam numerical qualification."};
}
function reviewCompleteAdamActual(input,U,parseJSON){return adamActualReviewLinks(adamActualReviewFacts(adamActualReviewContext(input,U,parseJSON)));}
