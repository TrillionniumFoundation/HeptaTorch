function ownerInstructionReader(bodies){
  const functions=new Map(),mask=(x,t)=>BigInt.asUintN(t==="u8"?8:t==="u32"?32:64,x);
  for(const[name,body]of Object.entries(bodies)){
    const header=/^fn \w+\([^)]*\) -> \([^)]*\) effects\([^)]*\) entry\((\w+)\)\n/.exec(body);if(!header)throw Error("function header "+name);
    const blocks=new Map();let block;
    for(const line of body.slice(header[0].length).trimEnd().split("\n")){
      if(line==="end")continue;const b=/^block (\w+)\(([^)]*)\)$/.exec(line);
      if(b){block={params:b[2]?b[2].split(",").map(v=>v.split(":")[0]):[],ins:[]};blocks.set(b[1],block);continue;}
      const a=/^  (?:(\w+):(\w+)|(_)) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
      if(a){block.ins.push({name:a[1]||"_",type:a[2],op:a[4],args:a[5]?a[5].split(","):[],value:a[4]==="const"?BigInt(/"value":([0-9]+)/.exec(a[6])?.[1]??"-1"):null,attr:a[6]&&a[4]!=="const"?JSON.parse(a[6]):null});continue;}
      const r=/^  ret\(([^)]*)\)$/.exec(line),j=/^  jump (\w+)\(([^)]*)\)$/.exec(line),c=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
      const split=s=>s?s.split(","):[];
      if(r)block.tail={op:"ret",args:split(r[1])};
      else if(j)block.tail={op:"jump",to:j[1],args:split(j[2])};
      else if(c)block.tail={op:"branch",test:c[1],yes:c[2],yesArgs:split(c[3]),no:c[4],noArgs:split(c[5])};
      else throw Error("unknown source line "+line);
    }
    functions.set(name,{entry:header[1],blocks});
  }
  let steps=0,calls=0,limit=0;const cover=new Map();
  function at(buf,a,count=1n){if(a<0n||a+count>BigInt(buf.length))throw Error("buffer bounds");return Number(a);}
  function go(name,args,start){
    const fn=functions.get(name);if(!fn)throw Error("missing original function "+name);calls++;let label=start||fn.entry,values=args;
    for(;;){
      if(++steps>limit)throw Error("SOURCE interpreter finite step bound");const b=fn.blocks.get(label);if(!b||b.params.length!==values.length)throw Error("execution edge");
      cover.set(name+"/"+label,(cover.get(name+"/"+label)||0)+1);const env=new Map(b.params.map((p,i)=>[p,values[i]]));
      for(const ins of b.ins){
        if(++steps>limit)throw Error("SOURCE interpreter finite step bound");const a=ins.args.map(n=>{if(!env.has(n))throw Error("undefined execution "+n);return env.get(n);});let v;
        switch(ins.op){
          case "const":v=ins.value;break;
          case "call":v=go(ins.attr.function,a);break;
          case "int.cast":v=mask(a[0],ins.type);break;
          case "int.add.wrap":v=mask(a[0]+a[1],ins.type);break;
          case "int.sub.wrap":v=mask(a[0]-a[1],ins.type);break;
          case "int.mul.wrap":v=mask(a[0]*a[1],ins.type);break;
          case "int.div.checked":if(a[1]===0n)throw Error("checked division by zero");v=mask(a[0]/a[1],ins.type);break;
          case "int.rem.checked":if(a[1]===0n)throw Error("checked remainder by zero");v=mask(a[0]%a[1],ins.type);break;
          case "int.shl.checked":if(a[1]>=64n)throw Error("checked shift");v=mask(a[0]<<a[1],ins.type);break;
          case "int.shr.checked":if(a[1]>=64n)throw Error("checked shift");v=mask(a[0]>>a[1],ins.type);break;
          case "bit.and":v=a[0]&a[1];break;case "bit.or":v=a[0]|a[1];break;case "bit.xor":v=a[0]^a[1];break;
          case "compare.eq":v=a[0]===a[1];break;case "compare.ne":v=a[0]!==a[1];break;case "compare.lt":v=a[0]<a[1];break;case "compare.le":v=a[0]<=a[1];break;case "compare.gt":v=a[0]>a[1];break;case "compare.ge":v=a[0]>=a[1];break;
          case "bool.and":v=a[0]&&a[1];break;case "bool.or":v=a[0]||a[1];break;case "bool.not":v=!a[0];break;
          case "select":v=a[0]?a[1]:a[2];break;
          case "buffer.len":v=BigInt(a[0].length);break;
          case "buffer.load":v=BigInt(a[0][at(a[0],a[1])]);break;
          case "buffer.store":a[0][at(a[0],a[1])]=Number(a[2]);break;
          case "buffer.fill_range":{const n=at(a[0],a[1],a[2]);a[0].fill(Number(a[3]),n,n+Number(a[2]));break;}
          default:throw Error("unsupported original opcode "+ins.op);
        }
        if(ins.name!=="_")env.set(ins.name,v);
      }
      const t=b.tail;if(t.op==="ret"){if(t.args.length!==1)throw Error("return arity");return env.get(t.args[0]);}
      if(t.op==="jump"){label=t.to;values=t.args.map(n=>env.get(n));}
      else if(env.get(t.test)){label=t.yes;values=t.yesArgs.map(n=>env.get(n));}
      else{label=t.no;values=t.noArgs.map(n=>env.get(n));}
    }
  }
  return{run(name,args,start=null,maximum=12000000){steps=0;calls=0;limit=maximum;cover.clear();const result=go(name,args,start);return{result,steps,calls,coverage:[...cover].map(([block,count])=>({block,count}))};}};
}
