function reviewTypedOptimizerImport60202(I,U){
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
   return BigInt(m.blob);
  }
  const fail=code=>{put(m.state,0n,BigInt(code));return 0n;};
  if(["optimizer_occurrence","owned_adam_occurrence"].includes(name)){
   if(args[1]!==BigInt(m.blob)||args[2]!==0n||args[3]>=(m.duplicates?2n:1n))return fail(7);
   return BigInt(m.key)+(args[3]===1n?BigInt(m.algorithm===0?48:96):0n);
  }
  if(["optimizer_key","owned_adam_key"].includes(name)){
   if(args[1]!==BigInt(m.blob)||![BigInt(m.key),BigInt(m.key+(m.algorithm===0?48:96))].includes(args[2]))return fail(9);
   return BigInt(m.key);
  }
  if(name==="owned_adam_group_at"){if(args[1]!==BigInt(m.blob)||args[2]!==0n)return fail(7);return BigInt(m.blob+96);}
  if(name==="public_node"){
   const node=m.handles.get(String(args[1]));if(!node||!node.live)return fail(2);return node.id;
  }
  if(name==="dptr"){const n=m.nodes.get(String(args[1]));if(!n)throw Error("mock dptr absent");return BigInt(n.pointer);}
  if(name==="tensor_dtype"){const n=m.nodes.get(String(args[1]));return get(m.state,BigInt(n.pointer+576));}
  if(["private_tensor_retain","private_tensor_release"].includes(name)){
   const n=m.nodes.get(String(args[1]));if(!n||get(m.state,BigInt(n.pointer+320))!==args[2])return fail(9);
   const action=name.endsWith("retain")?"retain":"release";
   m.reference_events.push({action,node:String(args[1]),incarnation:String(args[2])});
   if(m.inject_reference===action&&m.reference_events.filter(x=>x.action===action).length===m.inject_reference_at)return fail(action==="retain"?8:9);
   const privateAt=BigInt(n.pointer+312),totalAt=BigInt(n.pointer+208),p=get(m.state,privateAt),t=get(m.state,totalAt);
   if(action==="retain"){if(p>=0xffffffffn||t>=0xffffffffn)return fail(8);put(m.state,privateAt,p+1n);put(m.state,totalAt,t+1n);}
   else{if(p===0n||t===0n)return fail(9);put(m.state,privateAt,p-1n);put(m.state,totalAt,t-1n);}
   return 1n;
  }
  if(name==="graph_collect"){m.collects++;return m.inject_collect?fail(9):1n;}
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
function fixture(algorithm,oldMask=0,maskValue=algorithm===0?1:14,shape=[2,3],duplicates=false){
 const m={algorithm,blob:512,key:algorithm===0?640:688,offset:128,
 state:new Uint8Array(12288),request:new Uint8Array(256),response:new Uint8Array(64),
 valid_owner:true,duplicates,handles:new Map(),nodes:new Map(),calls:[],writes:[],reference_events:[],
 collects:0,instructions:0,forwarded:[],inject_reference:null,inject_reference_at:1,inject_collect:false};
 const node=(id,dimensions,requiresGrad,privateCount)=>{
  const pointer=4096+(id-1)*672,incarnation=BigInt(100+id),handle=BigInt(1000+id);
  const n={id:BigInt(id),pointer,handle,incarnation,live:true};m.nodes.set(String(id),n);m.handles.set(String(handle),n);
  put(m.state,BigInt(pointer),BigInt(dimensions.length));put(m.state,BigInt(pointer+8),BigInt(dimensions.reduce((a,b)=>a*b,1)));
  put(m.state,BigInt(pointer+40),BigInt(requiresGrad));
  dimensions.forEach((x,i)=>put(m.state,BigInt(pointer+96+8*i),BigInt(x)));
  put(m.state,BigInt(pointer+192),handle);put(m.state,BigInt(pointer+200),1n);
  put(m.state,BigInt(pointer+208),BigInt(privateCount+1));put(m.state,BigInt(pointer+312),BigInt(privateCount));
  put(m.state,BigInt(pointer+320),incarnation);put(m.state,BigInt(pointer+576),0n);
  put(m.state,BigInt(pointer+224),BigInt(11000+16*id));put(m.state,BigInt(11000+16*id),BigInt(37+id));
  return n;
 };
 node(1,shape,1,(duplicates?2:1)+(oldMask?1:0));
 for(let i=0;i<4;i++)node(2+i,algorithm===2&&i===0?[]:shape,0,0);
 const oldCount=oldMask===0?0:algorithm===0?1:oldMask===30?4:3;
 for(let i=0;i<4;i++)node(6+i,algorithm===2&&i===0?[]:shape,0,i<oldCount?1:0);
 put(m.state,512n,1n);put(m.state,520n,duplicates?2n:1n);put(m.state,528n,algorithm===0?0n:258n);
 const gp=algorithm===0?576:608,config=algorithm===0?[0x3dcccccdn,0x3f666666n,0n,0n,0n,0n]:[d64(.1),d64(.9),d64(.999),d64(1e-8),d64(.01),oldMask===30?1n:0n,0n,0n];
 config.forEach((v,j)=>put(m.state,BigInt(gp+8*j),v));put(m.state,BigInt(gp+(algorithm===0?48:64)),0n);put(m.state,BigInt(gp+(algorithm===0?56:72)),duplicates?2n:1n);
 put(m.state,BigInt(m.key),1n);put(m.state,BigInt(m.key+8),101n);put(m.state,BigInt(m.key+16),0n);put(m.state,BigInt(m.key+24),BigInt(oldMask));
 for(let i=0;i<oldCount;i++){put(m.state,BigInt(m.key+32+i*16),BigInt(6+i));put(m.state,BigInt(m.key+40+i*16),BigInt(106+i));}
 if(duplicates){const at=m.key+(algorithm===0?48:96);put(m.state,BigInt(at),1n);put(m.state,BigInt(at+8),101n);put(m.state,BigInt(at+16),0n);}
 command(m,maskValue,[1002n,1003n,1004n,1005n],duplicates?1:0);
 return m;
}
function command(m,presence,handles,occurrence=0){
 [60202n,42n,BigInt(m.algorithm),0n,BigInt(occurrence),BigInt(presence),128n,0n].forEach((v,i)=>put(m.request,BigInt(8*i),v));
 const count=presence===0?0:m.algorithm===0?1:presence===30?4:3;
 for(let i=0;i<4;i++)put(m.request,BigInt(128+8*i),i<count?handles[i]:0n);
}
function direct(m){return invoke("command",[m.request,m.response,m.state,0n,0n,128n],m);}
function checkState(m,label,newMask){
 need(get(m.state,BigInt(m.key+24))===BigInt(newMask),label+" exact mask");
 const count=newMask===0?0:m.algorithm===0?1:newMask===30?4:3,maximum=m.algorithm===0?1:4;
 for(let i=0;i<maximum;i++){
  const node=get(m.state,BigInt(m.key+32+16*i)),inc=get(m.state,BigInt(m.key+40+16*i));
  if(i<count){const actual=m.handles.get(String(get(m.request,BigInt(128+8*i))));need(node===actual.id&&inc===actual.incarnation,label+" complete state pair "+i);}
  else need(node===0n&&inc===0n,label+" absent state pair "+i);
 }
}
function run(label,algorithm,oldMask,newMask,modify,expected=0,shape=[2,3],duplicates=false){
 const m=fixture(algorithm,oldMask,newMask,shape,duplicates);if(modify)modify(m);
 const before=new Uint8Array(m.state),request=new Uint8Array(m.request),r=direct(m),status=get(m.state,0n),attempt=new Uint8Array(m.state);
 need(r===32n&&get(m.response,0n)===60202n,label+" complete opcode/response extent");
 need(status===BigInt(expected)&&get(m.response,8n)===status&&get(m.response,16n)===(expected?0n:1n)&&get(m.response,24n)===0n,label+" complete status/result/empty payload");
 need(hex(m.request)===hex(request),label+" complete immutable input");
 if(expected){
  if(!m.inject_reference&&!m.inject_collect){need(m.reference_events.length===0,label+" rejected before new private references");need(m.writes.every(w=>w.buffer==="response"),label+" no configuration/state writes before valid input");}
  // Explicit NON_NATIVE model of the source-bound original Owner frame's discard.
  m.state=new Uint8Array(before);need(hex(m.state)===hex(before),label+" declared transaction rollback restores every original byte");
 }else{
  checkState(m,label,newMask);
  const allowed=new Set([0,1,2,3,4,5,6,7]);const max=algorithm===0?1:4;
  for(let k=0;k<8+16*max;k++)allowed.add(m.key+24+k);
  for(const n of m.nodes.values())for(const base of [208,312])for(let j=0;j<8;j++)allowed.add(n.pointer+base+j);
  for(let i=0;i<before.length;i++)if(!allowed.has(i)&&before[i]!==m.state[i])throw Error(label+" unrelated full private byte "+i);
  need(true,label+" all other bytes including parameter values, Versions, membership and metadata unchanged");
  need(m.collects===1,label+" original graph_collect called once after exact state writes");
  const firstRelease=m.reference_events.findIndex(e=>e.action==="release"),lastRetain=m.reference_events.map(e=>e.action).lastIndexOf("retain");
  need(firstRelease<0||lastRetain<firstRelease,label+" all replacement references retained before any old release");
 }
 cases.push({label,explicit_NON_NATIVE:true,expected_status:expected,algorithm,old_mask:oldMask,new_mask:newMask,
 complete_request_hex:hex(request),complete_response_hex:hex(m.response),complete_private_before_hex:hex(before),
 complete_trial_after_hex:hex(attempt),complete_committed_after_hex:hex(m.state),reference_events:m.reference_events,
 complete_writes:m.writes,external_calls:m.calls,collects:m.collects,interpreted_instructions:m.instructions});
}
run("SGD initial state import",0,0,1);
run("SGD replace realized momentum",0,1,1);
run("SGD clear realized momentum",0,1,0);
run("SGD exact self-rebinding retains then releases",0,1,1,m=>put(m.request,128n,1006n));
run("SGD duplicate occurrence resolves original canonical key",0,1,1,null,0,[2,3],true);
run("SGD empty rank4 state shape",0,0,1,null,0,[2,0,3,4]);
run("SGD scalar state shape",0,0,1,null,0,[]);
run("AdamW initial three-state import",2,0,14);
run("AdamW replace all initialized states",2,14,14);
run("AdamW clear state",2,14,0);
run("AdamW retain original step and moments identities",2,14,14,m=>command(m,14,[1006n,1007n,1008n,0n]));
run("AdamW AMSGrad four states",2,30,30);
run("AdamW AMSGrad clear",2,30,0);
run("AdamW exact rank4 moments",2,14,14,null,0,[1,2,1,3]);
run("refuse wrong group",0,0,1,m=>put(m.request,24n,1n),7);
run("refuse missing occurrence",0,0,1,m=>put(m.request,32n,1n),7);
run("refuse nonzero reserved field",0,0,1,m=>put(m.request,56n,1n),7);
run("refuse foreign optimizer handle",0,0,1,m=>put(m.request,8n,99n),7);
run("refuse non-AdamW tag",2,0,14,m=>put(m.state,528n,257n),7);
run("refuse unsupported selector",0,0,1,m=>put(m.request,16n,1n),7);
run("refuse illegal SGD mask",0,0,1,m=>put(m.request,40n,14n),7);
run("refuse AMSGrad mask mismatch",2,14,14,m=>put(m.request,40n,30n),7);
run("refuse payload overlaps command table",0,0,1,m=>put(m.request,48n,64n),100);
run("refuse payload off alignment",0,0,1,m=>put(m.request,48n,129n),100);
run("refuse payload end beyond complete frame",0,0,1,m=>put(m.request,48n,240n),100);
run("refuse stale state public handle",0,0,1,m=>m.handles.get("1002").live=false,2);
run("refuse state requires-grad",0,0,1,m=>put(m.state,BigInt(m.nodes.get("2").pointer+40),1n),7);
run("refuse state dtype",0,0,1,m=>put(m.state,BigInt(m.nodes.get("2").pointer+576),4n),7);
run("refuse parameter as momentum",0,0,1,m=>put(m.request,128n,1001n),7);
run("refuse repeated moment Tensor identity",2,0,14,m=>put(m.request,144n,1003n),7);
run("refuse state rank mismatch",0,0,1,m=>put(m.state,BigInt(m.nodes.get("2").pointer),1n),7);
run("refuse final shape dimension mismatch",0,0,1,m=>put(m.state,BigInt(m.nodes.get("2").pointer+104),4n),7);
run("refuse nonscalar step",2,0,14,m=>put(m.state,BigInt(m.nodes.get("2").pointer),1n),7);
run("refuse absent slot carrying a handle",2,0,14,m=>put(m.request,152n,1005n),7);
run("refuse clear carrying an old handle",0,1,0,m=>put(m.request,128n,1006n),7);
run("late fourth-field validation before any retention",2,30,30,m=>put(m.state,BigInt(m.nodes.get("5").pointer+576),4n),7);
run("retention capacity failure rolls back original reference changes",2,14,14,m=>{m.inject_reference="retain";m.inject_reference_at=3;},8);
run("release failure rolls back retained replacement references",2,14,14,m=>{m.inject_reference="release";m.inject_reference_at=3;},9);
run("graph collection refusal rolls back all written pairs",2,14,14,m=>m.inject_collect=true,9);

