function replayPureHiaWord(functions,entry,args) {
  const mask=(1n<<64n)-1n,trace=[];
  const compiled={};
  function parse(name) {
    if(compiled[name])return compiled[name];
    const source=functions[name];if(typeof source!=="string")throw Error("missing complete function "+name);
    const header=/^fn ([A-Za-z0-9_]+)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\((\w+)\)\n/.exec(source);
    if(!header||header[1]!==name)throw Error("function header");
    const blocks={},lines=source.slice(header[0].length).trimEnd().split("\n");let block=null,ended=false;
    for(const line of lines) {
      const m=/^block (\w+)\(([^)]*)\)$/.exec(line);
      if(m){if(blocks[m[1]])throw Error("duplicate block");block={args:m[2]?m[2].split(",").map(v=>v.split(":")[0]):[],body:[]};blocks[m[1]]=block;}
      else if(line==="end"){ended=true;}
      else {if(!block||ended||!line.startsWith("  "))throw Error("whole function grammar");block.body.push(line.trim());}
    }
    if(!ended||!blocks[header[3]])throw Error("complete function end");
    return compiled[name]={entry:header[3],blocks};
  }
  function run(name,values,depth) {
    if(depth>16)throw Error("call depth");const p=parse(name);let label=p.entry,argv=values;
    for(let steps=0;steps<4096;steps++){
      const b=p.blocks[label];if(!b||b.args.length!==argv.length)throw Error("block arity");
      trace.push({function:name,block:label});let env={};b.args.forEach((n,i)=>env[n]=argv[i]);
      const get=n=>{if(!(n in env))throw Error("unbound operand "+n);return env[n];};
      const argsOf=s=>s?s.split(",").map(get):[];let transferred=false;
      for(const line of b.body){
        let m;
        if((m=/^ret\((\w+)\)$/.exec(line)))return get(m[1]);
        if((m=/^jump (\w+)\(([^)]*)\)$/.exec(line))){label=m[1];argv=argsOf(m[2]);transferred=true;break;}
        if((m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){const choice=get(m[1]);if(typeof choice!=="boolean")throw Error("boolean branch");label=choice?m[2]:m[4];argv=argsOf(choice?m[3]:m[5]);transferred=true;break;}
        m=/^(\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
        if(!m)throw Error("unsupported statement "+line);
        const [,result,type,op,operands,attrs]=m, a=argsOf(operands);let value;
        if(op==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(attrs||"");if(!c)throw Error("exact integer constant");value=BigInt(c[1]);if(value<0n||value>mask)throw Error("u64 literal range");}
        else if(op==="bit.and")value=a[0]&a[1];
        else if(op==="bit.or")value=a[0]|a[1];
        else if(op==="bit.xor")value=a[0]^a[1];
        else if(op==="bool.and")value=a[0]&&a[1];
        else if(op==="bool.or")value=a[0]||a[1];
        else if(op==="compare.eq")value=a[0]===a[1];
        else if(op==="compare.ne")value=a[0]!==a[1];
        else if(op==="compare.gt")value=a[0]>a[1];
        else if(op==="compare.lt")value=a[0]<a[1];
        else if(op==="compare.ge")value=a[0]>=a[1];
        else if(op==="compare.le")value=a[0]<=a[1];
        else if(op==="select")value=a[0]?a[1]:a[2];
        else if(op==="int.add.wrap")value=(a[0]+a[1])&mask;
        else if(op==="int.sub.wrap")value=(a[0]-a[1])&mask;
        else if(op==="int.shl.checked"||op==="int.shr.checked"){if(a[1]<0n||a[1]>=64n)throw Error("shift bound");value=op==="int.shl.checked"?(a[0]<<a[1])&mask:a[0]>>a[1];}
        else if(op==="call"){const c=/^\{"function":"(\w+)"\}$/.exec(attrs||"");if(!c)throw Error("exact call");value=run(c[1],a,depth+1);}
        else throw Error("selected source operation not supported "+op);
        if((type==="bool")!==(typeof value==="boolean")||(type==="u64"&&(typeof value!=="bigint"||value<0n||value>mask)))throw Error("result type");
        if(result in env)throw Error("single assignment");env[result]=value;
      }
      if(!transferred)throw Error("unterminated block");
    }
    throw Error("diagnostic step bound");
  }
  const value=run(entry,args,0);return {value,trace};
}
