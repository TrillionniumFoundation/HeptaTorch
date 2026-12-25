return async function replayClosedRoundIndependentInterface(IO,H) {
 const reviewer={"path":"continuation/main_f32_closed_round_functions_v1/peer-independent-interface-v1/review.js","blob_sha":"b82fd5ffdbdd03165541b96ab905310ece8727f7","bytes":19892,"sha256":"bb43f7048a8bf6c92a1f92c4688a06813dd9d81a0b0cdb563ffd7c724e0a47a1"};
 const expected={"path":"continuation/main_f32_closed_round_functions_v1/peer-independent-interface-v1/findings.json","blob_sha":"3c9474357dfe092f5f8b9b3204b117a688ea8a7b","bytes":44543,"sha256":"69c96cae9a4f17bce5327c9910c6d4f285876b59e1ecbd85ba090074353ad8dc"};
 const r=await IO.read(reviewer), sealed=await IO.read(expected);
 function exact(raw,p){const i=H.identity(raw);if(!["blob_sha","bytes","sha256"].every(k=>i[k]===p[k]))throw Error("closed-round peer whole identity "+p.path);}
 exact(r,reviewer);exact(sealed,expected);
 const review=Function(r+";return reviewClosedRoundStaticInterface")();
 const actual=await review(IO,H), raw=JSON.stringify(actual,null,2)+"\n";
 if(raw!==sealed)throw Error("complete limited static finding differs");
 return actual;
};
