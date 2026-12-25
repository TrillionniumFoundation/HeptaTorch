"use strict";
async function runLegacyNativeWorkflowPathReview(IO,H) {
 const pins={
  "review": {
    "path": "continuation/legacy_native_workflow_paths_v1/review.js",
    "blob_sha": "23277b18de2fa2939c3dcbcad38bdccb59f78b1f",
    "bytes": 18612,
    "sha256": "d4b44886289e925b158524cceae91b9329247266d2a12085ff6a36e0bb23ffdb"
  },
  "input": {
    "path": "continuation/legacy_native_workflow_paths_v1/review-input.json",
    "blob_sha": "7f040999eaa9c53fd11d327659e7fc406e7df086",
    "bytes": 202026,
    "sha256": "62e3cf3437334c855be970f5e37b238db4592ba803ef9e42dd54e3786635d653"
  },
  "finding": {
    "path": "continuation/legacy_native_workflow_paths_v1/complete-static-finding.json",
    "blob_sha": "ebd86ed90d07815f955e6fdf3ffb1630b9c48ef6",
    "bytes": 239751,
    "sha256": "2d55e4f091a51f93f6eeb67504fcae2ca153d87b2a801ae10616dae78572e9de"
  }
};
 const raw={};
 for(const key of ["review","input","finding"]){
  raw[key]=await IO.read(pins[key]);
  const got=H.identity(raw[key]);
  for(const field of ["blob_sha","bytes","sha256"])if(got[field]!==pins[key][field])throw new Error("Complete "+key+" identity differs");
 }
 const review=Function(raw.review+"\nreturn reviewLegacyNativeWorkflowPaths;")();
 const result=await review(IO,H,JSON.parse(raw.input));
 const encoded=JSON.stringify(result,null,2)+"\n";
 if(encoded!==raw.finding)throw new Error("Complete independent legacy trigger finding differs");
 return result;
}
