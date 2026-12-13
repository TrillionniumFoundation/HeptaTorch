function(text,bodies) {
 const first=text.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/);
 if(!first) throw new Error("header");
 const split=x=>x?x.split(",").map(s=>s.trim()):[],typed=x=>split(x).map(p=>p.split(":"));
 const blocks=[...text.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)];
 const names=new Set(),defs=new Set(),blockmap={};let maxp=0,calls=0,edges=0,dupbuf=0;
 for(const b of blocks){if(names.has(b[1]))throw new Error("duplicate block");names.add(b[1]);const p=typed(b[2]);maxp=Math.max(maxp,p.length);blockmap[b[1]]=p;for(const[n]of p){if(defs.has(n))throw new Error("duplicate SSA parameter "+n);defs.add(n);}}
 const signatures=Object.fromEntries(Object.entries(bodies).map(([n,b])=>{const m=b.match(/^fn \w+\(([^)]*)\) -> \(([^)]*)\)/);return[n,{params:typed(m[1]),returns:m[2]}];}));
 for(const b of blocks){
  const local=new Map(typed(b[2]));
  const use=x=>{if(!local.has(x))throw new Error(first[1]+"/"+b[1]+" undefined "+x);return local.get(x);};
  const edge=(n,argstr)=>{if(!(n in blockmap))throw new Error("missing "+n);const a=split(argstr),p=blockmap[n];if(a.length!==p.length)throw new Error("edge count "+n);a.forEach((v,i)=>{if(use(v)!==p[i][1])throw new Error("edge type "+n);});edges++;};
  const lines=b[3].trimEnd().split("\n");
  for(let i=0;i<lines.length;i++){
   const l=lines[i].trim(),ins=l.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);
   if(ins){const[,dest,type,op,args,attrs]=ins;if(defs.has(dest))throw new Error("duplicate SSA "+dest);const actual=split(args);actual.forEach(use);
    if(op==="call"){const a=JSON.parse(attrs||"{}"),sig=signatures[a.function];if(!sig)throw new Error("missing call "+a.function);if(sig.params.length!==actual.length)throw new Error("call arity "+a.function);actual.forEach((v,j)=>{if(use(v)!==sig.params[j][1])throw new Error("call type "+a.function+"/"+j);});if(type!==sig.returns)throw new Error("return type");const bs=actual.filter(v=>use(v)==="mutbuf");if(new Set(bs).size!==bs.length){dupbuf++;throw new Error("duplicate mutable capability "+a.function);}calls++;}
    if(op.startsWith("compare.")&&type!=="bool")throw new Error("comparison return");defs.add(dest);local.set(dest,type);continue;
   }
   const br=l.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/),jump=l.match(/^jump (\w+)\(([^)]*)\)$/),ret=l.match(/^ret\((\w+)\)$/);
   if(br){if(use(br[1])!=="bool")throw new Error("branch condition");edge(br[2],br[3]);edge(br[4],br[5]);}
   else if(jump)edge(jump[1],jump[2]);else if(ret){if(use(ret[1])!==first[3])throw new Error("ret mismatch");}else throw new Error("unparsed "+l);
   if(i!==lines.length-1)throw new Error("nonfinal terminator");
  }
 }
 if(maxp>16)throw new Error("parameter bound");
 return {function:first[1],blocks:blocks.length,full_function_ssa_defs:defs.size,call_sites:calls,edges,max_block_parameters:maxp,repeated_mutbuf_call_arguments:dupbuf,qualification:"static_text_only_not_original_parser_or_compiler"};
}
