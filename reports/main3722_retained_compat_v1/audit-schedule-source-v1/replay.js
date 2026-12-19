function replayMain3722RetainedAuditSchedule(files) {
 const I=new Function(files["identity.js"])();
 const pins={
  "fixed-input.json": {
    "bytes": 70178,
    "sha256": "a08457043573512b7f569270377a83f849b9046a87903fce55f911b826ac9e0e"
  },
  "derive.js": {
    "bytes": 9778,
    "sha256": "84361a2334ab961762d89c37d1dc0c912b5a9693bd594493f5c40df41fed55d8"
  },
  "primitives.js": {
    "bytes": 8296,
    "sha256": "e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"
  },
  "identity.js": {
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "audit.fragment.hepta": {
    "bytes": 17538,
    "sha256": "f16d1485554ba307c1878a1966a9c8b6a0c36cbd418a232e122405495bc3f8bc"
  },
  "source-review.json": {
    "bytes": 37321,
    "sha256": "9ed11c63a395e037e430c067d6e9715e975efbab1ed475bf4dbfa2f6de38475e"
  },
  "README.md": {
    "bytes": 3472,
    "sha256": "d63de67ca1397e5a66f22c94f3290e134d115307749c3220b461d5d5c2d4bbfb"
  }
};
 for(const [name,pin] of Object.entries(pins)){
  if(typeof files[name]!=="string"||JSON.stringify(I.identity(files[name]))!==JSON.stringify(pin))throw Error("audit schedule input pin: "+name);
 }
 const P=new Function(files["primitives.js"]+"\nreturn makeRetainProductionReviewPrimitives;")()(I.identity);
 const derive=new Function(files["derive.js"]+"\nreturn deriveMain3722RetainedAuditSchedule;")();
 const result=derive(files["fixed-input.json"],I.identity,P);
 const raw=JSON.stringify(result.report,null,2)+"\n";
 if(raw!==files["source-review.json"])throw Error("complete source review mismatch");
 const fragment="hia-asm.v1 hepta.hia.program.v8 main3722_retained_audit_fragment\n"+result.complete_candidate_body;
 if(fragment!==files["audit.fragment.hepta"])throw Error("complete audit fragment mismatch");
 return {schema:"heptatorch.main3722.retained-audit-schedule-replay.v1",status:result.report.status,checks:result.report.checks,report:I.identity(raw),fragment:I.identity(fragment),current_source:result.report.current_source,whole_aggregate_composed:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
