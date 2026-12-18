function makeRetained3215Workflow(originalRaw, contract, contractRaw, identity){
 const need=(v,m)=>{if(!v)throw Error("retained workflow: "+m)},clone=v=>JSON.parse(JSON.stringify(v));
 const old=JSON.parse(originalRaw),current=clone(old),oldNS="tools/current_runtime/scoped_main_rankn_public32_native_v1",newNS="tools/current_runtime/rankn_retain3215_native_v1";
 need(JSON.stringify(old,null,2)+"\n"===originalRaw,"entire original JSON formatting");
 need(old.jobs.native.steps.length===14,"entire original14 stages");
 current.name="HIA retained3215 original60-unit native and six complete public replays";
 current.on.push.paths=[newNS+"/**",contract.workflow_path,"reports/rankn_retain3215_native_v1/source-v1/**","reports/rankn_retain3204_v1/public-source-model-v1/**"];
 current.concurrency.group="hia-rankn-retain3215-native-"+"$"+"{{ github.ref }}";
 const steps=current.jobs.native.steps;
 steps[0].name="Checkout complete retained3215 receiver and fixed source cases";
 steps[0].with["sparse-checkout"]=["/"+newNS+"/","/"+contract.workflow_path,...Object.keys(contract.repository_inputs).map(p=>"/"+p)].join("\n")+"\n";
 const pins=Object.fromEntries(Object.entries(contract.local_inputs).map(([name,pin])=>[newNS+"/"+name,pin]));
 pins[newNS+"/contract.json"]=identity(contractRaw);
 const oldLine=steps[3].run.split("\n").find(line=>line.startsWith("expected = "));
 need(oldLine&&steps[3].run.split(oldLine).length===2,"unique complete original receiving pins line");
 steps[3].run=steps[3].run.replace(oldLine,"expected = "+JSON.stringify(pins)).replace("PASS_COMPLETE_PUBLIC32_RECEIVING_SOURCE_PINS","PASS_COMPLETE_RETAINED3215_RECEIVING_SOURCE_PINS");
 const names={4:"Admit complete retained source, original60-unit partition and all6 source cases",8:"Compile and link all60 units twice with every original native budget",9:"Execute all12 fresh original Owner processes and retain all2108 whole Owner reads",10:"Independently replay all1054 complete wire frames and every actual Owner byte"};
 const oldContractHash="97f5e879aba1ca63f0a530591e3da511ed8202f8a30b27af63729b70e9967665",newContractHash=identity(contractRaw).sha256;
 for(let i=4;i<steps.length;i++){
  if(names[i])steps[i].name=names[i];
  if(steps[i].run)steps[i].run=steps[i].run.split(oldNS).join(newNS).split(oldContractHash).join(newContractHash);
  if(steps[i].env)for(const key of Object.keys(steps[i].env)){
   if(key==="PUBLIC32_ROOT")steps[i].env[key]="$"+"{{ runner.temp }}/hia-rankn-retain3215-native";
   if(key==="PUBLIC32_ARTIFACT")steps[i].env[key]="$"+"{{ runner.temp }}/hia-rankn-retain3215-artifact";
  }
 }
 steps[13].with.name="hia-rankn-retain3215-native-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}";
 steps[13].with.path="$"+"{{ runner.temp }}/hia-rankn-retain3215-artifact/";
 need(JSON.stringify(steps[1])===JSON.stringify(old.jobs.native.steps[1])&&JSON.stringify(steps[2])===JSON.stringify(old.jobs.native.steps[2]),"all215 checkout and original Hepta checkout preserved");
 need(current.jobs.native["runs-on"]===old.jobs.native["runs-on"]&&current.jobs.native["timeout-minutes"]===360&&JSON.stringify(current.permissions)===JSON.stringify(old.permissions)&&current.concurrency["cancel-in-progress"]===false,"unchanged original execution envelope");
 const stageProof=[];
 for(let i=4;i<steps.length;i++){
  const now=clone(steps[i]),prior=old.jobs.native.steps[i];
  if(names[i])now.name=prior.name;
  if(now.run)now.run=now.run.split(newNS).join(oldNS).split(newContractHash).join(oldContractHash);
  if(now.env)for(const key of ["PUBLIC32_ROOT","PUBLIC32_ARTIFACT"])if(Object.hasOwn(now.env,key))now.env[key]=prior.env[key];
  if(i===13){now.with.name=prior.with.name;now.with.path=prior.with.path;}
  need(JSON.stringify(now)===JSON.stringify(prior),"entire original execution stage inverse "+i);
  stageProof.push({index:i,name:steps[i].name,entire_original_stage_restored:true,original_run:prior.run?identity(prior.run):null,current_run:steps[i].run?identity(steps[i].run):null});
 }
 const verify=steps[3].run.replace("expected = "+JSON.stringify(pins),oldLine).replace("PASS_COMPLETE_RETAINED3215_RECEIVING_SOURCE_PINS","PASS_COMPLETE_PUBLIC32_RECEIVING_SOURCE_PINS");
 need(verify===old.jobs.native.steps[3].run,"complete unchanged physical input validation loop");
 const undo=clone(current);undo.name=old.name;undo.on=old.on;undo.concurrency.group=old.concurrency.group;undo.jobs.native.steps=old.jobs.native.steps;
 need(JSON.stringify(undo,null,2)+"\n"===originalRaw,"entire original workflow byte inverse");
 const raw=JSON.stringify(current,null,2)+"\n";
 return{raw,proof:{schema:"heptatorch.retained3215.complete-workflow-original-gates.v1",original:identity(originalRaw),current:identity(raw),original14_stages_preserved:true,all215_baseline_checkout_bytes_preserved:true,whole_upstream_checkout_preserved:true,whole_physical_receiving_gate_preserved:true,original_phase_commands_and_environments_restored:stageProof,whole_original_workflow_byte_inverse:true,compiler_and_linker_limits_unchanged:true,original1800_second_phase_and600_second_bootstrap_limits_unchanged:true,actual_workflow_executed:false,native_executed:false,qualification:"SOURCE_ONLY_HOLD"}};
}
