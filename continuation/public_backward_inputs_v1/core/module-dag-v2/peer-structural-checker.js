function reviewBackwardGlobalStructure(definitions, externalDefinitions={}, strictOpcodes=false){
 const N="[A-Za-z_][A-Za-z_0-9]*";
 const h=new RegExp("^fn ("+N+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) entry\\(("+N+")\\)$");
 const block=new RegExp("^block ("+N+")\\(([^\\n]*)\\)$");
 const signatures={},failures=[],counts={functions:0,blocks:0,instructions:0,calls:0,branches:0,jumps:0,returns:0,SSA:0,max_block_parameters:0,max_function_blocks:0};
 const list=s=>s?s.split(","):[];
 const typed=s=>list(s).map(x=>{const m=new RegExp("^("+N+"):("+N+")$").exec(x);if(!m)throw Error("invalid typed declaration "+x);return [m[1],m[2]]});
 const eq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
 function require(ok,message){if(!ok)throw Error(message)}
 for(const [name,body] of Object.entries({...externalDefinitions,...definitions})){
  const head=h.exec(body.slice(0,body.indexOf("\n")));require(head&&head[1]===name,"header "+name);
  const parameters=typed(head[2]),results=list(head[3]),effects=list(head[4]);
  require(parameters.length<=16&&results.length<=3,"ABI cap "+name);
  require(new Set(effects).size===effects.length,"duplicate effects "+name);
  signatures[name]={parameters:parameters.map(x=>x[1]),results,effects,entry:head[5]};
 }
 for(const [name,body] of Object.entries(definitions)){
  try{
   require(body.endsWith("\nend\n"),"body terminator");const sig=signatures[name],lines=body.slice(0,-5).split("\n").slice(1);
   const blocks={},order=[];let current=null;
   for(const line of lines){if(line==="")continue;const m=block.exec(line);if(m){require(!Object.hasOwn(blocks,m[1]),"duplicate block "+m[1]);current={params:typed(m[2]),lines:[]};blocks[m[1]]=current;order.push(m[1]);}else{require(current!==null,"instruction before block");current.lines.push(line);}}
   require(order.length>0&&order.length<=256,"block cap");require(Object.hasOwn(blocks,sig.entry),"entry missing");
   require(eq(blocks[sig.entry].params.map(x=>x[1]),sig.parameters),"entry parameter ABI");
   counts.max_function_blocks=Math.max(counts.max_function_blocks,order.length);
   const all=new Set();for(const b of Object.values(blocks))for(const [v,t] of b.params){require(!all.has(v),"duplicate block SSA "+v);all.add(v);}
   function target(n,args,local){require(Object.hasOwn(blocks,n),"unknown target "+n);const a=list(args);for(const v of a)require(Object.hasOwn(local,v),"undefined branch operand "+v);require(eq(a.map(v=>local[v]),blocks[n].params.map(x=>x[1])),"branch ABI "+n);}
   for(const bn of order){
    const b=blocks[bn],local=Object.fromEntries(b.params);require(b.params.length<=16,"block parameter cap");counts.max_block_parameters=Math.max(counts.max_block_parameters,b.params.length);let terminal=false;
    for(const line of b.lines){
     require(!terminal,"instruction after terminal");
     let m=/^  ret\(([^)]*)\)$/.exec(line);
     if(m){const a=list(m[1]);for(const v of a)require(Object.hasOwn(local,v),"undefined return "+v);require(eq(a.map(v=>local[v]),sig.results),"return ABI");terminal=true;counts.returns++;continue;}
     m=new RegExp("^  jump ("+N+")\\(([^)]*)\\)$").exec(line);
     if(m){target(m[1],m[2],local);terminal=true;counts.jumps++;continue;}
     m=new RegExp("^  branch ("+N+") ("+N+")\\(([^)]*)\\) ("+N+")\\(([^)]*)\\)$").exec(line);
     if(m){require(local[m[1]]==="bool","branch condition type");target(m[2],m[3],local);target(m[4],m[5],local);terminal=true;counts.branches++;continue;}
     m=/^  ([A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*|_) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^)]*)\)(?: (.*))?$/.exec(line);
     require(m!==null,"unparsed instruction "+line);const out=m[1]==="_"?[]:typed(m[1]),op=m[2],a=list(m[3]),attribute=m[4]||"";
     for(const v of a)require(Object.hasOwn(local,v),"undefined instruction operand "+v);
     const ts=a.map(v=>local[v]),rt=out.map(x=>x[1]);
     if(op==="call"){
      const call=/^\{\s*"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\s*\}$/.exec(attribute);
      require(call!==null&&Object.hasOwn(signatures,call[1]),"call target metadata");
      const callee=signatures[call[1]];require(eq(ts,callee.parameters),"call parameter ABI "+call[1]+": "+ts.join(",")+" != "+callee.parameters.join(","));
      require(eq(rt,callee.results),"call result ABI "+call[1]);require(callee.effects.every(x=>sig.effects.includes(x)),"call effects "+call[1]);counts.calls++;
     }
     if(strictOpcodes&&op!=="call"){
      const numeric=t=>t==="u64"||t==="usize";
      if(op==="const"){
       require(a.length===0&&rt.length===1,"constant shape");
       const cm=/^\{\s*"value"\s*:\s*(true|false|[0-9]+)\s*\}$/.exec(attribute);require(cm!==null,"constant literal");
       if(rt[0]==="bool")require(cm[1]==="true"||cm[1]==="false","boolean literal");
       else require(numeric(rt[0])&&/^[0-9]+$/.test(cm[1])&&BigInt(cm[1])<(1n<<64n),"complete unsigned64 literal");
      }else{
       require(attribute==="","unexpected instruction attributes");
       if(op==="buffer.len")require(ts.length===1&&(ts[0]==="readbuf"||ts[0]==="mutbuf")&&eq(rt,["usize"]),"buffer length types");
       else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op))require(ts.length===2&&ts[0]===ts[1]&&numeric(ts[0])&&eq(rt,["bool"]),"comparison types");
       else if(op==="bool.and"||op==="bool.or")require(eq(ts,["bool","bool"])&&eq(rt,["bool"]),"boolean types");
       else if(op==="select")require(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2]&&eq(rt,[ts[1]]),"typed select");
       else if(/^(bit\.(and|or)|int\.(add|mul|sub)\.wrap)$/.test(op))require(ts.length===2&&numeric(ts[0])&&ts[0]===ts[1]&&eq(rt,[ts[0]]),"integer operation types");
       else throw Error("unsupported new instruction "+op);
      }
     }
     for(const [v,t] of out){require(!all.has(v),"duplicate result SSA "+v);all.add(v);local[v]=t;}
     counts.instructions++;
    }
    require(terminal,"unterminated block "+bn);counts.blocks++;
   }
   counts.functions++;counts.SSA+=all.size;
  }catch(error){failures.push({function:name,message:String(error.message)});}
 }
 return {counts,failure_count:failures.length,failures};
}
return reviewBackwardGlobalStructure;
