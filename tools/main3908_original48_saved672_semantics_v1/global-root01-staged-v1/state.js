function createMain3908GlobalRecoveryState(U,P,UTF8,git){
"use strict";
const PART=675000,MAX=16777216,MAX_FIELDS=48;
function need(v,m){if(!v)throw Error("global recovery state: "+m);}
const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
function pin(raw){return{blob_sha:git(raw),...U.identity(raw)};}
function text(value){return JSON.stringify(value).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));}
function stringify(value,rootParent,rootKey){
 const active=new Set();
 function walk(v,parent,key,depth){
  need(depth<=512,"original512 structural depth");
  if(v===null)return"null";
  if(typeof v==="boolean"||typeof v==="string")return text(v);
  if(typeof v==="number"){
   need(Number.isFinite(v),"finite JS number or original exact lexical marker");
   const type=P.typeOf(v,parent,key);
   if(Object.is(v,-0))return type==="float"?"-0.0":"-0";
   const raw=JSON.stringify(v);return type==="float"&&Number.isInteger(v)&&!/[.eE]/.test(raw)?raw+".0":raw;
  }
  need(v&&typeof v==="object"&&!(v instanceof Uint8Array),"only portable original typed JSON; no binary, function, undefined or hidden closure");
  if(Object.keys(v).length===1&&typeof v.exact_integer==="string"){need(/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer),"unsafe original integer token");return v.exact_integer;}
  if(Object.keys(v).length===1&&typeof v.exact_number==="string"){need(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/.test(v.exact_number),"original exact decimal token");return v.exact_number;}
  need(!active.has(v),"no cyclic state");active.add(v);
  const keys=Array.isArray(v)?Array.from({length:v.length},(_,i)=>String(i)):Object.keys(v).sort();
  for(const k of keys){const d=Object.getOwnPropertyDescriptor(v,k);need(d&&Object.hasOwn(d,"value"),"own data descriptor; no state getters or sparse arrays");}
  const out=Array.isArray(v)?"["+keys.map(k=>walk(v[k],v,k,depth+1)).join(",")+"]":"{"+keys.map(k=>text(k)+":"+walk(v[k],v,k,depth+1)).join(",")+"}";
  active.delete(v);return out;
 }
 return walk(value,rootParent===undefined?null:rootParent,rootKey===undefined?null:rootKey,0)+"\n";
}
function exact(raw,want,label){need(typeof raw==="string"&&same(U.identity(raw),want)&&git(raw)===want.blob_sha,"entire immutable "+label);return raw;}
function fields(S){
 need(S&&typeof S==="object"&&!Array.isArray(S),"complete state object");
 const names=Object.keys(S).sort();need(names.length>0&&names.length<=MAX_FIELDS,"bounded complete state fields");
 const out=[];let bytes=0;
 for(const name of names){need(/^[A-Za-z][A-Za-z0-9_]{0,79}$/.test(name),"fixed state field name");const d=Object.getOwnPropertyDescriptor(S,name);need(d&&Object.hasOwn(d,"value"),"own complete state field descriptor");const raw=stringify(d.value,S,name),p=pin(raw);bytes+=p.bytes;need(bytes<=MAX,"unchanged16MiB complete portable-state ceiling");out.push({name,raw,pin:p});}
 const complete=pin(stringify(S));need(complete.bytes<=MAX,"complete state including field names within16MiB");return{rows:out,bytes,complete};
}
async function save(S,meta,io,prior=null){
 need(io&&typeof io.publish==="function","whole readback publication interface");
 const f=fields(S),old=new Map();
 if(prior){need(prior.schema==="heptatorch.main3908.global1071.segment-state-storage.v1","complete verified prior storage");for(const row of prior.complete_fields)for(const part of row.complete_parts)old.set(part.pin.blob_sha,part.pin);}
 const rows=[];
 for(const field of f.rows){
  const parts=[];
  for(let start=0,index=0;start<field.raw.length;start+=PART,index++){
   const raw=field.raw.slice(start,start+PART),p=pin(raw);need(p.bytes===raw.length&&p.bytes<=PART,"ASCII canonical bounded storage part");
   const priorPin=old.get(p.blob_sha);let saved;
   if(priorPin){need(same(priorPin,p)&&priorPin.complete_remote_readback_verified===true,"borrow only whole-readback prior state part");saved=priorPin;}
   else{saved=await io.publish("state-"+meta.stage_index+"/"+field.name+"/"+index,raw,p);need(saved&&same(saved,p)&&saved.blob_sha===p.blob_sha&&saved.complete_remote_readback_verified===true,"whole state part saved before next part");}
   parts.push({index,start,end_exclusive:start+raw.length,pin:saved,borrowed_previous_state_part:!!priorPin});
  }
  rows.push({name:field.name,complete_identity:field.pin,complete_parts:parts});
 }
 const manifest={schema:"heptatorch.main3908.global1071.segment-state-storage.v1",complete_meta:meta,complete_fields:rows,complete_state_identity:f.complete,complete_field_bytes:f.bytes,part_bytes_max:PART,complete_state_bytes_max:MAX,original_numeric_token_classes_preserved:true,binary_originals_in_state:false,global_qualification:"HOLD"};
 const raw=stringify(manifest),expected=pin(raw);need(expected.bytes<=1048576,"bounded complete state index");const saved=await io.publish("state-index-"+meta.stage_index,raw,expected);
 need(saved&&same(saved,expected)&&saved.blob_sha===expected.blob_sha&&saved.complete_remote_readback_verified===true,"whole state index publication");
 return{manifest,complete_storage_pin:saved};
}
async function restore(storagePin,io,expectedMeta){
 const raw=exact(await io.read(storagePin,"recovery-state-index"),storagePin,"state index"),m=P.parse(raw,"complete saved continuation state index").value;
 need(m.schema==="heptatorch.main3908.global1071.segment-state-storage.v1"&&m.part_bytes_max===PART&&m.complete_state_bytes_max===MAX&&m.original_numeric_token_classes_preserved===true&&m.binary_originals_in_state===false&&m.global_qualification==="HOLD","fixed portable state policy");
 need(P.valueEqual(m.complete_meta,expectedMeta),"entire previous stage/source/START/input binding");
 need(Array.isArray(m.complete_fields)&&m.complete_fields.length>0&&m.complete_fields.length<=MAX_FIELDS,"whole state field roster");
 const rawFields=[];let size=0,last="";
 for(const row of m.complete_fields){
  need(typeof row.name==="string"&&/^[A-Za-z][A-Za-z0-9_]{0,79}$/.test(row.name)&&row.name>last,"all state slots in fixed unique order");last=row.name;
  need(Array.isArray(row.complete_parts)&&row.complete_parts.length>0,"every full state field has storage");
  let field="",start=0;
  for(let i=0;i<row.complete_parts.length;i++){const part=row.complete_parts[i];need(part.index===i&&part.start===start&&part.end_exclusive>start&&part.end_exclusive-start<=PART&&part.pin.complete_remote_readback_verified===true,"contiguous complete state pieces");
   const block=exact(await io.read(part.pin,"recovery-state/"+row.name+"/"+i),part.pin,"state part");need(block.length===part.end_exclusive-start&&U.identity(block).bytes===block.length,"exact ASCII piece boundaries");field+=block;start=part.end_exclusive;}
  exact(field,row.complete_identity,"whole typed state field");size+=row.complete_identity.bytes;need(size<=MAX,"bounded full state restoration");
  const box=P.parse('{"value":'+field+'}',"saved typed state/"+row.name).value;need(stringify(box.value,box,"value")===field,"all original float/int/signed-zero/unsafe tokens retained");rawFields.push(text(row.name)+":"+field.slice(0,-1));
 }
 need(size===m.complete_field_bytes,"whole state extent");const complete="{"+rawFields.join(",")+"}\n";need(U.identity(complete).bytes<=MAX,"complete restored state including field names within16MiB");exact(complete,m.complete_state_identity,"whole state object");const S=P.parse(complete,"entire saved state with top-level numeric token classes").value;need(stringify(S)===complete,"complete state canonical token-class roundtrip");
 return{state:S,manifest:m,complete_storage_pin:storagePin};
}
return Object.freeze({stringify,pin,exact,fields,save,restore,part_bytes:PART,maximum_state_bytes:MAX});
}