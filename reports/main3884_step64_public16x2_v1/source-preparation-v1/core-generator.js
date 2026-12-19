function generateMain3884StepWordApplicationCore(input,U){
 const need=(v,m)=>{if(!v)throw Error("3884 step32 source: "+m);},id=s=>U.identity(s),copy=x=>JSON.parse(JSON.stringify(x));
 need(input.schema==="heptatorch.main3884.step32.application-core-input.v1","whole input schema");
 const source=input.source,files={},rows=[];
 function derive(name,before,operations,basis){
  let current=before;const edits=[];
  for(const operation of operations){
   const [a,b,label]=operation;need(typeof a==="string"&&a.length&&a!==b,"nonempty exact edit "+name);
   const count=current.split(a).length-1;need(count>0,"complete source context "+name+"/"+label);
   const positions=[];let at=0;for(;;){const p=current.indexOf(a,at);if(p<0)break;positions.push(p);at=p+a.length;}
   const old=current;current=current.split(a).join(b);
   need(current.split(b).length-1===count,"unambiguous complete inverse "+name+"/"+label);
   need(current.split(b).join(a)===old,"complete source reverse "+name+"/"+label);
   edits.push({before:a,after:b,occurrences:count,label,complete_before_identity:id(old),complete_after_identity:id(current),original_character_offsets:positions});
  }
  let inv=current;for(const e of [...edits].reverse())inv=inv.split(e.after).join(e.before);
  need(inv===before,"whole inverse "+name);
  const row={name,basis,complete_before:before,complete_after:current,before_identity:id(before),after_identity:id(current),edits,whole_forward_equal:true,whole_inverse_equal:true};
  rows.push(row);files[name]=current;return current;
 }
 const parent=input.parent,oldCommon=id(parent["common.py"]),ns="tests/main3884_step64_public16x2_v1";
 const oldSourceLine=parent["common.py"].split("\n").find(x=>x.startsWith("SOURCE="));
 const common=derive("common.py",parent["common.py"],[
  ["3870","3884","independent source labels"],
  ["wide3884","step3884","independent step profile module labels"],
  ["public48-wide8","float-step32","new application schema"],
  [oldSourceLine,"SOURCE="+JSON.stringify(source),"exact new complete source"],
  ["wide48/wide8","F32-step16/F64-step16","accurate independent profile description"]
 ],"complete original3870 common.py");
 const commonPin=id(common);
 for(const name of ["build_admission.py","run_native.py","observe_resource.py","controller.py"]){
  let ops=[["3870","3884","independent source labels"],["wide3884","step3884","independent step profile labels"],
   [oldCommon.sha256,commonPin.sha256,"complete new common module binding"]];
  if(name==="observe_resource.py")ops.push(["bytes="+oldCommon.bytes+",sha256=","bytes="+commonPin.bytes+",sha256=","exact common byte count"]);
  if(parent[name].includes('("public48","wide8")'))ops.push(['("public48","wide8")','("f32step16","f64step16")',"two complete original step profiles"]);
  if(parent[name].includes("public48-wide8"))ops.push(["public48-wide8","float-step32","exact new application schema"]);
  if(name==="controller.py"){
   ops.push(["tests/main3884_wide_adam_public48_8_v1",ns,"independent application namespace"]);
   ops.push(["wide48-8","step16x2","independent complete archived application root"]);
   ops.push(['"--output",str(source_out)]','"--historical-root",str(historical),"--output",str(source_out)]',"complete original historical source locks before runtime"]);
   ops.push(["PASS_CURRENT3884_ORIGINAL48_AND8_ON_BOTH_COLD_IMAGES","PASS_CURRENT3884_ORIGINAL_F32STEP16_AND_F64STEP16_ON_BOTH_COLD_IMAGES","new exact runtime scope label"]);
  }
  if(name==="run_native.py")ops.push(["Run every frozen48/8 public case","Run every original F32-step16/F64-step16 case","accurate original case scope"]);
  if(name==="controller.py")ops.push(["Run all original48/8 cases","Run both original F32/F64 step16 suites","accurate original suite scope"]);
  derive(name,parent[name],ops,"complete original3870 "+name);
 }
 derive("reference.py",input.reference_template,[["__COMMON_SHA__",commonPin.sha256,"complete current shared helper"]],"new entire historical restoration template with unchanged three original entrypoints");
 derive("check_source.py",input.checker_template,[["__COMMON_SHA__",commonPin.sha256,"complete current shared helper"]],"new entire source admission template");
 for(const profile of ["f32step16","f64step16"]){
  const original=input.profiles[profile];
  const oldSource=original["native.py"].split("\n").find(x=>x.startsWith("SOURCE="));
  const oldImage=original["native.py"].split("\n").find(x=>x.startsWith("NATIVE="));
  derive(profile+"/native.py",original["native.py"],[
   [oldSource,"SOURCE="+JSON.stringify(source),"exact current source binding"],
   [oldImage,"NATIVE=None","close old standalone image main; actual image comes from whole current cold binding"]
  ],"complete fixed b9fce "+original.historical_package+"/native.py");
  for(const name of ["cases.json","public_wire.py","reader.py","compare_component.py"])files[profile+"/"+name]=original[name];
  files[profile+"/historical-source-lock.json"]=original["source-lock.json"];
  const local={schema:"heptatorch.main3884.complete-original-step-profile-source.v1",
   historical_package:original.historical_package,historical_source_lock:id(original["source-lock.json"]),
   files:["cases.json","native.py","public_wire.py","reader.py","compare_component.py","historical-source-lock.json"].map(name=>({path:name,...id(files[profile+"/"+name])}))};
  files[profile+"/source-lock.json"]=JSON.stringify(local,null,2)+"\n";
  const before=original["native.py"],after=files[profile+"/native.py"];
  const body=s=>s.slice(s.indexOf("def observe("),s.indexOf("\ndef main(",s.indexOf("def observe(")));
  need(body(before)===body(after),"entire original observe body unchanged "+profile);
  need(original["public_wire.py"].includes("HTOPT067")&&original["reader.py"].includes("HTOPT067"),"already matching original067 encoder/decoder");
 }
 files["basis-resource.py"]=parent["basis-resource.py"];files["basis-supervisor.py"]=parent["basis-supervisor.py"];
 files["historical-inputs.json"]=JSON.stringify(input.history,null,2)+"\n";
 const provenance={schema:"heptatorch.main3884.float-step32.complete-source-derivation.v1",source,
  parent_application_publication:input.parent_publication,historical_publication:input.history.publication,
  complete_derived_files:rows,complete_historical_inputs:input.history,
  complete_original_profile_sources:Object.fromEntries(Object.entries(input.profiles).map(([p,r])=>[p,Object.fromEntries(Object.entries(r).filter(([k])=>k!=="historical_package").map(([n,v])=>[n,id(v)]))])),
  original_resource_limits:copy(input.parent_contract.original_resource_limits),
  unchanged_resource:id(parent["basis-resource.py"]),unchanged_supervisor:id(parent["basis-supervisor.py"]),
  original_case_objects_changed:false,original_native_observe_body_changed:false,
  original_public_wire_changed:false,original_pure_reader_changed:false,original_comparator_changed:false,
  Python_executed:false,native_executed:false,Torch_executed:false,qualification:"SOURCE_ONLY_NEW3884_RUNTIME_PENDING"};
 files["source-provenance.json"]=JSON.stringify(provenance,null,2)+"\n";
 return{schema:"heptatorch.main3884.step32.complete-application-core.v1",namespace:ns,source,files,complete_provenance:provenance,
  current_complete_image:null,source_only:true,native_executed:false,Torch_executed:false,qualification:"SOURCE_ONLY"};
}