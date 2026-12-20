function replayFixed1071RecordedSourceEdits(record,U) {
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 if(!same(U.identity(record.complete_before),{bytes:record.complete_parent.bytes,sha256:record.complete_parent.sha256}))throw Error("complete immutable parent identity");
 let value=record.complete_before;
 for(const e of record.complete_coordinate_edits){
  if(!same(U.identity(value),e.input)||value.slice(e.at,e.at+e.before.length)!==e.before)throw Error("whole forward entry");
  value=value.slice(0,e.at)+e.after+value.slice(e.at+e.before.length);
  if(!same(U.identity(value),e.output))throw Error("whole forward exit");
 }
 if(value!==record.complete_after||!same(U.identity(value),record.complete_after_identity))throw Error("complete after source");
 for(const e of record.complete_coordinate_edits.slice().reverse()){
  if(!same(U.identity(value),e.output)||value.slice(e.at,e.at+e.after.length)!==e.after)throw Error("whole reverse entry");
  value=value.slice(0,e.at)+e.before+value.slice(e.at+e.after.length);
  if(!same(U.identity(value),e.input))throw Error("whole reverse exit");
 }
 if(value!==record.complete_before||record.complete_inverse_equal!==true||record.production_host_sources_changed!==0)throw Error("complete immutable parent and no production change");
 return {status:"PASS_COMPLETE_FORWARD_AND_REVERSE_SOURCE_ONLY",edits:record.complete_coordinate_edits.length,before:U.identity(value),after:record.complete_after_identity,actual_execution:false};
}