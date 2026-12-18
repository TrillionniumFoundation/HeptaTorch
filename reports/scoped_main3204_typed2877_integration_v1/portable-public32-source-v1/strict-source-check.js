function checkPublic32Hia(definitions, selected) {
 const need=(x,m)=>{if(!x)throw Error("strict HIA source check: "+m);};
 const pars=s=>s?s.split(",").map(x=>{const m=/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/.exec(x);need(m,"typed parameter "+x);return{name:m[1],type:m[2]};}):[];
 const headers={};for(const[n,b]of Object.entries(definitions)){const m=/^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(b);need(m&&m[1]===n&&b.endsWith("\nend\n"),"whole named function "+n);headers[n]={params:pars(m[2]),returns:m[3]?m[3].split(","):[],entry:m[5],bytes:b.length};}
 const compatible=(got,want)=>got===want||(got==="mutbuf"&&want==="readbuf");
 const reports=[];
 for(const name of selected){
  const body=definitions[name],blocks={},order=[],names=new Set(),calls=[],edges=[];let block=null,instructions=0,assigned=0;
  for(const line of body.split("\n").slice(1,-2)){
   const m=/^block (\w+)\(([^)]*)\)$/.exec(line);
   if(m){need(!blocks[m[1]],"unique block "+name);block={name:m[1],params:pars(m[2]),lines:[]};need(block.params.length<=16,"native16 limit");blocks[m[1]]=block;order.push(m[1]);for(const p of block.params){need(!names.has(p.name),"unique SSA param "+name+"."+p.name);names.add(p.name);}continue;}
   need(block&&line.startsWith("  "),"complete block syntax "+name);block.lines.push(line);
  }
  const h=headers[name];need(blocks[h.entry]&&JSON.stringify(blocks[h.entry].params)===JSON.stringify(h.params),"exact function/entry arguments "+name);
  for(const b of Object.values(blocks)){
   const env=new Map(b.params.map(x=>[x.name,x.type]));let terminal=false;
   const values=s=>s?s.split(","):[];
   const type=x=>{need(env.has(x),"local definition before use "+name+"."+b.name+"."+x);return env.get(x);};
   function edge(target,args){const dst=blocks[target];need(dst&&args.length===dst.params.length,"declared typed block edge "+name);for(let i=0;i<args.length;i++)need(compatible(type(args[i]),dst.params[i].type),"edge operand type "+name);edges.push({from:b.name,to:target});}
   for(const line of b.lines){
    need(!terminal,"no instructions after terminator "+name);instructions++;
    let m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
    if(m){
     const[,variable,out,op,as,attrs]=m,a=values(as),types=a.map(type);need(!names.has(variable),"globally unique SSA assignment "+name+"."+variable);names.add(variable);assigned++;
     if(op==="const"){need(a.length===0&&/^\{"value":-?\d+\}$/.test(attrs||""),"complete constant");need(/^(u(8|16|32|64)|usize)$/.test(out),"unsigned selected constant");const n=BigInt(attrs.slice(9,-1));need(n>=0n&&n<(1n<<BigInt(out==="usize"?64:Number(out.slice(1)))),"constant full exact target64 width");}
     else if(op==="call"){const attr=JSON.parse(attrs);need(Object.keys(attr).length===1&&typeof attr.function==="string","exact call attribute");const callee=headers[attr.function];need(callee&&callee.params.length===a.length&&callee.returns.length===1,"whole resolved call arity "+attr.function);types.forEach((t,i)=>need(compatible(t,callee.params[i].type),"call type "+name+"→"+attr.function));need(compatible(callee.returns[0],out),"call result type");calls.push(attr.function);}
     else if(op==="buffer.len"){need(a.length===1&&["mutbuf","readbuf"].includes(types[0])&&out==="usize"&&!attrs,"buffer length signature");}
     else if(op==="buffer.load"){need(a.length===2&&["mutbuf","readbuf"].includes(types[0])&&types[1]==="usize"&&out==="u8"&&!attrs,"byte buffer load signature");}
     else if(op==="int.cast"){need(a.length===1&&/^(u(8|16|32|64)|usize)$/.test(types[0])&&/^(u(8|16|32|64)|usize)$/.test(out)&&attrs==='{"mode":"wrap"}',"exact unsigned wrapping cast");}
     else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){need(a.length===2&&types[0]===types[1]&&out==="bool"&&!attrs,"comparison signature");}
     else if(/^bool\.(and|or)$/.test(op)){need(a.length===2&&types.every(t=>t==="bool")&&out==="bool"&&!attrs,"boolean signature");}
     else if(op==="bool.not"){need(a.length===1&&types[0]==="bool"&&out==="bool"&&!attrs,"boolean not");}
     else if(op==="select"){need(a.length===3&&types[0]==="bool"&&types[1]===types[2]&&out===types[1]&&!attrs,"select signature");}
     else if(/^(int\.(add|sub|mul)\.wrap|int\.(div|rem|shl|shr|mul)\.checked|bit\.(or|and|xor))$/.test(op)){need(a.length===2&&types[0]===types[1]&&out===types[0]&&/^(u(8|16|32|64)|usize)$/.test(out)&&!attrs,"integer signature "+op);}
     else throw Error("unsupported selected operator "+name+" "+op);
     env.set(variable,out);continue;
    }
    m=/^  jump (\w+)\(([^)]*)\)$/.exec(line);if(m){edge(m[1],values(m[2]));terminal=true;continue;}
    m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){need(type(m[1])==="bool","branch condition type");edge(m[2],values(m[3]));edge(m[4],values(m[5]));terminal=true;continue;}
    m=/^  ret\(([^)]*)\)$/.exec(line);if(m){const a=values(m[1]);need(a.length===h.returns.length,"return arity");a.forEach((x,i)=>need(compatible(type(x),h.returns[i]),"return type"));terminal=true;continue;}
    throw Error("unparsed entire selected instruction "+name+" "+line);
   }
   need(terminal,"every selected block terminates "+name+"."+b.name);
  }
  const reached=new Set([h.entry]);let changed=true;while(changed){changed=false;for(const e of edges)if(reached.has(e.from)&&!reached.has(e.to)){reached.add(e.to);changed=true;}}
  need(reached.size===order.length,"no unreachable selected blocks "+name);
  reports.push({name,blocks:order.length,edges:edges.length,instructions,ssa_definitions:names.size,assignments:assigned,calls:[...new Set(calls)].sort(),all_local_use_def_and_types:true});
 }
 const allCalls={},missing=new Set();let allCallsites=0;
 for(const[n,b]of Object.entries(definitions)){
  const found=[];for(const m of b.matchAll(/^  \w+:\w+ = call\(([^)]*)\) \{"function":"([^"]+)"\}$/gm)){
   const callee=headers[m[2]],arity=m[1]?m[1].split(",").length:0;
   if(!callee){missing.add(m[2]);continue;}need(callee.params.length===arity&&callee.returns.length===1,"all whole function call arities "+n+"→"+m[2]);found.push(m[2]);allCallsites++;
  }allCalls[n]=[...new Set(found)];
 }
 const colors={},stack=[];function visit(n){need(colors[n]!==1,"whole recursive call cycle "+[...stack,n].join("→"));if(colors[n]===2)return;colors[n]=1;stack.push(n);for(const c of allCalls[n])visit(c);stack.pop();colors[n]=2;}
 for(const n of Object.keys(definitions))visit(n);
 const closure=new Set();function reach(n){if(closure.has(n))return;closure.add(n);for(const c of allCalls[n])reach(c);}for(const n of selected)reach(n);
 return{status:"PASS_SELECTED_STRICT_SSA_AND_WHOLE_RESOLVED_ARITY_DAG",selected:reports,totals:{functions:reports.length,blocks:reports.reduce((a,b)=>a+b.blocks,0),edges:reports.reduce((a,b)=>a+b.edges,0),instructions:reports.reduce((a,b)=>a+b.instructions,0),ssa_definitions:reports.reduce((a,b)=>a+b.ssa_definitions,0)},complete_function_headers:Object.keys(headers).length,complete_resolved_call_sites:allCallsites,missing:[...missing].sort(),closure:[...closure].sort(),entire_DAG_checked:true};
}