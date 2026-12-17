function linkerHoistSourceControls(parentSource, candidateSource) {
"use strict";
const U64=(1n<<64n)-1n;
function need(ok,why){if(!ok)throw Error(why);}
function bodies(s){const r={};for(const m of s.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){need(!(m[1] in r),"duplicate fn");r[m[1]]=m[0];}return r;}
function parse(body){
 const head=body.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\)[^\n]*entry\((\w+)\)\n/);
 need(head,"function header");
 const params=t=>t?t.split(",").map(x=>x.split(":")):[];
 const blocks={}, order=[], defs=new Set(), signatures={};
 for(const m of body.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)){
  need(!blocks[m[1]],"unique block");const ps=params(m[2]);need(ps.length<=16,"16 argument bound");const types={};for(const [v,t] of ps){need(!defs.has(v),"unique global SSA");defs.add(v);types[v]=t;}
  const lines=m[3].trimEnd().split("\n").map(x=>x.trim());need(lines.length>0,"nonempty block");
  const rows=[];let done=false;
  for(const line of lines){
   need(!done,"no instruction after terminator");
   let x;
   if((x=line.match(/^jump (\w+)\(([^)]*)\)$/))){rows.push({op:"jump",target:x[1],args:x[2]?x[2].split(","):[]});done=true;}
   else if((x=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/))){need(types[x[1]]==="bool","boolean branch");rows.push({op:"branch",cond:x[1],yes:[x[2],x[3]?x[3].split(","):[]],no:[x[4],x[5]?x[5].split(","):[]]});done=true;}
   else if((x=line.match(/^ret\(([^)]*)\)$/))){need(types[x[1]]===head[3],"return type");rows.push({op:"ret",arg:x[1]});done=true;}
   else {
    x=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);need(x,"supported SSA instruction: "+line);
    const [_,v,t,op,aa,attr]=x,args=aa?aa.split(","):[];need(!defs.has(v),"unique result SSA");need(args.every(a=>a in types),"every operand locally defined");defs.add(v);
    const attrs=attr?JSON.parse(attr):{};rows.push({op,v,type:t,args,attrs});types[v]=t;
   }
  }
  need(done,"terminated block");blocks[m[1]]={params:ps,rows,types};order.push(m[1]);signatures[m[1]]=ps.map(x=>x[1]);
 }
 need(order.length>0 && blocks[head[4]],"entry present");need(JSON.stringify(blocks[head[4]].params)===JSON.stringify(params(head[2])),"entry signature");
 for(const b of Object.values(blocks))for(const row of b.rows){
  const edges=row.op==="jump"?[[row.target,row.args]]:row.op==="branch"?[row.yes,row.no]:[];
  for(const [target,args] of edges){need(blocks[target],"existing target");need(args.length===signatures[target].length,"target arity");args.forEach((a,i)=>need(b.types[a]===signatures[target][i],"edge type")); }
  if(row.op==="call"){need(row.attrs.function==="f13"&&row.args.length===2,"only fixed original get");need(b.types[row.args[0]]==="mutbuf"&&b.types[row.args[1]]==="u64"&&row.type==="u64","get call signature");}
 }
 return {name:head[1],blocks,entry:head[4],block_count:order.length,max_parameters:Math.max(...Object.values(blocks).map(x=>x.params.length)),source:body};
}
const old=bodies(parentSource),next=bodies(candidateSource);need(Object.keys(old).length===44&&Object.keys(next).length===44,"complete 44 functions");
need(Object.keys(old).every(x=>x in next),"same names");
const changed=Object.keys(old).filter(x=>old[x]!==next[x]);need(JSON.stringify(changed)==='["f8"]',"exactly f8 changed");
need(candidateSource.replace(next.f8,old.f8)===parentSource,"whole source inverse");
need(!/\b(?:buffer.store|buffer.fill_range|call\(.*"function":"(?!f13"))/.test(next.f8),"read only f8");
const original=parse(old.f8),hoisted=parse(next.f8),get=parse(old.f13);
function evaluate(f,args,stats,trace){
 let block=f.blocks[f.entry],values=args;
 while(true){
  if(++stats.steps>30000000)throw Error("step budget");
  const env={};block.params.forEach(([v],i)=>{env[v]=values[i];});
  let jumped=false;
  for(const ins of block.rows){
   if(++stats.steps>30000000)throw Error("step budget");
   const ev=a=>{need(a in env,"runtime SSA operand");return env[a];},a=(ins.args||[]).map(ev);let value;
   if(ins.op==="ret")return ev(ins.arg);
   if(ins.op==="jump"||ins.op==="branch"){
    const edge=ins.op==="jump"?[ins.target,ins.args]:(ev(ins.cond)?ins.yes:ins.no);
    values=edge[1].map(ev);block=f.blocks[edge[0]];jumped=true;break;
   }
   switch(ins.op){
    case "const":value=BigInt(ins.attrs.value);break;
    case "compare.lt":value=a[0]<a[1];break;
    case "compare.eq":value=a[0]===a[1];break;
    case "compare.ne":value=a[0]!==a[1];break;
    case "int.add.wrap":value=(a[0]+a[1])&U64;break;
    case "int.mul.wrap":value=(a[0]*a[1])&U64;break;
    case "int.cast":value=ins.type==="u8"?a[0]&255n:a[0]&U64;break;
    case "int.shl.checked":need(a[1]>=0n&&a[1]<64n,"shift bound");value=(a[0]<<a[1])&U64;break;
    case "bit.or":value=a[0]|a[1];break;
    case "buffer.load":{
      const cap=a[0],at=a[1];
      trace.push(cap.name+":"+at.toString());
      stats.loads[cap.name]++;
      if(at<0n||at>=BigInt(cap.bytes.length))throw Error("bounds:"+cap.name+":"+at.toString());
      value=BigInt(cap.bytes[Number(at)]);break;
    }
    case "call":
      stats.get_calls++;const key=a[1].toString();stats.get_addresses[key]=(stats.get_addresses[key]||0)+1;
      value=evaluate(get,a,stats,trace);break;
    default:throw Error("unknown op "+ins.op);
   }
   env[ins.v]=value;
  }
  need(jumped,"block must transfer");
 }
}
function put(w,at,x){x=BigInt(x);for(let j=0;j<8;j++)w[at+j]=Number((x>>BigInt(j*8))&255n);}
function ascii(s){return [...s].map(c=>c.charCodeAt(0));}
function make(names,query,opt={}){
 const data=[];const rows=[];for(const name of names){rows.push([data.length,name.length]);data.push(...name);}
 const queryAt=opt.queryAt===undefined?data.length:opt.queryAt;if(opt.queryAt===undefined)data.push(...query);
 const w=new Uint8Array(1572864);w.fill(165);w.fill(0,0,256);put(w,24,names.length);
 rows.forEach(([at,len],i)=>{put(w,1310720+i*32,opt.namePointer===undefined?at:opt.namePointer);put(w,1310728+i*32,opt.rowSize===undefined?len:opt.rowSize);});
 return {source:new Uint8Array(data),workspace:w,queryAt:BigInt(queryAt),size:BigInt(opt.size===undefined?query.length:opt.size)};
}
function one(f,fixture){
 const stats={steps:0,loads:{s:0,w:0},get_calls:0,get_addresses:{}},trace=[];let value=null,error=null;
 const w=fixture.workspace.slice();try{value=evaluate(f,[{name:"s",bytes:fixture.source},{name:"w",bytes:w},fixture.queryAt,fixture.size],stats,trace).toString();}catch(e){error=String(e.message);}
 need(w.length===fixture.workspace.length&&w.every((b,i)=>b===fixture.workspace[i]),"entire workspace unchanged");
 return {value,error,stats,trace};
}
const cases=[
 ["empty-table",make([],[])],
 ["zero-size-row-and-unreadable-name",make([[]],[],{namePointer:U64})],
 ["zero-size-misses-nonempty-rows",make([ascii("a"),ascii("bb")],[])],
 ["exact-one",make([ascii("a")],ascii("a"))],
 ["first-byte-miss",make([ascii("abc")],ascii("xbc"))],
 ["last-byte-miss",make([ascii("abcdef")],ascii("abcdeg"))],
 ["prefix-length-mismatch",make([ascii("ab"),ascii("abcd")],ascii("abc"))],
 ["later-row",make([ascii("alpha"),ascii("beta"),ascii("gamma")],ascii("gamma"))],
 ["duplicate-first-row",make([ascii("same"),ascii("same")],ascii("same"))],
 ["binary-name",make([[255,0,128],[255,0,127]],[255,0,127])],
 ["query-first-bounds",make([ascii("valid")],[],{queryAt:5,size:5,namePointer:U64})],
 ["name-bounds-after-query",make([ascii("valid")],ascii("valid"),{namePointer:U64})],
 ["query-later-bounds",make([ascii("same")],ascii("sam"),{size:4})],
 ["long-common-prefix",make(Array.from({length:64},(_,i)=>ascii("p".repeat(63)+String.fromCharCode(32+i))),ascii("p".repeat(63)+String.fromCharCode(95)))],
 ["maximum-8192-last-row",make(Array.from({length:8192},(_,i)=>[i>>8,i&255]),[31,255])],
 ["maximum-8192-undefined",make(Array.from({length:8192},(_,i)=>[i>>8,i&255]),[255,255])]
];
const results=[];
for(const [label,fixture] of cases){
 const a=one(original,fixture),b=one(hoisted,fixture);need(a.value===b.value&&a.error===b.error,label+" exact return/trap");
 need(JSON.stringify(a.trace.filter(x=>x.startsWith("s:")))===JSON.stringify(b.trace.filter(x=>x.startsWith("s:"))),label+" complete immutable-source load sequence");
 need(b.stats.get_addresses["24"]===1,label+" count read exactly once");
 if(label==="zero-size-row-and-unreadable-name")need(a.stats.get_addresses["1310720"]===undefined&&b.stats.get_addresses["1310720"]===undefined,"zero-size no name pointer read");
 if(label==="query-first-bounds")need(a.stats.get_addresses["1310720"]===undefined&&b.stats.get_addresses["1310720"]===undefined,"first query trap before pointer read");
 for(const [address,n] of Object.entries(b.stats.get_addresses))if(Number(address)>=1310720&&((Number(address)-1310720)%32===0))need(n===1,label+" one name pointer read per row");
 results.push({label,value:a.value,error:a.error,original:{steps:a.stats.steps,source_loads:a.stats.loads.s,workspace_loads:a.stats.loads.w,get_calls:a.stats.get_calls},candidate:{steps:b.stats.steps,source_loads:b.stats.loads.s,workspace_loads:b.stats.loads.w,get_calls:b.stats.get_calls},whole_workspace_unchanged:true,complete_source_load_sequence_equal:true});
}
const mutants=[
 ["wrong-count-field",next.f8.replace('v200:u64 = const() {"value":24}','v200:u64 = const() {"value":32}'),"exact-one"],
 ["reverse-first-character-guard",next.f8.replace('v217:bool = compare.eq(v58,v216)','v217:bool = compare.ne(v58,v216)'),"later-row"],
 ["wrong-cached-name-pointer",next.f8.replace('v238:u64 = int.add.wrap(v236,v234)','v238:u64 = int.add.wrap(v230,v234)'),"first-byte-miss"],
 ["zero-size-speculative-name-read",next.f8.replace('  v43:u64 = const() {"value":0}\n','  v43:u64 = const() {"value":0}\n  v999:u64 = call(v32,v36) {"function":"f13"}\n'),"zero-size-row-and-unreadable-name"],
 ["wrong-first-name-row",next.f8.replace('v227:u64 = call(v219,v223)','v227:u64 = call(v219,v224)'),"later-row"]
];
const rejected=[];
for(const [label,raw,test] of mutants){
 need(raw!==next.f8,"actual mutation");
 const f=parse(raw),fixture=cases.find(x=>x[0]===test)[1],a=one(original,fixture),b=one(f,fixture);
 const mismatch=a.value!==b.value||a.error!==b.error||JSON.stringify(a.trace.filter(x=>x.startsWith("s:")))!==JSON.stringify(b.trace.filter(x=>x.startsWith("s:")))||(test==="zero-size-row-and-unreadable-name"&&b.stats.get_addresses["1310720"]!==undefined);
 need(mismatch,"semantic mutation rejected "+label);rejected.push({label,fixture:test,rejected:true,original_value:a.value,candidate_value:b.value,original_error:a.error,candidate_error:b.error});
}
return {schema:"heptatorch.linker-lookup-hoist.source-controls.v1",status:"PASS_SOURCE_INTERPRETER_CONTROLS_ONLY",functions:44,changed_functions:changed,unchanged_complete_functions:43,complete_source_inverse:true,original_cfg:{blocks:original.block_count,max_parameters:original.max_parameters},candidate_cfg:{blocks:hoisted.block_count,max_parameters:hoisted.max_parameters},cases:results,negative_controls:rejected,native_executed:false,performance_measured:false,original_30_second_deadline_changed:false,full_pytorch_rewrite_complete:false};
}

if (typeof module !== "undefined" && module.exports) {
    module.exports = { linkerHoistSourceControls };
    if (require.main === module) {
        const fs = require("node:fs");
        const args = process.argv.slice(2);
        if (args.length !== 3) {
            throw Error("usage: node source_controls.js PARENT.hepta CANDIDATE.hepta REPORT.json");
        }
        const parent = fs.readFileSync(args[0], "ascii");
        const candidate = fs.readFileSync(args[1], "ascii");
        const report = linkerHoistSourceControls(parent, candidate);
        const raw = JSON.stringify(report, null, 2) + "\n";
        fs.writeFileSync(args[2], raw, { flag: "wx" });
        if (fs.readFileSync(args[2], "utf8") !== raw) throw Error("complete report readback");
        process.stdout.write(JSON.stringify({
            status: report.status,
            cases: report.cases.length,
            negative_controls: report.negative_controls.length,
            native_executed: false,
            performance_measured: false
        }) + "\n");
    }
}
