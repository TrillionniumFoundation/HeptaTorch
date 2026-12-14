return function geometryInterpreter(bodies){
 const MASK=(1n<<64n)-1n,need=(x,m)=>{if(!x)throw Error(m);};
 function parse(text){
  const head=text.match(/^fn ([A-Za-z_]\w*)\(([^)]*)\).*entry\((\w+)\)/);need(head,"whole function header");
  const blocks={},params=s=>s?s.split(",").map(x=>x.split(":")[0]):[];
  let current=null;
  for(const raw of text.split("\n").slice(1)){const line=raw.trim();if(!line||line==="end")continue;const b=line.match(/^block (\w+)\(([^)]*)\)$/);if(b){need(!blocks[b[1]],"unique block");current={args:params(b[2]),lines:[]};blocks[b[1]]=current;continue;}need(current,"instruction block");current.lines.push(line);}
  return{name:head[1],args:params(head[2]),entry:head[3],blocks};
 }
 const funcs=Object.fromEntries(Object.values(bodies).map(x=>{const f=parse(x);return[f.name,f];}));
 function at(s,v,n){need(v>=0n&&v<=BigInt(s.mem.length-n),"bounded model memory");return Number(v);}
 function getw(s,v){const p=at(s,v,8);let x=0n;for(let i=7;i>=0;i--)x=(x<<8n)|BigInt(s.mem[p+i]);s.reads++;return x;}
 function putw(s,v,x){const p=at(s,v,8);for(let i=0;i<8;i++){s.mem[p+i]=Number(x&255n);x>>=8n;}s.writes++;return 1n;}
 function call(name,args){if(name==="getw")return getw(...args);if(name==="putw")return putw(...args);if(name==="terror"){const[s,e]=args;if(s.error===0n)s.error=e;return 0n;}if(name==="rankn_copy_within_owner"){const[s,from,to,n]=args,fr=at(s,from,Number(n)),tr=at(s,to,Number(n));s.mem.copyWithin(tr,fr,fr+Number(n));s.byte_copies+=Number(n);return 1n;}need(funcs[name],"unexpected model host call "+name);return run(name,args);}
 function run(name,args){const f=funcs[name];need(f&&args.length===f.args.length,"exact function arity");let block=f.entry,values=args,steps=0;
  while(true){need(++steps<=20000,"finite block budget");const b=f.blocks[block];need(b&&b.args.length===values.length,"exact block arity");const env=Object.fromEntries(b.args.map((x,i)=>[x,values[i]])),read=x=>{need(Object.hasOwn(env,x),"defined SSA value "+x);return env[x];},argv=x=>x?x.split(",").map(read):[];
   let transfer=false;
   for(const line of b.lines){
    let m=line.match(/^ret\(([^)]*)\)$/);if(m){const a=argv(m[1]);need(a.length===1,"single result");return a[0];}
    m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){block=m[1];values=argv(m[2]);transfer=true;break;}
    m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);if(m){const c=read(m[1]);need(typeof c==="boolean","Boolean branch");block=c?m[2]:m[4];values=argv(c?m[3]:m[5]);transfer=true;break;}
    m=line.match(/^(\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);need(m,"supported SSA instruction "+line);const[,dest,type,op,as,meta]=m,a=argv(as);let r;
    if(op==="const"){const k=meta.match(/"value":(-?\d+|true|false)/);need(k,"exact constant");r=type==="u64"?(BigInt(k[1])&MASK):k[1]==="true";}
    else if(op==="call")r=call(JSON.parse(meta).function,a);
    else if(op==="select")r=a[0]?a[1]:a[2];
    else if(op==="int.add.wrap")r=(a[0]+a[1])&MASK;
    else if(op==="int.sub.wrap")r=(a[0]-a[1])&MASK;
    else if(op==="int.mul.wrap")r=(a[0]*a[1])&MASK;
    else if(op==="int.div.checked"){need(a[1]!==0n,"checked division");r=a[0]/a[1];}
    else if(op==="int.rem.checked"){need(a[1]!==0n,"checked remainder");r=a[0]%a[1];}
    else if(op==="bit.or")r=a[0]|a[1];
    else if(op==="bool.or")r=a[0]||a[1];
    else if(op==="bool.and")r=a[0]&&a[1];
    else if(op==="compare.eq")r=a[0]===a[1];
    else if(op==="compare.ne")r=a[0]!==a[1];
    else if(op==="compare.lt")r=a[0]<a[1];
    else if(op==="compare.le")r=a[0]<=a[1];
    else if(op==="compare.gt")r=a[0]>a[1];
    else if(op==="compare.ge")r=a[0]>=a[1];else throw Error("unsupported instruction "+op);
    need(type==="u64"?typeof r==="bigint"&&r>=0n&&r<=MASK:typeof r==="boolean","exact primitive result type");need(!Object.hasOwn(env,dest),"SSA unique within block");env[dest]=r;
   }
   need(transfer,"complete block terminator");
  }
 }
 return{run,getw,putw,state:(n=65536)=>({mem:new Uint8Array(n),error:0n,reads:0,writes:0,byte_copies:0}),function_names:Object.keys(funcs).sort(),scope:"Only exact shape/offset/dimension-normalization HIA is interpreted; getw/putw/copy primitives use a bounded model buffer. Owner/allocator/audit/command/native/runtime not executed."};
};