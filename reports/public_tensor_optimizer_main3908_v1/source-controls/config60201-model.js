function reviewOptimizerConfig60201(I,U){
"use strict";
const checks=[],cases=[],F=new Map(),P=new Map(I.providers.providers.map(r=>[r.name,r]));
const need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,pass:true});};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),list=s=>s?s.split(","):[],typed=s=>list(s).map(x=>{const [name,type]=x.split(":");if(!type)throw Error("typed parameter");return{name,type};});
const ops=new Set("const call int.add.wrap int.sub.wrap int.mul.wrap bit.and bool.and bool.or compare.eq compare.ne compare.lt compare.le compare.gt compare.ge select buffer.len int.cast".split(" "));
function parse(raw){
 const lines=raw.trimEnd().split("\n"),h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/.exec(lines.shift());need(h,"whole implementation header");
 const f={name:h[1],parameters:typed(h[2]),results:list(h[3]),effects:list(h[4]),entry:h[5],blocks:new Map(),raw};let b=null;
 for(const line of lines){
  let m=/^block (\w+)\(([^)]*)\)$/.exec(line);
  if(m){need(!f.blocks.has(m[1]),f.name+" unique block");b={name:m[1],parameters:typed(m[2]),instructions:[],terminal:null};f.blocks.set(b.name,b);continue;}
  if(line==="end"){need(b?.terminal,f.name+" final terminator");continue;}
  need(b&&!b.terminal,f.name+" instruction before terminal");
  m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
  if(m){need(ops.has(m[3]),f.name+" supported opcode "+m[3]);const attrs=m[5]??"";b.instructions.push({name:m[1],type:m[2],op:m[3],args:list(m[4]),attrs,callee:/^\{"function":"(\w+)"\}$/.exec(attrs)?.[1]??null,word:/^\{"value":(-?\d+)\}$/.exec(attrs)?.[1]??null});continue;}
  m=/^  jump (\w+)\(([^)]*)\)$/.exec(line);if(m){b.terminal={kind:"jump",target:m[1],args:list(m[2])};continue;}
  m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){b.terminal={kind:"branch",condition:m[1],yes:{target:m[2],args:list(m[3])},no:{target:m[4],args:list(m[5])}};continue;}
  m=/^  ret\(([^)]*)\)$/.exec(line);if(m){b.terminal={kind:"return",args:list(m[1])};continue;}
  throw Error("unparsed whole HIA line "+line);
 }
 need(f.blocks.has(f.entry)&&same(f.blocks.get(f.entry).parameters,f.parameters),f.name+" entry binding");return f;
}
for(const [role,raw]of Object.entries(I.kernels.complete_sources)){const f=parse(raw);need(!F.has(f.name),"unique new "+role);F.set(f.name,f);}
for(const r of I.providers.providers){need(same(U.identity(r.complete_body),r.body_identity),"whole original "+r.name);if(["optimizer_word","adam_scalar64_word","adam_scalar64_option_valid","optimizer_payload"].includes(r.name))F.set(r.name,parse(r.complete_body));}
function sig(n){if(P.has(n))return P.get(n).ABI;const f=F.get(n);return f&&{parameters:f.parameters.map(x=>x.type),results:f.results,effects:f.effects};}

