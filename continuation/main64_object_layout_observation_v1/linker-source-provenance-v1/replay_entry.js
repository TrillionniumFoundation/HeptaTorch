return async function replayFixedImage16LinkerSource(IO,H) {
  const fixed={
  "input": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/input.json",
    "blob_sha": "71056b6e4996422052f9d2582519e376030f5ba1",
    "bytes": 25302,
    "sha256": "fcf0f9442f0799240dac55ec5cfa7e98b25d6e6d3f9fc4962d918129471da068"
  },
  "review": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/review_source.js",
    "blob_sha": "e7bd0177162918d089744ce622c58a53afd8641d",
    "bytes": 28721,
    "sha256": "1155e4f910ddd47a74b0c2e1af8b4f20e2988ac9f6aaf9dd47188e65f256d6fa"
  },
  "finding": {
    "path": "continuation/main64_object_layout_observation_v1/linker-source-provenance-v1/findings.json",
    "blob_sha": "a43189f4134c728ea1bbd651ee8411761fcb9c65",
    "bytes": 116335,
    "sha256": "c99891c852c17c375a6922c5c1e10bed72e953c320302b64156bb4bab1938c10"
  }
};
  async function whole(p){const raw=await IO.read(p);const got=H.identity(raw);for(const k of ['blob_sha','bytes','sha256'])if(got[k]!==p[k])throw Error('whole entry binding '+p.path+' '+k);return raw;}
  const source=await whole(fixed.review);
  const expected=await whole(fixed.finding);
  const result=await Function(source)()(IO,H,{input:fixed.input});
  const raw=JSON.stringify(result,null,2)+'\n';
  if(raw!==expected)throw Error('complete source-provenance replay differs from sealed finding');
  return result;
};
