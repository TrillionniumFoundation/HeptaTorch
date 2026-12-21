async function reviewTensor188CaptureV2RootFindings(E){
"use strict";
const {U,T,Git,J,C,beforeSource,afterSource}=E,checks=[],models=[],failures=[];
const need=(v,m)=>{if(!v)throw Error("NON_NATIVE capture Root delta: "+m);checks.push(m);};
const raw=v=>JSON.stringify(v).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";
const id=s=>({blob_sha:Git.gitBlob(T.encode(s)),...U.identity(s)});
function describe(e){return{type:e===null?"null":typeof e,name:e?.name??null,message:e?.message??null,complete_stack:e?.stack??null};}
function graph(source){return new Function(source+";return createTensor188BoundedCaptureV2;")()(U,T,Git,J,C);}
async function arrayTrial(source){
 const g=graph(source),array=[11,22];Object.defineProperty(array,"0",{value:11,enumerable:false,writable:false,configurable:false});
 const p=g.capture({array,alias:array},"NON_NATIVE:Root-dense-descriptors");let returned=false,value,error;
 try{value=await g.restore(p,async q=>g.localRead(q));returned=true;}catch(e){error=describe(e);}
 return{returned,value,error,original:array};
}
const oldArray=await arrayTrial(beforeSource);need(!oldArray.returned&&oldArray.error.message.includes("dense original array"),"old complete SOURCE reproduces dense-array restoration refusal");failures.push({label:"old-dense-array-false-refusal",complete_error:oldArray.error});
const newArray=await arrayTrial(afterSource);need(newArray.returned,"new restoration accepts captured dense array");const a=newArray.value.value.array;
need(a===newArray.value.value.alias&&Object.getOwnPropertyNames(a).join(",")==="0,1,length"&&a.length===2&&a[0]===11&&a[1]===22,"full dense values, alias and own-name order restored");
const d=Object.getOwnPropertyDescriptor(a,"0");need(d.enumerable===false&&d.writable===false&&d.configurable===false,"all original non-enumerable element descriptor bits retained");
models.push({label:"dense-non-enumerable-array",old_returned:false,new_returned:true,complete_original_descriptor:Object.getOwnPropertyDescriptor(newArray.original,"0"),complete_restored_descriptor:d});
async function cacheTrial(source,kind){
 const g=graph(source),packet=g.capture({a:1,b:"source"},"NON_NATIVE:Root-cache-"+kind),map=new Map(g.closure(packet).map(r=>[r.pin.blob_sha,r.raw])),root=J(packet.raw).value;
 const section=root.complete_local_object_closure,table=J(map.get(section.root.blob_sha)).value;
 need(section.depth===0&&table.rows.length>0,"small model uses actual complete declared closure page");
 const chosen=table.rows[0],original={...chosen.pin};
 if(kind==="length")chosen.pin.bytes++;
 else if(kind==="digest")chosen.pin.sha256=(chosen.pin.sha256[0]==="0"?"1":"0")+chosen.pin.sha256.slice(1);
 else if(kind==="object-bound")chosen.pin.bytes=675001;
 else throw Error("explicit model kind");
 const tableRaw=raw(table),tablePin=id(tableRaw);map.set(tablePin.blob_sha,tableRaw);root.complete_local_object_closure.root=tablePin;
 const rootRaw=raw(root),rootPin=id(rootRaw);map.set(rootPin.blob_sha,rootRaw);
 let returned=false,value,error;try{value=await g.restore({...packet,raw:rootRaw,pin:rootPin},async q=>{if(!map.has(q.blob_sha))throw Error("model unknown object");return map.get(q.blob_sha);});returned=true;}catch(e){error=describe(e);}
 return{returned,value,error,original,changed:chosen.pin};
}
for(const kind of ["length","digest","object-bound"]){
 const old=await cacheTrial(beforeSource,kind);need(old.returned,"old cache SOURCE reproduces inconsistent cached pin acceptance "+kind);
 const next=await cacheTrial(afterSource,kind);need(!next.returned&&next.error.message.includes(kind==="object-bound"?"cached graph objects fit675000":"complete exact cached graph pin"),"new complete cached pin rejected "+kind);
 failures.push({label:"new-cache-rejection-"+kind,complete_error:next.error});
 models.push({label:"cached-pin-"+kind,old_returned:true,new_returned:false,complete_original_pin:old.original,complete_changed_pin:old.changed,error:{name:next.error.name,message:next.error.message}});
}
return{schema:"heptatorch.tensor188.capture-v2.Root-findings.non-native.v1",status:"PASS_TWO_SOURCE_REPAIRS_WITH_OLD_REPRODUCERS",models:models.length,checks:checks.length,complete_models:models,complete_checks:checks,complete_engine_failures:failures,actual_Git_or_members_or_payload_or_refs:0,old_failed_scope_restarted:false};
}
