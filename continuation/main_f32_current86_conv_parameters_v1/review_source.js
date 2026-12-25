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


function restoreCompleteConvParent(I, fixed, H, need, equal){
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json";
 const PD=JSON.parse(fixed(I.derivation)),FI=JSON.parse(fixed(I.parent_input)),FD=JSON.parse(fixed(FI.derivation));
 const AI=JSON.parse(fixed(FI.parent_input)),AD=JSON.parse(fixed(AI.derivation)),CI=JSON.parse(fixed(AI.parent_input)),CD=JSON.parse(fixed(CI.derivation)),SI=JSON.parse(fixed(CI.parent_input)),SD=JSON.parse(fixed(SI.derivation)),RI=JSON.parse(fixed(FD.original_recovery_input));
 const originalManifest=JSON.parse(fixed(RI.history.export_manifest)),source={};
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 for(const[n,row]of Object.entries(originalManifest.domains.parent82)){
  if(n===RUNTIME)continue;let offset=0;const chunks=[];
  for(const part of row.parts){need(part.offset===offset,"whole original part offset:"+n);const pin=RI.parts[part.blob_sha];need(pin&&equal(id3(pin),id3(part)),"whole original part identity");chunks.push(fixed(pin));offset+=part.bytes;}
  const raw=chunks.join("");need(offset===row.original.bytes&&equal(H.identity(raw),id3(row.original))&&equal(H.identity(raw),FD.original_main_source82[n]),"complete original source file:"+n);source[n]=raw;
 }
 const pm=JSON.parse(fixed(PD.source4393_parts));let offset=0;
 source[RUNTIME]=pm.parts.map((p,i)=>{need(p.ordinal===i&&p.byte_offset===offset,"whole4393 part order");const raw=fixed(p.pin);offset+=p.pin.bytes;return raw;}).join("");
 need(offset===SD.after_runtime.bytes&&equal(H.identity(source[RUNTIME]),SD.after_runtime),"complete4393 aggregate");
 for(const row of SD.after_file_pins.units)source[row.source_path]=fixed(row.pin);
 source["tools/current_runtime/build.py"]=fixed(SD.after_file_pins.builder);source[MANIFEST]=fixed(SD.after_file_pins.manifest);
 const replace=(raw,b,a,label)=>{need(b&&a&&b!==a&&raw.split(b).length===2,"unique whole predecessor:"+label);const out=raw.replace(b,a);need(out.split(a).length===2&&out.replace(a,b)===raw,"whole local inverse:"+label);return out;};
 for(const D of [AD,FD,PD]){
  const prior=source[RUNTIME];for(const row of D.changed_functions)source[RUNTIME]=replace(source[RUNTIME],fixed(row.before),fixed(row.after),"ancestor:"+row.name);
  for(const row of D.added_functions||[D.added_function])source[RUNTIME]+=fixed(row.definition);
  need(equal(H.identity(source[RUNTIME]),D.after_runtime),"whole retained ancestor aggregate");
  let inverse=source[RUNTIME];for(const row of (D.added_functions||[D.added_function]).slice().reverse()){const b=fixed(row.definition);need(inverse.endsWith(b),"complete appended ancestor inverse");inverse=inverse.slice(0,-b.length);}for(const row of D.changed_functions.slice().reverse())inverse=replace(inverse,fixed(row.after),fixed(row.before),"ancestor inverse:"+row.name);
  need(inverse===prior,"complete ancestor aggregate inverse");
  for(const row of D.after_files)if(row.domain!=="client14")source[row.source_path]=fixed(row.pin);
  for(const[n,b]of Object.entries(source))need(equal(H.identity(b),D.source82_after[n]),"whole ancestor source identity:"+n);
 }
 const clients={};for(const row of CD.after_files)clients[row.name]=fixed(row.pin);
 for(const row of AD.after_files)if(row.domain==="client14")clients[row.source_path]=fixed(row.pin);
 for(const[n,b]of Object.entries(clients))need(equal(H.identity(b),PD.client14[n]),"whole current client:"+n);
 need(Object.keys(source).length===82&&Object.keys(clients).length===14,"separate complete82 and14 domains");
 return {source,clients,parent_derivation:PD};
}

