async function replayOwner69WholeSourcesStreaming(closure,bridge,abi,readBlob,identity,utf8,streaming) {
  function need(ok,message){if(!ok)throw Error("Owner69 independent whole-source peer: "+message);}
  function same(a,b){return a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  const old=closure.actual_candidate_source.complete_original_reconstruction_transactions;
  const tx=bridge.complete_whole_source_transactions;
  need(old.length===3&&old[0].kind==="replace"&&old[1].kind==="replace"&&old[2].kind==="append","three fixed original transactions");
  need(tx.length===2&&tx[0].kind==="replace"&&tx[1].kind==="append","two bridge transactions");
  need(old[0].name==="reduce"&&old[1].name==="reduce_axis"&&old[2].name==="f32small3205_row"&&tx[0].name==="rng_command"&&tx[1].name==="owner69_f32_strided_view","exact changed-name population");
  need(tx[0].before===bridge.complete_original_rng_command&&tx[0].after===bridge.complete_derived_rng_command&&tx[1].body===bridge.complete_helper,"whole transaction full text bindings");
  const stages=[closure.actual_parent_source,old[0].output,old[1].output,old[2].output,tx[0].output,tx[1].output].map(x=>({bytes:x.bytes,sha256:x.sha256}));
  need(same(old[0].input,stages[0])&&same(old[1].input,stages[1])&&same(old[2].input,stages[2])&&same(tx[0].input,stages[3])&&same(tx[1].input,stages[4]),"all five complete stage input/output chains");
  need(same(stages[3],closure.actual_candidate_source)&&same(stages[3],bridge.report.parent)&&same(stages[5],bridge.report.source),"whole parent/candidate identities");
  need(old[2].position===stages[2].bytes&&tx[1].position===stages[4].bytes,"append positions exactly original EOF");
  const local=bridge.complete_local_call_edit, rb=tx[0].before, ra=tx[0].after;
  need(rb.slice(local.position,local.position+local.before.length)===local.before&&rb.split(local.before).length===2,"one original complete call occurrence");
  need(rb.replace(local.before,local.after)===ra&&rb.slice(0,local.position)+local.after+rb.slice(local.position+local.before.length)===ra,"global and coordinate call forward");
  need(ra.replace(local.after,local.before)===rb&&ra.slice(0,local.position)+local.before+ra.slice(local.position+local.after.length)===rb,"global and coordinate call inverse");
  need(same(identity(rb),local.original)&&same(identity(ra),local.derived)&&same(identity(tx[1].body),local.helper),"complete call and helper identity");
  const wanted=new Map(), bodyBindings=[];
  function add(name,body,declared,offset,role){
    need(typeof body==="string"&&body.startsWith("fn "+name+"(")&&body.endsWith("\nend\n"),"complete desired function "+name);
    need(same(identity(body),declared),"complete desired body pin "+name);
    if(wanted.has(name))need(wanted.get(name).body===body,"overlapping independently supplied full body "+name);
    else wanted.set(name,{body,identity:declared,offset,roles:[]});
    wanted.get(name).roles.push(role);
    if(offset!==undefined){need(wanted.get(name).offset===undefined||wanted.get(name).offset===offset,"matching declared offset "+name);wanted.get(name).offset=offset;}
  }
  for(const [name,row] of Object.entries(closure.complete_functions)) {
    const calls=[...new Set([...row.complete_source.matchAll(/"function":"(\w+)"/g)].map(m=>m[1]))];
    need(JSON.stringify(calls)===JSON.stringify(row.complete_callees),"complete recorded callees "+name);
    add(name,row.complete_source,row.identity,row.offset_in_whole3204,"413-function transitive closure");
  }
  need(Object.keys(closure.complete_functions).length===413,"all 413 original closure bodies");
  for(const [name,row] of Object.entries(closure.complete_dispatch_witnesses))add(name,row.complete_source,row.identity,undefined,"complete original dispatcher witness");
  need(Object.keys(abi).length===69,"all 69 original observer ABI functions");
  for(const [name,body] of Object.entries(abi))add(name,body,identity(body),undefined,"original observer ABI");
  const hashes=stages.map(()=>streaming.create());
  const invG=Array.from({length:5},()=>streaming.create()), invP=Array.from({length:5},()=>streaming.create());
  const partReads=[],functions=new Map(), order=[], signature=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/;
  let pending="",cursor=0,wholeOffset=0,header=null,matched=0,lastRaw="";
  function parseAvailable(final) {
    if(header===null) {
      const first=pending.indexOf("fn ");need(first>=0,"whole source first header");
      header=pending.slice(0,first);need(header.length===51&&header.endsWith("\n"),"fixed 51-byte source preamble");
      pending=pending.slice(first);cursor=first;
    }
    while(pending.length) {
      const h=pending.match(signature);
      if(!h){need(!final&&pending.length<512,"continuous complete function header at "+cursor);return;}
      const end=pending.indexOf("\nend\n",h[0].length);if(end<0){need(!final,"complete final function EOF");return;}
      const body=pending.slice(0,end+5),name=h[1];
      need(!functions.has(name),"unique full function name "+name);
      const calls=[...new Set([...body.matchAll(/"function":"(\w+)"/g)].map(m=>m[1]))];
      const row={name,offset:cursor,identity:identity(body),args:h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],returns:h[3]?h[3].split(","):[],calls};
      functions.set(name,row);order.push(name);
      const supplied=wanted.get(name);
      if(supplied){need(body===supplied.body,"full original body equality "+name);need(supplied.offset===undefined||supplied.offset===cursor,"full original offset "+name);matched++;bodyBindings.push({...row,roles:supplied.roles});}
      cursor+=body.length;pending=pending.slice(body.length);
    }
  }
  function replacement(raw,t,offset) {
    const p=t.position-offset;need(Number.isSafeInteger(p)&&p>=0&&p+t.before.length<=raw.length,"replacement contained in independently read first part "+t.name);
    need(raw.slice(p,p+t.before.length)===t.before&&raw.split(t.before).length===2,"exact unique original whole body "+t.name);
    const global=raw.replace(t.before,t.after),position=raw.slice(0,p)+t.after+raw.slice(p+t.before.length);
    need(global===position,"whole global and positional forward "+t.name);
    need(global.split(t.after).length===2,"exact unique new whole body "+t.name);
    need(global.replace(t.after,t.before)===raw&&global.slice(0,p)+t.before+global.slice(p+t.after.length)===raw,"whole global and positional inverse "+t.name);
    return {output:global,globalInverse:global.replace(t.after,t.before),positionalInverse:global.slice(0,p)+t.before+global.slice(p+t.after.length)};
  }
  const parts=closure.actual_parent_source.parts;need(parts.length===4,"all four immutable actual parent parts");
  for(let index=0;index<parts.length;index++) {
    const part=parts[index],raw=await readBlob(part.git_blob);
    need(typeof raw==="string","full fetched source part string");
    const id=identity(raw);need(same(id,part.identity),"complete fresh part identity "+index);
    need(raw.length===id.bytes&&!/[^\x00-\x7f]/.test(raw),"ASCII source and exact byte coordinates");
    partReads.push({index,git_blob:part.git_blob,...id,starting_offset:wholeOffset});lastRaw=raw;
    pending+=raw;parseAvailable(false);
    if(index===0) {
      const r0=replacement(raw,old[0],0),r1=replacement(r0.output,old[1],0),r3=replacement(r1.output,tx[0],0);
      const variants=[raw,r0.output,r1.output,r1.output,r3.output,r3.output];
      for(let k=0;k<6;k++)hashes[k].update(utf8(variants[k]));
      const gi=[r0.globalInverse,r1.globalInverse,r1.output,r3.globalInverse,r3.output];
      const pi=[r0.positionalInverse,r1.positionalInverse,r1.output,r3.positionalInverse,r3.output];
      for(let k=0;k<5;k++){invG[k].update(utf8(gi[k]));invP[k].update(utf8(pi[k]));}
    } else {
      const bytes=utf8(raw);for(const h of [...hashes,...invG,...invP])h.update(bytes);
    }
    wholeOffset+=raw.length;
  }
  parseAvailable(true);need(pending===""&&cursor===wholeOffset&&wholeOffset===stages[0].bytes,"whole parser consumed every byte through EOF");
  need(functions.size===3204&&matched===wanted.size,"complete original function census and every requested body matched");
  need(!functions.has(old[2].name)&&!functions.has(tx[1].name),"new append names absent from entire actual parent");
  need(old[2].body.endsWith("\nend\n")&&tx[1].body.endsWith("\nend\n"),"two complete append bodies");
  for(const t of [old[2],tx[1]]) {
    const localTail=lastRaw+t.body;need(localTail.split(t.body).length===2,"new append whole text uniqueness at EOF");
    need(localTail.replace(t.body,"")===lastRaw&&localTail.slice(0,-t.body.length)===lastRaw,"append complete global and positional inverse");
  }
  for(const k of [3,4,5])hashes[k].update(utf8(old[2].body));
  hashes[5].update(utf8(tx[1].body));
  for(const k of [3,4]){invG[k].update(utf8(old[2].body));invP[k].update(utf8(old[2].body));}
  const forward=hashes.map((h,i)=>{const actual=h.finish();need(same(actual,stages[i]),"full forward SHA stage "+i);return {stage:i,...actual};});
  const inverse=invG.map((h,i)=>{const global=h.finish(),positional=invP[i].finish();need(same(global,stages[i])&&same(positional,stages[i]),"full two-inverse SHA stage "+i);return {stage:i+1,global_inverse:global,positional_inverse:positional,complete_target:stages[i]};});
  const finalMap=new Map(functions);
  function derived(body) {const h=body.match(signature);need(h,"derived full header");return {name:h[1],identity:identity(body),args:h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],returns:h[3]?h[3].split(","):[],calls:[...new Set([...body.matchAll(/"function":"(\w+)"/g)].map(m=>m[1]))]};}
  for(const t of [old[0],old[1],tx[0]]){const r=derived(t.after);need(JSON.stringify(r.args)===JSON.stringify(functions.get(t.name).args)&&JSON.stringify(r.returns)===JSON.stringify(functions.get(t.name).returns),"replacement preserves whole call ABI "+t.name);finalMap.set(r.name,r);}
  for(const t of [old[2],tx[1]]){const r=derived(t.body);need(!finalMap.has(r.name),"fresh appended function");finalMap.set(r.name,r);}
  const external=new Set(), active=new Set(),done=new Set();let edges=0;
  function visit(n){need(!active.has(n),"complete acyclic function call graph "+n);if(done.has(n))return;active.add(n);for(const to of finalMap.get(n).calls){edges++;if(finalMap.has(to))visit(to);else external.add(to);}active.delete(n);done.add(n);}
  for(const n of finalMap.keys())visit(n);
  const expectedExternal=bridge.report.complete_call_DAG.external.slice().sort();need(JSON.stringify([...external].sort())===JSON.stringify(expectedExternal),"exact original external provider population");
  need(finalMap.size===3206&&edges===bridge.report.complete_call_DAG.unique_edges,"whole final function and unique-edge census");
  const definitions=Object.fromEntries(Object.entries(closure.complete_functions).map(([n,r])=>[n,r.complete_source]));
  definitions[tx[1].name]=tx[1].body;
  const check=new Function("return ("+bridge.complete_structural_checker+");")();
  const checked=check(tx[1].body,definitions);
  need(JSON.stringify(checked)===JSON.stringify(bridge.report.literal_bridge_structure),"independent complete literal structure and call-ABI replay");
  const abiBindings=Object.keys(abi).map(name=>{need(name!=="rng_command"&&name!==old[0].name&&name!==old[1].name,"observer ABI is untouched");return {name,identity:functions.get(name).identity};});
  return {schema:"heptatorch.owner69.independent-streamed-whole-source-peer.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_RECONSTRUCTION_AND_INVERSE_ONLY",whole_parent_parts:partReads,complete_preamble:header,complete_forward_stages:forward,complete_global_and_positional_inverses:inverse,original_functions:functions.size,final_functions:finalMap.size,original_function_order:order,complete_original_function_ledger:[...functions.values()],complete_bound_original_functions:bodyBindings,complete69_abi_bindings:abiBindings,exact_dispatcher_call_delta:local,whole_final_DAG:{functions:finalMap.size,unique_edges:edges,external:[...external].sort(),acyclic:true},literal_bridge_check:checked,unchanged_from3205:3204,source_only:true,Python_executed:false,HIA_executed:false,native_executed:false,qualification:"HOLD",refs_modified:false};
}