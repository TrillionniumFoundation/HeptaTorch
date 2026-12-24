"use strict";
async function runSavedStatusBindingEntry(IO, H) {
  const pins = {
  "review": {
    "path": "continuation/public_backward_retain_none_v1/saved-status-binding-v1/review.js",
    "blob_sha": "73af0a041035c438e0d01fc612cbebe272a94bac",
    "bytes": 21128,
    "sha256": "08ba146bfd101af1dfbd135d9af6ba51a30f51abd33acf57e73a1a2037f62f49"
  },
  "input": {
    "path": "continuation/public_backward_retain_none_v1/saved-status-binding-v1/complete-derivation.json",
    "blob_sha": "05816771a8d4325568b4d92d6f296fd20e32a9ef",
    "bytes": 185410,
    "sha256": "999ae92659e9a1b9dbb988d0dd4ca0b2af109dbca731a9866174e8284d707c8e"
  },
  "expected": {
    "path": "continuation/public_backward_retain_none_v1/saved-status-binding-v1/hosted-review.json",
    "blob_sha": "99546f137d566019bc44f64d98fa2f12587525f4",
    "bytes": 87772,
    "sha256": "ad17166a0a1bd33d2f4db711e8be80797bc035e74a2c29bcc7885f16917d4db5"
  }
};
  function canonical(x) { if (Array.isArray(x)) return x.map(canonical); if (x && typeof x === "object") { const y={}; for(const k of Object.keys(x).sort()) y[k]=canonical(x[k]); return y; } return x; }
  const encode=x=>JSON.stringify(canonical(x),null,2)+"\n";
  async function whole(p) { const raw=await IO.read(p), id=H.identity(raw); for(const k of ["blob_sha","bytes","sha256"]) if(id[k]!==p[k]) throw Error("entry complete fixed input "+p.path+" "+k); return raw; }
  const code=await whole(pins.review), input=JSON.parse(await whole(pins.input));
  const run=Function(code+";return runSavedStatusBindingReview;")();
  const actual=await run(IO,H,input);
  if(encode(actual)!==await whole(pins.expected)) throw Error("complete replay differs from sealed finding");
  return actual;
}