function auditSelectedCalls(parsed,names,need,equal){
 const rows=[];
 for(const name of names){const raw=parsed.definitions[name],sig=parsed.signatures[name],ms=[...raw.matchAll(/^block (\w+)\(([^()]*)\)\n/gm)];let calls=0;
  const head=/^fn \w+\(([^()]*)\).*entry\((\w+)\)\n/.exec(raw);need(head,"complete selected function header");
  const blocks={};for(let i=0;i<ms.length;i++){const m=ms[i],params=m[2]?m[2].split(",").map(s=>s.split(":")):[],end=i+1<ms.length?ms[i+1].index:raw.length-4,lines=raw.slice(m.index+m[0].length,end).match(/[^\n]*\n/g)||[];blocks[m[1]]={params,lines};}
  need(equal(blocks[head[2]].params.map(x=>x[1]),sig[0])&&equal(sig[1],["u64"]),"exact selected entry/results");
  for(const bn of Object.keys(blocks)){const b=blocks[bn],env=Object.fromEntries(b.params);for(const line of b.lines.slice(0,-1)){const m=/^  (\w+):(\w+) = (\S+)\(([^()]*)\)(?: (\{.*\}))?\n$/.exec(line);need(m,"complete selected operation");const args=m[4]?m[4].split(","):[];need(args.every(a=>Object.hasOwn(env,a)),"selected local SSA");
    if(m[3]==="call"){const target=JSON.parse(m[5]).function,s=parsed.signatures[target];need(s&&equal(args.map(a=>env[a]),s[0])&&equal([m[2]],s[1])&&s[2].every(e=>sig[2].includes(e)),"complete call ABI/effects:"+name+"/"+target);calls++;}
    env[m[1]]=m[2];}}
  rows.push({name,functions:1,blocks:ms.length,complete_call_ABIs_checked:calls,whole_source_ABI_effects:true});
 }
 return rows;
}
function reviewWholeUnits(source,runtime,H,need,equal){
 const UP="tools/current_runtime/source/",manifest=JSON.parse(source[UP+"manifest.json"]),records=[],units={},owners={},providers={},dependencies={};let external=0;
 need(manifest.units.length===64&&manifest.units[0].name==="rng03"&&manifest.units.at(-1).name==="owners","all64 ordered units");
 for(const u of manifest.units){const body=source[UP+u.path],p=parseCompleteHIA(body,true),identity=H.identity(body);need(identity.sha256===u.sha256,"full manifest unit identity:"+u.name);
  units[u.name]=p;for(const n of p.exports){need(!providers[n],"unique global export");providers[n]={owner:u.name,sig:p.signatures[n]};}
  if(!["rng03","owners"].includes(u.name))for(const n of p.order){need(!owners[n]&&p.definitions[n]===runtime.definitions[n],"whole unique runtime owner:"+n);owners[n]=u.name;}
  let x=0;for(const sites of Object.values(p.callSites))for(const t of sites)if(t in p.imports)x++;external+=x;
  records.push({name:u.name,path:u.path,identity,counts:p.stats,external_calls:x});
 }
 need(equal(Object.keys(owners).sort(),[...runtime.order].sort()),"all runtime functions owned exactly once");
 for(const[n,p]of Object.entries(units)){const deps=new Set;for(const[t,sig]of Object.entries(p.imports)){const e=providers[t];need(e&&e.owner!==n&&equal(e.sig,sig),"complete provider import signature:"+n+"/"+t);deps.add(e.owner);}dependencies[n]=[...deps].sort();}
 const done=new Set,layers=[];while(done.size<64){const next=manifest.units.map(u=>u.name).filter(n=>!done.has(n)&&dependencies[n].every(d=>done.has(d)));need(next.length>0,"acyclic module layer");layers.push(next);next.forEach(n=>done.add(n));}
 return {units,owners,records,external,dependencies,layers};
}



