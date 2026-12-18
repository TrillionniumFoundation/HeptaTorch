(function(){
 const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source"));
 const need=(v,m)=>{if(!v)throw Error(m)},pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))});
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const preview=load("broadcast_r158_native_preview"),parent=load("singlemul_r157_native_final_packet");
 const draft=load("broadcast_r158_native_runtime_config_draft"),meta=load("broadcast_r158_h_metadata"),metaRaw=load("broadcast_r158_h_metadata_raw"),metaReport=load("broadcast_r158_h_metadata_export_report");
 const reference=load("broadcast_r158_reference_small_metadata");
 need(meta&&metaRaw&&reference,"complete actual metadata raw readback required");
 need(same(pin(metaRaw),metaReport.payload)&&meta.root===draft.cold_root&&meta.all97_actual_products_and_modes_reread===true,"whole actual37 metadata identity");
 need(Object.keys(meta.files).length===37&&Object.keys(meta.files).sort().join("\n")===Object.keys(draft.cold_files).sort().join("\n"),"complete37 cold census");
 for(const [name,row]of Object.entries(meta.files)){
  need(same(pin(row.text),row.pin)&&same(row.pin,draft.cold_files[name])&&row.mode===metaReport.files[name].mode,"whole actual metadata member "+name);
 }
 need(reference.root===draft.reference_root&&Object.keys(reference.files).length===8,"whole eight small reference metadata");
 const C=JSON.parse(JSON.stringify(draft));
 for(const [name,row]of Object.entries(reference.files)){
  need(same(pin(row.text),row.pin),"complete reference member "+name);
  need(C.reference_files[name]===null||same(C.reference_files[name],row.pin),"whole prior reference commitment "+name);
  C.reference_files[name]=row.pin;
 }
 need(Object.keys(C.reference_files).length===11&&Object.values(C.reference_files).every(p=>p&&Number.isSafeInteger(p.bytes)&&/^[a-f0-9]{64}$/.test(p.sha256)),"all11 exact original reference pins");
 const refOuter=JSON.parse(reference.files["actual/report.json"].text);
 need(same(JSON.parse(reference.files["actual/process/runner.json"].text),refOuter.process)&&same(JSON.parse(reference.files["actual/process/request-intent.json"].text),refOuter.request_intent),"entire actual reference runner and request relation");
 need(refOuter.status==="PASS_COMPLETE_FIXED_TORCH168_F64_BROADCAST_AND_FULL_CUSTODY"&&refOuter.cases===168&&refOuter.all_inputs_unchanged&&refOuter.entire_before_after_custody_equal,"complete actual reference");
 const files=JSON.parse(JSON.stringify(preview.files));
 const add=(name,text)=>{need(!(name in files),"new member only "+name);files[name]={text,...pin(text)};};
 const configText=JSON.stringify(C,null,2)+"\n";
 const oldConfig=parent.files["probe/runtime-config.json"].text,oldC=JSON.parse(oldConfig);
 const allowed=["schema","cold_root","source","native","parent","cold_source_files","cold_source_pins","cold_files","arguments","reference_root","reference_files","reference_source_files","reference_source_manifest"];
 need(Object.keys(C).join("\n")===Object.keys(oldC).join("\n"),"same complete runtime configuration fields");
 const changes=[];const restored=JSON.parse(configText);
 for(const key of Object.keys(C)){if(!same(C[key],oldC[key])){need(allowed.includes(key),"only explicit runtime identity changes");changes.push({key,original:oldC[key],effective:C[key]});restored[key]=oldC[key];}}
 need(JSON.stringify(restored,null,2)+"\n"===oldConfig,"whole exact original runtime config inverse");
 add("probe/runtime-config.json",configText);
 add("probe/basis-singlemul-runtime-config.json",oldConfig);
 add("probe/runtime-config-parent-inverse.json",JSON.stringify({schema:"heptatorch.broadcast168.complete-config-parent-inverse.r158.v1",original:pin(oldConfig),effective:pin(configText),changes,whole_original_inverse:true,original_fixed215_environment_custody_and_all11_source_pins_unchanged:true},null,2)+"\n");
 add("probe/basis-singlemul-source-index.json",parent.files["probe/source-index.json"].text);
 add("original-singlemul80-controller.py",parent.files["controller.py"].text);
 add("basis-singlemul80-controller-inverse.json",parent.files["controller-inverse.json"].text);
 const controller=load("broadcast_r158_native_controller"),inverse=JSON.parse(JSON.stringify(load("broadcast_r158_native_controller_inverse")));
 need(same(pin(controller),inverse.effective)&&same(pin(parent.files["controller.py"].text),inverse.original),"whole controller fixed endpoints");
 let old=controller;
 for(const e of inverse.edits.slice().reverse()){need(old.split(e.after).length-1===e.count,"controller inverse count");old=old.split(e.after).join(e.before);}
 need(old===parent.files["controller.py"].text,"whole original controller recovered");
 inverse.runtime_configuration_pending=false;
 add("controller.py",controller);add("controller-inverse.json",JSON.stringify(inverse,null,2)+"\n");
 const index={schema:"heptatorch.f64-broadcast168.native-source.r158.v1",files:Object.fromEntries(Object.entries(files).filter(([n])=>n.startsWith("probe/")).sort(([a],[b])=>a.localeCompare(b)).map(([n,row])=>[n.slice(6),{bytes:row.bytes,sha256:row.sha256}])),original277_helpers_retained:true,original_engine_and_84word_model_predicates_preserved:true,whole_original_current215_validation_preserved:true,complete_original_engine_inverse:true,original_engine_byte_identical:false,original_model_byte_identical:true,corrected160_lifetime_scope_preserved:true,broadcast_scope_extensions:2,source_changes_three_functions_and_five_helpers:true,actual_cold_units:30,actual_products_per_build:97,reference_cases:168,reference_events:480,reference_backwards:444,reference_genuine_errors:15,original_controller_PID_EOF_cleanup_and_all_raw_replay_gates_preserved:true};
 add("probe/source-index.json",JSON.stringify(index,null,2)+"\n");
 need(Object.keys(files).length===97,"88 preview plus nine complete bound source/config/controller members");
 for(const [name,row]of Object.entries(preview.files))need(files[name].text===row.text&&same(pin(row.text),pin(files[name].text)),"all88 preview files exactly unchanged");
 const packet={schema:"heptatorch.f64-broadcast168-r158.native-materialization.v1",root:"/data/heptatorch-ng6-broadcast168-native-r158-v1",source_manifest:pin(files["probe/source-index.json"].text),files};
 return {packet,config:C,config_inverse:JSON.parse(files["probe/runtime-config-parent-inverse.json"].text),source_index:index};
})