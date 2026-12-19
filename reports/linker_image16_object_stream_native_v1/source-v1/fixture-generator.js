function buildStreamedLinkerFiniteSources(identity){
  const targets=Array.from({length:12},(_,i)=>Array.from({length:3},(_,j)=>"worker_"+i+"_"+j)).flat().concat("worker_tail");
  const leaf=wrong=>{
    const type=wrong?"u16":"u8",body=wrong?'  answer:u8 = const() {"value":0}\n':'  one:u8 = const() {"value":1}\n  answer:u8 = int.add.wrap(x,one)\n';
    return "hia-asm.v1 hepta.hia.program.v8 stream_capacity_leaf\nexports(capacity_leaf)\nfn capacity_leaf(x:"+type+") -> (u8) effects() entry(b0)\nblock b0(x:"+type+")\n"+body+"  ret(answer)\nend\n";
  };
  const fn=(name,n)=> {
    let rows=["fn "+name+"(x:u8) -> (u8) effects() entry(b0)","block b0(x:u8)"],previous="x";
    for(let i=0;i<n;i++){const v="v"+i;rows.push('  '+v+':u8 = call('+previous+') {"function":"capacity_leaf"}');previous=v;}
    rows.push("  ret("+previous+")","end");return rows.join("\n")+"\n";
  };
  const worker=(i,tail=null)=>{
    const names=tail===null?Array.from({length:3},(_,j)=>"worker_"+i+"_"+j):["worker_tail"],calls=tail===null?900:tail;
    return "hia-asm.v1 hepta.hia.program.v8 stream_capacity_"+i+"\nexports("+names.join(",")+")\nfn capacity_leaf(x:u8) -> (u8) effects() external()\n"+names.map(n=>fn(n,calls)).join("");
  };
  let rows=["hia-asm.v1 hepta.hia.program.v8 stream_capacity_entry","exports(step,close)",...targets.map(n=>"fn "+n+"(x:u8) -> (u8) effects() external()"),"fn step(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf) -> (buffer,u32) effects(alloc,read,write,trap) entry(b0)","block b0(s:readbuf,o:mutbuf,state:buffer,entropy:readbuf)",'  z:usize = const() {"value":0}',"  value:u8 = buffer.load(s,z)"],previous="value";
  targets.forEach((n,i)=>{const v="v"+i;rows.push('  '+v+':u8 = call('+previous+') {"function":"'+n+'"}');previous=v;});
  rows.push('  zero:u8 = const() {"value":0}',"  _ = buffer.fill(o,zero)","  _ = buffer.store(o,z,"+previous+")",'  size:u32 = const() {"value":32}',"  ret(state,size)","end","fn close(state:buffer) -> () effects(alloc,trap) entry(b0)","block b0(state:buffer)","  _ = owner.drop(state)","  ret()","end");
  const sources={entry:rows.join("\n")+"\n",leaf:leaf(false),"wrong-abi-leaf":leaf(true)};
  for(let i=0;i<12;i++)sources["worker-"+i]=worker(i);
  for(const count of [32767,32768,32769])sources["tail-"+count]=worker("tail",count-32400-targets.length);
  const facts={};
  for(const[name,raw]of Object.entries(sources)){
    const lines=raw.trimEnd().split("\n"),defs=lines.filter(l=>l.startsWith("fn ")),imports=defs.filter(l=>l.endsWith("external()")).map(l=>l.slice(3,l.indexOf("("))).sort();
    const allCalls=[...raw.matchAll(/\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
    const instructions=lines.filter(l=>l.startsWith("  ")&&l.includes(" = ")).length,terminators=lines.filter(l=>/^  (ret\(|jump |branch )/.test(l)).length,blocks=lines.filter(l=>l.startsWith("block ")).length;
    if(defs.length>65||instructions+terminators>3600||blocks>1000||identity(raw).bytes>1048576)throw Error("original packing: "+name);
    facts[name]={source:identity(raw),source_metrics:{functions:defs.length,imports,blocks,assignment_instructions:instructions,terminators,conservative_instructions:instructions+terminators,all_call_sites:allCalls.length,external_call_sites:allCalls.filter(c=>imports.includes(c)).length}};
  }
  const common=["entry","leaf",...Array.from({length:12},(_,i)=>"worker-"+i)];
  const specs=[32767,32768,32769].map(n=>({name:"relocations-"+n,objects:common.concat("tail-"+n),relocation_count:n,ordinary_compiler_objects:true,old_accept:n<=32768,candidate_accept:true,executed_additions:n-targets.length}));
  const at=common.concat("tail-32768");
  specs.push({name:"relocations-32768-reverse-order",objects:at.slice().reverse(),relocation_count:32768,ordinary_compiler_objects:true,old_accept:true,candidate_accept:true,executed_additions:32768-targets.length});
  specs.push({name:"missing-symbol-provider",objects:at.filter(n=>n!=="leaf"),old_accept:false,candidate_accept:false,refusal:"unresolved ordinary import"},{name:"provider-ABI-mismatch",objects:at.map(n=>n==="leaf"?"wrong-abi-leaf":n),old_accept:false,candidate_accept:false,refusal:"ordinary compiled provider has different parameter type"},{name:"duplicate-provider",objects:at.concat("leaf"),old_accept:false,candidate_accept:false,refusal:"same ordinary export is supplied by two objects"},{name:"trailing-request-byte",objects:at,old_accept:false,candidate_accept:false,refusal:"full bounded request EOF",trailing_byte:true});
  for(const s of specs)if(s.relocation_count!==undefined&&s.objects.reduce((x,n)=>x+facts[n].source_metrics.external_call_sites,0)!==s.relocation_count)throw Error("whole call count");
  return {schema:"heptatorch.streamed-linker.compiler-authored-native-inputs.v1",qualification:"SOURCE_ONLY_PENDING_NATIVE",source_identities_and_metrics:facts,complete_specifications:specs,complete_sources:sources,expected_compiler_processes:18,expected_linker_processes:24,expected_application_processes:11,expected_public_response_frames:22,source_compiler_caps_preserved:true,per_object32768_native_extreme_executed:false,manual_ELF_objects:false};
}