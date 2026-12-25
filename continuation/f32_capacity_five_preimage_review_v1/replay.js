return async function replayFiveCapacityPreimages(IO,H) {
  const PINS={"input":{"path":"continuation/f32_capacity_five_preimage_review_v1/input.json","blob_sha":"1826a325dab855ccafebe5fb64824ac758ef1015","bytes":73863,"sha256":"25fa94ed2eff93c1417d83fc7cb3cdf6afa55d1cde6d473224f2285288fbe50c"},"review":{"path":"continuation/f32_capacity_five_preimage_review_v1/review.js","blob_sha":"0c83513edffc9f302513500f3554108901c46e8f","bytes":15980,"sha256":"33f68569432f2ac7ffaa30ee6f3f7178d1f9e40b8ad647094fbdb61988d35e03"},"finding":{"path":"continuation/f32_capacity_five_preimage_review_v1/findings.json","blob_sha":"f660d4d4c86b461801da92ef311733dd85c0e060","bytes":267301,"sha256":"beefbf2378310760499b74c81e870e6c1b915ce30e68d6678df9098589c686c2"}};
  async function read(p) {
    const r=await IO.read(p),raw=typeof r==="string"?r:r.raw;
    const id=H.identity(raw);
    if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("complete replay input identity "+p.path);
    return raw;
  }
  const config=JSON.parse(await read(PINS.input));
  const program=await read(PINS.review);
  const value=await Function(program)()(IO,H,config);
  const expected=await read(PINS.finding);
  if(JSON.stringify(value,null,2)+"\n"!==expected)throw Error("complete five-capsule finding differs");
  return value;
};
