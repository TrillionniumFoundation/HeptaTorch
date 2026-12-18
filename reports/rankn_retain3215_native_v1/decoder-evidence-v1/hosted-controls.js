function createRetainedDecoderRefusalControls(api,identity){
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);},copy=v=>JSON.parse(JSON.stringify(v));
function units(){
 const passed=[],refused=[],good=(name,fn)=>{fn();passed.push({name,passed:true});},bad=(name,fn)=>{try{fn();}catch(e){refused.push({name,rejected:true,error:String(e)});return;}throw Error("unit accepted: "+name);};
 const base=new Uint8Array([1,2,3,4]),baseId=api.bytesId(base);
 function row(target,diffs){const id=api.bytesId(target);return {key:id.sha256,value:{identity:id,roles:["decoder-only independent synthetic control"],complete_delta_from_initial:{base:baseId,result:id,result_length:target.length,full_bytes_compared:target.length,base_normalization:"truncate or extend with zero bytes to result_length before applying every recorded difference",truncated_base_tail_hex:[...base.subarray(Math.min(base.length,target.length))].map(x=>x.toString(16).padStart(2,"0")).join(""),complete_byte_differences:diffs}}};}
 const target=new Uint8Array([1,9,3,4,0,8]),x=row(target,[{offset:1,before_hex:"02",after_hex:"09"},{offset:5,before_hex:"00",after_hex:"08"}]),short=new Uint8Array([1,7,3]),s=row(short,[{offset:1,before_hex:"02",after_hex:"07"}]);
 good("complete extension",()=>need(api.equalBytes(api.decodeRow(base,baseId,x.key,x.value).bytes,target),"extension"));
 good("complete truncation",()=>need(api.equalBytes(api.decodeRow(base,baseId,s.key,s.value).bytes,short),"truncation"));
 good("exact maximum u64",()=>need(api.uint("18446744073709551615","maximum")===(1n<<64n)-1n,"maximum"));
 for(const [name,value]of [["odd hex","0"],["uppercase hex","aA"],["space hex","00 "]])bad(name,()=>api.hex(value,name));
 for(const [name,value]of [["leading zero","01"],["negative u64","-1"],["numeric u64",3],["overflow u64","18446744073709551616"]])bad(name,()=>api.uint(value,name));
 for(const [name,value]of [["duplicate key",'{"x":1,"x":2}'],["escaped duplicate",'{"x":1,"\\u0078":2}'],["trailing JSON",'{}{}'],["nonfinite JSON",'{"x":NaN}'],["overflow float",'{"x":1e999}'],["unpaired surrogate",'{"x":"\\ud800"}']])bad(name,()=>api.strictJSON(value));
 const mutate=(name,fn,original=x)=>{const r=copy(original);fn(r.value.complete_delta_from_initial,r.value);bad(name,()=>api.decodeRow(base,baseId,r.key,r.value));};
 mutate("wrong initial base",d=>d.base.sha256="0".repeat(64));
 mutate("wrong before",d=>d.complete_byte_differences[0].before_hex="03");
 mutate("overlap",d=>d.complete_byte_differences.splice(1,0,copy(d.complete_byte_differences[0])));
 mutate("reverse order",d=>d.complete_byte_differences.reverse());
 mutate("outside bounds",d=>d.complete_byte_differences[1].offset=6);
 mutate("unequal spans",d=>d.complete_byte_differences[0].after_hex="0909");
 mutate("wrong removed tail",d=>d.truncated_base_tail_hex="",s);
 mutate("incomplete compared count",d=>d.full_bytes_compared=5);
 mutate("changed normalization",d=>d.base_normalization="previous state");
 mutate("wrong resulting byte",d=>d.complete_byte_differences[0].after_hex="0a");
 mutate("boolean offset",d=>d.complete_byte_differences[0].offset=true);
 return {schema:"heptatorch.native-retain3215.hosted-decoder-unit-controls.v1",positives:passed,refusals:refused,original_Python_executed:false,physical_filesystem_controls_executed:false};
}
const names=["unreferenced state","internal reply as public rejection","rebound payload length","growth capacity"];
function deep(raw,sourceProfile,name){
 need(names.includes(name),"known independent whole-source refusal");
 const report=api.strictJSON(raw),profile=copy(sourceProfile);let expectedGate;
 if(name==="unreferenced state"){
  const initial=api.hex(report.complete_original_initial_state_hex,"initial"),changed=initial.slice();changed[changed.length-1]^=1;const id=api.bytesId(changed);
  need(!Object.prototype.hasOwnProperty.call(report.complete_states,id.sha256),"fresh unused control state");
  report.complete_states[id.sha256]={identity:id,roles:["deliberately unreferenced negative control"],complete_delta_from_initial:{base:report.original_initial,result:id,result_length:changed.length,full_bytes_compared:changed.length,base_normalization:"truncate or extend with zero bytes to result_length before applying every recorded difference",truncated_base_tail_hex:"",complete_byte_differences:[]}};
  profile.states++;expectedGate="complete reconstruction";
 }else if(name==="internal reply as public rejection"){
  const i=report.public_source_histories.findIndex(h=>h.status!=="0");need(i>=0,"actual rejection present");const h=report.public_source_histories[i],a=h.attempts[h.attempts.length-1];h.response=a.entry_response;h.response_hex=a.entry_response_hex;report.complete_native_replay_frames[i].expected_response_hex=a.entry_response_hex;expectedGate="separate outer32-byte rejection";
 }else if(name==="rebound payload length"){
  const i=report.public_source_histories.findIndex(h=>h.status==="0"&&h.response.bytes>64);need(i>=0,"actual variable payload present");const h=report.public_source_histories[i],a=h.attempts[h.attempts.length-1],b=api.hex(a.entry_response_hex,"complete response");b[56]^=1;const text=[...b].map(x=>x.toString(16).padStart(2,"0")).join(""),id=api.bytesId(b);a.entry_response_hex=text;a.entry_response=id;h.response_hex=text;h.response=id;report.complete_native_replay_frames[i].expected_response_hex=text;const j=report.public_source_histories.slice(0,i).reduce((s,x)=>s+x.attempts.length,0)+h.attempts.length-1;report.complete_original_entry_attempts[j].complete_entry_response_hex=text;report.complete_original_entry_attempts[j].complete_entry_response=id;expectedGate="entire variable payload consumed";
 }else{
  const h=report.public_source_histories.find(h=>h.attempts.length>1);need(h,"actual growth present");h.attempts[1].pool=h.attempts[0].pool;expectedGate="full capacity sequence";
 }
 const text=JSON.stringify(report)+"\n",id=identity(text);profile.bytes=id.bytes;profile.sha256=id.sha256;
 let rejection=null;try{api.audit(text,profile);}catch(e){rejection=String(e);}
 need(rejection&&rejection.includes(expectedGate),"exact deep refusal gate: "+name+" / "+rejection);
 return {schema:"heptatorch.native-retain3215.complete-hosted-decoder-refusal.v1",name,original_input:{bytes:sourceProfile.bytes,sha256:sourceProfile.sha256},complete_counterexample_identity:id,complete_counterexample_text:text,control_profile:profile,expected_gate:expectedGate,observed_rejection:rejection,complete_original_historical_case_profile_unchanged:true,all_complete_control_input_bytes_constructed:true,original_Python_executed:false,native_executed:false};
}
return {units,deep,names};
}