for(const f of F.values())for(const b of f.blocks.values()){
 const vars=new Map();for(const p of b.parameters){need(!vars.has(p.name),"unique block parameter");vars.set(p.name,p.type);}
 const type=n=>{need(vars.has(n),f.name+"/"+b.name+" defined "+n);return vars.get(n);};
 for(const ins of b.instructions){
  need(!vars.has(ins.name),f.name+" SSA "+ins.name);const ts=ins.args.map(type);let result;
  if(ins.op==="const"){need(ts.length===0&&ins.word!==null&&BigInt(ins.word)>=0n&&BigInt(ins.word)<=0xffffffffffffffffn,"exact u64 constant lexeme");result="u64";}
  else if(ins.op==="call"){const s=sig(ins.callee);need(s&&same(ts,s.parameters)&&s.results.length===1,"complete call ABI "+f.name+"→"+ins.callee);need(s.effects.every(e=>f.effects.includes(e)),"callee effects retained");result=s.results[0];}
  else if((ins.op.startsWith("int.")&&ins.op!=="int.cast")||ins.op==="bit.and"){need(same(ts,["u64","u64"]),"integer types");result="u64";}
  else if(ins.op.startsWith("compare.")){need(ts.length===2&&ts[0]===ts[1]&&["u64","usize"].includes(ts[0]),"comparison types");result="bool";}
  else if(ins.op.startsWith("bool.")){need(same(ts,["bool","bool"]),"bool types");result="bool";}
  else if(ins.op==="select"){need(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2],"select types");result=ts[1];}
  else if(ins.op==="buffer.len"){need(ts.length===1&&["readbuf","mutbuf"].includes(ts[0]),"buffer type");result="usize";}
  else if(ins.op==="int.cast"){need(same(ts,["usize"])&&ins.attrs==='{"mode":"wrap"}',"extent conversion");result="u64";}
  need(ins.type===result,f.name+" result type "+ins.name);vars.set(ins.name,ins.type);
 }
 const edge=e=>{const to=f.blocks.get(e.target);need(to&&same(e.args.map(type),to.parameters.map(p=>p.type)),f.name+" complete block edge "+b.name+"→"+e.target);};
 need(b.terminal,f.name+" terminated block");
 if(b.terminal.kind==="return")need(same(b.terminal.args.map(type),f.results),f.name+" return types");
 else if(b.terminal.kind==="jump")edge(b.terminal);
 else{need(type(b.terminal.condition)==="bool","branch predicate");edge(b.terminal.yes);edge(b.terminal.no);}
}
const mask=0xffffffffffffffffn,hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),d64=x=>{const b=new ArrayBuffer(8),d=new DataView(b);d.setFloat64(0,x,true);return d.getBigUint64(0,true);};
function get(buf,off){const n=Number(off);if(!Number.isSafeInteger(n)||n<0||n%8||n+8>buf.length)throw Error("bounded model word read");return new DataView(buf.buffer,buf.byteOffset,buf.byteLength).getBigUint64(n,true);}
function put(buf,off,v){const n=Number(off);if(!Number.isSafeInteger(n)||n<0||n%8||n+8>buf.length)throw Error("bounded model word write");new DataView(buf.buffer,buf.byteOffset,buf.byteLength).setBigUint64(n,v,true);return 0n;}

function invoke(name,args,m,depth=0){
 if(depth>20)throw Error("finite model call depth");
 const f=F.get(name);
 if(!f){
  m.calls.push(name);
  if(["getr","getw","state_copy60200_getr"].includes(name))return get(...args);
  if(name==="putw"){m.writes.push({buffer:args[0]===m.state?"state":args[0]===m.response?"response":"foreign",offset:String(args[1]),value:String(args[2])});return put(...args);}
  if(name==="terror"){put(args[0],0n,args[1]);return 0n;}
  if(["optimizer_blob","adam_scalar64_blob"].includes(name)){
   const algorithm=name==="optimizer_blob"?0:2;
   if(args[0]!==m.state||args[1]!==42n||m.algorithm!==algorithm||!m.valid_owner){put(args[0],0n,7n);return 0n;}
   return BigInt(m.blob); // Declared finite mock of fully source-bound original validator.
  }
  if(["state_copy60200_command","state_copy60200_previous_command"].includes(name)){m.forwarded.push({name,same_buffers:args[0]===m.request&&args[1]===m.response&&args[2]===m.state,coordinates:args.slice(3).map(String)});return 777n;}
  throw Error("undeclared model external "+name);
 }
 let block=f.blocks.get(f.entry),values=args;
 for(;;){
  if(++m.instructions>2000000)throw Error("finite model instruction cap");
  if(values.length!==block.parameters.length)throw Error("model block arity");
  const env=new Map(block.parameters.map((p,i)=>[p.name,values[i]]));
  for(const ins of block.instructions){
   m.instructions++;const a=ins.args.map(n=>{if(!env.has(n))throw Error("model missing SSA value");return env.get(n);});let v;
   switch(ins.op){
    case "const":v=BigInt(ins.word);break;
    case "call":v=invoke(ins.callee,a,m,depth+1);break;
    case "int.add.wrap":v=(a[0]+a[1])&mask;break;
    case "int.sub.wrap":v=(a[0]-a[1])&mask;break;
    case "int.mul.wrap":v=(a[0]*a[1])&mask;break;
    case "bit.and":v=a[0]&a[1];break;
    case "bool.and":v=a[0]&&a[1];break;
    case "bool.or":v=a[0]||a[1];break;
    case "compare.eq":v=a[0]===a[1];break;
    case "compare.ne":v=a[0]!==a[1];break;
    case "compare.lt":v=a[0]<a[1];break;
    case "compare.le":v=a[0]<=a[1];break;
    case "compare.gt":v=a[0]>a[1];break;
    case "compare.ge":v=a[0]>=a[1];break;
    case "select":v=a[0]?a[1]:a[2];break;
    case "buffer.len":v=BigInt(a[0].length);break;
    case "int.cast":v=a[0]&mask;break;
    default:throw Error("unhandled model instruction");
   }env.set(ins.name,v);
  }
  const t=block.terminal;if(t.kind==="return")return env.get(t.args[0]);
  const e=t.kind==="jump"?t:env.get(t.condition)?t.yes:t.no;values=e.args.map(n=>env.get(n));block=f.blocks.get(e.target);
 }
}
const oldSGD=[0x3dcccccdn,0x3f666666n,0n,0n,0n,0n],newSGD=[0x3c23d70an,0x3f000000n,0x3dcccccdn,0x3a83126fn,1n,1n];
const oldAdam=[d64(.1),d64(.9),d64(.999),d64(1e-8),d64(.01),0n,0n,0n],newAdam=[d64(.005),d64(.8),d64(.99),d64(1e-7),d64(.02),0n,1n,0n];

