function composeSqrtConsumers(input,U){
"use strict";
const {T,R}=input.paths,B=input.complete_before,A={},edits=[],checks=[],need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
const changed=[T+"/observe.py",T+"/readback.py",R+"/common.py",R+"/reference.py",R+"/read.py",R+"/run.py",T+"/qualify.py"];
for(const p of changed){need(typeof B[p]==="string","complete original Square consumer "+p);A[p]=B[p];}
function edit(p,b,a,label){need(A[p].split(b).length===2,"one exact edit "+label);const offset=A[p].indexOf(b);edits.push({path:p,label,offset,before:b,after:a});A[p]=A[p].slice(0,offset)+a+A[p].slice(offset+b.length);}
function appendAction(p,mark,block){const start=A[p].indexOf(mark),end=A[p].indexOf(mark.slice(0,mark.indexOf("op"))+"op",start+mark.length);need(start>=0&&end>start,"whole original action boundary "+p);const old=A[p].slice(start,end);edit(p,old,old+block,"append complete Sqrt action "+p);}
appendAction(T+"/observe.py",'            elif op == "square":\n',
'            elif op == "sqrt":\n                value = objects[action["input"]].sqrt()\n                objects[action["id"]] = value\n                tokens[action["id"]] = value._handle\n');
appendAction(T+"/readback.py",'        elif op == "square":\n',
'        elif op == "sqrt":\n            record = cursor.take((3, 11, roles[action["input"]]), label)\n            handle = record["value"]\n            cursor.query(handle, action["expected"], label + "/sqrt-metadata")\n            roles[action["id"]] = tokens[action["id"]] = handle\n            live.add(handle)\n');
appendAction(R+"/reference.py",'            elif op == "square":\n',
'            elif op == "sqrt":\n                value = objects[action["input"]].sqrt()\n                objects[action["id"]] = value\n');
const host='                host_refusal("square_out_keyword", lambda: x.square(out=x), TypeError, (runtime,))\n';
edit(T+"/observe.py",host,host+
'                host_refusal("closed_sqrt_method", lambda: seed.sqrt(), RuntimeError, (runtime,))\n'+
'                host_refusal("sqrt_extra_argument", lambda: x.sqrt(2), TypeError, (runtime,))\n'+
'                host_refusal("sqrt_out_keyword", lambda: x.sqrt(out=x), TypeError, (runtime,))\n',"three exact Sqrt host refusals");
const h='    for row in host[32:35]:\n        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n               "closed, extra-argument and out-keyword square boundaries send no native request")\n';
edit(T+"/readback.py",h,h+
'    for row in host[35:38]:\n        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n               "closed, extra-argument and out-keyword sqrt boundaries send no native request")\n',"all three Sqrt refusal frame identities");
for(const [b,a]of [
['len(host) == 35','len(host) == 38'],
['len(expected_raw_captures) == 512','len(expected_raw_captures) == 558'],
['"all 512 whole observations','"all 558 whole observations'],
['actual_complete_math_cases=144, actual_fixture_actions=1890','actual_complete_math_cases=160, actual_fixture_actions=2072'],
['actual_native_refusals=16, actual_public_observations=1024','actual_native_refusals=16, actual_public_observations=1116']
])edit(T+"/readback.py",b,a,"complete native census "+b);
const oldFixture=input.parent_fixture_identity,nextFixture=input.current_fixture_identity;
edit(R+"/common.py",oldFixture.sha256,nextFixture.sha256,"complete unchanged Sqrt fixture hash");
edit(R+"/common.py",'contract["fixture"]["bytes"] == '+oldFixture.bytes,'contract["fixture"]["bytes"] == '+nextFixture.bytes,"complete unchanged Sqrt fixture length");
for(const[b,a]of[
['len(report["cases"]) == 72','len(report["cases"]) == 80'],
['sum(len(row["actions"]) for row in report["cases"]) == 945','sum(len(row["actions"]) for row in report["cases"]) == 1036'],
['len(report["captures"]) == 512 and len(exceptions) == 8','len(report["captures"]) == 558 and len(exceptions) == 8'],
['complete_cases=72, complete_actions=945, complete_captures=512','complete_cases=80, complete_actions=1036, complete_captures=558']
])edit(R+"/reference.py",b,a,"complete pinned reference census "+b);
for(const[b,a]of[
['len(fixture["cases"]) == 72','len(fixture["cases"]) == 80'],
['report["complete_captures"] == 512','report["complete_captures"] == 558'],
['report["complete_cases"] == 72 and report["complete_actions"] == 945','report["complete_cases"] == 80 and report["complete_actions"] == 1036'],
['sum(len(row["actions"]) for row in report["cases"]) == 945','sum(len(row["actions"]) for row in report["cases"]) == 1036'],
['captures=captures, cases=72, actions=945','captures=captures, cases=80, actions=1036']
])edit(R+"/read.py",b,a,"complete reference reader census "+b);
const oldCommon=U.identity(B[R+"/common.py"]).sha256,newCommon=U.identity(A[R+"/common.py"]).sha256;
for(const p of [R+"/reference.py",R+"/read.py",R+"/run.py"])edit(p,oldCommon,newCommon,"complete source helper pin "+p);
for(const[b,a]of[
['current["actual_complete_math_cases"] == 144 and current["actual_fixture_actions"] == 1890','current["actual_complete_math_cases"] == 160 and current["actual_fixture_actions"] == 2072'],
['current["actual_public_observations"] == 1024 and current["actual_native_refusals"] == 16','current["actual_public_observations"] == 1116 and current["actual_native_refusals"] == 16'],
['len(refs) == 512','len(refs) == 558'],
['len(captures) == 512 and received["actual_native_refusals"] == 8','len(captures) == 558 and received["actual_native_refusals"] == 8'],
['actual_native_observations=1024, actual_reference_observations=512','actual_native_observations=1116, actual_reference_observations=558'],
['original_baseline_cases=16, autograd_cases=144, original_reference_predicates=11','original_baseline_cases=16, autograd_cases=160, original_reference_predicates=11']
])edit(T+"/qualify.py",b,a,"complete final comparison census "+b);
for(const p of changed){let r=A[p];for(const e of [...edits].filter(e=>e.path===p).reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse "+e.label);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}need(r===B[p],"whole Square consumer recovered "+p);}
function functionRaw(s,name){const at=s.indexOf("def "+name+"(");if(at<0)return null;const ends=[s.indexOf("\ndef ",at+1),s.indexOf("\nclass ",at+1)].filter(i=>i>=0);return s.slice(at,ends.length?Math.min(...ends):s.length);}
for(const p of [R+"/reference.py",R+"/read.py"])for(const name of ["verify_gradient_access","observed_gradient","read_gradient_access"]){const b=functionRaw(B[p],name);if(b!==null)need(functionRaw(A[p],name)===b,"entire warning helper unchanged "+name);}
need(A[T+"/readback.py"].includes("wanted_refusals == [5, 2, 5, 2, 2, 10, 2, 2]"),"all eight prior native refusal statuses exact");
return {schema:"heptatorch.public.tensor-main3908.sqrt-complete-consumers.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:B,complete_after:A,complete_edits:edits,complete_source_checks:checks,population:{cases:80,actions:1036,captures:558,grad_actions:191,host_refusals:38,native_refusals:8},scope:{actual_native_executed:false,actual_Torch_executed:false,Python_executed:false,original72_cases_and8_baseline_retained:true,strict_warning_policy_unchanged:true,actual_values_normalized:false}};
}