async function reviewConvParametersSource(IO,H,PACK) {
 let checks=0;
 const need=(x,m)=>{checks++;if(!x)throw Error(m);};
 const canon=x=>x===null||typeof x!=="object"?x:Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]));
 const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const id3=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 const memo=new Map(),hash=raw=>{if(!memo.has(raw))memo.set(raw,H.identity(raw));return memo.get(raw);},HH={...H,identity:hash};
 const bodies=new Map(),facts=new Map();
 async function read(pin){
  const key=pin.path+"@"+pin.blob_sha;
  if(!bodies.has(key)){
   const raw=await IO.read(pin);need(equal(hash(raw),id3(pin)),"complete fixed input:"+pin.path);
   bodies.set(key,raw);facts.set(key,pin);
  }else need(equal(hash(bodies.get(key)),id3(pin)),"repeated complete input identity:"+pin.path);
  return bodies.get(key);
 }
 const I=JSON.parse(await read(PACK.input)),D=JSON.parse(await read(I.derivation));
 const code=await read(I.program),PI=JSON.parse(await read(I.parent_input)),PD=JSON.parse(await read(PI.derivation));
 const rawResults=[];
 for(let start=0;start<I.files.length;start+=8){
  const batch=await Promise.allSettled(I.files.slice(start,start+8).map(pin=>IO.read(pin)));
  rawResults.push(...batch);
 }
 for(let i=0;i<I.files.length;i++){
  need(rawResults[i].status==="fulfilled","whole runtime read:"+I.files[i].path);
  const pin=I.files[i],raw=rawResults[i].value,key=pin.path+"@"+pin.blob_sha;
  need(equal(hash(raw),id3(pin)),"whole runtime three identities:"+pin.path);
  need(!bodies.has(key)||bodies.get(key)===raw,"stable whole runtime:"+pin.path);
  bodies.set(key,raw);facts.set(key,pin);
 }
 const paths=I.files.map(p=>p.path);
 need(paths.length===new Set(paths).size&&paths.length===I.file_count,"exact runtime path population");
 need(I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files,"exact runtime bytes and Python census");
 const byPath=new Map(I.files.map(p=>[p.path,p]));
 const fixed=pin=>{need(byPath.has(pin.path)&&equal(byPath.get(pin.path),pin),"declared exact runtime descriptor:"+pin.path);const raw=bodies.get(pin.path+"@"+pin.blob_sha);need(typeof raw==="string"&&equal(hash(raw),id3(pin)),"whole available runtime:"+pin.path);return raw;};
 need(PI.files.length===451&&PI.python_files===53,"complete original451/53 parent");
 for(const pin of PI.files)need(equal(byPath.get(pin.path),pin),"every original451 whole input preserved:"+pin.path);
 need(equal(I.parent_program,D.parent_program)&&equal(I.parent_input,D.parent_input)&&equal(I.parent_ready,D.parent_ready),"fixed complete parent descriptors");
 need(equal(PD.after_runtime,D.before_runtime)&&equal(PD.source82_after,D.source82_before)&&equal(PD.client14,D.client14),"complete source82/current14 parent identity contract");
 need(equal(PD.after_files,D.parent_after_files)&&D.parent_after_files.length===5,"five complete original parent after files");
 for(const row of D.parent_after_files)fixed(row.pin);
 need(I.schema==="heptatorch.main-f32-current86.conv-parameters.input.v1"&&I.profile===D.profile,"independent fixed input profile");
 need(equal(I.source_runtime,D.after_runtime)&&equal(I.source_counts,D.after_counts)&&equal(I.source82,D.source82_after)&&equal(I.client14,D.client14)&&equal(I.original14_limits,D.original14_limits)&&equal(D.original14_limits,PI.original14_limits)&&Object.keys(D.original14_limits).length===14,"complete fixed output census and14 unchanged limits");
 need(D.original_capsules.length===2&&D.original_capsules.map(x=>x.role).join(",")==="mode,post_mode","exact ordered original capsules");
 const originals={};for(const c of D.original_capsules)for(const [path,pin]of Object.entries(c.files)){need(path===pin.path&&path.startsWith(c.prefix),"declared capsule path");originals[path]={pin,raw:fixed(pin)};}
 const capsulePrefixes=D.original_capsules.map(c=>c.prefix),parseUnit=raw=>parseCompleteHIA(raw,true);
 const parentUnitPath=D.changed_function.source_path,parentUnitPin=D.parent_after_files.find(r=>r.source_path===parentUnitPath).pin,parentUnit=fixed(parentUnitPin),pu=parseUnit(parentUnit);
 const projectionCode=await read(PACK.projection_review),audit=Function(projectionCode+";return auditConvParameterChain;")();
 const projection=audit(originals,capsulePrefixes,HH,need,equal,pu.signatures);
 need(projection.whole_source_delta===-1316&&projection.edge_arguments_removed.join(",")==="29,32","same bounded original projection population");
 const helper=D.changed_function.name;
 need(helper===projection.helper&&equal(D.changed_function.before,projection.states[0])&&equal(D.changed_function.middle,projection.states[1])&&equal(D.changed_function.after,projection.states[2]),"all three complete helper states");
 const localBefore=originals[capsulePrefixes[0]+"functions/before/"+helper+".hepta"].raw;
 const localMiddle=originals[capsulePrefixes[0]+"functions/after/"+helper+".hepta"].raw;
 const localAfter=originals[capsulePrefixes[1]+"functions/after/"+helper+".hepta"].raw;
 need(pu.definitions[helper]===localBefore,"complete actual parent unit helper");
 const repl=(raw,b,a,label)=>{need(b&&a&&b!==a&&raw.split(b).length===2,"one complete predecessor:"+label);const result=raw.replace(b,a);need(result.split(a).length===2&&result.replace(a,b)===raw,"complete inverse:"+label);return result;};
 const targetUnit=repl(repl(parentUnit,localBefore,localMiddle,"mode-unit"),localMiddle,localAfter,"post-mode-unit");
 const unitAfterPin=D.after_files.find(r=>r.source_path===parentUnitPath).pin;
 need(targetUnit===fixed(unitAfterPin),"whole fixed resulting unit19");
 const nu=parseUnit(targetUnit);need(equal(pu.imports,nu.imports)&&equal(pu.exports,nu.exports)&&equal(pu.signatures,nu.signatures)&&equal(pu.order,nu.order),"whole unit ABI and order unchanged");
 for(const n of pu.order)if(n!==helper)need(pu.definitions[n]===nu.definitions[n],"all104 other unit19 bodies:"+n);
 const restored=restoreCompleteConvParent(JSON.parse(fixed(PI.parent_input)),fixed,HH,need,equal);
 let source=restored.source;const clients=restored.clients;
 need(equal(hash(source["tools/current_runtime/source/runtime.hepta"]),PD.before_runtime),"complete original Conv4396 before remaining9");
 for(const row of PD.changed_functions)source["tools/current_runtime/source/runtime.hepta"]=repl(source["tools/current_runtime/source/runtime.hepta"],fixed(row.before),fixed(row.after),"remaining9:"+row.name);
 for(const row of PD.after_files)source[row.source_path]=fixed(row.pin);
 for(const [n,b]of Object.entries(source))need(equal(hash(b),D.source82_before[n]),"complete remaining9 parent source:"+n);
 for(const [n,b]of Object.entries(clients))need(equal(hash(b),D.client14[n]),"complete unchanged current14:"+n);
 need(Object.keys(source).length===82&&Object.keys(clients).length===14,"separate complete source82 and public14");
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json",SOURCE="tools/current_runtime/source/";
 const priorAggregate=source[RUNTIME];need(equal(hash(priorAggregate),D.before_runtime),"complete current4396 aggregate identity");
 const current=parseCompleteHIA(priorAggregate,false,false);
 const oldSignatures=current.signatures,oldOrder=current.order,oldBodies=current.definitions;
 const afterAggregate=repl(repl(priorAggregate,localBefore,localMiddle,"mode-runtime"),localMiddle,localAfter,"post-mode-runtime");
 need(equal(hash(afterAggregate),D.after_runtime),"whole candidate aggregate three identities");
 const afterSource={...source,[RUNTIME]:afterAggregate,[parentUnitPath]:targetUnit};
 const manifest=JSON.parse(source[MANIFEST]);manifest.name+=D.manifest_name_suffix;
 for(const k of ["functions","blocks","instructions"])manifest.runtime[k]=D.after_counts[k];manifest.runtime.sha256=hash(afterAggregate).sha256;
 for(const u of manifest.units)u.sha256=hash(afterSource[SOURCE+u.path]).sha256;
 const enc=x=>JSON.stringify(canon(x),null,2)+"\n";afterSource[MANIFEST]=enc(manifest);
 for(const row of D.after_files)need(afterSource[row.source_path]===fixed(row.pin),"whole physical after file:"+row.source_path);
 for(const [n,b]of Object.entries(afterSource))need(equal(hash(b),D.source82_after[n]),"complete candidate source:"+n);
 need(equal(Object.keys(source).filter(n=>source[n]!==afterSource[n]).sort(),D.changed_source_paths.slice().sort())&&D.changed_source_paths.length===3,"exact three changed source files");
 const afterParsed=parseCompleteHIA(afterAggregate,false,false);
 need(equal(afterParsed.signatures,oldSignatures)&&equal(afterParsed.order,oldOrder),"all original4396 function ABIs and order");
 for(const n of oldOrder)if(n!==helper)need(oldBodies[n]===afterParsed.definitions[n],"all4395 other complete functions:"+n);
 need(oldOrder.length===4396&&afterParsed.stats.blocks===44803&&afterParsed.stats.instructions===208973,"complete unchanged source counts");
 const inverseAggregate=repl(repl(afterAggregate,localAfter,localMiddle,"post-mode-full-inverse"),localMiddle,localBefore,"mode-full-inverse");
 need(inverseAggregate===priorAggregate,"whole runtime inverse");
 const inverse={...afterSource,[RUNTIME]:inverseAggregate,[parentUnitPath]:parentUnit},im=JSON.parse(afterSource[MANIFEST]);
 need(im.name.endsWith(D.manifest_name_suffix),"whole manifest suffix");im.name=im.name.slice(0,-D.manifest_name_suffix.length);im.runtime.sha256=hash(inverseAggregate).sha256;
 for(const k of ["functions","blocks","instructions"])im.runtime[k]=D.before_counts[k];for(const u of im.units)u.sha256=hash(inverse[SOURCE+u.path]).sha256;inverse[MANIFEST]=enc(im);
 for(const n of Object.keys(source))need(inverse[n]===source[n],"whole source82 inverse:"+n);

 const modules=reviewWholeUnits(afterSource,afterParsed,HH,need,equal);
 need(modules.external===24242&&equal(modules.dependencies,D.module_plan.dependencies)&&equal(modules.layers,D.module_plan.topological_layers),"all64 modules and24242 external source calls");
 need(equal(modules.records,D.module_plan.complete_units),"all64 exact module identities and counts");
 const changedUnits=Object.keys(modules.units).filter(n=>{const rec=modules.records.find(r=>r.name===n);return source[SOURCE+rec.path]!==afterSource[SOURCE+rec.path];});
 need(equal(changedUnits,["scan3920v1_19"]),"only one changed physical unit");
 const tup=x=>"("+x.map(z=>"b'"+z+"'").join(", ")+(x.length===1?",":"")+")",abi=s=>"("+s.map(tup).join(", ")+")";
 const fullScopes={};
 for(let i=0;i<2;i++){
  const cap=D.original_capsules[i],E=JSON.parse(originals[cap.prefix+"SOURCE_INDEX.json"].raw),V=Object.values(E.variants)[0],scope=JSON.parse(originals[cap.prefix+V.projection.scope.path].raw),field=i?"whole":"body",rows=[];
  for(const u of manifest.units){const parsed=modules.units[u.name];for(const n of parsed.order){const count=parsed.callSites[n].filter(t=>t===helper).length;if(count){const id=hash(parsed.definitions[n]);rows.push({owner:u.name,function:n,count,[field]:{bytes:id.bytes,sha256:id.sha256},ABI:abi(parsed.signatures[n])});}}}
  need(equal(rows,scope.all_actual_helper_callers)&&rows.length===2,"all64 complete actual callers equal original:"+cap.role);
  for(const[n,pin]of Object.entries(V.wrappers))need(afterParsed.definitions[n]===originals[cap.prefix+pin.path].raw&&oldBodies[n]===afterParsed.definitions[n],"complete original wrappers:"+n);
  need(equal(scope.literal_modes,{conv2d_tracking_core_r46_v1:0,conv_first_geometry:1})&&scope.owner===modules.owners[helper]&&V.changed[helper].typed_ABI===abi(oldSignatures[helper]),"original mode scope and helper owner/ABI");
  const history=JSON.parse(originals[cap.prefix+V.history.path].raw),review=JSON.parse(originals[cap.prefix+V.root_independent_review.path].raw);
  need(history.records.length===(i?9:8)&&history.records.filter(r=>r.exit_code!==0).length===(i?1:2),"original historical complete record/failure counts");
  for(const row of history.records){need(row.complete&&row.durable&&row.terminal&&!row.truncated,"original terminal historical record");need(equal(Object.keys(row.original_streams).sort(),["stderr","stdout"]),"both full historical stream descriptors");for(const p of Object.values(row.original_streams))need(Number.isInteger(p.bytes)&&p.sha256.length===64,"original full stream identity retained");}
  need(history.no_original_failure_erased&&history.original_complete_control_and_logs_preserved_privately&&!history.behavior_qualified,"original history qualifications retained");
  if(i){const cold=JSON.parse(originals[cap.prefix+V.cold_measurements.path].raw);need(history.original_failed_handoff_error==="KeyError: 'parent'"&&history.product_source_and_cold_unchanged_by_handoff_correction,"original post-mode failure preserved");need(review.status===V.root_review_status&&review.status.startsWith("PASS"),"original post-mode review status");need(cold.actual_text_delta===-1008&&cold.actual_image_delta===-4096&&cold.image_headroom===32768&&!cold.behavior_qualified&&!cold.cumulative_capacity_blocker_closed,"historical-only original post-mode measurements");need(equal(cold.root_review,{bytes:V.root_independent_review_original.bytes,sha256:V.root_independent_review_original.sha256})&&equal(cold.source,V.original_source)&&equal(cold.cold,V.original_cold),"original historical source/cold references");}
  else need(review.status==="PASS_ROOT_CONV_MODE_COMPLETE_SOURCE_INVERSE_AND_COLD65_REVIEW"&&review.actual_text_delta===-812&&review.actual_image_delta===0&&review.image_headroom===28672&&!review.behavior_qualified,"historical-only original mode review");
  fullScopes[cap.role]={actual_complete_callers:rows,original_scope:cap.files[cap.prefix+V.projection.scope.path],history:cap.files[cap.prefix+V.history.path],history_records:history.records.length,historical_failures:history.records.filter(r=>r.exit_code!==0).length,historical_qualifications_not_transferred:true};
 }
 for(const row of D.original9_current86_changes)need(equal(hash(afterParsed.definitions[row.name]),row.after),"all original current86 corrections:"+row.name);
 for(const row of D.retained_remaining9_functions)need(equal(hash(afterParsed.definitions[row.name]),row.after)&&oldBodies[row.name]===afterParsed.definitions[row.name],"all original remaining9 projections:"+row.name);
 need(oldBodies.reduce===afterParsed.definitions.reduce&&source[D.whole_fourteen_Silu_unit.source_path]===afterSource[D.whole_fourteen_Silu_unit.source_path],"complete AdamW reduce and14-forward retained");
 const parentCode=fixed(I.parent_program),defs=completePythonDefinitions(code),pdefs=completePythonDefinitions(parentCode),def=n=>defs.find(x=>x.name===n)?.body;
 for(const name of ["require","identity","initial_read","module"])need(def(name)===pdefs.find(x=>x.name===name).body,"whole original source utility:"+name);
 const parentTyped=pdefs.find(x=>x.name==="verify_typed").body,typedLiteral='require(len(rows) == 9, "same nine complete selected SOURCE functions")',typedAfter='require(len(rows) == 1 and names == [HELPER], "the same complete Conv helper")';
 need(parentTyped.split(typedLiteral).length===2&&def("verify_typed")===parentTyped.replace(typedLiteral,typedAfter),"complete original typed verifier with exact one-helper scope");
 for(const name of ["calculate","read_source","run_source"])need(new RegExp("def "+name+"\\(root, P, R, remaining_binding, I, input_fact, recovery_output, source_output,\\s*client_output, adamw_output, fourteen_output, conv_output, remaining_output, output\\):").test(def(name)),"real fourteen-argument entry:"+name);
 const construct=def("construct");need(construct.indexOf("parent = P.read_source(")<construct.indexOf("before = A.whole_tree(")&&construct.includes("remaining_output)")&&construct.includes("A = remaining_binding[3][3][1]"),"complete parent13 read before source transformation");
 need(def("project_helper").includes("MG.conv_projection(mread, MV[\"projection\"], before)")&&def("project_helper").includes("PG.post_mode_projection(pread, PV[\"projection\"], middle, B)"),"original projection entry points actually called");
 need(def("calculate").includes("C = remaining_binding[3][3][3][1]")&&def("calculate").includes('prior = A.check_sources(B, R, remaining_output / "source82", before)')&&def("calculate").includes('candidate = A.check_sources(B, R, output / "source82", after)')&&def("calculate").includes('C.import_complete_client(R, output, D["client14"])'),"both physical builder gates and complete original public14 import");
 need(def("verify_hia").includes('J.verify_history(root / item["prefix"], V)')&&def("read_source").includes("raw == R.encode(value) and R.same(R.decode(raw), value)"),"original historical readers and full report byte/value readback");
 need(def("read_capsules").includes('extraction["public_prefix"] + extraction["selected_function"]')&&def("read_capsules").includes('work == original, "whole historical rebuild inverse"'),"whole original extraction/rebuild gates executed");
 const originalPair=originals[D.original_capsules[0].prefix+"rebuild.py"].raw;
 let historical=fixed(D.original_pair_rebuild),historicalRows=[];
 for(const cap of D.original_capsules){const E=JSON.parse(originals[cap.prefix+"SOURCE_INDEX.json"].raw),inv=JSON.parse(originals[cap.prefix+E.rebuild_inverse.path].raw);need(equal({bytes:historical.length,sha256:hash(historical).sha256},inv.before),"whole original historical rebuild predecessor");let w=historical;for(const z of inv.edits){need(w.split(z.before).length===2,"unique original historical change");w=w.replace(z.before,z.after);}need(w===originals[cap.prefix+"rebuild.py"].raw,"whole historical rebuild forward");for(const z of inv.edits.slice().reverse()){need(w.split(z.after).length===2,"unique original historical reverse");w=w.replace(z.after,z.before);}need(w===historical,"whole historical rebuild inverse");historical=originals[cap.prefix+"rebuild.py"].raw;historicalRows.push({namespace:cap.prefix,complete_literal_changes:inv.edits.length,full_forward_inverse_equal:true});}
 const roster=JSON.parse(await read(PACK.original_paths));
 need(roster.source_commit==="405d8a3fac1789a16840ffc3b80d2ce6d41237ea"&&roster.rows.length===43,"fixed original main43 path roster");
 for(const row of roster.rows)need(equal(row.pin,byPath.get(row.pin.path))&&row.mode==="100644"&&row.pin.path===row.source_capsule+row.source_relative_path,"original whole Git path descriptor");
 const completeFacts=[...facts.values()].sort((a,b)=>a.path===b.path?(a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0):a.path<b.path?-1:1);
 return {schema:"heptatorch.main-current86.conv-parameters.hosted-review.v1",status:"PASS_COMPLETE_CONV_PARAMETERS_SOURCE_REVIEW_ONLY",checks,input:PACK.input,program:I.program,derivation:I.derivation,whole_files:completeFacts.length,whole_bytes:completeFacts.reduce((s,p)=>s+p.bytes,0),whole_inputs:completeFacts,runtime_census:{files:I.file_count,python:I.python_files,bytes:I.full_file_bytes,all451_parent_files_preserved:true},before_runtime:D.before_runtime,after_runtime:D.after_runtime,before_counts:D.before_counts,after_counts:D.after_counts,source82_after:D.source82_after,whole_client14:D.client14,projection,full_current_callers:fullScopes,historical_rebuilds:historicalRows,module_records:modules.records,module_dependencies:modules.dependencies,module_layers:modules.layers,changed_units:changedUnits,source_deltas:D.source_deltas,parent_after_files:D.parent_after_files,boundaries:{hosted_JavaScript_source_review:true,original_projection_algorithms_evaluated_in_JavaScript:true,production_calls_original_Python_transforms:true,actual_CPython_executed:false,actual_compiler_executed:false,actual_linker_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification_transferred:false,native_image_savings_not_measured:true,all14_limits_unchanged:true,no_new_runtime_test_population:true,parent_complete_main_entries_not_reexecuted:true,Pool_not_included:true,refs_written:false}};
}
