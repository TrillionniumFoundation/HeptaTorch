"use strict";
function createStateCopySourceTools(U) {
 const HEAD=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\([^)]*\)|external\(\))\n/;
 function need(ok,m){if(!ok)throw Error(m);}
 function identity(raw){return U.identity(raw);}
 function parse(raw,unit=true){
  need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw),"ASCII source");
  const first=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z_0-9]*)\n/.exec(raw);need(first,"source header");
  let at=first[0].length,exports=[];if(raw.startsWith("exports(",at)){const end=raw.indexOf(")\n",at);need(end>at,"exports close");exports=raw.slice(at+8,end).split(",");at=end+2;}
  need(!!exports.length===unit&&new Set(exports).size===exports.length,"unit export envelope");
  const rows=[],seen=new Set();let blocks=0,instructions=0,calls=0,firstBody=null;
  while(at<raw.length){const h=HEAD.exec(raw.slice(at));need(h,"complete function header at "+at);const name=h[1];need(!seen.has(name),"duplicate function "+name);seen.add(name);
   const abi={parameters:h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],results:h[3]?h[3].split(","):[],effects:h[4]?h[4].split(",").sort():[]};
   need(abi.parameters.length<=16&&abi.results.length<=3,"ABI bounds");
   if(h[5]==="external()"){rows.push({name,header:h[0],ABI:abi,external:true});at+=h[0].length;continue;}
   if(firstBody===null)firstBody=at;const end=raw.indexOf("\nend\n",at);need(end>=at,"body end");const body=raw.slice(at,end+5);
   const bs=[...body.matchAll(/^block [^(]+\(([^)]*)\)$/gm)];need(bs.length>0&&bs.length<=256&&bs.every(x=>!x[1]||x[1].split(",").length<=16),"block bounds "+name);
   const cs=[...body.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1]);need(cs.length===(body.match(/ = call\(/g)||[]).length,"all calls "+name);
   const ins=(body.match(/ = /g)||[]).length;blocks+=bs.length;instructions+=ins;calls+=cs.length;
   rows.push({name,header:h[0],ABI:abi,external:false,offset:at,end:end+5,identity:identity(body),blocks:bs.length,instructions:ins,calls:cs});at=end+5;
  }
  need(exports.every(n=>rows.some(r=>r.name===n&&!r.external)),"export body present");
  const local=new Set(rows.filter(r=>!r.external).map(r=>r.name));let externalCalls=0;
  for(const row of rows.filter(r=>!r.external)){need(row.calls.every(n=>seen.has(n))||!unit,"call declaration "+row.name);externalCalls+=row.calls.filter(n=>!local.has(n)).length;}
  if(unit)need(raw.length<=1048576&&rows.length<=256&&blocks<=2560&&instructions<=8192,"original unit caps");
  return{name:first[1],identity:identity(raw),exports,rows,blocks,instructions,calls,external_calls:externalCalls,first_body_offset:firstBody};
 }
 function body(raw,row){need(!row.external,"implementation, not external");return raw.slice(row.offset,row.end);}
 function composeUnit(oldRaw,kernels,router,providerUnits){
  const old=parse(oldRaw),k=parse("hia-asm.v1 hepta.hia.program.v8 authored\n"+kernels,false),r=parse("hia-asm.v1 hepta.hia.program.v8 router\n"+router,false);
  need(old.name==="main_callforward_3908_v1_60"&&k.rows.length===8&&r.rows.length===1&&r.rows[0].name==="command","exact composition roots");
  const cmd=old.rows.find(r=>r.name==="command"),oldCmd=body(oldRaw,cmd),alias="state_copy60200_previous_command",previous=oldCmd.replace("fn command(","fn "+alias+"(");
  const names=k.rows.map(r=>r.name);need(!old.rows.some(r=>names.includes(r.name)||r.name===alias),"new names absent");need(previous.replace("fn "+alias+"(","fn command(")===oldCmd,"old router inverse");
  const oldExports="exports("+old.exports.join(",")+")\n",newExports="exports("+[...old.exports,...names,alias].join(",")+")\n";
  let out=oldRaw.replace(oldCmd,router).replace(oldExports,newExports)+kernels+previous;
  const local=new Set([...old.rows.filter(r=>!r.external).map(r=>r.name),...names,alias]),allCalls=[...out.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
  const imported=new Set(old.rows.filter(r=>r.external).map(r=>r.name));
  const needed=[...new Set(allCalls)].filter(n=>!local.has(n)&&!imported.has(n)).sort();
  const ps={};for(const raw of providerUnits){const p=parse(raw);for(const n of p.exports){const row=p.rows.find(r=>r.name===n&&!r.external);need(!ps[n],"unique provider");ps[n]={row,unit:p.name,unit_identity:p.identity,complete_body:body(raw,row)};}}
  const newImports=needed.map(n=>{need(ps[n],"exact new provider "+n);return ps[n].row.header.replace(/entry\([^)]*\)\n$/,"external()\n");}).join("");
  const oldFirst=body(oldRaw,old.rows.find(r=>!r.external)),at=out.indexOf(oldFirst);need(at>0&&out.indexOf(oldFirst,at+1)<0,"whole first body anchor");
  out=out.slice(0,at)+newImports+out.slice(at);
  let back=out;const suffix=kernels+previous;need(back.endsWith(suffix),"complete suffix");back=back.slice(0,-suffix.length);if(newImports)back=back.replace(newImports,"");back=back.replace(newExports,oldExports).replace(router,oldCmd);need(back===oldRaw,"whole unit inverse");
  const after=parse(out);need(after.rows.filter(r=>!r.external).length<=65&&after.blocks<=1000&&after.instructions<=3600,"original packing caps");
  for(const row of old.rows.filter(r=>!r.external&&r.name!=="command")){const next=after.rows.find(r=>r.name===row.name);need(next&&body(out,next)===body(oldRaw,row),"original body preserved "+row.name);}
  const derivation={schema:"heptatorch.state-copy60200.unit-derivation.v1",before:oldRaw,after:out,old_command:oldCmd,previous_command:previous,router,kernels,old_exports:oldExports,new_exports:newExports,added_import_declarations:newImports,complete_new_import_provider_bodies:Object.fromEntries(needed.map(n=>[n,ps[n]])),complete_inverse:true,old_identity:identity(oldRaw),new_identity:identity(out)};
  return{unit:out,parsed:after,derivation};
 }
 function graph(allParsed) {
  need(allParsed.length===64,"64 units");const providers={},deps={},defs=[],summary=[];let total=0,external=0;
  for(const p of allParsed){for(const n of p.exports){need(!providers[n],"unique global provider "+n);providers[n]={unit:p.name,ABI:p.rows.find(r=>r.name===n&&!r.external).ABI};}}
  for(const p of allParsed){const ds=new Set();for(const r of p.rows.filter(r=>r.external)){const v=providers[r.name];need(v&&v.unit!==p.name&&JSON.stringify(v.ABI)===JSON.stringify(r.ABI),"whole external ABI "+p.name+"/"+r.name);ds.add(v.unit);}
   if(p.name!=="rng03"&&p.name!=="owners"){need(p.exports.length===p.rows.filter(r=>!r.external).length,"every core function exported");for(const r of p.rows.filter(r=>!r.external)){need(!defs.some(x=>x.name===r.name),"unique core definition");defs.push({name:r.name,identity:r.identity,ABI:r.ABI,unit:p.name});}}
   deps[p.name]=[...ds].sort();total+=p.calls;external+=p.external_calls;summary.push({name:p.name,identity:p.identity,functions:p.rows.filter(r=>!r.external).length,signatures:p.rows.length,blocks:p.blocks,instructions:p.instructions,calls:p.calls,external_calls:p.external_calls});
  }
  const done=new Set();while(done.size<allParsed.length){const ready=Object.keys(deps).filter(n=>!done.has(n)&&deps[n].every(d=>done.has(d)));need(ready.length>0,"unchanged acyclic module import gate");ready.forEach(n=>done.add(n));}
  need(external<32768,"strict external calls <32768");
  return{schema:"heptatorch.state-copy60200.complete-unit-graph.v1",status:"PASS_SOURCE_ONLY",all_calls:total,external_calls:external,strict_limit:32768,complete_core_definitions:defs,complete_module_dependencies:deps,complete_units:summary,native_executed:false};
 }
 return{parse,body,composeUnit,graph};
}
