return (function checkOwner69Bridge(source,definitions) {
 function need(v,m){if(!v)throw Error("Owner69 bridge structure: "+m);}
 const header=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/;
 function signature(text){const h=text.match(header);need(h,"complete header");return {name:h[1],args:h[2]?h[2].split(",").map(s=>s.split(":")):[],returns:h[3]?h[3].split(","):[],entry:h[5],header:h[0]};}
 const sig=signature(source),lines=source.slice(sig.header.length).split("\n");need(lines.pop()===""&&lines.pop()==="end","complete end and EOF");
 const blocks={},order=[];let current=null;
 for(const line of lines){const m=line.match(/^block (\w+)\(([^)]*)\)$/);if(m){need(!blocks[m[1]],"unique block");current={name:m[1],args:m[2]?m[2].split(",").map(s=>s.split(":")):[],lines:[]};blocks[m[1]]=current;order.push(current);}else{need(current&&line.startsWith("  "),"whole complete block line");current.lines.push(line);}}
 need(blocks[sig.entry]&&JSON.stringify(blocks[sig.entry].args)===JSON.stringify(sig.args),"entry full signature");
 const wholeNames=new Set(),calls=[],edges=[],proof=[];
 function args(raw){return raw?raw.split(","):[];}
 for(const b of order){const local=new Map();for(const[n,t]of b.args){need(!local.has(n),"unique block argument");local.set(n,t);}
  let terminal=false;const row={block:b.name,parameters:b.args.length,instructions:0,terminal:null};
  function read(n){need(local.has(n),"defined local SSA operand "+b.name+"/"+n);return local.get(n);}
  function edge(name,raw){need(blocks[name],"existing branch target");const a=args(raw),p=blocks[name].args;need(a.length===p.length,"exact edge arity");for(let i=0;i<a.length;i++)need(read(a[i])===p[i][1],"exact edge type");edges.push([b.name,name]);}
  for(const line of b.lines){need(!terminal,"no instruction after terminal");let m=line.match(/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);
   if(m){const[,n,t,op,raw,attrs]=m,a=args(raw),types=a.map(read);need(!local.has(n)&&!wholeNames.has(n),"unique SSA definition");wholeNames.add(n);
    if(op==="const"){const at=JSON.parse(attrs);need(a.length===0&&Object.keys(at).join()==="value"&&t==="u64"&&Number.isSafeInteger(at.value)&&at.value>=0,"exact u64 literal");}
    else if(op==="call"){const at=JSON.parse(attrs);need(Object.keys(at).join()==="function"&&typeof definitions[at.function]==="string","complete existing call body");const target=signature(definitions[at.function]);need(JSON.stringify(types)===JSON.stringify(target.args.map(p=>p[1]))&&JSON.stringify([t])===JSON.stringify(target.returns),"exact call ABI");calls.push(at.function);}
    else if(op==="compare.eq"||op==="compare.ne"){need(!attrs&&types.length===2&&types[0]===types[1]&&t==="bool","exact comparison");}
    else if(op==="int.add.wrap"){need(!attrs&&types.length===2&&types.every(x=>x==="u64")&&t==="u64","exact address arithmetic");}
    else need(false,"unreviewed bridge operation "+op);
    local.set(n,t);row.instructions++;continue;
   }
   m=line.match(/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
   if(m){need(read(m[1])==="bool","branch boolean");edge(m[2],m[3]);edge(m[4],m[5]);terminal=true;row.terminal="branch";continue;}
   m=line.match(/^  ret\(([^)]*)\)$/);if(m){need(JSON.stringify(args(m[1]).map(read))===JSON.stringify(sig.returns),"exact return ABI");terminal=true;row.terminal="ret";continue;}
   need(false,"unconsumed complete instruction "+line);
  }
  need(terminal,"each complete block terminal");proof.push(row);
 }
 const reached=new Set(),todo=[sig.entry];while(todo.length){const n=todo.pop();if(reached.has(n))continue;reached.add(n);for(const[a,b]of edges)if(a===n)todo.push(b);}
 need(reached.size===order.length,"all declared blocks reachable");
 return {status:"PASS_HOSTED_LITERAL_BRIDGE_STRUCTURE_AND_CALL_ABI_ONLY",complete_blocks:proof,instructions:proof.reduce((n,r)=>n+r.instructions,0),unique_calls:[...new Set(calls)],complete_call_occurrences:calls,complete_edges:edges,Python_checker_executed:false,HIA_executed:false,native_executed:false};
});
