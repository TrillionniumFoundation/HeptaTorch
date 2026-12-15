function partitionSourcePort(runtime,rng,owners,name,prefix,B){
 const need=(v,m)=>{if(!v)throw Error(m);},count=(s,t)=>s.split(t).length-1;
 const parse=(s,unit=false)=>{
  const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(s);need(first,"header");let at=first[0].length,exports=[];
  if(s.slice(at).startsWith("exports(")){const end=s.indexOf(")\n",at);need(end>=0,"exports end");exports=s.slice(at+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(n=>/^[A-Za-z_][A-Za-z_0-9]*$/.test(n)),"exports");at=end+2;}
  need(Boolean(exports.length)===unit,"unit exports");
  const definitions={},imports={},signatures={},calls={};
  while(at<s.length){const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(s.slice(at));need(m,"top-level "+at);const n=m[1];need(!(n in signatures),"duplicate fn");
   const args=m[2]?m[2].split(",").map(p=>p.split(":")[1]):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];need(args.length<=16&&results.length<=3,"signature limits");signatures[n]=JSON.stringify([args,results,effects]);
   if(m[5]==="external()"){imports[n]=signatures[n];at+=m[0].length;continue;}
   const end=s.indexOf("\nend\n",at+m[0].length);need(end>=0,"fn end");const body=s.slice(at,end+5),blockHeaders=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];need(blockHeaders.length>0&&blockHeaders.length<=256,"block count");need(blockHeaders.every(x=>!x[1]||x[1].split(",").length<=16),"block params");
   const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);need(targets.length===count(body," = call("),"call encoding");calls[n]=new Set(targets);definitions[n]=body;at=end+5;
  }
  need(Object.keys(definitions).length&&exports.every(n=>n in definitions),"definitions/exports");need(unit||Object.keys(imports).length===0,"aggregate imports");
  const result={definitions,imports,signatures,calls,exports,functions:Object.keys(definitions).length,blocks:[...s.matchAll(/^block /gm)].length,instructions:count(s," = ")};
  if(unit){need(B.utf8(s).length<=1048576&&Object.keys(signatures).length<=256&&result.blocks<=2560&&result.instructions<=8192,"unit bounds");for(const targets of Object.values(calls))need([...targets].every(n=>n in signatures),"declared callees");}
  return result;
 };
 const core=parse(runtime),support=parse(rng,true),external=new Set(support.exports),ordered=[],done=new Set(),active=new Set();
 function visit(n){if(external.has(n))return;need(n in core.definitions&&!active.has(n),"missing/cyclic "+n);if(done.has(n))return;active.add(n);for(const target of [...core.calls[n]].sort())visit(target);active.delete(n);done.add(n);ordered.push(n);}
 for(const n of Object.keys(core.definitions))visit(n);
 const groups=[];let group=[],instructions=0,blocks=0;for(const n of ordered){const body=core.definitions[n],ni=count(body," = "),nb=[...body.matchAll(/^block /gm)].length;if(group.length&&(instructions+ni>3600||blocks+nb>1000||group.length>=65)){groups.push(group);group=[];instructions=0;blocks=0;}group.push(n);instructions+=ni;blocks+=nb;}if(group.length)groups.push(group);
 const units=[{name:"rng03",text:rng}];for(let i=0;i<groups.length;i++){const names=groups[i],own=new Set(names),targets=new Set(names.flatMap(n=>[...core.calls[n]])),declarations=[...targets].filter(n=>!own.has(n)).sort().map(n=>{const body=external.has(n)?support.definitions[n]:core.definitions[n];need(body,"external body");return body.split("\n")[0].replace(/ entry\(\w+\)$/," external()")+"\n";});const module=prefix+"_"+String(i).padStart(2,"0");units.push({name:module,text:"hia-asm.v1 hepta.hia.program.v8 "+module+"\nexports("+names.join(",")+")\n"+declarations.join("")+names.map(n=>core.definitions[n]).join("")});}units.push({name:"owners",text:owners});
 const providers={},complete={},parsed={};for(const u of units){const p=parse(u.text,true);parsed[u.name]=p;if(!["rng03","owners"].includes(u.name)){need(new Set(p.exports).size===Object.keys(p.definitions).length&&p.exports.every(n=>n in p.definitions),"core exports");for(const[n,b]of Object.entries(p.definitions)){need(!(n in complete)&&core.definitions[n]===b,"entire core body");complete[n]=u.name;}}for(const n of p.exports){need(!(n in providers),"duplicate provider");providers[n]=[u.name,p.signatures[n]];}}
 need(Object.keys(complete).length===Object.keys(core.definitions).length,"full coverage");
 const deps={};for(const u of units){const ds=new Set();for(const[n,sig]of Object.entries(parsed[u.name].imports)){need(n in providers&&providers[n][1]===sig&&providers[n][0]!==u.name,"external signature/effects");ds.add(providers[n][0]);}deps[u.name]=[...ds].sort();}
 const resolved=new Set();while(resolved.size<units.length){const ready=Object.entries(deps).filter(([n,ds])=>!resolved.has(n)&&ds.every(d=>resolved.has(d)));need(ready.length,"module cycle");for(const[n]of ready)resolved.add(n);}
 const manifest={schema:"heptatorch.complete-runtime-source.v1",name,runtime:{path:"runtime.hepta",sha256:B.sha256(B.utf8(runtime)),functions:core.functions,blocks:core.blocks,instructions:core.instructions},units:units.map(u=>({name:u.name,path:"units/"+u.name+".hepta",sha256:B.sha256(B.utf8(u.text))}))};
 const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
 return {manifest,manifest_text:JSON.stringify(sort(manifest),null,2)+"\n",units,summary:{schema:"heptatorch.diagonal60005.partition-v8-source-port.v1",status:"PASS_V8_PORT_NOT_PYTHON_EXECUTION",functions:core.functions,blocks:core.blocks,instructions:core.instructions,units_planned:units.length,complete_core_bodies_matched:Object.keys(complete).length,global_exports:Object.keys(providers).length,module_dependencies:deps,limits_unchanged:true,original_Python_executed:false,cold_executed:false}};
}
