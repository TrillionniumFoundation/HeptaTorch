async function replayAdamPartitionFinitePeer(ready,U,readBlobRaw){
 const id=s=>U.identity(s),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function raw(r){const s=await readBlobRaw(r.blob);if(typeof s!=="string"||!same(id(s),{bytes:r.bytes,sha256:r.sha256}))throw Error("whole Adam partition peer input");return s;}
 const map=JSON.parse(await raw(ready.files[3])),input={};
 for(const key of ["original_partition","current_partition","derivation","original_plan_raw","current_plan_raw"]){
  const value=await raw(map[key]);input[key]=key==="derivation"?JSON.parse(value):value;
 }
 const fn=new Function("return ("+await raw(ready.files[0])+");")(),result=fn(input,U);
 if(JSON.stringify(result,null,2)+"\n"!==await raw(ready.files[1]))throw Error("full227 report mismatch");
 return result;
}
