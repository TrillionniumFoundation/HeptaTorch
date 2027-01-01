function independentOwnerFusionReview(input,hash) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);};
const norm=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
const equal=(a,b)=>norm(a)===norm(b),pin=(raw,p)=>{const v=hash(raw);need(v.bytes===p.bytes&&v.sha256===p.sha256,"complete pinned input");return v;};
const R=JSON.parse(input.relation),old=R.before.whole_utf8,now=R.after.whole_utf8;
pin(input.relation,{bytes:41581,sha256:"79fbc0358b1eb7ad01d753667b1130a6a0dd34fc6d3b10f5d17f79662ca96374"});
pin(input.builder,{bytes:18797,sha256:"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"});
pin(input.profile,{bytes:22392,sha256:"6689b2ef6e3bf84c34357051079a803a2b97c02e0a4888f63ce58e74ef8add27"});
pin(input.producer_proof,{bytes:826045,sha256:"40a962e0ff83f3ab3c553ac81af19baa25615f3019e6d43c189bcc4846517f58"});
pin(old,R.before);pin(now,R.after);pin(input.before_unit,R.unit_before);pin(input.after_unit,R.unit_after);
const originalLimits=JSON.parse(/LIMITS = (\{[\s\S]*?\})\nNAME =/.exec(input.builder)[1]);
need(Object.keys(originalLimits).length===14&&equal(originalLimits,JSON.parse(input.profile).original14_limits),"original14 unchanged");
let replay=old;for(const e of R.steps){pin(replay,e.before);need(replay.slice(e.offset,e.offset+e.before_utf8.length)===e.before_utf8,"exact source edit");replay=replay.slice(0,e.offset)+e.after_utf8+replay.slice(e.offset+e.before_utf8.length);pin(replay,e.after);}
need(replay===now&&R.steps.length===5,"full five edits");
for(const e of [...R.steps].reverse()){need(replay.slice(e.offset,e.offset+e.after_utf8.length)===e.after_utf8,"exact inverse extent");replay=replay.slice(0,e.offset)+e.before_utf8+replay.slice(e.offset+e.after_utf8.length);pin(replay,e.before);}need(replay===old,"full inverse");
const typed=s=>s===""?[]:s.split(",").map(z=>{const p=/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/.exec(z);need(p,"typed name");return{name:p[1],type:p[2]};});
function header(line){const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\((\w+)\))\n$/.exec(line);need(m,"whole function declaration");return{name:m[1],params:typed(m[2]),results:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(","):[],external:m[5]==="external()",entry:m[6]||null,line};}
function unit(raw){const starts=[...raw.matchAll(/^fn [^\n]+\n/gm)],table=new Map;need(starts.length>0,"all function headers");const prefix=raw.slice(0,starts[0].index),p=/^hia-asm\.v1 hepta\.hia\.program\.v8 \w+\nexports\(([^)]*)\)\n$/.exec(prefix);need(p,"entire unit prefix");const exports=p[1].split(","),rows=[];let blocks=0,assigns=0,calls=0,importedCalls=0,maxBlocks=0,maxParams=0,maxResults=0;
for(let i=0;i<starts.length;i++){const h=header(starts[i][0]),body=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length);need(!table.has(h.name),"unique complete declaration");need(h.params.length<=originalLimits.parameters&&h.results.length<=originalLimits.results,"signature limits");maxParams=Math.max(maxParams,h.params.length);maxResults=Math.max(maxResults,h.results.length);if(h.external)need(body===h.line,"complete external declaration");else need(body.endsWith("\nend\n"),"complete defined function");const bs=[...body.matchAll(/^block (\w+)\(([^)]*)\)\n/gm)];for(const b of bs){const n=typed(b[2]).length;need(n<=originalLimits.parameters,"block parameter cap");maxParams=Math.max(maxParams,n);}need(bs.length<=originalLimits.blocks_per_function,"blocks per function");maxBlocks=Math.max(maxBlocks,bs.length);blocks+=bs.length;const il=body.split("\n").filter(l=>l.includes(" = "));need(il.every(l=>/^  (?:\w+:\w+(?:,\w+:\w+)*|_) = [\w.]+\(/.test(l)),"all assignment statements counted");assigns+=il.length;const cs=[...body.matchAll(/ = call\([^\n]*\) \{"function":"(\w+)"\}/g)].map(m=>m[1]);need(cs.length===(body.match(/ = call\(/g)||[]).length,"all calls parsed");calls+=cs.length;const row={...h,body,calls:cs,block_count:bs.length};table.set(h.name,row);rows.push(row);}
need(new Set(exports).size===exports.length&&exports.every(n=>table.has(n)&&!table.get(n).external),"complete exports");for(const r of rows)for(const n of r.calls){need(table.has(n),"declared call");if(table.get(n).external)importedCalls++;}
const counts={source_bytes:hash(raw).bytes,functions:table.size,blocks,instructions:assigns};for(const[k,v]of Object.entries(counts))need(v<=originalLimits[k],"whole source cap "+k);
return{table,rows,exports,prefix,counts,maxBlocks,maxParams,maxResults,calls,importedCalls};}
const U=unit(input.before_unit),V=unit(input.after_unit),target="native_f32_graph_external_owner_r46_v1";
need(U.table.get(target).body===old&&V.table.get(target).body===now,"whole target bound");
const offset=input.before_unit.indexOf(old);need(offset>=0&&input.before_unit.indexOf(old,offset+1)<0,"unique target");
need(input.before_unit.slice(0,offset)+now+input.before_unit.slice(offset+old.length)===input.after_unit,"full unit replacement");
need(U.prefix===V.prefix&&U.rows.length===254&&V.rows.length===254,"same complete prefix/signature population");
for(let k=0;k<U.rows.length;k++){const a=U.rows[k],b=V.rows[k];need(a.name===b.name&&a.line===b.line&&equal(a.calls,b.calls),"entire ordered declarations/calls");if(a.name!==target)need(a.body===b.body,"all other bodies identical");}
need(U.rows.filter(r=>!r.external).length===116&&U.rows.filter(r=>r.external).length===138,"definition/import populations");
need(U.counts.instructions===8174&&V.counts.instructions===8169&&U.counts.blocks===1631&&V.counts.blocks===1631,"complete source counters");
function parseFunction(raw){const lines=raw.split("\n"),h=header(lines[0]+"\n"),blocks=[],global=new Set;need(!h.external&&lines.at(-1)===""&&lines.at(-2)==="end","complete function end");let current=null;
for(let li=1;li<lines.length-2;li++){const line=lines[li];let m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){need(!current||current.term,"previous block ends");need(!blocks.some(b=>b.name===m[1]),"unique block");current={name:m[1],params:typed(m[2]),ins:[],term:null,env:new Map,start:li};blocks.push(current);for(const p of current.params){need(!global.has(p.name),"unique SSA");global.add(p.name);current.env.set(p.name,p.type);}continue;}need(current&&!current.term,"statement precedes one terminator");
m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(m){const d={name:m[1],type:m[2],op:m[3],args:m[4]?m[4].split(","):[],attrs:m[5]?JSON.parse(m[5]):{},line};need(!global.has(d.name),"unique SSA result");const ts=d.args.map(n=>{need(current.env.has(n),"same-block bound operand");return current.env.get(n);});const ii=t=>["u8","u64","usize"].includes(t),arity=n=>need(ts.length===n,"full arity"),plain=()=>need(Object.keys(d.attrs).length===0,"no hidden attributes");
if(d.op==="const"){arity(0);need(ii(d.type)&&Object.keys(d.attrs).join()==="value"&&Number.isSafeInteger(d.attrs.value)&&d.attrs.value>=0&&BigInt(d.attrs.value)<(1n<<BigInt(d.type==="u8"?8:64)),"full constant type");}
else if(d.op==="call"){need(Object.keys(d.attrs).join()==="function","call attribute");const callee=U.table.get(d.attrs.function);need(callee&&equal(ts,callee.params.map(p=>p.type))&&equal([d.type],callee.results),"exact call signature");need(callee.effects.every(e=>h.effects.includes(e)),"call effects");}
else if(["bit.or","bit.and","bit.xor","int.add.wrap"].includes(d.op)){arity(2);plain();need(ii(d.type)&&ts.every(t=>t===d.type),"typed total integer operation");}
else if(d.op==="int.cast"){arity(1);need(ii(d.type)&&ii(ts[0])&&equal(d.attrs,{mode:"wrap"}),"wrapping cast");}
else if(d.op==="buffer.load"){arity(2);plain();need(d.type==="u8"&&equal(ts,["mutbuf","usize"]),"ordered byte-load type");}
else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(d.op)){arity(2);plain();need(d.type==="bool"&&ts[0]===ts[1]&&ii(ts[0]),"integer predicate");}
else if(["bool.and","bool.or"].includes(d.op)){arity(2);plain();need(d.type==="bool"&&ts.every(t=>t==="bool"),"boolean types");}
else if(d.op==="select"){arity(3);plain();need(ts[0]==="bool"&&ts[1]===d.type&&ts[2]===d.type,"select types");}
else throw Error("unreviewed target operation "+d.op);
global.add(d.name);current.env.set(d.name,d.type);current.ins.push(d);continue;}
let t=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
if(t){need(current.env.get(t[1])==="bool","branch condition");current.term={kind:"branch",cond:t[1],edges:[{target:t[2],args:t[3]?t[3].split(","):[]},{target:t[4],args:t[5]?t[5].split(","):[]}]};continue;}
t=/^  jump (\w+)\(([^)]*)\)$/.exec(line);if(t){current.term={kind:"jump",edges:[{target:t[1],args:t[2]?t[2].split(","):[]}]};continue;}
t=/^  ret\(([^)]*)\)$/.exec(line);if(t){const args=t[1]?t[1].split(","):[];need(args.every(n=>current.env.has(n))&&equal(args.map(n=>current.env.get(n)),h.results),"complete return state types");current.term={kind:"ret",args,edges:[]};continue;}
throw Error("unparsed complete target line");}
need(current&&current.term&&blocks.length===18,"complete18 blocks");const by=new Map(blocks.map(b=>[b.name,b]));need(by.has(h.entry)&&equal(by.get(h.entry).params,h.params),"complete entry binding");
for(let i=0;i<blocks.length;i++){const b=blocks[i];b.raw=lines.slice(b.start,i+1<blocks.length?blocks[i+1].start:lines.length-2).join("\n")+"\n";for(const e of b.term.edges){need(by.has(e.target)&&e.args.every(n=>b.env.has(n))&&equal(e.args.map(n=>b.env.get(n)),by.get(e.target).params.map(p=>p.type)),"all CFG edge values bound and typed");}}
const reached=new Set,todo=[h.entry];while(todo.length){const n=todo.pop();if(reached.has(n))continue;reached.add(n);todo.push(...by.get(n).term.edges.map(e=>e.target));}need(reached.size===18,"whole target reachability");
return{h,blocks,by,ssa:global.size,assignments:blocks.reduce((s,b)=>s+b.ins.length,0)};}
const P=parseFunction(old),Q=parseFunction(now),scan="life_owner_scan";
need(P.h.line===Q.h.line,"unchanged public ABI");for(let i=0;i<P.blocks.length;i++){const a=P.blocks[i],b=Q.blocks[i];need(a.name===b.name,"same whole CFG block sequence");if(a.name!==scan)need(a.raw===b.raw,"entire17 other blocks unchanged");}
need(equal(P.by.get(scan).params,Q.by.get(scan).params),"same changed-block inputs");


