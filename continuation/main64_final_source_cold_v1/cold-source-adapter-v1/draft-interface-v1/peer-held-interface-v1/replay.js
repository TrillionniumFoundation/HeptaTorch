return async function replayFinalQPeer(IO,H) {
  const fixed={
  "reviewer": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/peer-held-interface-v1/review.js",
    "blob_sha": "85b8294dbb5ae6d9be96fa4ed46eab464c3aa80c",
    "bytes": 18758,
    "sha256": "72719f10f3f895e9e2cea42e6772fb670dab9941f1ac05e1111dd0d75e3477a2"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/peer-held-interface-v1/findings.json",
    "blob_sha": "9c185a77f48b3c17a5e08ace7ad049979d1d78fa",
    "bytes": 22108,
    "sha256": "57fa86455781bf8c5690958e446a4db37a654a846df52271557a5cc89bf67775"
  }
};
  function verify(raw,pin) { const got=H.identity(raw); if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole fixed peer input identity"); }
  const findingRaw=await IO.read(fixed.finding); verify(findingRaw,fixed.finding);
  const expected=JSON.parse(findingRaw);
  const pins=Object.fromEntries(expected.whole.map(({role,...pin})=>[role,pin]));
  const code=await IO.read(fixed.reviewer);verify(code,fixed.reviewer);
  const result=await Function(code)()(IO,H,{pins});
  if(JSON.stringify(result,null,2)+"\n"!==findingRaw)throw Error("complete independent peer finding differs from sealed original");
  return result;
};
