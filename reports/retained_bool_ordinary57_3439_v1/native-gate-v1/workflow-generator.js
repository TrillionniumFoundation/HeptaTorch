function buildRetained3439NativeWorkflow(originalRaw,contract,files,identity){
"use strict";
const expect=(ok,message)=>{if(!ok)throw Error(message);},clone=x=>JSON.parse(JSON.stringify(x));
const original=JSON.parse(originalRaw);
expect(JSON.stringify(original,null,2)+"\n"===originalRaw,"entire original workflow canonical JSON serialization");
expect(Object.keys(original.jobs).join(",")==="native"&&original.jobs.native.steps.length===13,"complete original thirteen-step native workflow");
expect(original.jobs.native["timeout-minutes"]===360&&!Object.hasOwn(original.jobs.native,"env"),"unchanged timeout and no job-level runner context");
const ns="tools/current_runtime/retained_bool_ordinary57_affinity_native3439_v1",oldNs="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1",partitionNs="tools/current_runtime/retained_bool_ordinary57_partition3439_v1";
const contractRaw=files["contract.json"];
expect(JSON.stringify(contract,null,2)+"\n"===contractRaw,"whole current contract");
const expected={};
for(const path of Object.keys(contract.repository_inputs).sort())expected[path]=contract.repository_inputs[path];
for(const name of Object.keys(files).sort()){expect(!name.includes("/")&&!Object.hasOwn(expected,ns+"/"+name),"unique complete own file");expected[ns+"/"+name]=identity(files[name]);}
expect(Object.keys(contract.repository_inputs).length===76&&Object.keys(files).length===13&&Object.keys(expected).length===89,"complete76 repository and13 native-controller pins");
const next=clone(original),ledger=[];
function apply(path,value,label){
 let target=next;for(let i=0;i<path.length-1;i++)target=target[path[i]];
 const key=path[path.length-1],before=clone(target[key]),wholeBefore=JSON.stringify(next,null,2)+"\n";
 target[key]=clone(value);const wholeAfter=JSON.stringify(next,null,2)+"\n";
 expect(wholeAfter!==wholeBefore,"nonempty workflow mutation "+label);
 ledger.push({label,path,before,after:clone(value),whole_before:identity(wholeBefore),whole_after:identity(wholeAfter)});
}
apply(["name"],"Build complete3439 retained Bool ordinary57 HIA and literal Owner twice with unchanged native limits","workflow display name");
apply(["on","push","paths"],[ns+"/**",partitionNs+"/**",contract.workflow_path],"independent current3439 push paths");
apply(["concurrency","group"],"hia-retained3439-affinity-native-${{ github.ref }}","independent unchanged no-cancellation concurrency");
let step=clone(next.jobs.native.steps[0]);step.name="Checkout complete3439 source, literal Owner, frozen partition and native controller";
step.with["sparse-checkout"]=[...new Set([...Object.keys(contract.repository_inputs),ns,contract.workflow_path])].sort().map(x=>"/"+x).join("\n")+"\n";
apply(["jobs","native","steps",0],step,"complete current source checkout without previous application stages");
step=clone(next.jobs.native.steps[3]);step.name="Verify all89 current whole input pins and compile every receiving Python module";
expect(/expected = [^\n]+\nfields = /.test(step.run),"original strict preflight insertion point");
step.run=step.run.replace(/expected = [^\n]+\nfields = /,"expected = "+JSON.stringify(expected)+"\nfields = ").replace("PASS_COMPLETE_CURRENT3434_AFFINITY_NATIVE_RECEIVING_SOURCE_PINS","PASS_COMPLETE_CURRENT3439_RETAINED_AFFINITY_NATIVE_RECEIVING_SOURCE_PINS");
apply(["jobs","native","steps",3],step,"whole receiving pin map; strict canonical full-read and compile body unchanged");
function adjusted(s){
 const result=clone(s);result.env={RETAINED3439_AFFINITY_ROOT:"${{ runner.temp }}/hia-retained3439-affinity-native",RETAINED3439_AFFINITY_ARTIFACT:"${{ runner.temp }}/hia-retained3439-affinity-native-artifact"};
 result.run=result.run.split(oldNs).join(ns).split("LEGACY3434_AFFINITY_ROOT").join("RETAINED3439_AFFINITY_ROOT").split("LEGACY3434_AFFINITY_ARTIFACT").join("RETAINED3439_AFFINITY_ARTIFACT");return result;
}
for(let i=4;i<=10;i++){
 step=adjusted(next.jobs.native.steps[i]);
 if(i===4)step.name="Execute entire original3435 source gate then fixed3439 retained composition, literal Owner and all62 source checks";
 if(i===8)step.name="Compile and link complete3439 and literal Owner in two cold62-unit builds with all original native predicates";
 if(i===10){expect(/--contract-sha256 [0-9a-f]{64}\n$/.test(step.run),"original archive complete contract pin");step.run=step.run.replace(/--contract-sha256 [0-9a-f]{64}\n$/,"--contract-sha256 "+identity(contractRaw).sha256+"\n");}
 apply(["jobs","native","steps",i],step,"bind original native stage "+i+" to current3439 namespace and step-scoped runner paths");
}
step=clone(next.jobs.native.steps[11]);step.name="Upload complete mode-preserving retained3439 native build evidence";
step.with.name="hia-retained3439-affinity-native-${{ github.run_id }}-${{ github.run_attempt }}";step.with.path="${{ runner.temp }}/hia-retained3439-affinity-native-artifact/";
apply(["jobs","native","steps",11],step,"unique current artifact name and identical direct runner.temp upload path");
step=clone(next.jobs.native.steps[12]);step.run=step.run.replace("CURRENT3434_AFFINITY_NATIVE_ARTIFACT_IDENTITY","CURRENT3439_RETAINED_AFFINITY_NATIVE_ARTIFACT_IDENTITY");
apply(["jobs","native","steps",12],step,"whole current official artifact status without changing original identity assertions");
const raw=JSON.stringify(next,null,2)+"\n";let replay=clone(original);
for(const row of ledger){expect(identity(JSON.stringify(replay,null,2)+"\n").sha256===row.whole_before.sha256,"full forward workflow stage");let target=replay;for(let i=0;i<row.path.length-1;i++)target=target[row.path[i]];const key=row.path.at(-1);expect(JSON.stringify(target[key])===JSON.stringify(row.before),"entire original workflow field");target[key]=clone(row.after);expect(identity(JSON.stringify(replay,null,2)+"\n").sha256===row.whole_after.sha256,"full resulting workflow stage");}
expect(JSON.stringify(replay,null,2)+"\n"===raw,"entire forward workflow");
for(const row of [...ledger].reverse()){expect(identity(JSON.stringify(replay,null,2)+"\n").sha256===row.whole_after.sha256,"full reverse workflow stage");let target=replay;for(let i=0;i<row.path.length-1;i++)target=target[row.path[i]];const key=row.path.at(-1);expect(JSON.stringify(target[key])===JSON.stringify(row.after),"entire candidate workflow field");target[key]=clone(row.before);}
expect(JSON.stringify(replay,null,2)+"\n"===originalRaw,"whole original workflow inverse");
for(const i of [1,2])expect(JSON.stringify(next.jobs.native.steps[i])===JSON.stringify(original.jobs.native.steps[i]),"whole original immutable checkout "+i);
expect(!Object.hasOwn(next,"env")&&!Object.hasOwn(next.jobs.native,"env"),"runner.temp only in step-scoped supported contexts");
return {complete_original:originalRaw,complete_current:raw,original:identity(originalRaw),current:identity(raw),structural_edits:ledger,complete_expected_pins:expected,whole_forward_equal:true,whole_reverse_equal:true,original_thirteen_steps_preserved:true,original_baseline_and_upstream_checkouts_preserved:true,Python_executed:false,native_executed:false,Torch_executed:false};
}
