function composeUnit(unitRaw, functions, calledAbiRaw, H) {
  const BEFORE={"path":"continuation/main64_gather_index_select_component_v1/unit-on-nll-v1/before/units/scan3920v1_19.hepta","blob_sha":"98f00448c299d24353ce9b623b677bb16ae8dcc2","bytes":397638,"sha256":"c8fae436038a4b8c3675e1664884714ea9fa5e2e47d33fee64f9555bd6feca8f"};
  const AFTER={"path":"continuation/main64_gather_index_select_component_v1/unit-on-nll-v1/after/units/scan3920v1_19.hepta","blob_sha":"7cbf7569d62130f23e15affcfde8f0c24b811a7a","bytes":402418,"sha256":"a532207ac29df6babc6498b89160be2c409bebb0379c00c72c2ab39706f49e11"};
  const FUNCTIONS={"gather_before":{"path":"continuation/main64_gather_index_select_component_v1/before/functions/gather.hepta","blob_sha":"714c40890164d1e456e7258459f8cbb99031540a","bytes":13426,"sha256":"3db5245e13794786e4183609236b9216ed548b8aa5985cbdc6e40371775a2014"},"gather_after":{"path":"continuation/main64_gather_index_select_component_v1/after/functions/gather.hepta","blob_sha":"4835f30a1e00901dbd87133d9f64f44ab3395f7e","bytes":9098,"sha256":"04d64df02403834eb165de7403522bf156de08e74b10b52c3edeebfd79455473"},"index_before":{"path":"continuation/main64_gather_index_select_component_v1/before/functions/typed_index_select_previous.hepta","blob_sha":"1bf593e225642ce2003b65081e199d3494c04ded","bytes":9090,"sha256":"5050fb693eebfe4086766f7a706f558f0282331a62fde8f35515292f05d39812"},"index_after":{"path":"continuation/main64_gather_index_select_component_v1/after/functions/typed_index_select_previous.hepta","blob_sha":"ba8bfb8f1ab25b14d683a20a11c7eaf9b9403914","bytes":3465,"sha256":"53007317d77c100d233b8a2ba49ddea5047e14b9e5b40c617090f9d797eaf6a9"},"helper":{"path":"continuation/main64_gather_index_select_component_v1/after/functions/capacity_f32_indexed_copy_body_r46_v1.hepta","blob_sha":"9cb7a5f9cc6f8fc730855c74ccbde988dd2944a2","bytes":14695,"sha256":"d476414ba4324a10226b655e32d10f805f4ba8608752d29310ef328e2bceace6"}};
  const CALLED_ABI={"path":"continuation/main64_gather_index_select_component_v1/original-capsule/context/CALLED_ABI.json","blob_sha":"0618eb5d17c6cb55b24dc3ceb8e0173bbac6abda","bytes":8781,"sha256":"c8bbcd6ae3a2350b8530833f364d371ce72bd38c26d02dcc508b3e7e7d485d3f"};
  const HELPER="capacity_f32_indexed_copy_body_r46_v1";
  function need(ok,message){if(!ok)throw Error(message);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function whole(raw,pin){
    need(typeof raw==="string","whole UTF8 source text");const id=H.identity(raw);
    for(const key of ["blob_sha","bytes","sha256"])need(id[key]===pin[key],"whole "+pin.path+" "+key);
  }
  function parseUnit(raw) {
 const first=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z0-9_]*)\nexports\(([^\n]*)\)\n/.exec(raw);
 if(!first)throw Error("complete unit header/exports");
 const exports=first[2].split(","), names=new Set(exports);
 if(names.size!==exports.length)throw Error("duplicate export");
 const re=/fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(([A-Za-z_][A-Za-z0-9_]*)\))\n/y;
 const defs={},imports={},headers={},abi={},order=[];let cursor=first[0].length;
 while(cursor<raw.length){
  re.lastIndex=cursor;const m=re.exec(raw);
  if(!m||m.index!==cursor||headers[m[1]])throw Error("whole unit declaration at "+cursor);
  const name=m[1],start=cursor;headers[name]=m[0];order.push(name);
  const params=m[2]?m[2].split(",").map(p=>p.split(":")):[];
  if(params.some(p=>p.length!==2))throw Error("parameter declaration");
  abi[name]=[params.map(p=>p[1]),m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
  if(m[5]==="external()"){imports[name]=m[0];cursor=re.lastIndex;}
  else{const end=raw.indexOf("\nend\n",re.lastIndex);if(end<0)throw Error("whole function end");cursor=end+5;defs[name]=raw.slice(start,cursor);}
 }
 if(exports.some(n=>!defs[n]))throw Error("all exports are locally defined");
 return {name:first[1],header:first[0],exports,definitions:defs,imports,headers,abi,order};
}
  whole(unitRaw,BEFORE);whole(calledAbiRaw,CALLED_ABI);
  need(same(Object.keys(functions).sort(),Object.keys(FUNCTIONS).sort()),"exact five complete functions");
  for(const key of Object.keys(FUNCTIONS))whole(functions[key],FUNCTIONS[key]);
  const old=parseUnit(unitRaw),abi=JSON.parse(calledAbiRaw);
  need(!old.headers[HELPER]&&!old.exports.includes(HELPER),"new helper absent from this complete unit");
  let result=unitRaw;const operations=[];
  for(const [name,beforeKey,afterKey] of [["gather","gather_before","gather_after"],["typed_index_select_previous","index_before","index_after"]]){
    const before=functions[beforeKey],after=functions[afterKey];
    need(old.definitions[name]===before&&result.split(before).length===2,"complete current function before "+name);
    need(before.split("\n")[0]===after.split("\n")[0],"original function header "+name);
    result=result.replace(before,after);operations.push({before,after});
  }
  const exportBefore="exports("+old.exports.join(",")+")\n";
  const exportAfter="exports("+[...old.exports,HELPER].join(",")+")\n";
  need(result.split(exportBefore).length===2,"complete original exports line");
  result=result.replace(exportBefore,exportAfter);operations.push({before:exportBefore,after:exportAfter});
  const helper=functions.helper;need(helper.startsWith("fn "+HELPER+"("),"fixed helper name");
  result+=helper;const next=parseUnit(result);
  need(same(old.imports,next.imports),"all112 complete import declarations retained");
  need(same(next.exports.slice(0,-1),old.exports)&&next.exports.at(-1)===HELPER,"all old exports same order plus helper");
  for(const name of Object.keys(old.headers))need(next.headers[name]===old.headers[name],"all old complete headers "+name);
  const changes=Object.keys(old.definitions).filter(name=>old.definitions[name]!==next.definitions[name]).sort();
  need(same(changes,["gather","typed_index_select_previous"]),"only two original functions changed");
  const calls=raw=>[...raw.matchAll(/ = call\([^\n)]*\) \{"function":"([^"]+)"\}/g)].map(m=>m[1]);
  for(const [name,raw] of Object.entries(next.definitions)){
    const targets=calls(raw);need(targets.length===raw.split(" = call(").length-1,"all calls parsed "+name);
    for(const target of targets)need(Boolean(next.headers[target]),"declared callee "+target);
  }
  const helperCalls=[...new Set(calls(helper))];
  need(helperCalls.length===12,"complete twelve existing helper callees");
  for(const name of helperCalls)need(abi.calls[name]&&same(next.abi[name],abi.calls[name].signature),"original helper called ABI "+name);
  need(result.endsWith(helper)&&result.split(helper).length===2,"unique complete helper append");
  let reversed=result.slice(0,-helper.length);
  for(const op of [...operations].reverse()){need(reversed.split(op.after).length===2,"unique inverse segment");reversed=reversed.replace(op.after,op.before);}
  need(reversed===unitRaw,"complete whole unit inverse");
  whole(result,AFTER);
  return {source:result,proof:{before:BEFORE,after:AFTER,changed_functions:changes,
    original_headers:Object.keys(old.headers).length,preserved_bodies:Object.keys(old.definitions).length-2,
    definitions:Object.keys(next.definitions).length,imports:Object.keys(next.imports).length,
    signatures:Object.keys(next.headers).length,helper:FUNCTIONS.helper,
    source_delta_bytes:AFTER.bytes-BEFORE.bytes,whole_inverse:true,
    global_collision_caller_graph_stack_manifest_SOURCE_and_native_pending:true}};
}
