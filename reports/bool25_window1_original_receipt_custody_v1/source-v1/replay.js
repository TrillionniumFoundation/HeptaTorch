return async function replayBoolWindow1CustodyReady(ready,fetchRaw,U){
 const memo=new Map(),received=new Map();let comparisons=0;
 const need=(v,m)=>{comparisons++;if(!v)throw Error(m);};
 const id=U.identity;
 async function get(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob),"exact immutable blob locator");let q=memo.get(p.blob);if(!q){q=(async()=>{const raw=await fetchRaw(p.blob);need(typeof raw==="string","complete raw UTF8 input");const actual=id(raw);need(actual.bytes===p.bytes&&actual.sha256===p.sha256,"complete immutable input bytes and SHA "+p.blob);received.set(p.blob,{blob:p.blob,...actual});return raw;})();memo.set(p.blob,q);}return q;}
 const loads=await Promise.allSettled(Object.entries(ready.evidence).map(async([k,p])=>[k,await get(p)]));
 const source={};for(const r of loads){if(r.status!=="fulfilled")throw r.reason;source[r.value[0]]=r.value[1];}
 need(source.loader===ready.complete_loader_source,"whole replay loader source");
 need(source.identity===ready.complete_identity_source,"whole independent identity helper");
 const input=JSON.parse(source.input),out=new Function(source.builder)()(input,U);
 need(JSON.stringify(out.result,null,2)+"\n"===source.source_result,"complete243 source result byte equality");
 need(JSON.stringify(out.derivation,null,2)+"\n"===source.derivation,"complete source derivation byte equality");
 const differences=new Function(source.difference_code)()(JSON.parse(source.difference_input),U);
 need(JSON.stringify(differences,null,2)+"\n"===source.difference_result,"complete426 forward and dual-inverse result equality");
 const pins=new Function(source.pin_reviewer)()(input,U);
 need(JSON.stringify(pins,null,2)+"\n"===source.pin_result,"complete27 original source-pin result equality");
 const external=[...Object.entries(input.complete_external_inputs).map(([name,p])=>({name,p,raw:input.unchanged[name]})),...Object.entries(input.basis).map(([name,p])=>({name:"basis/"+name,p:{blob:p.blob,...p.identity},raw:p.raw}))];
 const originalReads=await Promise.allSettled(external.map(async x=>{need(await get(x.p)===x.raw,"complete source origin "+x.name);return x.name;}));
 for(const r of originalReads)if(r.status!=="fulfilled")throw r.reason;
 const production=await Promise.allSettled(ready.production_files.map(async p=>{const raw=await get(p);const key=p.path.startsWith(ready.namespace+"/")?p.path.slice(ready.namespace.length+1):p.path;need(out.files[key]===raw,"complete generated production "+p.path);return {path:p.path,blob:p.blob,...id(raw)};}));
 const productionRows=[];for(const r of production){if(r.status!=="fulfilled")throw r.reason;productionRows.push(r.value);}
 need(productionRows.length===18&&new Set(productionRows.map(p=>p.path)).size===18,"all18 whole production sources");
 need(out.result.check_count===243&&differences.checks===426&&pins.check_count===27,"exact finite source-only checking populations");
 need(ready.actual_log_received===false&&ready.actual_ZIP_received===false&&ready.Python_executed===false,"source preparation does not fabricate execution");
 return {schema:"heptatorch.bool25-window1.custody-fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY",
   source_checks:out.result.check_count,complete_inverse_checks:differences.checks,writer_pin_checks:pins.check_count,
   replay_comparisons:comparisons,complete_generated_production:productionRows,
   complete_received_unique_inputs:Array.from(received.values()).sort((a,b)=>a.blob.localeCompare(b.blob)),
   source_result:id(source.source_result),complete_difference_result:id(source.difference_result),writer_pin_result:id(source.pin_result),
   author_tool_syntax_observation_preserved:true,original_dedicated_log_failure_reclassified:false,
   original_global_export_failure_reclassified:false,Python_executed:false,actual_log_received:false,actual_ZIP_received:false,
   native_executed:false,qualification:"HOLD"};
};