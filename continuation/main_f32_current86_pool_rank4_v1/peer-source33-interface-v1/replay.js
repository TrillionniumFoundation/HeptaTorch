return async function replayPoolRank4Source33InterfacePeer(IO,H) {
  const review = {"path":"continuation/main_f32_current86_pool_rank4_v1/peer-source33-interface-v1/review.js","blob_sha":"3fbc745acb16179582eaeef71bd3d56b4e115a35","bytes":51422,"sha256":"513bc9a941464b169f41ea269c8eb9c560b4bc32d0c033882ae9539526bbf5fc"};
  const sealed = {"path":"continuation/main_f32_current86_pool_rank4_v1/peer-source33-interface-v1/findings.json","blob_sha":"fada0865d387597aaad3ff2d4bf341be388116cd","bytes":330248,"sha256":"d909dc21b5339debda8fc5b871753779c4c9ac8d50020c0011974afa4c55749a"};
  async function read(pin) {
    const value=await IO.read(pin), raw=typeof value==="string"?value:value.raw;
    const id=H.identity(raw);
    if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("whole peer identity "+pin.path);
    return raw;
  }
  const code=await read(review);
  const expected=await read(sealed);
  const observed=await Function(code)()(IO,H);
  if(JSON.stringify(observed,null,2)+"\n"!==expected)throw Error("complete deterministic Pool limited peer differs");
  return observed;
};
