function reproduceSourceV3(input) {
 const V = new Function(input.utils)();
 const need = (ok, message) => { if (!ok) throw Error(message); };
 const P = JSON.parse(input.original_payload);
 const M = JSON.parse(input.closure_manifest);
 const inverse = JSON.parse(input.request_inverse);
 const oldRequest = inverse.before;
 const oldCfg = JSON.parse(oldRequest.stdin);
 const oldIntent = JSON.parse(input.original_physical_intent);
 const aggregate = input.aggregate;
 const revision = JSON.parse(P.inline_files["block-parameter-v2/whole-source-inverse.json"].text);
 need(aggregate.split(revision.after.text).length === 2, "one full corrected fill body");
 const originalAggregate = aggregate.replace(revision.after.text, revision.before.text);
 need(V.sha256(originalAggregate) === "7fcb99d05c0a9349a0208e5c8b83741a1347e23d0f39644b8e138cf55bf76d2d", "exact original1565 reconstruction");
 const coreBuilder = new Function(input.core_generator + "\nreturn buildClosureRepairCore;")();
 const packageBuilder = new Function(input.package_generator + "\nreturn buildClosureSourcePackage;")();
 const verifier = new Function(input.verifier + "\nreturn verifyClosureRepair;")();
 const planBuilder = new Function(input.C_plan_generator + "\nreturn makeCreateOnlyPlan;")();
 const core = coreBuilder(V, P, M);
 const G = packageBuilder(V, P, oldCfg, oldRequest, oldIntent, core);
 const result = verifier(V, P, oldRequest, aggregate, originalAggregate, core, G);
 need(V.js(result) === input.actual_static_result, "complete original static result bytes");
 need(V.js(inverse) === V.js(G.request_inverse), "complete request inverse");
 const planText = V.canonical(planBuilder(V, G.fourC.files));
 need(V.sha256(planText) === "86e6c8392c07b680d53044b778fe107e7ed5637403e774e82f619a944f3fbb72", "exact immutable C plan");
 for (const row of G.fourC.files) {
  need(input.expected_four_C[row.kind] === row.text, "whole actual Git C body " + row.kind);
 }
 return { generated: G, static_result: result, exact_C_plan: planText };
}
