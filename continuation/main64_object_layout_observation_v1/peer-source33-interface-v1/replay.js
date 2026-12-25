return async function replayObjectLayoutObservationInterface(IO,H) {
 const program={"path":"continuation/main64_object_layout_observation_v1/peer-source33-interface-v1/review.js","blob_sha":"83c8226ac6870ea997d5ec245babea28297f484a","bytes":22413,"sha256":"8509c6db14cdcbdcdb634cd882dd01d1ec424a900d2fb4d90b8c16d6b21ebed5"};
 const sealed={"path":"continuation/main64_object_layout_observation_v1/peer-source33-interface-v1/findings.json","blob_sha":"1711fa3961938975dc8db3bfa02192407e3298da","bytes":26680,"sha256":"a5dae0eaa0aa0041da9c6e0e6bc890c78236212558fd56a883c03c350c5fb7e8"};
 const get=async pin=>{
  const r=await IO.read(pin),raw=typeof r==="string"?r:r.raw,id=H.identity(raw);
  if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("complete peer entry identity: "+pin.path);
  return raw;
 };
 const programRaw=await get(program);
 const result=await Function(programRaw)()(IO,H);
 const actual=JSON.stringify(result,null,2)+"\n";
 const expected=await get(sealed);
 if(actual!==expected)throw Error("complete finite object-layout peer finding differs");
 return result;
};
