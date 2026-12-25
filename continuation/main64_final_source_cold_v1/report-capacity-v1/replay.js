return async function replayReportCapacity(IO,H) {
const fixed={
  "review": {
    "path": "continuation/main64_final_source_cold_v1/report-capacity-v1/review.js",
    "blob_sha": "67d7a138f0c2d18dcd275e0696a594cfb59b43f5",
    "bytes": 13272,
    "sha256": "1e125fd70af7408d19abc5ae829bf56ec19e4f5dd66e91e2fcb1a530c459b0de"
  },
  "analysis": {
    "path": "continuation/main64_final_source_cold_v1/report-capacity-v1/analysis.json",
    "blob_sha": "95eb46cb7117fb07bcdea8439899ebc8bd0a9bff",
    "bytes": 19246,
    "sha256": "22f78de3a108622441cf991e5f398111a4c247f560b010a72113551df11d5e50"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/report-capacity-v1/findings.json",
    "blob_sha": "aafc14653570ce40800fc6f4d903b3c09bcc5d79",
    "bytes": 12007,
    "sha256": "0b0c67f9c5597a94f38c7363aace161b16362ca3d02af8fba825c777e85642b5"
  }
};
function verify(raw,pin){const got=H.identity(raw);for(const key of ["blob_sha","bytes","sha256"])if(got[key]!==pin[key])throw Error("complete capacity artifact identity");}
const code=await IO.read(fixed.review);verify(code,fixed.review);
const sealed=await IO.read(fixed.finding);verify(sealed,fixed.finding);
const observed=await Function(code)()(IO,H,{analysis:fixed.analysis});
if(JSON.stringify(observed,null,2)+"\n"!==sealed)throw Error("entire capacity finding differs from sealed source mapping");
return observed;
};
