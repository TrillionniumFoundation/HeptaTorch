function checkTypedSuccessor(candidate,authored,previous){
 const params=s=>s?s.split(",").map(p=>{const m=/^(\w+):(\w+)$/.exec(p);if(!m)throw Error("param "+p);return [m[1],m[2]];}):[];
 const signatures={};for(const m of candidate.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/gm)){if(signatures[m[1]])throw Error("duplicate fn");signatures[m[1]]={args:params(m[2]).map(x=>x[1]),returns:m[3]?m[3].split(","):[],entry:m[5]};}
 if(Object.keys(signatures).length!==2379)throw Error("full2379 signatures");
 const bodies={...authored,rankn_diagonal_backward60005_previous_command:previous},reports=[];
 for(const[name,body]of Object.entries(bodies)){
  const blocks={},segments=[];let current=null;
  for(const line of body.split("\n")){let m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){if(blocks[m[1]])throw Error("duplicate block");const p=params(m[2]);if(p.length>16)throw Error("block ABI");current={name:m[1],params:p,lines:[]};blocks[m[1]]=current;segments.push(current);}else if(line.startsWith("  ")){if(!current)throw Error("before block");current.lines.push(line.trim());}}
  const sig=signatures[name];if(!sig||!blocks[sig.entry])throw Error("fn entry");
  if(JSON.stringify(blocks[sig.entry].params.map(x=>x[1]))!==JSON.stringify(sig.args))throw Error("entry ABI");
  const defs=new Set();let instructions=0,branches=0,calls=0,maxParams=0;
  const fail=(b,msg)=>{throw Error(name+"/"+b+": "+msg);};
  for(const b of segments){
   maxParams=Math.max(maxParams,b.params.length);const locals=Object.fromEntries(b.params);let terminal=false;
   for(const[n]of b.params){if(defs.has(n))fail(b.name,"SSA param "+n);defs.add(n);}
   const type=v=>{if(!(v in locals))fail(b.name,"nonlocal "+v);return locals[v];};
   const edge=(to,args)=>{if(!blocks[to])fail(b.name,"missing edge "+to);if(args.length!==blocks[to].params.length)fail(b.name,"edge arity "+to);args.forEach((v,i)=>{if(type(v)!==blocks[to].params[i][1])fail(b.name,"edge type "+to);});};
   for(const line of b.lines){
    if(terminal)fail(b.name,"after terminator");
    let m=/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
    if(m){
     const[,v,t,op,astr,raw]=m,args=astr?astr.split(","):[],ts=args.map(type);if(defs.has(v))fail(b.name,"SSA def "+v);let ok=false;
     if(op==="const"){const q=/^\{"value":([0-9]+)\}$/.exec(raw||"");ok=t==="u64"&&!args.length&&!!q&&BigInt(q[1])<=18446744073709551615n;}
     else if(op==="call"){const a=JSON.parse(raw||"{}"),c=signatures[a.function];ok=!!c&&JSON.stringify(ts)===JSON.stringify(c.args)&&c.returns.length===1&&c.returns[0]===t;calls++;}
     else if(op.startsWith("compare."))ok=t==="bool"&&ts.length===2&&ts[0]===ts[1]&&["u64","usize"].includes(ts[0]);
     else if(op.startsWith("int.")&&op!=="int.cast")ok=t==="u64"&&ts.length===2&&ts.every(x=>x==="u64");
     else if(op==="int.cast")ok=t==="u64"&&ts.length===1&&ts[0]==="usize"&&JSON.parse(raw).mode==="wrap";
     else if(op.startsWith("bool."))ok=t==="bool"&&ts.length===2&&ts.every(x=>x==="bool");
     else if(op==="select")ok=ts.length===3&&ts[0]==="bool"&&ts[1]===t&&ts[2]===t;
     else if(op.startsWith("bit."))ok=t==="u64"&&ts.length===2&&ts.every(x=>x==="u64");
     else if(op==="buffer.len")ok=t==="usize"&&ts.length===1&&["readbuf","mutbuf"].includes(ts[0]);
     if(!ok)fail(b.name,"instruction "+line);defs.add(v);locals[v]=t;instructions++;continue;
    }
    m=/^jump (\w+)\(([^)]*)\)$/.exec(line);if(m){edge(m[1],m[2]?m[2].split(","):[]);terminal=true;branches++;continue;}
    m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){if(type(m[1])!=="bool")fail(b.name,"condition type");edge(m[2],m[3]?m[3].split(","):[]);edge(m[4],m[5]?m[5].split(","):[]);terminal=true;branches++;continue;}
    m=/^ret\(([^)]*)\)$/.exec(line);if(m){const a=m[1]?m[1].split(","):[];if(JSON.stringify(a.map(type))!==JSON.stringify(sig.returns))fail(b.name,"return ABI");terminal=true;continue;}
    fail(b.name,"unparsed "+line);
   }
   if(!terminal)fail(b.name,"unterminated");
  }
  reports.push({name,blocks:segments.length,instructions,branches,calls,max_block_parameters:maxParams});
 }
 return {schema:"heptatorch.diagonal60005.successor-v8-typed-source.v1",status:"PASS_STATIC_TYPED_SOURCE_ONLY",full_candidate_functions:2379,reviewed_bodies:reports.length,blocks:reports.reduce((a,b)=>a+b.blocks,0),instructions:reports.reduce((a,b)=>a+b.instructions,0),branches:reports.reduce((a,b)=>a+b.branches,0),calls:reports.reduce((a,b)=>a+b.calls,0),maximum_block_parameters:Math.max(...reports.map(x=>x.max_block_parameters)),functions:reports,original_python_parser_executed:false,cold_executed:false,native_executed:false};
}
