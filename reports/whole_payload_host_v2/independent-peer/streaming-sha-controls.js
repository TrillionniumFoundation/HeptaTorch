function verifyPeerStreamingSHA(streamingSource,identitySource){
 const identity=Function(identitySource)().identity;
 const stream=Function(streamingSource+";return createStreamingSHA256;")()();
 const lens=[0,1,2,3,7,31,55,56,57,63,64,65,119,120,127,128,129,255,256,257,4095,4096,4097,65535,65536,65537,1048575,1048576,1048577,2097153];
 const cases=[];
 for(const n of lens){
  const raw=new Uint8Array(n+19);
  for(let i=0;i<raw.length;i++)raw[i]=(i*73+(i>>>8)*17+91)&255;
  const view=raw.subarray(7,7+n),expected=identity(view);
  for(const widths of [[1,63,64,65,4096,65537],[17,55,3,32768],[n||1]]){
   const h=stream.create();let at=0,k=0;h.update(new Uint8Array());
   while(at<n){const take=Math.min(widths[k++%widths.length],n-at);h.update(view.subarray(at,at+take));if(k%7===0)h.update(new Uint8Array());at+=take;}
   const got=h.finish();if(got.bytes!==expected.bytes||got.sha256!==expected.sha256)throw Error("SHA "+n);
   cases.push({bytes:n,widths,identity:got});
  }
 }
 const known=[["","e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],["abc","ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"]];
 for(const[s,hash]of known){const h=stream.create();h.update(Uint8Array.from(s,c=>c.charCodeAt(0)));if(h.finish().sha256!==hash)throw Error("known");}
 const controls=[];
 for(const[name,test]of[["update_after_finish",()=>{const h=stream.create();h.finish();h.update(new Uint8Array());}],["double_finish",()=>{const h=stream.create();h.finish();h.finish();}],["string_update",()=>stream.create().update("abc")]]){
  let error=null;try{test();}catch(e){error=String(e.message);}if(!error)throw Error("accepted "+name);controls.push({name,rejected:error});
 }
 return{cases,known_vectors:known.map(([text,sha])=>({text,sha})),invalid_controls:controls,all_equal:true};
}