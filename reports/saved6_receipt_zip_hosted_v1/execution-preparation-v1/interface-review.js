function reviewSaved6HostedExecutionInterfaces(I,U) {
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});},same=(a,b)=>JSON.stringify([...a].sort())===JSON.stringify([...b].sort());
 function kwargs(raw,mark){
  const start=raw.indexOf(mark);need(start>=0&&raw.indexOf(mark,start+1)<0,"unique exact producer expression "+mark);
  let at=start+mark.length,depth=1,quote=null,escaped=false,want=true;const result=[];
  while(at<raw.length&&depth>0){
   const ch=raw[at];
   if(quote){if(escaped)escaped=false;else if(ch==="\\")escaped=true;else if(ch===quote)quote=null;at++;continue;}
   if(ch==="'"||ch==='"'){quote=ch;at++;continue;}
   if(depth===1&&want){if(/\s/.test(ch)){at++;continue;}const m=/^([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)/.exec(raw.slice(at));need(!!m,"complete producer keyword in "+mark);result.push(m[1]);at+=m[0].length;want=false;continue;}
   if("([{".includes(ch))depth++;else if(")]}".includes(ch))depth--;else if(ch===","&&depth===1)want=true;
   at++;
  }
  need(depth===0&&quote===null,"complete balanced original keyword expression "+mark);return result;
 }
 function arr(raw,mark){const at=raw.indexOf(mark);need(at>=0&&raw.indexOf(mark,at+1)<0,"unique host field set "+mark);const first=raw.indexOf("[",at),last=raw.indexOf("]",first);return JSON.parse(raw.slice(first,last+1));}
 const P=I.packet,C=I.codes;
 need(P.actual.index_origin===null&&P.actual.relay_admission===null,"actual index/context explicitly absent from source preparation");
 need(Object.keys(C).length===11&&JSON.stringify(Object.keys(C))===JSON.stringify(Object.keys(P.dependencies)),"eleven exact runtime dependencies");
 for(const [key,raw]of Object.entries(C)){const pin=P.dependencies[key],fact=U.identity(raw);need(fact.bytes===pin.bytes&&fact.sha256===pin.sha256,"complete runtime source/immutable pin "+key);}
 need(same(kwargs(I.relay_driver,"index=dict("),arr(C.intake,"required=")),"all original index keys agree with host strict schema");
 need(same(kwargs(I.relay_driver,"receipts.append(dict("),arr(C.intake,"fields(window,")),"all original window keys agree with host strict schema");
 need(same(kwargs(I.relay_driver,"parts.append(dict("),arr(C.intake,'fields(row,["index"')),"all original binary part keys agree with host schema");
 need(same(kwargs(I.relay_driver.slice(I.relay_driver.indexOf("def prepare_payload("),I.relay_driver.indexOf("def git_json(")),"return dict("),arr(C.intake,'fields(row,["name"')),"all original payload keys agree with host schema");
 const expectedParts=["index","start","end","member","identity","compressed_identity","chunk_count","encoded_characters"],writer=JSON.parse(C.writer);
 need(same(kwargs(writer.complete_driver,"parts.append(dict("),expectedParts),"all original export part fields retained");
 const names=[];for(let w=0;w<2;w++){for(const m of ["complete-ZIP-structure.json","original-inventory.json","original-inventory-root.json","original-result.json"])names.push("window-"+w+"/"+m);for(let p=0;p<Math.ceil([9209235,7706927][w]/675000);p++)names.push("window-"+w+"/zip-part-"+String(p).padStart(4,"0")+".b64");}
 names.push("relay-metadata/source-admission.json","relay-metadata/complete-official-custody.json");for(const p of ["before","after"])for(const n of ["run","jobs","artifacts"])names.push("relay-metadata/official/"+p+"/"+n+".json");
 need(names.length===42&&names.filter(n=>n.endsWith(".b64")).length===26&&new Set(names).size===42,"exact source-derived42 payloads and26 raw ZIP parts");
 const factory=x=>new Function("return ("+x+");")(),UTF8=new Function(C.utf8+"\nreturn createStrictUtf8;")()(),parse=new Function(C.strict_json)(),codec=factory(C.codec)(),Git=factory(C.git_identity)(UTF8),core=factory(C.zip_reader);
 need(typeof core(codec,UTF8,U).inspect==="function"&&typeof core(codec,UTF8,U).member==="function","exact unchanged ZIP reader API");
 need(typeof factory(C.intake)(codec,UTF8,parse,Git,U).receive==="function","exact intake dependency ABI");
 need(typeof factory(C.pair_decoder)(core,codec,UTF8,U).receive==="function","exact full pair decode dependency ABI");
 need(typeof factory(C.original_bindings)(codec,UTF8,parse,U).prepare==="function","exact original inventory binding ABI");
 need(typeof factory(I.entry)==="function","whole final hosted execution wrapper syntax");
 for(const [text,label]of [
  ["const received=await intake.receive(","whole Git intake precedes archive decode"],
  ["const binding=bindingsFactory.prepare(","complete original inventories bind raw member observer"],
  ["binding.onMember(receipt,bytes);","every original raw member sent to original binding verifier"],
  ["binding.finish(decoded,received.zip_bytes)","complete original raw headers and EOF crosscheck after all decoded members"],
  ["if(onMember)await onMember(receipt,bytes)","optional caller receives complete bytes, not selected projections"]
 ])need(I.entry.includes(text),label);
 need(!/\b(?:fetch|require|importScripts|exec|extractall)\s*\(/.test(C.intake+C.pair_decoder+C.original_bindings),"receiving data never executes archive code or uses filesystem/network calls");
 return{schema:"heptatorch.saved6-fixed-receipt-host.finite-execution-interface-review.v1",status:"PASS_SOURCE_INTERFACE_ONLY_ACTUAL_PENDING",checks:checks.length,complete_checks:checks,complete_expected_payload_names:names,actual_index_received:false,actual_ZIP_received:false,actual_members_decoded:0,Python_executed:false,native_executed:false,qualification:"HOLD"};
}
