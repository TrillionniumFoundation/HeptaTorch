function createTensor188DriverDataExtractor(deps){
"use strict";
const{U,UTF8,Git,C,Capture}=deps,need=(v,m)=>{if(!v)throw Error("Tensor188 data extractor: "+m);};let last=null;
function own(v,k,required=false){const d=v!==null&&(typeof v==="object"||typeof v==="function")?Object.getOwnPropertyDescriptor(v,k):null;need(!required||!!d,"required own field "+k);need(!d||Object.hasOwn(d,"value"),"owned accessor refused before reading "+k);return d?.value;}
function plain(v){need(v&&typeof v==="object"&&(Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null)&&Object.getOwnPropertySymbols(v).length===0,"owned plain capture record");}
function copy(v,path,replace,omit,omitted){
 if(v===null||v===undefined)return v;plain(v);const out=Object.create(null);
 for(const key of Object.getOwnPropertyNames(v)){const d=Object.getOwnPropertyDescriptor(v,key);need(d&&Object.hasOwn(d,"value"),"owned data descriptor "+path+"."+key);
  if(omit.includes(key)){omitted.push({path:path+"."+key,reason:"known retained callable capture/interface object only",was_null:d.value===null,original_value_retained_by_caller:true});continue;}
  const value=Object.hasOwn(replace,key)?replace[key](d.value,path+"."+key):d.value;Object.defineProperty(out,key,{value,enumerable:d.enumerable,writable:true,configurable:true});
 }return out;
}
function array(values,path,fn){need(Array.isArray(values)&&Object.getPrototypeOf(values)===Array.prototype,"owned capture list "+path);const out=[];for(let i=0;i<values.length;i++){const d=Object.getOwnPropertyDescriptor(values,String(i));need(d&&Object.hasOwn(d,"value"),"owned dense data entry "+path);out.push(fn(d.value,path+"."+i));}return out;}
function extract(primary,snapshot){
 const local={complete_original_primary:primary,complete_original_snapshot:snapshot,complete_data_packet:null,omitted_interfaces:[],complete_portable_snapshot:null,complete_capture_raw:null,complete_capture_identity:null,capture_instance:null,complete_original_throw:{present:false,value:undefined}};last=local;
 try{
  plain(primary);need(typeof own(primary,"return_present",true)==="boolean"&&typeof own(primary,"throw_present",true)==="boolean"&&own(primary,"return_present")!==own(primary,"throw_present"),"one explicit original primary outcome, including undefined");
  need(Object.getOwnPropertyDescriptor(primary,"complete_original_return")&&Object.getOwnPropertyDescriptor(primary,"complete_original_throw"),"both original value slots exist independent of presence");
  plain(snapshot);const ownedBoundary=own(snapshot,"complete_boundary_local",true);for(const key of ["complete_tool_events","complete_state_events","complete_state_values","complete_operation_locals","complete_capture_attempts"])need(Array.isArray(own(ownedBoundary,key,true)),"complete owned boundary list "+key);const omitted=local.omitted_interfaces;
  const phase=(value,path)=>copy(value,path,{},["capture_instance"],omitted);
  const evidence=(value,path)=>copy(value,path,{complete_capture:(v,p)=>copy(v,p,{},["capture_instance"],omitted)},[],omitted);
  const failed=(value,path)=>copy(value,path,{A:phase,B:phase,evidence},[],omitted);
  const driver=copy(own(snapshot,"complete_driver_local",true),"complete_driver_local",{complete_phase_A_local:phase,complete_phase_B_local:phase,complete_failed_member_capture:failed},[],omitted);
  const boundary=copy(own(snapshot,"complete_boundary_local",true),"complete_boundary_local",{
   complete_operation_locals:(values,path)=>array(values,path,(v,p)=>copy(v,p,{complete_member_local_capture:phase},[],omitted)),
   complete_capture_attempts:(values,path)=>array(values,path,(v,p)=>copy(v,p,{},["instance"],omitted))
  },[],omitted);
  const packet=copy(snapshot,"root_snapshot",{complete_driver_local:()=>driver,complete_boundary_local:()=>boundary},["retained_original_member"],omitted);
  local.complete_data_packet={schema:"heptatorch.public.tensor3908.single-member-complete-data-extraction.v1",complete_original_primary:primary,complete_data_snapshot:packet,omitted_callable_interfaces:omitted,original_SDK_values_and_shared_references_retained:true,owned_capture_record_copies_are_explicit:true,known_callable_interfaces_are_not_SDK_values:true,original_SDK_returns_throws_and_state_values_not_filtered:true,old_execution_status:"UNKNOWN"};
  return local.complete_data_packet;
 }catch(e){local.complete_original_throw={present:true,value:e};throw e;}
}
function render(primary,snapshot){
 const packet=extract(primary,snapshot),local=last;
 try{
  const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});local.capture_instance=cap;
  const event=cap.record("Root.complete.Tensor188.single-driver.data",packet);local.complete_portable_snapshot=cap.snapshot();
  need(event.capture_failed!==true,"Root typed extraction refused; complete original packet and primary remain local");
  local.complete_capture_raw=C.render(C.pack(local.complete_portable_snapshot));
  local.complete_capture_identity={blob_sha:Git.gitBlob(UTF8.encode(local.complete_capture_raw)),...U.identity(local.complete_capture_raw)};
  return{schema:"heptatorch.public.tensor3908.single-member-data-capture-result.v1",complete_capture_raw:local.complete_capture_raw,complete_capture_identity:local.complete_capture_identity,complete_omitted_callable_interfaces:local.omitted_interfaces,old_execution_status:"UNKNOWN"};
 }catch(e){local.complete_original_throw={present:true,value:e};if(local.complete_portable_snapshot===null&&local.capture_instance){try{local.complete_portable_snapshot=local.capture_instance.snapshot();}catch(s){local.complete_secondary_snapshot_throw={present:true,value:s};}}throw e;}
}
return Object.freeze({extract,render,getLastExtraction:()=>last});
}
