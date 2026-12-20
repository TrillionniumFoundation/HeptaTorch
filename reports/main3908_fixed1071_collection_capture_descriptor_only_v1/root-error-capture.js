function createFixed1071RootErrorAwareCapture(C,U,limits){
"use strict";
const records=[],vault=[],byText=new Map(),fallback=new Map(),secondary=[];let uniqueStringBytes=0,terminal=null,used=false,hasReturn=false,hasThrow=false,originalReturn,originalThrow,deliveryThrew=false,deliveryThrow;
const rootIntrinsicErrorStack=Object.getOwnPropertyDescriptor(new Error("Root intrinsic Error.stack descriptor"),"stack"),rootAccessorReads=[],rootAccessorThrows=new Map();
function rootReadIntrinsicStack(value,path,descriptor){const formatting=Object.getOwnPropertyDescriptor(Error,"prepareStackTrace");need(!formatting||(Object.hasOwn(formatting,"value")&&formatting.value===undefined),"custom Error stack formatter refused before intrinsic read");const row={ordinal:rootAccessorReads.length,path:path.slice(),exact_intrinsic_getter:true,exact_intrinsic_setter:true,complete_descriptor:{kind:"accessor",enumerable:descriptor.enumerable,configurable:descriptor.configurable,get_source:rootFunctionSource(descriptor.get),set_source:rootFunctionSource(descriptor.set)},attempted:true,returned:false,thrown:false,complete_original_return:undefined,original_throw_present:false,original_throw_type:null};rootAccessorReads.push(row);try{const result=Reflect.apply(rootIntrinsicErrorStack.get,value,[]);row.returned=true;row.complete_original_return=result;return result;}catch(e){row.thrown=true;row.original_throw_present=true;row.original_throw_type=e===null?"null":typeof e;rootAccessorThrows.set(row.ordinal,e);throw e;}}
function need(v,s){if(!v)throw Error("Tensor3908 independent batch capture: "+s);}
need(limits&&limits.maximum_events===4096&&limits.maximum_unique_string_bytes===268435456&&limits.large_string_threshold===4096,"fixed per-batch capture bounds");
function rootDescriptor(object,key){if(object===null||(typeof object!=="object"&&typeof object!=="function"))return null;let current=object,depth=0;const seen=new Set();while(current!==null){if(seen.has(current))throw Error("Root descriptor prototype cycle");seen.add(current);const descriptor=Object.getOwnPropertyDescriptor(current,key);if(descriptor)return{descriptor,prototype_depth:depth};current=Object.getPrototypeOf(current);depth++;}return null;}
function rootFunctionSource(fn){return typeof fn==="function"?Function.prototype.toString.call(fn):null;}
function rootDescriptorSummary(object,key){const found=rootDescriptor(object,key);if(!found)return{found:false,kind:null,prototype_depth:null};const d=found.descriptor,data=Object.hasOwn(d,"value");return{found:true,kind:data?"data":"accessor",prototype_depth:found.prototype_depth,enumerable:d.enumerable,configurable:d.configurable,writable:data?d.writable:null,data_type:data?(d.value===null?"null":typeof d.value):null,get_source:rootFunctionSource(d.get),set_source:rootFunctionSource(d.set),accessor_read:false};}
function rootDataField(object,key){const found=rootDescriptor(object,key);return found&&Object.hasOwn(found.descriptor,"value")?found.descriptor.value:undefined;}
function rootDescriptorDescription(e){const r={value_type:e===null?"null":typeof e,complete_descriptor_summaries:{},intrinsic_stack_read_ordinal:null};for(const k of ["name","message","stack"]){const summary=rootDescriptorSummary(e,k);r.complete_descriptor_summaries[k]=summary;const value=summary.kind==="data"?rootDataField(e,k):undefined;r[k]=typeof value==="string"?value:null;}return r;}
function describe(e){return rootDescriptorDescription(e);}
function rootIsIntrinsicStack(value,key,d){return value instanceof Error&&key==="stack"&&d&&rootIntrinsicErrorStack&&!Object.hasOwn(d,"value")&&!Object.hasOwn(rootIntrinsicErrorStack,"value")&&typeof rootIntrinsicErrorStack.get==="function"&&d.get===rootIntrinsicErrorStack.get&&d.set===rootIntrinsicErrorStack.set&&d.enumerable===rootIntrinsicErrorStack.enumerable&&d.configurable===rootIntrinsicErrorStack.configurable;}
function rootPrototypeName(value){const ctor=rootDescriptor(Object.getPrototypeOf(value),"constructor");need(!ctor||Object.hasOwn(ctor.descriptor,"value"),"no Error prototype constructor accessor");if(!ctor)return null;const named=rootDescriptor(ctor.descriptor.value,"name");need(!named||Object.hasOwn(named.descriptor,"value"),"no Error constructor name accessor");return named&&typeof named.descriptor.value==="string"?named.descriptor.value:null;}
function rootPreflightError(value,keys){for(const key of keys){const d=Object.getOwnPropertyDescriptor(value,key);need(d&&(Object.hasOwn(d,"value")||rootIsIntrinsicStack(value,key,d)),"Error own accessor refused before any intrinsic read");}for(const key of ["name","message"]){const found=rootDescriptor(value,key);need(!found||Object.hasOwn(found.descriptor,"value"),"Error formatting accessor refused before intrinsic read");if(found){const v=found.descriptor.value;need(v===null||(typeof v!=="object"&&typeof v!=="function"),"Error formatting object coercion refused before intrinsic read");}}return rootPrototypeName(value);}

function stringRef(text,path,refs){if(text.length<limits.large_string_threshold)return text;let index=byText.get(text);if(index===undefined){const identity=U.identity(text);need(uniqueStringBytes+identity.bytes<=limits.maximum_unique_string_bytes,"complete unique string vault byte bound");index=vault.length;vault.push({index,identity,complete_text:text});byText.set(text,index);uniqueStringBytes+=identity.bytes;}refs.push({path:path.slice(),vault_index:index});return null;}
function portable(value){
 const strings=[],numbers=[],references=[],errors=[],seen=new Map();
 function visit(v,path){
  if(typeof v==="string")return stringRef(v,path,strings);
  if(typeof v==="number"&&(!Number.isSafeInteger(v)||Object.is(v,-0))){const b=new ArrayBuffer(8),d=new DataView(b);d.setFloat64(0,v,false);let bits="";for(let i=0;i<8;i++)bits+=d.getUint8(i).toString(16).padStart(2,"0");numbers.push({path:path.slice(),binary64_bits:bits});return null;}
  if(v===null||typeof v!=="object")return v;
  if(v instanceof Uint8Array)return v.slice();
  if(seen.has(v)){references.push({path:path.slice(),target:seen.get(v).slice()});return null;}seen.set(v,path.slice());
  const isError=v instanceof Error;need(isError||Array.isArray(v)||Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null,"plain original value or Error");
  const out=Array.isArray(v)?[]:Object.create(null),keys=isError?Object.getOwnPropertyNames(v):Object.keys(v);
  let errorInfo=null;if(isError){const prototypeName=rootPreflightError(v,keys);errorInfo={path:path.slice(),description:describe(v),prototype_name:prototypeName,complete_own_property_descriptors:keys.map(k=>{const d=Object.getOwnPropertyDescriptor(v,k);return{key:k,kind:Object.hasOwn(d,"value")?"data":"accessor",enumerable:d.enumerable,configurable:d.configurable,writable:d.writable??null,get_source:rootFunctionSource(d.get),set_source:rootFunctionSource(d.set)};})};errors.push(errorInfo);}
  for(const k of keys){const d=Object.getOwnPropertyDescriptor(v,k),intrinsicStack=isError&&rootIsIntrinsicStack(v,k,d);need(d&&(Object.hasOwn(d,"value")||intrinsicStack),"only original data properties or exact intrinsic Error.stack accessor");const originalValue=intrinsicStack?rootReadIntrinsicStack(v,path.concat(k),d):d.value;if(intrinsicStack){need(typeof originalValue==="string"||originalValue===undefined,"intrinsic Error.stack string or undefined");const observed=rootAccessorReads[rootAccessorReads.length-1];errorInfo.description.stack=typeof observed.complete_original_return==="string"?observed.complete_original_return:null;errorInfo.description.intrinsic_stack_read_ordinal=observed.ordinal;errorInfo.description.complete_descriptor_summaries.stack.accessor_read=true;}out[k]=visit(originalValue,path.concat(Array.isArray(v)?Number(k):k));}return out;
 }
 return{schema:"heptatorch.public.tensor3908.independent-batch-captured-value.v1",complete_value:C.pack(visit(value,[])),complete_string_references:strings,complete_numeric_bit_paths:numbers,complete_reference_paths:references,complete_Error_objects:errors};
}
function record(kind,value){
 const row={ordinal:records.length,kind,complete_value:null,capture_failed:false,complete_capture_error:null};records.push(row);fallback.set(row.ordinal,value);
 try{need(records.length<=limits.maximum_events,"one member event bound");row.complete_value=portable(value);fallback.delete(row.ordinal);}
 catch(e){row.capture_failed=true;row.complete_capture_error=describe(e);row.original_capture_error=e;}
 return row;
}
function required(kind,value){const r=record(kind,value);if(r.capture_failed)throw r.original_capture_error;return r;}
function compactState(key,value){
 const allowed=["schema","scope_id","batch_id","member_ordinal","phase","part_index","expected","status","event_ordinal"];
 let valid=typeof key==="string"&&value&&typeof value==="object"&&!Array.isArray(value)&&Object.keys(value).every(k=>allowed.includes(k));
 if(valid)for(const[k,v]of Object.entries(value)){if(k==="expected")valid=valid&&v&&Object.keys(v).sort().join(",")==="blob_sha,bytes,sha256";else valid=valid&&(v===null||typeof v==="string"||typeof v==="boolean"||Number.isSafeInteger(v));}
 need(valid,"compact state cannot embed cumulative member, part or IO arrays");return required("compact-state",{key,value});
}
async function tool(kind,args,invoke){required("tool."+kind+".arguments",args);let result;try{result=await invoke(args);}catch(e){record("tool."+kind+".throw",{original_thrown_value:e});throw e;}required("tool."+kind+".return",result);return result;}
function secondaryError(stage,e){secondary.push({stage,original_value:e,description:describe(e)});record("secondary."+stage,{original_thrown_value:e});}
async function run(operation,onCaptured){
 need(!used,"one independent operation per capture instance");used=true;
 try{originalReturn=await operation();hasReturn=true;const r=record("operation.original_return",originalReturn);if(r.capture_failed){deliveryThrew=true;deliveryThrow=r.original_capture_error;}}
 catch(e){originalThrow=e;hasThrow=true;record("operation.original_throw",{original_thrown_value:e});}
 finally{
  terminal={schema:"heptatorch.public.tensor3908.independent-batch-local-terminal.v1",status:hasThrow?"ORIGINAL_THROW_CAPTURED":deliveryThrew?"CAPTURE_FAILURE_AFTER_ORIGINAL_RETURN":hasReturn?"ORIGINAL_RETURN_CAPTURED":"NO_RETURN_OR_THROW",has_original_return:hasReturn,has_original_throw:hasThrow,event_count:records.length,capture_failures:records.filter(r=>r.capture_failed).length,unique_string_count:vault.length,unique_string_bytes:uniqueStringBytes,complete_prior_state_arrays_captured:0,remote_persistence_performed:false};
  if(typeof onCaptured==="function")try{const delivered=onCaptured(snapshot());need(delivered===undefined,"external capture callback must be synchronous");}catch(e){secondaryError("external-final-capture",e);if(!hasThrow&&!deliveryThrew){deliveryThrow=e;deliveryThrew=true;terminal.status="EXTERNAL_CAPTURE_THROW_AFTER_ORIGINAL_RETURN";}terminal.event_count=records.length;terminal.capture_failures=records.filter(r=>r.capture_failed).length;terminal.unique_string_count=vault.length;terminal.unique_string_bytes=uniqueStringBytes;}
 }
 if(hasThrow)throw originalThrow;if(deliveryThrew)throw deliveryThrow;return originalReturn;
}
function copy(v){if(v===null||typeof v!=="object")return v;if(v instanceof Uint8Array)return v.slice();if(Array.isArray(v))return v.map(copy);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,copy(x)]));}
function snapshot(){return copy({schema:"heptatorch.public.tensor3908.independent-batch-local-capture.v1",terminal:terminal?{...terminal}:null,complete_events:records.map(r=>{const out={...r};delete out.original_capture_error;return out;}),complete_string_vault:vault.map(v=>({...v})),complete_secondary_errors:secondary.map((r,i)=>({index:i,stage:r.stage,description:r.description})),original_fallback_ordinals:[...fallback.keys()],complete_Root_intrinsic_stack_reads:rootAccessorReads.map(copy),original_Root_accessor_throw_ordinals:[...rootAccessorThrows.keys()],original_throw_present:hasThrow,original_return_present:hasReturn,remote_persistence_performed:false,memory_model:"one append-only event per observation; exact large strings stored once per distinct value; no cumulative state-history snapshots"});}
function unpackRecord(index){
 need(Number.isSafeInteger(index)&&index>=0&&index<records.length,"captured event index");const row=records[index];if(row.capture_failed)return fallback.get(index);
 const p=row.complete_value;let root=C.unpack(p.complete_value);
 function locate(path){let v=root;for(const k of path){need(v&&typeof v==="object"&&Object.hasOwn(v,k),"captured reference path");v=v[k];}return v;}
 function assign(path,value){if(path.length===0){root=value;return;}const p=locate(path.slice(0,-1)),k=path[path.length-1];need(Object.hasOwn(p,k),"captured placeholder");p[k]=value;}
 for(const r of p.complete_string_references){const s=vault[r.vault_index];need(s&&U.identity(s.complete_text).bytes===s.identity.bytes&&U.identity(s.complete_text).sha256===s.identity.sha256,"entire original string vault");assign(r.path,s.complete_text);}
 for(const r of p.complete_numeric_bit_paths){const a=new Uint8Array(8);for(let i=0;i<8;i++)a[i]=parseInt(r.binary64_bits.slice(i*2,i*2+2),16);assign(r.path,new DataView(a.buffer).getFloat64(0,false));}
 for(const r of p.complete_reference_paths)assign(r.path,locate(r.target));return root;
}
return Object.freeze({record,required,compactState,tool,run,snapshot,unpackRecord,originalValue:index=>({present:fallback.has(index),value:fallback.get(index)}),originalThrown:()=>({present:hasThrow,value:originalThrow}),originalReturned:()=>({present:hasReturn,value:originalReturn}),rootIntrinsicAccessorReadOriginal:index=>({record:rootAccessorReads[index]??null,original_throw_present:rootAccessorThrows.has(index),original_thrown_value:rootAccessorThrows.get(index)}),captureErrorOriginal:index=>({present:records[index]?.capture_failed===true,value:records[index]?.original_capture_error}),secondaryError});
}
