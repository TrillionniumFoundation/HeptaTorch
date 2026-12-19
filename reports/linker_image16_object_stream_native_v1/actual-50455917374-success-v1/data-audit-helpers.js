function createStreamedGateActualDataHelpers(identity,need,same) {
"use strict";
function sourceCorpus(){
 const targets=[];for(let i=0;i<12;i++)for(let j=0;j<3;j++)targets.push("worker_"+i+"_"+j);targets.push("worker_tail");
 function leaf(wrong){const param=wrong?"u16":"u8",body=wrong?'  answer:u8 = const() {"value":0}\n':'  one:u8 = const() {"value":1}\n  answer:u8 = int.add.wrap(x,one)\n';return "hia-asm.v1 hepta.hia.program.v8 stream_capacity_leaf\nexports(capacity_leaf)\nfn capacity_leaf(x:"+param+") -> (u8) effects() entry(b0)\nblock b0(x:"+param+")\n"+body+"  ret(answer)\nend\n";}
 function chain(name,count){need(count>=1&&count<=900,"original chain bound "+name);const rows=["fn "+name+"(x:u8) -> (u8) effects() entry(b0)","block b0(x:u8)"];let prev="x";for(let i=0;i<count;i++){const next="v"+i;rows.push("  "+next+':u8 = call('+prev+') {"function":"capacity_leaf"}');prev=next;}rows.push("  ret("+prev+")","end");return rows.join("\n")+"\n";}
 function worker(index,count){const names=count===undefined?[0,1,2].map(j=>"worker_"+index+"_"+j):["worker_tail"];return "hia-asm.v1 hepta.hia.program.v8 stream_capacity_"+index+"\nexports("+names.join(",")+")\nfn capacity_leaf(x:u8) -> (u8) effects() external()\n"+names.map(n=>chain(n,count===undefined?900:count)).join("");}
 const rows=["hia-asm.v1 hepta.hia.program.v8 stream_capacity_entry","exports(step,close)",...targets.map(n=>"fn "+n+"(x:u8) -> (u8) effects() external()"),"fn step(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)","block b0(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf)",'  z:usize = const() {"value":0}',"  value:u8 = buffer.load(s,z)"];
 let prev="value";for(let i=0;i<targets.length;i++){const next="v"+i;rows.push("  "+next+':u8 = call('+prev+') {"function":"'+targets[i]+'"}');prev=next;}
 rows.push('  zero:u8 = const() {"value":0}',"  _ = buffer.fill(o,zero)","  _ = buffer.store(o,z,"+prev+")",'  size:u32 = const() {"value":32}',"  ret(state,size)","end","fn close(state:buffer) -> () effects(alloc,trap) entry(b0)","block b0(state:buffer)","  _ = owner.drop(state)","  ret()","end");
 const out={entry:rows.join("\n")+"\n",leaf:leaf(false),"wrong-abi-leaf":leaf(true)};
 for(let i=0;i<12;i++)out["worker-"+i]=worker(i);
 for(const count of [32767,32768,32769])out["tail-"+count]=worker("tail",count-12*3*900-targets.length);
 return out;
}
function parseSource(raw){
 const lines=raw.split("\n"),defs=[],calls=[],imports=[];let current=null;
 for(const line of lines){
  if(line.startsWith("fn ")){const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(line);need(!!m,"complete original fixture function header");current={name:m[1],header:line,imported:line.endsWith("external()"),calls:[]};defs.push(current);if(current.imported){imports.push(current.name);current=null;}}
  else if(current){for(const m of line.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)){calls.push(m[1]);current.calls.push(m[1]);}if(line==="end")current=null;}
 }
 const metrics={functions:defs.length,imports:imports.slice().sort(),blocks:lines.filter(x=>x.startsWith("block ")).length,
  assignment_instructions:lines.filter(x=>x.startsWith("  ")&&x.includes(" = ")).length,
  terminators:lines.filter(x=>/^  (?:ret\(|jump |branch )/.test(x)).length,all_call_sites:calls.length,
  external_call_sites:calls.filter(x=>imports.includes(x)).length};
 metrics.conservative_instructions=metrics.assignment_instructions+metrics.terminators;
 const exports=/^exports\(([^)]*)\)$/m.exec(raw);
 need(!!exports&&new Set(defs.map(x=>x.name)).size===defs.length,"full fixture declarations unique");
 return {metrics,defs,calls,exportNames:exports[1].split(",")};
}
function checkObject(name,raw,proof){
 const parsed=parseSource(raw),m=parsed.metrics,s=proof.complete_original_stack_and_call_inspection;
 same(proof.source,identity(raw),"independent full source reconstruction "+name);
 same(proof.source_metrics,m,"independent every source metric "+name);
 need(m.functions<=65&&m.blocks<=1000&&m.conservative_instructions<=3600&&identity(raw).bytes<=1048576,"original packing gates "+name);
 need(m.functions<=256&&m.blocks<=2560&&m.assignment_instructions<=8192&&proof.object.bytes<=1048576,"original compiler and object hard gates "+name);
 need(s.source_sha256===proof.source.sha256&&s.object_sha256===proof.object.sha256&&s.function_count===m.functions&&s.records.length===m.functions,"whole stack report identities "+name);
 need(s.row_bytes===Math.ceil(m.functions/8)&&s.metadata_bytes===64+256*m.functions&&s.stack_bytes===Math.ceil((64+64*m.functions+m.functions*s.row_bytes)/8)*8,"exact compiler stack metadata dimensions "+name);
 const ids=Object.fromEntries(parsed.defs.map((d,i)=>[d.name,i])),ex={},im={},ranges=[];
 for(let i=0;i<parsed.defs.length;i++){
  const d=parsed.defs[i],r=s.records[i];
  need(r.ordinal===i&&r.name===d.name&&r.imported===d.imported&&r.stack_record_offset===s.stack_at+64+64*i,"every original function stack record "+name+"/"+i);
  const targets=[...new Set(d.calls.filter(x=>x!==d.name).map(x=>ids[x]))].sort((a,b)=>a-b);
  need(targets.every(Number.isSafeInteger),"all complete fixture call targets resolved "+name+"/"+i);
  same(r.calls_from_source,targets,"independent actual call graph "+name+"/"+i);
  if(d.imported){im[d.name]=i;need(r.offset===0&&r.size===0&&r.decoded_frame===0&&r.symbol>0,"import stack zeros "+name+"/"+i);}
  else {need(Number.isSafeInteger(r.offset)&&r.offset>=0&&Number.isSafeInteger(r.size)&&r.size>0&&Number.isSafeInteger(r.decoded_frame)&&r.decoded_frame>=608&&r.decoded_frame%16===0,"reported actual defined frame shape "+name+"/"+i);ranges.push([r.offset,r.offset+r.size]);if(parsed.exportNames.includes(d.name))ex[d.name]=i;}
 }
 same(s.imports,im,"all original import ordinals "+name);same(s.exports,ex,"all original export ordinals "+name);
 ranges.sort((a,b)=>a[0]-b[0]);need(ranges.every((r,i)=>!i||r[0]>=ranges[i-1][1]),"actual function code ranges nonoverlap "+name);
 const wanted={};for(const callee of parsed.calls)if(m.imports.includes(callee))wanted[callee]=(wanted[callee]||0)+1;
 const observed={};let everyRelocation=true;
 for(const r of proof.complete_external_relocations){
  everyRelocation=everyRelocation&&(r.type===4&&r.addend===-4&&r.width===4&&Number.isSafeInteger(r.offset)&&r.offset>=1&&m.imports.includes(r.name)
    &&r.symbol===s.records[im[r.name]].symbol&&ranges.some(([a,b])=>r.offset-1>=a&&r.offset+4<=b));
  observed[r.name]=(observed[r.name]||0)+1;
 }
 need(everyRelocation,"all complete original relocation values "+name);
 same(observed,wanted,"every external source call multiplicity equals actual relocation rows "+name);
 need(proof.complete_external_relocations.length===m.external_call_sites&&m.external_call_sites<=8192,"full relocation/source census "+name);
 return parsed;
}
function longest(units){
 const exports=new Map(),edges=new Map(),weights=new Map(),parents=new Map();
 units.forEach((u,o)=>{for(const[n,i]of Object.entries(u.exports)){need(!exports.has(n),"unique actual provider "+n);exports.set(n,o+":"+i);}});
 units.forEach((u,o)=>u.records.forEach((r,i)=>{const key=o+":"+i;const targets=r.imported?[exports.get(r.name)]:r.calls_from_source.map(j=>o+":"+j);need(targets.every(x=>typeof x==="string"),"original stack all imports bound "+key);edges.set(key,new Set(targets));weights.set(key,r.imported?0:r.decoded_frame+16);for(const t of targets){if(!parents.has(t))parents.set(t,new Set());parents.get(t).add(key);}}));
 const pending=new Map([...edges].map(([k,v])=>[k,v.size])),ready=[...pending].filter(([,v])=>v===0).map(([k])=>k),result=new Map();
 for(let at=0;at<ready.length;at++){const k=ready[at],targets=edges.get(k);result.set(k,weights.get(k)+Math.max(0,...[...targets].map(x=>result.get(x))));for(const parent of parents.get(k)||[]){pending.set(parent,pending.get(parent)-1);if(pending.get(parent)===0)ready.push(parent);}}
 need(result.size===edges.size,"actual entire module-resolved function graph acyclic");
 const maximum=Math.max(...result.values()),per={};for(let o=0;o<units.length;o++)for(let i=0;i<units[o].records.length;i++)per[o+":"+i]=result.get(o+":"+i);
 return {maximum_path_bytes:maximum,reserved_helper_and_startup_bytes:4096,required_stack_bytes:maximum+4096,
 sum_all_frames_bytes:units.reduce((n,u)=>n+u.records.filter(r=>!r.imported).reduce((x,r)=>x+r.decoded_frame+16,0),0),per_function_path_bytes:per};
}
function wire(reply,additions=0){const bytes=new Uint8Array(reply?96:34),magic=reply?"HTOWNS01":"HTOWNR01",size=reply?32:1,stride=16+size;for(let n=0;n<2;n++){const at=n*stride;for(let j=0;j<8;j++)bytes[at+j]=magic.charCodeAt(j);bytes[at+8]=size;bytes[at+16]=([0x5a,0xa3][n]+(reply?additions:0))&255;}return bytes;}
return{sourceCorpus,parseSource,checkObject,longest,wire};
}
