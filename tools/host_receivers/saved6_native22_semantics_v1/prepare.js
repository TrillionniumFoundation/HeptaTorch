async function prepareSaved6SemanticRuntime(manifestRaw,readGitRawString,U,onInput){
"use strict";
const expectedManifest={"bytes":21484,"sha256":"394771282847aab99cf7026ec6e26e82b340f570facc15a3e1dc0f5ed2427334"};
if(typeof manifestRaw!=="string"||JSON.stringify(U.identity(manifestRaw))!==JSON.stringify(expectedManifest))throw Error("complete frozen semantic input manifest");
const m=JSON.parse(manifestRaw);
if(m.schema!=="heptatorch.saved622.semantic.fixed-inputs.v1"||m.repository!=="TrillionniumFoundation/HeptaTorch"||m.files.length!==56||new Set(m.files.map(r=>r.role)).size!==56||new Set(m.files.map(r=>r.blob)).size!==56)throw Error("exact complete56 fixed source inputs");
const raw=Object.create(null),receipts=[];
for(const row of m.files){
 if(!/^[0-9a-f]{40}$/.test(row.blob)||!Number.isSafeInteger(row.bytes)||row.bytes<1||!/^[0-9a-f]{64}$/.test(row.sha256))throw Error("exact input pin");
 const text=await readGitRawString(row.blob);
 if(typeof text!=="string"||JSON.stringify(U.identity(text))!==JSON.stringify({bytes:row.bytes,sha256:row.sha256}))throw Error("complete input "+row.role);
 raw[row.role]=text;const receipt={role:row.role,blob:row.blob,bytes:row.bytes,sha256:row.sha256};receipts.push(receipt);
 if(onInput)await onInput(JSON.stringify(receipt));
}
const UTF8=new Function(raw.utf8+"\nreturn createStrictUtf8;")()();
const J=new Function(raw.json)(),arraySink=new Function(raw.array_sink)();
const ZIP=new Function(raw.codec+"\nreturn createReceiptZipCodec;")()();
function module(name){return new Function(raw["module:"+name])();}
const D=module("data-core")(U,J,UTF8,ZIP);
const parsed=role=>D.parse(UTF8.encode(raw[role]));
const fixed={contract:parsed("application-contract"),fixture:parsed("application:fixtures.json"),selection:parsed("selection"),contract_identity:U.identity(raw["application-contract"]),
 native_contract:parsed("basis:native-contract.json"),plan:parsed("basis:complete-plan.json"),plan_identity:U.identity(raw["basis:complete-plan.json"]),
 accepted_native_summary:parsed("native-actual:actual-summary.json"),accepted_native_replay:parsed("native-actual:root-complete-replay.json"),
 observer_source:raw["application:observer.py"],source_binding:parsed("application:source-binding.json"),
 native_publication:"5542646339a85d4ff4fc671d3806de645769cbfa",
 original_common_path:"tools/current_runtime/current_f32_small_reduce_validation_v1/common.py",original_common_identity:U.identity(raw["basis:original-common.py"]),
 oracle_lock:parsed("basis:compatibility/pytorch-oracle-lock.json"),wheel_anchor:parsed("basis:compatibility/pytorch-official-wheel-members.json"),
 wheel_anchor_identity:U.identity(raw["basis:compatibility/pytorch-official-wheel-members.json"]),math_canonical_identity:m.expected_math_canonical_identity};
const C=fixed.contract;
for(const r of m.files)if(r.role.startsWith("application:"))D.eq({bytes:r.bytes,sha256:r.sha256},C.local_inputs[r.role.slice(12)],"fixed entire application source "+r.role);
for(const r of m.files)if(r.role.startsWith("basis:tests/")||r.role.startsWith("basis:compatibility/"))D.eq({bytes:r.bytes,sha256:r.sha256},C.original_stage_inputs[r.role.slice(6)],"complete original baseline source "+r.role);
D.eq(fixed.source_binding.current,C.source,"whole current3445 bridge");D.eq(fixed.source_binding.Owner,C.required_Owner,"whole actual Owner bridge");D.eq(fixed.native_contract.candidate,C.source,"same independent gate source");
function frozen(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))frozen(x);Object.freeze(v);}return v;}
frozen(fixed);Object.freeze(raw);
const Prefix=module("prefix-review")(D),Created=module("created-leaf-review")(D,UTF8),Cases=module("case-review")(D,Prefix,Created),
 Index=module("report-index")(D,arraySink,UTF8),Reference=module("reference-review")(D,Prefix),
 Binding=module("binding-review")(D,UTF8,fixed),Custody=module("custody-review")(D,UTF8,fixed),MathReview=module("math")(D);
const Reader=module("semantic-reader")(D,Index,Cases,Reference,Binding,Custody,MathReview,UTF8,fixed);
return Object.freeze({D,UTF8,fixed,rawByRole:raw,input_receipts:frozen(receipts),modules:Object.freeze({Prefix,Created,Cases,Index,Reference,Binding,Custody,MathReview,Reader}),requirements:Reader.requirements,receive:Reader.receive});
}
return prepareSaved6SemanticRuntime;
