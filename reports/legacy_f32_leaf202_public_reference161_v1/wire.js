function encodeCanonical91Owned141Request(event, roles, plan) {
  const need=(x,m)=>{if(!x)throw Error("canonical91 wire: "+m);},U=(1n<<64n)-1n;
  const bytesOf=h=>{need(typeof h==="string"&&/^(?:[0-9a-f]{2})*$/.test(h),"complete hexadecimal bytes");return Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));};
  const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
  const word=w=>{let v;if(typeof w==="string"&&w.startsWith("$"+"{")&&w.endsWith("}")){const key=w.slice(2,-1);need(Object.hasOwn(roles,key),"actual complete role exists "+key);v=BigInt(roles[key]);}else{need(/^(0|[1-9][0-9]*)$/.test(String(w)),"canonical unsigned literal");v=BigInt(w);}need(v>=0n&&v<=U,"exact u64");return v;};
  function pack(words) {
    const raw=new Uint8Array(words.length*8);
    words.forEach((w,i)=>{let v=word(w);for(let j=0;j<8;j++){raw[i*8+j]=Number(v&255n);v>>=8n;}});
    return raw;
  }
  need(Number.isInteger(event.ordinal)&&event.ordinal>=0&&event.ordinal<39&&plan.events[event.ordinal].label===event.label,"one declared normal event");
  let words,payload=new Uint8Array(0);
  if(event.kind==="constructor") {
    const row=plan.constructor,geometry=pack([row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides]),physical=bytesOf(row.physical_hex);
    payload=new Uint8Array(geometry.length+physical.length);payload.set(geometry);payload.set(physical,geometry.length);
    words=[147n,1n,1n,96n,BigInt(geometry.length),96n+BigInt(geometry.length),BigInt(physical.length),0n];
  } else {
    need(Array.isArray(event.complete_words)&&event.complete_words.length===8,"all eight original command words");
    words=event.complete_words.map(word);
  }
  const size=96+payload.length,raw=new Uint8Array(size);
  raw.set(pack([3688527548797375560n,1n,BigInt(size),0n,...words]));
  raw.set(payload,96);
  return {label:event.label,ordinal:event.ordinal,request_words:[words.map(String)],request_hex:hex(raw),expected_status:String(event.expected_status),complete_payload_hex:hex(payload),future_actual_handles_required:true};
}