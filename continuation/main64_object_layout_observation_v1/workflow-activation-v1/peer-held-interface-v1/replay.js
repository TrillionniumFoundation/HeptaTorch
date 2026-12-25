return async function replayObserverActivationYamlPeer(IO,H){
"use strict";
const review={"path":"continuation/main64_object_layout_observation_v1/workflow-activation-v1/peer-held-interface-v1/review.js","blob_sha":"fd5aafbfbcfc7638588710dcd36ee11f731db2d5","bytes":18442,"sha256":"341e955a5502d40b5acfe61e54342efe9a633a66e2a0d2d63dd02b8bc4f9c01d"};
const finding={"path":"continuation/main64_object_layout_observation_v1/workflow-activation-v1/peer-held-interface-v1/findings.json","blob_sha":"d5cd48dcf8f667f6bcc55aa0003d31b3c3589edb","bytes":11305,"sha256":"383cde80c1020bf5c48626f9ab3fb48bba6ff40b83da3ce700a005d8f4a64892"};
const options={
  "roles": {
    "workflow": {
      "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
      "blob_sha": "13a8186a82e68d1c3519760326a2a2ae05517ee4",
      "bytes": 110970,
      "sha256": "b9c352465ca9885352b9f86b30b4ed6d3d003830d577123bfb9d0d9aa71546d5"
    },
    "oldWorkflow": {
      "path": ".github/workflows/hia-main4396-source-two-cold.yml",
      "blob_sha": "7de4f5e0a0e8775a0f1bad90d59286f9020d6e1c",
      "bytes": 107780,
      "sha256": "229dd06935ea9d0a34937f8928051873748c8db7da6b4c571e67a468fdfa2e36"
    },
    "derivation": {
      "path": "continuation/main64_object_layout_observation_v1/workflow-activation-v1/derivation.json",
      "blob_sha": "4b2aa6c6ac89bdba8ae90d354fed333697862171",
      "bytes": 389406,
      "sha256": "d37bdbe3aa4980d76b1cff0ce80ab2037f78ffd3fbcce9a0ab5a520016b5538f"
    },
    "outer": {
      "blob_sha": "8f77b58fb256bfcccfd6274e1c587d14b7377e40",
      "bytes": 23480,
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py",
      "sha256": "6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"
    },
    "preflight": {
      "blob_sha": "15decc1b76c7de274bd2a7a23c5c9490cd2a307e",
      "bytes": 7680,
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py",
      "sha256": "f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"
    },
    "input": {
      "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
      "bytes": 230349,
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
      "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
    }
  },
  "files": [
    {
      "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
      "blob_sha": "13a8186a82e68d1c3519760326a2a2ae05517ee4",
      "bytes": 110970,
      "sha256": "b9c352465ca9885352b9f86b30b4ed6d3d003830d577123bfb9d0d9aa71546d5"
    },
    {
      "path": ".github/workflows/hia-main4396-source-two-cold.yml",
      "blob_sha": "7de4f5e0a0e8775a0f1bad90d59286f9020d6e1c",
      "bytes": 107780,
      "sha256": "229dd06935ea9d0a34937f8928051873748c8db7da6b4c571e67a468fdfa2e36"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/workflow-activation-v1/derivation.json",
      "blob_sha": "4b2aa6c6ac89bdba8ae90d354fed333697862171",
      "bytes": 389406,
      "sha256": "d37bdbe3aa4980d76b1cff0ce80ab2037f78ffd3fbcce9a0ab5a520016b5538f"
    },
    {
      "blob_sha": "8f77b58fb256bfcccfd6274e1c587d14b7377e40",
      "bytes": 23480,
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py",
      "sha256": "6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"
    },
    {
      "blob_sha": "15decc1b76c7de274bd2a7a23c5c9490cd2a307e",
      "bytes": 7680,
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py",
      "sha256": "f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"
    },
    {
      "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
      "bytes": 230349,
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
      "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
    }
  ]
};
const code=await IO.read(review);const id=H.identity(code);
for(const k of ["blob_sha","bytes","sha256"])if(id[k]!==review[k])throw Error("complete review identity "+k);
const value=await Function("return "+code)()(IO,H,options);
const expected=await IO.read(finding);const check=H.identity(expected);
for(const k of ["blob_sha","bytes","sha256"])if(check[k]!==finding[k])throw Error("complete finding identity "+k);
if(JSON.stringify(value,null,2)+"\n"!==expected)throw Error("complete finite peer replay mismatch");
return value;
};
