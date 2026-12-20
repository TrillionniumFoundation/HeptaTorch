function composeAutograd3908(I,U,checkerEdits){
 const O="tools/public_tensor_autograd_frontend_v1",P="tools/public_tensor_autograd_main3908_frontend_v1";
 const A="tests/public_tensor_autograd_frontend_v1",T="tests/public_tensor_autograd_main3908_frontend_v1";
 const R="tests/public_tensor_autograd_reference_v1",N="tests/public_tensor_autograd_main3908_reference_v1";
 const OW=".github/workflows/hia-public-tensor-autograd-frontend.yml",NW=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
 const dump=x=>JSON.stringify(x,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),cache=new Map();
 const id=s=>{let x=cache.get(s);if(!x){x=U.identity(s);cache.set(s,x);}return {...x};};
 const need=(x,m)=>{if(!x)throw Error("Autograd3908: "+m);};
 const old=I.parent_files,files={...I.core_files},ledgers={};
 const parent=JSON.parse(old[O+"/contract.json"]),history=JSON.parse(old[O+"/source-derivations.json"]);
 const core=JSON.parse(files[P+"/package-contract.json"]),coreD=JSON.parse(files[P+"/package-derivations.json"]);
 const abi=JSON.parse(files[P+"/current-ABI.json"]),spec=JSON.parse(files[P+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]);
 const ordinary=JSON.parse(I.ordinary_files["tools/public_tensor_main3908_frontend_v1/contract.json"]);
 const pathMap=p=>p===O+"/README.md"?P+"/HISTORICAL-README.md":p.replace(O,P).replace(A,T).replace(R,N).replace("tensor_f32_autograd_main3777_v1.json","tensor_f32_autograd_main3908_v1.json").replace(OW,NW);
 function ledger(path,before,after,edits){
   let f=before;for(const e of edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward "+path);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
   let b=after;for(const e of [...edits].reverse()){need(b.slice(e.offset,e.offset+e.after.length)===e.after,"reverse "+path);b=b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length);}
   need(f===after&&b===before,"whole inverse "+path);
   const row={path,complete_parent:before,complete_current:after,parent_identity:id(before),current_identity:id(after),complete_edits:edits,whole_inverse_equal:true};
   files[path]=after;ledgers[path]=row;return row;
 }
 function edits(path,before,rules){
   let s=before;const record=[];
   for(const[from,to,all=false]of rules){let at=s.indexOf(from);need(from.length&&at>=0,"missing "+path+" "+from.slice(0,75));if(!all)need(s.indexOf(from,at+from.length)<0,"ambiguous "+path+" "+from.slice(0,75));
     while(at>=0){record.push({offset:at,before:from,after:to});s=s.slice(0,at)+to+s.slice(at+from.length);if(!all)break;at=s.indexOf(from,at+to.length);}}
   return ledger(path,before,s,record);
 }
 function diff(path,before,after){let a=0,z=0;while(a<before.length&&a<after.length&&before[a]===after[a])a++;while(z<before.length-a&&z<after.length-a&&before[before.length-1-z]===after[after.length-1-z])z++;return ledger(path,before,after,before===after?[]:[{offset:a,before:before.slice(a,before.length-z),after:after.slice(a,after.length-z)}]);}
 const fixture={bytes:189169,sha256:"f2a8f7ed144b983e2e131581713b0c498e6e98efbd0e294ab751155f262a1d21"};
 need(same(id(old[A+"/autograd-fixtures.json"]),fixture),"complete fixture");
 for(const p of I.core_ready.core_files)need(same(id(files[p.path]),{bytes:p.bytes,sha256:p.sha256}),"core "+p.path);
 for(const[p,pin]of Object.entries(parent.production_files))need(typeof old[p]==="string"&&same(id(old[p]),pin),"complete parent "+p);
 need(old[O+"/package/heptatorch/tensors.py"]===coreD.complete_original_API,"full Runtime beforeimage");
 for(const p of Object.keys(parent.production_files)){
   if(p.startsWith(O+"/package/")||p===O+"/current-ABI.json"||p===O+"/source-derivations.json"||p===R+"/source-contract.json")continue;
   const rules=[];if(p!==O+"/README.md"&&!p.endsWith("fixtures.json"))for(const[from,to]of[[O,P],[A,T],[R,N]])if(old[p].includes(from))rules.push([from,to,true]);
   if(p===A+"/common.py")rules.push(
     ["main3777-f32-autograd-v1","main3908-f32-autograd-v1",true],
     ["dict(bytes=13737984,","dict(bytes=14401536,"],
     ["8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd","29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"],
     ["dict(bytes=12194906,","dict(bytes=12839315,"],
     ["038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42","b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"]);
   if(p===O+"/install.py")rules.push(["len(installed) == 7","len(installed) == 11"],["seven explicit new files; no original package replacement","eleven explicit new files; no original dtype package replacement"]);
   if([A+"/baseline_readback.py",A+"/readback.py"].includes(p))rules.push(
     ['["profiles"]["main3777"]','["profiles"]["main3908"]'],
     ['proof = cli.verify_completed(SimpleNamespace(profile=profile, output=Path(report["build"])))','proof = cli.verify_completed(SimpleNamespace(profile=profile, output=Path(report["build"]),\n        repository=Path(installed["package_root"]) / "heptatorch/_tensor_sources"))'],
     ["_MAIN3777_SOURCE_OWNED_API","_MAIN3908_SOURCE_OWNED_API",true]);
   if(p===A+"/qualify.py")rules.push(["_MAIN3777_SOURCE_OWNED_API","_MAIN3908_SOURCE_OWNED_API",true]);
   edits(pathMap(p),old[p],rules);
 }
 for(const p of Object.keys(parent.production_files).filter(p=>p.startsWith(O+"/package/")||p===O+"/current-ABI.json"))diff(pathMap(p),old[p],files[pathMap(p)]);
 diff(T+"/source_lineage.py","",I.source_lineage);
 const ref=JSON.parse(old[R+"/source-contract.json"]);
 ref.complete_reference_files=Object.fromEntries(Object.keys(ref.complete_reference_files).map(p=>[pathMap(p),id(files[pathMap(p)])]));
 ref.reference_execution.script=N+"/reference.py";ref.reference_execution.parent_script=N+"/run.py";
 diff(N+"/source-contract.json",old[R+"/source-contract.json"],dump(ref));
 const first=ledgers[T+"/check.py"],second=edits(T+"/check.py",first.complete_current,checkerEdits(P,T,I.ordinary_files["tests/public_tensor_main3908_frontend_v1/check.py"]));
 ledger(T+"/check.py",first.complete_parent,second.complete_current,first.complete_edits.concat(second.complete_edits));
 const rebindings={};
 for(const[p,row]of Object.entries(history.complete_file_derivations)){
   need(row.complete_current===old[p],"all21 corrected beforeimages "+p);
   const v=ledgers[pathMap(p)];need(v&&v.complete_parent===row.complete_current,"full original source rebind "+p);rebindings[p]=v;
 }
 const lineage={schema:"heptatorch.public.autograd.main3908-complete-lineage.v1",
   parent_source_derivations_identity:id(old[O+"/source-derivations.json"]),complete_parent_source_derivations:old[O+"/source-derivations.json"],
   current3908_integration:{parent_namespace:O,current_namespace:P,
     parent_reference_fix_ready:I.reference_ready_pin,fixed_core_ready:I.core_ready_pin,
     complete_file_rebindings:rebindings,current_core_derivations:id(files[P+"/package-derivations.json"]),
     current_ABI:id(files[P+"/current-ABI.json"]),old21_derivations_and_complete_journal_composition_retained:true,
     historical_canonical_matmul_route_unchanged:true,current3908_rebinding:abi.current3908_rebinding,
     original_fixture:fixture,original_8_and_32_cases_unchanged:true,actual_native_or_Torch_executed:false}};
 diff(P+"/source-derivations.json",old[O+"/source-derivations.json"],dump(lineage));
 diff(P+"/INTEGRATION.md","",I.integration_readme);
 const con=JSON.parse(old[O+"/contract.json"]);
 con.runtime_profile=spec.profile;
 for(const k of["source","native","Owner","installed_package"])con[k]=core[k];
 for(const k of["original_native_publication","original_native_workflow","original_native_contract","source_owned_catalogue","planned_original_builds","dependency_checkouts"])con[k]=ordinary[k];
 con.original_helpers_changed=true;
 con.reference_contract=id(files[N+"/source-contract.json"]);con.planned_reference.reference_contract=con.reference_contract;con.source_derivations=id(files[P+"/source-derivations.json"]);
 delete con.planned_complete_execution.original_main3777_runtime_build_children;
 con.planned_complete_execution.original_main3908_runtime_build_children=130;
 con.planned_complete_execution.whole_current_cold_products=132;
 con.workflow={...con.workflow,path:NW};
 con.request_journal.actual_combined_workflow_outcome="PENDING_CURRENT3908_FULL_AUTOGRAD_GATE";
 con.current3908_integration={core_ready:I.core_ready_pin,reference_importer_fix_ready:I.reference_ready_pin,
   corrected_reference_common:id(files[N+"/common.py"]),exact_original_fixture:fixture,original_reference_11_predicates_unchanged:true,
   original8_baseline_and32_autograd_cases_unchanged:true,source_only:true,
   parent_runtime_source:abi.current3908_rebinding.parent_source,parent_runtime_native:abi.current3908_rebinding.parent_native,
   Runtime_methods_changed:["_load","_save profile literal"],all_other_Runtime_and_Tensor_bodies_unchanged:true,
   current_selected_interface_count:221,original_interface_count:204,original_typed_interfaces_unchanged:204,
   whole_original_bodies_unchanged:172,exact_forwarded_bodies:31,exact_forwarded_calls:326,exact_forwarders:13,entry_fallback_wrappers:4,
   canonical_matmul_route_keeps_historical_source_identity:true,whole_transitive_closure_reproved:false,
   original57_workflow_full_beforeimage_retained:true,new_workflow_steps:51,
   replaced_native_seven_steps_with_original_current3908_launcher:true,original_all_seven_phases_and_always_custody_inside_launcher:true,
   new_current_autograd_actual_qualified:false};
 con.production_files=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,id(s)]));
 diff(P+"/contract.json",old[O+"/contract.json"],dump(con));
 function split(s){let m;const re=/^      -(?:[^\n]*)\n/gm,starts=[];while(m=re.exec(s))if(m.index>s.indexOf("    steps:"))starts.push(m.index);return{header:s.slice(0,starts[0]),blocks:starts.map((a,i)=>s.slice(a,starts[i+1]??s.length))};}
 const pw=split(old[OW]),ow=split(I.ordinary_files[".github/workflows/hia-public-tensor-main3908-frontend.yml"]);
 need(pw.blocks.length===57&&ow.blocks.length===46,"full workflow populations");
 const wfMap=s=>s.replaceAll(O,P).replaceAll(A,T).replaceAll(R,N)
   .replaceAll("hia-public-tensor-autograd-frontend","hia-public-tensor-autograd-main3908-frontend")
   .replaceAll("hia-public-tensor-autograd/","hia-public-tensor-autograd-main3908/")
   .replaceAll('"hia-public-tensor-autograd"','"hia-public-tensor-autograd-main3908"')
   .replaceAll("runner-temp/hia-public-tensor-autograd\"","runner-temp/hia-public-tensor-autograd-main3908\"")
   .replaceAll("hia-main3777-qualified-streamed-artifact","hia-public-tensor-autograd-main3908-native-artifact")
   .replaceAll("hia-main3777-qualified-streamed","hia-public-tensor-autograd-main3908-native");
 const launch=s=>s.replaceAll("hia-public-tensor-main3908-native","hia-public-tensor-autograd-main3908-native");
 const bs=pw.blocks.map(wfMap);bs[9]=ow.blocks[9];bs[14]=ow.blocks[14];
 const allPins=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,id(s)])),line=bs[13].match(/^          pins = ([^\n]+)$/m);
 need(line,"exact whole workflow input population");bs[13]=bs[13].replace(line[0],"          pins = "+JSON.stringify(allPins));
 bs.splice(34,7,launch(ow.blocks[34]));
 for(let i=0;i<4;i++)bs[43+i]=launch(ow.blocks[38+i]);
 let ar=bs[47];
 need(ar.includes("Archive every source, original ZIP"),"complete final evidence archive");
 ar=ar.replaceAll(".tensor-native/.github/workflows/hia-main3777-qualified-streamed-linker-native.yml",".tensor-native/.github/workflows/hia-public-current3908-native.yml")
   .replaceAll(".tensor-native/tools/current_runtime/main3777_streamed_linker_native_v1",".tensor-native/tools/current_runtime/main3884_call_forwarders_native_v1")
   .replaceAll(".tensor-native/tools/current_runtime/main3777_streamed_linker_source_v1",".tensor-native/tools/current_runtime/main3884_call_forwarders_source_v1");
 const tail='              ".tensor-native/tools/current_runtime/main3884_call_forwarders_source_v1"]';
 need(ar.includes(tail),"exact complete source archive include");
 ar=ar.replace(tail,'              ".tensor-native/tools/current_runtime/main3884_call_forwarders_source_v1",\n              ".tensor-native/tools/runtime_cli",\n              ".tensor-native/tools/current_runtime/main3908_original48_application_gate_v1"]');
 const marker='          autograd_output = runner / "hia-public-tensor-autograd-main3908"\n';
 need(ar.includes(marker),"new whole autograd output");
 ar=ar.replace(marker,'          launcher = runner / "hia-public-tensor-autograd-main3908-native-launcher"\n          if launcher.exists():\n              includes += ["runner-temp/hia-public-tensor-autograd-main3908-native-launcher"]\n'+marker);
 bs[47]=ar;need(bs.length===51,"exact51 new steps");
 const workflow=wfMap(pw.header).replace("complete original dtype main3777","complete original dtype main3908")+bs.join("");
 diff(NW,old[OW],workflow);
 const correspondence=pw.blocks.map((block,i)=>{const j=i<34?i:(i<41?34:i-6);return{parent_ordinal:i+1,current_ordinal:j+1,original_identity:id(block),current_identity:id(bs[j]),complete_parent_block:block,complete_current_block:bs[j],old_native_phase_delegated_to_current_cli:i>=34&&i<41,unchanged_bytes:block===bs[j]};});
 for(const p of I.core_ready.core_files)need(same(id(files[p.path]),{bytes:p.bytes,sha256:p.sha256}),"immutable15 core outputs "+p.path);
 need(files[T+"/autograd-fixtures.json"]===old[A+"/autograd-fixtures.json"]&&files[N+"/fixtures.json"]===old[R+"/fixtures.json"],"whole fixture preserved twice");
 need(files[N+"/common.py"]===old[R+"/common.py"]&&files[N+"/reference.py"]===old[R+"/reference.py"],"corrected common and observer exactly copied");
 return {schema:"heptatorch.public.autograd3908.complete-source-composition.v1",status:"SOURCE_ONLY_COMPLETE_INTEGRATION",
   complete_files:files,complete_file_derivations:ledgers,complete_workflow_step_correspondence:correspondence,
   complete_production_roster:Object.entries(files).map(([path,s])=>({path,...id(s)})),
   fixed_core_unchanged:15,parent_file_histories:21,parent_workflow_steps:57,current_workflow_steps:51,
   original_fixture:fixture,original_baseline_cases:8,original_autograd_cases:32,original_actions:408,original_captures:220,
   source_only:true,actual_Python_or_native_executed:false,actual_Torch_executed:false,canonical_default_changed:false};
}