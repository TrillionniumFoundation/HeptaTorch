function runCase12HostSourceControls(identity, originalSource, derivedSource, dependencyRaw, streamingSource) {
 const need=(ok,label)=>{if(!ok)throw Error(label);};
 const dependencies=JSON.parse(dependencyRaw);
 for(const key of ["identity","codec","lossless_json"])
  need(JSON.stringify(identity(dependencies[key].source))===JSON.stringify(dependencies[key].identity),"whole dependency "+key);
 const codec=new Function(dependencies.codec.source)(),parseJSON=new Function(dependencies.lossless_json.source)();
 const streaming=new Function("return ("+streamingSource+");")()();
 const before=new Function("return ("+originalSource+");")()(identity,codec,parseJSON,streaming);
 const after=new Function("return ("+derivedSource+");")()(identity,codec,parseJSON,streaming);
 const preserved={};
 for(const key of ["records","decodeChunks","receivePreparation","receivePart","assembleStream","readCompleteFile","toHex","fromHex"]){
  need(before[key].toString()===after[key].toString(),"whole unchanged public helper "+key);
  preserved[key]=identity(after[key].toString());
 }
 for(const[key,value]of Object.entries(before.profiles))
  need(JSON.stringify(value)===JSON.stringify(after.profiles[key]),"existing profile unchanged "+key);
 const extract=(source,name,next)=>{
  const a=source.indexOf("  function "+name+"("),b=source.indexOf("  function "+next+"(",a+1);
  need(a>=0&&b>a,"entire private function "+name);return source.slice(a,b);
 };
 const oldBinarySource=extract(originalSource,"binaryPopulation","validatePopulation");
 const newBinarySource=extract(derivedSource,"binaryPopulation","validatePopulation");
 const oldBinary=new Function("need","return ("+oldBinarySource+");")(need);
 const newBinary=new Function("need","return ("+newBinarySource+");")(need);
 const members=["payload-plan.json","complete-selection-before-packing.json","complete-prepared-inventory-before-matrix.json"];
 const base=members.map((name,i)=>({line:i+1,value:{status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:name}}));
 oldBinary(base,members);newBinary(base,members);
 const refusals=[];
 const rejected=(label,call)=>{
  let error=null;try{call();}catch(exc){error=String(exc.message??exc);}
  need(error!==null,"expected source control refusal "+label);refusals.push({label,error});
 };
 const fields=["original_member","encoded","complete_identity","compressed_identity","encoding",
  "chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"];
 for(const field of fields){
  const row={line:99,value:{status:"NOT_AN_ORIGINAL_BINARY_CHUNK",[field]:field==="original_member"?"payload-plan.json":"control"}};
  oldBinary([...base,row],members);
  rejected("wrong_status_with_"+field,()=>newBinary([...base,row],members));
 }
 const noStatus={line:99,value:{encoded:"control"}};
 oldBinary([...base,noStatus],members);
 rejected("missing_binary_status",()=>newBinary([...base,noStatus],members));
 rejected("unknown_binary_member",()=>newBinary([...base,{line:99,value:{status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:"unlisted.bin"}}],members));
 rejected("missing_declared_binary_member",()=>newBinary(base.slice(1),members));
 const ordinary={line:100,value:{status:"ORDINARY_SOURCE_RECORD",complete_files:26}};
 newBinary([...base,ordinary],members);
 const pinSource=extract(derivedSource,"pin","report");
 const unique=(rows,status)=>{const found=rows.filter(row=>row.value.status===status);need(found.length===1,"one complete source admission "+status);return found[0];};
 const equal=(a,b)=>{
  if(a===b)return true;
  if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
  const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((key,i)=>key===y[i]&&equal(a[key],b[key]));
 };
 const pin=new Function("need","unique","equal","profiles","return ("+pinSource+");")(need,unique,equal,after.profiles);
 const profile=after.profiles.case12criticalv1;
 const admissions=[
  {line:1,value:{status:after.profiles.coldv2.pinStatus,complete_files:18,whole_source_records:2,whole_archive_copy_edits:4,native_executed:false}},
  {line:2,value:{status:profile.pinStatus,complete_files:26,whole_source_records:2,unchanged_cold_validator_bytes:29907,original_native_or_reference_reexecuted:false}}
 ];
 need(equal(pin(admissions,profile),admissions[1].value),"both exact source admission control records");
 const mutations=[
  ["missing_original_source_gate",rows=>rows.slice(1)],
  ["missing_new_source_gate",rows=>rows.slice(0,1)],
  ["wrong_original_source_count",rows=>{rows[0].value.complete_files=17;return rows;}],
  ["wrong_new_source_count",rows=>{rows[1].value.complete_files=25;return rows;}],
  ["wrong_original_inverse_count",rows=>{rows[0].value.whole_archive_copy_edits=3;return rows;}],
  ["wrong_preserved_cold_validator_extent",rows=>{rows[1].value.unchanged_cold_validator_bytes=29908;return rows;}],
  ["new_execution_flag_true",rows=>{rows[1].value.original_native_or_reference_reexecuted=true;return rows;}],
  ["original_execution_flag_true",rows=>{rows[0].value.native_executed=true;return rows;}],
  ["extra_source_admission_field",rows=>{rows[1].value.omitted=true;return rows;}],
  ["reversed_admission_order",rows=>{rows[0].line=3;return rows;}],
  ["duplicated_new_source_admission",rows=>[...rows,rows[1]]]
 ];
 for(const[label,mutate]of mutations){
  const rows=mutate(JSON.parse(JSON.stringify(admissions)));
  rejected(label,()=>pin(rows,profile));
 }
 need(Object.isFrozen(after.profiles)&&Object.isFrozen(profile)&&Object.isFrozen(profile.contractIdentity),
  "new profile and nested full contract pin frozen");
 let mutated=false;
 try{new Function("object",'"use strict";object.sha256="0".repeat(64);')(profile.contractIdentity);mutated=true;}catch{}
 need(!mutated,"nested complete contract pin cannot be changed");
 return{
  schema:"heptatorch.case12-host-source-structural-controls.v1",
  status:"PASS_SOURCE_HELPER_CONTROLS_ONLY_ACTUAL_RECEIVING_OPEN",
  complete_original_receiver:identity(originalSource),complete_derived_receiver:identity(derivedSource),
  unchanged_public_helpers:preserved,unchanged_previous_profiles:Object.keys(before.profiles),
  private_helpers:{original_binary_population:identity(oldBinarySource),new_binary_population:identity(newBinarySource),new_source_pin:identity(pinSource)},
  old_wrong_status_record_ignored_controls:fields.length+1,new_explicit_refusals:refusals,
  complete_original_and_new_admission_control_accepted:true,nested_profile_pin_frozen:true,
  boundaries:{controls_use_handwritten_records:true,complete_positive_preparation_fixture_executed:false,
   actual_original_case12_reports_received:false,actual_Python_executed:false,native_or_Torch_executed:false}
 };
}