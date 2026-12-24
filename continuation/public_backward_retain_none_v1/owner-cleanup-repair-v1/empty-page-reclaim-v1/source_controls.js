async function runOwnerTailControls(H, readerFactory, original, candidate, originalBytes, originalBodies) {
  const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
  const q=(s,n)=>new DataView(s.buffer,s.byteOffset,s.byteLength).getBigUint64(n,true);
  const p=(s,n,v)=>new DataView(s.buffer,s.byteOffset,s.byteLength).setBigUint64(n,BigInt(v),true);
  const frame=(records)=>{const b=new Uint8Array(32+64*records.length);p(b,0,3688527548797375560n);p(b,8,records.length);p(b,16,b.length);records.forEach((r,i)=>r.forEach((v,j)=>p(b,32+i*64+j*8,v)));return b;};
  const release=frame([[41n,4311744513n,0n,0n,0n,0n,0n,0n]]);
  const R=readerFactory({...originalBodies,ua2019_entry:candidate}),B=readerFactory({...originalBodies,ua2019_entry:original});
  const rows=[],coverage=new Set(),base=139264;
  const counts=s=>{const slots=Number(q(s,base+16));return Array.from({length:8},(_,k)=>Array.from({length:slots},(_,i)=>q(s,base+128+(k*slots+i)*64+8)).filter(v=>v!==0n).length);};
  const snapshot=s=>({bytes:s.length,status:String(q(s,0)),nextnode:String(q(s,8)),reset_counter:String(q(s,32)),reset_boundary:String(q(s,40)),creation_counter:String(q(s,120)),counts:counts(s),page0:String(q(s,4096)),page0_hold:String(q(s,6144)),free_count:String(q(s,base+32))});
  async function one(id,change,expected,request=release,input=originalBytes) {
    const s=new Uint8Array(input);if(change)change(s);const before=s.slice(),o=new Uint8Array(256),t=new Uint8Array(64);
    const old=before.slice(),oldOut=new Uint8Array(256);const oldRun=B.run("ua2019_entry",[request,oldOut,old,t.slice(),64n],"b64");
    need(oldRun.result===64n&&same(old,before)&&same(oldOut,new Uint8Array(256)),id+" original complete tail unchanged");
    const run=R.run("ua2019_entry",[request,o,s,t,64n],"b64");for(const x of run.coverage)if(x.block.startsWith("ua2019_entry/eg_"))coverage.add(x.block);
    if(expected==="unchanged")need(run.result===64n&&same(s,before)&&same(o,oldOut),id+" full state and reply unchanged");
    if(expected==="reclaimed") {
      need(run.result===64n&&q(s,0)===0n&&counts(s).every(x=>x===0)&&q(s,8)===1n&&q(s,40)===0n,id+" exact reclaimed state");
      need(q(s,32)===(q(before,32)===0n?1n:q(before,32))&&q(s,120)===q(before,120),id+" explicit counter policy");
      for(let i=0;i<256;i++)need(q(s,4096+i*8)===0n&&q(s,6144+i*8)===0n,id+" all page pairs cleared");
      const slots=Number(q(s,base+16));for(let i=0;i<8*slots;i++)need(q(s,base+128+i*64)===q(before,base+128+i*64),id+" every slot generation retained");
      const free=base+128+8*slots*64;
      need(q(s,base+32)===1n&&q(s,free)===0n&&q(s,free+8)===q(s,base+24),id+" complete pool extent merged");
      need(same(o,oldOut),id+" existing response bytes unchanged");
    }
    if(expected==="release-error")need(run.result===32n&&q(s,0)===9n&&q(s,8)===q(before,8)&&q(s,4096)===q(before,4096)&&q(s,6144)===q(before,6144),id+" extent error stays failure before page drop");
    rows.push({id,kind:"SOURCE_EXACT_ORIGINAL_INSTRUCTIONS",expected,before:snapshot(before),after:snapshot(s),returned:String(run.result),steps:run.steps,calls:run.calls,whole_before_sha256:await H.digest(before),whole_after_sha256:await H.digest(s)});
    return s;
  }

  const reclaimed=await one("complete_actual_owner",null,"reclaimed");
  for(const v of [1n,5n,18446744073709551614n,18446744073709551615n])await one("existing_counter_"+v,s=>p(s,32,v),"reclaimed");
  await one("rankn_release_query5",null,"reclaimed",frame([[147n,1n,5n,4311744513n,0n,0n,0n,0n]]));
  await one("two_release_records",null,"reclaimed",frame([[41n,4311744514n,0n,0n,0n,0n,0n,0n],[41n,4311744513n,0n,0n,0n,0n,0n,0n]]));
  for(const [id,records]of [["metadata_only",[[13n,4311744513n,0n,0n,0n,0n,0n,0n]]],["mixed_release_metadata",[[41n,4311744513n,0n,0n,0n,0n,0n,0n],[13n,4311744513n,0n,0n,0n,0n,0n,0n]]],["rankn_query2",[[147n,1n,2n,4311744513n,0n,0n,0n,0n]]],["rankn_wrong_version",[[147n,2n,5n,4311744513n,0n,0n,0n,0n]]],["empty_frame",[]]])await one(id,null,"unchanged",frame(records));
  for(const [at,value]of [[8,0n],[8,1n],[8,65537n],[40,1n],[0,9n],[48,1n],[56,1n],[80,1n],[88,1n],[96,1n],[104,1n],[112,1n],[3968,1n],[3976,1n],[3984,1n],[3992,1n],[4000,1n],[4008,1n]])await one("header_"+at+"_"+value,s=>p(s,at,value),"unchanged");
  await one("nonzero_reset_boundary",s=>{p(s,32,2n);p(s,40,1n);},"unchanged");
  for(const kind of [1,3,4,5,7,8])await one("other_live_kind_"+kind,s=>p(s,base+128+(kind-1)*64*64+8,1n),"unchanged");
  const storage=143488,hold=159872;
  for(const [at,value]of [[storage+8,2n],[storage+24,172031n],[storage+32,172016n],[storage+40,2n],[storage+48,0n],[storage+56,1n],[hold+8,0n],[hold+24,2n],[hold+32,1n],[hold+40,1n],[hold+48,1n],[hold+56,1n],[6144,4395630594n],[4096,0n],[4096,9223372036854775824n],[6152,4395630593n]])await one("page_row_"+at+"_"+value,s=>p(s,at,value),"unchanged");
  await one("duplicate_page_pointer_and_hold",s=>{p(s,4104,q(s,4096));p(s,6152,q(s,6144));},"unchanged");
  for(const off of [200,208,240,304,312,400,432,600])await one("descriptor_live_or_reference_"+off,s=>p(s,174736+672+off,1n),"unchanged");
  await one("descriptor_beyond_nextnode_reference",s=>p(s,174736+255*672+600,1n),"unchanged");
  await one("overlapping_free_extent",s=>p(s,172160,0n),"release-error");
  return {schema:"heptatorch.owner-cleanup.empty-page-tail.source-controls.v1",status:"PASS_FINITE_SOURCE_INSTRUCTION_CONTROLS",actual_HIA_executed:false,actual_CPython:false,observations:rows,complete_candidate_blocks_observed:[...coverage].sort(),actual_after_bytes:Array.from(reclaimed)};
}

