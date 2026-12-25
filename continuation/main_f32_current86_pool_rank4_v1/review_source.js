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
function restoreCompleteParametersParent(PI,fixed,H,need,equal){
 const PD=JSON.parse(fixed(PI.derivation)),RI=JSON.parse(fixed(PI.parent_input)),RD=JSON.parse(fixed(RI.derivation));
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const functionBody=id=>{const pins=PI.files.filter(p=>p.blob_sha===id.blob_sha);need(pins.length>0&&pins.every(p=>equal(id3(p),id3(id))),"complete original function locator");return fixed(pins[0]);};
 const replace=(raw,b,a,label)=>{need(b&&a&&b!==a&&raw.split(b).length===2,"whole ancestor before:"+label);const n=raw.replace(b,a);need(n.split(a).length===2&&n.replace(a,b)===raw,"whole ancestor inverse:"+label);return n;};
 const restored=restoreCompleteConvParent(JSON.parse(fixed(RI.parent_input)),fixed,H,need,equal),source=restored.source,clients=restored.clients,RUNTIME="tools/current_runtime/source/runtime.hepta";
 need(equal(H.identity(source[RUNTIME]),RD.before_runtime),"complete Conv parent before remaining9");
 for(const row of RD.changed_functions)source[RUNTIME]=replace(source[RUNTIME],fixed(row.before),fixed(row.after),"remaining9:"+row.name);
 for(const row of RD.after_files)source[row.source_path]=fixed(row.pin);
 need(equal(H.identity(source[RUNTIME]),PD.before_runtime),"complete remaining9 aggregate");
 for(const[n,b]of Object.entries(source))need(equal(H.identity(b),PD.source82_before[n]),"whole remaining9 source:"+n);
 const cf=PD.changed_function,before=functionBody(cf.before),middle=functionBody(cf.middle),after=functionBody(cf.after),previous=source[RUNTIME];
 source[RUNTIME]=replace(replace(previous,before,middle,"mode"),middle,after,"post-mode");
 need(replace(replace(source[RUNTIME],after,middle,"post inverse"),middle,before,"mode inverse")===previous,"whole parameter aggregate inverse");
 for(const row of PD.after_files)source[row.source_path]=fixed(row.pin);
 for(const[n,b]of Object.entries(source))need(equal(H.identity(b),PD.source82_after[n]),"complete parameters parent:"+n);
 for(const[n,b]of Object.entries(clients))need(equal(H.identity(b),PD.client14[n]),"unchanged complete14 client:"+n);
 need(equal(H.identity(source[RUNTIME]),PD.after_runtime),"exact complete parameters runtime");
 return{source,clients,parent_derivation:PD};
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

async function reviewPoolRank4Source(IO,H,PACK){
 let checks=0;
 const need=(x,m)=>{checks++;if(!x)throw Error(m);};
 const canon=x=>x===null||typeof x!=="object"?x:Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]));
 const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const memo=new Map(),hash=raw=>{if(!memo.has(raw))memo.set(raw,H.identity(raw));return memo.get(raw);},HH={...H,identity:hash};
 const bodies=new Map(),facts=new Map();
 async function read(pin){
  const key=pin.path+"@"+pin.blob_sha;
  if(!bodies.has(key)){const raw=await IO.read(pin);need(equal(hash(raw),id3(pin)),"complete fixed input:"+pin.path);bodies.set(key,raw);facts.set(key,pin);}
  else need(equal(hash(bodies.get(key)),id3(pin)),"complete repeated input:"+pin.path);
  return bodies.get(key);
 }
 const I=JSON.parse(await read(PACK.input)),D=JSON.parse(await read(I.derivation)),code=await read(I.program);
 const PI=JSON.parse(await read(I.parent_input)),PD=JSON.parse(await read(PI.derivation));
 for(let start=0;start<I.files.length;start+=8){
  const pins=I.files.slice(start,start+8),results=await Promise.allSettled(pins.map(p=>IO.read(p)));
  for(let i=0;i<pins.length;i++){
   const p=pins[i],r=results[i];need(r.status==="fulfilled","whole declared input:"+p.path);
   const raw=r.value,key=p.path+"@"+p.blob_sha;need(equal(hash(raw),id3(p)),"whole three identities:"+p.path);
   need(!bodies.has(key)||bodies.get(key)===raw,"complete input remained equal:"+p.path);bodies.set(key,raw);facts.set(key,p);
  }
 }
 const paths=I.files.map(p=>p.path),byPath=new Map(I.files.map(p=>[p.path,p]));
 need(paths.length===new Set(paths).size&&paths.length===I.file_count&&I.file_count===533,"exact533 unique runtime paths");
 need(I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes&&I.files.filter(p=>p.path.endsWith(".py")).length===I.python_files&&I.python_files===69,"complete runtime bytes/Python census");
 const fixed=p=>{need(equal(byPath.get(p.path),p),"exact declared descriptor:"+p.path);const b=bodies.get(p.path+"@"+p.blob_sha);need(typeof b==="string"&&equal(hash(b),id3(p)),"complete available body:"+p.path);return b;};
 need(PI.files.length===499&&PI.python_files===64,"full499 parent input domain");
 for(const pin of PI.files)need(equal(byPath.get(pin.path),pin),"each499 parent descriptor unchanged:"+pin.path);
 need(equal(I.parent_program,D.parent_program)&&equal(I.parent_input,D.parent_input)&&equal(I.parent_ready,D.parent_ready)&&equal(PI.derivation,D.parent_derivation),"complete fixed parent descriptors");
 need(equal(PD.after_runtime,D.before_runtime)&&equal(PD.source82_after,D.source82_before)&&equal(PD.client14,D.client14)&&equal(PD.after_files,D.parent_after_files),"complete source82/client14/parent endpoints");
 need(D.parent_after_files.length===2&&I.schema==="heptatorch.main-f32-current86.pool-rank4.input.v1"&&I.profile===D.profile,"new independent Pool input");
 for(const row of D.parent_after_files)fixed(row.pin);
 need(equal(I.source_runtime,D.after_runtime)&&equal(I.source_counts,D.after_counts)&&equal(I.source82,D.source82_after)&&equal(I.client14,D.client14),"all candidate declarations agree");
 need(equal(I.original14_limits,PI.original14_limits)&&equal(I.original14_limits,D.original14_limits)&&Object.keys(I.original14_limits).length===14,"all original14 limits unchanged");
 const cap=D.original_capsule,originals={};
 need(Object.keys(cap.files).length===29,"all29 original capsule inputs");
 for(const[path,pin]of Object.entries(cap.files)){need(path===pin.path&&path.startsWith(cap.prefix),"exact original capsule path");originals[path]={pin,raw:fixed(pin)};}
 const local=rel=>{const x=originals[cap.prefix+rel];need(x,"whole fixed capsule member:"+rel);return x.raw;};
 const E=JSON.parse(local("SOURCE_INDEX.json"));need(equal(E.limits,D.original14_limits)&&equal(Object.keys(E.variants),["legacy-pool-rank4"]),"fixed original variant/limits");
 const V=E.variants["legacy-pool-rank4"],row=V.changed.pool2d;
 need(equal(Object.keys(V.changed),["pool2d"])&&row.owner==="scan3920v1_19"&&V.functions===4375&&V.external_calls===24007&&V.behavior_qualified===false,"historical original capsule domain unchanged");
 for(const key of ["index","transform","rebuild","original_transform","rebuild_template"])need(fixed(cap[key])===local(cap[key].path.slice(cap.prefix.length)),"complete original program binding:"+key);
 const ti=JSON.parse(local(V.transform_inverse.path)),oldT=local(V.original_transform.path),newT=local(V.transform.path);
 need(ti.whole_before===oldT&&ti.whole_after===newT,"complete original transform endpoints");
 const once=(raw,b,a,label)=>{need(b.length>0&&raw.split(b).length===2,"unique complete literal:"+label);return raw.replace(b,a);};
 let forward=once(oldT,ti.exact_call_before,ti.exact_call_after,"Pool original prefix call");
 forward=once(forward,"def apply(before,spec):",ti.appended_scope_function+"def apply(before,spec):","Pool full original scope function");
 need(forward===newT,"complete original transform forward");
 let tinv=once(newT,ti.exact_call_after,ti.exact_call_before,"Pool call inverse");
 tinv=once(tinv,ti.appended_scope_function+"def apply(before,spec):","def apply(before,spec):","Pool scope inverse");
 need(tinv===oldT,"complete original transform whole inverse");
 const ri=JSON.parse(local(E.rebuild_inverse.path)),template=local(E.rebuild_template.path),rebuild=local("rebuild.py"),pin2=b=>({bytes:hash(b).bytes,sha256:hash(b).sha256});
 need(equal(pin2(template),ri.before)&&equal(pin2(rebuild),ri.after)&&ri.edits.length===10,"all original rebuild endpoints");
 let rw=template;for(const edit of ri.edits)rw=once(rw,edit.before,edit.after,"historical rebuild");
 need(rw===rebuild,"complete historical rebuild forward");
 for(const edit of ri.edits.slice().reverse())rw=once(rw,edit.after,edit.before,"historical rebuild inverse");
 need(rw===template,"complete historical rebuild inverse");
 const before=local(row.before.path),after=local(row.after.path),effect=JSON.parse(local(V.effect.path)),scope=JSON.parse(local(V.scope.path));
 need(equal(hash(before),D.changed_function.before)&&equal(hash(after),D.changed_function.after),"complete target endpoints");
 const projectionRaw=await read(PACK.projection_review),projectionFn=Function(projectionRaw+";return verifyOriginalPoolCFG;")();
 const projection=projectionFn(before,after,{name:"pool2d",gate:"b14",tensor_parameters:["v2"]},effect,scope.unchanged_literal_zero_valid_f32_and_rank4_test,HH);
 checks+=projection.checks;
 need(equal(projection,D.original_projection_recomputation),"complete original projection/effect re-execution");
 need(effect.complete_function_inverse&&effect.dynamic_memory_FP_error_and_checked_operation_order_preserved&&effect.all_non_F32_prefix_and_other_blocks_whole_bytes_unchanged&&effect.all_call_target_names_unchanged,"all original effect flags");
 const restored=restoreCompleteParametersParent(PI,fixed,HH,need,equal),source=restored.source,clients=restored.clients;
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json",UP="tools/current_runtime/source/";
 for(const[n,b]of Object.entries(source))need(equal(hash(b),D.source82_before[n]),"whole parent source82:"+n);
 for(const[n,b]of Object.entries(clients))need(equal(hash(b),D.client14[n]),"whole unchanged current14:"+n);
 need(Object.keys(source).length===82&&Object.keys(clients).length===14,"complete separate source/client domains");
 const prior=source[RUNTIME],old=parseCompleteHIA(prior,false,false),path=D.changed_function.source_path,oldUnit=parseCompleteHIA(source[path],true);
 need(old.definitions.pool2d===before&&oldUnit.definitions.pool2d===before&&D.changed_function.name==="pool2d","actual whole parent target");
 const replace=(raw,b,a,label)=>{need(b!==a&&raw.split(b).length===2,"unique whole function:"+label);const out=raw.replace(b,a);need(out.split(a).length===2&&out.replace(a,b)===raw,"complete function inverse:"+label);return out;};
 const candidate=replace(prior,before,after,"aggregate"),unitAfter=replace(source[path],before,after,"unit19"),afterSource={...source,[RUNTIME]:candidate,[path]:unitAfter};
 const parsed=parseCompleteHIA(candidate,false,false),newUnit=parseCompleteHIA(unitAfter,true);
 need(equal(hash(candidate),D.after_runtime)&&equal(hash(prior),D.before_runtime),"both full aggregate three identities");
 need(equal(parsed.order,old.order)&&equal(parsed.signatures,old.signatures)&&old.order.length===4396,"all4396 headers/signatures/order");
 for(const n of old.order)if(n!=="pool2d")need(old.definitions[n]===parsed.definitions[n],"all4395 other whole functions:"+n);
 need(equal(oldUnit.imports,newUnit.imports)&&equal(oldUnit.exports,newUnit.exports)&&equal(oldUnit.signatures,newUnit.signatures)&&equal(oldUnit.order,newUnit.order),"entire unit19 ABI/order preserved");
 for(const n of oldUnit.order)if(n!=="pool2d")need(oldUnit.definitions[n]===newUnit.definitions[n],"all104 other unit19 whole functions:"+n);
 const manifest=JSON.parse(source[MANIFEST]);manifest.name+=D.manifest_name_suffix;
 for(const k of ["functions","blocks","instructions"])manifest.runtime[k]=parsed.stats[k];manifest.runtime.sha256=hash(candidate).sha256;
 for(const u of manifest.units)u.sha256=hash(afterSource[UP+u.path]).sha256;
 const enc=x=>JSON.stringify(canon(x),null,2)+"\n";afterSource[MANIFEST]=enc(manifest);
 for(const r of D.after_files)need(afterSource[r.source_path]===fixed(r.pin),"whole fixed physical after:"+r.source_path);
 for(const[n,b]of Object.entries(afterSource))need(equal(hash(b),D.source82_after[n]),"all candidate source82 identities:"+n);
 need(equal(Object.keys(source).filter(n=>source[n]!==afterSource[n]).sort(),D.changed_source_paths.slice().sort())&&D.changed_source_paths.length===3&&Object.keys(source).filter(n=>source[n]===afterSource[n]).length===79,"exact three changed/79 unchanged files");
 const inverse={...afterSource,[RUNTIME]:replace(candidate,after,before,"runtime inverse"),[path]:replace(unitAfter,after,before,"unit inverse")},im=JSON.parse(afterSource[MANIFEST]);
 need(im.name.endsWith(D.manifest_name_suffix),"whole suffix inverse");im.name=im.name.slice(0,-D.manifest_name_suffix.length);im.runtime.sha256=hash(inverse[RUNTIME]).sha256;
 for(const k of ["functions","blocks","instructions"])im.runtime[k]=D.before_counts[k];for(const u of im.units)u.sha256=hash(inverse[UP+u.path]).sha256;inverse[MANIFEST]=enc(im);
 for(const n of Object.keys(source))need(inverse[n]===source[n],"whole source82 byte inverse:"+n);
 const modules=reviewWholeUnits(afterSource,parsed,HH,need,equal);
 const counts={functions:parsed.order.length,blocks:parsed.stats.blocks,instructions:parsed.stats.instructions,units:64,external_calls:modules.external};
 need(equal(counts,D.after_counts)&&counts.functions===4396&&counts.blocks===44792&&counts.instructions===208963&&counts.external_calls===24239,"all complete candidate counts");
 need(equal(modules.records,D.module_plan.complete_units)&&equal(modules.dependencies,D.module_plan.dependencies)&&equal(modules.layers,D.module_plan.topological_layers),"all64 records and full dependency graph");
 const changed=[];
 for(const u of manifest.units){const p0=parseCompleteHIA(source[UP+u.path],true),p1=modules.units[u.name];need(equal(p0.imports,p1.imports)&&equal(p0.exports,p1.exports)&&equal(p0.signatures,p1.signatures),"complete original unit imports/exports/ABI:"+u.name);if(source[UP+u.path]!==afterSource[UP+u.path])changed.push(u.name);}
 need(equal(changed,["scan3920v1_19"]),"only one changed whole module");
 const callers=[];
 for(const u of manifest.units){const p=modules.units[u.name];for(const n of p.order){const count=p.callSites[n].filter(t=>t==="pool2d").length;if(count)callers.push({owner:u.name,name:n,call_count:count,identity:hash(p.definitions[n])});}}
 need(equal(callers,D.actual_complete_callers)&&callers.length===1&&callers[0].name==="softmin_protocol_previous_command","all64 complete caller census");
 need(equal(scope.actual_all_callers,callers.map(r=>r.name))&&scope.actual_owner===modules.owners.pool2d,"original complete scope/owner");
 need(parsed.definitions[callers[0].name]===local(scope.complete_actual_caller.path)&&old.definitions[callers[0].name]===parsed.definitions[callers[0].name],"original whole caller retained");
 const guards={};need(equal(Object.keys(scope.full_guards).sort(),["tensor_dtype","valid","valid_f32"]),"original three guards");
 for(const[n,p]of Object.entries(scope.full_guards)){need(parsed.definitions[n]===local(p.path)&&old.definitions[n]===parsed.definitions[n],"whole original guard:"+n);guards[n]={owner:modules.owners[n],identity:hash(parsed.definitions[n])};}
 need(equal(guards,D.actual_complete_guards),"complete original guards and real owners");
 const tup=x=>"("+x.map(z=>"b'"+z+"'").join(", ")+(x.length===1?",":"")+")",abi=s=>"("+s.map(tup).join(", ")+")";
 need(row.typed_ABI===abi(parsed.signatures.pool2d),"complete original Pool ABI declaration");
 const typed={before:auditSelectedCalls(old,["pool2d"],need,equal),after:auditSelectedCalls(parsed,["pool2d"],need,equal)};
 for(const r of D.original9_current86_changes)need(equal(hash(parsed.definitions[r.name]),r.after),"all nine whole current86 repairs:"+r.name);
 for(const r of D.retained_remaining9_functions)need(equal(hash(parsed.definitions[r.name]),r.after),"all nine whole remainingCFG repairs:"+r.name);
 need(equal(hash(parsed.definitions[D.retained_Conv_parameter_function.name]),D.retained_Conv_parameter_function.identity),"complete Conv MODE/POST helper retained");
 need(old.definitions.reduce===parsed.definitions.reduce&&equal(hash(parsed.definitions.reduce),id3(D.AdamW_reduce.identity)),"whole AdamW reduce retained");
 need(source[D.whole_fourteen_Silu_unit.source_path]===afterSource[D.whole_fourteen_Silu_unit.source_path],"whole fourteen-forward Silu unit retained");
 const history=JSON.parse(local(V.history.path)),historyReview=JSON.parse(local(V.root_independent_review.path));
 need(history.records.length===8&&history.records.filter(r=>r.exit_code!==0).length===1,"original eight historical records and failure");
 for(const r of history.records){need(r.complete&&r.durable&&r.terminal&&!r.truncated,"original complete stopped record");need(equal(Object.keys(r.original_streams).sort(),["stderr","stdout"]),"both original historical streams");for(const p of Object.values(r.original_streams))need(Number.isInteger(p.bytes)&&p.sha256.length===64,"complete original stream descriptor");}
 need(history.no_original_failure_erased&&history.original_complete_control_and_logs_preserved_privately&&!history.behavior_qualified&&history.rejected_options.length===2&&history.rejected_options.every(r=>r.not_reused_by_this_candidate),"all historical failures and rejected options retained");
 need(historyReview.status==="PASS_ROOT_LEGACY_POOL_COMPLETE_SOURCE_INVERSE_AND_COLD65_REVIEW"&&historyReview.actual_text_delta===-2524&&historyReview.actual_image_delta===-4096&&historyReview.image_headroom===32768&&!historyReview.behavior_qualified,"original standalone measurements only");
 const defs=completePythonDefinitions(code),parentDefs=completePythonDefinitions(fixed(I.parent_program)),get=(ds,n)=>ds.find(d=>d.name===n)?.body;
 need(equal(defs.map(d=>d.name),["require","identity","initial_read","module","bind","read_capsule","project_pool","construct","verify_typed","verify_hia","calculate","read_source","run_source","main"]),"complete fourteen producer definitions");
 for(const n of ["require","identity","initial_read","module"])need(get(defs,n)===get(parentDefs,n),"complete unchanged utility:"+n);
 const beforeScope='the same complete Conv helper',afterScope='the same complete Pool function';
 need(get(parentDefs,"verify_typed").split(beforeScope).length===2&&get(defs,"verify_typed")===get(parentDefs,"verify_typed").replace(beforeScope,afterScope),"whole original typed verifier with exact Pool scope");
 for(const n of ["calculate","read_source","run_source"])need(new RegExp("def "+n+"\\(root, P, R, parameters_binding, I, input_fact, recovery_output, source_output,\\s*client_output, adamw_output, fourteen_output, conv_output, remaining_output,\\s*parameters_output, output\\):").test(get(defs,n)),"complete15-argument producer API:"+n);
 const construct=get(defs,"construct"),calculate=get(defs,"calculate"),verify=get(defs,"verify_hia");
 need(construct.indexOf("parent = P.read_source(")<construct.indexOf("before = A.whole_tree(")&&construct.includes("remaining_output, parameters_output)")&&construct.includes("A = parameters_binding[3][3][3][1]"),"original parent14 reader before complete source derivation");
 need(get(defs,"project_pool").includes('G.apply(before, dict(name=TARGET, gate="b14", tensor_parameters=["v2"]))')&&get(defs,"project_pool").includes('J.enc(proof) == raws[V["effect"]["path"]]')&&get(defs,"project_pool").includes('R.same(R.decode(J.enc(proof)), R.decode(raws[V["effect"]["path"]]))'),"actual original apply and complete encoded proof handles original tuple facts");
 need(verify.includes('G.pool_rank4_prefix_proof(old["definitions"][TARGET], old_blocks, entry, "b14")')&&verify.includes("G.typed(old_blocks)")&&verify.includes("G.typed(new_blocks)")&&verify.includes('J.verify_history(root / item["prefix"], V)'),"original prefix/typed/history calls retained");
 need(calculate.includes('prior = A.check_sources(B, R, parameters_output / "source82", before)')&&calculate.includes('candidate = A.check_sources(B, R, output / "source82", after)')&&calculate.includes("C = parameters_binding[3][3][3][3][1]")&&calculate.includes('C.import_complete_client(R, output, D["client14"])'),"dual full physical builder gates and complete14 import");
 need(!/\bJ\.prepare_variant\(/.test(code)&&!/\bJ\.cold\(/.test(code),"old hardcoded4375 producer not invoked");
 need(get(defs,"read_source").includes("raw == R.encode(value) and R.same(R.decode(raw), value)")&&get(defs,"run_source").includes('R.write_new(output / "REPORT.json", R.encode(value))'),"whole report bytes and full-value stopped reread");
 const roster=JSON.parse(await read(PACK.original_paths));
 need(roster.fixed_main_commit==="405d8a3fac1789a16840ffc3b80d2ce6d41237ea"&&roster.rows.length===29,"fixed main capsule29 complete path roster");
 for(const r of roster.rows)need(equal(r.pin,byPath.get(r.pin.path))&&r.mode==="100644"&&r.pin.path===r.source_capsule+r.source_relative_path,"complete original Git path and identity");
 const whole=[...facts.values()].sort((a,b)=>a.path===b.path?(a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0):a.path<b.path?-1:1);
 return{schema:"heptatorch.main-current86.pool-rank4.hosted-review.v1",status:"PASS_COMPLETE_POOL_RANK4_SOURCE_REVIEW_ONLY",checks,input:PACK.input,program:I.program,derivation:I.derivation,whole_files:whole.length,whole_bytes:whole.reduce((s,p)=>s+p.bytes,0),whole_inputs:whole,runtime_census:{files:I.file_count,python:I.python_files,bytes:I.full_file_bytes,all499_parent_files_preserved:true},before_runtime:D.before_runtime,after_runtime:D.after_runtime,before_counts:D.before_counts,after_counts:D.after_counts,source82_after:D.source82_after,whole_client14:D.client14,projection,actual_complete_callers:callers,actual_complete_guards:guards,complete_typed_calls:typed,historical_rebuild_inverse_changes:10,history_records:8,historical_failures:1,historical_rejected_options:2,module_records:modules.records,module_dependencies:modules.dependencies,module_layers:modules.layers,changed_units:changed,source_deltas:D.source_deltas,parent_after_files:D.parent_after_files,boundaries:{hosted_JavaScript_source_review:true,original_projection_algorithm_evaluated_in_JavaScript:true,production_calls_original_Python_transform:true,actual_CPython_executed:false,actual_compiler_executed:false,actual_linker_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification_transferred:false,native_image_savings_not_measured:true,all14_limits_unchanged:true,no_new_runtime_test_population:true,parent_complete_main_entries_not_reexecuted:true,Dropout_IndexedAdd_not_included:true,refs_written:false}};
}
