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

async function runMainF32Current86AdamWReview(IO,H) {
 const INPUT={"path":"continuation/main_f32_current86_adamw_v1/input.json","blob_sha":"dd845b5c9781571f0ccb07d673c034a4bab5f561","bytes":90232,"sha256":"557beea55a8953c33fa3f22d172ec5eadcc85c257c0d7cf057230742b34491af"},PARENT_ENTRY={"path":"continuation/main_f32_current86_client_union_v1/review_entry.js","blob_sha":"bdc1bc45e5588248a093a926791cec1b56f73039","bytes":1375,"sha256":"caff7fca263588624b473826fd1b10cb87b9d8b54bcbbb6f4524706e555510e0"},SOURCE_PEER_ENTRY={"path":"continuation/main_f32_current86_source_union_v1/adamw-source-peer-v1/replay_review.js","blob_sha":"6061e6f7d3677aa2ff3a260bc9abf2315982ae25","bytes":1081,"sha256":"55b4da49c4d9f3df1a5a7386b34645f682b6c147850bcb8f541e8277115103d5"};
 const checks=[],reads=new Map(),raws=new Map();
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;}
 const encode=v=>JSON.stringify(sorted(v),null,2)+"\n";
 async function read(pin){const raw=await IO.read(pin);if(!equal(H.identity(raw),id3(pin)))throw Error("complete three-identity read:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);raws.set(pin.path,raw);return raw;}
 const inherited={...IO,read};
 const I=JSON.parse(await read(INPUT));
 const PARENT_REVIEW={"path":"continuation/main_f32_current86_client_union_v1/review_client.js","blob_sha":"25ed474651c3a9bea73a272e07f5dce701e663fd","bytes":14903,"sha256":"1ae224d9b28852a609d43459c837e04a2d40e5c141ffe538383cf2e62f323e97"},PARENT_FINDING={"path":"continuation/main_f32_current86_client_union_v1/complete-hosted-finding.json","blob_sha":"be2a1e8df1147489cee8a7f4f9376ada292e88b8","bytes":609358,"sha256":"77bbd9ff6099469f50128b8eaccd3def70e869e28802a00b0567aac77d31b658"},SOURCE_PEER_REVIEW={"path":"continuation/main_f32_current86_source_union_v1/adamw-source-peer-v1/review_source.js","blob_sha":"fa1416c3d3c36b35877d7db6da68c0fccb1d0a44","bytes":49356,"sha256":"b1625916a0670d691d3905586843f6c9f241032083afb0fb84c57fb2b40f008f"},SOURCE_PEER_FINDING={"path":"continuation/main_f32_current86_source_union_v1/adamw-source-peer-v1/findings.json","blob_sha":"08655073b9042d89ca7ce97e7ac8764db58f034a","bytes":83687,"sha256":"7d887ac3a8b8ac8f01ae0874a82082d6ef2c0bc86802b5541ec9e24889ad04fa"};
 await read(PARENT_ENTRY);await read(PARENT_REVIEW);
 const priorParent=JSON.parse(await read(PARENT_FINDING));
 need(priorParent.status==="PASS_COMPLETE_PUBLIC_SOURCE_COMPOSITION_HOSTED_REVIEW"&&priorParent.source_public_client_merge_complete===true&&priorParent.check_count===708,"fixed complete previously sealed parent evidence");
 const parent={entry:PARENT_ENTRY,review:PARENT_REVIEW,finding:PARENT_FINDING,prior_check_count:priorParent.check_count,prior_whole_read_count:priorParent.whole_read_count,reexecuted_in_this_review:false};
 await read(SOURCE_PEER_ENTRY);await read(SOURCE_PEER_REVIEW);
 const sourcePeer=JSON.parse(await read(SOURCE_PEER_FINDING));
 need(sourcePeer.status==="PASS_WITHIN_SOURCE_REVIEW_SCOPE"&&sourcePeer.top_level_checks===9337&&sourcePeer.observed_complete_read_count===78,"fixed complete previously sealed independent source evidence");
 need(I.schema==="heptatorch.main-f32-current86-adamw.input.v1"&&I.profile==="main-f32-current86-adamw-public-source-v1","independent AdamW source profile");
 need(I.files.length===I.file_count&&I.file_count===303&&new Set(I.files.map(p=>p.path)).size===303&&I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0),"complete303 fixed runtime census");
 for(let i=0;i<I.files.length;i+=8){const pins=I.files.slice(i,i+8),result=await Promise.allSettled(pins.map(read));for(let j=0;j<pins.length;j++){if(result[j].status!=="fulfilled")throw result[j].reason;need(equal(H.identity(result[j].value),id3(pins[j])),"whole runtime:"+pins[j].path);}}
 const fixed=pin=>{const raw=raws.get(pin.path);need(typeof raw==="string"&&equal(H.identity(raw),id3(pin)),"fixed role:"+pin.path);return raw;};
 const D=JSON.parse(fixed(I.derivation)),CI=JSON.parse(fixed(I.parent_input)),CD=JSON.parse(fixed(CI.derivation)),SI=JSON.parse(fixed(CI.parent_input)),SD=JSON.parse(fixed(SI.derivation)),RI=JSON.parse(fixed(SI.recovery_input));
 need(equal(I.parent_program,CI.program)&&equal(D.parent_client_program,I.parent_program)&&equal(D.parent_client_input,I.parent_input),"complete parent producer/input binding");
 for(const pin of CI.files)need(equal(I.files.find(p=>p.path===pin.path),pin),"each frozen client runtime pin retained");
 need(equal(D.source82_before,SD.source82_after)&&equal(D.client14_before,CD.after_client14)&&equal(D.before_runtime,SD.after_runtime),"complete source82/client14 parent domains");
 const seed=JSON.parse(fixed(D.root_seed));
 need(equal(seed.source_metrics.runtime,D.after_runtime),"exact published root-seed aggregate");
 const cap=Object.fromEntries(Object.entries(D.original_capsule_files).map(([name,pin])=>[name,fixed(pin)]));
 need(Object.keys(cap).length===49&&cap["SOURCE_INDEX.json"]===fixed(D.original_source_index),"all49 complete original capsule scope inputs");
 const E=JSON.parse(cap["SOURCE_INDEX.json"]);
 need(equal(E.limits,I.original14_limits)&&equal(E.limits,D.original14_limits)&&Object.keys(E.limits).length===14,"all14 original limits unchanged");
 const originalManifest=JSON.parse(fixed(RI.history.export_manifest));
 const before={};
 for(const[name,row]of Object.entries(originalManifest.domains.parent82)){
  let offset=0;const pieces=[];
  for(const part of row.parts){need(part.offset===offset,"complete source82 interval:"+name);const pin=RI.parts[part.blob_sha];need(pin&&equal(id3(pin),id3(part)),"exact immutable original source part");pieces.push(fixed(pin));offset+=part.bytes;}
  const raw=pieces.join("");need(equal(H.identity(raw),id3(row.original))&&equal(H.identity(raw),RI.logical.parent82[name]),"complete rejoined original parent file:"+name);before[name]=raw;
 }
 const parts=JSON.parse(fixed(SD.after_parts));let off=0;
 const aggregate=parts.parts.map((row,i)=>{need(row.ordinal===i&&row.byte_offset===off,"complete4393 part order");const raw=fixed(row.pin);off+=row.pin.bytes;return raw;}).join("");
 need(equal(H.identity(aggregate),SD.after_runtime)&&off===SD.after_runtime.bytes,"whole4393 aggregate reconstructed without agent cache");
 before["tools/current_runtime/source/runtime.hepta"]=aggregate;
 for(const row of SD.after_file_pins.units)before[row.source_path]=fixed(row.pin);
 before["tools/current_runtime/build.py"]=fixed(SD.after_file_pins.builder);
 before["tools/current_runtime/source/manifest.json"]=fixed(SD.after_file_pins.manifest);
 need(Object.keys(before).length===82,"complete original82 source domain");
 for(const[name,raw]of Object.entries(before))need(equal(H.identity(raw),D.source82_before[name]),"whole4393 source identity:"+name);
 const clients={};for(const row of CD.after_files)clients[row.name]=fixed(row.pin);
 need(Object.keys(clients).length===14,"complete merged public14");
 for(const[name,raw]of Object.entries(clients))need(equal(H.identity(raw),D.client14_before[name]),"whole merged parent client identity:"+name);
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json",UP="tools/current_runtime/source/",OPTIM="heptatorch/optim.py";
 function replace(raw,b,a,label){need(b&&a&&b!==a&&raw.split(b).length===2,"unique whole before:"+label);const result=raw.replace(b,a);need(result.split(a).length===2&&result.replace(a,b)===raw,"whole local inverse:"+label);return result;}
 const after={...before};
 const old=parseCompleteHIA(before[RUNTIME],false,false);
 need(Object.keys(E.changed).length===7&&Object.keys(E.added).length===1,"original7+1 source increment");
 for(const[name,row]of Object.entries(E.changed)){const b=cap[row.before.path],a=cap[row.after.path];need(old.definitions[name]===b,"complete original function before:"+name);after[RUNTIME]=replace(after[RUNTIME],b,a,name);}
 for(const[name,row]of Object.entries(E.added)){need(!(name in old.definitions),"new helper absent in all4393");after[RUNTIME]+=cap[row.definition.path];}
 for(const[owner,operations]of Object.entries(D.unit_header_operations)){
  const name=UP+"units/"+owner+".hepta";let raw=before[name];
  for(const[n,row]of Object.entries(E.changed))if(row.owner===owner)raw=replace(raw,cap[row.before.path],cap[row.after.path],"unit:"+n);
  for(const operation of operations){need(operation.count===1,"unit header count exactly1");raw=replace(raw,operation.before,operation.after,"header:"+owner);}
  for(const[n,row]of Object.entries(E.added))if(row.owner===owner)raw+=cap[row.definition.path];
  after[name]=raw;
 }
 const mf=JSON.parse(before[MANIFEST]);mf.name+=D.manifest_name_suffix;
 for(const k of ["functions","blocks","instructions"])mf.runtime[k]=D.after_counts[k];
 mf.runtime.sha256=H.identity(after[RUNTIME]).sha256;
 for(const u of mf.units)u.sha256=H.identity(after[UP+u.path]).sha256;
 after[MANIFEST]=encode(mf);
 need(equal(H.identity(after[RUNTIME]),D.after_runtime),"whole4394 aggregate exact root identity");
 const following={...clients},append=cap[E.adamw_append.path];following[OPTIM]+=append;
 need(append.length===934&&following[OPTIM].length===39111&&following[OPTIM].slice(0,-934)===clients[OPTIM],"whole original934-byte AdamW append inverse");
 for(const row of D.after_files){const tree=row.domain==="client14"?following:after;need(tree[row.source_path]===fixed(row.pin),"whole derived output equals original immutable body:"+row.source_path);}
 for(const[name,raw]of Object.entries(after))need(equal(H.identity(raw),D.source82_after[name]),"complete derived source82 identity:"+name);
 for(const[name,raw]of Object.entries(following))need(equal(H.identity(raw),D.client14_after[name]),"complete derived public14 identity:"+name);
 const changedSource=Object.keys(before).filter(n=>before[n]!==after[n]).sort(),changedClient=Object.keys(clients).filter(n=>clients[n]!==following[n]);
 need(equal(changedSource,[...D.changed_source_paths].sort())&&changedSource.length===4&&82-changedSource.length===78,"exact4 changed and78 retained whole source files");
 need(equal(changedClient,[OPTIM]),"exact13 retained whole public files");
 const candidate=parseCompleteHIA(after[RUNTIME],false,false);
 need(candidate.stats.functions===4394&&candidate.stats.blocks===44920&&candidate.stats.instructions===209319,"exact complete new function/block/instruction census");
 need(old.stats.functions===4393&&old.stats.blocks===44939&&old.stats.instructions===209423,"complete original4393 census");
 let oldPreserved=0;for(const n of old.order){need(equal(old.signatures[n],candidate.signatures[n]),"complete old ABI:"+n);if(!(n in E.changed)){need(old.definitions[n]===candidate.definitions[n],"complete retained body:"+n);oldPreserved++;}}
 need(oldPreserved===4386&&equal(candidate.order,[...old.order,...Object.keys(E.added)]),"whole4386 retained bodies and original function order");
 for(const row of D.original9_current86_changes)need(equal(H.identity(candidate.definitions[row.name]),row.after),"whole current86 prior repair:"+row.name);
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
 need(A.external===24362&&B.external===24330&&equal(A.dependencies,B.dependencies)&&equal(B.dependencies,D.module_plan.dependencies),"whole new24330 source calls and identical64 dependency edges");
 need(equal(B.records,D.module_plan.complete_units)&&equal(B.layers,D.module_plan.topological_layers),"complete64 derived module records and layers");
 for(const name of Object.keys(A.units)){
  const a=A.units[name],b=B.units[name];
  need(equal(b.exports.filter(n=>a.exports.includes(n)),a.exports),"all old export relative order:"+name);
  need(equal(Object.keys(a.imports).filter(n=>!(n in b.imports)).sort(),[...(E.removed_imports[name]||[])].sort())&&equal(Object.keys(b.imports).filter(n=>!(n in a.imports)).sort(),[...(E.added_imports[name]||[])].sort()),"exact original import changes:"+name);
  for(const target of Object.keys(a.imports).filter(n=>n in b.imports))need(equal(a.signatures[target],b.signatures[target]),"retained complete external signature:"+name+"/"+target);
  for(const target of Object.keys(a.imports).filter(n=>!(n in b.imports)))need(Object.values(a.callSites).every(sites=>!sites.includes(target)),"removed import originally unused:"+target);
  if(!D.module_plan.changed_units.includes(name))need(before[UP+"units/"+name+".hepta"]===after[UP+"units/"+name+".hepta"],"all62 other complete units unchanged:"+name);
 }
 for(const n of old.order)need(A.owners[n]===B.owners[n],"all4393 original function owners:"+n);
 for(const[name,row]of Object.entries(E.changed))need(B.owners[name]===row.owner&&candidate.definitions[name]===cap[row.after.path],"original whole changed function and owner:"+name);
 for(const[name,row]of Object.entries(E.added))need(B.owners[name]===row.owner&&candidate.definitions[name]===cap[row.definition.path],"original whole new function and owner:"+name);
 const scope=JSON.parse(cap[E.forward_scope.path]);
 for(const[name,row]of Object.entries(scope.functions)){
  const actual=old.order.filter(n=>old.callSites[n].includes(name)).sort();
  need(equal(actual,row.actual_callers)&&actual.length===1&&old.definitions[actual[0]]===candidate.definitions[actual[0]]&&old.definitions[actual[0]]===cap[row.complete_gate.path]&&old.definitions[name]===cap[row.function.path],"all actual whole F32 caller/gate:"+name);
 }
 for(const collection of [E.unchanged_helpers,E.reduce_caller_bodies])for(const[name,pin]of Object.entries(collection))need(old.definitions[name]===candidate.definitions[name]&&old.definitions[name]===cap[pin.path],"original whole helper/caller:"+name);
 need(equal(old.order.filter(n=>old.callSites[n].includes("reduce")).sort(),E.reduce_callers),"complete original reduce caller set");
 need(replace(old.definitions.reduce,cap[E.sum_block_before.path],cap[E.sum_block_after.path],"whole reduce control delta")===candidate.definitions.reduce,"exact original reduce delta");
 let inverse=after[RUNTIME];for(const row of Object.values(E.added).reverse()){const body=cap[row.definition.path];need(inverse.endsWith(body),"whole helper suffix");inverse=inverse.slice(0,-body.length);}
 for(const row of Object.values(E.changed).reverse())inverse=replace(inverse,cap[row.after.path],cap[row.before.path],"whole function inverse");
 need(inverse===before[RUNTIME],"complete aggregate inverse to4393");
 for(const[owner,operations]of Object.entries(D.unit_header_operations)){
  const name=UP+"units/"+owner+".hepta";let raw=after[name];
  for(const row of Object.values(E.added).reverse())if(row.owner===owner){const body=cap[row.definition.path];need(raw.endsWith(body),"unit complete helper suffix");raw=raw.slice(0,-body.length);}
  for(const op of [...operations].reverse())raw=replace(raw,op.after,op.before,"complete header inverse");
  for(const row of Object.values(E.changed).reverse())if(row.owner===owner)raw=replace(raw,cap[row.after.path],cap[row.before.path],"complete unit function inverse");
  need(raw===before[name],"entire changed unit inverse");
 }
 const invManifest=JSON.parse(after[MANIFEST]);invManifest.name=JSON.parse(before[MANIFEST]).name;invManifest.runtime=JSON.parse(before[MANIFEST]).runtime;
 for(const u of invManifest.units)u.sha256=H.identity(before[UP+u.path]).sha256;
 need(encode(invManifest)===before[MANIFEST],"entire manifest inverse preserving all64 records");
 const defs=raw=>new Map(completePythonDefinitions(raw).filter(x=>x.kind==="def").map(x=>[x.name,x.body]));
 const classes=raw=>completePythonDefinitions(raw).filter(x=>x.kind==="class").map(x=>x.name);
 const pDefs=defs(clients[OPTIM]),aDefs=defs(following[OPTIM]);
 for(const[name,body]of pDefs)need(aDefs.get(name)===body,"entire original optimizer function:"+name);
 need(equal([...aDefs.keys()].filter(n=>!pDefs.has(n)),["AdamW.__init__","AdamW.load_state_dict"])&&equal(classes(following[OPTIM]).filter(n=>!classes(clients[OPTIM]).includes(n)),["AdamW"]),"only original AdamW class/two methods appended");
 const program=fixed(I.program),parentCode=fixed(I.parent_program),pd=defs(program),cd=defs(parentCode);
 for(const n of ["require","identity","initial_read","module"])need(pd.get(n)===cd.get(n),"original complete IO function:"+n);
 const calls=[
  'parent = C.read_client(*client_binding, recovery_output, source_output, client_output)',
  'old_state = check_sources(B, R, client_output / "source82", before)',
  'new_state = check_sources(B, R, output / "source82", after)',
  'helper, wrappers, proof = T.transform_shared(bodies)',
  'typed = J.typed_whole(B, new_raw, new_reduce)',
  'J.enc(proof) == original[E["forward_effect_proof"]["path"]]',
  'imports = C.import_complete_client(R, output, D["client14_after"])',
  'raw == R.encode(value) and R.same(R.decode(raw), value)',
  'return root, C, R, client_binding, I, input_fact',
  'return read_source(root, C, R, client_binding, I, input_fact,',
 ];
 for(const call of calls)need(program.includes(call),"complete production original API call:"+call);
 need(!program.includes("J.sources(")&&!program.includes("J.cold(")&&!program.includes("J.parent(")&&!program.includes("subprocess"),"no old4375 source/native acceptance substituted");
 need(program.includes('require(len(client_binding) == 7')&&program.includes('complete original seven-slot client binding')&&program.includes('compile(raw, name, "exec")')&&program.includes('source_units_are_not_image_link_qualification'),"real ten-argument producer/read contract and source-only boundary");
 need(program.includes('and sum(before[n] == after[n] for n in before) == 78')&&program.includes('set(new_defs) - set(old_defs) == {"AdamW.__init__", "AdamW.load_state_dict"}'),"complete whole source/client retention gates execute");
 const all=[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 return {schema:"heptatorch.main-f32-current86-adamw.complete-hosted-review.v1",status:"PASS_COMPLETE_ADAMW_SOURCE_COMPOSITION_HOSTED_REVIEW",input:INPUT,program:I.program,derivation:I.derivation,parent_entry:PARENT_ENTRY,parent_evidence:parent,source_peer_entry:SOURCE_PEER_ENTRY,source_peer_status:sourcePeer.status,source_peer_reexecuted_in_this_review:false,source_peer_whole_reads:sourcePeer.observed_complete_read_count,source_peer_check_count:sourcePeer.top_level_checks,check_count:checks.length,whole_read_count:all.length,whole_read_bytes:all.reduce((n,p)=>n+p.bytes,0),whole_reads:all,source_runtime:D.after_runtime,source_counts:D.after_counts,source82_changed:changedSource,source82_unchanged:78,complete64_modules:B.records,complete_module_dependencies:B.dependencies,all4393_old_function_ABIs_and_owners_preserved:true,other4386_function_bodies_unchanged:true,all9_current86_repairs_preserved:true,whole_client14:D.client14_after,client_changed:changedClient,client14_bytes:Object.values(following).reduce((n,b)=>n+H.identity(b).bytes,0),AdamW_append_bytes:934,original14_limits:E.limits,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,actual_Torch:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,original4375_native_products_transferred:false,old_logs_or_artifacts_requested:false,refs_written:false};
}
