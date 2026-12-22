function createBinaryDAGTextMachine(rawBodies,external,observe) {
 const MASK=(1n<<64n)-1n, functions={};let steps=0,depth=0,maxDepth=0;
 for(const [name,raw] of Object.entries(rawBodies)){
  const h=/^fn ([A-Za-z_0-9]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);
  if(!h||h[1]!==name||!raw.endsWith("\nend\n"))throw Error("whole body "+name);
  const ms=[...raw.matchAll(/^block ([A-Za-z_0-9]+)\(([^)]*)\)\n/gm)],blocks={};
  for(let i=0;i<ms.length;i++){const m=ms[i];blocks[m[1]]={params:m[2]?m[2].split(",").map(s=>s.split(":")[0]):[],lines:raw.slice(m.index+m[0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};}
  functions[name]={entry:h[5],blocks};
 }
 function call(name,args){
  if(observe)observe(name,args);
  if(!functions[name])return external(name,args,call);
  if(++depth>64)throw Error("finite model helper-depth bound");
  maxDepth=Math.max(maxDepth,depth);const f=functions[name];let block=f.entry,values=args;
  try {for(;;){
   const b=f.blocks[block];if(!b||b.params.length!==values.length)throw Error("typed edge model "+name+"/"+block);
   const env=new Map(b.params.map((p,i)=>[p,values[i]]));let jumped=false;
   const value=n=>{if(!env.has(n))throw Error("unbound actual SSA "+n);return env.get(n);};
   const argsOf=t=>t?t.split(",").map(value):[];
   for(const line of b.lines){
    if(++steps>2000000)throw Error("finite model instruction bound");
    let m;
    if((m=/^  ret\(([^)]*)\)$/.exec(line))){const a=argsOf(m[1]);return a.length===1?a[0]:a;}
    if((m=/^  jump (\w+)\(([^)]*)\)$/.exec(line))){block=m[1];values=argsOf(m[2]);jumped=true;break;}
    if((m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){const yes=value(m[1]);if(typeof yes!=="boolean")throw Error("branch bool");block=yes?m[2]:m[4];values=argsOf(yes?m[3]:m[5]);jumped=true;break;}
    m=/^  (.+) = ([A-Za-z_0-9.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("instruction model "+line);
    const op=m[2],a=argsOf(m[3]);let result;
    if(op==="const"){const n=/^\{"value":([0-9]+)\}$/.exec(m[4]);if(!n)throw Error("u64 literal");result=BigInt(n[1]);}
    else if(op==="call"){const attr=JSON.parse(m[4]);result=call(attr.function,a);}
    else if(op.startsWith("compare.")){result=({eq:()=>a[0]===a[1],ne:()=>a[0]!==a[1],lt:()=>a[0]<a[1],le:()=>a[0]<=a[1],gt:()=>a[0]>a[1],ge:()=>a[0]>=a[1]}[op.slice(8)]||(()=>{throw Error(op);}))();}
    else if(op==="bool.and")result=a[0]&&a[1];else if(op==="bool.or")result=a[0]||a[1];else if(op==="bool.not")result=!a[0];
    else if(op==="bit.and")result=a[0]&a[1];else if(op==="bit.or")result=a[0]|a[1];else if(op==="bit.xor")result=a[0]^a[1];
    else if(op==="int.add.wrap")result=(a[0]+a[1])&MASK;else if(op==="int.sub.wrap")result=(a[0]-a[1])&MASK;else if(op==="int.mul.wrap")result=(a[0]*a[1])&MASK;
    else if(op==="int.div.checked"){if(a[1]===0n)throw Error("model divide trap");result=a[0]/a[1];}
    else if(op==="int.shl.checked"||op==="int.shr.checked"){if(a[1]>=64n)throw Error("model shift trap");result=op.includes(".shl.")?(a[0]<<a[1])&MASK:a[0]>>a[1];}
    else if(op==="select")result=a[0]?a[1]:a[2];else throw Error("unsupported actual opcode "+op);
    const lhs=m[1].replace(/^\(/,"").replace(/\)$/,"").split(",");const vs=lhs.length===1?[result]:result;if(!Array.isArray(vs)||vs.length!==lhs.length)throw Error("result arity");
    lhs.forEach((s,i)=>{if(s!=="_")env.set(s.split(":")[0],vs[i]);});
   }
   if(!jumped)throw Error("missing actual terminator "+name+"/"+block);
  }}finally{depth--;}
 }
 return {call,stats:()=>({executed_instructions:steps,max_helper_depth:maxDepth})};
}
