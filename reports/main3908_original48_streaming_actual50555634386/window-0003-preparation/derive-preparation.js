function deriveFixed1071Window3Preparation(before,U){
"use strict";
const parent={blob_sha:"16285805b237316344b150e9743155fded410316",bytes:6521,sha256:"b6e29a7797dec859d402f72bb633e175e69f1cfefc6836a735693d68a61d482f"};
const id=U.identity(before);if(id.bytes!==parent.bytes||id.sha256!==parent.sha256)throw Error("whole original W2 preparation source");
let after=before;const groups=[],edits=[];
function edit(old,next,count){
 const locations=[];let at=0;while((at=after.indexOf(old,at))>=0){locations.push(at);at+=old.length;}
 if(locations.length!==count)throw Error("exact source edit count "+old);
 groups.push({before:old,after:next,count});
 for(const position of locations.slice().reverse()){
  const input=U.identity(after);
  after=after.slice(0,position)+next+after.slice(position+old.length);
  edits.push({at:position,before:old,after:next,input,output:U.identity(after)});
 }
}
edit("whose last part belongs to window3","whose last part belongs to a later window",1);
edit("Window2","Window3",1);
edit("window2","window3",7);
edit("hostInput.window_input.window===2","hostInput.window_input.window===3",1);
edit("result.complete_result.window===2","result.complete_result.window===3",1);
edit("plan.complete_windows[2]","plan.complete_windows[3]",1);
edit("collection.complete_windows[2]","collection.complete_windows[3]",1);
edit("Math.max(...f.complete_parts.map(p=>p.window))===2","Math.max(...f.complete_parts.map(p=>p.window))===3",1);
edit("Math.max(...f.complete_parts.map(p=>p.window))>2","Math.max(...f.complete_parts.map(p=>p.window))>3",1);
edit("f.complete_parts.filter(p=>p.window<2)","f.complete_parts.filter(p=>p.window<3)",1);
let inverse=after;
for(const e of edits.slice().reverse()){
 if(JSON.stringify(U.identity(inverse))!==JSON.stringify(e.output)||inverse.slice(e.at,e.at+e.after.length)!==e.after)throw Error("whole coordinate inverse entry");
 inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);
 if(JSON.stringify(U.identity(inverse))!==JSON.stringify(e.input))throw Error("whole coordinate inverse exit");
}
if(inverse!==before||after.includes("window2")||after.includes("Window2"))throw Error("entire W2 source inverse and W3 naming");
const factory=new Function(after+";return prepareFixed1071Window3Pending;")();
if(typeof factory!=="function")throw Error("parse exact preparation factory");
return{schema:"heptatorch.fixed1071.window3-preparation-source-derivation.v1",status:"PASS_SOURCE_ONLY_NO_ACTUAL_EXECUTION",complete_parent:parent,complete_before:before,complete_after:after,complete_edit_groups:groups,complete_coordinate_edits:edits,complete_inverse_equal:true,complete_after_identity:U.identity(after),production_host_sources_changed:0,factory_constructed_not_invoked:true,actual_START_created:false,original_payload_decoded:false};
}
