function createMain3908MetadataPublisher(U,strictUTF8,tools,load,store){
 const prefix="N3908META:DURABLE:";
 function gitBlobSha(raw){
   const body=strictUTF8.encode(raw),header=strictUTF8.encode("blob "+body.length+"\0"),length=header.length+body.length,n=Math.ceil((length+9)/64)*64,b=new Uint8Array(n);
   b.set(header);b.set(body,header.length);b[length]=128;
   const v=new DataView(b.buffer);v.setUint32(n-8,Math.floor(length/536870912),false);v.setUint32(n-4,(length*8)>>>0,false);
   let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;const w=new Int32Array(80),rol=(x,n)=>(x<<n)|(x>>>(32-n));
   for(let off=0;off<n;off+=64){for(let i=0;i<16;i++)w[i]=v.getInt32(off+i*4,false);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
     let a=h0,b=h1,c=h2,d=h3,e=h4;
     for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(i<40){f=b^c^d;k=0x6ed9eba1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}const t=(rol(a,5)+f+e+k+w[i])|0;e=d;d=c;c=rol(b,30);b=a;a=t;}
     h0=(h0+a)|0;h1=(h1+b)|0;h2=(h2+c)|0;h3=(h3+d)|0;h4=(h4+e)|0;
   }
   return [h0,h1,h2,h3,h4].map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
 }
 async function publish(raw,label){
  const identity=U.identity(raw),expected_git_blob_sha=gitBlobSha(raw),key=prefix+expected_git_blob_sha;
  const old=load(key);if(old&&old.status==="COMPLETE"){if(old.complete_raw_utf8!==raw)throw Error("immutable capture collision");return old.result;}
  if(old)throw Error("prior unknown publication must be probed read-only before another mutation");
  const capture={label,complete_raw_utf8:raw,identity,expected_git_blob_sha,status:"CAPTURED_BEFORE_CREATE"};store(key,capture);
  let created;try{created=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"});}catch(error){store(key,{...capture,status:"UNKNOWN_CREATE",error:String(error)});throw error;}
  const sha=created.structuredContent?.sha;if(sha!==expected_git_blob_sha){store(key,{...capture,status:"UNKNOWN_CREATE",complete_tool_response:created});throw Error("exact expected Git blob SHA not returned; read-only probe required");}
  const received=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:sha});
  if(received.structuredContent?.content!==raw){store(key,{...capture,status:"CREATED_READBACK_PENDING",complete_tool_response:received});throw Error("whole immutable readback unavailable");}
  const result={blob_sha:sha,...identity,complete_remote_readback_verified:true};store(key,{...capture,status:"COMPLETE",result});return result;
 }
 return{publish,gitBlobSha};
}
