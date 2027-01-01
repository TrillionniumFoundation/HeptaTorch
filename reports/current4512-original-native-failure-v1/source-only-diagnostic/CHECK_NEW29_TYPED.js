"use strict";
function checkNativeUnitNewFunctions(inputs,derived,metadata,abiTexts) {
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b,m)=>need(a===b,m);
 function once(s,a,b,m){need(s.split(a).length===2,m+" uniqueness");return s.replace(a,b);}
 const names=derived.names,old=Object.fromEntries(Object.entries(inputs.original_functions).map(([n,r])=>[n,r.source]));
 const split=s=>s?s.split(","):[];
 const params=s=>split(s).map(v=>{const m=/^([A-Za-z_]\w*):(mutbuf|readbuf|buf|buffer|usize|u64|u32|u16|u8|bool)$/.exec(v);need(m,"typed parameter "+v);return{name:m[1],type:m[2]};});
 function header(line){const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\((\w+)\)|external\(\))$/.exec(line);need(m,"function header");return{name:m[1],params:params(m[2]),results:split(m[3]),entry:m[6]||null};}
 function parse(text){
  need(text.endsWith("end\n"),"complete function terminator");
  const lines=text.split("\n"),f=header(lines[0]);need(f.entry,"defined function");
  f.blocks=[];let b=null;
  for(let i=1;i<lines.length-2;i++){
   const line=lines[i],bm=/^block (\w+)\(([^)]*)\)$/.exec(line);
   if(bm){b={name:bm[1],params:params(bm[2]),assigns:[],term:null};f.blocks.push(b);continue;}
   need(b&&!b.term,"instruction location");
   const am=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
   if(am){b.assigns.push({name:am[1],type:am[2],op:am[3],args:split(am[4]),attrs:am[5]?JSON.parse(am[5]):{},text:line});continue;}
   let tm=/^  jump (\w+)\(([^)]*)\)$/.exec(line);
   if(tm){b.term={op:"jump",edges:[{label:tm[1],args:split(tm[2])}],text:line};continue;}
   tm=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
   if(tm){b.term={op:"branch",condition:tm[1],edges:[{label:tm[2],args:split(tm[3])},{label:tm[4],args:split(tm[5])}],text:line};continue;}
   tm=/^  ret\(([^)]*)\)$/.exec(line);
   if(tm){b.term={op:"ret",args:split(tm[1]),edges:[],text:line};continue;}
   throw Error("unsupported complete instruction: "+line);
  }
  need(f.blocks.length>0&&new Set(f.blocks.map(b=>b.name)).size===f.blocks.length,"distinct blocks");return f;
 }
 const abis={};
 function addABI(text){for(const line of text.split("\n"))if(line.startsWith("fn ")){
  const h=header(line),sig=JSON.stringify([h.params.map(p=>p.type),h.results]);
  if(abis[h.name])same(abis[h.name].sig,sig,"whole input ABI agreement "+h.name);else abis[h.name]={...h,sig};
 }}
 abiTexts.forEach(addABI);
 [...Object.values(derived.functions),...Object.values(derived.callers),...Object.values(metadata.functions).map(r=>r.source)].forEach(addABI);
 const scalar=new Set(["u64","u32","u16","u8","usize"]);
 function typecheck(f){
  need(f.params.length<=16&&f.results.length<=3,"original function ABI limits "+f.name);
  need(f.blocks.length<=256,"original per-function block limit "+f.name);
  const map=Object.fromEntries(f.blocks.map(b=>[b.name,b]));need(map[f.entry],"entry exists "+f.name);
  same(JSON.stringify(map[f.entry].params.map(p=>p.type)),JSON.stringify(f.params.map(p=>p.type)),"entry ABI "+f.name);
  let assignments=0,maxParams=f.params.length;
  for(const b of f.blocks){
   need(b.params.length<=16&&b.term,"block limit/terminal "+f.name+"/"+b.name);maxParams=Math.max(maxParams,b.params.length);
   const env={};for(const p of b.params){need(!(p.name in env),"unique block params");env[p.name]=p.type;}
   const t=x=>{need(x in env,"bound SSA "+f.name+"/"+b.name+"/"+x);return env[x];};
   for(const a of b.assigns){
    need(!(a.name in env),"unique SSA "+f.name+"/"+b.name+"/"+a.name);
    const ts=a.args.map(t),op=a.op;
    if(op==="call"){const h=abis[a.attrs.function];need(h,"complete call ABI "+a.attrs.function);same(JSON.stringify(ts),JSON.stringify(h.params.map(p=>p.type)),"call arguments "+f.name+"/"+a.attrs.function);same(JSON.stringify([a.type]),JSON.stringify(h.results),"call results");}
    else if(op==="const"){need(a.args.length===0&&("value" in a.attrs)&&(scalar.has(a.type)||a.type==="bool"),"constant type");}
    else if(op.startsWith("compare.")){need(["compare.lt","compare.le","compare.eq","compare.ne","compare.ge","compare.gt"].includes(op)&&ts.length===2&&ts[0]===ts[1]&&a.type==="bool","comparison type");}
    else if(op.startsWith("bool.")){need(["bool.and","bool.or"].includes(op)&&ts.length===2&&ts.every(x=>x==="bool")&&a.type==="bool","boolean type");}
    else if(op.startsWith("bit.")){need(["bit.and","bit.or","bit.xor"].includes(op)&&ts.length===2&&ts.every(x=>x===a.type)&&scalar.has(a.type),"bit type");}
    else if(op==="select"){need(ts.length===3&&ts[0]==="bool"&&ts[1]===a.type&&ts[2]===a.type,"select type");}
    else if(op==="int.cast"){need(ts.length===1&&scalar.has(ts[0])&&scalar.has(a.type)&&a.attrs.mode==="wrap","cast type");}
    else if(op.startsWith("int.")){need(["int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.shr.checked","int.shl.checked"].includes(op)&&ts.length===2&&ts.every(x=>x===a.type)&&scalar.has(a.type),"integer type "+op);}
    else if(op==="buffer.len"){need(ts.length===1&&["mutbuf","readbuf","buf","buffer"].includes(ts[0])&&a.type==="usize","length type");}
    else if(op==="buffer.load"){need(ts.length===2&&["mutbuf","readbuf","buf","buffer"].includes(ts[0])&&ts[1]==="usize"&&a.type==="u8","load type");}
    else throw Error("unreviewed operation "+op);
    env[a.name]=a.type;assignments++;
   }
   if(b.term.op==="branch")same(t(b.term.condition),"bool","branch bool");
   if(b.term.op==="ret")same(JSON.stringify(b.term.args.map(t)),JSON.stringify(f.results),"return type");
   for(const e of b.term.edges){need(map[e.label],"edge destination "+e.label);same(JSON.stringify(e.args.map(t)),JSON.stringify(map[e.label].params.map(p=>p.type)),"edge ABI "+f.name+"/"+b.name+" to "+e.label);}
  }
  const seen=new Set(),visit=n=>{if(seen.has(n))return;seen.add(n);for(const e of map[n].term.edges)visit(e.label);};visit(f.entry);
  need(seen.size===f.blocks.length,"complete reachable blocks "+f.name);
  return{function:f.name,blocks:f.blocks.length,assignments,max_parameters:maxParams,all_blocks_reachable:true,all_calls_typed:true};
 }
 const rows=[];for(const [name,source]of Object.entries(derived.functions)){try{rows.push({name,status:'PASS',...typecheck(parse(source))});}catch(e){rows.push({name,status:'FAIL',error:String(e)});}}return rows;
}

