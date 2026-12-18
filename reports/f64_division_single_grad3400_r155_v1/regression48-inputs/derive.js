(function deriveReg48(){
 const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source")),pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))});
 const need=(v,m)=>{if(!v)throw Error(m)},clone=v=>JSON.parse(JSON.stringify(v)),dump=v=>JSON.stringify(v,null,2)+"\n";
 const old=load("f64div_r154_native_files"),new80=load("singlediv_r155_native_files"),oldIndex=JSON.parse(old["source-index.json"]);
 for(const [n,p]of Object.entries(oldIndex.files))need(JSON.stringify(pin(old[n]))===JSON.stringify(p),"whole frozen original48 source "+n);
 function apply(before,edits,name){let s=before;for(const e of edits){need(s.split(e.before).length-1===e.count,"exact forward count "+name);s=s.split(e.before).join(e.after);}let inv=s;for(const e of [...edits].reverse()){need(inv.split(e.after).length-1===e.count,"exact inverse count "+name);inv=inv.split(e.after).join(e.before);}need(inv===before,"entire original restored "+name);return s;}
 const files={...old},edits={};
 edits["binding.py"]=[
 {before:"41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c",after:"fe3656c876c700d9e057b27ac1cbd1ea997c52f14b4e76935958d726448a72b4",count:1},
 {before:"heptatorch.f64-div48.native-source.r154.v1",after:"heptatorch.f64-div48-regression3400.native-source.r155.v1",count:1},
 {before:"PASS_IDENTICAL_DIV3399_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS",after:"PASS_IDENTICAL_SINGLEDIV3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS",count:1},
 {before:'first["functions"]==second["functions"]==3399',after:'first["functions"]==second["functions"]==3400',count:1}];
 edits["cold-reader.py"]=clone(load("singlediv_r155_native_preview_edits")["cold-reader.py"]);
 edits["source-bridge.py"]=clone(load("singlediv_r155_native_preview_edits")["source-bridge.py"]);
 edits["preflight.py"]=[{before:"PAIRED3399_COLD",after:"PAIRED3400_COLD",count:1}];
 const immediate={schema:"heptatorch.div48-on3400.whole-immediate-inverses.r155.v1",files:{},numeric_observers_unchanged:true};
 const proof=JSON.parse(old["whole-source-inverses.json"]);proof.schema="heptatorch.div48-on3400.whole-source-inverses.r155.v1";
 for(const [name,es]of Object.entries(edits)){files[name]=apply(old[name],es,name);const basis="basis-original-div48-"+name;files[basis]=old[name];
   immediate.files[name]={basis,original:pin(old[name]),effective:pin(files[name]),edits:es};
   const p=proof.files[name];p.edits.push(...es);p.effective=pin(files[name]);need(apply(files[p.basis],p.edits,"whole oldest chain "+name)===files[name],"full ancestor chain");
 }
 need(files["source-bridge.py"]===new80["source-bridge.py"]&&files["cold-reader.py"]===new80["cold-reader.py"],"same actual3400 validated admission helpers");
 files["basis-original-div48-whole-source-inverses.json"]=old["whole-source-inverses.json"];
 files["whole-source-inverses.json"]=dump(proof);files["whole-immediate-inverses.json"]=dump(immediate);
 const C=JSON.parse(old["runtime-config.json"]),N=load("singlediv_r155_native_config");
 const changedConfig=["cold_root","source","native","parent","cold_source_files","arguments","cold_files"];
 for(const k of changedConfig)C[k]=clone(N[k]);
 C.schema="heptatorch.f64-div48-regression3400.native-runtime-bindings.r155.v1";
 for(const k of Object.keys(C))if(k!=="schema"&&!changedConfig.includes(k))need(JSON.stringify(C[k])===JSON.stringify(JSON.parse(old["runtime-config.json"])[k]),"entire original reference/custody configuration "+k);
 files["runtime-config.json"]=dump(C);
 const unchanged=Object.keys(old).filter(n=>!["source-index.json","runtime-config.json","whole-source-inverses.json",...Object.keys(edits)].includes(n));
 for(const n of unchanged)need(files[n]===old[n],"whole original observer retained "+n);
 const required=["engine.py","model.py","model-derivation.json","run.py","reader.py","cases.py","cases.json","gate_stage.py","fixed215-validation-block.py","fixed215-validation-derivation.json","population-origin.json","original277-source-pins.json"];
 for(const n of required)need(unchanged.includes(n),"required entire numeric observer "+n);
 delete files["source-index.json"];
 const index={...oldIndex,schema:"heptatorch.f64-div48-regression3400.native-source.r155.v1",files:Object.fromEntries(Object.keys(files).sort().map(n=>[n,pin(files[n])])),whole_original48_observers_unchanged:true,source_and_cold_bound_to_actual3400:true};
 files["source-index.json"]=dump(index);
 const oldController=load("f64div_r154_native_controller"),ce=[
 {before:"Execute the frozen new48 admission, original resource gate and complete original raw replay.",after:"Regress the original48 division cases on3400 with unchanged original observers and full raw replay.",count:1},
 {before:"heptatorch.div48.native-and-whole-replay.r154.v1",after:"heptatorch.div48-regression3400.native-and-whole-replay.r155.v1",count:1},
 {before:"PAIRED3399_COLD",after:"PAIRED3400_COLD",count:1}];
 const controller=apply(oldController,ce,"complete original48 controller");
 const extras={"controller.py":controller,"original-div48-controller.py":oldController,
 "controller-inverse.json":dump({original:pin(oldController),effective:pin(controller),edits:ce,all_original_process_numeric_replay_assertions_unchanged:true})};
 const root="/data/heptatorch-ng6-div48-regression3400-native-r155-v1";
 const packet={schema:"heptatorch.div48-regression3400.complete-native-capsule.r155.v1",root,source_manifest:pin(files["source-index.json"]),files:Object.fromEntries([...Object.entries(files).map(([n,s])=>["probe/"+n,{text:s,...pin(s)}]),...Object.entries(extras).map(([n,s])=>[n,{text:s,...pin(s)}])])};
 const report={status:"PASS_COMPLETE_ORIGINAL48_UNCHANGED_OBSERVERS_AND_CURRENT3400_BINDINGS",probe_files:Object.keys(files).length,outer_files:Object.keys(packet.files).length,unchanged_original_files:unchanged.map(n=>({path:n,pin:pin(files[n])})),changed_admission_files:immediate.files,configuration_keys_rebound:changedConfig,original_reference_root:C.reference_root,source:C.source,native:C.native,controller_inverse:JSON.parse(extras["controller-inverse.json"]),native_or_Torch_executed:false};
 store("singlediv_r155_reg48_files",files);store("singlediv_r155_reg48_packet",packet);store("singlediv_r155_reg48_packet_raw",dump(packet));store("singlediv_r155_reg48_derivation_report",report);store("singlediv_r155_reg48_config",C);store("singlediv_r155_reg48_controller",controller);
 return {files:report.probe_files,outer_files:report.outer_files,packet:pin(dump(packet)),source:C.source,native:C.native,unchanged:unchanged.length};
})