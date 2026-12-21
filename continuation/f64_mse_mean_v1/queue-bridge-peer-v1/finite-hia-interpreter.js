function createMseBridgePeerInterpreter(hia,external,trace){
 if(typeof trace!=="function")throw Error("explicit NON_NATIVE trace required");
 const functions={};let current,block,calls=0;
 for(const line of hia.split("\n")){
  let m=/^fn (\w+)\([^)]*\) -> \([^)]*\) effects\([^)]*\) entry\((\w+)\)$/.exec(line);
  if(m){current={name:m[1],entry:m[2],blocks:{}};functions[m[1]]=current;continue;}
  m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){block={args:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:[]};current.blocks[m[1]]=block;continue;}
  if(current&&line.trim()&&line!=="end")block.lines.push(line.trim());
 }
 function run(name,args,budget={n:1000000}){
  calls++;trace({event:"call",name,args:args.map(x=>typeof x==="bigint"?{u64:x.toString()}:"NON_NATIVE_MEMORY")});if(!functions[name])return external(name,args);
  const fn=functions[name];let label=fn.entry,vals=args;
  while(true){
   if(--budget.n<0)throw Error("finite SOURCE model budget");
   trace({event:"block",name,label});
   const b=fn.blocks[label],vars=Object.fromEntries(b.args.map((n,i)=>[n,vals[i]]));let jumped=false;
   const read=s=>s?s.split(",").map(x=>{if(!Object.hasOwn(vars,x))throw Error("unbound "+x);return vars[x];}):[];
   for(const line of b.lines){
    let m=/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
    if(m){
     const[,n,type,op,as,md]=m,x=read(as);let y;
     if(op==="const")y=BigInt(md.slice(9,-1));
     else if(op==="call")y=run(JSON.parse(md).function,x,budget);
     else if(op==="select")y=x[0]?x[1]:x[2];
     else if(op==="bool.and")y=x[0]&&x[1];else if(op==="bool.or")y=x[0]||x[1];
     else if(op==="compare.eq")y=x[0]===x[1];else if(op==="compare.ne")y=x[0]!==x[1];
     else if(op==="compare.lt")y=x[0]<x[1];else if(op==="compare.le")y=x[0]<=x[1];else if(op==="compare.gt")y=x[0]>x[1];else if(op==="compare.ge")y=x[0]>=x[1];
     else if(op==="int.add.wrap")y=BigInt.asUintN(64,x[0]+x[1]);else if(op==="int.sub.wrap")y=BigInt.asUintN(64,x[0]-x[1]);else if(op==="int.mul.wrap")y=BigInt.asUintN(64,x[0]*x[1]);
     else if(op==="int.div.checked"){if(x[1]===0n)throw Error("zero integer divisor");y=x[0]/x[1];}
     else if(op==="int.rem.checked"){if(x[1]===0n)throw Error("zero integer remainder");y=x[0]%x[1];}
     else if(op==="int.shr.checked")y=x[0]>>x[1];else if(op==="int.shl.checked")y=BigInt.asUintN(64,x[0]<<x[1]);
     else if(op==="buffer.len")y=BigInt(x[0].byte_length);
     else if(op==="int.cast")y=BigInt.asUintN(64,x[0]);
     else if(op==="bit.and")y=x[0]&x[1];else if(op==="bit.or")y=x[0]|x[1];else throw Error("unknown operation "+op);
     vars[n]=y;continue;
    }
    m=/^jump (\w+)\(([^)]*)\)$/.exec(line);if(m){label=m[1];vals=read(m[2]);jumped=true;break;}
    m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){const yes=vars[m[1]];label=yes?m[2]:m[4];vals=read(yes?m[3]:m[5]);jumped=true;break;}
    m=/^ret\((\w+)\)$/.exec(line);if(m)return vars[m[1]];
    throw Error("invalid model line "+line);
   }if(!jumped)throw Error("unterminated block");
  }
 }
 return {run,calls:()=>calls,function_names:Object.keys(functions)};
}
