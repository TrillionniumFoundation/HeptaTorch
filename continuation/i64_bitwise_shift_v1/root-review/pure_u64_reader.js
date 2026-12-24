function createRootPureU64HIAReader(raw) {
 const U=(1n<<64n)-1n,need=(x,m)=>{if(!x)throw Error("pure HIA review: "+m);};
 const lines=raw.trimEnd().split("\n"),head=lines.shift();
 need(/^fn [a-zA-Z0-9_]+\([^)]*\) -> \(u64\) effects\(read,write,trap\) entry\(start\)$/.test(head),"fixed pure function shape");
 need(lines.pop()==="end","complete function end");
 const blocks=new Map(),symbols=new Set();let current=null;
 const args=s=>s===""?[]:s.split(",");
 function addSymbol(n){need(/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(n)&&!symbols.has(n),"unique complete SSA "+n);symbols.add(n);}
 for(const line of lines){
   const b=/^block ([a-zA-Z0-9_]+)\(([^)]*)\)$/.exec(line);
   if(b){need(!blocks.has(b[1]),"unique block");current={name:b[1],params:args(b[2]).map(p=>{const m=/^([a-zA-Z0-9_]+):(u64|bool)$/.exec(p);need(!!m,"pure block parameter");addSymbol(m[1]);return{name:m[1],type:m[2]};}),ops:[]};blocks.set(b[1],current);continue;}
   need(current&&line.startsWith("  "),"complete body line");
   const text=line.slice(2);
   const assign=/^([a-zA-Z0-9_]+):(u64|bool) = ([a-zA-Z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(text);
   if(assign){addSymbol(assign[1]);let constant=null;
     if(assign[3]==="const"){need(assign[4]==="","const has no operands");const c=/^\{"value":([0-9]+)\}$/.exec(assign[5]??"");need(!!c,"exact decimal u64 literal");constant=BigInt(c[1]);need(constant<=U,"bounded constant");}
     else need(assign[5]===undefined,"no hidden instruction attributes");
     current.ops.push({kind:"assign",name:assign[1],type:assign[2],op:assign[3],args:args(assign[4]),constant});continue;}
   const jump=/^jump ([a-zA-Z0-9_]+)\(([^)]*)\)$/.exec(text);
   if(jump){current.ops.push({kind:"jump",name:jump[1],args:args(jump[2])});continue;}
   const branch=/^branch ([a-zA-Z0-9_]+) ([a-zA-Z0-9_]+)\(([^)]*)\) ([a-zA-Z0-9_]+)\(([^)]*)\)$/.exec(text);
   if(branch){current.ops.push({kind:"branch",condition:branch[1],yes:{name:branch[2],args:args(branch[3])},no:{name:branch[4],args:args(branch[5])}});continue;}
   const ret=/^ret\(([a-zA-Z0-9_]+)\)$/.exec(text);
   need(!!ret,"supported exact body instruction: "+text);current.ops.push({kind:"ret",value:ret[1]});
 }
 need(blocks.has("start"),"start block");
 for(const b of blocks.values()){need(b.ops.length>0&&["jump","branch","ret"].includes(b.ops.at(-1).kind),"one final transfer");need(b.ops.slice(0,-1).every(o=>o.kind==="assign"),"no statements after transfer");}
 const isU=x=>typeof x==="bigint"&&x>=0n&&x<=U;
 function run(inputs){let label="start",values=inputs,visited=[];
   for(let steps=0;steps<256;steps++){
     const b=blocks.get(label);need(b&&b.params.length===values.length,"exact block arguments");
     need(!visited.includes(label),"acyclic pure CFG");visited.push(label);
     const vars=new Map();for(let i=0;i<b.params.length;i++){const p=b.params[i],v=values[i];need(p.type==="u64"?isU(v):typeof v==="boolean","typed block value");vars.set(p.name,v);}
     const get=n=>{need(vars.has(n),"explicit block-local operand "+n);return vars.get(n);};
     let transfer=false;
     for(const o of b.ops){
       if(o.kind==="ret"){const result=get(o.value);need(isU(result),"u64 return");return {value:result,blocks:visited};}
       if(o.kind==="jump"||o.kind==="branch"){let t=o;if(o.kind==="branch"){const c=get(o.condition);need(typeof c==="boolean","bool branch");t=c?o.yes:o.no;}label=t.name;values=t.args.map(get);transfer=true;break;}
       const a=o.args.map(get);let v;
       if(o.op==="const")v=o.constant;
       else if(o.op==="select"){need(a.length===3&&typeof a[0]==="boolean"&&isU(a[1])&&isU(a[2]),"typed select");v=a[0]?a[1]:a[2];}
       else if(o.op.startsWith("compare.")){need(a.length===2&&isU(a[0])&&isU(a[1]),"u64 comparison");const x=a[0],y=a[1];switch(o.op){case"compare.eq":v=x===y;break;case"compare.ne":v=x!==y;break;case"compare.lt":v=x<y;break;case"compare.le":v=x<=y;break;case"compare.gt":v=x>y;break;case"compare.ge":v=x>=y;break;default:throw Error("unknown compare");}}
       else if(o.op.startsWith("bool.")){need(a.every(x=>typeof x==="boolean"),"bool inputs");switch(o.op){case"bool.and":need(a.length===2,"binary bool");v=a[0]&&a[1];break;case"bool.or":need(a.length===2,"binary bool");v=a[0]||a[1];break;case"bool.not":need(a.length===1,"unary bool");v=!a[0];break;default:throw Error("unknown bool");}}
       else {need(a.length===2&&a.every(isU),"binary u64 input");const [x,y]=a;
         switch(o.op){case"int.add.wrap":v=(x+y)&U;break;case"int.sub.wrap":v=(x-y)&U;break;case"int.mul.wrap":v=(x*y)&U;break;case"bit.and":v=x&y;break;case"bit.or":v=x|y;break;case"bit.xor":v=x^y;break;case"int.div.checked":need(y!==0n,"checked divisor");v=x/y;break;case"int.rem.checked":need(y!==0n,"checked remainder divisor");v=x%y;break;case"int.shl.checked":need(y<64n&&x<=(U>>y),"checked exact unsigned shift");v=x<<y;break;case"int.shr.checked":need(y<64n,"checked logical shift count");v=x>>y;break;default:throw Error("unsupported pure instruction "+o.op);}
       }
       need(o.type==="u64"?isU(v):typeof v==="boolean","typed exact result");vars.set(o.name,v);
     }need(transfer,"transfer before next block");
   }throw Error("pure CFG step bound");
 }
 return {run,block_count:blocks.size,unique_SSA:symbols.size,instructions:[...blocks.values()].reduce((n,b)=>n+b.ops.filter(o=>o.kind==="assign").length,0),actual_native:false};
}