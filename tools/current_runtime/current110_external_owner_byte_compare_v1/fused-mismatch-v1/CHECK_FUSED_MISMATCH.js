function checkFusedMismatch(input,hash){
 const need=(v,m)=>{if(!v)throw Error(m)},pin=hash;
 const stable=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v),eq=(a,b)=>stable(a)===stable(b);
 const R=JSON.parse(input.relation),before=R.before.whole_utf8,after=R.after.whole_utf8,profile=JSON.parse(input.profile);
 const limits=JSON.parse(/LIMITS = (\{[\s\S]*?\})\nNAME =/.exec(input.builder)[1]);
 need(eq(limits,profile.original14_limits)&&Object.keys(limits).length===14,"all14 original fixed limits");
 need(eq(pin(input.builder),{bytes:18797,sha256:"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"}),"complete original builder");
 need(eq(pin(input.profile),{bytes:22392,sha256:"6689b2ef6e3bf84c34357051079a803a2b97c02e0a4888f63ce58e74ef8add27"}),"complete current source profile");
 need(eq(pin(before),{bytes:R.before.bytes,sha256:R.before.sha256})&&eq(pin(after),{bytes:R.after.bytes,sha256:R.after.sha256}),"whole current and candidate functions");
 let active=before;
 for(const s of R.steps){need(eq(pin(active),s.before)&&active.slice(s.offset,s.offset+s.before_utf8.length)===s.before_utf8,"complete forward step");active=active.slice(0,s.offset)+s.after_utf8+active.slice(s.offset+s.before_utf8.length);need(eq(pin(active),s.after),"whole step output");}
 need(active===after&&R.steps.length===5,"all five complete edits");
 for(const s of [...R.steps].reverse()){need(active.slice(s.offset,s.offset+s.after_utf8.length)===s.after_utf8,"inverse exact extent");active=active.slice(0,s.offset)+s.before_utf8+active.slice(s.offset+s.after_utf8.length);need(eq(pin(active),s.before),"whole inverse step");}
 need(active===before,"entire inverse");
 const params=s=>s?s.split(",").map(x=>{let m=/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/.exec(x);need(m,"typed parameter");return{name:m[1],type:m[2]};}):[];
 function unit(raw){
  let first=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_]\w*\n/.exec(raw);need(first,"whole HIA unit header");let cursor=first[0].length;
  const ex=/^exports\(([^)\n]*)\)\n/.exec(raw.slice(cursor));need(ex,"unit exports");const exports=ex[1].split(",");need(new Set(exports).size===exports.length&&exports.every(x=>/^[A-Za-z_]\w*$/.test(x)),"unique exports");cursor+=ex[0].length;
  const fs=[],signatures={},definitions={},imports={};let blocks=0,instructions=0,maxBlocks=0,maxParams=0,maxResults=0;
  while(cursor<raw.length){
   const m=/^fn ([A-Za-z_]\w*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(([A-Za-z_]\w*)\))\n/.exec(raw.slice(cursor));need(m,"unparsed whole-unit bytes "+cursor);
   const name=m[1],pp=params(m[2]),results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];need(!(name in signatures),"unique function");need(new Set(effects).size===effects.length,"unique effects");need(pp.length<=limits.parameters&&results.length<=limits.results,"function parameter/result caps");maxParams=Math.max(maxParams,pp.length);maxResults=Math.max(maxResults,results.length);
   const sig={parameters:pp.map(x=>x.type),results,effects:[...effects].sort()};signatures[name]=sig;
   if(m[5]==="external()"){imports[name]=sig;fs.push({name,signature:sig,external:true,header:m[0],raw:m[0],calls:[]});cursor+=m[0].length;continue;}
   const end=raw.indexOf("\nend\n",cursor+m[0].length);need(end>=0,"complete function body");const body=raw.slice(cursor,end+5),bh=[...body.matchAll(/^block [A-Za-z_]\w*\(([^\n]*)\)$/gm)];
   need(bh.length>0&&bh.length<=limits.blocks_per_function,"original blocks/function cap");
   for(const x of bh){const p=params(x[1]);need(p.length<=limits.parameters,"original block parameters cap");maxParams=Math.max(maxParams,p.length);}
   const calls=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_]\w*)"\}/g)].map(x=>x[1]);need(calls.length===(body.match(/ = call\(/g)||[]).length,"all complete calls parsed");
   const ic=(body.match(/ = /g)||[]).length;blocks+=bh.length;instructions+=ic;maxBlocks=Math.max(maxBlocks,bh.length);definitions[name]=body;fs.push({name,signature:sig,external:false,header:m[0],entry:m[6],raw:body,calls,blocks:bh.length,instructions:ic});cursor=end+5;
  }
  need(Object.keys(definitions).length>0&&exports.every(n=>n in definitions),"all exports locally defined");
  const counts={source_bytes:pin(raw).bytes,functions:fs.length,blocks,instructions};for(const[k,v]of Object.entries(counts))need(v<=limits[k],"unchanged source limit "+k);
  for(const f of fs)for(const c of f.calls)need(c in signatures,"declared callee "+c);
  return {functions:fs,signatures,definitions,imports,exports,counts,max_blocks_per_function:maxBlocks,max_parameters:maxParams,max_results:maxResults,all_calls:fs.reduce((n,f)=>n+f.calls.length,0),imported_calls:fs.reduce((n,f)=>n+f.calls.filter(x=>x in imports).length,0)};
 }
 const U=unit(input.before_unit),V=unit(input.after_unit),target="native_f32_graph_external_owner_r46_v1";
 need(eq(pin(input.before_unit),{bytes:R.unit_before.bytes,sha256:R.unit_before.sha256})&&eq(pin(input.after_unit),{bytes:R.unit_after.bytes,sha256:R.unit_after.sha256}),"whole unit pair");
 need(U.definitions[target]===before&&V.definitions[target]===after,"complete function exactly bound into both units");
 const at=input.before_unit.indexOf(before);need(at>=0&&input.before_unit.indexOf(before,at+1)<0&&input.before_unit.slice(0,at)+after+input.before_unit.slice(at+before.length)===input.after_unit,"whole unit one replacement");
 need(input.after_unit.replace(after,before)===input.before_unit,"whole unit reverse");
 need(eq(U.signatures,V.signatures)&&eq(U.exports,V.exports)&&eq(U.imports,V.imports),"all254 signatures exports imports unchanged");
 const changed=Object.keys(U.definitions).filter(n=>U.definitions[n]!==V.definitions[n]);need(eq(changed,[target]),"only one of116 defined bodies changed");
 need(U.functions.length===254&&Object.keys(U.definitions).length===116&&Object.keys(U.imports).length===138&&U.counts.instructions===8174&&V.counts.instructions===8169&&U.counts.blocks===1631&&V.counts.blocks===1631,"exact complete unit population");
 need(U.all_calls===V.all_calls&&U.imported_calls===V.imported_calls,"all original call occurrences");
 const orderedCalls=[];for(const f of U.functions){const other=V.functions.find(x=>x.name===f.name);need(eq(f.calls,other.calls),"whole ordered call list "+f.name);if(!f.external)orderedCalls.push({name:f.name,calls:f.calls});}
 function parseFunction(raw){
  const head=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(raw);need(head,"defined complete target header");
  const blocks=[],seen=new Set,ss=new Set,decl=[],lines=raw.split("\n");let b=null;
  for(const line of lines.slice(1)){
   if(!line||line==="end")continue;
   let m=/^block (\w+)\(([^)]*)\)$/.exec(line);
   if(m){if(b)need(b.term,"block ends in terminator");need(!seen.has(m[1]),"unique block");seen.add(m[1]);b={name:m[1],params:params(m[2]),instructions:[],term:null,env:new Map};blocks.push(b);for(const p of b.params){need(!ss.has(p.name),"global unique block SSA");ss.add(p.name);b.env.set(p.name,p.type);decl.push(p);}continue;}
   need(b&&!b.term,"one complete terminator per block");
   m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
   if(m){
    const name=m[1],type=m[2],op=m[3],args=m[4]?m[4].split(","):[],attrs=m[5]?JSON.parse(m[5]):{};need(!ss.has(name),"global unique instruction SSA "+name);const types=args.map(n=>{need(b.env.has(n),"defined same-block operand "+n);return b.env.get(n);});
    const same=t=>types.every(x=>x===t),integer=t=>["u8","u64","usize"].includes(t),arity=n=>need(args.length===n,"operation arity "+op);
    if(op==="const"){arity(0);need(Object.keys(attrs).join()==="value"&&Number.isSafeInteger(attrs.value)&&attrs.value>=0&&integer(type),"typed nonnegative integer const");need(BigInt(attrs.value)<(1n<<BigInt(type==="u8"?8:64)),"const width");}
    else if(op==="call"){need(Object.keys(attrs).join()==="function"&&attrs.function in U.signatures,"complete fixed callee");const sig=U.signatures[attrs.function];need(eq(types,sig.parameters)&&eq([type],sig.results),"full call types");need(sig.effects.every(x=>head[4].split(",").includes(x)),"declared call effects");}
    else if(["bit.and","bit.or","bit.xor","int.add.wrap"].includes(op)){arity(2);need(integer(type)&&same(type)&&Object.keys(attrs).length===0,"total fixed-width binary op");}
    else if(op==="int.cast"){arity(1);need(integer(type)&&integer(types[0])&&eq(attrs,{mode:"wrap"}),"total wrapping integer cast");}
    else if(op==="buffer.load"){arity(2);need(type==="u8"&&types[0]==="mutbuf"&&types[1]==="usize"&&Object.keys(attrs).length===0,"complete ordered byte read type");}
    else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){arity(2);need(type==="bool"&&types[0]===types[1]&&integer(types[0])&&Object.keys(attrs).length===0,"typed integer predicate");}
    else if(["bool.and","bool.or"].includes(op)){arity(2);need(type==="bool"&&same("bool")&&Object.keys(attrs).length===0,"typed boolean op");}
    else if(op==="select"){arity(3);need(types[0]==="bool"&&types[1]===type&&types[2]===type&&Object.keys(attrs).length===0,"typed select");}
    else throw Error("unhandled complete target opcode "+op);
    ss.add(name);b.env.set(name,type);decl.push({name,type});b.instructions.push({name,type,op,args,attrs,line});continue;
   }
   let t=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
   if(t){need(b.env.get(t[1])==="bool","typed branch predicate");b.term={kind:"branch",predicate:t[1],edges:[{target:t[2],args:t[3]?t[3].split(","):[]},{target:t[4],args:t[5]?t[5].split(","):[]}]};continue;}
   t=/^  jump (\w+)\(([^)]*)\)$/.exec(line);if(t){b.term={kind:"jump",edges:[{target:t[1],args:t[2]?t[2].split(","):[]}]};continue;}
   t=/^  ret\(([^)]*)\)$/.exec(line);if(t){const aa=t[1]?t[1].split(","):[];need(eq(aa.map(n=>b.env.get(n)),head[3]?head[3].split(","):[]),"whole result types");b.term={kind:"ret",args:aa,edges:[]};continue;}
   throw Error("unparsed complete target line "+line);
  }
  need(blocks.length===18&&b&&b.term,"all18 complete blocks");const by=Object.fromEntries(blocks.map(x=>[x.name,x]));
  need(by[head[5]]&&eq(by[head[5]].params,params(head[2])),"original entry parameter binding");
  for(const x of blocks)for(const e of x.term.edges){need(by[e.target],"closed CFG target");need(eq(e.args.map(n=>x.env.get(n)),by[e.target].params.map(p=>p.type)),"all edge argument types and arities");}
  const reached=new Set,todo=[head[5]];while(todo.length){const n=todo.pop();if(reached.has(n))continue;reached.add(n);todo.push(...by[n].term.edges.map(e=>e.target));}need(reached.size===blocks.length,"whole CFG reachable");
  return {header:head[0],blocks,by,declarations:decl,ssa_count:ss.size,assignment_count:blocks.reduce((a,b)=>a+b.instructions.length,0)};
 }
 const A=parseFunction(before),B=parseFunction(after);
 const split=s=>{const ms=[...s.matchAll(/^block (\w+)\([^\n]*\)\n/gm)];return Object.fromEntries(ms.map((m,i)=>[m[1],s.slice(m.index,i+1<ms.length?ms[i+1].index:s.length)]));};
 const ba=split(before),bb=split(after);
 need(A.header===B.header&&eq(Object.keys(ba),Object.keys(bb))&&Object.keys(ba).filter(n=>ba[n]!==bb[n]).join()==="life_owner_scan","complete17 other blocks and public ABI byte-identical");
 const MASK=(1n<<64n)-1n,width=t=>t==="u8"?8:64,constant=(type,n)=>({type,constant:BigInt(n)});
 const encoded=v=>v.constant!==undefined?{type:v.type,constant:v.constant.toString()}:v.bits?{type:v.type,bits:v.bits}:v.predicate?{type:v.type,predicate:v.predicate}:{type:v.type,expression:v.expression};
 const bitsof=v=>v.bits||Array.from({length:width(v.type)},(_,i)=>((v.constant>>BigInt(i))&1n)?"TRUE":[]);
 const orBits=(x,y)=>{if(x==="TRUE"||y==="TRUE")return"TRUE";const s=new Set([...x,...y]);for(const n of s)if(s.has(-n))return"TRUE";return [...s].sort((a,b)=>a-b);};
 const allBits=pairs=>{const m=new Map;for(const[i,v]of pairs){if(m.has(i)&&m.get(i)!==v)return{kind:"FALSE"};m.set(i,v);}return{kind:"AND_BITS",bits:[...m].sort((a,b)=>a[0]-b[0])};};
 function zero(v){const p=[];for(const x of bitsof(v)){if(x==="TRUE")return{kind:"FALSE"};for(const lit of x)p.push([Math.abs(lit)-1,lit>0?0:1]);}return allBits(p);}
 function symbolic(block){
  const env=new Map(block.params.map(p=>[p.name,{type:p.type,expression:[p.type==="mutbuf"?"buffer":"input",p.name]}])),events=[];let calls=0,reads=0;
  for(const i of block.instructions){
   const aa=i.args.map(n=>env.get(n));let v;
   if(i.op==="const")v=constant(i.type,i.attrs.value);
   else if(i.op==="call"){need(i.attrs.function==="object_address"&&i.type==="u64","only original opaque address calls in scan");events.push({kind:"call",callee:i.attrs.function,args:aa.map(encoded),call_ordinal:calls});v={type:i.type,expression:["opaque_call_result",calls++]};}
   else if(i.op==="buffer.load"){events.push({kind:"load",args:aa.map(encoded),read_ordinal:reads});v={type:"u8",bits:Array.from({length:8},(_,k)=>[reads*8+k+1])};reads++;}
   else if(i.op==="int.cast"){need(i.type==="usize"&&aa[0].type==="u64"&&eq(i.attrs,{mode:"wrap"}),"original equal-width physical address cast");v={...aa[0],type:i.type};}
   else if(i.op==="int.add.wrap"){
    need(aa[1].constant!==undefined&&width(i.type)===64,"fixed 64-bit constant advance");
    if(aa[0].constant!==undefined)v=constant(i.type,(aa[0].constant+aa[1].constant)&MASK);
    else {let e=aa[0].expression,k=aa[1].constant;if(Array.isArray(e)&&e[0]==="add64"){k=(BigInt(e[2])+k)&MASK;e=e[1];}v={type:i.type,expression:k===0n?e:["add64",e,k.toString()]};}
   }else if(i.op==="bit.or"&&i.type==="u64"){need(eq(encoded(aa[0]),encoded(aa[1])),"unchanged opaque cursor identity");v=aa[0];}
   else if(i.op==="bit.or"&&i.type==="u8")v={type:"u8",bits:bitsof(aa[0]).map((x,k)=>orBits(x,bitsof(aa[1])[k]))};
   else if(i.op==="bit.xor"&&i.type==="u8"){need(aa[1].constant!==undefined,"proof permits only constant mismatch XOR");v={type:"u8",bits:bitsof(aa[0]).map((x,k)=>{if(((aa[1].constant>>BigInt(k))&1n)===0n)return x;need(Array.isArray(x)&&x.length===1,"one symbolic input bit before constant XOR");return[-x[0]];})};}
   else if(i.op==="compare.eq"||i.op==="compare.ne"){need(aa[0].type==="u8"&&aa[1].constant===0n,"complete mismatch zero test");const z=zero(aa[0]);v={type:"bool",predicate:i.op==="compare.eq"?z:{kind:"NOT",argument:z}};}
   else if(i.op==="bool.and"){const p=aa.map(x=>x.predicate);need(p.every(x=>x.kind==="AND_BITS"),"two complete original equality predicates");v={type:"bool",predicate:allBits(p.flatMap(x=>x.bits))};}
   else throw Error("unexpected symbolic scan opcode "+i.op);
   env.set(i.name,v);
  }
  need(block.term.kind==="branch","original scan branch");return {events,calls,reads,predicate:env.get(block.term.predicate).predicate,branches:block.term.edges.map(e=>({target:e.target,args:e.args.map(n=>encoded(env.get(n)))}))};
 }
 function semantic(candidate){
  const C=parseFunction(candidate),bc=split(candidate);need(C.header===A.header&&eq(Object.keys(ba),Object.keys(bc))&&Object.keys(ba).filter(n=>ba[n]!==bc[n]).every(n=>n==="life_owner_scan"),"only pure scan block may differ");
  const x=symbolic(A.by.life_owner_scan),y=symbolic(C.by.life_owner_scan);
  need(eq(x.events,y.events)&&x.calls===2&&x.reads===16&&y.calls===2&&y.reads===16,"all18 ordered effect events and address expressions identical");
  need(eq(x.predicate,y.predicate)&&eq(x.branches,y.branches),"full128bit condition and both complete outgoing values identical");return {before:x,after:y,typed:C};
 }
 const S=semantic(after),expectedBytes=[1,0,0,0,0,0,0,0,93,247,0,0,0,0,0,0],constraints=expectedBytes.flatMap((v,i)=>Array.from({length:8},(_,b)=>[i*8+b,(v>>b)&1]));
 need(eq(S.before.predicate,{kind:"AND_BITS",bits:constraints})&&eq(S.after.predicate,{kind:"AND_BITS",bits:constraints}),"each of all128 independent data bits is constrained exactly");
 function execute(block,fixture){
  const env=new Map,vals={life_owner_scan_l_n:2n,life_owner_scan_l_p:7n,life_owner_scan_l_limit:999n,life_owner_scan_l_i:5n,life_owner_scan_l_raw:7n,life_owner_scan_l_enabled:3n,life_owner_scan_cursor:fixture.cursor??0n};
  for(const p of block.params)env.set(p.name,p.type==="mutbuf"?"S":vals[p.name]);
  const pointers=[fixture.p0??0n,fixture.p1??8n],mem=new Map;for(let g=0;g<2;g++)for(let k=0;k<8;k++)mem.set(((pointers[g]+BigInt(k))&MASK).toString(),fixture.bytes[g*8+k]);
  const events=[];let call=0;
  const outval=v=>typeof v==="bigint"?v.toString():v;
  function event(e){events.push(e);if(fixture.trap===events.length-1)throw {synthetic:true,event_index:events.length-1,reason:"forced_first_trap"};}
  try{
   for(const i of block.instructions){
    const aa=i.args.map(n=>env.get(n));let v;
    if(i.op==="const")v=BigInt(i.attrs.value);
    else if(i.op==="call"){event({kind:"call",callee:i.attrs.function,args:aa.map(outval)});v=pointers[call++];events[events.length-1].returned=v.toString();}
    else if(i.op==="buffer.load"){const key=aa[1].toString();event({kind:"load",buffer:aa[0],address:key});if(!mem.has(key))throw {synthetic:true,event_index:events.length-1,reason:"bounds"};v=BigInt(mem.get(key));events[events.length-1].returned=Number(v);}
    else if(i.op==="int.cast")v=aa[0]&((1n<<BigInt(width(i.type)))-1n);
    else if(i.op==="int.add.wrap")v=(aa[0]+aa[1])&((1n<<BigInt(width(i.type)))-1n);
    else if(i.op==="bit.or")v=aa[0]|aa[1];else if(i.op==="bit.xor")v=aa[0]^aa[1];else if(i.op==="bit.and")v=aa[0]&aa[1];
    else if(i.op==="compare.eq")v=aa[0]===aa[1];else if(i.op==="compare.ne")v=aa[0]!==aa[1];else if(i.op==="bool.and")v=aa[0]&&aa[1];else throw Error("concrete scan opcode "+i.op);
    env.set(i.name,v);
   }
   const predicate=env.get(block.term.predicate),edge=block.term.edges[predicate?0:1];return{status:"BRANCH",predicate,target:edge.target,args:edge.args.map(n=>outval(env.get(n))),events};
  }catch(e){if(e&&e.synthetic)return{status:"TRAP",event_index:e.event_index,reason:e.reason,events};throw e;}
 }
 const hex=a=>a.map(x=>x.toString(16).padStart(2,"0")).join(""),caseRows=[];let comparisons=0;
 function trial(name,fixture,record=true){
  const x=execute(A.by.life_owner_scan,fixture),y=execute(B.by.life_owner_scan,fixture);need(eq(x,y),"complete actual SSA event/output comparison "+name);
  if(record)caseRows.push([name,hex(fixture.bytes),fixture.trap??null,fixture.p0===undefined?null:fixture.p0.toString(),fixture.p1===undefined?null:fixture.p1.toString(),fixture.cursor===undefined?null:fixture.cursor.toString(),pin(stable(x)).sha256]);
  comparisons++;return x;
 }
 for(let byte=0;byte<16;byte++)for(let value=0;value<256;value++){const data=[...expectedBytes];data[byte]=value;const out=trial("byte"+byte+"="+value,{bytes:data});need(out.predicate===(value===expectedBytes[byte]),"all256 values of each independent byte");}
 for(let d=0;d<256;d++){const data=[...expectedBytes];data[0]^=d;data[8]^=d;const out=trial("paired_xor="+d,{bytes:data});need(out.predicate===(d===0),"OR never cancels paired mismatch");}
 const trapRows=[];for(let t=0;t<18;t++)trapRows.push({event:t,result:trial("first_trap="+t,{bytes:[...expectedBytes],trap:t})});
 const ws=[0n,1n,255n,MASK-7n,MASK];for(let i=0;i<ws.length;i++)trial("wrap="+i,{bytes:[...expectedBytes],p0:ws[i],p1:(ws[i]+128n)&MASK,cursor:ws[ws.length-1-i]});
 const mutations=[
  ["drop_active_carry","external_kind_fold0:u8 = bit.or(external_active_fold7,external_kind_difference0)","external_kind_fold0:u8 = bit.or(external_kind_difference0,external_kind_difference0)",d=>{d[0]=0;}],
  ["wrong_kind_high_constant",'external_kind_expected1:u8 = const() {"value":247}','external_kind_expected1:u8 = const() {"value":246}',d=>{}],
  ["wrong_active_constant",'external_active_expected0:u8 = const() {"value":1}','external_active_expected0:u8 = const() {"value":0}',d=>{}],
  ["drop_kind_byte2","external_kind_fold2:u8 = bit.or(external_kind_fold1,external_kind_byte2)","external_kind_fold2:u8 = bit.or(external_kind_fold1,external_kind_fold1)",d=>{d[10]=1;}],
  ["repeat_kind_byte6_address","external_kind_index7:usize = int.add.wrap(external_kind_index6,external_kind_one)","external_kind_index7:usize = int.add.wrap(external_kind_index5,external_kind_one)",d=>{d[15]=1;}],
  ["invert_final_predicate","life_owner_scan_x57:bool = compare.eq(external_kind_fold7,external_kind_zero)","life_owner_scan_x57:bool = compare.ne(external_kind_fold7,external_kind_zero)",d=>{}],
  ["xor_mismatch_cancellation","external_kind_fold0:u8 = bit.or(external_active_fold7,external_kind_difference0)","external_kind_fold0:u8 = bit.xor(external_active_fold7,external_kind_difference0)",d=>{d[0]^=1;d[8]^=1;}]
 ];
 const mutantRows=[];
 for(const[name,old,neu,change]of mutations){
  need(after.split(old).length===2,"one complete mutant edit");const raw=after.replace(old,neu),parsed=parseFunction(raw);let rejected=false,reason=null;try{semantic(raw);}catch(e){rejected=true;reason=String(e.message||e);}need(rejected,"actual semantic gate rejects mutant "+name);
  const bytes=[...expectedBytes];change(bytes);const x=execute(A.by.life_owner_scan,{bytes}),y=execute(parsed.by.life_owner_scan,{bytes});need(!eq(x,y),"actual full SSA counterexample for "+name);
  mutantRows.push({name,source:raw,source_pin:pin(raw),typed_SSA_passed:true,semantic_gate_rejected:true,rejection:reason,witness:{input_hex:hex(bytes),before:x,mutant:y}});
 }
 const hist=b=>{const x={};for(const i of b.instructions)x[i.op]=(x[i.op]||0)+1;return x;};
 const oldHist=hist(A.by.life_owner_scan),newHist=hist(B.by.life_owner_scan);
 need(A.assignment_count===173&&B.assignment_count===168&&A.by.life_owner_scan.instructions.length-B.by.life_owner_scan.instructions.length===5,"strict five source instruction reduction");
 need(oldHist["bit.or"]-newHist["bit.or"]===1&&oldHist["compare.eq"]-newHist["compare.eq"]===1&&(oldHist["bool.and"]||0)-(newHist["bool.and"]||0)===1&&oldHist.const-newHist.const===2,"three pure compare/merge instructions and two dead constants removed");
 return {schema:"heptatorch.external-owner.fused-mismatch.actual-v8-whole-source-proof.v1",status:"PASS_ALL128_BITS_ORDERED18_EVENTS_COMPLETE_UNIT_SSA_AND7_COUNTEREXAMPLES",relation:pin(input.relation),before_function:pin(before),after_function:pin(after),before_unit:pin(input.before_unit),after_unit:pin(input.after_unit),all_five_whole_forward_inverse_steps:true,whole_unit_inverse:true,all254_signatures_unchanged:true,all115_other_defined_bodies_byte_identical:true,all17_other_blocks_byte_identical:true,unit_before:U.counts,unit_after:V.counts,unit_maxima:{blocks_per_function:V.max_blocks_per_function,parameters:V.max_parameters,results:V.max_results},all14_original_limits:limits,full_call_lists:orderedCalls,all_calls:V.all_calls,imported_calls:V.imported_calls,typed_before:{declarations:A.declarations,ssa_count:A.ssa_count,assignment_count:A.assignment_count},typed_after:{declarations:B.declarations,ssa_count:B.ssa_count,assignment_count:B.assignment_count},scan_instruction_histograms:{before:oldHist,after:newHist},whole128bit_predicate_before:S.before.predicate,whole128bit_predicate_after:S.after.predicate,ordered_effects_before:S.before.events,ordered_effects_after:S.after.events,complete_outgoing_values:S.after.branches,all_first_trap_prefixes:trapRows,finite_SSA_observation_cases:caseRows,finite_SSA_comparison_count:comparisons,case_record_fields:["id","16_input_bytes_hex","injected_first_trap_event_or_null","physical0_or_default0","physical1_or_default8","cursor_or_default0","whole_equal_observable_result_sha256"],finite_SSA_semantics:"actual parsed scan-block SSA with two opaque address results and sparse byte memory; not the whole395 VM",mutants:mutantRows,all128_domain_proof:"both exact predicates normalize to the same conjunction of all128 literal bit equalities; OR mismatch bits cannot cancel",function_equivalence_scope:"all17 other blocks identical; identical block parameters, complete18-event projection and both outgoing values imply complete-function stuttering equivalence, including opaque call effects and first traps",usize_bits:64,python_executed:false,native_executed:false,whole395_model_reexecuted:false,machine_size_or_stack_qualification:false,whole_worker_speedup_measured:false};
}
