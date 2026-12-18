function reviewTypedHiaFunction(raw,signatures){
 const need=(v,m)=>{if(!v)throw Error("typed HIA block scope: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),params=s=>s?s.split(",").map(x=>x.split(":")):[];
 const header=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(raw);need(header,"whole function header");
 const name=header[1],resultTypes=header[3]?header[3].split(","):[],blocks={},lines=raw.slice(header[0].length).split("\n");let current=null;
 for(const line of lines){const m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){need(!blocks[m[1]],"unique block");blocks[m[1]]={params:params(m[2]),lines:[]};current=blocks[m[1]];}else if(line==="end"||line==="")continue;else{need(current&&line.startsWith("  "),"every complete body line");current.lines.push(line);}}
 need(blocks[header[5]]&&eq(blocks[header[5]].params,params(header[2])),"entry parameter interface");
 let instructions=0,calls=0,edges=0;const all=new Set();
 for(const[label,b]of Object.entries(blocks)){const env={};for(const[v,t]of b.params){need(!all.has(v),"unique block SSA "+v);all.add(v);env[v]=t;}let terminal=false;
 const types=args=>{const names=args?args.split(","):[];return names.map(v=>{need(Object.hasOwn(env,v),"in-block definition "+name+"."+label+" "+v);return env[v];});};
 const target=(dest,args)=>{need(blocks[dest],"declared target "+dest);need(eq(types(args),blocks[dest].params.map(x=>x[1])),"branch target types "+dest);edges++;};
 for(const line of b.lines){need(!terminal,"no instruction after transfer");let m;
 if((m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line))){const[v,t,op,args]=m.slice(1,5),a=types(args),attr=m[5]?JSON.parse(m[5]):{};need(!all.has(v),"unique result SSA "+v);all.add(v);instructions++;
 if(op==="const"){need(a.length===0&&Object.keys(attr).join(",")==="value"&&/^u(8|16|32|64|size)$/.test(t)&&Number.isSafeInteger(attr.value)&&attr.value>=0&&BigInt(attr.value)<(1n<<BigInt(t==="usize"?64:Number(t.slice(1)))),"exact unsigned const");}
 else if(op==="call"){const sig=signatures[attr.function];need(sig&&eq(a,sig[0])&&eq([t],sig[1]),"exact callee ABI "+attr.function);need(sig[2].every(x=>header[4].split(",").includes(x)),"call effects");calls++;}
 else if(op==="int.add.wrap"||op==="int.mul.wrap"||op==="bit.or"){need(a.length===2&&a.every(x=>x===t)&&/^u(8|16|32|64|size)$/.test(t),"typed integer binary");}
 else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){need(t==="bool"&&a.length===2&&a[0]===a[1]&&/^u(8|16|32|64|size)$/.test(a[0]),"typed integer comparison");}
 else if(op==="select"){need(Object.keys(attr).length===0&&eq(a,["bool","u64","u64"])&&t==="u64","typed u64 select");}
 else if(op==="bool.and"||op==="bool.or"){need(t==="bool"&&eq(a,["bool","bool"]),"boolean binary");}
 else throw Error("unreviewed typed opcode "+op);
 env[v]=t;
 }else if((m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){need(env[m[1]]==="bool","bool branch");target(m[2],m[3]);target(m[4],m[5]);terminal=true;}
 else if((m=/^  jump (\w+)\(([^)]*)\)$/.exec(line))){target(m[1],m[2]);terminal=true;}
 else if((m=/^  ret\(([^)]*)\)$/.exec(line))){need(eq(types(m[1]),resultTypes),"function result types");terminal=true;}
 else throw Error("unparsed complete HIA line "+line);
 }
 need(terminal,"every block terminates");
 }
 return{name,blocks:Object.keys(blocks).length,instructions,calls,edges,unique_SSA_names:all.size,all_variables_scoped_to_current_block:true,all_calls_have_exact_argument_and_result_types:true,all_transfers_typed:true};
}