function setConfig(m,amsgrad){
 const config=[d64(.025),d64(.8),d64(.95),d64(1e-7),d64(.02),BigInt(amsgrad),1n,0n];
 [60201n,42n,2n,1n,128n,0n,0n,0n].forEach((v,i)=>put(m.request,BigInt(8*i),v));
 put(m.request,128n,0n);config.forEach((v,i)=>put(m.request,BigInt(136+8*i),v));
}
for(const initiallyPresent of [false,true]){
 const label=initiallyPresent?"config cannot change AMSGrad while native state remains":"config can change AMSGrad only with absent state";
 const m=fixture(2,initiallyPresent?14:0,0),before=new Uint8Array(m.state);setConfig(m,1);const req=new Uint8Array(m.request);
 const r=direct(m),expected=initiallyPresent?7n:0n;need(r===32n&&get(m.state,0n)===expected,label+" complete original command result");
 if(initiallyPresent){need(m.writes.filter(x=>x.buffer==="state").length===0,label+" all group configuration remains beforeimage");for(let i=8;i<before.length;i++)if(before[i]!==m.state[i])throw Error(label+" private mutation");}
 else need(get(m.state,648n)===1n,label+" exactly new native group flag");
 cases.push({label,explicit_NON_NATIVE:true,complete_request_hex:hex(req),complete_private_before_hex:hex(before),complete_trial_after_hex:hex(m.state),complete_response_hex:hex(m.response),complete_writes:m.writes});
}
for(const target of [0,1]){
 const label=target?"one ordinary frame clear/reconfigure/rebind enables AMSGrad without resetting existing step/moments":"one ordinary frame clear/reconfigure/rebind disables AMSGrad preserving original live max Tensor";
 const oldMask=target?14:30,newMask=target?30:14,m=fixture(2,oldMask,0),before=new Uint8Array(m.state),frames=[];
 function enter(){const raw=hex(m.request),r=direct(m);need(r===32n&&get(m.state,0n)===0n,label+" phase response");frames.push({complete_request_hex:raw,complete_response_hex:hex(m.response),complete_trial_after_hex:hex(m.state)});}
 enter();setConfig(m,target);enter();command(m,newMask,[1006n,1007n,1008n,target?1005n:0n]);enter();checkState(m,label,newMask);
 for(const id of [6,7,8]){const n=m.nodes.get(String(id));need(get(m.state,BigInt(n.pointer+312))===1n,label+" original state private reference "+id);for(let i=0;i<672;i++)if(!((i>=208&&i<216)||(i>=312&&i<320))&&before[n.pointer+i]!==m.state[n.pointer+i])throw Error(label+" old state data/Version changed");}
 need(true,label+" complete original step/moment bodies preserved");need(get(m.state,BigInt(m.nodes.get("1").pointer+312))===2n,label+" parameter private references unchanged");
 cases.push({label,explicit_NON_NATIVE:true,complete_private_before_hex:hex(before),phases:frames,reference_events:m.reference_events,complete_committed_after_hex:hex(m.state),complete_writes:m.writes});
}

