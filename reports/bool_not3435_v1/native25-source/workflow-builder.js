function buildBool3435Workflow(input,identity) {
 const clone=x=>JSON.parse(JSON.stringify(x)), pretty=x=>JSON.stringify(x,null,2)+"\n", need=(v,m)=>{if(!v)throw Error(m)};
 const parent=JSON.parse(input.complete_parent_workflow);
 need(pretty(parent)===input.complete_parent_workflow,"whole canonical parent workflow");
 const w=clone(parent),s=w.jobs.native.steps,oldApp="tests/legacy_f32_leaf202_public_reference161_native3434_v1",app="tests/bool_not25_native3435_v1",oldGate="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1",gate="tools/current_runtime/bool_not_affinity_native3435_v1",path=".github/workflows/hia-bool-not3435-native25.yml";
 const c=JSON.parse(input.application_files["contract.json"]),gateC=JSON.parse(input.gate_files[gate+"/contract.json"]);
 need(c.native_gate.contract.sha256===identity(input.gate_files[gate+"/contract.json"]).sha256,"complete current gate pin");
 const pairs=[
 [oldApp,app],["AFFINITY3434_PUBLIC_REFERENCE161_ROOT","BOOL3435_NOT25_ROOT"],["AFFINITY3434_PUBLIC_REFERENCE161_PRIVATE","BOOL3435_NOT25_PRIVATE"],["AFFINITY3434_PUBLIC_REFERENCE161_ARTIFACT","BOOL3435_NOT25_ARTIFACT"],
 ["hia-affinity3434-public-reference161","hia-bool3435-not25"],["LEGACY3434_AFFINITY_ROOT","BOOL3435_ROOT"],["LEGACY3434_AFFINITY_ARTIFACT","BOOL3435_ARTIFACT"],
 ["hia-legacy3434-affinity-native","hia-bool3435-native"],["public_reference161","bool_not25"],["public-reference161","bool-not25"],
 ["heptatorch.current3434-affinity.","heptatorch.bool3435-affinity."]
 ];
 function textRewrite(x){let t=x;for(const [a,b]of pairs)t=t.split(a).join(b);return t;}
 function rewrite(x){if(typeof x==="string")return textRewrite(x);if(Array.isArray(x))return x.map(rewrite);if(x&&typeof x==="object")return Object.fromEntries(Object.entries(x).map(([k,v])=>[textRewrite(k),rewrite(v)]));return x;}
 w.name="Bool3435 independent dual-cold build and exact public25 native Torch qualification";
 w.on={push:{branches:clone(parent.on.push.branches),paths:[app+"/**","tools/current_runtime/bool_not3435_v1/**","tools/current_runtime/bool_not_affinity3435_v1/**",gate+"/**",path]},workflow_dispatch:{}};
 w.concurrency={group:"hia-bool-not3435-native25-${{ github.ref }}","cancel-in-progress":false};
 const sparse=parent.jobs.native.steps[0].with["sparse-checkout"].split("\n").filter(p=>p!==oldApp&&p!==".github/workflows/hia-affinity3434-public-reference161-application.yml");
 const inputs=Object.keys(c.producer_inputs);
 s[0].with["sparse-checkout"]=[...new Set([...sparse,...inputs,app,path])].join("\n");
 s[0].name="Checkout exact Bool3435 source gate and independent normal25 application";
 for(let i=4;i<s.length;i++)s[i]=rewrite(s[i]);
 function replaceOne(t,a,b,label){need(t.split(a).length===2,label);return t.replace(a,b);}
 function replaceExpected(t,expected,status){
  const m=t.match(/^expected = .*$/m);need(m,"complete literal input mapping");
  t=replaceOne(t,m[0],"expected = "+JSON.stringify(expected),"one whole expected map");
  return t.replace(/PASS_COMPLETE_[A-Z0-9_]+_RECEIVING_SOURCE_PINS/g,status);
 }
 const gateInputs=clone(c.producer_inputs);
 s[4].run=replaceExpected(s[4].run,gateInputs,"PASS_COMPLETE_BOOL3435_NATIVE_RECEIVING_SOURCE_PINS");
 s[4].name="Verify every complete Bool3435 and immutable parent gate input and compile its Python";
 const appInputs=Object.fromEntries(Object.entries(input.application_files).map(([n,raw])=>[app+"/"+n,identity(raw)]));
 appInputs["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
 s[5].run=replaceExpected(s[5].run,appInputs,"PASS_COMPLETE_BOOL_NOT25_APPLICATION_RECEIVING_SOURCE_PINS");
 s[5].name="Verify every complete Bool25 application file and unchanged original custody source";
 s[6].name="Stage original17 reference inputs and all independent Bool25 sources";
 const oldCommon=parent.jobs.native.steps[7].run.match(/== (\{"bytes":[^\n]+\})/);
 need(oldCommon,"original whole common literal");
 s[7].run=replaceOne(s[7].run,oldCommon[1],JSON.stringify(identity(input.application_files["common.py"])),"one current application common pin");
 s[7].run=replaceOne(s[7].run,
 'argv = [sys.executable, "-I", "-S", "-B", str(here / "check.py"), "--baseline", str(baseline),\n        "--producer-root", str(producer), "--output", str(root / "source-admission")]',
 'argv = [sys.executable, "-I", "-S", "-B", str(here / "check.py"),\n        "--output", str(root / "source-admission")]',"exact new checker CLI");
 s[7].run=s[7].run.split('root / "source-admission/report.json"').join('root / "source-admission/source-admission.json"');
 s[7].run=s[7].run.split("PASS_SOURCE_ONLY_PUBLIC_REFERENCE161_SHARED3434_INTERFACES").join(c.source_check_status);
 s[7].run=replaceOne(s[7].run,
 "original_gate_workflow_is_a_pinned_input_not_the_application_workflow=True,",
 "historical3434_gate_workflow_remains_an_immutable_source_dependency=True,\n    actual_bool3435_gate_and_application_share_this_workflow=True,","separate old source custody and actual current workflow");
 s[7].name="Execute all complete Bool25 source inverses and protocol encoding under original900-second supervision";
 for(const i of [8,9,10,11,12,14,15])s[i].run=s[i].run.split(oldGate).join(gate);
 s[8].name="Verify original3434 source then compose Bool3435 and check all62 exact new units";
 s[12].name="Build62 exact Bool3435 units twice under all original native limits";
 s[13].name="Execute25 original public commands on each new3435 image and actual fixed Torch";
 s[15].run=s[15].run.split("5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11").join(identity(input.gate_files[gate+"/contract.json"]).sha256);
 s[16].name="Upload complete independent Bool3435 build archive";
 s[17].run=s[17].run.replace("CURRENT3434_AFFINITY_NATIVE_ARTIFACT_IDENTITY","BOOL3435_NATIVE_ARTIFACT_IDENTITY");
 s[18].name="Archive every Bool25 actual frame Owner private input and complete failure";
 s[18].run=s[18].run.split('root/"source-admission/report.json"').join('root/"source-admission/source-admission.json"');
 s[19].name="Upload complete Bool25 actual application evidence";
 s[20].name="Record official complete Bool25 application artifact identity";
 s[20].run=s[20].run.replace("CURRENT3434_PUBLIC_REFERENCE161_APPLICATION_ARTIFACT_IDENTITY","BOOL3435_NOT25_APPLICATION_ARTIFACT_IDENTITY");
 for(const [i,n]of [[9,"Rebuild the unchanged native compiler"],[10,"Rebuild unchanged input32 linker"],[11,"Rebuild unchanged image16 linker"],[14,"Retain all attempted Bool3435 inputs and actual original failure conclusions"]])s[i].name=n;
 const original=pretty(parent),derived=pretty(w),edits=[];
 function walk(a,b,p){if(JSON.stringify(a)===JSON.stringify(b))return;if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)&&Object.keys(a).join("\0")===Object.keys(b).join("\0")){for(const k of Object.keys(a))walk(a[k],b[k],p.concat(k));return;}if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length){for(let i=0;i<a.length;i++)walk(a[i],b[i],p.concat(i));return;}edits.push({path:p,before:a,after:b});}
 walk(parent,w,[]);
 function apply(obj,direction){const o=clone(obj);for(const e of(direction==="forward"?edits:edits.slice().reverse())){let x=o;for(const k of e.path.slice(0,-1))x=x[k];const k=e.path.at(-1),a=direction==="forward"?e.before:e.after,b=direction==="forward"?e.after:e.before;need(JSON.stringify(x[k])===JSON.stringify(a),"full workflow structured edit precondition");x[k]=clone(b);}return o;}
 need(pretty(apply(parent,"forward"))===derived&&pretty(apply(w,"inverse"))===original,"entire workflow forward and inverse");
 need(s.length===21&&JSON.stringify(s.slice(1,4))===JSON.stringify(parent.jobs.native.steps.slice(1,4)),"all3 immutable checkouts untouched");
 need(w.jobs.native["timeout-minutes"]===parent.jobs.native["timeout-minutes"],"original whole job budget");
 need(c.application_workflow_path===gateC.workflow_path&&gateC.workflow_path===path,"same actual new workflow");
 return {path,content:derived,complete_parent_workflow:original,derivation:{original:identity(original),current:identity(derived),complete_structured_edits:edits,whole_forward:true,whole_inverse:true},gate_input_pins:gateInputs,application_input_pins:appInputs};
}
