function buildFmaRelocation(input,bodies,H){
 const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function parse(raw,pin){
  need(same(H.identity(raw),id(pin)),"whole original "+pin.name);
  const lines=raw.split("\n"),match=lines[1].match(/^exports\((.*)\)$/);need(!!match,"exports row "+pin.name);
  const defs=[...raw.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]* entry\([^\n]*\)\n/gm)].map(m=>{const end=raw.indexOf("\nend\n",m.index);need(end>=0,"complete function "+m[1]);return {name:m[1],body:raw.slice(m.index,end+5),start:m.index,end:end+5};});
  need(defs.length>0,"definition population "+pin.name);for(let i=1;i<defs.length;i++)need(defs[i-1].end===defs[i].start,"contiguous whole functions "+defs[i].name);
  need(defs.at(-1).end===raw.length,"complete terminal unit "+pin.name);
  const prefix=raw.slice(0,defs[0].start),external=prefix.split("\n").slice(2).filter(Boolean),headers=new Map();
  for(const line of external){const m=line.match(/^fn ([A-Za-z_]\w*)\([^\n]* external\(\)$/);need(!!m&&!headers.has(m[1]),"one original external declaration");headers.set(m[1],line);}
  const exports=match[1].split(",");need(new Set(exports).size===exports.length&&exports.every(n=>defs.some(f=>f.name===n)),"all exports name original definitions");
  const rebuilt=lines[0]+"\n"+"exports("+exports.join(",")+")\n"+external.map(l=>l+"\n").join("")+defs.map(f=>f.body).join("");
  need(rebuilt===raw,"complete original unit reconstruction "+pin.name);
  return {name:pin.name,magic:lines[0],exports,headers,defs};
 }
 const from=parse(bodies.from,input.from),to=parse(bodies.to,input.to),name=input.move.name;
 const selected=from.defs.filter(f=>f.name===name);need(selected.length===1&&!to.defs.some(f=>f.name===name),"unique global whole-function move");
 const moved=selected[0];need(same(H.identity(moved.body),id(input.move.identity)),"exact original numerical body");
 need(from.exports.includes(name)&&!to.exports.includes(name),"original global provider and destination");
 function calls(defs){return defs.flatMap(f=>[...f.body.matchAll(/=\s*call\([^\n]*\)\s+\{[^\n]*?"function":"([A-Za-z_]\w*)"[^\n]*\}/g)].map(m=>m[1]));}
 const beforeCalls={from:calls(from.defs),to:calls(to.defs)};
 const movedCalls=calls([moved]),provider=new Map(input.move.callee_providers.map(x=>[x.name,x.unit]));
 for(const n of movedCalls){need(provider.has(n),"bound original callee "+n);if(to.defs.some(f=>f.name===n))need(provider.get(n)===to.name,"no destination name shadowing "+n);else need(input.global_exports.some(e=>e.name===n&&e.unit===provider.get(n)),"same global callee provider "+n);}
 const afterDefs={from:from.defs.filter(f=>f.name!==name),to:[...to.defs,moved]};
 const allHeaders=new Map([...from.headers,...to.headers]);for(const unit of[from,to])for(const f of unit.defs)if(!allHeaders.has(f.name))allHeaders.set(f.name,f.body.split("\n")[0].replace(/ entry\([^\n]*\)$/," external()"));
 const out={};for(const side of["from","to"]){const old=side==="from"?from:to,defs=afterDefs[side],own=new Set(defs.map(f=>f.name)),used=calls(defs),ext=[...new Set(used.filter(n=>!own.has(n)))].sort();
  const headers=ext.map(n=>{const h=old.headers.get(n)||allHeaders.get(n);need(!!h,"exact direct provider header "+n);return h;}).sort();
  const exports=side==="from"?old.exports.filter(n=>n!==name):[...old.exports,name];
  const raw=old.magic+"\n"+"exports("+exports.join(",")+")\n"+headers.map(l=>l+"\n").join("")+defs.map(f=>f.body).join("");
  const metrics={definitions:defs.length,signatures:defs.length+headers.length,blocks:defs.reduce((n,f)=>n+(f.body.match(/^block /gm)||[]).length,0),instructions:defs.reduce((n,f)=>n+f.body.split("\n").filter(l=>/^  [A-Za-z_]\w*:/.test(l)).length,0),calls:used.length,external_calls:used.filter(n=>!own.has(n)).length};
  need(metrics.signatures<=256&&metrics.blocks<=2560&&metrics.instructions<=8192,"original compiler limits "+side);
  out[side]={identity:H.identity(raw),complete_raw:raw,exports,external_headers:headers,metrics,whole_unchanged_functions:defs.length};
 }
 const oldExternal=beforeCalls.from.filter(n=>!from.defs.some(f=>f.name===n)).length+beforeCalls.to.filter(n=>!to.defs.some(f=>f.name===n)).length;
 const newExternal=out.from.metrics.external_calls+out.to.metrics.external_calls;
 need(oldExternal-newExternal===607,"609 incoming calls local minus two formerly local outgoing calls");
 need(out.from.metrics.calls+out.to.metrics.calls===beforeCalls.from.length+beforeCalls.to.length,"all call instructions unchanged");
 need(afterDefs.from.length+afterDefs.to.length===from.defs.length+to.defs.length,"all definitions preserved");
 for(const old of[from,to])for(const f of old.defs){const a=[...afterDefs.from,...afterDefs.to].filter(x=>x.name===f.name);need(a.length===1&&a[0].body===f.body,"unchanged complete numerical function "+f.name);}
 need(out.from.metrics.signatures===249&&out.to.metrics.signatures===168,"separate actual signature census");
 return {schema:"heptatorch.f64-fma-relocation-source.v1",status:"FINITE_SOURCE_ONLY_NOT_FULL_GRAPH_OR_NATIVE",checks:checks.length,complete_checks:checks,move:{name,from_unit:from.name,to_unit:to.name,body_identity:H.identity(moved.body),ABI:input.move.ABI},source_input:input.source_contract,delta:{all_calls:0,definitions:0,exports:0,external_calls:-607},predicted_main_external:input.before_main_external-607,predicted_probe_external:input.before_probe_external-607,strict_limit:32768,candidate_units:out,actual_complete_graph_executed:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}
