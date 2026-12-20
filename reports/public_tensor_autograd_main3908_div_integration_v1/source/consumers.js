function composeDivisionConsumers(input,U){
"use strict";
const {N,T,R}=input.paths,B=input.complete_before,A={},edits=[],checks=[];
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const changed=[T+"/observe.py",T+"/readback.py",R+"/common.py",R+"/reference.py",R+"/read.py",R+"/run.py",T+"/qualify.py"];
for(const p of changed){need(typeof B[p]==="string","complete consumer before "+p);A[p]=B[p];}
function edit(p,b,a,label){need(A[p].split(b).length===2,"single source edit "+label);const offset=A[p].indexOf(b),before_whole=U.identity(A[p]);A[p]=A[p].slice(0,offset)+a+A[p].slice(offset+b.length);edits.push({path:p,label,offset,before:b,after:a,before_whole,after_whole:U.identity(A[p])});}
function addBlock(p,start,end,derive,label){const s=A[p],a=s.indexOf(start),b=s.indexOf(end,a+start.length);need(a>=0&&b>a,"complete action block "+label);const block=s.slice(a,b);edit(p,block,block+derive(block),label);}
function divText(s){return s.replaceAll('op == "sub"','op == "div"').replaceAll('op == "sub_refusal"','op == "div_refusal"').replaceAll('action["op"] == "sub_refusal"','action["op"] == "div_refusal"').replaceAll(".sub(", ".div(").replaceAll("] - objects","] / objects").replaceAll("subtraction","division").replaceAll("subtract","divide").replaceAll(" sub "," div ").replaceAll("/sub-metadata","/div-metadata").replaceAll("(2, 2, roles","(2, 4, roles");}
addBlock(T+"/observe.py",'            elif op == "sub":\n','            elif op == "mul":\n',divText,"append native Div ordinary method/operator");
addBlock(T+"/observe.py",'            elif op == "sub_refusal":\n','            elif op == "mul_refusal":\n',divText,"append complete Div shape refusal and whole Owner rollback");
const hostStart='                host_refusal("non_tensor_sub"',hostEnd='                foreign.close()';
addBlock(T+"/observe.py",hostStart,hostEnd,s=>s.replaceAll("_sub","_div").replaceAll(".sub(", ".div(").replaceAll("x - [1]","x / [1]").replaceAll("seed - x","seed / x"),"append six Div host boundaries without native requests");
addBlock(T+"/readback.py",'        elif op == "sub":\n','        elif op == "mul":\n',divText,"consume exact public2 operation4 words and complete metadata");
addBlock(T+"/readback.py",'        elif op == "sub_refusal":\n','        elif op == "mul_refusal":\n',divText,"consume original error2 and complete Div Owner rollback");
const hostBefore='    c.need(host[25]["native_frames_before"] == host[25]["native_frames_after"] == [primary.at],\n           "closed subtraction operator sends no native request")\n';
const hostAdded='    for row in host[26:30]:\n        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n               "local division type/closed boundaries send no native request")\n    c.need(host[30]["native_frames_before"] == host[30]["native_frames_after"] == [primary.at, secondary.at],\n           "cross-Owner division sends no request to either process")\n    c.need(host[31]["native_frames_before"] == host[31]["native_frames_after"] == [primary.at],\n           "closed division operator sends no native request")\n';
edit(T+"/readback.py",hostBefore,hostBefore+hostAdded,"append six actual Div host frame boundaries");
for(const[b,a,label]of[
 ['len(host) == 26','len(host) == 32','all32 host refusals'],
 ['len(expected_raw_captures) == 402','len(expected_raw_captures) == 468','all468 complete native captures'],
 ['"all 402 whole observations','"all 468 whole observations','honest capture label'],
 ['wanted_refusals == [5, 2, 5, 2, 2, 10, 2]','wanted_refusals == [5, 2, 5, 2, 2, 10, 2, 2]','fixed seven prefix plus independent eighth native refusal'],
 ['actual_native_sessions=3, actual_native_refusals=7','actual_native_sessions=3, actual_native_refusals=8','one-side eight actual refusals'],
 ['actual_complete_math_cases=112, actual_fixture_actions=1468','actual_complete_math_cases=128, actual_fixture_actions=1718','two-image entire fixture census'],
 ['actual_native_refusals=14, actual_public_observations=804','actual_native_refusals=16, actual_public_observations=936','two-image refusal and observation census']
])edit(T+"/readback.py",b,a,label);
const parentFixture=input.parent_fixture_identity,fixture=input.current_fixture_identity;
edit(R+"/common.py",parentFixture.sha256,fixture.sha256,"bind exact complete64 fixture SHA");
edit(R+"/common.py",'contract["fixture"]["bytes"] == '+parentFixture.bytes,'contract["fixture"]["bytes"] == '+fixture.bytes,"bind exact complete64 fixture bytes");
addBlock(R+"/reference.py",'            elif op == "sub":\n','            elif op == "mul":\n',divText,"real pinned Torch .div or division operator");
addBlock(R+"/reference.py",'            elif op == "sub_refusal":\n','            elif op == "mul_refusal":\n',divText,"full original Torch shape refusal and leaf bindings for Div");
addBlock(R+"/read.py",'            elif action["op"] == "sub_refusal":\n','            elif action["op"] == "mul_refusal":\n',divText,"read complete reference Div refusal without weakened predicates");
const referenceEdits=[
 ['len(report["cases"]) == 56','len(report["cases"]) == 64'],
 ['sum(len(row["actions"]) for row in report["cases"]) == 734','sum(len(row["actions"]) for row in report["cases"]) == 859'],
 ['len(report["captures"]) == 402 and len(exceptions) == 7','len(report["captures"]) == 468 and len(exceptions) == 8'],
 ['complete_cases=56, complete_actions=734, complete_captures=402','complete_cases=64, complete_actions=859, complete_captures=468']
];
for(const[b,a]of referenceEdits)edit(R+"/reference.py",b,a,"complete reference population "+b);
for(const[b,a]of [
 ['len(fixture["cases"]) == 56','len(fixture["cases"]) == 64'],
 ['report["complete_captures"] == 402','report["complete_captures"] == 468'],
 ['report["complete_cases"] == 56 and report["complete_actions"] == 734','report["complete_cases"] == 64 and report["complete_actions"] == 859'],
 ['sum(len(row["actions"]) for row in report["cases"]) == 734','sum(len(row["actions"]) for row in report["cases"]) == 859'],
 ['len(exceptions) == 7','len(exceptions) == 8'],
 ['captures=captures, cases=56, actions=734','captures=captures, cases=64, actions=859']
])edit(R+"/read.py",b,a,"complete reference reader population "+b);
const oldCommon=U.identity(B[R+"/common.py"]).sha256,newCommon=U.identity(A[R+"/common.py"]).sha256;
for(const p of [R+"/reference.py",R+"/read.py",R+"/run.py"])edit(p,oldCommon,newCommon,"whole current reference helper "+p);
for(const[b,a]of [
 ['current["actual_complete_math_cases"] == 112 and current["actual_fixture_actions"] == 1468','current["actual_complete_math_cases"] == 128 and current["actual_fixture_actions"] == 1718'],
 ['current["actual_public_observations"] == 804 and current["actual_native_refusals"] == 14','current["actual_public_observations"] == 936 and current["actual_native_refusals"] == 16'],
 ['len(refs) == 402','len(refs) == 468'],
 ['len(captures) == 402 and received["actual_native_refusals"] == 7','len(captures) == 468 and received["actual_native_refusals"] == 8'],
 ['actual_native_observations=804, actual_reference_observations=402','actual_native_observations=936, actual_reference_observations=468'],
 ['original_baseline_cases=16, autograd_cases=112, original_reference_predicates=11','original_baseline_cases=16, autograd_cases=128, original_reference_predicates=11']
])edit(T+"/qualify.py",b,a,"complete original final comparison census "+b);
for(const p of changed){let raw=A[p];for(const e of [...edits].filter(x=>x.path===p).reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse "+e.label);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}need(raw===B[p],"whole complete consumer inverse "+p);}
const invariantWarningFunctions=["verify_gradient_warning_policy","observed_gradient_access","read_gradient_access"];
function functionRaw(s,name){const mark="def "+name+"(",at=s.indexOf(mark);if(at<0)return null;let end=s.indexOf("\ndef ",at+mark.length);const cls=s.indexOf("\nclass ",at+mark.length);if(cls>=0&&(end<0||cls<end))end=cls;return s.slice(at,end<0?s.length:end);}
for(const p of [R+"/reference.py",R+"/read.py"]){for(const name of invariantWarningFunctions){const b=functionRaw(B[p],name);if(b!==null)need(functionRaw(A[p],name)===b,"entire original warning helper retained "+p+" "+name);}}
need(A[T+"/observe.py"].includes('objects[action["left"]].div(objects[action["right"]])')&&A[R+"/reference.py"].includes('objects[action["left"]].div(objects[action["right"]])'),"same explicit ordinary public Div operation in both observers");
need(A[T+"/readback.py"].includes('(2, 4, roles[action["left"]], roles[action["right"]])'),"native public2 operation4 exact words");
need(A[T+"/qualify.py"].includes("original_reference_predicates=11")&&A[T+"/qualify.py"].includes("original_baseline_cases=16"),"all original baseline and reference predicates retained");
return {schema:"heptatorch.public.tensor-main3908.division-complete-consumers.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:B,complete_after:A,complete_edits:edits,complete_source_checks:checks,population:{cases:64,actions:859,captures:468,grad_actions:163,host_refusals:32,native_refusals:8},scope:{actual_native_executed:false,actual_Torch_executed:false,Python_executed:false,original56_cases_and8_baseline_retained:true,strict_warning_policy_unchanged:true,actual_values_normalized:false}};
}