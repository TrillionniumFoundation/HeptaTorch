function verifyHiaBodies(bodies,signatureTexts){
 const errors=[],unknownCalls=new Set(),signatures={};
 const split=s=>s.trim()?s.split(",").map(x=>x.trim()):[];
 const params=s=>split(s).map(x=>{const m=x.match(/^(\w+):(\w+)$/);if(!m)throw Error("bad parameter "+x);return{name:m[1],type:m[2]};});
 for(const text of signatureTexts.concat(Object.values(bodies))){
  for(const m of text.matchAll(/^fn (\w+)\(([^\n]*)\) -> \(([^\n)]*)\)/gm)){
   const sig={args:params(m[2]).map(x=>x.type),returns:split(m[3])};
   if(signatures[m[1]]&&JSON.stringify(signatures[m[1]])!==JSON.stringify(sig))errors.push({function:m[1],error:"signature conflict"});
   signatures[m[1]]=sig;
  }
 }
 const assignable=(actual,expected)=>actual===expected||(actual==="mutbuf"&&expected==="readbuf");
 const summaries=[];
 for(const [name,text]of Object.entries(bodies)){
  const header=text.match(/^fn (\w+)\(([^\n]*)\) -> \(([^\n)]*)\)[^\n]* entry\((\w+)\)\n/);
  if(!header||header[1]!==name){errors.push({function:name,error:"bad whole function header"});continue;}
  const blocks={},globalNames=new Set();let instructions=0;
  for(const m of text.matchAll(/^block (\w+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)){
   if(blocks[m[1]])errors.push({function:name,block:m[1],error:"duplicate block"});
   blocks[m[1]]={params:params(m[2]),lines:m[3].trimEnd().split("\n")};
  }
  const entry=blocks[header[4]];
  if(!entry||JSON.stringify(entry.params)!==JSON.stringify(params(header[2])))errors.push({function:name,error:"entry formals mismatch"});
  for(const [bn,b]of Object.entries(blocks)){
   const vars={},fail=(message,line)=>errors.push({function:name,block:bn,error:message,line});
   for(const p of b.params){if(vars[p.name]||globalNames.has(p.name))fail("duplicate parameter "+p.name);vars[p.name]=p.type;globalNames.add(p.name);}
   let terminated=false;
   const typeOf=(n,line)=>{if(!(n in vars)){fail("undefined "+n,line);return"unknown";}return vars[n];};
   const edge=(dest,args,line)=>{if(!blocks[dest]){fail("unknown target "+dest,line);return;}const ps=blocks[dest].params;if(ps.length!==args.length)fail("edge arity "+dest+" "+args.length+"/"+ps.length,line);for(let i=0;i<args.length;i++){const a=typeOf(args[i],line);if(ps[i]&&!assignable(a,ps[i].type))fail("edge type "+dest+" "+i+" "+a+"/"+ps[i].type,line);}};
   for(const raw of b.lines){
    const line=raw.trim();if(!line)continue;if(terminated){fail("statement after terminator",line);continue;}
    let multi=line.match(/^((?:\w+:\w+,)+\w+:\w+) = call\(([^)]*)\) (\{.*\})$/);
    if(multi){
     instructions++;const outs=params(multi[1]),args=split(multi[2]),attrs=JSON.parse(multi[3]),sig=signatures[attrs.function];
     if(!sig)unknownCalls.add(attrs.function);else{
      if(sig.args.length!==args.length||sig.returns.length!==outs.length)fail("multi call arity "+attrs.function,line);
      for(let j=0;j<args.length;j++)if(sig.args[j]&&!assignable(typeOf(args[j],line),sig.args[j]))fail("multi call argument type",line);
      for(let j=0;j<outs.length;j++)if(outs[j].type!==sig.returns[j])fail("multi call result type",line);
     }
     for(const out of outs){if(vars[out.name]||globalNames.has(out.name))fail("duplicate multi SSA "+out.name,line);vars[out.name]=out.type;globalNames.add(out.name);}
     continue;
    }
    let m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);
    if(m){
     instructions++;const v=m[1],out=m[2],op=m[3],a=split(m[4]),types=a.map(x=>typeOf(x,line));let attr={};
     if(m[5]){try{attr=JSON.parse(m[5]);}catch(e){fail("attribute JSON",line);}}
     if(vars[v])fail("duplicate SSA "+v,line);if(globalNames.has(v))fail("reused SSA across blocks "+v,line);globalNames.add(v);
     if(op==="call"){
      const sig=signatures[attr.function];
      if(!sig)unknownCalls.add(attr.function);
      else{if(sig.args.length!==a.length)fail("call arity "+attr.function,line);if(sig.returns.length!==1||sig.returns[0]!==out)fail("call result "+attr.function,line);for(let i=0;i<a.length;i++)if(sig.args[i]&&!assignable(types[i],sig.args[i]))fail("call type "+attr.function+" "+i+" "+types[i]+"/"+sig.args[i],line);}
     }else if(op==="const"){
      if(a.length!==0||!Object.prototype.hasOwnProperty.call(attr,"value"))fail("const form",line);
     }else if(op==="select"){
      if(a.length!==3||types[0]!=="bool"||types[1]!==out||types[2]!==out)fail("select type",line);
     }else if(op.startsWith("compare.")){
      if(a.length!==2||types[0]!==types[1]||out!=="bool")fail("comparison type",line);
     }else if(op.startsWith("bool.")){
      const arity=op==="bool.not"?1:2;if(a.length!==arity||out!=="bool"||types.some(x=>x!=="bool"))fail("bool type",line);
     }else if(op==="int.cast"){
      if(a.length!==1||!["u64","usize","i64"].includes(out)||!["u64","usize","i64"].includes(types[0]))fail("cast type",line);
     }else if(op.startsWith("int.")||op.startsWith("bit.")){
      if(!["u64","usize","i64"].includes(out)||types.some(x=>x!==out))fail("integer type",line);
     }else if(op==="buffer.len"){
      if(a.length!==1||!["readbuf","mutbuf"].includes(types[0])||out!=="usize")fail("buffer len",line);
     }else if(op==="buffer.load"){
      if(a.length!==2||!["readbuf","mutbuf"].includes(types[0]))fail("buffer load",line);
     }else if(op==="buffer.store"||op==="buffer.copy"||op==="buffer.fill"){
      if(!types.includes("mutbuf"))fail("buffer mutation",line);
     }else fail("unrecognized opcode "+op,line);
     vars[v]=out;
     continue;
    }
    m=line.match(/^jump (\w+)\(([^)]*)\)$/);
    if(m){edge(m[1],split(m[2]),line);terminated=true;continue;}
    m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
    if(m){if(typeOf(m[1],line)!=="bool")fail("branch predicate",line);edge(m[2],split(m[3]),line);edge(m[4],split(m[5]),line);terminated=true;continue;}
    m=line.match(/^ret\(([^)]*)\)$/);
    if(m){const a=split(m[1]),r=split(header[3]);if(a.length!==r.length)fail("return arity",line);for(let i=0;i<a.length;i++)if(typeOf(a[i],line)!==r[i])fail("return type",line);terminated=true;continue;}
    fail("unparsed statement",line);
   }
   if(!terminated)fail("missing terminator");
  }
  summaries.push({name,blocks:Object.keys(blocks).length,instructions});
 }
 return{scope:"Independent local whole-function SSA/CFG/known-call signature check only; not the HIA parser or native execution.",errors,unknown_calls:[...unknownCalls].sort(),functions:summaries};
}
