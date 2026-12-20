function createMain3908ExpScalarCallerSourceReplay(completeBodies){
"use strict";
const required=["add64","addf","divf","expf","ltf","mul64","multiply_high","narrow64","native_elu_fma64","native_elu_pack128","native_elu_shift128_high","native_elu_shift128_low","negf","pack64","packf","shrjam","sigmoidf","sub64","trans64_2448_exp","trans64_2448_exp_scale","trans64_2448_exp_tail","widen32"];
const names=Object.keys(completeBodies).sort();
if(JSON.stringify(names)!==JSON.stringify(required))throw Error("exact twenty-two current scalar caller arithmetic bodies");
const allowed=new Set(["const","bit.and","bit.or","bit.xor","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shr.checked","int.shl.checked","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","bool.or","bool.and","select","call"]);
const functions={};const mask=(1n<<64n)-1n;
function args(raw){return raw===""?[]:raw.split(",");}
function params(raw){return args(raw).map(x=>{const m=/^([A-Za-z_][A-Za-z0-9_]*):(u64|bool)$/.exec(x);if(!m)throw Error("fixed arithmetic parameter");return{name:m[1],type:m[2]};});}
for(const name of required){
 const raw=completeBodies[name];if(typeof raw!=="string"||!raw.endsWith("\nend\n"))throw Error("complete arithmetic definition "+name);
 const lines=raw.slice(0,-1).split("\n"),head=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(u64\) effects\(read,write,trap\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)$/.exec(lines[0]);
 if(!head||head[1]!==name||lines[lines.length-1]!=="end")throw Error("fixed arithmetic header "+name);
 const blocks={};let current=null;
 for(const line of lines.slice(1,-1)){
  const b=/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line);
  if(b){if(blocks[b[1]])throw Error("duplicate block");current={params:params(b[2]),instructions:[]};blocks[b[1]]=current;continue;}
  if(!current)throw Error("instruction without block");let m;
  if((m=/^  ([A-Za-z_][A-Za-z0-9_]*):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line))){
   if(!allowed.has(m[3]))throw Error("non-arithmetic opcode "+m[3]);
   let attr=m[5]?JSON.parse(m[5].replace(/("value":)([0-9]+)/g,'$1"$2"')):null;
   if(m[3]==="const"&&(!attr||Object.keys(attr).join(",")!=="value"||typeof attr.value!=="string"||!/^(0|[1-9][0-9]*)$/.test(attr.value)||BigInt(attr.value)>mask||m[5]!==('{"value":'+attr.value+'}')))throw Error("lossless original u64 constant");
   if(m[3]==="call"&&(!attr||Object.keys(attr).join(",")!=="function"||!required.includes(attr.function)))throw Error("unexpanded arithmetic callee");
   if(!["const","call"].includes(m[3])&&attr!==null)throw Error("unexpected arithmetic attribute");
   current.instructions.push({kind:"assign",target:m[1],type:m[2],op:m[3],args:args(m[4]),attr});continue;
  }
  if((m=/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line))){current.instructions.push({kind:"jump",target:m[1],args:args(m[2])});continue;}
  if((m=/^  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)$/.exec(line))){current.instructions.push({kind:"branch",condition:m[1],yes:m[2],yesArgs:args(m[3]),no:m[4],noArgs:args(m[5])});continue;}
  if((m=/^  ret\(([A-Za-z_][A-Za-z0-9_]*)\)$/.exec(line))){current.instructions.push({kind:"ret",value:m[1]});continue;}
  throw Error("unparsed complete arithmetic source line "+name+": "+line);
 }
 functions[name]={params:params(head[2]),entry:head[3],blocks};
}
function evaluate(name,argv){
 let steps=0;const calls={},block_entries={};
 function invoke(n,values,depth){
  if(depth>16)throw Error("bounded arithmetic call depth");const f=functions[n];if(!f||f.params.length!==values.length)throw Error("fixed arithmetic call arity");
  calls[n]=(calls[n]||0)+1;let block=f.entry,passed=values;
  for(;;){
   block_entries[n+"/"+block]=(block_entries[n+"/"+block]||0)+1;
   const b=f.blocks[block];if(!b||b.params.length!==passed.length)throw Error("fixed arithmetic block arity");
   const env=new Map();b.params.forEach((p,i)=>env.set(p.name,passed[i]));
   const read=k=>{if(!env.has(k))throw Error("missing complete SSA value "+n+"/"+k);return env.get(k);};
   let transferred=false;
   for(const a of b.instructions){
    if(++steps>20000)throw Error("bounded complete arithmetic instruction count");
    if(a.kind==="ret"){const result=read(a.value);if(typeof result!=="bigint")throw Error("u64 return");return result;}
    if(a.kind==="jump"){block=a.target;passed=a.args.map(read);transferred=true;break;}
    if(a.kind==="branch"){const c=read(a.condition);if(typeof c!=="boolean")throw Error("bool branch");block=c?a.yes:a.no;passed=(c?a.yesArgs:a.noArgs).map(read);transferred=true;break;}
    const v=a.args.map(read);let x;
    switch(a.op){
    case"const":x=BigInt(a.attr.value);break;
    case"bit.and":x=v[0]&v[1];break;case"bit.or":x=v[0]|v[1];break;case"bit.xor":x=v[0]^v[1];break;
    case"int.add.wrap":x=(v[0]+v[1])&mask;break;case"int.sub.wrap":x=(v[0]-v[1])&mask;break;case"int.mul.wrap":x=(v[0]*v[1])&mask;break;
    case"int.div.checked":if(v[1]===0n)throw Error("checked source division by zero");x=v[0]/v[1];break;
    case"int.rem.checked":if(v[1]===0n)throw Error("checked source remainder by zero");x=v[0]%v[1];break;
    case"int.shr.checked":if(v[1]>=64n)throw Error("checked source shift");x=v[0]>>v[1];break;
    case"int.shl.checked":if(v[1]>=64n)throw Error("checked source shift");x=(v[0]<<v[1])&mask;break;
    case"compare.eq":x=v[0]===v[1];break;case"compare.ne":x=v[0]!==v[1];break;case"compare.lt":x=v[0]<v[1];break;case"compare.le":x=v[0]<=v[1];break;case"compare.gt":x=v[0]>v[1];break;case"compare.ge":x=v[0]>=v[1];break;
    case"bool.or":x=v[0]||v[1];break;case"bool.and":x=v[0]&&v[1];break;case"select":x=v[0]?v[1]:v[2];break;
    case"call":x=invoke(a.attr.function,v,depth+1);break;
    default:throw Error("bounded arithmetic opcode");
    }
    if(a.type==="u64"&&(typeof x!=="bigint"||x<0n||x>mask))throw Error("u64 arithmetic result");
    if(a.type==="bool"&&typeof x!=="boolean")throw Error("bool arithmetic result");
    if(env.has(a.target))throw Error("duplicate arithmetic SSA target");env.set(a.target,x);
   }
   if(!transferred)throw Error("missing arithmetic block terminator");
  }
 }
 if(!required.includes(name)||!Array.isArray(argv)||argv.some(x=>typeof x!=="bigint"||x<0n||x>mask))throw Error("bounded arithmetic input");
 const result=invoke(name,argv,0);return{word:result<=0xffffffffn?Number(result):null,word_decimal:result.toString(),word_hex:"0x"+result.toString(16).padStart(16,"0"),complete_steps:steps,complete_calls:calls,complete_block_entries:block_entries};
}
return{evaluate,complete_arithmetic_names:required,scope:"NON_NATIVE bounded evaluation of twenty-two exact current HIA arithmetic bodies for expf and both sigmoidf branches; exact u64 constants/checked division; no HIA compiler, native image, Torch, Owner, or application execution"};
}