async function reviewSaved6SemanticPreparedSources(P){
"use strict";
const{D,UTF8,fixed,modules,rawByRole}=P,checks=[];
function check(name,ok,actual=null){checks.push({name,pass:!!ok,actual});if(!ok)throw Error("Saved6 source preparation: "+name);}
const eq=(name,a,b)=>check(name,D.same(a,b),a);
check("source-only review never invokes a complete Owner or actual artifact reader",true);
const C=fixed.contract,F=fixed.fixture,selection=fixed.selection;
eq("exact3445 source",C.source,{bytes:11342766,sha256:"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"});
eq("exact26483 Owner",C.required_Owner,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"});
check("fixed contract still has pending original planned identities",C.candidate_native===null&&C.actual_native_run===null&&C.actual_reference_run===null);
const originalFieldBlock=/TENSOR_FIELDS = \(([\s\S]*?)\)\n/.exec(rawByRole["application:qualify.py"]);check("whole original14field literal",!!originalFieldBlock);
eq("all14 fields in original order",D.FIELDS,[...originalFieldBlock[1].matchAll(/"([^"]+)"/g)].map(m=>m[1]));
for(const [name,text]of Object.entries(rawByRole))check("complete already-pinned source retained:"+name,typeof text==="string");
const a=modules.Binding.expectedABI(),o=modules.Binding.ownerProof(),imports=modules.Binding.ownerImports();
check("original69 ABI count",Object.keys(a.complete_functions).length===69);
check("all21 Owner import records",Object.keys(imports).length===21);
check("all3 Owner edits two inverses",o.whole_forward_and_two_inverses===true&&o.complete_three_source_edits.length===3);
const mathematical=modules.MathReview.review(F);eq("complete independent fixture mathematics",mathematical,D.parse(UTF8.encode(rawByRole["expected-math-result"])));
eq("frozen canonical math identity",D.identity(UTF8.encode(D.canonical(mathematical))),fixed.math_canonical_identity);
const indexed=modules.Index.index(UTF8.encode(rawByRole["application:fixtures.json"]),C.local_inputs["fixtures.json"].bytes);
let total=0;const arrays=indexed.array("cases",(item,context)=>{eq("whole lossless array item:"+context.index,item,F.cases[context.index]);total++;});check("whole22 streamed fixture items",total===22&&arrays.spans.length===22);
let commands=0,frames=0,owners=0,tensors=0,refusals=0,atomic=0,prefix=0;const policies=[];
for(let i=0;i<F.cases.length;i++){
 const item=F.cases[i],p=item.plan,s=modules.Prefix.selected(item);
 check("case index:"+i,p.index===i);check("full event population:"+i,p.complete_noninitial_event_templates.length===p.public_commands&&p.public_frames===p.public_commands+1);
 const negative=p.complete_noninitial_event_templates.filter(e=>e.expected_status!==0);
 check("whole error/Owner count:"+i,negative.length===p.refusals&&p.owner_observations===p.public_frames+2*p.refusals);
 check("complete tensor labels:"+i,p.complete_tensor_observation_labels.length===p.tensors&&new Set(p.complete_tensor_observation_labels).size===p.tensors);
 check("only explicit prefix policy:"+i,(s!==null)===(i===13||i===21));if(s){policies.push(i);check("prefix6 and complete c:"+i,s.expected_status===6&&s.opcode===57&&s.retain===1&&item.recipe.no_gradient_committed_on_refusal===false);eq("independent prefix bits:"+i,mathematical.complete_cases[i].complete_required_leaf_gradients.c.logical_hex,s.expected_tensor.logical_bytes_hex);}
 commands+=p.public_commands;frames+=p.public_frames;owners+=p.owner_observations;tensors+=p.tensors;refusals+=p.refusals;atomic+=p.refusals-(s?1:0);prefix+=s?1:0;
}
eq("all source planned per-cold populations",{public_commands:commands,public_frames:frames,owner_observations:owners,tensors,refusals,atomic_refusals:atomic,prefix_commits:prefix},C.planned_population.per_cold);
eq("all selected prefix policies",policies,[13,21]);
const created=modules.Created,case20=F.cases[20];
eq("whole original147 case insertion identity",created.insertionIdentity(case20.recipe),{bytes:1480,sha256:"f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f"});
const literalPins={a:{bytes:205,sha256:"a9dee4ac20e5a8f20a22bb544b268f172cee232f3cc22acabb9b65cace99eab9"},b:{bytes:205,sha256:"8c770e49446d4c6505a2f07f32ab8d417599c97564c4841415442d256f460621"},c:{bytes:175,sha256:"bec59150f5a684e9b1edcf115fd996172e55a2c0dfd3d2964545603bb5773d7c"}};
for(const [name,pin]of Object.entries(literalPins))eq("whole original147 literal:"+name,created.insertionIdentity(case20.recipe.inputs[name]),pin);
const all=modules.Reader.requirements(selection.chosen_files);check("full4861 availability is sufficient only to begin",all.all4861_original_members_available&&all.qualification==="HOLD"&&all.actual_semantic_counts===null);
const first=modules.Reader.requirements(selection.chosen_files.slice(0,4096));check("actual fixed01 cannot qualify full22",first.available_original_members===4096&&first.missing_original_members.length===765&&!first.all4861_original_members_available);
eq("all window2 paths preserve original exact order",first.missing_original_members.map(r=>r.path),selection.chosen_files.slice(4096).map(r=>r.path));check("all missing rows keep source-window ordinal",first.missing_original_members.every((r,i)=>r.window===2&&r.original_ordinal===4096+i));
let originalReads=0;const persisted=[];
const guard=await modules.Reader.receive({available:selection.chosen_files.slice(0,4096),readOriginal:async()=>{originalReads++;throw Error("missing guard must not read any archived input");},persist:async(name,raw,pin)=>{eq("whole missing-scope persisted pin",D.identity(UTF8.encode(raw)),pin);persisted.push({name,identity:pin});return{source_only:true};}});
check("missing765 guard exits without archived Owner/report processing",guard.status==="MISSING_REQUIRED_ORIGINAL_REPORT_BYTES"&&guard.qualification==="HOLD"&&originalReads===0&&persisted.length===1);
const members=Object.entries(fixed.wheel_anchor.members).filter(([n,v])=>v.kind==="file"&&n!==fixed.wheel_anchor.captured_core_members["original-wheel-RECORD"]);check("complete original12567 installed-member metadata basis",members.length===12567);
check("entire accepted3445 original image pinned",fixed.accepted_native_summary.reported_native_image.bytes===12734464&&fixed.accepted_native_summary.reported_native_image.sha256==="3e1c5d2dc5c58649af8ad20a379b108f5063002b88d314767da081c5143e65c3");
return{schema:"heptatorch.saved622.semantic.source-review.v1",status:"PASS_SOURCE_AND_FIXED_FIXTURE_PREPARATION_ONLY",checks:checks.length,complete_checks:checks,complete_fixed_inputs:P.input_receipts,complete_math_result:mathematical,complete_fixed_source_ABI:a,complete_fixed_Owner_derivation:o,complete_fixed_Owner_imports:imports,complete_fixture_array_scan:indexed.metadata(),complete_fixture_array_sink:arrays,complete_missing_window2:first,complete_missing_guard_result:guard,actual_application_report_semantics_executed:false,actual_owners_decoded:false,archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,runtime_qualified:false,qualification:"HOLD"};
}
return reviewSaved6SemanticPreparedSources;
