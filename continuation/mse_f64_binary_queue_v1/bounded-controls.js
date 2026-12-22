"use strict";
function createMseBinaryQueueBoundedControls(U) {
 const MASK=18446744073709551615n, SIGN=9223372036854775808n;
 const checks=[], results=[];
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,results};throw e;}}
 function word(x){const b=new ArrayBuffer(8),v=new DataView(b);v.setFloat64(0,x,true);return v.getBigUint64(0,true);}
 function value(x){const b=new ArrayBuffer(8),v=new DataView(b);v.setBigUint64(0,x,true);return v.getFloat64(0,true);}
 function hex(x){return x.toString(16).padStart(16,"0");}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function parse(raw){
  const h=/^fn ([^(]+)\(([^)]*)\) -> \([^)]*\) effects\([^)]*\) entry\(([^)]*)\)\n/.exec(raw);if(!h)throw Error("whole function");
  const blocks={};for(const m of raw.matchAll(/^block ([A-Za-z0-9_]+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end\n?$)/gm))blocks[m[1]]={args:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:m[3].trim().split("\n")};
  return {name:h[1],entry:h[3],blocks};
 }
 function machine(sources, opt={}){
  const fs=Object.fromEntries(Object.entries(sources).map(([n,s])=>[n,parse(s)])), mem=new Map(),tensors=new Map(),addresses=new Map(),events=[];
  let next=200n,error=0n,steps=0,allocations=0,stores=0;
  const gradTable=1000000000n,root=100n,seed=90n;
  const shape=opt.shape||[2], count=shape.reduce((a,b)=>a*b,1), kind=BigInt(opt.kind??2), flags=opt.flags||[1,1], right=opt.shared?1n:2n;
  const leftWords=opt.leftWords||Array.from({length:count},(_,i)=>word(i%2?3:2));
  const rightWords=opt.rightWords||Array.from({length:count},(_,i)=>word(i%2?-4:5));
  const seedWords=opt.seedWords||Array.from({length:count},(_,i)=>word(i%2?-0.5:0.25));
  function ptr(n){return n*1024n;}
  function setTensor(n,shape,words,req=0n,k=0n,raw=2n){
   const p=ptr(n),t={shape:[...shape],words:[...words],version:0,private:n>=200n};tensors.set(n,t);
   mem.set(p,BigInt(shape.length));mem.set(p+8n,BigInt(words.length));mem.set(p+32n,req);mem.set(p+40n,k);mem.set(p+64n,n);mem.set(p+200n,raw);
   for(let i=0;i<shape.length;i++)mem.set(p+96n+BigInt(i*8),BigInt(shape[i]));return n;
  }
  setTensor(1n,shape,leftWords,BigInt(flags[0]),0n,0n);
  if(!opt.shared)setTensor(2n,shape,rightWords,BigInt(flags[1]),0n,0n);
  setTensor(root,shape,Array(count).fill(0n),1n,kind,0n);
  setTensor(seed,shape,seedWords,0n,0n,2n);
  const p=ptr(root);mem.set(p+48n,1n);mem.set(p+56n,right);mem.set(p+72n,BigInt(flags[0]));mem.set(p+80n,BigInt(flags[1]));mem.set(p+280n,501n);mem.set(p+288n,502n);mem.set(p+328n,BigInt(opt.freed||0));
  function summary(n){const t=tensors.get(n);return {node:String(n),shape:t.shape,words:t.words.map(hex),version:t.version,raw:String(mem.get(ptr(n)+200n)||0n)};}
  const inputsBefore=[1n,right,seed].map(summary);
  function allocate(shape,req=0n,dtype=4n){
   allocations++;events.push({type:"allocate",attempt:allocations,shape});
   if(opt.failAllocation===allocations){error=9n;return 0n;}
   if(dtype!==4n||req!==0n)throw Error("unexpected descriptor contract");
   const n=next++;return setTensor(n,shape,Array(shape.reduce((a,b)=>a*b,1)).fill(0n),req,0n,2n);
  }
  function read(at){return at===0n?error:(mem.get(at)||0n);}
  function emit(type,data={}){events.push({type,...data});}
  function host(name,a){
   if(name==="dptr")return ptr(a[1]);
   if(name==="getw"||/^main3884calls_getw_/.test(name))return read(a[1]);
   if(name==="putw"){mem.set(a[1],a[2]);if(a[1]>=gradTable&&a[1]<gradTable+5000n)emit("queue-write",{at:String(a[1]),word:String(a[2])});return 1n;}
   if(name==="so_uget")return 0n;
   if(name==="terror"){if(error===0n)error=a[1];emit("terror",{code:String(a[1])});return 0n;}
   if(name==="tensor_dtype")return BigInt(opt.dtype??4);
   if(name==="is_dense")return 1n;
   if(name==="f64ad_geometry")return opt.invalidGeometry?0n:1n;
   if(name==="retained_row")return 2000000n+a[1]*128n;
   if(name==="f64binaryad_node_valid"){
    emit("binary-validator",{flags,kind:String(kind)});
    const captured=flags.every(x=>x===1)||(kind===2n&&flags[0]+flags[1]===1&&flags.every(x=>x===0||x===1));
    return !opt.invalidNode&&kind>=1n&&kind<=3n&&captured&&shape.length<=4&&count<=256&&(opt.dtype??4)===4?1n:0n;
   }
   if(["linear_f64_bias_node_valid","f64mmad2806_node_valid","f64permview_valid_v1","f64cloneview_parent_v1","f64binaryad_previous_f64ad_node_valid","mse_f64_v1_node_valid"].includes(name))return 1n;
   if(name==="graph_saved_check"){emit("saved-check",{saved:String(a[1])});if((opt.failSaved==="left"&&a[1]===501n)||(opt.failSaved==="right"&&a[1]===502n)){error=6n;return 0n;}return 1n;}
   if(["f64mmad2806_preflight","linear_f64_bias_preflight"].includes(name)){emit("legacy-preflight",{name});return 1n;}
   if(name==="f64binaryad_retain"){emit("retain",{node:String(a[1]),gradient:String(a[2])});if(opt.failRetain){error=9n;return 0n;}return 1n;}
   if(["mse_f64_v1_apply_mse","mse_f64_v1_apply_bias","mse_f64_v1_apply_matrix","mse_f64_v1_apply_unary","f64binaryad_computed_leaf"].includes(name)){emit("legacy-apply",{name});return 1n;}
   if(name==="ranknf64partial_edge"){emit("edge",{node:String(a[3]),parent:String(a[4]),mode:String(a[5])});return 1n;}
   if(name==="typed_descriptor"){
    const rank=Number(a[1]),shape=Array.from({length:rank},(_,i)=>Number(read(a[2]+BigInt(i*8))));
    return allocate(shape,a[3],a[5]);
   }
   if(name==="tget"){const t=tensors.get(a[1]);if(!t||a[2]>=BigInt(t.words.length))throw Error("tget bound");return t.words[Number(a[2])];}
   if(name==="taddr"){const at=10000000n+a[1]*4096n+a[2]*8n;addresses.set(at,[a[1],Number(a[2])]);return at;}
   if(name==="typed_store"){
    stores++;if(a[2]!==8n)throw Error("F64 store width");const loc=addresses.get(a[1]);if(!loc)throw Error("whole typed address");
    if(opt.failStore===stores){error=9n;emit("store-refused",{store:stores});return 0n;}
    tensors.get(loc[0]).words[loc[1]]=a[3];return 1n;
   }
   if(name==="gradient_shape_matches")return same(tensors.get(a[1]).shape,tensors.get(a[2]).shape)?1n:0n;
   if(name==="bshape"){
    const l=tensors.get(a[1]),r=tensors.get(a[2]);if(!same(l.shape,r.shape)){error=7n;return 0n;}
    l.shape.forEach((x,i)=>mem.set(128n+BigInt(i*8),BigInt(x)));return BigInt(l.shape.length);
   }
   if(name==="half_mul_result_dtype")return 4n;
   if(name==="half_mul_promote")return a[1];
   if(name==="integer_pointwise_layout")return 1n;
   if(name==="half_mul_inner_extent")return BigInt(count);
   if(name==="half_mul_is_scalar")return 0n;
   if(name==="half_mul_element"){const [s,y,l,r,original,scalar,index,inner]=a;const i=Number(index);tensors.get(y).words[i]=word(value(tensors.get(l).words[i])*value(tensors.get(r).words[i]));emit("multiply-word",{index:i,left:String(l),right:String(r)});return 1n;}
   if(name==="f64ad_empty_like")return allocate(tensors.get(a[1]).shape);
   if(name==="version_can_bump")return opt.refuseBump?0n:1n;
   if(name==="bump_version"){tensors.get(a[1]).version++;emit("private-version-bump",{node:String(a[1])});return 1n;}
   if(name==="add64")return word(value(a[0])+value(a[1]));
   throw Error("unmodelled actual external "+name);
  }
  function execute(name,args,depth=0){
   if(depth>16)throw Error("bounded recursion");
   if(!fs[name])return host(name,args);
   if(name==="mse_f64_binary_queue_v1_apply")emit("binary-apply");
   if(name==="mse_f64_v1_deposit_pair")emit("pair",{left:String(args[3]),right:String(args[4]),lg:args[5]===0n?null:summary(args[5]),rg:args[6]===0n?null:summary(args[6])});
   const f=fs[name];let bn=f.entry,vs=args;
   while(true){
    if(bn==="mbqi_start")emit("binary-apply");
    const b=f.blocks[bn];if(!b||b.args.length!==vs.length)throw Error("actual block arity "+name+"/"+bn);
    const env=Object.fromEntries(b.args.map((n,i)=>[n,vs[i]]));const use=x=>{if(!(x in env))throw Error("unbound SSA");return env[x];};
    const argv=s=>s?s.split(",").map(use):[];let transfer=false;
    for(const raw of b.lines){if(++steps>200000)throw Error("bounded instruction cap");const line=raw.trim();let m;
     if((m=/^ret\(([^)]*)\)$/.exec(line)))return use(m[1]);
     if((m=/^jump (\w+)\(([^)]*)\)$/.exec(line))){bn=m[1];vs=argv(m[2]);transfer=true;break;}
     if((m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){const yes=use(m[1]);bn=yes?m[2]:m[4];vs=argv(yes?m[3]:m[5]);transfer=true;break;}
     m=/^(\w+):(u64|bool) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("unknown actual instruction "+line);
     const [,n,type,op,arg,attr]=m,a=argv(arg);let v;
     if(op==="const")v=BigInt(/^\{"value":([0-9]+)\}$/.exec(attr)[1]);
     else if(op==="call")v=execute(JSON.parse(attr).function,a,depth+1);
     else if(op==="compare.eq")v=a[0]===a[1];
     else if(op==="compare.ne")v=a[0]!==a[1];
     else if(op==="compare.lt")v=a[0]<a[1];
     else if(op==="compare.le")v=a[0]<=a[1];
     else if(op==="compare.gt")v=a[0]>a[1];
     else if(op==="compare.ge")v=a[0]>=a[1];
     else if(op==="bool.and")v=a[0]&&a[1];
     else if(op==="bool.or")v=a[0]||a[1];
     else if(op==="bool.not")v=!a[0];
     else if(op==="bit.or")v=a[0]|a[1];
     else if(op==="bit.and")v=a[0]&a[1];
     else if(op==="bit.xor")v=a[0]^a[1];
     else if(op==="int.add.wrap")v=(a[0]+a[1])&MASK;
     else if(op==="int.sub.wrap")v=(a[0]-a[1])&MASK;
     else if(op==="int.mul.wrap")v=(a[0]*a[1])&MASK;
     else if(op==="select")v=a[0]?a[1]:a[2];
     else throw Error("unsupported actual instruction "+op);
     if(type==="u64"&&(typeof v!=="bigint"||v<0n||v>MASK))throw Error("u64 result");env[n]=v;
    }
    if(!transfer)throw Error("actual terminator");
   }
  }
  function run(entry="mse_f64_v1_apply",args){
   const a=args||[0n,gradTable,root,root,seed],result=execute(entry,a),slots={};
   for(const n of new Set([1n,right])){const g=read(gradTable+n*8n);slots[String(n)]=g===0n?null:summary(g);}
   return {value:String(result),error:String(error),allocations,stores,steps,events,slots,inputsBefore,inputsAfter:[1n,right,seed].map(summary),all_private:[...tensors.keys()].filter(n=>n>=200n).map(summary)};
  }
  return {run,root,seed,gradTable};
 }
 function run(after,before,contexts){
  const actualContext={};
  for(const n of ["mse_f64_v1_deposit_pair","mse_f64_v1_deposit","mse_f64_v1_private_gradient","mse_f64_v1_partial_sum","mse_f64_v1_accumulate_fill","f64inplacead_gradient_copy","f64binaryad_multiply_tensor","f64binaryad_saved_check"])actualContext[n]=contexts[n];
  const actual={...actualContext,...after};
  function record(name,opt,expect){
   const m=machine(actual,opt),r=m.run();need(r.value===String(expect.value),name+" exact result");need(r.error===String(expect.error||0),name+" first error");
   need(same(r.inputsBefore,r.inputsAfter),name+" all input words/raw/version preserved");
   expect.check?.(r);results.push({name,options:JSON.parse(JSON.stringify(opt,(_,v)=>typeof v==="bigint"?hex(v):v)),result:r});return r;
  }
  for(const shape of [[],[2],[1,2],[1,1,2],[1,1,1,2],[0],[256]])for(const kind of [1,2,3]){
   const n=shape.reduce((a,b)=>a*b,1),r=record("rank"+shape.length+"-n"+n+"-kind"+kind,{kind,shape},{value:1,check:r=>{
    const p=r.events.find(x=>x.type==="pair");need(!!p&&p.lg.node!==p.rg.node,"independent complete pair");
    need(p.lg.node!=="90"&&p.rg.node!=="90","private pair does not alias seed");
    need(r.events.filter(x=>x.type==="allocate").length===2,"two private descriptors before pair");
    const seed=Array.from({length:n},(_,i)=>word(i%2?-0.5:0.25));
    const l=Array.from({length:n},(_,i)=>word(i%2?3:2)),rr=Array.from({length:n},(_,i)=>word(i%2?-4:5));
    const lg=seed.map((g,i)=>kind===3?word(value(g)*value(rr[i])):g);
    const rg=seed.map((g,i)=>kind===3?word(value(g)*value(l[i])):kind===2?(g^SIGN):g);
    need(same(p.lg.words,lg.map(hex))&&same(p.rg.words,rg.map(hex)),"exact local words and multiplication operand direction");
   }});
  }
  for(const flags of [[1,0],[0,1]])for(const shape of [[2],[0]])record("one-sided-sub-"+flags.join("")+"-n"+shape[0],{kind:2,flags,shape},{value:1,check:r=>{
   const p=r.events.find(x=>x.type==="pair");need((p.lg!==null)===(flags[0]===1)&&(p.rg!==null)===(flags[1]===1),"captured req flags select contribution");
   need(r.allocations===1,"one-sided sub creates only required private contribution");
  }});
  for(const kind of [1,2,3])record("shared-parent-kind"+kind,{kind,shared:true},{value:1,check:r=>{
   const p=r.events.find(x=>x.type==="pair");need(p.left===p.right&&p.lg.node!==p.rg.node,"shared parent gets two independent contributions");
   need(r.slots["1"]!==null&&r.slots["1"].version===1,"actual deposit merges and bumps private version");
   need(r.all_private.find(x=>x.node===p.rg.node).raw==="0","second shared contribution ownership cleared");
  }});
  const bits=[0n,SIGN,0x7ff0000000000000n,0xfff0000000000000n,0x7ff8000000000042n,0x7ff0000000000042n];
  record("sub-sign-bit-all-payloads",{kind:2,shape:[bits.length],seedWords:bits},{value:1,check:r=>{
   const p=r.events.find(x=>x.type==="pair");need(same(p.lg.words,bits.map(hex)),"left all64 seed bits preserved");need(same(p.rg.words,bits.map(x=>hex(x^SIGN))),"right exact64 XOR including signedzero infinity NaN payload");
  }});
  for(const kind of [1,2,3])for(const failAllocation of [1,2])record("allocation-refusal-kind"+kind+"-at"+failAllocation,{kind,failAllocation},{value:0,error:9,check:r=>need(!r.events.some(x=>x.type==="pair"||x.type==="queue-write"),"no contribution deposited before all required allocations")});
  for(const failStore of [1,3,5,6])record("copy-or-negate-store-refusal-"+failStore,{kind:2,failStore},{value:0,error:9,check:r=>need(!r.events.some(x=>x.type==="pair"||x.type==="queue-write"),"store failure before pair leaves queue untouched")});
  for(const failSaved of ["left","right"])record("mul-saved-refusal-"+failSaved,{kind:3,failSaved},{value:0,error:6,check:r=>{
   const ss=r.events.filter(x=>x.type==="saved-check");need(ss.length===(failSaved==="left"?1:2),"original left then right Saved failure order");need(!r.events.some(x=>x.type==="retain"||x.type==="binary-apply"||x.type==="allocate"),"Saved preflight precedes retained gradient and contribution");
  }});
  record("retain-refusal",{kind:2,failRetain:true},{value:0,error:9,check:r=>need(!r.events.some(x=>x.type==="binary-apply"||x.type==="allocate"),"retain refusal precedes all contributions")});
  for(const opt of [{kind:1,flags:[1,0]},{kind:3,flags:[0,1]},{kind:2,flags:[0,0]},{kind:2,flags:[1,2]},{kind:2,shape:[257]},{kind:2,shape:[1,1,1,1,1]},{kind:2,dtype:0},{kind:2,invalidNode:true}])
   record("strict-existing-validator-"+JSON.stringify(opt),opt,{value:0,error:7,check:r=>need(r.allocations===0&&!r.events.some(x=>x.type==="retain"),"existing validator blocks unsupported domain before effects")});
  for(const kind of [0,12,13,14,15,17,25,44,63291,63292,4,7,63290]){
   const old=machine({...actualContext,...before},{kind}).run(),next=machine(actual,{kind}).run();
   need(same({...old,steps:0},{...next,steps:0}),"old kind"+kind+" complete observable route unchanged");results.push({name:"old-kind-preservation-"+kind,before:old,after:next});
  }
  for(const kind of [1,2,3])for(const flags of [[1,1],...(kind===2?[[1,0],[0,1]]:[])]){
   const m=machine(actual,{kind,flags,shared:true}),r=m.run("mse_f64_v1_edges",[0n,7n,8n,100n,0n]);
   const es=r.events.filter(x=>x.type==="edge");need(es.length===flags[0]+flags[1],"exact captured edge multiplicity");
   need(es.every(x=>x.parent==="1"),"shared edges retain same actual parent");results.push({name:"shared-edge-kind"+kind+"-"+flags.join(""),result:r});
  }
  return {schema:"heptatorch.mse-binary-queue.explicit-non-native-controls.v1",status:"PASS_BOUNDED_ACTUAL_TEXT_MODELS_ONLY",checks:checks.length,cases:results.length,complete_checks:checks,complete_results:results,actual_CPython:false,actual_native:false,actual_Torch:false,scope:"Interpreter executes the four complete HIA afterimages with the contribution blocks inlined and selected unchanged copy/multiply/deposit/Saved bodies. Geometry, allocator, primitive arithmetic, Version and Owner services are explicit bounded abstractions; no native resource or independent numerical qualification."};
 }
 return {run};
}