function fixture(algorithm,count=2){
 const width=algorithm===0?6:8,header=algorithm===0?64:96,stride=algorithm===0?64:80,blob=512,offset=128;
 const m={algorithm,count,width,header,stride,blob,offset,state:new Uint8Array(blob+header+count*stride+128),request:new Uint8Array(offset+count*(width+1)*8),response:new Uint8Array(64),valid_owner:true,calls:[],writes:[],forwarded:[],instructions:0};
 m.state.fill(0xa5);put(m.state,0n,0n);put(m.state,BigInt(blob),BigInt(count));put(m.state,BigInt(blob+16),algorithm===0?0n:258n);
 const old=algorithm===0?oldSGD:oldAdam,updated=algorithm===0?newSGD:newAdam;
 for(let n=0;n<count;n++){for(let j=0;j<width;j++)put(m.state,BigInt(blob+header+n*stride+j*8),old[j]);const at=offset+n*(width+1)*8;put(m.request,BigInt(at),BigInt(n));for(let j=0;j<width;j++)put(m.request,BigInt(at+8+j*8),updated[j]);}
 [60201n,42n,BigInt(algorithm),BigInt(count),BigInt(offset),0n,0n,0n].forEach((w,i)=>put(m.request,BigInt(i*8),w));return m;
}
function run(label,algorithm,modify,expected,count=2){
 const m=fixture(algorithm,count);if(modify)modify(m);
 const before=new Uint8Array(m.state),request=new Uint8Array(m.request),result=invoke("command",[m.request,m.response,m.state,0n,0n,128n],m),status=get(m.state,0n);
 need(result===32n&&get(m.response,0n)===60201n,label+" complete response");
 need(status===BigInt(expected)&&get(m.response,8n)===status&&get(m.response,16n)===(expected?0n:1n)&&get(m.response,24n)===0n,label+" full status and result");
 need(hex(m.request)===hex(request),label+" request immutable");
 const writes=m.writes.filter(w=>w.buffer==="state");
 if(expected){
  need(writes.length===0,label+" no configuration write before full validation");
  for(let i=8;i<before.length;i++)if(m.state[i]!==before[i])throw Error(label+" rejected private state changed");
  need(true,label+" full private body untouched");
 }else{
  need(writes.length===count*m.width,label+" exactly all config words");
  const allowed=new Set();
  for(let n=0;n<count;n++)for(let j=0;j<m.width;j++){const at=m.blob+m.header+n*m.stride+j*8;for(let k=0;k<8;k++)allowed.add(at+k);need(get(m.state,BigInt(at))===get(m.request,BigInt(m.offset+(n*(m.width+1)+j+1)*8)),label+" exact config "+n+"/"+j);}
  for(let i=0;i<before.length;i++)if(!allowed.has(i)&&m.state[i]!==before[i])throw Error(label+" nonconfig body changed");
  need(true,label+" header membership opaque moments step Version unchanged");
 }
 cases.push({label,scope:"NON_NATIVE_EXACT_HIA_INTERPRETER_WITH_EXPLICIT_KIND8_MOCK",algorithm,count,expected_status:expected,instructions:m.instructions,full_request_hex:hex(request),full_state_before_hex:hex(before),full_state_after_hex:hex(m.state),full_response_hex:hex(m.response),complete_mutation_rows:writes,complete_external_call_sequence:m.calls,actual_native:false});
}
const field=(m,g,j,v)=>put(m.request,BigInt(m.offset+(g*(m.width+1)+j+1)*8),v);

