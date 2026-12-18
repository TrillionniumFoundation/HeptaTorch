function planOriginalNativePartition(runtime,rng,owners,prefix,profile,identity){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("native source plan: "+m);};
 const NAME="[A-Za-z_][A-Za-z_0-9]*",limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64};
 const targets=body=>[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
 const count=(s,n)=>s.split(n).length-1;
 function parse(raw,unit=false){
  need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw),"whole ASCII source bytes");
  const first=raw.match(new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+NAME+"\n"));need(first,"complete HIA header");
  let cursor=first[0].length,exports=[];
  if(raw.slice(cursor).startsWith("exports(")){const end=raw.indexOf(")\n",cursor);need(end>=0,"complete exports");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(n=>new RegExp("^"+NAME+"$").test(n)),"unique valid exports");cursor=end+2;}
  need(Boolean(exports.length)===unit,"units export; aggregate has no exports");
  const definitions={},imports={},signatures={},calls={};
  const header=new RegExp("fn ("+NAME+")\\(([^\n]*)\\) -> \\(([^\n]*)\\) effects\\(([^\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\n","y");
  while(cursor<raw.length){
   header.lastIndex=cursor;const m=header.exec(raw);need(m,"no unparsed top-level bytes at "+cursor);const name=m[1];need(!(name in signatures),"unique function "+name);
   const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
   need(params.every(p=>new RegExp("^"+NAME+":"+NAME+"$").test(p))&&params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"entire native function signature");
   const sig=[params.map(p=>p.split(":")[1]),results,[...effects].sort()];signatures[name]=sig;
   if(m[5]==="external()"){imports[name]=sig;cursor=header.lastIndex;continue;}
   const end=raw.indexOf("\nend\n",header.lastIndex);need(end>=0,"complete end "+name);const body=raw.slice(cursor,end+5),bs=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
   need(bs.length>0&&bs.length<=256&&bs.every(b=>!b[1]||b[1].split(",").length<=16),"original per-function block and argument limits "+name);
   const ts=targets(body);need(ts.length===count(body," = call("),"every named call parsed "+name);
   definitions[name]=body;calls[name]=[...new Set(ts)];cursor=end+5;
  }
  need(Object.keys(definitions).length>0&&exports.every(n=>n in definitions),"nonempty local exports");
  need(unit||Object.keys(imports).length===0,"no aggregate external declarations");
  const info={definitions,imports,signatures,calls,exports,functions:Object.keys(definitions).length,blocks:[...raw.matchAll(/^block /gm)].length,instructions:count(raw," = ")};
  if(unit){
   for(const[k,n]of Object.entries({source_bytes:identity(raw).bytes,functions:Object.keys(signatures).length,blocks:info.blocks,instructions:info.instructions}))need(n<=limits[k],"original unit bound "+k);
   for(const[name,ts]of Object.entries(calls))need(ts.every(n=>n in signatures),"every unit callee declared "+name);
  }
  return info;
 }
 need(new RegExp("^"+NAME+"$").test(prefix)&&typeof profile==="string"&&profile.length>0,"exact output naming");
 need(identity(rng).sha256==="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865","whole unchanged RNG support");
 need(identity(owners).sha256==="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e","whole unchanged owners support");
 const original=parse(runtime),support=parse(rng,true),external=new Set(support.exports),ordered=[],done=new Set(),active=new Set();
 function visit(name){
  if(external.has(name))return;need(name in original.definitions&&!active.has(name),"core missing or cyclic "+name);if(done.has(name))return;
  active.add(name);for(const callee of [...new Set(targets(original.definitions[name]))].sort())visit(callee);active.delete(name);done.add(name);ordered.push(name);
 }
 for(const name of Object.keys(original.definitions))visit(name);
 const groups=[];let group=[],instructions=0,blocks=0;
 for(const name of ordered){const body=original.definitions[name],ni=count(body," = "),nb=[...body.matchAll(/^block /gm)].length;
  if(group.length&&(instructions+ni>3600||blocks+nb>1000||group.length>=65)){groups.push(group);group=[];instructions=0;blocks=0;}
  group.push(name);instructions+=ni;blocks+=nb;
 }
 if(group.length)groups.push(group);
 const units=[{name:"rng03",source:rng}];
 for(let i=0;i<groups.length;i++){
  const names=groups[i],local=new Set(names),calls=new Set(names.flatMap(n=>targets(original.definitions[n]))),decls=[];
  for(const name of [...calls].filter(n=>!local.has(n)).sort()){
   const body=external.has(name)?support.definitions[name]:original.definitions[name];need(body,"whole external signature source "+name);
   decls.push(body.split("\n")[0].replace(/ entry\(\w+\)$/," external()")+"\n");
  }
  const name=prefix+"_"+String(i).padStart(2,"0"),raw="hia-asm.v1 hepta.hia.program.v8 "+name+"\nexports("+names.join(",")+")\n"+decls.join("")+names.map(n=>original.definitions[n]).join("");
  units.push({name,source:raw});
 }
 units.push({name:"owners",source:owners});need(units.length>=3&&units.length<=64,"unchanged maximum64 native objects");
 const providers={},core={},parsed={},roster=[];
 for(const row of units){
  const p=parse(row.source,true);parsed[row.name]=p;
  if(row.name!=="rng03"&&row.name!=="owners"){
   need(p.exports.length===Object.keys(p.definitions).length,"all core definitions exported");
   for(const[n,b]of Object.entries(p.definitions)){need(!(n in core)&&original.definitions[n]===b,"every exact original aggregate body");core[n]=row.name;}
  }
  for(const n of p.exports){need(!(n in providers),"unique module export");providers[n]={module:row.name,signature:p.signatures[n]};}
  roster.push({name:row.name,path:"units/"+row.name+".hepta",source:identity(row.source),functions:p.functions,signatures:Object.keys(p.signatures).length,blocks:p.blocks,instructions:p.instructions,exports:p.exports,imports:p.imports});
 }
 need(Object.keys(core).length===original.functions&&Object.keys(original.definitions).every(n=>n in core),"every whole aggregate function covered");
 const dependencies={};for(const row of units){const deps=new Set();for(const[n,sig]of Object.entries(parsed[row.name].imports)){need(providers[n]&&providers[n].module!==row.name&&JSON.stringify(providers[n].signature)===JSON.stringify(sig),"exact native external parameter/result/effect "+n);deps.add(providers[n].module);}dependencies[row.name]=[...deps].sort();}
 const resolved=new Set();while(resolved.size<units.length){const ready=Object.keys(dependencies).filter(n=>!resolved.has(n)&&dependencies[n].every(d=>resolved.has(d)));need(ready.length>0,"acyclic module imports");ready.forEach(n=>resolved.add(n));}
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name:profile,runtime:{path:"runtime.hepta",sha256:identity(runtime).sha256,functions:original.functions,blocks:original.blocks,instructions:original.instructions},units:units.map(row=>({name:row.name,path:"units/"+row.name+".hepta",sha256:identity(row.source).sha256}))};
 const sort=v=>v&&typeof v==="object"?Array.isArray(v)?v.map(sort):Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
 const manifestRaw=JSON.stringify(sort(manifest),null,2)+"\n";
 return {status:"HOST_SOURCE_PLAN_ONLY_ORIGINAL_PYTHON_NATIVE_NOT_EXECUTED",source:identity(runtime),manifest,manifest_raw:manifestRaw,manifest_identity:identity(manifestRaw),units,unit_roster:roster,complete_function_count:original.functions,total_native_defined_functions:roster.reduce((n,r)=>n+r.functions,0),global_exports:Object.keys(providers).length,module_dependencies:dependencies,units_planned:units.length,all_core_bodies_matched:true,module_local_support_preserved:true,core_support_helpers_appended:false,expected_compiler_linker_children_per_cold:units.length+1,expected_double_cold_children:2*(units.length+1),limits,Python_executed:false,native_executed:false,qualification:"HOLD"};
}
