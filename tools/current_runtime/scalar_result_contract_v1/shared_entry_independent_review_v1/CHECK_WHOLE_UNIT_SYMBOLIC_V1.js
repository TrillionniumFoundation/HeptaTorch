function hashesASCII(s) {
  if ([...s].some(c => c.charCodeAt(0) > 127)) throw new Error("ASCII identity input required");
  const b = Array.from(s,c=>c.charCodeAt(0));
  function words(a) {
    const n=a.length, out=a.slice(); out.push(128);
    while(out.length%64!==56) out.push(0);
    const bits=BigInt(n)*8n;
    for(let i=7;i>=0;i--) out.push(Number((bits>>BigInt(i*8))&255n));
    const w=[]; for(let i=0;i<out.length;i+=4) w.push(((out[i]<<24)|(out[i+1]<<16)|(out[i+2]<<8)|out[i+3])>>>0);
    return w;
  }
  const hex=a=>a.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
  const rol=(x,n)=>(x<<n)|(x>>>(32-n)), ror=(x,n)=>(x>>>n)|(x<<(32-n));
  function sha1(a) {
    const data=words(a),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16); for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
      let [a,b,c,d,e]=h;
      for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(i<40){f=b^c^d;k=0x6ed9eba1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}
        const t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(b,30);b=a;a=t;
      }
      [a,b,c,d,e].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    } return hex(h);
  }
  function sha256(a) {
    const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
    const data=words(a),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16);
      for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))>>>0;}
      let [a,b,c,d,e,f,g,z]=h;
      for(let i=0;i<64;i++){const t1=(z+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,t2=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))>>>0;z=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}
      [a,b,c,d,e,f,g,z].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    }return hex(h);
  }
  const header=Array.from("blob "+b.length+"\0",c=>c.charCodeAt(0));
  return {bytes:b.length,sha256:sha256(b),sha1:sha1(b),git_blob_sha:sha1(header.concat(b))};
}
function proveSharedUnitSources(beforeSource,afterSource,relationText,pureUnitSource) {
"use strict";
const need=(x,m)=>{if(!x)throw new Error(m);};
const serial=x=>JSON.stringify(x,(_,v)=>typeof v==="bigint"?v.toString():v);
const equal=(a,b)=>serial(a)===serial(b);
const names=["adam_scalar65_ua_entry","adam_scalar66_ua_entry","adam_scalar67_ua_entry"];
const oldHashes=["f829af9a0bb93d8ce77f3fe0469a96b31dd53141482cb35f96ce91b5e3ad028e","4649b2c6ac610d10639d087da78cb0627ab07fe0af1ec801574e9f3718858917","6795528cda672aa720956cea21beb6d7f188f04d57d6c2f03913fa03e3745310"];
const types=raw=>raw?raw.split(",").map(p=>{const m=/^(\w+):(\w+)$/.exec(p);need(m,"typed parameter");return{name:m[1],type:m[2]};}):[];
const args=raw=>raw?raw.split(",").map(p=>{need(/^\w+$/.test(p),"argument token");return p;}):[];
function info(text){
 const m=/^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)\n/.exec(text);need(m,"complete function header");
 return{name:m[1],parameters:types(m[2]),results:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(","):[],entry:m[5],text};
}
function unit(source){
 const h=/^hia-asm.v1 hepta.hia.program.v8 \w+\n/.exec(source);need(h,"full program header");
 let p=h[0].length;const e=/^exports\(([^\n]*)\)\n/.exec(source.slice(p));need(e,"complete core exports");p+=e[0].length;
 const out={header:h[0],exports:e[1].split(","),functions:{},external:{},order:[]};
 need(new Set(out.exports).size===out.exports.length,"unique exports");
 while(p<source.length){
  const m=/^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (entry\((\w+)\)|external\(\))\n/.exec(source.slice(p));need(m,"no skipped unit source");
  const n=m[1];need(!out.functions[n]&&!out.external[n],"unique function");
  if(m[5]==="external()"){
   out.external[n]={name:n,parameters:types(m[2]),results:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(","):[],text:m[0]};p+=m[0].length;
  }else{
   const end=source.indexOf("\nend\n",p+m[0].length);need(end>=0,"complete function end");
   out.functions[n]=info(source.slice(p,end+5));out.order.push(n);p=end+5;
  }
 }
 return out;
}
function parse(f){
 const lines=f.text.slice(0,-1).split("\n");lines.shift();need(lines.pop()==="end","whole function terminator");
 const blocks={};let b=null;
 for(const line of lines){
  if(line==="")continue;
  let m=/^block (\w+)\(([^\n]*)\)$/.exec(line);
  if(m){need(!blocks[m[1]],"unique complete block");b={name:m[1],params:types(m[2]),code:[]};blocks[b.name]=b;continue;}
  need(b,"instruction block");
  m=/^  (\w+)(?::(\w+))? = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
  if(m){
   const q={kind:"op",dest:m[1],type:m[2]||null,op:m[3],args:args(m[4]),meta:{},line};
   if(q.op==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(m[5]||"");need(c,"exact unsigned constant");q.value=BigInt(c[1]);}
   else if(q.op==="call"){const c=/^\{"function":"(\w+)"\}$/.exec(m[5]||"");need(c,"one complete callee metadata");q.meta={function:c[1]};}
   else if(q.op==="int.cast"){const c=/^\{"mode":"(wrap|checked)"\}$/.exec(m[5]||"");need(c,"one complete cast mode");q.meta={mode:c[1]};}
   else need(m[5]===undefined,"empty ordinary operation metadata");
   b.code.push(q);continue;
  }
  m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
  if(m){b.code.push({kind:"branch",condition:m[1],yes:m[2],yesargs:args(m[3]),no:m[4],noargs:args(m[5])});continue;}
  m=/^  jump (\w+)\(([^)]*)\)$/.exec(line);
  if(m){b.code.push({kind:"jump",target:m[1],args:args(m[2])});continue;}
  m=/^  ret\(([^)]*)\)$/.exec(line);need(m,"all original instructions parsed: "+line);b.code.push({kind:"ret",args:args(m[1])});
 }
 need(blocks[f.entry]&&equal(blocks[f.entry].params,f.parameters),"exact entry parameters");
 return{...f,blocks};
}
const signature=f=>({parameters:f.parameters.map(p=>p.type),results:f.results,effects:f.effects});
function typed(f,sigs){
 for(const b of Object.values(f.blocks)){
  const env=new Map(b.params.map(p=>[p.name,p.type]));need(env.size===b.params.length,"unique block parameters");
  const get=n=>{need(env.has(n),"block-local definition "+f.name+" "+b.name+" "+n);return env.get(n);};
  const edge=(n,a)=>{need(f.blocks[n]&&equal(a.map(get),f.blocks[n].params.map(p=>p.type)),"complete parallel edge argument types");};
  for(let k=0;k<b.code.length;k++){
   const q=b.code[k];
   if(q.kind!=="op"){
    need(k===b.code.length-1,"terminator last");
    if(q.kind==="branch"){need(get(q.condition)==="bool","condition type");edge(q.yes,q.yesargs);edge(q.no,q.noargs);}
    else if(q.kind==="jump")edge(q.target,q.args);
    else need(equal(q.args.map(get),f.results),"complete return types");
    continue;
   }
   need(k+1<b.code.length,"complete block terminator");
   const a=q.args.map(get),t=q.type,op=q.op,numeric=["u8","u16","u32","u64","usize"];
   if(op==="const"){const bits={u8:8,u16:16,u32:32,u64:64,usize:64}[t];need(bits&&!a.length&&q.value<(1n<<BigInt(bits)),"typed exact constant");}
   else if(op==="call"){const s=sigs[q.meta.function];need(s&&equal(a,s.parameters)&&equal([t],s.results),"complete exact typed callee");}
   else if(op.startsWith("compare."))need(a.length===2&&a[0]===a[1]&&t==="bool","typed comparison");
   else if(op.startsWith("bool."))need(a.length===(op==="bool.not"?1:2)&&a.every(x=>x==="bool")&&t==="bool","typed Boolean");
   else if(op==="select")need(a.length===3&&a[0]==="bool"&&a[1]===a[2]&&a[1]===t,"typed select");
   else if(op==="int.cast")need(a.length===1&&numeric.includes(a[0])&&numeric.includes(t),"typed cast");
   else if(op.startsWith("int.")||op.startsWith("bit."))need(equal(a,[t,t])&&numeric.includes(t),"typed numeric operation");
   else if(op==="buffer.len")need(a.length===1&&["readbuf","mutbuf"].includes(a[0])&&t==="usize","buffer length type");
   else if(op==="buffer.fill_range")need(equal(a,["mutbuf","usize","usize","u8"])&&t===null,"full fill primitive type");
   else throw new Error("unsupported whole source operation "+op);
   env.set(q.dest,t);
  }
  need(b.code.length&&b.code[b.code.length-1].kind!=="op","complete typed block");
 }
 return f;
}
const C=(t,v)=>["constant",t,BigInt(v)],isC=v=>v[0]==="constant";
const PURE=new Set(["const","select","bool.and","bool.or","bool.not","bit.and","bit.or","bit.xor","int.add.wrap","int.sub.wrap","int.mul.wrap","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"]);
function calc(q,values){
 if(q.op==="const")return C(q.type,q.value);
 if(q.op==="select"&&isC(values[0]))return values[0][2]!==0n?values[1]:values[2];
 if(values.every(isC)){
  const a=values.map(v=>v[2]),mask=(1n<<BigInt(({u8:8,u16:16,u32:32,u64:64,usize:64})[q.type]||64))-1n;let r;
  if(q.op.startsWith("compare.")){const [x,y]=a;const op=q.op.slice(8);need(["eq","ne","lt","le","gt","ge"].includes(op),"known exact comparison");r={eq:x===y,ne:x!==y,lt:x<y,le:x<=y,gt:x>y,ge:x>=y}[op];r=r?1n:0n;}
  else if(q.op==="bool.and")r=a[0]!==0n&&a[1]!==0n?1n:0n;
  else if(q.op==="bool.or")r=a[0]!==0n||a[1]!==0n?1n:0n;
  else if(q.op==="bool.not")r=a[0]===0n?1n:0n;
  else if(q.op==="bit.and")r=a[0]&a[1];
  else if(q.op==="bit.or")r=a[0]|a[1];
  else if(q.op==="bit.xor")r=a[0]^a[1];
  else if(q.op==="int.add.wrap")r=(a[0]+a[1])&mask;
  else if(q.op==="int.sub.wrap")r=(a[0]-a[1])&mask;
  else if(q.op==="int.mul.wrap")r=(a[0]*a[1])&mask;
  else if(q.op==="int.cast"&&q.meta.mode==="wrap")r=a[0]&mask;
  if(r!==undefined)return C(q.type,r);
 }
 return["pure",q.op,q.type,values,JSON.stringify(q.meta)];
}
function totalPure(f,values){
 need(Object.keys(f.blocks).length===1,"one-block total pure callee");
 const b=f.blocks[f.entry],env=new Map(b.params.map((p,i)=>[p.name,values[i]]));
 for(const q of b.code){
  if(q.kind==="ret"){need(q.args.length===1,"single pure result");return env.get(q.args[0]);}
  need(q.kind==="op"&&["const","int.mul.wrap","int.add.wrap"].includes(q.op),"only total modulo-u64 source primitives");
  env.set(q.dest,calc(q,q.args.map(n=>{need(env.has(n),"pure callee defined operand");return env.get(n);})));
 }
 throw new Error("pure callee return");
}
function normal(f,label,input,boundaries,mode=null,pureCallees={}){
 let block=label,values=input,steps=0;const events=[],visited=[],pureTrace=[];
 const boundary=(target,a)=>{
  if(mode!==null){need(a.length&&equal(a[a.length-1],C("u64",mode)),"mode invariant on every original edge");a=a.slice(0,-1);}
  return{target,arguments:a};
 };
 for(;;){
  need(++steps<=2000,"finite selector path");const b=f.blocks[block];need(b&&b.params.length===values.length,"complete symbolic block arity");visited.push(block);
  const env=new Map(b.params.map((p,i)=>[p.name,values[i]]));
  const get=n=>{need(env.has(n),"symbolic defined operand");return env.get(n);};let moved=false;
  for(const q of b.code){
   need(++steps<=2000,"finite selector instruction path");
   if(q.kind==="op"){
    const a=q.args.map(get);let value;
    if(q.op==="call"&&pureCallees[q.meta.function]){
     value=totalPure(pureCallees[q.meta.function],a);pureTrace.push({block,op:"expand-total-pure-callee",callee:q.meta.function,arguments:a,result:value});
    }else if(PURE.has(q.op)||(q.op==="int.cast"&&q.meta.mode==="wrap")){
     value=calc(q,a);pureTrace.push({block,op:q.op,type:q.type,arguments:a,metadata:q.meta,result:value});
    }else{
     value=["effect_result",events.length,q.type];events.push({op:q.op,result_type:q.type,arguments:a,metadata:q.meta});
    }
    env.set(q.dest,value);continue;
   }
   const finish=terminator=>({normal:{events,terminator},trace:{visited_blocks:visited,steps,pure_steps:pureTrace}});
   if(q.kind==="ret")return finish({kind:"return",arguments:q.args.map(get)});
   if(q.kind==="jump"){
    const a=q.args.map(get);
    if(boundaries.has(q.target))return finish({kind:"jump",edge:boundary(q.target,a)});
    block=q.target;values=a;moved=true;break;
   }
   need(q.kind==="branch","known complete terminator");const c=get(q.condition);
   if(isC(c)){
    const yes=c[2]!==0n,target=yes?q.yes:q.no,a=(yes?q.yesargs:q.noargs).map(get);
    if(boundaries.has(target))return finish({kind:"jump",edge:boundary(target,a)});
    block=target;values=a;moved=true;break;
   }
   need(boundaries.has(q.yes)&&boundaries.has(q.no),"nonconstant control preserves original block graph");
   return finish({kind:"branch",condition:c,yes:boundary(q.yes,q.yesargs.map(get)),no:boundary(q.no,q.noargs.map(get))});
  }
  need(moved,"complete symbolic path");
 }
}
const relation=JSON.parse(relationText);
function analyze(oldRaw,newRaw){
 const A=unit(oldRaw),B=unit(newRaw),shared=relation.shared_name;
 need(shared==="adam_scalar65_66_67_shared_ua_entry_v1","fixed helper identity");
 need(A.header===B.header,"whole program header unchanged");
 const ak=Object.keys(A.functions),bk=Object.keys(B.functions);
 need(ak.length===95&&bk.length===96&&bk.filter(n=>!A.functions[n]).length===1&&B.functions[shared],"all original95 complete definitions plus one helper");
 need(ak.every(n=>B.functions[n]),"all original local functions retained");
 const changed=ak.filter(n=>A.functions[n].text!==B.functions[n].text);
 need(equal(changed.slice().sort(),[...names,"so_state_migrate"].sort()),"exact four changed complete local functions");
 need(Object.keys(A.external).length===161&&Object.keys(B.external).length===160,"original256 signatures preserved");
 need(A.external.so_data_base&&!B.external.so_data_base,"one removed pure helper import");
 for(const n of Object.keys(B.external))need(A.external[n]&&A.external[n].text===B.external[n].text,"every retained complete external declaration unchanged");
 need(equal(B.exports.filter(n=>n!==shared),A.exports)&&B.exports.filter(n=>n===shared).length===1,"full old export order plus explicit shared export");
 need(equal(A.exports.slice().sort(),ak.slice().sort())&&equal(B.exports.slice().sort(),bk.slice().sort()),"every core function exported");
 const sigA=Object.fromEntries(Object.entries({...A.external,...A.functions}).map(([n,f])=>[n,signature(f)]));
 const sigB=Object.fromEntries(Object.entries({...B.external,...B.functions}).map(([n,f])=>[n,signature(f)]));
 const publicSig={parameters:["readbuf","mutbuf","mutbuf","mutbuf"],results:["u32"],effects:["read","write","trap"]};
 const originals={},wrappers=[];
 for(let i=0;i<3;i++){
  const n=names[i];need(hashesASCII(A.functions[n].text).sha256===oldHashes[i],"complete original fixed public body");
  need(equal(signature(A.functions[n]),publicSig)&&equal(signature(B.functions[n]),publicSig),"all original public signatures exactly preserved");
  originals[n]=typed(parse(A.functions[n]),sigA);
  const w=typed(parse(B.functions[n]),sigB);need(Object.keys(w.blocks).length===1,"only one wrapper block");
  const b=w.blocks[w.entry];need(b.code.length===3,"wrapper constant/call/return only");
  const [c,call,ret]=b.code;
  need(c.kind==="op"&&c.op==="const"&&c.type==="u64"&&c.value===BigInt(i),"literal fixed mode only");
  need(call.kind==="op"&&call.op==="call"&&call.type==="u32"&&call.meta.function===shared,"one direct shared call");
  need(equal(call.args,[...b.params.map(p=>p.name),c.dest]),"original four buffers in exact order plus immutable mode");
  need(ret.kind==="ret"&&equal(ret.args,[call.dest]),"direct original return");
  wrappers.push({name:n,mode:i,whole_body:B.functions[n].text});
 }
 const hf=B.functions[shared];
 need(equal(signature(hf),{parameters:[...publicSig.parameters,"u64"],results:["u32"],effects:publicSig.effects}),"shared helper ABI adds one by-value mode");
 const helper=typed(parse(hf),sigB),callers=[];
 for(const f of Object.values(B.functions)){
  const re=new RegExp('"function"\\s*:\\s*"'+shared+'"',"g");let m;
  while((m=re.exec(f.text))!==null)callers.push(f.name);
 }
 need(equal(callers.slice().sort(),names.slice().sort()),"all local96 complete bodies call helper only through fixed wrappers");
 const blockRows=[],covered=new Set();let originalEdges=0;
 for(let mode=0;mode<3;mode++){
  const f=originals[names[mode]],labels=Object.keys(f.blocks),boundaries=new Set(labels);
  need(labels.length===52&&helper.entry===f.entry,"all original52 blocks and entry preserved");
  for(const label of labels){
   const b=f.blocks[label],hb=helper.blocks[label];
   need(hb&&equal(hb.params.map(p=>p.type),[...b.params.map(p=>p.type),"u64"]),"every original block adds only immutable mode parameter");
   const inputs=b.params.map((p,i)=>["input",p.type,i]);
   const oldForm=normal(f,label,inputs,boundaries);
   const newForm=normal(helper,label,[...inputs,C("u64",mode)],boundaries,mode);
   need(equal(oldForm.normal,newForm.normal),"full ordered effect/terminator relation "+f.name+"/"+label);
   for(const x of newForm.trace.visited_blocks)covered.add(x);
   const term=oldForm.normal.terminator;originalEdges+=term.kind==="branch"?2:term.kind==="jump"?1:0;
   blockRows.push({function:f.name,mode,block:label,all_parameter_values:true,original:oldForm,candidate:newForm});
  }
 }
 need(blockRows.length===156&&Object.keys(helper.blocks).length===62&&equal([...covered].sort(),Object.keys(helper.blocks).sort()),"all156 original block relations and all62 helper blocks covered");
 const pureUnit=unit(pureUnitSource);
 need(pureUnit.functions.so_data_base&&pureUnit.functions.so_data_base.text===relation.whole_original_pure_data_base,"pure callee whole body bound to complete original unit00");
 const pure=typed(parse(pureUnit.functions.so_data_base),sigA);
 need(equal(signature(pure),signature(A.external.so_data_base))&&equal(signature(pure).parameters,["u64"])&&equal(pure.results,["u64"]),"removed external matches complete actual pure definition");
 need(Object.keys(pure.blocks).length===1,"pure callee single block");
 need(equal(pure.blocks[pure.entry].code.map(q=>q.kind==="op"?q.op:q.kind),["const","int.mul.wrap","const","int.add.wrap","ret"]),"entire pure helper modulo arithmetic only");
 const oldM=typed(parse(A.functions.so_state_migrate),sigA),newM=typed(parse(B.functions.so_state_migrate),sigB);
 need(equal(signature(oldM),signature(newM))&&oldM.entry===newM.entry,"migration public ABI and entry unchanged");
 const ml=Object.keys(oldM.blocks);need(ml.length===6&&equal(ml,Object.keys(newM.blocks)),"all six migration blocks preserved");
 const migrationRows=[];let expansions=0;
 for(const label of ml){
  need(equal(oldM.blocks[label].params.map(p=>p.type),newM.blocks[label].params.map(p=>p.type)),"migration complete block parameter types");
  const input=oldM.blocks[label].params.map((p,i)=>["input",p.type,i]),boundary=new Set(ml);
  const x=normal(oldM,label,input,boundary,null,{so_data_base:pure}),y=normal(newM,label,input,boundary);
  need(equal(x.normal,y.normal),"two complete pure inline expression/effect relations "+label);
  expansions+=x.trace.pure_steps.filter(q=>q.op==="expand-total-pure-callee").length;
  migrationRows.push({block:label,all_parameter_values:true,original:x,candidate:y});
 }
 need(expansions===2,"exactly two entire pure callee expansions");
 return {full_unit_counts:{original_definitions:ak.length,candidate_definitions:bk.length,original_imports:161,candidate_imports:160,unchanged_whole_local_bodies:ak.length-changed.length},changed_whole_functions:changed,wrappers,helper_complete_body:hf.text,helper_blocks:Object.keys(helper.blocks),local_fixed_callers:callers,block_relations:blockRows,original_edges_with_mode_invariant:originalEdges,pure_callee_whole_body:pure.text,pure_callee_origin:"whole fixed original unit00",pure_inline_expansions:expansions,migration_relations:migrationRows,physically_exported_helper:true,new_machine_call_frame_qualified:false,all_global_runtime_bodies_independently_checked:false,native_executed:false,Torch_executed:false,aggregate_resource_admission:false,qualification_changed:false};
}
 const fixed=[
  ["before_unit",beforeSource,"f8e08036255634c033063abb69e8d981f007fb2b"],
  ["after_unit",afterSource,"eb5107797b17e0a1dca88ec4f58fe56226a5d22c"],
  ["complete_relation",relationText,"f336a53d25c4bc2282942bb0a91811d0ae77eabb"],
  ["pure_callee_unit00",pureUnitSource,"698070934139c7fae7a5af83cfe4490220b37f94"]
 ];
 const inputIdentities=fixed.map(([role,raw,git])=>{const h=hashesASCII(raw);need(h.git_blob_sha===git,"complete fixed input identity "+role);return{role,...h};});
 const oldUnit=unit(beforeSource),newUnit=unit(afterSource);
 for(const n of [...names,"so_state_migrate"]){
  need(relation.whole_original_bodies[n]===oldUnit.functions[n].text&&relation.whole_new_bodies[n]===newUnit.functions[n].text,"complete relation actual bodies "+n);
 }
 need(newUnit.functions[relation.shared_name].text===relation.shared_utf8,"entire relation shared body");
 const positive=analyze(beforeSource,afterSource);
 const specifications=[
  {name:"wrong_public_mode",fn:names[0],before:'  sh_fixed_mode:u64 = const() {"value":0}',after:'  sh_fixed_mode:u64 = const() {"value":1}'},
  {name:"mutable_mode_edge",fn:relation.shared_name,before:"b7(v27,v28,v29,v30,v42,sh_mode_b4)",after:"b7(v27,v28,v29,v30,v42,v35)"},
  {name:"new_read_before_bounds",fn:relation.shared_name,before:"  v4:usize = buffer.len(v1)",after:'  independent_probe_zero:u64 = const() {"value":0}\n  independent_probe:u64 = call(v0,independent_probe_zero) {"function":"getr"}\n  v4:usize = buffer.len(v1)'},
  {name:"wrong_pure_inline_multiplier",fn:"so_state_migrate",before:'  sh_db0_mul:u64 = const() {"value":552}',after:'  sh_db0_mul:u64 = const() {"value":553}'}
 ];
 const mutants=[];
 for(const spec of specifications){
  const beforeBody=newUnit.functions[spec.fn].text;
  need(beforeBody.split(spec.before).length===2,"unique complete mutant edit "+spec.name);
  const afterBody=beforeBody.replace(spec.before,spec.after);
  need(afterSource.split(beforeBody).length===2,"whole mutant function replacement");
  const raw=afterSource.replace(beforeBody,afterBody);
  need(raw.replace(afterBody,beforeBody)===afterSource,"complete mutant inverse");
  let error=null;try{analyze(beforeSource,raw);}catch(e){error={name:e.name,message:e.message};}
  need(error,"actual complete semantic mutant refused "+spec.name);
  mutants.push({name:spec.name,refused:true,error,whole_unit_identity:hashesASCII(raw),whole_unit_utf8:raw,complete_function_inverse:{function:spec.fn,before_body:beforeBody,after_body:afterBody}});
 }
 const expectedRefusals={
  wrong_public_mode:"literal fixed mode only",
  mutable_mode_edge:"mode invariant on every original edge",
  new_read_before_bounds:"full ordered effect/terminator relation",
  wrong_pure_inline_multiplier:"two complete pure inline expression/effect relations"
 };
 for(const m of mutants)need(m.error.message.includes(expectedRefusals[m.name]),"mutant refused at intended semantic gate "+m.name);
 return {schema:"heptatorch.adam-shared.independent-whole-unit-symbolic-proof.v1",status:"PASS",engine:"functions V8 / JavaScript symbolic normalization",input_identities:inputIdentities,positive,mutants,semantic_scope:{all_original_entry_blocks:156,all_shared_helper_blocks:62,all_migration_blocks:6,all_block_parameter_values:true,buffer_aliasing_restricted:false,mode_values:[0,1,2],usize_bits:64,opaque_operations:"All calls except the bound total so_data_base, all buffer operations and checked operations remain ordered events with exact callee, argument expressions and result types.",first_trap_relation:"The same ordered opaque events and identical symbolic return/control expressions preserve the first HIA-level trap for the original three public fixed-mode entries, conditional on the original primitive/callee contracts.",pure_inline_relation:"The actual whole fixed source body contains four total modulo-u64 arithmetic operations; both inline sites have identical symbolic expressions."},limitations:{helper_is_physically_exported:true,arbitrary_external_helper_modes_qualified:false,new_native_call_frames_stack_and_machine_abi_qualified:false,whole_runtime4478_unchanged_bodies_independently_read:false,full_original112_file_profile_independently_read:false,new_native_compilation_or_link_executed:false,new_image_execution_qualified:false,aggregate_resource_admission:false,production_acceptance_check_executed:false,qualification_changed:false},statistical_method:"Induction over every original block edge with arbitrary typed block parameters and invariant fixed scalar mode; no sampled input values or finite tensor shapes."};
}
if(typeof module!=="undefined")module.exports={hashesASCII,proveSharedUnitSources};
