function parseSharedAuditSSA(src, signatures) {
 const allowed=new Set(["u64","bool","mutbuf"]),lines=src.trimEnd().split("\n"),head=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/.exec(lines[0]);
 if(!head||lines.at(-1)!=="end"||/[^\x00-\x7f]/.test(src))throw Error("whole ASCII function");
 const params=s=>s?s.split(",").map(x=>{const a=/^(\w+):(\w+)$/.exec(x);if(!a||!allowed.has(a[2]))throw Error("parameter");return{name:a[1],type:a[2]};}):[],args=s=>s?s.split(","):[];
 const blocks={};let current=null;
 for(const line of lines.slice(1,-1)){const m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){if(blocks[m[1]])throw Error("duplicate block");current={name:m[1],parameters:params(m[2]),lines:[]};if(current.parameters.length>16)throw Error("16 parameter bound");blocks[current.name]=current;}else{if(!current||!/^  /.test(line))throw Error("instruction outside block");current.lines.push(line.trim());}}
 if(!blocks[head[5]]||JSON.stringify(blocks[head[5]].parameters)!==JSON.stringify(params(head[2])))throw Error("entry ABI");
 const declared=new Set();let instructionCount=0;
 for(const b of Object.values(blocks)){const env={};for(const p of b.parameters){if(declared.has(p.name))throw Error("duplicate parameter");declared.add(p.name);env[p.name]=p.type;}b.instructions=[];
 for(let i=0;i<b.lines.length;i++){const line=b.lines[i],m=/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
 if(m){if(declared.has(m[1])||i===b.lines.length-1)throw Error("duplicate SSA or missing terminator");const a=args(m[4]),op=m[3];if(a.some(n=>!env[n]))throw Error("undefined operand in "+b.name+":"+line);let type,attr={};
 if(op==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(m[5]||"");if(a.length||!c||BigInt(c[1])>((1n<<64n)-1n))throw Error("exact u64 constant");type="u64";attr={value:c[1]};}
 else if(op==="call"){attr=JSON.parse(m[5]||"{}");const sig=signatures[attr.function];if(!sig||sig.returns.length!==1||JSON.stringify(a.map(n=>env[n]))!==JSON.stringify(sig.params))throw Error("complete call ABI "+attr.function);type=sig.returns[0];}
 else{if(m[5])throw Error("unexpected attributes");
 if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){if(a.length!==2||env[a[0]]!==env[a[1]])throw Error("compare type");type="bool";}
 else if(/^bool\.(and|or)$/.test(op)){if(a.length!==2||a.some(n=>env[n]!=="bool"))throw Error("bool type");type="bool";}
 else if(op==="bool.not"){if(a.length!==1||env[a[0]]!=="bool")throw Error("bool not");type="bool";}
 else if(/^(int\.(add|sub|mul)\.(wrap|checked)|int\.(div|rem|shl|shr)\.checked|bit\.(and|or|xor))$/.test(op)){if(a.length!==2||a.some(n=>env[n]!=="u64"))throw Error("u64 op");type="u64";}
 else if(op==="select"){if(a.length!==3||env[a[0]]!=="bool"||env[a[1]]!==env[a[2]])throw Error("select type");type=env[a[1]];}
 else throw Error("unsupported typed instruction "+op);}
 if(type!==m[2])throw Error("result type");declared.add(m[1]);env[m[1]]=type;instructionCount++;b.instructions.push({kind:"assign",name:m[1],type,op,args:a,attr});continue;}
 if(i!==b.lines.length-1)throw Error("early terminator");let t;
 const edge=(label,txt)=>{const a=args(txt),dest=blocks[label];if(!dest||a.some(n=>!env[n])||JSON.stringify(a.map(n=>env[n]))!==JSON.stringify(dest.parameters.map(x=>x.type)))throw Error("typed branch "+label);return[label,a];};
 if((t=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){if(env[t[1]]!=="bool")throw Error("branch predicate");b.instructions.push({kind:"branch",condition:t[1],edges:[edge(t[2],t[3]),edge(t[4],t[5])]});}
 else if((t=/^jump (\w+)\(([^)]*)\)$/.exec(line)))b.instructions.push({kind:"jump",edge:edge(t[1],t[2])});
 else if((t=/^ret\((\w+)\)$/.exec(line))){if(env[t[1]]!==head[3])throw Error("return ABI");b.instructions.push({kind:"ret",name:t[1]});}
 else throw Error("terminator "+line);
 }}
 return {name:head[1],header:head[0],entry:head[5],parameters:params(head[2]),blocks,summary:{blocks:Object.keys(blocks).length,instructions:instructionCount,unique_ssa_names:declared.size,max_block_parameters:Math.max(...Object.values(blocks).map(b=>b.parameters.length))}};
}