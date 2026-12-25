function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}

async function runMainF32Current86FourteenReview(IO,H) {
 const INPUT={"path":"continuation/main_f32_current86_fourteen_forward_v1/input.json","blob_sha":"948708d4aa556cb277717aa5f7e1b1067186a310","bytes":127531,"sha256":"e593eb65b50bbb31e323b536d7d8c60943070d78536f73803bfe80470755e73c"},PARENT_PROOFS={"review":{"path":"continuation/main_f32_current86_adamw_v1/review_source.js","blob_sha":"125cbcec9abd4534fd9a9722a01989c7785325b6","bytes":26586,"sha256":"39d1e93f8e351b39851a3a23a9763f06350adfd08c340bdeb6b16dbd49aaf5aa"},"finding":{"path":"continuation/main_f32_current86_adamw_v1/complete-hosted-finding.json","blob_sha":"c9a4c3cb13feee051ed4ea227cc8ff4a342233b2","bytes":153044,"sha256":"86466405e20309af609d592e856a0a62b9de66971931ab88fb997ec1f9a9de5e"},"entry":{"path":"continuation/main_f32_current86_adamw_v1/review_entry.js","blob_sha":"435d7ed012ad1d50353e96f8994fdd8de46ddcc1","bytes":1422,"sha256":"3ea08f9a741ac464288194b96c58163e003fd24c11d4575b9baf571ec9e6b925"}},SEMANTIC_PEER=[{"path":"continuation/main_f32_current86_fourteen_forward_v1/peer-source-semantics-v1/review_source.js","blob_sha":"c2da1e342d7d747a59914c892c7bdf0b25482975","bytes":83022,"sha256":"f40c44b4a1a147720787679c0a386bd5539fd26964cd1151fe286b5087434695"},{"path":"continuation/main_f32_current86_fourteen_forward_v1/peer-source-semantics-v1/findings.json","blob_sha":"2159f728fbb53d84b72e17ce18acebc56ba1211c","bytes":175982,"sha256":"2d6eebe100f36561ca5bec9553f55ec924279018ed2259cc8221bc22afb09d84"},{"path":"continuation/main_f32_current86_fourteen_forward_v1/peer-source-semantics-v1/replay_review.js","blob_sha":"d011e35e8405e0f80929ee1541988dcdc908e357","bytes":1139,"sha256":"fec940a21f10347902e4f97f6b545d2aff0e2e66ed1f6a84badaeaa042dca89c"}];
 const baseH=H,memo=new Map();
 H={...H,identity(raw){if(!memo.has(raw))memo.set(raw,baseH.identity(raw));return memo.get(raw);}};
 const checks=[],reads=new Map(),raws=new Map();
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;}
 const encode=v=>JSON.stringify(sorted(v),null,2)+"\n";
 async function read(pin){const raw=await IO.read(pin);if(!equal(H.identity(raw),id3(pin)))throw Error("complete three-identity read:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);raws.set(pin.path,raw);return raw;}
 const I=JSON.parse(await read(INPUT));
 for(const p of Object.values(PARENT_PROOFS))await read(p);
 const parentEvidence=JSON.parse(raws.get(PARENT_PROOFS.finding.path));
 need(parentEvidence.status==="PASS_COMPLETE_ADAMW_SOURCE_COMPOSITION_HOSTED_REVIEW"&&parentEvidence.check_count===43917&&parentEvidence.whole_read_count===310,"complete previously sealed4394 evidence, not reexecuted");
 for(const p of SEMANTIC_PEER)await read(p);
 const peer=JSON.parse(raws.get(SEMANTIC_PEER[1].path));
 need(peer.status==="PASS_WITH_SOURCE_ONLY_SCOPE"&&peer.checks===62689&&peer.complete_readback.unique_whole_blob_count===81,"complete independently sealed fourteen-forward semantic evidence, not reexecuted");
 need(I.schema==="heptatorch.main-f32-current86-adamw-fourteen-forward.input.v1"&&I.profile==="main-f32-current86-adamw-fourteen-forward-public-source-v1","fixed independent source profile");
 need(I.files.length===I.file_count&&I.file_count===352&&new Set(I.files.map(p=>p.path)).size===352&&I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0)&&I.python_files===40,"complete352 fixed runtime census");
 for(let i=0;i<I.files.length;i+=8){const pins=I.files.slice(i,i+8),rows=await Promise.allSettled(pins.map(read));for(let j=0;j<pins.length;j++){if(rows[j].status!=="fulfilled")throw rows[j].reason;need(equal(H.identity(rows[j].value),id3(pins[j])),"whole runtime:"+pins[j].path);}}
 const fixed=pin=>{const raw=raws.get(pin.path);need(typeof raw==="string"&&equal(H.identity(raw),id3(pin)),"fixed role:"+pin.path);return raw;};
 const D=JSON.parse(fixed(I.derivation)),AI=JSON.parse(fixed(I.parent_input)),AD=JSON.parse(fixed(AI.derivation));
 const CI=JSON.parse(fixed(AI.parent_input)),CD=JSON.parse(fixed(CI.derivation));
 const SI=JSON.parse(fixed(CI.parent_input)),SD=JSON.parse(fixed(SI.derivation)),RI=JSON.parse(fixed(D.original_recovery_input));
 need(equal(I.parent_program,AI.program)&&equal(D.parent_input,I.parent_input)&&equal(D.parent_program,I.parent_program)&&equal(D.parent_ready,I.parent_ready),"exact final4394 producer/input/READY bindings");
 for(const pin of AI.files)need(equal(I.files.find(p=>p.path===pin.path),pin),"every frozen4394 runtime pin retained");
 need(equal(D.source82_before,AD.source82_after)&&equal(D.client14,AD.client14_after)&&equal(D.before_runtime,AD.after_runtime),"complete current source82/public14 parent domains");
 need(equal(D.original_main_source82,RI.logical.parent82),"exact original4374 complete source domain");
 const seed=JSON.parse(fixed(D.root_seed));
 need(equal(seed.source_metrics.runtime,D.after_runtime)&&equal(seed.changed_old_function_names,D.changed_functions.map(x=>x.name)),"fixed root seed whole candidate and exact ten changes");
 const cap=Object.fromEntries(Object.entries(D.original_capsule_files).map(([n,p])=>[n,fixed(p)]));
 const E=JSON.parse(cap["SOURCE_INDEX.json"]),V=E.variants["fourteen-forward"];
 need(Object.keys(cap).length===42&&equal(E.limits,D.original14_limits)&&equal(E.limits,I.original14_limits)&&Object.keys(E.limits).length===14,"all42 original source inputs and14 original limits");
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json",UP="tools/current_runtime/source/",UNIT=UP+"units/silu_inplace_f32_forward_v1.hepta";
 const originalManifest=JSON.parse(fixed(RI.history.export_manifest)),main={};
 for(const[name,row]of Object.entries(originalManifest.domains.parent82)){
  let offset=0;const chunks=[];
  for(const part of row.parts){need(part.offset===offset,"complete original source interval:"+name);const pin=RI.parts[part.blob_sha];need(pin&&equal(id3(pin),id3(part)),"fixed original part identity");chunks.push(fixed(pin));offset+=part.bytes;}
  const raw=chunks.join("");need(offset===row.original.bytes&&equal(H.identity(raw),id3(row.original))&&equal(H.identity(raw),D.original_main_source82[name]),"complete original source body:"+name);main[name]=raw;
 }
 const historical=parseCompleteHIA(main[RUNTIME],false,false);
 need(historical.stats.functions===4374&&historical.stats.blocks===44666&&historical.stats.instructions===208074,"original4374 scope population remains original");
 const parts=JSON.parse(fixed(D.source4393_parts));let offset=0;
 const aggregate=parts.parts.map((row,i)=>{need(row.ordinal===i&&row.byte_offset===offset,"complete4393 part order");const raw=fixed(row.pin);offset+=row.pin.bytes;return raw;}).join("");
 need(equal(H.identity(aggregate),SD.after_runtime)&&offset===SD.after_runtime.bytes,"complete parent4393 aggregate from22 physical parts");
 const before={...main,[RUNTIME]:aggregate};
 for(const row of SD.after_file_pins.units)before[row.source_path]=fixed(row.pin);
 before["tools/current_runtime/build.py"]=fixed(SD.after_file_pins.builder);
 before[MANIFEST]=fixed(SD.after_file_pins.manifest);
 const acap=Object.fromEntries(Object.entries(AD.original_capsule_files).map(([n,p])=>[n,fixed(p)])),AE=JSON.parse(acap["SOURCE_INDEX.json"]);
 function replace(raw,b,a,label){need(b&&a&&b!==a&&raw.split(b).length===2,"unique whole before:"+label);const result=raw.replace(b,a);need(result.split(a).length===2&&result.replace(a,b)===raw,"whole local inverse:"+label);return result;}
 for(const[name,row]of Object.entries(AE.changed))before[RUNTIME]=replace(before[RUNTIME],acap[row.before.path],acap[row.after.path],"parent4394 "+name);
 for(const row of Object.values(AE.added))before[RUNTIME]+=acap[row.definition.path];
 for(const row of AD.after_files)if(row.domain!=="client14")before[row.source_path]=fixed(row.pin);
 need(equal(H.identity(before[RUNTIME]),D.before_runtime),"complete4394 aggregate matches published parent");
 for(const[n,b]of Object.entries(before))need(equal(H.identity(b),D.source82_before[n]),"complete fixed4394 source:"+n);
 const clients={};for(const row of CD.after_files)clients[row.name]=fixed(row.pin);
 for(const row of AD.after_files)if(row.domain==="client14")clients[row.source_path]=fixed(row.pin);
 need(Object.keys(clients).length===14,"complete14 public modules");
 for(const[n,b]of Object.entries(clients))need(equal(H.identity(b),D.client14[n]),"whole retained public module:"+n);
 const old=parseCompleteHIA(before[RUNTIME],false,false),after={...before};
 need(old.stats.functions===4394&&old.stats.blocks===44920&&old.stats.instructions===209319,"complete4394 parent count");
 for(const row of D.changed_functions){
  const b=fixed(row.before),a=fixed(row.after);
  need(old.definitions[row.name]===b,"whole actual parent predecessor:"+row.name);
  for(const rel of [RUNTIME,UNIT])after[rel]=replace(after[rel],b,a,"new "+row.name);
 }
 const newBody=fixed(D.added_function.definition);
 need(!(D.added_function.name in old.definitions),"new helper absent from full4394");
 for(const rel of [RUNTIME,UNIT])after[rel]+=newBody;
 for(const row of D.unit_header_operations){need(row.count===1&&after[UNIT].startsWith(row.before),"entire fixed physical unit prefix");after[UNIT]=replace(after[UNIT],row.before,row.after,"complete unit prefix");}
 const mf=JSON.parse(before[MANIFEST]);mf.name+=D.manifest_name_suffix;
 for(const k of ["functions","blocks","instructions"])mf.runtime[k]=D.after_counts[k];
 mf.runtime.sha256=H.identity(after[RUNTIME]).sha256;for(const u of mf.units)u.sha256=H.identity(after[UP+u.path]).sha256;
 after[MANIFEST]=encode(mf);
 for(const row of D.after_files)need(after[row.source_path]===fixed(row.pin),"complete derived root-seed physical file:"+row.source_path);
 for(const[n,b]of Object.entries(after))need(equal(H.identity(b),D.source82_after[n]),"complete candidate source identity:"+n);
 const changed=Object.keys(before).filter(n=>before[n]!==after[n]).sort();
 need(equal(changed,[...D.changed_source_paths].sort())&&changed.length===3&&82-changed.length===79,"exact3 changed and79 whole preserved source files");
 const candidate=parseCompleteHIA(after[RUNTIME],false,false);
 need(candidate.stats.functions===4395&&candidate.stats.blocks===44885&&candidate.stats.instructions===209214&&equal(H.identity(after[RUNTIME]),D.after_runtime),"whole4395 aggregate and complete counts");
 let retained=0;
 const changes=new Set(D.changed_functions.map(x=>x.name));
 for(const n of old.order){
  need(equal(old.signatures[n],candidate.signatures[n])&&old.definitions[n].split("\n",1)[0]===candidate.definitions[n].split("\n",1)[0],"whole old header and ABI:"+n);
  if(!changes.has(n)){need(old.definitions[n]===candidate.definitions[n],"complete unchanged function:"+n);retained++;}
 }
 need(retained===4384&&equal(candidate.order,[...old.order,D.added_function.name]),"complete4384 old bodies and original order retained");
 for(const row of D.original9_current86_changes)need(equal(H.identity(candidate.definitions[row.name]),row.after),"complete current86 repair:"+row.name);
 need(old.definitions.reduce===candidate.definitions.reduce&&before[UP+"units/scan3920v1_19.hepta"]===after[UP+"units/scan3920v1_19.hepta"],"complete AdamW reduce and unit19 unchanged");
 function treeState(tree,runtime){
  const manifest=JSON.parse(tree[MANIFEST]),units={},owners={},providers={},dependencies={},records=[];let external=0;
  need(manifest.units.length===64&&manifest.units[0].name==="rng03"&&manifest.units.at(-1).name==="owners","complete64 original ordered modules");
  for(const u of manifest.units){
   const body=tree[UP+u.path],p=parseCompleteHIA(body,true);
   need(H.identity(body).sha256===u.sha256,"whole manifest unit identity:"+u.name);
   units[u.name]={exports:p.exports,imports:p.imports,signatures:p.signatures,callSites:p.callSites};
   for(const n of p.exports){need(!providers[n],"unique global export:"+n);providers[n]={owner:u.name,sig:p.signatures[n]};}
   if(!["rng03","owners"].includes(u.name))for(const n of p.order){need(!owners[n]&&p.definitions[n]===runtime.definitions[n],"unique full core owner:"+n);owners[n]=u.name;}
   let x=0;for(const sites of Object.values(p.callSites))for(const target of sites)if(target in p.imports)x++;
   external+=x;records.push({name:u.name,path:u.path,identity:H.identity(body),counts:p.stats,external_calls:x});
  }
  need(equal(Object.keys(owners).sort(),[...runtime.order].sort()),"all complete runtime functions owned exactly once");
  for(const[name,p]of Object.entries(units)){
   const deps=new Set;for(const[target,sig]of Object.entries(p.imports)){const found=providers[target];need(found&&found.owner!==name&&equal(found.sig,sig),"complete import ABI/effects:"+name+"/"+target);deps.add(found.owner);}
   dependencies[name]=[...deps].sort();
  }
  const done=new Set,layers=[];while(done.size<64){const next=manifest.units.map(u=>u.name).filter(n=>!done.has(n)&&dependencies[n].every(k=>done.has(k)));need(next.length>0,"original module DAG admits next layer");layers.push(next);for(const n of next)done.add(n);}
  return {units,owners,dependencies,layers,external,records};
 }

 const A=treeState(before,old),B=treeState(after,candidate);
 need(A.external===24330&&B.external===24285&&equal(A.dependencies,B.dependencies)&&equal(B.dependencies,D.module_plan.dependencies),"actual full source24285 calls and unchanged64 dependency edges");
 need(equal(B.records,D.module_plan.complete_units)&&equal(B.layers,D.module_plan.topological_layers),"complete64 fixed unit records and DAG layers");
 for(const name of Object.keys(A.units)){
  const a=A.units[name],b=B.units[name],removed=name==="silu_inplace_f32_forward_v1"?["native_f32_silu_inplace_word_v1"]:[];
  need(equal(b.exports.filter(n=>a.exports.includes(n)),a.exports),"all old export relative order:"+name);
  need(equal(Object.keys(a.imports).filter(n=>!(n in b.imports)).sort(),removed)&&Object.keys(b.imports).every(n=>n in a.imports),"exact single removed import:"+name);
  for(const target of Object.keys(b.imports))need(equal(a.signatures[target],b.signatures[target]),"retained complete external ABI:"+name+"/"+target);
  for(const target of removed)need(Object.values(b.callSites).every(sites=>!sites.includes(target))&&old.definitions[target]===candidate.definitions[target]&&A.owners[target]===B.owners[target],"fully inlined import is unused and global target preserved");
  if(name!=="silu_inplace_f32_forward_v1")need(before[UP+"units/"+name+".hepta"]===after[UP+"units/"+name+".hepta"],"all63 other whole units unchanged:"+name);
 }
 for(const n of old.order)need(A.owners[n]===B.owners[n],"all4394 original owners:"+n);
 const si=B.records.find(x=>x.name==="silu_inplace_f32_forward_v1");
 need(si.counts.functions===170&&si.counts.imports===86&&si.counts.signatures===256&&si.external_calls===700,"exact SiLU170+86 source capacity and700 calls");
 const inbound=Object.keys(B.units.silu_inplace_f32_forward_v1.imports).filter(n=>B.owners[n]==="scan3920v1_05");
 need(inbound.length===34&&B.dependencies.silu_inplace_f32_forward_v1.includes("scan3920v1_05"),"removed import does not remove existing unit05 dependency");
 const proof=JSON.parse(cap[V.effect_proof.path]),inline=JSON.parse(cap[V.inline_proof.path]);
 need(proof.composition.complete_helper_after===candidate.definitions[D.added_function.name]&&proof.nine.complete_six_helper_after===candidate.definitions.capacity_f32_pointwise_forward_r46_v1&&proof.nine.complete_six_helper_before===old.definitions.capacity_f32_pointwise_forward_r46_v1,"whole original effect proof binds old and new helpers");
 const allEffects={...proof.nine.functions,...proof.optin5.functions};
 need(Object.keys(proof.nine.functions).length===9&&Object.keys(proof.optin5.functions).length===5&&Object.keys(allEffects).length===14,"original fourteen private modes unchanged");
 for(const[name,row]of Object.entries(allEffects)){
  need(historical.definitions[name]===row.whole_before&&candidate.definitions[name]===row.whole_after,"complete effect-proof before/after function:"+name);
  const declared=V.changed[name];need(cap[declared.before.path]===row.whole_before&&cap[declared.after.path]===row.whole_after,"original fixed function files:"+name);
 }
 need(inline.whole_caller_before===old.definitions.native_f32_silu_inplace_v1&&inline.whole_caller_after===candidate.definitions.native_f32_silu_inplace_v1&&inline.whole_callee===historical.definitions.native_f32_silu_inplace_word_v1&&inline.whole_callee===candidate.definitions.native_f32_silu_inplace_word_v1&&inline.callsite_count===1,"whole original inline caller/callee and preserved global function");
 for(const row of D.original6_forward_wrappers)need(old.definitions[row.name]===candidate.definitions[row.name]&&equal(H.identity(candidate.definitions[row.name]),row.identity),"complete existing six-wrapper retention:"+row.name);
 const scope=JSON.parse(cap[V.scope.path]),sixScope=JSON.parse(cap[V.six_scope.path]);
 need(scope.all_old_definitions===4374&&scope.optin5_scope_replayed.all_definition_callers_checked===4374,"fixed original scope retains its4374 population");
 function callers(parsed,target){return parsed.order.filter(n=>parsed.callSites[n].includes(target)).sort();}
 for(const name of Object.keys(allEffects)){
  need(equal(callers(historical,name),callers(old,name))&&equal(callers(old,name),callers(candidate,name)),"full original/current/candidate caller set:"+name);
 }
 for(const[name,row]of Object.entries(sixScope.functions)){
  need(equal({bytes:historical.definitions[name].length,sha256:H.identity(historical.definitions[name]).sha256},row.whole)&&equal(callers(historical,name),[...row.callers].sort())&&A.owners[name]===B.owners[name]&&B.owners[name]===row.owner,"whole original six scope root and callers:"+name);
 }
 const guards=new Set(Object.keys(sixScope.validation_functions));for(const g of Object.values(sixScope.gates))if(g.dispatcher)guards.add(g.dispatcher.name);
 for(const n of Object.keys(scope.additional_complete_definitions))guards.add(n);guards.delete("native_f32_silu_inplace_v1");
 for(const name of guards)need(historical.definitions[name]===old.definitions[name]&&old.definitions[name]===candidate.definitions[name],"whole scope validation/dispatcher preserved:"+name);
 need(scope.optin5_scope_replayed.whole_caller===historical.definitions.half_sign_previous_unary&&scope.optin5_scope_replayed.whole_caller===old.definitions.half_sign_previous_unary&&scope.optin5_scope_replayed.whole_caller===candidate.definitions.half_sign_previous_unary,"whole optin admission dispatcher in all three populations");
 for(const name of Object.keys(proof.optin5.functions))need(equal(callers(old,name),["half_sign_previous_unary"])&&equal(callers(candidate,name),["half_sign_previous_unary"]),"full optin caller closure:"+name);
 for(const rel of [RUNTIME,UNIT]){
  let raw=after[rel];
  if(rel===UNIT)for(const row of [...D.unit_header_operations].reverse())raw=replace(raw,row.after,row.before,"entire prefix inverse");
  need(raw.endsWith(newBody),"complete final helper suffix");raw=raw.slice(0,-newBody.length);
  for(const row of [...D.changed_functions].reverse())raw=replace(raw,fixed(row.after),fixed(row.before),"entire function inverse:"+row.name);
  need(raw===before[rel],"entire derived physical runtime/unit inverse");
 }
 const mInv=JSON.parse(after[MANIFEST]),mOld=JSON.parse(before[MANIFEST]);mInv.name=mOld.name;mInv.runtime=mOld.runtime;
 for(const u of mInv.units)u.sha256=H.identity(before[UP+u.path]).sha256;
 need(encode(mInv)===before[MANIFEST],"whole manifest inverse with all64 records/expected object fields retained");
 const defs=raw=>new Map(completePythonDefinitions(raw).filter(x=>x.kind==="def").map(x=>[x.name,x.body]));
 const program=fixed(I.program),parent=fixed(I.parent_program),pd=defs(program),ad=defs(parent),tdefs=defs(cap["TRANSFORM.py"]),jdefs=defs(cap["rebuild.py"]);
 for(const n of ["require","identity","initial_read","module"])need(pd.get(n)===ad.get(n),"complete unchanged IO helper:"+n);
 need(tdefs.has("transform_fourteen")&&tdefs.has("verify_optin5_scope")&&jdefs.has("verify_fourteen_scope"),"real original source helper interfaces exist");
 const required=[
 'parent = A.read_source(*adamw_binding, recovery_output, source_output,',
 'require(len(adamw_binding) == 6',
 'return root, A, R, adamw_binding, I, input_fact',
 'historical = A.check_sources(MB, R, recovery_output / "parent82", main)',
 'prior = A.check_sources(B, R, adamw_output / "source82", before)',
 'candidate = A.check_sources(B, R, output / "source82", after)',
 'scope = J.verify_fourteen_scope(root / D["original_capsule_prefix"], V,',
 'helper, six, wrappers, proof, inlined, inline_proof = T.transform_fourteen(',
 'J.enc(proof) == original[V["effect_proof"]["path"]]',
 'and J.enc(inline_proof) == original[V["inline_proof"]["path"]]',
 'actual = T.verify_optin5_scope({n: b.decode() for n, b in parsed["definitions"].items()})',
 'wanted["all_definition_callers_checked"] = count',
 'imports = C.import_complete_client(R, output, D["client14"])',
 'raw == R.encode(value) and R.same(R.decode(raw), value)',
 'return read_source(root, A, R, adamw_binding, I, input_fact,',
 '"source-output", "client-output", "adamw-output", "output"',
 'sys.stdout.buffer.write(bound[2].encode(result))'
 ];
 for(const s of required)need(program.includes(s),"complete production API/source gate:"+s);
 need(!program.includes("J.parent(")&&!program.includes("J.cold(")&&!program.includes("J.prepare_variant(")&&!program.includes("subprocess"),"no original4376/native acceptance or child execution substituted");
 need(pd.get("run_source").includes("for base in (root, recovery_output, source_output, client_output, adamw_output)")&&pd.get("main").includes("*bound, *previous, output"),"fresh five-root separation and exact11-position run/read interface");
 const clientPy=Object.entries(clients).map(([name,b])=>({name,identity:H.identity(b),complete_declarations:completePythonDefinitions(b).length}));
 need(clientPy.length===14&&clientPy.reduce((n,p)=>n+p.identity.bytes,0)===344707,"all14 complete AdamW public modules retained");
 const all=[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 return {schema:"heptatorch.main-f32-current86-adamw-fourteen-forward.complete-hosted-review.v1",status:"PASS_COMPLETE_FOURTEEN_FORWARD_SOURCE_COMPOSITION_HOSTED_REVIEW",input:INPUT,program:I.program,derivation:I.derivation,parent_READY:I.parent_ready,parent_sealed_evidence:{...PARENT_PROOFS,prior_checks:43917,prior_whole_reads:310,reexecuted_in_this_review:false},independent_semantic_evidence:{review:SEMANTIC_PEER[0],finding:SEMANTIC_PEER[1],entry:SEMANTIC_PEER[2],prior_checks:62689,prior_whole_blobs:81,reexecuted_in_this_review:false},check_count:checks.length,whole_read_count:all.length,whole_read_bytes:all.reduce((n,p)=>n+p.bytes,0),whole_reads:all,source_runtime:D.after_runtime,source_counts:D.after_counts,source82_changed:changed,source82_unchanged:79,complete64_modules:B.records,complete_module_dependencies:B.dependencies,all4394_old_complete_headers_ABIs_and_owners_preserved:true,other4384_function_bodies_unchanged:true,all9_current86_repairs_preserved:true,whole_AdamW_reduce_and_unit19_preserved:true,existing_six_wrappers_unchanged:true,original4374_scope_preserved:true,current_scope_populations:[4394,4395],current_scope_execution_is_pending_CPython:true,original_effect_transform_execution_is_pending_CPython:true,all14_clients_whole_unchanged:true,complete_client14:clientPy,original14_limits:E.limits,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,actual_Torch:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,independent_capsule_image_savings_transferred:false,old_logs_or_artifacts_requested:false,refs_written:false};
}
