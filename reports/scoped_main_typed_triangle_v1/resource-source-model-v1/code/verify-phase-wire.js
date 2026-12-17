function verify_resource_phase_wire(r,baseProof,identity) {
 const need=(v,m)=>{if(!v)throw Error("resource phase wire: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),bytes=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"complete hex");const a=new Uint8Array(s.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(s.slice(i*2,i*2+2),16);return a;},q=(a,o)=>{need(o>=0&&o+8<=a.length,"word extent");return new DataView(a.buffer,a.byteOffset,a.byteLength).getBigUint64(o,true);},hex=a=>Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
 need(baseProof.status==="PASS_COMPLETE_SINGLE_SOURCE_REPORT_BYTE_READBACK_ONLY"&&baseProof.recipe===r.recipe.index&&baseProof.address_limit===r.address_limit,"exact completed whole raw/CAS base verification");
 const frames=new Map(r.complete_requests_and_replies.map(f=>[f.label,f])),rows=[];let pairs=0;
 for(const p of r.complete_lifetime_phases){
  const frame=frames.get(r.recipe.id+":phase-"+p.label+":public-0");
  if(p.public_roles.length===0){need(!frame,"empty public graph emits no synthetic observation");rows.push({phase:p.label,public_roles:0,query_read_pairs:0});continue;}
  need(frame&&frame.status==="0"&&same(frame.before,p.state)&&same(frame.after,p.state),"read-only whole public phase frame");
  const raw=bytes(frame.response_hex);need(same(identity(raw),frame.response)&&q(raw,0)===3688536413609874504n&&q(raw,8)===3n&&q(raw,24)===0n,"entire actual phase response");
  const responses=[];let at=32;
  while(at<raw.length){need(at+32<=raw.length,"whole phase record");const opcode=String(q(raw,at)),error=String(q(raw,at+8)),value=String(q(raw,at+16)),length=Number(q(raw,at+24));at+=32;need(Number.isSafeInteger(length)&&length>=0&&at+length<=raw.length&&error==="0","complete successful phase payload");responses.push({opcode,value,payload:raw.slice(at,at+length)});at+=length;}
  need(at===raw.length&&q(raw,16)===BigInt(responses.length)&&responses.length===frame.request_words.length&&responses.length%2===0,"entire original phase cardinality/EOF");
  const tokenRole=new Map(p.public_roles.map(n=>[p.complete_observations[n].token,n])),wanted=new Set();
  for(const n of p.public_roles){const ops=/^seed[012]$/.test(n)?[147]:[217,221];ops.forEach(op=>wanted.add(n+":"+op));}
  const observed=[],seen=new Set();let fullBytes=32;
  for(let i=0;i<responses.length;i+=2){
   const first=frame.request_words[i],second=frame.request_words[i+1],name=tokenRole.get(first[3]);need(name!==undefined,"query belongs to actual public token");const v=p.complete_observations[name],seed=/^seed[012]$/.test(name),gradient=name==="old_gradient"||name==="new_gradient",op=Number(first[0]),version=seed?1:3,a=seed?2:gradient?4:8,b=a+1,key=name+":"+op;
   need(wanted.has(key)&&!seen.has(key),"all and only original query/read role/op pairs");seen.add(key);
   need(same(first,[String(op),String(version),String(a),v.token,"0","0","0","0"])&&same(second,[String(op),String(version),String(b),v.token,"0","0","0","0"]),"whole original query/read request words");
   const query=responses[i],data=responses[i+1],expectedValue=seed?v.token:"1",meta=["1",String(v.dtype),String(v.rank),String(v.numel),String(v.offset),String(v.storage_bytes/2),v.storage,v.version_handle,v.version,String(Number(v.requires_grad)),String(Number(v.is_view)),String(Number(v.descriptor[83]!=="0")),v.geometry_hold,String(v.geometry_bytes),...v.shape.map(String),...v.strides.map(String)];
   need(query.opcode===String(op)&&data.opcode===String(op)&&query.value===expectedValue&&data.value===expectedValue&&query.payload.length===8*meta.length,"exact original values and complete metadata extent");
   need(same(Array.from({length:meta.length},(_,j)=>String(q(query.payload,j*8))),meta)&&hex(data.payload)===v.logical_hex,"all observed public metadata and logical raw bytes");
   const size=176+16*v.rank+2*v.numel;fullBytes+=size;need(size<768*1024&&fullBytes<=768*1024&&i+2<=8192,"unchanged original one-frame batching bounds");observed.push({role:name,opcode:op,request_pair_index:i/2,query_payload:identity(query.payload),data_payload:identity(data.payload)});pairs++;
  }
  need(seen.size===wanted.size&&raw.length===fullBytes,"entire public pair census and no omitted payload");
  rows.push({phase:p.label,state:p.state,public_roles:p.public_roles.length,query_read_pairs:observed.length,request:frame.request,response:frame.response,complete_pairs:observed});
 }
 need(pairs===r.counts.public_snapshot_pairs,"complete public snapshot count");
 return{schema:"heptatorch.scoped-main-typed-triangle.resource-phase-wire-readback.v1",status:"PASS_COMPLETE_SOURCE_PHASE_WIRE_READBACK_ONLY",recipe:r.recipe.index,address_limit:r.address_limit,public_snapshot_pairs:pairs,complete_phases:rows,requires_base_case_verifier_pass:true,native_execution:false,actual_Torch_execution:false};
}