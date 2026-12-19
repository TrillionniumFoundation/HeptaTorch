function deriveMain3777MatrixCold(shared,gate,U){
 const need=(x,m)=>{if(!x)throw Error(m);},outputs={},edits=[];
 for(const i of [0,1,2]){
   let raw=shared.cold_bindings[i].raw;const old=raw;
   const from='GATE = "tools/current_runtime/main3777_streamed_linker_native_v1"',to='GATE = "'+gate.namespace+'"';
   need(raw.split(from).length===2,"one complete native namespace");raw=raw.replace(from,to);
   const point='    G.need(original["status"] == "PASS_EXACT_MAIN3777_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"';
   need(raw.split(point).length===2,"one actual cold report");
   const extra='    G.need(value["application_execution_enabled"] is True\n           and type(value["required_runtime_identity"]) is dict\n           and original["native"] == value["required_runtime_identity"],\n           "exact current3777 runtime accepted by the complete independent prior gate evidence")\n';
   const at=raw.indexOf(point);raw=raw.replace(point,extra+point);
   need(raw.replace(extra,"").replace(to,from)===old,"whole two source inverses");
   outputs[i]=raw;edits.push({profile:i,original:U.identity(old),current:U.identity(raw),edits:[{before:from,after:to,at:old.indexOf(from)},{before:point,after:extra+point,at}],whole_inverse:true});
 }
 return {outputs,edits,gate_namespace:gate.namespace,required_current_runtime_identity:null};
}