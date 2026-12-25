return async function reviewPureShrinkSource(IO,H,PACK) {
 let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error(m);};
 const canon=v=>v===null||typeof v!=="object"?v:Array.isArray(v)?v.map(canon):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),id2=p=>({bytes:p.bytes,sha256:p.sha256});
 const memo=new Map(),hash=b=>{if(!memo.has(b))memo.set(b,H.identity(b));return memo.get(b);};
 const bodies=new Map(),facts=new Map();
 function record(p,b){need(typeof b==="string"&&same(hash(b),id3(p)),"whole three-identity input "+p.path);const key=p.path+"@"+p.blob_sha;need(!bodies.has(key)||bodies.get(key)===b,"immutable full repeated input");bodies.set(key,b);facts.set(key,p);return b;}
 async function read(p){const key=p.path+"@"+p.blob_sha;if(bodies.has(key)){need(same(hash(bodies.get(key)),id3(p)),"complete repeated descriptor");return bodies.get(key);}return record(p,await IO.read(p));}
 const inputRaw=await read(PACK.input),I=JSON.parse(inputRaw),D=JSON.parse(await read(I.derivation)),code=await read(I.program);
 const PI=JSON.parse(await read(I.parent_input)),PD=JSON.parse(await read(D.parent_derivation));
 for(let at=0;at<I.files.length;at+=8){const ps=I.files.slice(at,at+8),rs=await Promise.allSettled(ps.map(p=>IO.read(p)));for(let j=0;j<ps.length;j++){need(rs[j].status==="fulfilled","whole declared runtime input "+ps[j].path);if(rs[j].status!=="fulfilled")throw rs[j].reason;record(ps[j],rs[j].value);}}
 const byPath=new Map(I.files.map(p=>[p.path,p]));
 function fixed(p){need(same(byPath.get(p.path),p),"fixed complete runtime descriptor "+p.path);const b=bodies.get(p.path+"@"+p.blob_sha);need(typeof b==="string"&&same(hash(b),id3(p)),"fixed whole bytes "+p.path);return b;}
 need(I.schema==="heptatorch.main-f32-current86.pure-shrink.input.v1"&&I.profile===D.profile,"independent pure/Shrink SOURCE schema");
 need(I.file_count===PACK.expected_runtime.files&&I.files.length===I.file_count&&byPath.size===I.file_count&&I.python_files===PACK.expected_runtime.python_files&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files&&I.full_file_bytes===PACK.expected_runtime.full_file_bytes&&I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes,"exact entire runtime census");
 need(PI.file_count===618&&PI.python_files===80&&PI.full_file_bytes===84047680,"complete final Gather618 parent");
 for(const p of PI.files)need(same(byPath.get(p.path),p),"every complete original Gather runtime input preserved");
 for(const k of ["program","parent_program","parent_input","parent_ready"])need(same(I[k],D[k]),"fixed producer and Gather binding "+k);
 need(same(PI.program,D.parent_program)&&same(PI.derivation,D.parent_derivation)&&same(PD.source82_after,D.source82_before)&&same(PD.after_runtime,D.before_runtime)&&same(PD.after_counts,D.before_counts)&&same(PD.client14,D.client14),"whole actual Gather parent endpoints");
 for(const[a,b]of [["source_runtime","after_runtime"],["source_counts","after_counts"],["source82","source82_after"],["client14","client14"],["original14_limits","original14_limits"]])need(same(I[a],D[b]),"whole input candidate mapping "+a);
 const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
 need(same(I.original14_limits,PI.original14_limits)&&same(I.original14_limits,limits),"all original fourteen exact limits");
 const CI=JSON.parse(fixed(D.function_component.input)),CD=JSON.parse(fixed(D.function_component.derivation)),componentCode=fixed(D.function_component.program);
 need(same(CI.program,D.function_component.program)&&same(CI.derivation,D.function_component.derivation)&&same(CD.program,CI.program)&&CI.files.length===63,"whole frozen component63 endpoints");
 for(const p of CI.files)need(same(byPath.get(p.path),p),"all frozen component inputs retained");
 const helperRaw=fixed(CI.review_helpers),A=Function(helperRaw+";return {exactJSON,exactCanonical,createPureShrinkModel,createPureShrinkScopeAudit,auditPureShrinkTyped};")();
 const equal=(a,b)=>A.exactCanonical(a)===A.exactCanonical(b),M=A.createPureShrinkModel(need),trace=A.createPureShrinkScopeAudit(M,need);
 const foundationRaw=await read(PACK.foundation),F=Function(foundationRaw+";return {parseCompleteHIA,completePythonDefinitions};")();
 const metadata=suffix=>{const rows=CI.original_metadata.filter(p=>p.path.endsWith(suffix));need(rows.length===1,"unique original metadata");return rows[0];};
 const role=name=>{const rows=CI.original_materials.filter(r=>r.role===name);need(rows.length===1,"unique original role");return rows[0].pin;};
 const endpoint=(variant,name,kind)=>{const rows=CI.original_endpoints.filter(r=>r.variant===variant&&r.name===name&&r.kind===kind);need(rows.length===1,"unique original endpoint");return rows[0].pin;};
 const exact=p=>A.exactJSON(fixed(p)),SI=exact(metadata("unit16_shrink_r46_v1/SOURCE_INDEX.json")),PI0=exact(metadata("pure_shared_forward_r46_v1/SOURCE_INDEX.json")),SV=SI.variants["unit16-shrink"],PV=PI0.variants.pure;
 const TARGETS=CI.functions.map(r=>r.name),HELPER=TARGETS[0],SHRINK=TARGETS[1],OTHER=TARGETS.slice(2);
 need(same(TARGETS,["capacity_f32_elu_celu_gelu_forward_r46_v1","native_f32_shrink","native_gelu_onednn_forward","native_gelu_onednn_minimax_coefficient","native_rrelu_rng_refresh"]),"exact five targets");
 need(same(Object.keys(SV.changed).sort(),[HELPER,SHRINK].sort())&&same(Object.keys(PV.changed).sort(),[HELPER,...OTHER].sort())&&same(SV.added,{})&&same(PV.added,{})&&same(SV.removed_imports,{})&&same(PV.removed_imports,{})&&same(SI.limits,limits)&&same(PI0.limits,limits),"unchanged original transform populations and all limits");
 const capsules={};
 for(const[name,index,V,count]of [["unit16-shrink",SI,SV,21],["pure",PI0,PV,43]]){
  const cap=D.original_capsules[name],local={};for(const[path,p]of Object.entries(cap.files)){need(path===p.path&&path.startsWith(cap.prefix),"complete original capsule path");local[path.slice(cap.prefix.length)]=fixed(p);}
  const lock=A.exactJSON(local["LOCK.json"]);need(cap.lock_file_count===count&&Object.keys(lock.files).length===count&&same(Object.keys(local).sort(),[...Object.keys(lock.files),"LOCK.json"].sort()),"full original capsule inventory including unchanged unused historical material");
  for(const[rel,p]of Object.entries(lock.files))need(p.mode===420&&same(id2(hash(local[rel])),id2(p)),"whole original LOCK byte identity and declared0644 mode "+rel);
  need(local["SOURCE_INDEX.json"]===fixed(cap.index)&&local["LOCK.json"]===fixed(cap.lock),"complete original index/LOCK binding");
  const history=A.exactJSON(local["HISTORY.json"]);need(history.records.length===D.history_records[name]&&local["HISTORY.json"]===fixed(D.history_files[name].history)&&local["PROVENANCE.json"]===fixed(D.history_files[name].provenance),"all original history records and full provenance retained");
  need(index.behavior_qualified===false&&index.cumulative_capacity_blocker_closed===false&&V.behavior_qualified===false,"original independent capacity evidence never becomes behavior qualification");
  for(const[fn,row]of Object.entries(V.changed))for(const kind of ["before","after"]){const p=endpoint(name,fn,kind);need(p.path===cap.prefix+row[kind].path&&fixed(p)===local[row[kind].path]&&same(id2(p),id2(row[kind])),"all exact original complete endpoint bindings");}
  capsules[name]={local,cap,index,V};
 }
 const SOURCE="tools/current_runtime/source/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json";
 async function carrier(pin,expected,label){const v=JSON.parse(await read(pin));need(v.schema==="heptatorch.whole-utf8-parts.v1"&&v.encoding==="UTF-8"&&same(v.original,expected)&&v.parts.length===v.part_count&&v.whole_bytes===expected.bytes,"whole current source carrier "+label);let result="",offset=0;for(let j=0;j<v.parts.length;j++){const r=v.parts[j];need(r.ordinal===j&&r.byte_offset===offset&&r.pin.bytes<=700000,"full bounded carrier part");const b=await read(r.pin);need(b.length===r.pin.bytes,"actual ASCII byte boundary");result+=b;offset+=r.pin.bytes;}need(offset===expected.bytes&&same(hash(result),expected),"entire source carrier bytes "+label);return result;}
 need(same(D.parent_runtime_carrier,PD.published_after_runtime_carrier),"final Gather carrier binding");
 const parentRuntime=await carrier(D.parent_runtime_carrier,D.before_runtime,"Gather");
 const recoveryPin=PI.files.find(p=>p.path==="continuation/main_f32_actual_source_recovery_v1/input.json");need(!!recoveryPin,"complete recovery input");
 const RI=JSON.parse(fixed(recoveryPin)),EX=A.exactJSON(fixed(RI.history.export_manifest));
 function bodyByIdentity(pin,name,domain){
  const ps=PI.files.filter(p=>p.blob_sha===pin.blob_sha);
  if(ps.length){need(ps.every(p=>same(id3(p),id3(pin))),"complete direct physical locator");return fixed(ps[0]);}
  const row=EX.domains[domain][name];need(row&&same(id3(row.original),pin),"complete split source domain and identity");
  let result="",offset=0;for(const part of row.parts){const p=RI.parts[part.blob_sha];need(p&&part.offset===offset&&same(id3(p),id3(part)),"complete original part ordering/identity");result+=fixed(p);offset+=part.bytes;}
  need(offset===pin.bytes&&same(hash(result),pin),"all original split bytes recovered");return result;
 }
 const before={},clients={};
 for(const[n,p]of Object.entries(D.source82_before)){before[n]=n===RUNTIME?parentRuntime:bodyByIdentity(p,n,"parent82");need(same(hash(before[n]),p),"every complete current source82 file "+n);}
 for(const[n,p]of Object.entries(D.client14)){clients[n]=bodyByIdentity(p,n,"client14");need(same(hash(clients[n]),p),"every separate complete current client14 file "+n);}
 need(Object.keys(before).length===82&&Object.keys(clients).length===14,"complete separate source82/client14 domains");
 for(const row of PD.after_files)need(fixed(row.pin)===before[row.source_path],"whole direct-parent after file");
 const old=F.parseCompleteHIA(before[RUNTIME]),targetBefore={},targetAfter={};
 for(const f of CI.functions){targetBefore[f.name]=fixed(f.before);targetAfter[f.name]=fixed(f.after);need(old.definitions[f.name]===targetBefore[f.name],"whole actual Gather target preimage");}

 const originalPure=exact(role("pure/effect_proof")),pureResults={};
 for(const name of [HELPER,...OTHER]){const r=M.transformFunction(targetBefore[name]);need(r.after===fixed(endpoint("pure",name,"after")),"entire original pure transform endpoint");need(equal(r.proof,originalPure[name]),"whole original pure effect proof");pureResults[name]=r;}
 const shrinkHelper=fixed(endpoint("unit16-shrink",HELPER,"after")),shrinkEntry=fixed(endpoint("unit16-shrink",SHRINK,"after"));
 const originalShrink=exact(role("unit16-shrink/effect_proof")),replayedShrink=M.verifyShrink(targetBefore[HELPER],targetBefore[SHRINK],shrinkHelper,shrinkEntry);
 need(equal(replayedShrink,originalShrink),"entire original Shrink effect proof");
 need(fixed(role("unit16-shrink/symbolic")).startsWith(fixed(role("pure/transform"))),"original whole pure symbolic model prefix in Shrink");
 function block(text,name){const r=M.splitFunction(text).rows.filter(x=>x.name===name);need(r.length===1,"unique complete overlap block");return r[0].lines.join("\n")+"\n";}
 const oldBlock=block(targetBefore[HELPER],"cap_gelu_convert"),newBlock=block(pureResults[HELPER].after,"cap_gelu_convert");
 const once=(raw,a,b,label)=>{need(a&&raw.split(a).length===2,"unique complete forward/inverse "+label);return raw.replace(a,b);};
 need(once(targetBefore[HELPER],oldBlock,newBlock,"pure helper block")===pureResults[HELPER].after,"pure helper contains only the one original block change");
 const removed="  gelu_convert_alpha:u64 = bit.or(gelu_convert_raw,gelu_convert_zero)\n";
 need(oldBlock.split(removed).length===2&&newBlock===oldBlock.replace(removed,"").replace(",gelu_convert_alpha,gelu_convert_zero)\n",",gelu_convert_raw,gelu_convert_zero)\n"),"exact pure bit-or identity and jump projection");
 need(pureResults[HELPER].changes.length===2&&pureResults[HELPER].changes.every(x=>x.block==="cap_gelu_convert"),"only the original two pure overlap edits");
 const combined=once(shrinkHelper,oldBlock,newBlock,"pure through complete Shrink extension");
 need(combined===targetAfter[HELPER]&&once(combined,newBlock,oldBlock,"shared helper inverse")===shrinkHelper,"whole shared helper and whole inverse");
 const pureOnShrink=M.verifyPair(shrinkHelper,combined),combinedShrink=M.verifyShrink(targetBefore[HELPER],targetBefore[SHRINK],combined,shrinkEntry);
 need(equal(pureOnShrink,exact(CI.composed_proofs.ComposedPureProofRaw))&&equal(combinedShrink,exact(CI.composed_proofs.ComposedShrinkProofRaw)),"both complete composed effect records");
 need(equal({...combinedShrink,complete_helper_after:shrinkHelper},originalShrink),"all original Shrink proof fields preserved under the explicit complete-helper projection");
 const oldRows=M.splitFunction(targetBefore[HELPER]),extRows=M.splitFunction(shrinkHelper),pureRows=M.splitFunction(pureResults[HELPER].after),oldMap=new Map(oldRows.rows.map(r=>[r.name,r])),pureMap=new Map(pureRows.rows.map(r=>[r.name,r]));
 const changedOld=[],added=[];for(const r of extRows.rows){if(!oldMap.has(r.name))added.push(r.name);else if(!equal(r,oldMap.get(r.name)))changedOld.push(r.name);}
 need(same(changedOld,["cap_layout","cap_element"])&&same(added,["cap_normal_layout","cap_shrink_layout","cap_normal_math","cap_shrink_math","cap_store"]),"whole original Shrink kind67/68 layout/math expansion retained");
 const opposite=extRows.header+"\n"+extRows.rows.map(r=>{const q=oldMap.has(r.name)&&!changedOld.includes(r.name)?pureMap.get(r.name):r;need(!!q,"opposite composition whole block");return q.lines.join("\n")+"\n";}).join("")+"end\n";
 need(opposite===combined,"independent entire opposite composition order");
 const oppositeProof=M.verifyShrink(pureResults[HELPER].after,targetBefore[SHRINK],opposite,shrinkEntry);
 need(equal(oppositeProof,exact(CI.composed_proofs.ReverseOrderProofRaw)),"complete opposite-order Shrink effect proof");
 const effectPopulation={pure_blocks:Object.values(originalPure).reduce((s,v)=>s+Object.keys(v.blocks).length,0),shrink_old_family_blocks:Object.values(originalShrink.existing_three_family_block_proofs).reduce((s,v)=>s+Object.keys(v).length,0),shrink_kind_checkpoints:Object.values(originalShrink.shrink_two_kind_block_proofs).reduce((s,v)=>s+Object.keys(v).length,0),combined_pure_blocks:Object.keys(pureOnShrink.blocks).length,new_helper_blocks:originalShrink.all_new_helper_blocks_covered.length};
 need(same(effectPopulation,{pure_blocks:22,shrink_old_family_blocks:42,shrink_kind_checkpoints:18,combined_pure_blocks:19,new_helper_blocks:19}),"exact original and composed effect populations");
 const originalScopeShrink=exact(role("unit16-shrink/scope")),originalScopePure=exact(role("pure/scope")),scopeExpected={...originalScopeShrink.functions,...originalScopePure.validation_functions};
 for(const[name,row]of Object.entries(originalScopePure.functions)){if(scopeExpected[name])need(equal(scopeExpected[name],row.whole),"overlapping original scope pins");scopeExpected[name]=row.whole;}
 need(Object.keys(scopeExpected).length===34,"all34 original scope functions");
 const originalCarrierDefinitions={},originalCarrierOwners={},originalCarrierRecords=[];
 for(const row of CI.source_units){
  const body=row.physical.map(fixed).join("");need(same(hash(body),row.identity),"entire original selected scope carrier");
  const parsed=F.parseCompleteHIA(body,true);originalCarrierRecords.push({name:row.name,identity:hash(body),counts:parsed.stats});
  for(const name of parsed.order){need(!Object.hasOwn(originalCarrierDefinitions,name),"unique original selected carrier function");originalCarrierDefinitions[name]=parsed.definitions[name];originalCarrierOwners[name]=row.name;}
 }
 need(originalCarrierRecords.length===5,"all five original whole scope carriers");
 for(const p of CI.guards){const name=p.path.split("/").at(-1).slice(0,-6),body=fixed(p);if(Object.hasOwn(originalCarrierDefinitions,name))need(originalCarrierDefinitions[name]===body,"complete original guard aliases");originalCarrierDefinitions[name]=body;}
 for(const[name,p]of Object.entries(scopeExpected))need(old.definitions[name]===originalCarrierDefinitions[name]&&same(id2(hash(old.definitions[name])),p),"whole current34 scope functions match original complete carriers and original pins");
 const scopeTraceRows={};
 for(const[target,caller]of Object.entries({native_f32_shrink:"native_parameterized_threshold_unary",native_parameterized_elu:"softplus_previous_parameterized_unary",native_f32_celu:"gelu_previous_parameterized_unary",native_f32_gelu:"rrelu_previous_parameterized_unary"})){
  const paths=trace.traces(old.definitions[caller],target,true);need(equal(paths,originalScopeShrink.paths[target].all_success_paths),"all original successful valid_f32 entry paths");
  if(target===SHRINK)need(equal([...new Set(paths.map(p=>p.arguments[2][1]))].sort(),[0n,1n]),"original Shrink public kinds0/1");
  scopeTraceRows[target]={caller,complete_success_paths:paths.length};
 }
 for(const[name,kind]of [["native_parameterized_elu",66n],["native_f32_celu",79n],["native_f32_gelu",80n]]){
  const paths=trace.traces(old.definitions[name],HELPER,false);need(paths.every(p=>equal(p.arguments.at(-1),["u64",kind]))&&equal(paths,originalScopeShrink.paths[name].helper_paths),"original guarded helper kind and whole paths");
  scopeTraceRows[name].complete_helper_paths=paths.length;scopeTraceRows[name].helper_kind=Number(kind);
 }
 const after={...before};need(same(D.changed_functions.map(r=>r.name),TARGETS),"exact five source replacements");
 for(const row of D.changed_functions){const b=targetBefore[row.name],a=targetAfter[row.name];need(same(hash(b),row.before)&&same(hash(a),row.after)&&same(row.component_before,CI.functions.find(f=>f.name===row.name).before)&&same(row.component_after,CI.functions.find(f=>f.name===row.name).after),"complete fixed five endpoints");
  after[RUNTIME]=once(after[RUNTIME],b,a,"aggregate "+row.name);after[row.source_path]=once(after[row.source_path],b,a,"unit "+row.name);}
 const manifest=JSON.parse(before[MANIFEST]);manifest.name+=D.manifest_name_suffix;for(const k of ["functions","blocks","instructions"])manifest.runtime[k]=D.after_counts[k];manifest.runtime.sha256=hash(after[RUNTIME]).sha256;for(const u of manifest.units)u.sha256=hash(after[SOURCE+u.path]).sha256;after[MANIFEST]=JSON.stringify(canon(manifest),null,2)+"\n";
 for(const[n,b]of Object.entries(after))need(same(hash(b),D.source82_after[n]),"every complete projected source file "+n);
 for(const row of D.after_files)need(fixed(row.pin)===after[row.source_path],"whole fixed after manifest/unit file");
 need(same(hash(after[RUNTIME]),D.after_runtime)&&same(Object.keys(before).filter(n=>before[n]!==after[n]).sort(),D.changed_source_paths)&&D.changed_source_paths.length===4&&Object.keys(before).filter(n=>before[n]===after[n]).length===78,"only four complete source changes");
 const inv={...after};for(const row of [...D.changed_functions].reverse()){inv[RUNTIME]=once(inv[RUNTIME],targetAfter[row.name],targetBefore[row.name],"aggregate whole inverse");inv[row.source_path]=once(inv[row.source_path],targetAfter[row.name],targetBefore[row.name],"unit whole inverse");}
 const im=JSON.parse(after[MANIFEST]);need(im.name.endsWith(D.manifest_name_suffix),"manifest suffix inverse");im.name=im.name.slice(0,-D.manifest_name_suffix.length);for(const k of ["functions","blocks","instructions"])im.runtime[k]=D.before_counts[k];im.runtime.sha256=hash(inv[RUNTIME]).sha256;for(const u of im.units)u.sha256=hash(inv[SOURCE+u.path]).sha256;inv[MANIFEST]=JSON.stringify(canon(im),null,2)+"\n";
 for(const[n,b]of Object.entries(before))need(inv[n]===b,"all82 complete physical-source inverse "+n);
 const next=F.parseCompleteHIA(after[RUNTIME]);need(same(old.order,next.order)&&same(old.signatures,next.signatures)&&old.order.length===4396,"all4396 original global definitions and complete ABIs");
 const changed=[];for(const name of old.order){need(old.definitions[name].split("\n",1)[0]===next.definitions[name].split("\n",1)[0],"every4396 whole function header unchanged");if(old.definitions[name]!==next.definitions[name])changed.push(name);if(!TARGETS.includes(name))need(old.definitions[name]===next.definitions[name],"all4391 other whole bodies");}
 need(same(changed.sort(),TARGETS.slice().sort()),"only five global definitions change");

 const oldManifest=JSON.parse(before[MANIFEST]),records=[],owners={},providers={},imports={},dependencies={},oldLogical={},newLogical={},beforeCallers=Object.fromEntries(TARGETS.map(n=>[n,{}])),afterCallers=Object.fromEntries(TARGETS.map(n=>[n,{}]));let oldExternal=0,newExternal=0;
 need(oldManifest.units.length===64&&oldManifest.units[0].name==="rng03"&&oldManifest.units.at(-1).name==="owners","all64 original ordered physical units");
 function collect(p,un,detailed,logical){for(const name of p.order){const counts={};for(const t of p.callSites[name]){(logical[t]??=new Set).add(name);if(Object.hasOwn(detailed,t))counts[t]=(counts[t]||0)+1;}for(const[t,n]of Object.entries(counts))detailed[t][un+"::"+name]={function:id2(hash(p.definitions[name])),call_count:n,typed_ABI:p.signatures[name]};}}
 const changedUnits=[],localProjections=[];
 for(const u of oldManifest.units){
  const rel=SOURCE+u.path,b=before[rel],a=after[rel],p=F.parseCompleteHIA(b,true),q=b===a?p:F.parseCompleteHIA(a,true);
  need(hash(b).sha256===u.sha256,"complete parent manifest-to-unit identity");
  need(same(p.order,q.order)&&same(p.signatures,q.signatures)&&same(p.imports,q.imports)&&same(p.exports,q.exports),"all physical module ABI/import/export order preserved");
  if(b!==a)changedUnits.push(u.name);
  for(const n of p.exports){need(!Object.hasOwn(providers,n),"one complete global export provider");providers[n]={owner:u.name,signature:p.signatures[n]};}
  imports[u.name]=p.imports;
  if(!["rng03","owners"].includes(u.name))for(const n of p.order){need(!Object.hasOwn(owners,n)&&p.definitions[n]===old.definitions[n]&&q.definitions[n]===next.definitions[n],"all4396 physical whole definitions and unique owners");owners[n]=u.name;}
  const ext=x=>Object.values(x.callSites).reduce((s,v)=>s+v.filter(n=>Object.hasOwn(x.imports,n)).length,0),eb=ext(p),ea=ext(q);oldExternal+=eb;newExternal+=ea;
  collect(p,u.name,beforeCallers,oldLogical);collect(q,u.name,afterCallers,newLogical);
  const r={name:u.name,path:u.path,identity:hash(a),counts:q.stats,external_calls:ea};records.push(r);
  need(q.stats.signatures<=limits.functions&&q.stats.blocks<=limits.blocks&&q.stats.instructions<=limits.instructions&&hash(a).bytes<=limits.source_bytes,"all64 original unit source caps");
  for(const sig of Object.values(q.signatures))need(sig[0].length<=limits.parameters&&sig[1].length<=limits.results,"all original ABI parameter/result caps");
  if(["scan3920v1_16","scan3920v1_20"].includes(u.name))localProjections.push({unit:u.name,before:p.stats,after:q.stats,external_before:eb,external_after:ea,after_identity:hash(a),all_original_signatures_exports_imports_equal:true});
 }
 need(Object.keys(owners).length===4396&&same(Object.keys(owners).sort(),old.order.slice().sort()),"all runtime functions owned once");
 need(same(changedUnits,["scan3920v1_16","scan3920v1_20"])&&same(changedUnits,D.module_plan.changed_units)&&same(localProjections,CI.expected_local_projections)&&same(localProjections,D.expected_local_projections),"exact two complete unit projections");
 for(const[un,map]of Object.entries(imports)){const deps=new Set;for(const[n,s]of Object.entries(map)){const p=providers[n];need(p&&p.owner!==un&&same(p.signature,s),"every complete imported ABI resolves");deps.add(p.owner);}dependencies[un]=[...deps].sort();}
 const done=new Set,layers=[];while(done.size<64){const ns=oldManifest.units.map(u=>u.name).filter(n=>!done.has(n)&&dependencies[n].every(d=>done.has(d)));need(ns.length>0,"complete module DAG acyclic");layers.push(ns);ns.forEach(n=>done.add(n));}
 need(same(dependencies,PD.module_plan.dependencies)&&same(dependencies,D.module_plan.dependencies)&&same(layers,PD.module_plan.topological_layers)&&same(layers,D.module_plan.topological_layers)&&same(records,D.module_plan.complete_units),"complete unchanged DAG/layers and actual64 records");
 need(same(beforeCallers,D.actual_complete_before_callers)&&same(afterCallers,D.actual_complete_after_callers),"all64 full caller bodies/counts/ABIs for five targets");
 for(const[name,row]of Object.entries(originalScopePure.functions)){need(owners[name]===row.owner&&same([...(oldLogical[name]||[])].sort(),row.callers.slice().sort()),"all64 original pure-scope callers and owner");if(originalScopePure.closed_reverse_callers&&!originalScopePure.roots.includes(name))need([...(oldLogical[name]||[])].every(c=>Object.hasOwn(originalScopePure.functions,c)),"full original reverse caller closure");}
 for(const[target,caller]of Object.entries({native_f32_shrink:"native_parameterized_threshold_unary",native_parameterized_elu:"softplus_previous_parameterized_unary",native_f32_celu:"gelu_previous_parameterized_unary",native_f32_gelu:"rrelu_previous_parameterized_unary"}))need(same([...(oldLogical[target]||[])].sort(),[caller]),"all64 exact original Shrink-family entry caller");
 need(same([...oldLogical[HELPER]].sort(),originalScopeShrink.complete_helper_callers)&&same([...newLogical[HELPER]].sort(),[...oldLogical[HELPER],SHRINK].sort())&&same([...oldLogical[SHRINK]].sort(),[...newLogical[SHRINK]].sort()),"only the existing Shrink caller joins the shared helper");
 for(const[name,g]of Object.entries(originalScopePure.gates)){
  need(originalScopePure.roots.includes(name)&&same(id2(hash(old.definitions[name])),g.entry),"whole original pure root gate identity");
  if(g.dispatcher){const d=old.definitions[g.dispatcher.name];need(same(id2(hash(d)),g.dispatcher.whole)&&same([...(oldLogical[name]||[])].sort(),[g.dispatcher.name]),"whole real original dispatcher and its only caller");
   if(name==="native_f32_negative_preserve")need(d.includes('"function":"valid"')&&d.includes('"function":"tensor_dtype"'),"original negative F32 gate");else need(d.includes('"function":"valid_f32"'),"original real valid_f32 dispatcher");}
  else need(name==="native_f32_rrelu"&&old.definitions[name].includes('"function":"valid_f32"'),"original RReLU real F32 gate");
 }
 const scopeRecords={};for(const[name,p]of Object.entries(scopeExpected)){need(same(id2(hash(old.definitions[name])),p),"all original scope pins");if(!TARGETS.includes(name))need(old.definitions[name]===next.definitions[name],"all unselected whole scope and guards preserved");scopeRecords[name]={owner:owners[name],original_identity:p,before:hash(old.definitions[name]),after:hash(next.definitions[name])};}
 need(same(scopeRecords,D.complete_scope_functions),"all34 exact current physical scope records");
 const edgeChanges={};for(const name of [...new Set([...Object.keys(oldLogical),...Object.keys(newLogical)])].sort()){const b=[...(oldLogical[name]||[])].sort(),a=[...(newLogical[name]||[])].sort();if(!same(b,a))edgeChanges[name]={before_count:b.length,after_count:a.length,added:a.filter(x=>!b.includes(x)),removed:b.filter(x=>!a.includes(x))};}
 need(same(edgeChanges,D.complete_caller_edge_changes),"complete module caller-edge change set");
 const beforeCounts={functions:old.stats.functions,blocks:old.stats.blocks,instructions:old.stats.instructions,units:64,external_calls:oldExternal},afterCounts={functions:next.stats.functions,blocks:next.stats.blocks,instructions:next.stats.instructions,units:64,external_calls:newExternal};
 need(same(beforeCounts,D.before_counts)&&same(afterCounts,D.after_counts)&&same(afterCounts,{functions:4396,blocks:44757,instructions:208887,units:64,external_calls:24220}),"whole actual final SOURCE population");
 const delta={source_bytes:after[RUNTIME].length-before[RUNTIME].length,blocks:next.stats.blocks-old.stats.blocks,instructions:next.stats.instructions-old.stats.instructions,call_instructions:TARGETS.reduce((s,n)=>s+next.callSites[n].length-old.callSites[n].length,0),external_calls:newExternal-oldExternal};
 need(same(delta,D.source_deltas)&&same(delta,{source_bytes:527,blocks:-2,instructions:-40,call_instructions:-12,external_calls:-9}),"exact source deltas; call sites and external calls kept distinct");
 for(const[k,v]of Object.entries(D.retained_parent_bindings))need(same(v,PD[k]),"all prior repair bindings inherited unchanged");
 for(const k of ["original9_current86_changes","retained_remaining9_functions","retained_Dropout_IndexedAdd_functions","changed_functions"])for(const row of PD[k])need(same(hash(next.definitions[row.name]),row.after)&&old.definitions[row.name]===next.definitions[row.name],"all earlier whole function repairs retained");
 need(before[PD.whole_fourteen_Silu_unit.source_path]===after[PD.whole_fourteen_Silu_unit.source_path]&&old.definitions.reduce===next.definitions.reduce&&old.definitions[PD.retained_Conv_parameter_function.name]===next.definitions[PD.retained_Conv_parameter_function.name]&&old.definitions[PD.retained_Pool_function.name]===next.definitions[PD.retained_Pool_function.name],"whole fourteen-forward, AdamW reduce, Conv parameters and Pool preserved");
 const typed={before:A.auditPureShrinkTyped(old,TARGETS,M,need),after:A.auditPureShrinkTyped(next,TARGETS,M,need)};
 need(typed.before.length===5&&typed.after.length===5,"ten complete typed function states");
 const afterCarrier=await carrier(D.published_after_runtime_carrier,D.after_runtime,"candidate");need(afterCarrier===after[RUNTIME],"complete published22-part candidate equals actual derived source bytes");

 const py=F.completePythonDefinitions(code),previousCode=fixed(I.parent_program),previous=F.completePythonDefinitions(previousCode),byName=new Map(py.map(r=>[r.name,r]));
 need(same(py.map(r=>r.name),["require","identity","initial_read","module","bind","read_component","compose_current","construct","verify_typed","all_unit_callers","verify_hia","calculate","read_source","run_source","main"]),"all fifteen complete production functions");
 for(const name of ["require","identity","initial_read","module"])need(byName.get(name).body===previous.find(r=>r.name===name).body,"complete original low-level SOURCE helper unchanged");
 const args=name=>/^def \w+\(([\s\S]*?)\):/.exec(byName.get(name).body)[1].split(",").map(x=>x.trim());
 need(same(args("bind"),["repository","input_path","input_sha256"]),"exact three-argument bootstrap");
 const completeArgs=["root","P","R","gather_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","output"];
 for(const name of ["calculate","run_source","read_source"])need(same(args(name),completeArgs),"all eighteen complete positional arguments "+name);
 need(same(args("construct"),completeArgs.filter(n=>n!=="input_fact"&&n!=="output")),"complete construct directory domain");
 for(const[name,p]of [["PARENT",I.parent_program],["PARENT_INPUT",I.parent_input],["PARENT_READY",I.parent_ready],["COMPONENT_PROGRAM",D.function_component.program],["COMPONENT_INPUT",D.function_component.input],["COMPONENT_READY",D.function_component.ready],["TYPED_HELPERS",D.typed_helpers]]){const m=new RegExp("^"+name+" = (.+)$","m").exec(code);need(m&&same(JSON.parse(m[1]),p),"whole fixed Python constant "+name);}
 const compact=s=>s.replace(/\s+/g," ");
 const calls={
 bind:['P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])','return root, P, R, gather_binding, I, input_fact','for pin in gather_binding[4]["files"]:','sys.flags.no_site','not sys.flags.optimize'],
 read_component:['J.inventory(root / expected_prefix, "LOCK.json")','A.fixed(root, R, pin, facts)','A.module(raws[COMPONENT_PROGRAM["path"]]','len(CI["files"]) == 63','len(scope)'],
 compose_current:['K.compose_functions( B, parsed, owners, S["namespace"], S["index"], S["reader"], S["transform"], symbolic, P["namespace"], P["index"], P["reader"], P["transform"])','S["reader"].enc(effects[field])'],
 construct:['P.read_source(*gather_binding, recovery_output, source_output, client_output, adamw_output, fourteen_output, conv_output, remaining_output, parameters_output, pool_output, dropout_output, gather_output)','parameters_binding = gather_binding[3][3][3]','A = parameters_binding[3][3][3][1]','A.check_sources(B, R, gather_output / "source82", before)','A.replace_whole','require(inverse == before'],
 verify_hia:['compose_current(R, B, old, old_owners, component)','all_unit_callers(B, old_units, TARGETS)','all_unit_callers(B, new_units, TARGETS)','len(scope) == 34','changed_units == ["scan3920v1_16", "scan3920v1_20"]','verify_typed(R, T, old, list(TARGETS))','verify_typed(R, T, new, list(TARGETS))','cap["reader"].inventory(cap["namespace"], "LOCK.json")'],
 calculate:['A.check_sources(B, R, gather_output / "source82", before)','A.check_sources(B, R, output / "source82", after)','C = parameters_binding[3][3][3][3][1]','C.import_complete_client(R, output, D["client14"])','imports, parent["report"]["value"]["actual_python_source_import"]','"source82_changed": 4, "source82_unchanged": 78'],
 read_source:['raw == R.encode(value) and R.same(R.decode(raw), value)','PASS_COMPLETE_STOPPED_PURE_SHRINK_PUBLIC_SOURCE_READBACK'],
 run_source:['not output.exists() and not output.is_symlink()','pool_output, dropout_output, gather_output)','R.write_new(output / "REPORT.json", R.encode(value))'],
 main:['"gather-output"','"gather_output"','(*bound, *previous, output)']};
 calls.read_component=calls.read_component.filter(x=>x!=="len(scope)");
 for(const[name,parts]of Object.entries(calls))for(const text of parts)need(compact(byName.get(name).body).includes(compact(text)),"complete original parent/component/physical/import/read API "+name+"/"+text);
 need(!/\.(?:prepare_variant|cold)\(/.test(code)&&!code.includes("subprocess")&&!code.includes("source_state"),"no historical4374 cold/rebuild execution and no old Q mutation");
 const cs=F.completePythonDefinitions(componentCode),composer=cs.find(r=>r.name==="compose_functions").body;
 need(cs.length===2&&composer.includes("S.verify_scope(shrink_namespace, SV, old, owners, builder, G, X)")&&composer.includes("P.verify_scope(pure_namespace, PV, old, owners, builder)")&&composer.includes("X.transform(helper_before, shrink_before, G)")&&composer.includes("T.transform_function(originals[name].decode())")&&composer.includes("T.verify_pair(shrink_helper, combined_helper)")&&composer.includes("X.verify(helper_before, shrink_before,"),"unchanged complete component executes real original scope and both transforms/effects");
 const typedOriginal=previous.find(r=>r.name==="verify_typed").body,typedExpected=typedOriginal.replace('len(rows) == 2 and names == list(TARGETS), "the same two complete target functions"','len(rows) == 5 and names == list(TARGETS), "the same five complete target functions"');
 need(byName.get("verify_typed").body===typedExpected,"whole original typed/dominator/ABI helper only changes exact target population2to5");
 const rolePins=[...PI.files,...CI.files,I.parent_input,I.parent_ready,D.function_component.input,D.function_component.ready,I.program,I.derivation,...D.after_files.map(r=>r.pin),D.typed_helpers,...Object.values(D.original_capsules).flatMap(c=>Object.values(c.files))];
 const runtime=new Map();for(const p of rolePins){need(!runtime.has(p.path)||same(runtime.get(p.path),p),"exact immutable role aliases");runtime.set(p.path,p);}
 need(same([...runtime.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),I.files),"entire runtime roster derives from original parent/component/capsules and new five runtime files");
 for(const k of ["actual_CPython_executed","actual_compile_executed","actual_native_executed","qualification_transferred"])need(I[k]===false,"no execution qualification in fixed input");
 const whole=[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
 const functionRows=py.map(r=>({name:r.name,identity:hash(r.body),complete_source_read:true}));
 return {schema:"heptatorch.main-f32-current86.pure-shrink.hosted-source-review.v1",
 status:"PASS_COMPLETE_PURE_SHRINK_SOURCE_REVIEW_ONLY",checks,input:PACK.input,program:I.program,derivation:I.derivation,
 whole_files:whole.length,whole_bytes:whole.reduce((s,p)=>s+p.bytes,0),whole_inputs:whole,
 runtime_census:{files:I.file_count,python_files:I.python_files,bytes:I.full_file_bytes,all618_Gather_runtime_files_preserved:true,all63_original_component_files_preserved:true},
 before_runtime:D.before_runtime,after_runtime:D.after_runtime,before_counts:beforeCounts,after_counts:afterCounts,
 source82_after:D.source82_after,whole_current_client14:D.client14,changed_source_paths:D.changed_source_paths,
 original_component:D.function_component,complete_effect_population:effectPopulation,
 original_complete_scope_carriers:originalCarrierRecords,complete34_scope:scopeRecords,
 actual_original_scope_traces:scopeTraceRows,complete_all64_before_callers:beforeCallers,complete_all64_after_callers:afterCallers,
 complete_caller_edge_changes:edgeChanges,complete_typed_states:typed,
 module_records:records,module_dependencies:dependencies,module_layers:layers,local_projections:localProjections,
 source_deltas:delta,complete82_inverse:true,whole_other_functions_unchanged:4391,whole_other_units_unchanged:62,whole_other_source_files_unchanged:78,
 production_complete_functions:functionRows,protected_original_helpers:["require","identity","initial_read","module"],
 original_capsule_files:{shrink:22,pure:44},original_history_records:D.history_records,original14_limits:limits,
 boundaries:{hosted_JavaScript_source_review:true,original_transform_and_effect_algorithms_recomputed_in_JavaScript:true,production_calls_actual_original_Python_modules:true,
 actual_CPython_executed:false,actual_compile_executed:false,actual_link_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification_transferred:false,
 native_image_savings_measured:false,historical_image_savings_added:false,new_test_population:false,
 old_Pool_Dropout_Gather_author_entries_reexecuted:false,unrelated_shared_forward_capsule_material_inventory_only:true,refs_written:false}
 };
}
