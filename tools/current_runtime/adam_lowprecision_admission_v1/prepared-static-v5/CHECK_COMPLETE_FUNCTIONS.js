function validatePrepared(input){
  const report={schema:"heptatorch.adam-lowprecision.V8-source-types.v5",status:"FAIL",functions:[],assertions:0,source_VM_executed:false,native_executed:false,Python_executed:false};
  function need(v,m){report.assertions++;if(!v)throw Error(m);}
  const split=s=>s?s.split(",").map(x=>x.trim()):[];
  const params=s=>split(s).map(x=>{const m=/^(\w+):(\w+)$/.exec(x);need(!!m,"typed parameter "+x);return[m[1],m[2]];});
  function signature(line){const m=/^fn (\w+)\((.*)\) -> \((.*)\) effects\((.*)\) (entry\((\w+)\)|external\(\))$/.exec(line);need(!!m,"full function header");return {name:m[1],params:params(m[2]),returns:split(m[3]),effects:m[4],entry:m[6]};}
  const sigs={};
  for(const[n,s]of Object.entries(input.signatures)){const p=signature(s.header);need(p.name===n,"signature name");sigs[n]=p;}
  for(const[n,raw]of Object.entries(input.functions)){
    need(raw.endsWith("\nend\n")&&!raw.includes("\r"),n+" complete text");
    const lines=raw.trimEnd().split("\n");const fn=signature(lines[0]);need(fn.name===n&&!!fn.entry,n+" definition header");need(!!sigs[n]&&JSON.stringify(fn.params.map(x=>x[1]))===JSON.stringify(sigs[n].params.map(x=>x[1]))&&JSON.stringify(fn.returns)===JSON.stringify(sigs[n].returns)&&fn.effects===sigs[n].effects,n+" fixed complete definition ABI");need(fn.params.length<=16&&fn.returns.length<=3,n+" original function ABI caps");const blocks={};let block=null;
    for(const line of lines.slice(1,-1)){const m=/^block (\w+)\((.*)\)$/.exec(line);if(m){need(!blocks[m[1]],n+" unique block");block={name:m[1],params:params(m[2]),code:[]};blocks[m[1]]=block;}else{need(block&&/^  \S/.test(line),n+" ordinary instruction");block.code.push(line.trim());}}
    need(Object.keys(blocks).length<=256,n+" original per-function block cap");need(!!blocks[fn.entry],n+" entry exists");need(JSON.stringify(blocks[fn.entry].params.map(x=>x[1]))===JSON.stringify(fn.params.map(x=>x[1])),n+" entry parameter types");
    const edges={},globalNames=new Set();let instructions=0,maxLive=0;
    for(const b of Object.values(blocks)){
      need(b.params.length<=16,n+"/"+b.name+" original block parameter cap");
      const vars={};for(const[v,t]of b.params){need(!Object.hasOwn(vars,v)&&!globalNames.has(v),n+" unique global block parameter");vars[v]=t;globalNames.add(v);}
      const typ=v=>{need(Object.hasOwn(vars,v),n+"/"+b.name+" defined "+v);return vars[v];};
      function edge(label,argtext){need(!!blocks[label],n+" destination "+label);const args=split(argtext);need(args.length===blocks[label].params.length,n+" edge arity "+label);args.forEach((v,i)=>need(typ(v)===blocks[label].params[i][1],n+" edge type "+label+"/"+i));return label;}
      need(b.code.length>0,n+" nonempty block");
      for(let i=0;i<b.code.length;i++){
        const l=b.code[i];let m;
        if((m=/^ret\((.*)\)$/.exec(l))){need(i===b.code.length-1,n+" terminal ret");const args=split(m[1]);need(args.length===fn.returns.length,n+" return arity");args.forEach((v,j)=>need(typ(v)===fn.returns[j],n+" return type"));edges[b.name]=[];continue;}
        if((m=/^jump (\w+)\((.*)\)$/.exec(l))){need(i===b.code.length-1,n+" terminal jump");edges[b.name]=[edge(m[1],m[2])];continue;}
        if((m=/^branch (\w+) (\w+)\((.*)\) (\w+)\((.*)\)$/.exec(l))){need(i===b.code.length-1,n+" terminal branch");need(typ(m[1])==="bool",n+" boolean branch");edges[b.name]=[edge(m[2],m[3]),edge(m[4],m[5])];continue;}
        need(i<b.code.length-1,n+" terminator mandatory");
        m=/^(.+?) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(l);need(!!m,n+"/"+b.name+" instruction grammar "+l);
        const out=params(m[1]),op=m[2],args=split(m[3]),at=args.map(typ);let results=[];
        if(op==="const"){need(args.length===0&&out.length===1,n+" const arity");const val=/^\{"value":([0-9]+)\}$/.exec(m[4]||"");need(!!val,n+" integer decimal constant");const bits={u8:8,u32:32,u64:64,u128:128,usize:64};need(!!bits[out[0][1]],n+" const integer type");const exact=BigInt(val[1]);need(exact>=0n&&exact<(1n<<BigInt(bits[out[0][1]])),n+" exact integer range");results=[out[0][1]];}
        else if(op==="call"){const cm=/^\{"function":"(\w+)"\}$/.exec(m[4]||"");need(!!cm&&!!sigs[cm[1]],n+" complete callee declaration "+m[4]);const s=sigs[cm[1]];need(args.length===s.params.length,n+" call arity "+cm[1]);at.forEach((t,j)=>need(t===s.params[j][1]||(t==="mutbuf"&&s.params[j][1]==="readbuf"),n+" call type "+cm[1]+"/"+j));results=s.returns;}
        else if(op==="select"){need(at.length===3&&at[0]==="bool"&&at[1]===at[2],n+" select types");results=[at[1]];}
        else if(op.startsWith("compare.")){need(["eq","ne","lt","le","gt","ge"].includes(op.slice(8))&&at.length===2&&at[0]===at[1],n+" comparison types");results=["bool"];}
        else if(op.startsWith("bool.")){const unary=op==="bool.not";need(["bool.and","bool.or","bool.xor","bool.not"].includes(op)&&at.length===(unary?1:2)&&at.every(t=>t==="bool"),n+" boolean operation");results=["bool"];}
        else if(["bit.and","bit.or","bit.xor","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"].includes(op)){need(at.length===2&&at[0]===at[1]&&/^u(?:8|32|64|128|size)$/.test(at[0]),n+" integer operation");results=[at[0]];}
        else if(op==="int.cast"){need(at.length===1&&out.length===1&&/^u(?:8|32|64|128|size)$/.test(at[0])&&/^u(?:8|32|64|128|size)$/.test(out[0][1])&&m[4]==='{"mode":"wrap"}',n+" exact integer cast mode and types");results=[out[0][1]];}
        else if(op==="buffer.len"){need(at.length===1&&["mutbuf","readbuf"].includes(at[0]),n+" buffer len");results=["usize"];}
        else throw Error(n+" unchecked operation "+op);
        need(out.length===results.length,n+" assignment arity");out.forEach(([v,t],j)=>{need(!Object.hasOwn(vars,v)&&!globalNames.has(v),n+" SSA single assignment "+v);need(t===results[j],n+" result type "+v);vars[v]=t;globalNames.add(v);});instructions++;
      }
      need(!!edges[b.name],n+" terminal available");maxLive=Math.max(maxLive,Object.keys(vars).length);
    }
    const reached=new Set(),todo=[fn.entry];while(todo.length){const b=todo.pop();if(reached.has(b))continue;reached.add(b);todo.push(...edges[b]);}
    need(reached.size===Object.keys(blocks).length,n+" all blocks reachable");
    report.functions.push({name:n,blocks:Object.keys(blocks).length,instructions,max_block_bindings:maxLive,all_reachable:true,all_calls_typed:true});
  }
  report.status="PASS_COMPLETE_PREPARED_FUNCTION_TYPES_EDGES_REACHABILITY_ONLY";return report;
}
