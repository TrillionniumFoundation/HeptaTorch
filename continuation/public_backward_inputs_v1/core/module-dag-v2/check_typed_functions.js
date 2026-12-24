
function checkTypedFunctions(rows, extraAbi) {
 const need=(ok,m)=>{if(!ok)throw new Error(m)}, parseParams=s=>s?s.split(",").map(x=>{const m=x.match(/^([A-Za-z_][A-Za-z0-9_]*):([A-Za-z_][A-Za-z0-9_]*)$/);need(!!m,"typed parameter "+x);return {name:m[1],type:m[2]};}):[];
 const headers={...extraAbi};
 for(const row of rows) headers[row.name]=row.body.split("\n")[0];
 const signatures={};
 for(const [name,line] of Object.entries(headers)){
  const m=line.match(/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z0-9_]*\))$/);
  need(m&&m[1]===name,"complete header "+name);
  signatures[name]={params:parseParams(m[2]).map(x=>x.type),results:m[3]?m[3].split(","):[]};
 }
 const checks=[];
 for(const row of rows){
  const lines=row.body.split("\n");need(lines.pop()===""&&lines.pop()==="end","full function newline "+row.name);
  const header=lines.shift(),entry=header.match(/ entry\(([^)]*)\)$/)[1],blocks=[],by={};
  for(const line of lines){
   const match=line.match(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/);
   if(match){need(!by[match[1]],"unique block "+row.name);const b={name:match[1],params:parseParams(match[2]),lines:[]};blocks.push(b);by[b.name]=b;}
   else {need(blocks.length>0,"no instruction outside block");blocks.at(-1).lines.push(line);}
  }
  need(by[entry]&&JSON.stringify(by[entry].params.map(x=>x.type))===JSON.stringify(signatures[row.name].params),"entry arguments "+row.name);
  const seen=new Set();let instructions=0,calls=0,maxparams=0;
  const allIDs=[];
  for(const b of blocks){maxparams=Math.max(maxparams,b.params.length);for(const p of b.params){need(!seen.has(p.name),"unique global SSA "+row.name+":"+p.name);seen.add(p.name);allIDs.push(p.name);}}
  for(const b of blocks){
   const env=Object.fromEntries(b.params.map(p=>[p.name,p.type]));let ended=false;
   const typed=name=>{need(Object.hasOwn(env,name),"operand in local block "+row.name+":"+b.name+":"+name);return env[name]};
   const argumentsOf=s=>s?s.split(","):[];
   const branchTo=(label,args)=>{need(by[label],"declared branch "+label);const vals=argumentsOf(args),dest=by[label].params;need(vals.length===dest.length,"complete branch arity");vals.forEach((v,i)=>need(typed(v)===dest[i].type,"branch argument type "+row.name));};
   for(const line of b.lines){
    need(!ended,"no instructions after terminal "+row.name);
    let m=line.match(/^  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z_][A-Za-z0-9_]*) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?$/);
    if(m){
     const [_,name,type,op,args,meta]=m;need(!seen.has(name),"unique SSA output "+row.name+":"+name);const av=argumentsOf(args),ts=av.map(typed);
     if(op==="call"){const value=JSON.parse(meta);need(Object.keys(value).length===1&&typeof value.function==="string","exact call metadata");const sig=signatures[value.function];need(sig&&JSON.stringify(ts)===JSON.stringify(sig.params)&&sig.results.length===1&&sig.results[0]===type,"call signature "+row.name+" -> "+value.function);calls++;}
     else if(op==="const"){need(ts.length===0&&meta,"constant has exact metadata");if(type==="u64"||type==="usize"){const v=meta.match(/^\{"value":(0|[1-9][0-9]*)\}$/);need(v&&BigInt(v[1])<(1n<<64n),"exact u64 lexeme");}else need(type==="bool"&&/^\{"value":(?:true|false)\}$/.test(meta),"boolean constant");}
     else if(op.startsWith("compare.")){need(!meta&&ts.length===2&&ts[0]===ts[1]&&type==="bool","typed comparison");}
     else if(op==="bool.and"||op==="bool.or"){need(!meta&&type==="bool"&&ts.length===2&&ts.every(x=>x==="bool"),"typed boolean");}
     else if(op==="select"){need(!meta&&ts.length===3&&ts[0]==="bool"&&ts[1]===type&&ts[2]===type,"typed select");}
     else if(["int.add.wrap","int.mul.wrap","int.sub.wrap","bit.and","bit.or"].includes(op)){need(!meta&&type==="u64"&&ts.length===2&&ts.every(x=>x==="u64"),"typed integer operation");}
     else if(op==="buffer.len"){need(!meta&&type==="usize"&&ts.length===1&&["readbuf","mutbuf"].includes(ts[0]),"typed buffer length");}
     else need(false,"unexpected actual operator "+op);
     seen.add(name);env[name]=type;allIDs.push(name);instructions++;continue;
    }
    m=line.match(/^  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/);
    if(m){need(typed(m[1])==="bool","boolean branch");branchTo(m[2],m[3]);branchTo(m[4],m[5]);ended=true;continue;}
    m=line.match(/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/);if(m){branchTo(m[1],m[2]);ended=true;continue;}
    m=line.match(/^  ret\(([^)]*)\)$/);if(m){need(JSON.stringify(argumentsOf(m[1]).map(typed))===JSON.stringify(signatures[row.name].results),"return type");ended=true;continue;}
    need(false,"unparsed complete instruction "+row.name+":"+line);
   }
   need(ended,"every complete block terminates");
  }
  need(blocks.length<=256&&maxparams<=16,"all original function bounds");
  checks.push({name:row.name,blocks:blocks.length,ssa:seen.size,instructions,calls,max_block_parameters:maxparams});
 }
 return checks;
}
return checkTypedFunctions;