const MASK=(1n<<64n)-1n,N=[null,null],unique=new Map,memo=new Map;
function node(variable,lo,hi){if(lo===hi)return lo;need(Number.isInteger(variable)&&variable>=0&&variable<128,"bounded BDD variable");need((lo<2||N[lo].variable>variable)&&(hi<2||N[hi].variable>variable),"ordered BDD children");const key=variable+"/"+lo+"/"+hi;if(unique.has(key))return unique.get(key);need(N.length<300000,"finite BDD node bound");const id=N.length;N.push({variable,lo,hi});unique.set(key,id);return id;}
function apply(op,a,b){if(a>b)[a,b]=[b,a];const key=op+"/"+a+"/"+b;if(memo.has(key))return memo.get(key);if(a<2&&b<2){const z=op==="and"?(a&b):op==="or"?(a|b):(a^b);memo.set(key,z);return z;}
if(op==="and"){if(a===0)return 0;if(a===1)return b;if(a===b)return a;}
if(op==="or"){if(a===0)return b;if(a===1)return 1;if(a===b)return a;}
if(op==="xor"){if(a===0)return b;if(a===b)return 0;}
need(["and","or","xor"].includes(op),"BDD operation");const va=a<2?Infinity:N[a].variable,vb=b<2?Infinity:N[b].variable,v=Math.min(va,vb),al=va===v?N[a].lo:a,ah=va===v?N[a].hi:a,bl=vb===v?N[b].lo:b,bh=vb===v?N[b].hi:b;
const r=node(v,apply(op,al,bl),apply(op,ah,bh));memo.set(key,r);return r;}
const variable=i=>node(i,0,1),not=x=>apply("xor",x,1);
function evaluate(root,bits){let x=root;while(x>=2)x=bits[N[x].variable]?N[x].hi:N[x].lo;return x===1;}
const selfRoot=apply("or",apply("and",variable(0),not(variable(1))),apply("xor",variable(1),variable(2)));
const selfTests=[];for(let a=0;a<2;a++)for(let b=0;b<2;b++)for(let c=0;c<2;c++){const got=evaluate(selfRoot,[a,b,c]),want=!!((a&&!b)||(b!==c));need(got===want,"independent three-variable truth table");selfTests.push({bits:[a,b,c],result:got});}
function intValue(type,constant=0n,terms=[]){return{kind:"integer",type,constant:constant&MASK,terms:new Map(terms)};}
function encode(v){if(v.kind==="integer")return{kind:v.kind,type:v.type,constant:v.constant.toString(),terms:[...v.terms].sort((a,b)=>a[0].localeCompare(b[0])).map(([k,n])=>[k,n.toString()])};if(v.kind==="buffer")return{kind:v.kind,type:v.type,parameter:v.parameter};if(v.kind==="byte")return{kind:v.kind,type:v.type,bits:v.bits};return{kind:v.kind,type:v.type,root:v.root};}
function add(a,b,type){need(a.kind==="integer"&&b.kind==="integer","affine total64 addition");const terms=new Map(a.terms);for(const[k,n]of b.terms){const z=((terms.get(k)||0n)+n)&MASK;if(z)terms.set(k,z);else terms.delete(k);}return intValue(type,a.constant+b.constant,terms);}
function symbolic(block){const env=new Map,events=[];let calls=0,loads=0;
for(const p of block.params)env.set(p.name,p.type==="mutbuf"?{kind:"buffer",type:p.type,parameter:p.name}:intValue(p.type,0n,[["parameter."+p.name,1n]]));
for(const i of block.ins){const a=i.args.map(n=>env.get(n));let v;
if(i.op==="const")v=i.type==="u8"?{kind:"byte",type:"u8",bits:Array.from({length:8},(_,b)=>(i.attrs.value>>b)&1)}:intValue(i.type,BigInt(i.attrs.value));
else if(i.op==="call"){need(i.attrs.function==="object_address"&&i.type==="u64","unchanged opaque address call");events.push({kind:"call",function:i.attrs.function,args:a.map(encode),call_ordinal:calls});v=intValue(i.type,0n,[["opaque_result."+calls,1n]]);calls++;}
else if(i.op==="buffer.load"){events.push({kind:"load",args:a.map(encode),load_ordinal:loads});v={kind:"byte",type:"u8",bits:Array.from({length:8},(_,b)=>variable(loads*8+b))};loads++;}
else if(i.op==="int.cast"){need(a[0].kind==="integer"&&a[0].type==="u64"&&i.type==="usize","same64 width cast");v={...a[0],type:i.type};}
else if(i.op==="int.add.wrap")v=add(a[0],a[1],i.type);
else if(i.op==="bit.or"&&i.type==="u64"){need(equal(encode(a[0]),encode(a[1])),"unchanged total cursor identity");v=a[0];}
else if(["bit.or","bit.xor","bit.and"].includes(i.op)&&i.type==="u8"){need(a.every(v=>v.kind==="byte"),"byte BDD operands");const op=i.op.split(".")[1];v={kind:"byte",type:"u8",bits:a[0].bits.map((x,b)=>apply(op,x,a[1].bits[b]))};}
else if(["compare.eq","compare.ne"].includes(i.op)){need(a.every(v=>v.kind==="byte"),"byte equality domain");let different=0;for(let b=0;b<8;b++)different=apply("or",different,apply("xor",a[0].bits[b],a[1].bits[b]));v={kind:"boolean",type:"bool",root:i.op==="compare.eq"?not(different):different};}
else if(["bool.and","bool.or"].includes(i.op)){need(a.every(v=>v.kind==="boolean"),"boolean BDD operands");v={kind:"boolean",type:"bool",root:apply(i.op.split(".")[1],a[0].root,a[1].root)};}
else throw Error("uncovered changed-block symbolic opcode "+i.op);
env.set(i.name,v);}
need(calls===2&&loads===16&&events.length===18&&block.term.kind==="branch","complete effect population");
const condition=env.get(block.term.cond);need(condition.kind==="boolean","complete Boolean predicate");
return{root:condition.root,events,exits:block.term.edges.map(e=>({target:e.target,args:e.args.map(n=>encode(env.get(n)))}))};}
const A=symbolic(P.by.get(scan)),B=symbolic(Q.by.get(scan));
const wordBytes=n=>Array.from({length:8},(_,i)=>Number((n>>BigInt(8*i))&255n)),expectedBytes=[...wordBytes(1n),...wordBytes(63325n)],expectedBits=expectedBytes.flatMap(n=>Array.from({length:8},(_,b)=>(n>>b)&1));
let expected=1;for(let i=0;i<128;i++)expected=apply("and",expected,expectedBits[i]?variable(i):not(variable(i)));
need(A.root===B.root&&A.root===expected,"independent canonical128-variable BDD equality");
need(equal(A.events,B.events)&&equal(A.exits,B.exits),"all ordered effects and complete two exit states");
const oldNames=new Map(P.blocks.flatMap(b=>[...b.params,...b.ins].map(i=>[i.name,i.type]))),newNames=new Map(Q.blocks.flatMap(b=>[...b.params,...b.ins].map(i=>[i.name,i.type])));
for(const[n,t]of newNames)need(oldNames.get(n)===t,"no new SSA identifier or changed retained type");
const removed=[...oldNames.keys()].filter(n=>!newNames.has(n));need(removed.length===5,"exact five deleted SSA names");
function uses(block,name){const out=[];for(const i of block.ins)if(i.args.includes(name))out.push({instruction:i.name,op:i.op,positions:i.args.flatMap((n,k)=>n===name?[k]:[])});if(block.term.cond===name)out.push({terminator:"condition"});for(const e of block.term.edges)if(e.args.includes(name))out.push({edge:e.target});if((block.term.args||[]).includes(name))out.push({terminator:"return"});return out;}
const removedUses=removed.map(name=>{need(Q.blocks.every(b=>uses(b,name).length===0),"deleted variable has no surviving use");return{name,old_uses:P.blocks.flatMap(b=>uses(b,name).map(r=>({block:b.name,...r}))),surviving_uses:0};});
function bddRows(root){const seen=new Set,todo=[root],rows=[];while(todo.length){const x=todo.pop();if(x<2||seen.has(x))continue;seen.add(x);rows.push({id:x,...N[x]});todo.push(N[x].lo,N[x].hi);}return rows.sort((a,b)=>a.id-b.id);}
const predicateGraph=bddRows(expected);need(predicateGraph.length===128,"entire128 literal decision chain");


