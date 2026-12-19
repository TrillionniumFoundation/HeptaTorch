function generateMain3777Original94(input,U){
 const need=(x,m)=>{if(!x)throw Error(m);}, count=(s,x)=>s.split(x).length-1;
 const files={},edits=[];
 for(const [key,row]of Object.entries(input.originals)){need(U.identity(row.raw).bytes===row.origin.bytes&&U.identity(row.raw).sha256===row.origin.sha256,"whole prior "+key);files[key]=row.raw;}
 function edit(key,label,before,after,n=1){const old=files[key];need(count(old,before)===n&&n>0&&before!==after,"exact replacement population "+key+" "+label);const locations=[];let next="",cursor=0;for(let a=0;a<n;a++){const at=old.indexOf(before,cursor);locations.push({original:at,current:next.length+(at-cursor)});next+=old.slice(cursor,at)+after;cursor=at+before.length;}next+=old.slice(cursor);need(count(next,after)===n&&next.split(after).join(before)===old,"complete global inverse "+key);let restored=next;for(const p of locations.slice().reverse()){need(restored.slice(p.current,p.current+after.length)===after,"exact inverse location");restored=restored.slice(0,p.current)+before+restored.slice(p.current+after.length);}need(restored===old,"complete positional inverse");edits.push({key,label,before,after,count:n,locations,original:U.identity(old),current:U.identity(next),global_inverse:true,coordinate_inverse:true});files[key]=next;}
 files["common.py"]=input.common.raw;files["cold_binding.py"]=input.cold_binding.raw;
 const oldCommon=U.identity(input.originals["common.py"].raw).sha256,newCommon=U.identity(input.common.raw).sha256;
 for(const key of ["adapt.py","stage.py","qualify.py","reference.py","archive.py"]){const n=count(files[key],oldCommon);if(n)edit(key,"exact new shared common SHA",oldCommon,newCommon,n);}
 for(const key of ["adapt.py","stage.py","run.py","qualify.py"]){
   for(const [before,after]of [["combined3439","current3777"],["COMBINED3439","CURRENT3777"],["Combined3439","Current3777"]]){
     const n=count(files[key],before);if(n)edit(key,"current source/schema labels",before,after,n);
   }
 }
 const key="adapt.py";
 const oldSource='dict(bytes=11299969,sha256="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51")';
 edit(key,"whole current source",oldSource,'dict(bytes='+input.source.bytes+',sha256="'+input.source.sha256+'")');
 for(const [before,after,n] of [
   ['cfg["functions"]==3439 and cfg["units_planned"]==62 and cfg["products_per_build"]==128','cfg["functions"]==3777 and cfg["units_planned"]==63 and cfg["products_per_build"]==130',1],
   ['"heptatorch.int64-original94-current3777.actual-cold-binding.v1"','"heptatorch.main3777.three-application.actual-cold-binding.v1"',1],
   ['report["functions"]==3439','report["functions"]==3777',1],
   ['report["units_planned"]==62','report["units_planned"]==63',1],
   ['PASS_EXACT_RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY_DOUBLE_COLD_BUILD_ONLY','PASS_EXACT_MAIN3777_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY',2],
   ['paired["functions"]==3439','paired["functions"]==3777',1],
   ['paired["units_per_cold"]==62 and paired["independently_produced_objects"]==124','paired["units_per_cold"]==63 and paired["independently_produced_objects"]==126',1],
   ['paired["application_compiler_linker_children"]==126','paired["application_compiler_linker_children"]==128',1],
   ['len(paired["complete_compared_files"])==128','len(paired["complete_compared_files"])==130',1],
   ['all128 complete products','all130 complete products',1],
   ['len(functions)==len(matches)==3439','len(functions)==len(matches)==3777',1],
   ["pair['functions']==count==3439","pair['functions']==count==3777",1],
   ["pair['units_per_cold']==62 and pair['independently_produced_objects']==124","pair['units_per_cold']==63 and pair['independently_produced_objects']==126",1],
   ["pair['application_compiler_linker_children']==126","pair['application_compiler_linker_children']==128",1],
   ["len(pair['complete_compared_files'])==128","len(pair['complete_compared_files'])==130",1],
   ["actual128 products","actual130 products",1],
   ['count=2846 if a.baseline else 3439','count=2846 if a.baseline else 3777',1],
   ["build['units_planned']==62","build['units_planned']==63",1],
   ['build["units_planned"]==62','build["units_planned"]==63',2],
   ['original62-unit cold report','original63-unit cold report',1],
   ['3439 Int64 combined candidate.','3777 Int64 current candidate.',1],
   ['functions=3439','functions=3777',2],
   ['prepare3439.py','prepare3777.py',1]
 ])edit(key,"current actual source/cold quantities",before,after,n);
 edit("stage.py","63-unit current admission","functions=3439,units_planned=62,products_per_build=128","functions=3777,units_planned=63,products_per_build=130");
 edit("run.py","derived current producers","prepare3439.py","prepare3777.py",2);
 need(JSON.parse(files["reference-inputs.json"]).reader.sha256 === U.identity(files["reference.py"]).sha256 && files["reference.py"]===input.originals["reference.py"].raw,"original standalone reference recovery module and reader pin unchanged");
 for(const key of Object.keys(files)){
   if(["common.py","cold_binding.py"].includes(key))continue;
   let restored=files[key];
   for(const row of edits.filter(x=>x.key===key).reverse()){need(count(restored,row.after)===row.count,"inverse final population");restored=restored.split(row.after).join(row.before);}
   need(restored===input.originals[key].raw,"entire Original94 interface recovered "+key);
 }
 return {schema:"heptatorch.main3777.original94-source-result.v1",source:input.source,complete_files:files,complete_source_edits:edits,
   original94_case_objects_changed:false,original_pure94_changed:false,original_3668_tensor_field_comparator_changed:false,
   original_92_reference_recovery_body_changed:false,shared_source_binding:input.shared_source_binding,shared_source_input:input.shared_source_input,
   current_runtime_images:{a:null,b:null},Python_executed:false,native_executed:false,Torch_executed_this_run:false,qualification:"HOLD"};
}