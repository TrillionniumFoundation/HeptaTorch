function replayLegacy202VariableParentSourcePlan(completeFiles,identity){
"use strict";
const pins={
  "fixture.json": {
    "bytes": 1401,
    "sha256": "7725c1ce2e6caea8347474c2ea79202ddb725f7fdc6de8ada7ba67133dc3bf52"
  },
  "plan-builder.js": {
    "bytes": 10791,
    "sha256": "74e19469fed5ef9e96b0af60c35d8b9fb4d540fa1e6528c1350fba814dab4ee2"
  },
  "complete-public-plan.json": {
    "bytes": 68235,
    "sha256": "b117ea6021fa661ed4287af2b5a6e2425241c9360bc1bcab57126ede12798417"
  },
  "exact-math-review.js": {
    "bytes": 6313,
    "sha256": "e0a2c83a50bb1daa7cd6bcc5e8ce8a4cf8314c291da9b0825aa626744448389e"
  },
  "exact-math-review.json": {
    "bytes": 16512,
    "sha256": "ef3fad8f7ffa67a4b16155440699323dd266d795ae4900d6dffb402c1e7127a9"
  },
  "original-fixture-math-review.js": {
    "bytes": 5535,
    "sha256": "aef96689d495dde0ee433a63a01f002a9aec5b699730f0adbd95bacbad12b144"
  },
  "original-fixture-math-review.json": {
    "bytes": 13393,
    "sha256": "62f2687a8dfc0b321c9c97df2d63c14fa12fa8e7f84fddf8b8e3fc99ed3df023"
  },
  "complete-source-evidence.json": {
    "bytes": 1286442,
    "sha256": "d6b9b1af277b4336292ec2ecccd7c016cadae24fda39e217e1c214ecab6bf048"
  },
  "source-plan-review.js": {
    "bytes": 17650,
    "sha256": "0e57742405e2fa8055bf35f52293053e2c9a85330f6823f99ff530148c9741ee"
  },
  "source-plan-review.json": {
    "bytes": 501984,
    "sha256": "6fad6bbbf1d5dfb3049dbedfacf053cc82651c11ed815c4b346d5aa3c4d87843"
  },
  "README.md": {
    "bytes": 5824,
    "sha256": "495f2b4b79a210f71844dd94427ae5fe9a24611f2d88fd1fea8ba6f57bea94c3"
  }
};
for(const [name,pin]of Object.entries(pins)){const raw=completeFiles[name];if(typeof raw!=="string"||JSON.stringify(identity(raw))!==JSON.stringify(pin))throw Error("complete source-plan input pin "+name);}
const compile=(name,symbol)=>new Function(completeFiles[name]+";return "+symbol)();
const input={source_evidence:JSON.parse(completeFiles["complete-source-evidence.json"]),fixture:JSON.parse(completeFiles["fixture.json"]),plan:JSON.parse(completeFiles["complete-public-plan.json"]),build_plan:compile("plan-builder.js","buildLegacy202VariableParentPlan"),review_math:compile("exact-math-review.js","reviewLegacy202VariableParentMath"),review_original_fixture:compile("original-fixture-math-review.js","reviewOriginalCatStackFixtures"),expected_math:JSON.parse(completeFiles["exact-math-review.json"]),expected_original_fixture_math:JSON.parse(completeFiles["original-fixture-math-review.json"])};
const result=compile("source-plan-review.js","reviewLegacy202VariableParentSource")(input,identity);
if(JSON.stringify(result)!==JSON.stringify(JSON.parse(completeFiles["source-plan-review.json"])))throw Error("complete deterministic source-plan review differs");
return result;
}
