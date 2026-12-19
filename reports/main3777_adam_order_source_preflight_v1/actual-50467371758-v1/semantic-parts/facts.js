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