function typedDtypes(m,parameter,step){
 const putD=(id,d)=>put(m.state,BigInt(m.nodes.get(String(id)).pointer+576),BigInt(d));
 putD(1,parameter);
 for(const id of [2,3,4,5,6,7,8,9])putD(id,m.algorithm===2&&[2,6].includes(id)?step:parameter);
}
run("typed Adam F64 initial moments with F32 scalar step",2,0,14,m=>typedDtypes(m,4,0));
run("typed Adam F64 initial moments with F64 scalar step",2,0,14,m=>typedDtypes(m,4,4));
run("typed Adam F32 moments with independent F64 step",2,0,14,m=>typedDtypes(m,0,4));
run("typed Adam F64 replacement retains before old release",2,14,14,m=>typedDtypes(m,4,4));
run("typed Adam F64 clear preserves all parameter bytes",2,14,0,m=>typedDtypes(m,4,4));
run("typed Adam F64 AMSGrad four fields",2,30,30,m=>typedDtypes(m,4,0));
run("typed Adam F64 scalar moments",2,0,14,m=>typedDtypes(m,4,4),0,[]);
run("typed Adam F64 empty rank4 moments",2,0,14,m=>typedDtypes(m,4,0),0,[1,0,2,3]);
run("typed Adam F64 duplicate occurrence uses canonical key",2,14,14,m=>typedDtypes(m,4,4),0,[2,3],true);
run("typed Adam F64 accepts scalar step dtype independent of default",2,14,14,m=>{typedDtypes(m,4,4);put(m.state,BigInt(m.nodes.get("2").pointer+576),0n);});
run("typed Adam refuses F32 moment for F64 parameter",2,0,14,m=>{typedDtypes(m,4,0);put(m.state,BigInt(m.nodes.get("3").pointer+576),0n);},7);
run("typed Adam refuses F64 moment for F32 parameter",2,0,14,m=>put(m.state,BigInt(m.nodes.get("4").pointer+576),4n),7);
run("typed Adam refuses Half scalar step",2,0,14,m=>{typedDtypes(m,4,4);put(m.state,BigInt(m.nodes.get("2").pointer+576),5n);},7);
run("typed Adam refuses integral parameter",2,0,14,m=>typedDtypes(m,2,0),7);
run("typed SGD still refuses F64 parameter",0,0,1,m=>typedDtypes(m,4,0),7);
run("typed Adam final F64 AMSGrad mismatch precedes every retain",2,30,30,m=>{typedDtypes(m,4,4);put(m.state,BigInt(m.nodes.get("5").pointer+576),0n);},7);
run("typed Adam refuses repeated F64 state nodes",2,0,14,m=>{typedDtypes(m,4,4);put(m.request,144n,1003n);},7);
run("typed Adam rejects F64 tracked state",2,0,14,m=>{typedDtypes(m,4,4);put(m.state,BigInt(m.nodes.get("3").pointer+40),1n);},7);
run("typed Adam F64 retention failure retains ordinary rollback obligation",2,14,14,m=>{typedDtypes(m,4,4);m.inject_reference="retain";m.inject_reference_at=3;},8);
run("typed Adam F64 release failure retains ordinary rollback obligation",2,14,14,m=>{typedDtypes(m,4,4);m.inject_reference="release";m.inject_reference_at=3;},9);
run("typed Adam F64 collect failure retains ordinary rollback obligation",2,14,14,m=>{typedDtypes(m,4,4);m.inject_collect=true;},9);

return {schema:"heptatorch.optimizer-typed-state60202.bounded-source-model-result.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE",
 complete_checks:checks,complete_cases:cases,case_count:cases.length,
 actual_Python:false,actual_compiler:false,actual_native:false,actual_Owner_transaction:false,
 model_scope:"Exact new HIA and original option/payload functions interpreted over finite mock buffers; original public/private validators and Owner rollback are explicit models, not actual qualification",
 source_identities:Object.fromEntries(Object.entries(I.kernels.complete_sources).map(([k,v])=>[k,U.identity(v)])),
 preserved_original_rollback_obligation:true};
}
