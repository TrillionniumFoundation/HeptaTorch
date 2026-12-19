function generateSignedZeroTensorCases(input,U){
 "use strict";
 const S=new Function("return ("+input.complete_state_source+");")()(input,U);
 const T="tools/public_tensor_autograd_frontend_v1/",N="tests/public_tensor_autograd_frontend_v1/",R="tests/public_tensor_autograd_reference_v1/";
 const G=new Function("return ("+input.complete_fixture_generator+");")();
 const ext=G(S.parents[N+"autograd-fixtures.json"],U),counts=ext.counts;
 S.need(JSON.stringify(counts)===JSON.stringify({cases:28,actions:295,captures:158,refusals:4,host_rejections:10}),"exact appended cases/counts");
 for(const p of [N+"autograd-fixtures.json",R+"fixtures.json"])S.whole(p,ext.raw,"append two signed-zero fixtures; preserve all prior cases");
 const helper=input.complete_expected_helper;
 for(const p of [N+"observe.py",N+"readback.py",R+"reference.py",R+"read.py"]){
  const anchor=p===N+"observe.py"?"\ndef observe(args):":p===N+"readback.py"?"\ndef request(raw, magic, c):":p===R+"reference.py"?"\ndef observe(args):":"\ndef observation(c, output, row, label, expected, reads):";
  let actual=anchor;
  if(p===N+"readback.py")actual="\ndef request(raw, magic, c):";
  // Exact current function anchors are fixed in the complete input.
  actual=input.complete_helper_anchors[p];
  S.edit(p,actual,"\n"+helper+actual,"insert strict expected-only binary32 decoder "+p);
 }
 const edits=[
  [N+"observe.py",'raw == binary(expected["values"])','raw == expected_binary(expected)'],
  [N+"readback.py",'wanted, actual = bits(expected["values"]), bytearray()','wanted, actual = expected_binary(expected), bytearray()'],
  [R+"reference.py",'logical == binary(expected["values"])','logical == expected_binary(expected)'],
  [R+"read.py",'raw == binary(expected["values"]) == bytes.fromhex(data["logical_values_hex"])','raw == expected_binary(expected) == bytes.fromhex(data["logical_values_hex"])']
 ];
 for(const[p,a,b]of edits)S.edit(p,a,b,"expected side only; original actual bytes remain exact");
 function line(p,before,after){S.edit(p,before,after,"updated complete additive population "+p);}
 line(N+"readback.py",'len(captures) == len(expected_raw_captures) == 142,','len(captures) == len(expected_raw_captures) == 158,');
 line(N+"readback.py",'"all 142 whole observations, including every original capture"','"all 158 whole observations, including every original capture"');
 line(N+"readback.py",'native_sessions=6, actual_complete_math_cases=52, actual_fixture_actions=530,','native_sessions=6, actual_complete_math_cases=56, actual_fixture_actions=590,');
 line(N+"readback.py",'actual_native_refusals=8, actual_public_observations=284,','actual_native_refusals=8, actual_public_observations=316,');
 line(R+"reference.py",'len(report["cases"]) == 26 and sum(len(row["actions"]) for row in report["cases"]) == 265','len(report["cases"]) == 28 and sum(len(row["actions"]) for row in report["cases"]) == 295');
 line(R+"reference.py",'len(report["captures"]) == 142 and len(exceptions) == 4','len(report["captures"]) == 158 and len(exceptions) == 4');
 line(R+"reference.py",'complete_cases=26, complete_actions=265, complete_captures=142,','complete_cases=28, complete_actions=295, complete_captures=158,');
 line(R+"read.py",'len(report["cases"]) == len(fixture["cases"]) == 26','len(report["cases"]) == len(fixture["cases"]) == 28');
 line(R+"read.py",'len(captures) == report["complete_captures"] == 142','len(captures) == report["complete_captures"] == 158');
 line(R+"read.py",'report["complete_cases"] == 26 and report["complete_actions"] == 265','report["complete_cases"] == 28 and report["complete_actions"] == 295');
 line(R+"read.py",'sum(len(row["actions"]) for row in report["cases"]) == 265','sum(len(row["actions"]) for row in report["cases"]) == 295');
 line(R+"read.py",'captures=captures, cases=26, actions=265,','captures=captures, cases=28, actions=295,');
 line(N+"qualify.py",'current["actual_complete_math_cases"] == 52','current["actual_complete_math_cases"] == 56');
 line(N+"qualify.py",'current["actual_fixture_actions"] == 530','current["actual_fixture_actions"] == 590');
 line(N+"qualify.py",'current["actual_public_observations"] == 284','current["actual_public_observations"] == 316');
 line(N+"qualify.py","all original sixteen plus ten appended trajectories and complete native lifetimes on both images","all original twenty-six plus two signed-zero trajectories and complete native lifetimes on both images");
 line(N+"qualify.py",'len(refs) == 142','len(refs) == 158');
 line(N+"qualify.py",'len(captures) == 142 and received["actual_native_refusals"] == 4','len(captures) == 158 and received["actual_native_refusals"] == 4');
 line(N+"qualify.py",'actual_native_observations=284, actual_reference_observations=142,','actual_native_observations=316, actual_reference_observations=158,');
 line(N+"qualify.py",'original_baseline_cases=16, autograd_cases=52, original_reference_predicates=11,','original_baseline_cases=16, autograd_cases=56, original_reference_predicates=11,');
 line(N+"check.py",'len(autograd["cases"]) == 26','len(autograd["cases"]) == 28');
 line(N+"check.py",'sum(len(row["actions"]) for row in autograd["cases"]) == 265','sum(len(row["actions"]) for row in autograd["cases"]) == 295');
 const a='    extension = derivations["basic_operations_extension"]\n';
 const b=`    signed_zero = derivations["signed_zero_extension"]
    signed_zero_parent_raw = signed_zero["complete_parent_fixture"].encode("utf-8")
    signed_zero_parent = c.decode(signed_zero_parent_raw)
    c.need(c.identity(signed_zero_parent_raw) == signed_zero["parent_fixture_identity"]
           and len(signed_zero_parent["cases"]) == 26
           and autograd["cases"][:26] == signed_zero_parent["cases"]
           and autograd["host_rejections"] == signed_zero_parent["host_rejections"]
           and autograd["lifetime"] == signed_zero_parent["lifetime"]
           and autograd["native_final_audit"] == signed_zero_parent["native_final_audit"],
           "all original twenty-six cases and every prior boundary remain complete")
    c.need(autograd["signed_zero_extension"]["appended_case_names"] ==
               ["mul_relu_negative_weight_signed_zero", "relu_negative_upstream_selects_positive_zero"]
           and [row["name"] for row in autograd["cases"][26:]] ==
               autograd["signed_zero_extension"]["appended_case_names"]
           and signed_zero["actual_values_normalized"] is False,
           "two explicit signed-zero cases; actual raw values are never normalized")
`+a;
 S.edit(N+"check.py",a,b,"bind exact current26 parent and only two appended signed-zero cases");
 const oldFixture=U.identity(S.parents[N+"autograd-fixtures.json"]),newFixture=U.identity(ext.raw);
 S.edit(R+"common.py",oldFixture.sha256,newFixture.sha256,"whole signed-zero fixture SHA in reference");
 S.edit(R+"common.py",'contract["fixture"]["bytes"] == '+oldFixture.bytes,'contract["fixture"]["bytes"] == '+newFixture.bytes,"whole signed-zero fixture length in reference");
 const oldCommon=U.identity(S.parents[R+"common.py"]),newCommon=U.identity(S.files[R+"common.py"]);
 for(const p of [R+"reference.py",R+"read.py",R+"run.py"])S.edit(p,oldCommon.sha256,newCommon.sha256,"new complete reference helper pin");
 S.json(R+"source-contract.json",v=>{
  v.fixture=newFixture;for(const p of Object.keys(v.complete_reference_files))v.complete_reference_files[p]=U.identity(S.files[p]);
  v.finite_population={cases:28,actions:295,captures:158,semantic_refusals:4,native_host_only_boundaries:10};
  v.signed_zero_extension={parent_publication:input.parent_commit,parent_case_count:26,additional_case_count:2,expected_field:"values_binary32_hex",actual_raw_values_unchanged:true,nonzero_expected_values_unchanged:true,actual_reference_executed:false};
 },"reference full pins and exact additive population");
 S.edit(T+"README.md","The complete fixture now has 26 trajectories and 265 source-owned actions. The","The complete fixture now has 28 trajectories and 295 source-owned actions. The","document expanded full population");
 S.edit(T+"README.md","All 142 public captures per side","All 158 public captures per side","document complete raw capture population");
 S.edit(T+"README.md","executes the same 26 fixture trajectories\nand 142 captures.","executes the same 28 fixture trajectories\nand 158 captures.","same full native/reference population");
 const marker="are recovered from the actual original request/response bytes.\n";
 S.edit(T+"README.md",marker,marker+`
Two further cases preserve all 26 prior trajectories and their exact actions.
The negative-weight composition checks gradient [+0, -0, 2, -1], including the
held gradient after binding clear and parent release. The negative-upstream
ReLU case checks [+0, +0, -4]. Optional \`values_binary32_hex\` records exact
little-endian expected bits so JSON regeneration cannot erase a zero sign.
Each of the four original value readers admits this field only when its
complete length matches and every changed word differs solely in zero sign.
Actual native/reference payloads and their byte-for-byte comparison are
unchanged. The fixed HIA and Torch source analysis predicts these results;
the appended native and Torch cases still require actual execution.
`,"explicit bit expectations and actual qualification boundary");
 const d=JSON.parse(S.files[T+"source-derivations.json"]);
 for(const[p,delta]of Object.entries(S.edits)){
  if(p===R+"source-contract.json")continue;
  let r=d.complete_file_derivations[p];
  S.need(!!r&&r.complete_current===S.parents[p],"complete prior derivation endpoint "+p);
  r.complete_edits.push(...delta);r.complete_current=S.files[p];r.current_identity=U.identity(S.files[p]);
 }
 d.signed_zero_extension={schema:"heptatorch.public-tensor-signed-zero-source-extension.v1",parent_publication:input.parent_commit,complete_parent_fixture:S.parents[N+"autograd-fixtures.json"],parent_fixture_identity:oldFixture,original_cases:26,additional_cases:2,actual_values_normalized:false,expected_decoder:U.identity(helper),source_analysis:input.source_analysis,Runtime_unchanged:true,HIA_unchanged:true,Owner_unchanged:true,actual_native_or_Torch_execution:false};
 S.whole(T+"source-derivations.json",JSON.stringify(d,null,2)+"\n","retain all earlier derivations and append exact signed-zero inverses");
 S.json(T+"contract.json",v=>{
  for(const p of Object.keys(v.production_files))if(S.files[p])v.production_files[p]=U.identity(S.files[p]);
  Object.assign(v.planned_finite_application,{autograd_cases_per_side:28,fixture_actions_per_side:295,public_captures_per_side:158,appended_cases_per_side:12});
  v.autograd_fixture=newFixture;v.reference_contract=U.identity(S.files[R+"source-contract.json"]);v.source_derivations=U.identity(S.files[T+"source-derivations.json"]);
  Object.assign(v.planned_reference,{complete_cases:28,complete_actions:295,complete_captures:158,reference_contract:v.reference_contract});
  v.signed_zero_extension={parent_publication:input.parent_commit,complete_original_26_cases_preserved:true,additional_cases:2,additional_actions:30,additional_captures:16,optional_expected_field:"values_binary32_hex",all_actual_binary32_bytes_preserved:true,Runtime_unchanged:true,HIA_and_Owner_unchanged:true,original_execution_limits_unchanged:true,actual_native_or_Torch_execution:false};
 },"all current production pins and original runtime/source/budget identities");
 const wf=".github/workflows/hia-public-tensor-autograd-frontend.yml";
 for(const p of Object.keys(S.edits)){
  if(p===wf)continue;
  S.edit(wf,JSON.stringify(p)+":"+JSON.stringify(U.identity(S.parents[p])),JSON.stringify(p)+":"+JSON.stringify(U.identity(S.files[p])),"exact workflow complete source pin "+p);
 }
 S.need((S.files[wf].slice(S.files[wf].indexOf("    steps:\n")).match(/^      -(?: |$)/gm)||[]).length===57,"same complete57 workflow steps");
 const result=S.finish();result.schema="heptatorch.public-tensor-signed-zero-source-derivation.v1";result.population=counts;result.complete_expected_helper=helper;return result;
}