run("SGD two groups scheduler and momentum",0,null,0);
run("AdamW two groups scheduler without reset",2,null,0);
run("SGD last group invalid width",0,m=>field(m,1,0,0x100000000n),7);
run("SGD last group invalid bool",0,m=>field(m,1,5,2n),7);
run("AdamW last group NaN",2,m=>field(m,1,0,0x7ff8000000000001n),7);
run("AdamW negative lr",2,m=>field(m,1,0,d64(-.1)),7);
run("AdamW beta one",2,m=>field(m,1,1,d64(1)),7);
run("AdamW beta infinity",2,m=>field(m,1,2,d64(Infinity)),7);
run("AdamW reserved word",2,m=>field(m,1,7,1n),7);
run("AMSGrad structure transition remains separate",2,m=>field(m,1,5,1n),7);
run("AdamW negative zero preserved",2,m=>field(m,1,0,0x8000000000000000n),0);
run("AdamW positive infinity native option predicate",2,m=>field(m,1,0,0x7ff0000000000000n),0);
run("duplicate group ordinal",0,m=>put(m.request,BigInt(m.offset+(m.width+1)*8),0n),7);
run("complete native group count mismatch",2,m=>put(m.state,BigInt(m.blob),1n),7);
run("zero groups",0,m=>put(m.request,24n,0n),7);
run("more than1024 groups",0,m=>put(m.request,24n,1025n),7);
run("wrong algorithm selector",2,m=>put(m.request,16n,1n),7);
run("Adam instead of AdamW tag",2,m=>put(m.state,BigInt(m.blob+16),257n),7);
run("kind8 validator mock refusal",0,m=>put(m.request,8n,43n),7);
run("payload command overlap",0,m=>put(m.request,32n,120n),100);
run("payload unaligned",2,m=>put(m.request,32n,129n),100);
run("payload outside request",0,m=>put(m.request,32n,BigInt(m.request.length+8)),100);
run("payload last row truncated",2,m=>{m.request=m.request.slice(0,-8);},100);
run("reserved command field",0,m=>put(m.request,48n,1n),7);
run("one full group",2,null,0,1);
run("maximum1024 full groups",0,null,0,1024);
for(const opcode of [60200n,72n,999n]){
 const m=fixture(0);put(m.request,0n,opcode);const before=hex(m.state),result=invoke("command",[m.request,m.response,m.state,0n,0n,128n],m);
 need(result===777n&&m.forwarded.length===1&&m.forwarded[0].same_buffers&&same(m.forwarded[0].coordinates,["0","0","128"]),"exact previous forwarding "+opcode);
 need(hex(m.state)===before,"no config write on predecessor path "+opcode);
 cases.push({label:"original opcode forwarding "+opcode,scope:"NON_NATIVE_MOCK_OF_UNCHANGED_PREDECESSOR",complete_forwarding:m.forwarded,actual_native:false});
}
return{schema:"heptatorch.optimizer-config60201.bounded-source-model.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_MODELS",complete_checks:checks,complete_cases:cases,scope:{new_HIA_implementations:5,original_exact_word_payload_helpers_in_model:4,actual_owner_validator:false,actual_compiler:false,actual_native:false,actual_Torch:false,optimizer_numerical_qualification:false},pending:["compiler image admission","actual Owner and Torch","native state import and AMSGrad layout transition"]};
}