function deriveFixed1071Window4Preparation(before,U){
"use strict";
const parent={blob_sha:"e7039f6b91101a981d9f29c52925326779ac06fb",bytes:6528,sha256:"a22e8ce1cd1f75a26e02e639c84fc09ed214fed1237172c431075322e78e41d2"};
const id=U.identity(before);if(id.bytes!==parent.bytes||id.sha256!==parent.sha256)throw Error("whole original W3 preparation source");
let after=before;const groups=[],edits=[];
function edit(old,next,count){
 const locations=[];let at=0;while((at=after.indexOf(old,at))>=0){locations.push(at);at+=old.length;}
 if(locations.length!==count)throw Error("exact source edit count "+old);
 groups.push({before:old,after:next,count});
 for(const position of locations.slice().reverse()){
  const input=U.identity(after);after=after.slice(0,position)+next+after.slice(position+old.length);
  edits.push({at:position,before:old,after:next,input,output:U.identity(after)});
 }
}
edit("Window3","Window4",1);
edit("window3","window4",7);
edit("hostInput.window_input.window===3","hostInput.window_input.window===4",1);
edit("result.complete_result.window===3","result.complete_result.window===4",1);
edit("plan.complete_windows[3]","plan.complete_windows[4]",1);
edit("collection.complete_windows[3]","collection.complete_windows[4]",1);
edit("Math.max(...f.complete_parts.map(p=>p.window))===3","Math.max(...f.complete_parts.map(p=>p.window))===4",1);
edit("Math.max(...f.complete_parts.map(p=>p.window))>3","Math.max(...f.complete_parts.map(p=>p.window))>4",1);
edit("f.complete_parts.filter(p=>p.window<3)","f.complete_parts.filter(p=>p.window<4)",1);
edit("ACTUAL_WINDOW2_HOLD","ACTUAL_WINDOW4_HOLD",1);
let inverse=after;
for(const e of edits.slice().reverse()){
 if(JSON.stringify(U.identity(inverse))!==JSON.stringify(e.output)||inverse.slice(e.at,e.at+e.after.length)!==e.after)throw Error("whole coordinate inverse entry");
 inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);
 if(JSON.stringify(U.identity(inverse))!==JSON.stringify(e.input))throw Error("whole coordinate inverse exit");
}
if(inverse!==before||after.includes("window3")||after.includes("Window3")||after.includes("ACTUAL_WINDOW2_HOLD"))throw Error("entire W3 source inverse and W4 naming");
const factory=new Function(after+";return prepareFixed1071Window4Pending;")();
if(typeof factory!=="function")throw Error("parse exact preparation factory");
return{schema:"heptatorch.fixed1071.window4-preparation-source-derivation.v1",status:"PASS_SOURCE_ONLY_NO_ACTUAL_EXECUTION",complete_parent:parent,complete_before:before,complete_after:after,complete_edit_groups:groups,complete_coordinate_edits:edits,complete_inverse_equal:true,complete_after_identity:U.identity(after),production_host_sources_changed:0,factory_constructed_not_invoked:true,actual_START_created:false,original_payload_decoded:false,metadata_label_correction:"The retained W3 parent used ACTUAL_WINDOW2_HOLD in its wrapper status; this one literal becomes ACTUAL_WINDOW4_HOLD. No actual executor or qualification predicate changes."};
}