const bufferName=P.by.get(scan).params[0].name,parameterInt=(name,c=0n,type="u64")=>encode(intValue(type,c,[["parameter."+name,1n]])),buf={kind:"buffer",type:"mutbuf",parameter:bufferName};
const expectedEvents=[];
for(let k=0;k<2;k++){
expectedEvents.push({kind:"call",function:"object_address",args:[buf,parameterInt("life_owner_scan_cursor",k===0?304n:40n)],call_ordinal:k});
for(let j=0;j<8;j++)expectedEvents.push({kind:"load",args:[buf,encode(intValue("usize",BigInt(j),[["opaque_result."+k,1n]]))],load_ordinal:k*8+j});}
need(equal(A.events,expectedEvents),"independent exact18-address event sequence");
const baseArgs=P.by.get(scan).params.map(p=>p.type==="mutbuf"?buf:parameterInt(p.name));
const loopArgs=baseArgs.map((a,k)=>k===4?parameterInt("life_owner_scan_l_i",1n):k===7?parameterInt("life_owner_scan_cursor",672n):a);
need(equal(A.exits,[{target:"life_owner_lease",args:baseArgs},{target:"life_owner_loop",args:loopArgs}]),"complete outgoing values independently specified");
const encodeConcrete=v=>typeof v==="bigint"?v.toString():v;
function concrete(block,fixture){
const env=new Map,events=[],memory=new Map(fixture.memory.map(([a,v])=>[String(a),v])),callState=[];
block.params.forEach((p,k)=>env.set(p.name,p.type==="mutbuf"?"BUFFER":BigInt(fixture.params[k-1])&MASK));
let calls=0;
const done=x=>({...x,events,memory:[...memory].sort((a,b)=>BigInt(a[0])<BigInt(b[0])?-1:BigInt(a[0])>BigInt(b[0])?1:0),opaque_call_state:callState});
for(const i of block.ins){const a=i.args.map(n=>env.get(n));let v;
if(i.op==="call"||i.op==="buffer.load"){
const event=i.op==="call"?{kind:"call",function:i.attrs.function,args:a.map(encodeConcrete),ordinal:calls}:{kind:"load",buffer:a[0],address:a[1].toString()};
const ordinal=events.length;events.push(event);
if(fixture.trap_at===ordinal)return done({status:"TRAP",first_event:ordinal,reason:"fixture-effect-trap"});
if(i.op==="call"){need(i.attrs.function==="object_address"&&calls<2,"concrete opaque call");for(const [address,byte]of(fixture.call_writes?.[calls]||[]))memory.set(String(address),byte);callState.push({ordinal:calls,args:a.map(encodeConcrete),writes:fixture.call_writes?.[calls]||[]});v=BigInt(fixture.pointers[calls])&MASK;event.returned=v.toString();calls++;}
else {if(!memory.has(a[1].toString()))return done({status:"TRAP",first_event:ordinal,reason:"unmapped-byte-address"});v=BigInt(memory.get(a[1].toString()));need(v>=0n&&v<256n,"fixture byte");event.returned=Number(v);}
}else if(i.op==="const")v=BigInt(i.attrs.value);
else if(i.op==="int.cast")v=a[0]&(i.type==="u8"?255n:MASK);
else if(i.op==="int.add.wrap")v=(a[0]+a[1])&(i.type==="u8"?255n:MASK);
else if(i.op==="bit.or")v=a[0]|a[1];
else if(i.op==="bit.and")v=a[0]&a[1];
else if(i.op==="bit.xor")v=a[0]^a[1];
else if(i.op==="compare.eq")v=a[0]===a[1];
else if(i.op==="compare.ne")v=a[0]!==a[1];
else if(i.op==="bool.and")v=a[0]&&a[1];
else if(i.op==="bool.or")v=a[0]||a[1];
else throw Error("concrete unsupported changed-block op");
env.set(i.name,v);}
const condition=env.get(block.term.cond);need(typeof condition==="boolean","concrete condition");const edge=block.term.edges[condition?0:1];
return done({status:"BRANCH",predicate:condition,target:edge.target,args:edge.args.map(n=>encodeConcrete(env.get(n)))});
}
const hex=xs=>xs.map(x=>x.toString(16).padStart(2,"0")).join("");
const parseHex=s=>{need(/^(?:[0-9a-f]{2}){16}$/.test(s),"counterexample16 bytes");return Array.from({length:16},(_,i)=>parseInt(s.slice(i*2,i*2+2),16));};
const fixture=(name,bytes=expectedBytes,extra={})=>({name,memory:bytes.map((v,i)=>[String(i),v]),params:["2","7","999","5","7","3","0"],pointers:["0","8"],trap_at:null,...extra});
const fixtures=[fixture("matching"),fixture("all_zero",Array(16).fill(0)),fixture("all_ones",Array(16).fill(255))];
for(let b=0;b<128;b++){const values=expectedBytes.slice();values[b>>3]^=1<<(b&7);fixtures.push(fixture("single_bit_flip_"+b,values));}
for(let event=0;event<18;event++)for(const mismatch of[false,true])fixtures.push(fixture("forced_first_trap_"+event+"_"+mismatch,mismatch?Array(16).fill(0):expectedBytes,{trap_at:event}));
for(let length=0;length<16;length++)fixtures.push(fixture("truncated_buffer_"+length,expectedBytes,{memory:expectedBytes.slice(0,length).map((v,i)=>[String(i),v])}));
for(let overlap=-7;overlap<=7;overlap++){
const p0=64n,p1=BigInt(64+overlap),memory=new Map;
expectedBytes.forEach((v,i)=>memory.set(((i<8?p0:p1)+BigInt(i%8)).toString(),v));
fixtures.push(fixture("alias_displacement_"+overlap,expectedBytes,{memory:[...memory],pointers:[p0.toString(),p1.toString()]}));}
for(const[p0,p1]of[[MASK-3n,128n],[128n,MASK-3n],[MASK-3n,MASK-1n]]){
const memory=new Map;expectedBytes.forEach((v,i)=>memory.set((((i<8?p0:p1)+BigInt(i%8))&MASK).toString(),v));
fixtures.push(fixture("wrapped_address_"+p0+"_"+p1,expectedBytes,{memory:[...memory],pointers:[p0.toString(),p1.toString()],params:Array(7).fill(MASK.toString())}));}
for(const value of[0n,1n,(1n<<63n)-1n,1n<<63n,MASK-671n,MASK-303n,MASK])for(const match of[true,false])
fixtures.push(fixture("full_state_boundary_"+value+"_"+match,match?expectedBytes:Array(16).fill(0),{params:Array(7).fill(value.toString())}));
fixtures.push(fixture("opaque_second_call_changes_prior_active_and_kind",expectedBytes,{call_writes:[[],[["0",0],["8",92]]]}));
fixtures.push(fixture("opaque_first_call_supplies_active",Array(16).fill(0),{call_writes:[[["0",1]],[["8",93],["9",247]]]}));
const concreteRows=[],concreteExemplars=[];for(const f of fixtures){
const a=concrete(P.by.get(scan),f),b=concrete(Q.by.get(scan),f);need(equal(a,b),"all observable concrete state "+f.name);
if(f.name==="matching")need(a.status==="BRANCH"&&a.predicate,"known positive independent outcome");
if(f.name.startsWith("single_bit_flip_"))need(a.status==="BRANCH"&&!a.predicate,"each of128 bits relevant");
if(f.name.startsWith("forced_first_trap_"))need(a.status==="TRAP"&&a.first_event===f.trap_at&&a.events.length===f.trap_at+1,"exact18 first-trap frontiers");
if(f.name==="truncated_buffer_0")need(a.first_event===1,"first missing active byte");
if(f.name==="truncated_buffer_8")need(a.first_event===10,"first missing kind byte");
const record={name:f.name,fixture:hash(norm(f)),outcome:hash(norm(a)),status:a.status,event_count:a.events.length,predicate:a.predicate??null,first_trap_event:a.first_event??null};
concreteRows.push(record);
if(["matching","all_zero","forced_first_trap_9_false","truncated_buffer_8","opaque_second_call_changes_prior_active_and_kind","opaque_first_call_supplies_active"].includes(f.name)||f.name.startsWith("wrapped_address_"))concreteExemplars.push({fixture:f,outcome:a});
}
const producer=JSON.parse(input.producer_proof),mutants=[];
need(producer.mutants.length===7,"seven pinned complete mutation sources");
for(const m of producer.mutants){
pin(m.source,m.source_pin);const T=parseFunction(m.source);need(T.h.line===Q.h.line,"mutant public declaration");
for(let k=0;k<T.blocks.length;k++){need(T.blocks[k].name===Q.blocks[k].name,"mutant block layout");if(T.blocks[k].name!==scan)need(T.blocks[k].raw===Q.blocks[k].raw,"mutation only in scan");}
const s=symbolic(T.by.get(scan)),predicateSame=s.root===A.root,eventsSame=equal(s.events,A.events),exitsSame=equal(s.exits,A.exits);
need(!(predicateSame&&eventsSame&&exitsSame),"symbolic mutation rejection");
const f=fixture("independently_replayed_"+m.name,parseHex(m.witness.input_hex)),before=concrete(P.by.get(scan),f),after=concrete(T.by.get(scan),f);
need(!equal(before,after)&&before.status==="BRANCH"&&after.status==="BRANCH"&&before.predicate!==after.predicate,"actual independent concrete counterexample");
const different=apply("xor",A.root,s.root);let symbolicWitness=null;
if(different!==0){const bits=Array(128).fill(0);let id=different;while(id>=2){const n=N[id];if(n.lo!==0){bits[n.variable]=0;id=n.lo;}else{bits[n.variable]=1;id=n.hi;}}need(id===1&&evaluate(A.root,bits)!==evaluate(s.root,bits),"independent BDD difference witness");const bytes=Array.from({length:16},(_,i)=>bits.slice(i*8,i*8+8).reduce((v,b,k)=>v+(b<<k),0));symbolicWitness={input_hex:hex(bytes),before:evaluate(A.root,bits),mutant:evaluate(s.root,bits)};}
mutants.push({name:m.name,complete_source_pin:hash(m.source),typed_function_valid:true,rejected:true,predicate_equal:predicateSame,ordered_events_equal:eventsSame,exit_states_equal:exitsSame,independent_BDD_witness:symbolicWitness,independent_concrete_witness:{input_hex:m.witness.input_hex,before,mutant:after}});
}
const caps=Object.entries(originalLimits).map(([key,limit])=>{const measured={blocks:V.counts.blocks,blocks_per_function:V.maxBlocks,functions:V.counts.functions,instructions:V.counts.instructions,parameters:V.maxParams,results:V.maxResults,source_bytes:V.counts.source_bytes}[key];return{key,limit,measured:measured??null,status:measured===undefined?"NOT_EXECUTED_MACHINE_OR_OBJECT_GATE":measured<=limit?"SOURCE_PASS":"FAIL"};});
need(P.assignments===173&&Q.assignments===168&&P.ssa-Q.ssa===5,"complete function SSA and instruction difference");
return{
schema:"heptatorch.owner-fusion.independent-robdd-source-review.v1",
status:"PASS_COMPLETE_SOURCE_ALL128_BITS_ORDERED18_EFFECTS_ALL_EXIT_VALUES",
method:"Independent parser, same-block SSA/type/CFG checks, exact unit replacement, independently implemented reduced ordered binary decision diagram with bit variables0..127, modulo2^64 affine addresses/state, independently implemented concrete interpreter.",
inputs:{relation:hash(input.relation),before_function:hash(old),after_function:hash(now),before_unit:hash(input.before_unit),after_unit:hash(input.after_unit),builder:hash(input.builder),profile:hash(input.profile),producer_proof:hash(input.producer_proof)},
whole_source:{exact_five_edits:true,full_inverse_equal:true,full_unit_replacement_equal:true,only_changed_function:target,only_changed_block:scan,unchanged_other_defined_functions:115,unchanged_other_target_blocks:17,complete_function_headers_equal:254,definitions:116,imports:138,ordered_calls_equal:U.calls,ordered_import_calls_equal:U.importedCalls,before_counts:U.counts,after_counts:V.counts,all14_limits:originalLimits,source_and_unexecuted_gates:caps},
function_type_and_CFG:{entry:P.h.entry,params:P.h.params,results:P.h.results,effects:P.h.effects,blocks:P.blocks.length,before_SSA:P.ssa,after_SSA:Q.ssa,before_assignments:P.assignments,after_assignments:Q.assignments,all_blocks_reachable:true,all_operands_local_bound_and_typed:true,all_call_signatures_checked:true,all_edges_and_returns_checked:true,deleted_SSA_uses:removedUses},
universal_predicate:{domain:"Every one of2^128 ordered read-result bit assignments; alias/correlated reads are included as subsets.",input_variable_order:"load_ordinal*8+least_significant_bit_index",expected_bytes:expectedBytes,expected_hex:hex(expectedBytes),before_root:A.root,after_root:B.root,independent_spec_root:expected,reachable_nonterminal_nodes:predicateGraph.length,reduced_ordered_graph:predicateGraph,BDD_primitive_selftests:selfTests,all128_single_bit_flips_rejected:true},
ordered_effects:{count:18,calls:2,loads:16,events:A.events,exits:A.exits,first_trap_argument:"Both executions encounter identical call/load events with identical inputs in identical order; intervening operations are total. For the same opaque effect transition relation, by induction they have identical store/call state and first exceptional event. No success-only reordering assumption is used.",opaque_results:"Two independent u64 returns; effect state unrestricted. Sixteen read results are independent u8 values. Symbolic proof permits aliases and effectful address calls.",word_model:"u64 and usize are64 bits; every address/index/cursor arithmetic operation is modulo2^64."},
independent_concrete_checks:{comparisons:concreteRows.length,checks:concreteRows,complete_exemplars:concreteExemplars,covers:"Every128 bit flip, all18 first-effect-trap positions both matching/nonmatching,16 truncation positions,15 overlapping-pointer layouts,three wrapping layouts,seven all-state64bit boundary values with both branch outcomes,opaque-call memory writes."},
mutations:{rejected:mutants.length,rows:mutants,producer_outcomes_used_as_oracle:false,producer_witness_inputs_only:true},
limitations:{Python_executed:false,native_executed:false,whole395_VM_executed:false,object_lowering_executed:false,machine_gate_admitted:false,wall_speedup_measured:false,production_default_changed:false,registry_changed:false,original14_relaxed:false,complete_PyTorch_rewrite_claimed:false,scope:"Source transformation gate only. This V8 review does not replace original Python, lowering, linker, machine, runtime registry, native evidence or full PyTorch qualification. It preserves the original14 limits; machine-dependent rows are explicitly unexecuted."}
};
}
