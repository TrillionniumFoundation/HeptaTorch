function testStreamingChecksums(M,C){
 const start=Date.now(),rows=[],need=(x,m)=>{if(!x)throw Error(m)};
 const lengths=[0,1,2,3,55,56,57,63,64,65,127,128,129,255,256,257,4095,4096,65535,65536,196608,262144,1048576];
 const known={sha1:["da39a3ee5e6b4b0d3255bfef95601890afd80709","a9993e364706816aba3e25717850c26c9cd0d89d"],sha256:["e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"]};
 for(const kind of ["sha1","sha256"]){
  need(M.create(kind).digest()===known[kind][0],"empty known answer");need(M.create(kind).update(C.bytes("abc")).digest()===known[kind][1],"abc known answer");
  for(const n of lengths){const b=Uint8Array.from({length:n},(_,i)=>((i*73+17)^(i>>>3))&255),expected=C[kind](b);
   for(const schedule of [[n||1],[1,3,7,55,56,63,64,65],[511,8192,65536]]){
    let h=M.create(kind),at=0,index=0;
    while(at<n){const end=Math.min(n,at+schedule[index++%schedule.length]);h.update(b.subarray(at,end));at=end;
     if(index%7===0)h=M.create(kind,JSON.parse(JSON.stringify(h.snapshot())));
    }
    need(h.digest()===expected,"complete incremental checksum "+kind+"/"+n+"/"+schedule);
    const snapshot=h.snapshot();snapshot.h[0]^=1;if(snapshot.tail.length)snapshot.tail[0]^=1;
    need(h.digest()===expected,"snapshot isolated");h.update(new Uint8Array(0));need(h.digest()===expected,"empty update");
    rows.push({kind,bytes:n,schedule,sha:expected,resumed_every_seven_updates:true,snapshot_mutation_isolated:true});
   }
  }
 }
 let rejects=0;
 const bad=[()=>M.create("unknown"),()=>M.create("sha1").update("abc"),()=>M.create("sha1",{kind:"sha256",total:0,h:[],tail:[]}),()=>M.create("sha256",{kind:"sha256",total:1,h:Array(8).fill(0),tail:[]}),()=>M.create("sha256",{kind:"sha256",total:0,h:Array(8).fill(0),tail:[0]}),()=>M.create("sha1",{kind:"sha1",total:134217728,h:Array(5).fill(0),tail:[]}).update(new Uint8Array(1))];
 for(const f of bad){let failed=false;try{f()}catch(e){failed=true}need(failed,"invalid input was not rejected");rejects++}
 return{schema:"heptatorch.rel8-original-ZIP.streaming-checksums-functional-check.v1",status:"PASS_STREAMING_SNAPSHOT_PADDING_AND_BOUNDED_INPUT_CHECKS",positive_rows:rows.length,known_answer_rows:4,rejected_controls:rejects,rows,elapsed_ms:Date.now()-start,scope:"Functional checksums only; no cryptographic hardness claim, no native/VM/model execution."};
}