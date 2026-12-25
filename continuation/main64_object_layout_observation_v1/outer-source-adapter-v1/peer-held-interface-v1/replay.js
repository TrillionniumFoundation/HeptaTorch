return async function replayObserverOuterInterface(IO,H){
"use strict";
const review={"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/peer-held-interface-v1/review.js","blob_sha":"feb3ab2818ac9a90112b1cd0eef13425a4cc577e","bytes":29389,"sha256":"d0c0d16f9fe79f547fbf0a9251f380d54269e53d056aafd285e11ec968805554"};
const finding={"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/peer-held-interface-v1/findings.json","blob_sha":"8cdc887fcd37d8edcb80bb030be8e909572f40c4","bytes":20605,"sha256":"fa6656872beabee910395ab81f5cd6ef2cdb0d0dd78726a4d33024c31f360a7a"};
const options={
  "schema": "heptatorch.observer-outer.independent-interface-review-input.v1",
  "roles": {
    "workflow": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py",
      "blob_sha": "8f77b58fb256bfcccfd6274e1c587d14b7377e40",
      "bytes": 23480,
      "sha256": "6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"
    },
    "preflight": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py",
      "blob_sha": "15decc1b76c7de274bd2a7a23c5c9490cd2a307e",
      "bytes": 7680,
      "sha256": "f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"
    },
    "input": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
      "bytes": 230349,
      "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
    },
    "derivation": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/complete-outer-derivation.json",
      "blob_sha": "df682127d7f00b15c122f8a59007befafc0cb56d",
      "bytes": 331542,
      "sha256": "2430349e6f39a2f47b2794123080f221eacf590d86ff37c65403a103816bc3e8"
    },
    "ready": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/READY-inactive-outer.json",
      "blob_sha": "cef79183bc99c4dee23fd938c5817d52ebacdbcd",
      "bytes": 171436,
      "sha256": "b26a04cb47efcc4fcd61b91c321708a34d4592c57a2aed99b12ec924b2831298"
    },
    "oldWorkflow": {
      "blob_sha": "aec896d8d0917d3fd88a973437f8797d50a51863",
      "bytes": 19132,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow.py",
      "sha256": "eec78a3b961c7262fda2ef188e7162728e0a76ba9a582cc469a3a16f65498b83"
    },
    "oldPreflight": {
      "blob_sha": "e3b45582660a5af72dbbd33238d40c4ebec21f60",
      "bytes": 7565,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/preflight.py",
      "sha256": "41775a4acaaf2f57ecfcae4ce95152db9b199c11464a946efb7cb42e8ed77f0f"
    },
    "oldInput": {
      "blob_sha": "0d2676793baf52641b349f267b972f58db6b6d90",
      "bytes": 225332,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow-input.json",
      "sha256": "ccde2af41f62610a855e45c9fc90cf038d2606db97913fc8420c38e3e824f36e"
    },
    "Q": {
      "blob_sha": "3023d0a41ccefad0a63e095a4d5ca0b1aa2d11d7",
      "bytes": 32152,
      "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/qualify_two_cold.py",
      "sha256": "af7fc3b2a533f6af4878d1ef1c6afef2b9a9bb4b10d5b22e53218ef5143d3571"
    },
    "QI": {
      "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
      "bytes": 162504,
      "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
      "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
    },
    "utility": {
      "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
      "bytes": 82855,
      "path": "continuation/integrated_root_seed_profile_v1/build.py",
      "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
    },
    "supervisor": {
      "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
      "bytes": 9586,
      "path": "tests/current_runtime_process.py",
      "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    },
    "parentSupervisor": {
      "blob_sha": "d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a",
      "bytes": 12929,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py",
      "sha256": "c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"
    },
    "emitter": {
      "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
      "bytes": 17618,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
      "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
    },
    "M": {
      "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py",
      "blob_sha": "8fd82d370e39fbde8b0c017e5bbfa3466d01c230",
      "bytes": 23114,
      "sha256": "b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"
    },
    "MI": {
      "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
      "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
      "bytes": 187302,
      "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
    }
  },
  "files": [
    {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py",
      "blob_sha": "8f77b58fb256bfcccfd6274e1c587d14b7377e40",
      "bytes": 23480,
      "sha256": "6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py",
      "blob_sha": "15decc1b76c7de274bd2a7a23c5c9490cd2a307e",
      "bytes": 7680,
      "sha256": "f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
      "bytes": 230349,
      "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/complete-outer-derivation.json",
      "blob_sha": "df682127d7f00b15c122f8a59007befafc0cb56d",
      "bytes": 331542,
      "sha256": "2430349e6f39a2f47b2794123080f221eacf590d86ff37c65403a103816bc3e8"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/READY-inactive-outer.json",
      "blob_sha": "cef79183bc99c4dee23fd938c5817d52ebacdbcd",
      "bytes": 171436,
      "sha256": "b26a04cb47efcc4fcd61b91c321708a34d4592c57a2aed99b12ec924b2831298"
    },
    {
      "blob_sha": "aec896d8d0917d3fd88a973437f8797d50a51863",
      "bytes": 19132,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow.py",
      "sha256": "eec78a3b961c7262fda2ef188e7162728e0a76ba9a582cc469a3a16f65498b83"
    },
    {
      "blob_sha": "e3b45582660a5af72dbbd33238d40c4ebec21f60",
      "bytes": 7565,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/preflight.py",
      "sha256": "41775a4acaaf2f57ecfcae4ce95152db9b199c11464a946efb7cb42e8ed77f0f"
    },
    {
      "blob_sha": "0d2676793baf52641b349f267b972f58db6b6d90",
      "bytes": 225332,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/workflow-input.json",
      "sha256": "ccde2af41f62610a855e45c9fc90cf038d2606db97913fc8420c38e3e824f36e"
    },
    {
      "blob_sha": "3023d0a41ccefad0a63e095a4d5ca0b1aa2d11d7",
      "bytes": 32152,
      "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/qualify_two_cold.py",
      "sha256": "af7fc3b2a533f6af4878d1ef1c6afef2b9a9bb4b10d5b22e53218ef5143d3571"
    },
    {
      "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
      "bytes": 162504,
      "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
      "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
    },
    {
      "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
      "bytes": 82855,
      "path": "continuation/integrated_root_seed_profile_v1/build.py",
      "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
    },
    {
      "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
      "bytes": 9586,
      "path": "tests/current_runtime_process.py",
      "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    },
    {
      "blob_sha": "d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a",
      "bytes": 12929,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py",
      "sha256": "c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"
    },
    {
      "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
      "bytes": 17618,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
      "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py",
      "blob_sha": "8fd82d370e39fbde8b0c017e5bbfa3466d01c230",
      "bytes": 23114,
      "sha256": "b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"
    },
    {
      "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
      "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
      "bytes": 187302,
      "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
    }
  ]
};
const code=await IO.read(review);const actual=H.identity(code);
for(const k of ["blob_sha","bytes","sha256"])if(actual[k]!==review[k])throw Error("complete peer program identity "+k);
const result=await Function("return "+code)()(IO,H,options);
const expected=await IO.read(finding);
if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete independently replayed peer result differs");
const observed=H.identity(expected);for(const k of ["blob_sha","bytes","sha256"])if(observed[k]!==finding[k])throw Error("complete peer finding identity "+k);
return result;
};
