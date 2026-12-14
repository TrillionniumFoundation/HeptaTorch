function predictTransposeSource(h,runtime,rng,owners,prefix){
 const need=(v,m)=>{if(!v)throw Error(m)},N="[A-Za-z_][A-Za-z_0-9]*",limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
 const sha=s=>h.sha256(h.utf8(s)),cnt=(s,t)=>s.split(t).length-1,arr=s=>s?s.split(","):[],same=(a,b)=>h.canonical(a)===h.canonical(b);
 const calls=b=>Array.from(b.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g),m=>m[1]);
 function parse(raw,unit=false){
  need(typeof raw==="string"&&h.utf8(raw).length===raw.length,"ASCII HIA source");
  const first=raw.match(new RegExp("^hia-asm\\.v1 hepta\\.hia\\.program\\.v8 "+N+"\\n"));need(first,"invalid HIA source header");
  let cursor=first[0].length,exports=[];
  if(raw.slice(cursor).startsWith("exports(")){
   const end=raw.indexOf(")\n",cursor);need(end>=0,"unterminated exports");exports=raw.slice(cursor+8,end).split(",");
   need(new Set(exports).size===exports.length&&exports.every(n=>new RegExp("^"+N+"$").test(n)),"invalid or duplicate export");cursor=end+2;
  }
  need(Boolean(exports.length)===unit,"unit exports required; aggregate runtime must have none");
  const definitions={},imports={},signatures={},callsets={};
  const head=new RegExp("fn ("+N+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+N+"\\))\\n","y");
  while(cursor<raw.length){
   head.lastIndex=cursor;const m=head.exec(raw);need(m,"unparsed HIA top-level bytes at "+cursor);
   const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate function: "+name);
   const parameters=arr(m[2]),results=arr(m[3]),effects=arr(m[4]);
   need(parameters.every(p=>new RegExp("^"+N+":"+N+"$").test(p)),"invalid function parameters");
   need(parameters.length<=limits.parameters&&results.length<=limits.results,"function exceeds pinned parameter/result limits");
   need(new Set(effects).size===effects.length,"duplicate effect");
   signatures[name]=[parameters.map(p=>p.split(":")[1]),results,effects.slice().sort()];
   if(m[5]==="external()"){imports[name]=signatures[name];cursor=head.lastIndex;continue;}
   const end=raw.indexOf("\nend\n",head.lastIndex);need(end>=0,"unterminated function: "+name);
   const body=raw.slice(cursor,end+5),blocks=Array.from(body.matchAll(new RegExp("^block "+N+"\\(([^\\n]*)\\)$","gm")),x=>x[1]);
   need(blocks.length>0&&blocks.length<=limits.blocks_per_function,"invalid block count: "+name);
   need(blocks.filter(Boolean).every(b=>b.split(",").length<=limits.parameters),"block exceeds parameter limit: "+name);
   const targets=calls(body);need(targets.length===cnt(body," = call("),"unparsed call: "+name);
   callsets[name]=Array.from(new Set(targets));definitions[name]=body;cursor=end+5;
  }
  need(Object.keys(definitions).length>0,"empty HIA source");need(exports.every(n=>Object.hasOwn(definitions,n)),"export is not locally defined");
  if(!unit)need(Object.keys(imports).length===0,"aggregate runtime contains import declaration");
  const r={definitions,imports,signatures,exports,calls:callsets,functions:Object.keys(definitions).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:cnt(raw," = ")};
  if(unit){
   for(const [k,v]of [["source_bytes",raw.length],["functions",Object.keys(signatures).length],["blocks",r.blocks],["instructions",r.instructions]])need(v<=limits[k],"unit exceeds pinned "+k);
   for(const [n,targets]of Object.entries(callsets))need(targets.every(t=>Object.hasOwn(signatures,t)),"undeclared callee in "+n);
  }
  return r;
 }
 const parsed=parse(runtime),core=parsed.definitions,support=parse(rng,true),external=new Set(support.exports),ordered=[],done=new Set(),active=new Set();
 function visit(name){
  if(external.has(name))return;need(Object.hasOwn(core,name)&&!active.has(name),"missing or cyclic function: "+name);
  if(done.has(name))return;active.add(name);for(const called of Array.from(new Set(calls(core[name]))).sort())visit(called);
  active.delete(name);done.add(name);ordered.push(name);
 }
 for(const name of Object.keys(core))visit(name);
 const groups=[];let group=[],instructions=0,blocks=0;
 for(const name of ordered){
  const body=core[name],ni=cnt(body," = "),nb=(body.match(/^block /gm)||[]).length;
  if(group.length&&(instructions+ni>3600||blocks+nb>1000||group.length>=65)){groups.push(group);group=[];instructions=0;blocks=0;}
  group.push(name);instructions+=ni;blocks+=nb;
 }
 if(group.length)groups.push(group);
 const units=[["rng03",rng]];
 for(let i=0;i<groups.length;i++){
  const names=groups[i],local=new Set(names),targets=new Set(names.flatMap(n=>calls(core[n]))),decl=[];
  for(const name of Array.from(targets).filter(n=>!local.has(n)).sort()){
   const body=external.has(name)?support.definitions[name]:core[name];need(typeof body==="string","defined import source "+name);
   decl.push(body.split("\n")[0].replace(/ entry\(\w+\)$/," external()")+"\n");
  }
  const module=prefix+"_"+String(i).padStart(2,"0"),raw="hia-asm.v1 hepta.hia.program.v8 "+module+"\nexports("+names.join(",")+")\n"+decl.join("")+names.map(n=>core[n]).join("");
  units.push([module,raw]);
 }
 units.push(["owners",owners]);need(units.length>=3&&units.length<=limits.objects,"invalid unit count");
 const complete={},providers={},records=[],unitParses=[],unitNames=new Set(),unitPaths=new Set(["runtime.hepta"]);
 for(const [name,raw]of units){
  need(new RegExp("^"+N+"$").test(name)&&!unitNames.has(name),"invalid or duplicate unit name");
  need(!["runtime","heptatorch","build","link","manifest"].includes(name),"reserved unit name");unitNames.add(name);
  const path=name+".hepta";need(!unitPaths.has(path),"duplicate source path");unitPaths.add(path);
  const u=parse(raw,true);
  if(name==="rng03")need(sha(raw)==="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865","pinned RNG");
  else if(name==="owners")need(sha(raw)==="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e","pinned owners");
  else{
   need(same(u.exports.slice().sort(),Object.keys(u.definitions).sort()),"core exports complete");
   for(const [fn,body]of Object.entries(u.definitions)){need(!Object.hasOwn(complete,fn)&&core[fn]===body,"whole core identity "+fn);complete[fn]=name;}
  }
  for(const fn of u.exports){need(!Object.hasOwn(providers,fn),"duplicate global export "+fn);providers[fn]=[name,u.signatures[fn]];}
  records.push({name,path,sha256:sha(raw)});unitParses.push([name,u]);
 }
 need(same(Object.keys(complete).sort(),Object.keys(core).sort()),"complete runtime coverage");
 const dependencies={};
 for(const [name,u]of unitParses){
  const deps=new Set();for(const [fn,sig]of Object.entries(u.imports)){
   need(Object.hasOwn(providers,fn),"unresolved external "+fn);const [provider,actual]=providers[fn];
   need(provider!==name&&same(actual,sig),"external signature/effect mismatch "+fn);deps.add(provider);
  }dependencies[name]=Array.from(deps).sort();
 }
 const resolved=new Set();
 while(resolved.size<units.length){
  const ready=Object.keys(dependencies).filter(n=>!resolved.has(n)&&dependencies[n].every(d=>resolved.has(d)));
  need(ready.length>0,"cyclic module imports");ready.forEach(n=>resolved.add(n));
 }
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:prefix,runtime:{path:"runtime.hepta",sha256:sha(runtime),functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},units:records};
 const summary={source_sha256:sha(runtime),functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions,units_planned:units.length,complete_core_bodies_matched:Object.keys(complete).length,global_exports:Object.keys(providers).length,module_dependencies:dependencies};
 return {schema:"heptatorch.transpose-copy168.local-fixed-parser-partition-prediction.v1",status:"PASS_V8_FIXED_SOURCE_ENVELOPE_PARTITION_AND_IMPORT_CHECK_ONLY",source:h.pin(runtime),support:{rng03:h.pin(rng),owners:h.pin(owners)},manifest,summary,limits,partition_names:units.map(x=>x[0]),formal_Python_SOURCE_executed:false,native_compiler_executed:false,HIA_executed:false,Tensor_executed:false,qualification_transferred:false};
}