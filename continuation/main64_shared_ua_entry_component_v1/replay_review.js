return async function replaySharedEntryComponent(IO,H) {
"use strict";
const reviewer={
  "path": "continuation/main64_shared_ua_entry_component_v1/review_source.js",
  "blob_sha": "b00a5aac825105fff53cf10a986128c999bf0de9",
  "bytes": 14618,
  "sha256": "fb42a4cf934aaff55ad9ba289b03600b3b1b19b04230533fd6b20de9baaa028c"
};
const input={
  "path": "continuation/main64_shared_ua_entry_component_v1/input.json",
  "blob_sha": "8c83bb962df2f6598ef535626cdd12842f1fb6bf",
  "bytes": 7529,
  "sha256": "7ba3c1f4a2fd8728b4c479ff100e62583b9fd0eb2eeec6b5405c82bb51cb8164"
};
const expected={
  "path": "continuation/main64_shared_ua_entry_component_v1/review_source.json",
  "blob_sha": "99f3985a105c330526695a6dd9842d33384a5edd",
  "bytes": 37609,
  "sha256": "5ea737665b553c40a1279ee436b4734f77a8fcc9b8080aa5f7fd7fc2b3f2e041"
};
const raw=await IO.read(reviewer);
const id=H.identity(raw);
if(id.blob_sha!==reviewer.blob_sha||id.bytes!==reviewer.bytes||id.sha256!==reviewer.sha256)throw Error("reviewer whole identity");
const result=await Function(raw)()(IO,H,input);
const body=JSON.stringify(result,null,2)+"\n";
const sealed=await IO.read(expected);
if(body!==sealed)throw Error("complete sealed finding replay mismatch");
return result;
}
