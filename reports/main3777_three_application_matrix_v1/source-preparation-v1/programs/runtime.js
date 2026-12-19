function finishMain3777ApplicationRuntime(core,input,U){
 const need=(x,m)=>{if(!x)throw Error(m);},count=(s,x)=>s.split(x).length-1;
 need(core.schema==="heptatorch.main3777.application-core-source-result.v1","exact full core output");
 const files={...core.complete_files},edits=[];
 function edit(key,label,before,after,n=1){const old=files[key];need(count(old,before)===n&&before!==after,"exact source edit "+key+":"+label);const locations=[];let next="",cursor=0;for(let a=0;a<n;a++){const at=old.indexOf(before,cursor);locations.push({original:at,current:next.length+at-cursor});next+=old.slice(cursor,at)+after;cursor=at+before.length;}next+=old.slice(cursor);need(count(next,after)===n&&next.split(after).join(before)===old,"global inverse");let inverse=next;for(const at of locations.slice().reverse())inverse=inverse.slice(0,at.current)+before+inverse.slice(at.current+after.length);need(inverse===old,"full coordinate inverse");edits.push({key,label,before,after,count:n,locations,original:U.identity(old),current:U.identity(next)});files[key]=next;}
 const parents={};
 for(const p of [1,2]){const ns=p===1?"bool25":"saved6_22";const raw=input.original_runs[p].raw;need(U.identity(raw).sha256===input.original_runs[p].sha256,"whole original run");files[ns+"/run.py"]=raw;}
 Object.assign(parents,files);
 for(const p of [1,2]){
   const ns=p===1?"bool25":"saved6_22",prefix=ns+"/";
   const common=U.identity(files[prefix+"common.py"]).sha256;
   const before=files[prefix+"run.py"].match(/^COMMON_SHA = "[a-f0-9]{64}"$/m)[0];
   edit(prefix+"run.py","new full common source",before,'COMMON_SHA = "'+common+'"');
 }
 edit("bool25/original-reference.py","only current common module; original tensor and failure logic unchanged",
  'COMMON_SHA = "133f79f6449f67eb9d68c59971ef7bbd2686e95334e78afe84d4b6868eb64714"',
  'COMMON_SHA = "'+U.identity(files["bool25/common.py"]).sha256+'"');
 const b="bool25/run.py";
 edit(b,"actual same-workspace seven-argument interface",
  '    for name in ("receipt-root", "source-file", "private-root", "output"):',
  '    for name in ("producer-root", "native-baseline", "upstream", "source", "cold", "private-root", "output"):');
 const oldCold=[
 '        G.C.stage(supervisor, G.ROOT, output, "cold-binding",',
 '                  python + [str(HERE / "image_binding.py"),',
 '                            "--receipt-root", str(args.receipt_root.resolve(strict=True)),',
 '                            "--source-file", str(args.source_file.resolve(strict=True)),',
 '                            "--output", str(output / "cold-binding")], 900)'
 ].join("\n");
 const newCold=[
 '        G.C.stage(supervisor, G.ROOT, output, "cold-binding",',
 '                  python + [str(HERE / "cold_binding.py"), "--producer-root", str(args.producer_root.resolve(strict=True)),',
 '                            "--native-baseline", str(args.native_baseline.resolve(strict=True)), "--upstream", str(args.upstream.resolve(strict=True)),',
 '                            "--source", str(args.source.resolve(strict=True)), "--cold", str(args.cold.resolve(strict=True)),',
 '                            "--output", str(output / "cold-binding")], 900)'
 ].join("\n");
 edit(b,"complete current double-cold reader instead of historical artifact-image bridge",oldCold,newCold);
 edit(b,"current image origin, original failure remains historical","                  existing_original3435_images_reused=True,","                  current3777_same_workspace_images_reused=True,\n                  original_failed_application_reexecuted=False,");
 for(const p of [1,2]){
   const ns=p===1?"bool25":"saved6_22", oldNamespace=p===1?"tests/bool_not25_existing_images3435_v1":"tests/rankn_f32_dag22_saved6_native3445_v1";
   for(const file of ["native.py","replay.py","reference.py","qualify.py","stage.py","run.py"]){
     const key=ns+"/"+file;
     const mappings=p===1?[
       [oldNamespace,input.namespaces[p]],
       ["CURRENT3435","CURRENT3777"],
       ["heptatorch.bool-not25.","heptatorch.main3777.bool25."]
     ]:[
       [oldNamespace,input.namespaces[p]],
       ["SAVED6_3445","SAVED6_3777"],
       ["heptatorch.rankn-f32-dag22-saved6-native3445.","heptatorch.main3777.saved6-22."]
     ];
     for(const [before,after]of mappings){const n=count(files[key],before);if(n)edit(key,"independently named current application metadata",before,after,n);}
   }
 }
 for(const key of Object.keys(files)){
   let old=files[key];for(const e of edits.filter(x=>x.key===key).reverse())old=old.split(e.after).join(e.before);
   need(old===parents[key],"entire prior adapter inverse "+key);
 }
 return {schema:"heptatorch.main3777.application-runtime-source-result.v1",complete_files:files,complete_source_edits:edits,
   complete_prior_core_source_edits:core.complete_source_edits,namespaces:input.namespaces,
   source:core.source,original_case_objects_and_entire_fixtures_unchanged:true,entire_original_Saved6_prefix_policy_unchanged:true,
   original_Bool_first_failure_and_corrected_full_trajectory_preserved:true,
   old_artifact_image_bridge_not_used_for_current_images:true,
   current_runtime_images:{a:null,b:null},Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}