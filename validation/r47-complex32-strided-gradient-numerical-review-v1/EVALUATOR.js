function makePureArithmeticReview(rawFunctions) {
 const MASK=(1n<<64n)-1n, funcs={}, statistics={calls:{},blocks:0,instructions:0};
 const fail=(m)=>{throw Error(m)};
 const split=(s)=>s===""?[]:s.split(",").map(x=>x.trim());
 function parse(raw) {
  const lines=raw.split("\n");if(lines.pop()!=="")fail("missing final newline");
  const head=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(u64\) effects\(read,write,trap\) entry\(([A-Za-z0-9_]+)\)$/.exec(lines.shift());
  if(!head||lines.pop()!=="end")fail("function envelope");
  const f={name:head[1],entry:head[3],params:split(head[2]).map(x=>x.split(":")),blocks:{}};
  let b;
  for(const l of lines) {
   let m;
   if((m=/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(l))){b={params:split(m[2]).map(x=>x.split(":")),instructions:[],terminal:null};if(f.blocks[m[1]])fail("duplicate block");f.blocks[m[1]]=b;continue;}
   if(!b||b.terminal)fail("unexpected line "+l);
   if((m=/^  ([A-Za-z0-9_]+):(u64|bool) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(l))){
    const x={name:m[1],type:m[2],op:m[3],args:split(m[4]),attrs:m[5]||null};
    if(x.op==="const"){
     const cm=/^\{"value":([0-9]+|true|false)\}$/.exec(x.attrs||"");if(!cm)fail("const syntax");
     x.value=cm[1]==="true"?true:cm[1]==="false"?false:BigInt(cm[1]);
    }else if(x.op==="call"){
     const cm=/^\{"function":"([A-Za-z0-9_]+)"\}$/.exec(x.attrs||"");if(!cm)fail("callee syntax");x.callee=cm[1];
    }else if(x.attrs)fail("unexpected attrs");
    b.instructions.push(x);continue;
   }
   if((m=/^  ret\(([A-Za-z0-9_]+)\)$/.exec(l))){b.terminal={kind:"ret",value:m[1]};continue;}
   if((m=/^  jump ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(l))){b.terminal={kind:"jump",target:m[1],args:split(m[2])};continue;}
   if((m=/^  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(l))){b.terminal={kind:"branch",cond:m[1],yes:m[2],yesArgs:split(m[3]),no:m[4],noArgs:split(m[5])};continue;}
   fail("unsupported syntax "+l);
  }
  for(const b of Object.values(f.blocks))if(!b.terminal)fail("missing terminator");
  return f;
 }
 for(const [n,raw] of Object.entries(rawFunctions)){const f=parse(raw);if(f.name!==n)fail("function name mismatch");funcs[n]=f;}
 const get=(env,n)=>Object.prototype.hasOwnProperty.call(env,n)?env[n]:fail("undefined "+n);
 function instruction(x,env,depth){
  statistics.instructions++;
  const a=x.args.map(n=>get(env,n));let z;
  const u=(v)=>{if(typeof v!=="bigint"||v<0n||v>MASK)fail("u64 operand");return v;};
  const bo=(v)=>{if(typeof v!=="boolean")fail("bool operand");return v;};
  const ar=(n)=>{if(a.length!==n)fail("arity "+x.op);};
  switch(x.op){
   case "const":ar(0);z=x.value;break;
   case "call":z=call(x.callee,a,depth+1);break;
   case "select":ar(3);z=bo(a[0])?a[1]:a[2];break;
   case "bit.and":ar(2);z=u(a[0])&u(a[1]);break;
   case "bit.or":ar(2);z=u(a[0])|u(a[1]);break;
   case "bit.xor":ar(2);z=u(a[0])^u(a[1]);break;
   case "int.add.wrap":ar(2);z=(u(a[0])+u(a[1]))&MASK;break;
   case "int.sub.wrap":ar(2);z=(u(a[0])-u(a[1]))&MASK;break;
   case "int.shl.checked":ar(2);u(a[0]);u(a[1]);if(a[1]>=64n)fail("shift trap");z=(a[0]<<a[1])&MASK;break;
   case "int.shr.checked":ar(2);u(a[0]);u(a[1]);if(a[1]>=64n)fail("shift trap");z=a[0]>>a[1];break;
   case "compare.eq":ar(2);u(a[0]);u(a[1]);z=a[0]===a[1];break;
   case "compare.ne":ar(2);u(a[0]);u(a[1]);z=a[0]!==a[1];break;
   case "compare.lt":ar(2);z=u(a[0])<u(a[1]);break;
   case "compare.le":ar(2);z=u(a[0])<=u(a[1]);break;
   case "compare.gt":ar(2);z=u(a[0])>u(a[1]);break;
   case "compare.ge":ar(2);z=u(a[0])>=u(a[1]);break;
   case "bool.and":ar(2);z=bo(a[0])&bo(a[1]);z=!!z;break;
   case "bool.or":ar(2);z=bo(a[0])|bo(a[1]);z=!!z;break;
   default:fail("non-arithmetic or unsupported op "+x.op);
  }
  if(x.type==="u64")u(z);else bo(z);
  env[x.name]=z;
 }
 function block(f,bname,args,depth=0){
  const b=f.blocks[bname];if(!b||args.length!==b.params.length)fail("block arity");
  statistics.blocks++;const env=Object.create(null);
  for(let i=0;i<args.length;i++)env[b.params[i][0]]=args[i];
  for(const x of b.instructions)instruction(x,env,depth);
  const t=b.terminal;
  if(t.kind==="ret")return {kind:"ret",value:get(env,t.value)};
  if(t.kind==="jump")return {kind:"jump",target:t.target,args:t.args.map(x=>get(env,x))};
  const c=get(env,t.cond);if(typeof c!=="boolean")fail("branch type");
  return {kind:"jump",target:c?t.yes:t.no,args:(c?t.yesArgs:t.noArgs).map(x=>get(env,x))};
 }
 function call(n,args,depth=0){
  if(depth>64)fail("review recursion bound");
  const f=funcs[n];if(!f)fail("unavailable arithmetic callee "+n);
  statistics.calls[n]=(statistics.calls[n]||0)+1;
  let label=f.entry,values=args;
  for(let budget=0;budget<10000;budget++){
   const r=block(f,label,values,depth);if(r.kind==="ret")return r.value;label=r.target;values=r.args;
  }
  fail("review block bound");
 }
 return {funcs,parse,call,block,instruction,statistics};
}
