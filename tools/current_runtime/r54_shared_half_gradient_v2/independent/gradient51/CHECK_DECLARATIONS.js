function checkWholeHIADeclarations(raw){
 const need=(v,s)=>{if(!v)throw Error(s);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const lines=raw.trimEnd().split("\n"),header=lines.shift().match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/);
 need(header&&lines.pop()==="end","function frame");
 const params=s=>s?s.split(",").map(p=>p.split(":")):[],blocks={},all=new Set();let q;let assignments=0;
 for(const line of lines){const m=line.match(/^block (\w+)\(([^)]*)\)$/);if(m){need(!blocks[m[1]],"duplicate block");q={params:params(m[2]),lines:[]};blocks[m[1]]=q;for(const[n,t]of q.params){need(!all.has(n)&&["mutbuf","u64","bool"].includes(t),"unique typed block declaration");all.add(n);}}else{need(q&&line.startsWith("  "),"block line");q.lines.push(line.slice(2));}}
 need(same(params(header[2]),blocks[header[5]].params),"formal entry binding");
 const edges=[],calls=[];
 for(const[name,b]of Object.entries(blocks)){const scope=new Map(b.params);let terminal=false;
  const args=s=>(s?s.split(","):[]).map(n=>{need(scope.has(n),"local declared use");return scope.get(n);});
  const edge=(target,a)=>{need(blocks[target]&&same(args(a),blocks[target].params.map(x=>x[1])),"complete typed edge");edges.push([name,target]);};
  for(const line of b.lines){need(!terminal,"instruction after terminator");let m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);if(m){const[,n,t,op,a,attr]=m;need(!all.has(n),"global unique SSA");const ts=args(a);if(op==="call")calls.push({function:JSON.parse(attr).function,parameters:ts,result:t});else if(op==="const")need(t==="u64"&&ts.length===0,"constant type");else if(/^int\.(add|mul)\.wrap$/.test(op)||/^int\.(rem|div)\.checked$/.test(op)||op==="bit.or")need(ts.join()==="u64,u64"&&t==="u64","integer operation type");else if(/^compare\./.test(op))need(ts.length===2&&ts[0]===ts[1]&&t==="bool","comparison type");else if(op==="bool.and"||op==="bool.or")need(ts.join()==="bool,bool"&&t==="bool","boolean operation type");else if(op==="select")need(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2]&&t===ts[1],"select type");else throw Error("unreviewed operation");scope.set(n,t);all.add(n);assignments++;continue;}
   m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){edge(m[1],m[2]);terminal=true;continue;}
   m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);if(m){need(scope.get(m[1])==="bool","branch condition");edge(m[2],m[3]);edge(m[4],m[5]);terminal=true;continue;}
   m=line.match(/^ret\(([^)]*)\)$/);need(m&&same(args(m[1]),header[3].split(",")),"return type");terminal=true;
  }need(terminal,"unterminated block");
 }
 const todo=[header[5]],seen=new Set();while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);for(const[a,b]of edges)if(a===n)todo.push(b);}need(seen.size===Object.keys(blocks).length,"reachable complete CFG");
 return {blocks:Object.keys(blocks).length,assignments,ssa:all.size,max_parameters:Math.max(...Object.values(blocks).map(x=>x.params.length)),edges,calls,scope:"Whole internal declarations/local-use/typed CFG. External callee ABI is recorded, not independently requalified by this checker."};
}