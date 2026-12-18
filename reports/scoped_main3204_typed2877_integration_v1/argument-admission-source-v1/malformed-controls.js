function runArgumentMalformedControls(definitions,oldDefinitions,engine,baseline,identity) {
 const need=(ok,why)=>{if(!ok)throw Error("argument malformed controls: "+why);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),fromhex=t=>Uint8Array.from(t.match(/../g)||[],x=>parseInt(x,16)),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const VM=eval("("+engine+")"),newVM=VM(definitions,["command_argument","ranknmmad3128_input","ranknmmad3128_geometry","ranknmmad3128_basic","ranknmmad3128_leaf","ranknmmad3128_plain","ranknmmad3128_binding"]),oldVM=VM(oldDefinitions,["command_argument"]),base=fromhex(baseline.complete_committed_state_hex);
 need(eq(identity(base),baseline.complete_committed_state),"whole original baseline state");
 const get=(b,o)=>{need(o>=0&&o+8<=b.length,"full word");let v=0n;for(let i=7;i>=0;i--)v=(v<<8n)|BigInt(b[o+i]);return v;};
 const put=(b,o,v)=>{need(o>=0&&o+8<=b.length,"full word");let n=BigInt(v);for(let i=0;i<8;i++){b[o+i]=Number(n&255n);n>>=8n;}need(n===0n,"exact u64 value");};
 const node=BigInt(baseline.node),handle=BigInt(baseline.handle),dp=newVM.run("dptr",[base,node]),pa=Number(newVM.run("object_address",[base,dp]));
 need(eq(identity(base),baseline.complete_committed_state),"pointer resolution is read-only");
 const fields=[
  ["existing-error1",0,1n],["existing-error7",0,7n],["existing-error9",0,9n],
  ["unsupported-descriptor-field24",pa+24,1n],["requires-grad-out-of-domain",pa+32,2n],["unexpected-history-kind",pa+40,60011n],
  ["wrong-self-node",pa+64,node+1n],["nonzero-scratch",pa+400,1n],["wrong-incarnation",pa+320,0n],
  ["stale-storage-generation",pa+216,get(base,pa+216)+(1n<<32n)],["stale-version-generation",pa+224,get(base,pa+224)+(1n<<32n)],
  ["misaligned-byte-offset",pa+232,1n],["dead-descriptor",pa+304,0n],["wrong-public-token",pa+192,handle+(1n<<32n)],
  ["lost-public-permission",pa+200,0n],["wrong-numel",pa+8,get(base,pa+8)+1n],["stale-geometry-hold",pa+104,get(base,pa+104)+(1n<<32n)],
  ["inconsistent-bound-gradient",pa+384,node],["inconsistent-gradient-uid",pa+392,1n]
 ];
 const controls=[{name:"zero-handle",handle:0n},{name:"stale-public-generation",handle:handle+(1n<<32n)},...fields.map(([name,offset,value])=>({name,offset,value,handle}))];
 function delta(a,b){need(a.length===b.length,"complete equal extent");const rows=[];let at=-1;for(let i=0;i<=a.length;i++){const change=i<a.length&&a[i]!==b[i];if(change&&at<0)at=i;if(!change&&at>=0){rows.push({offset:at,before_hex:hex(a.slice(at,i)),after_hex:hex(b.slice(at,i))});at=-1;}}const rebuilt=Uint8Array.from(a);for(const r of rows){const p=fromhex(r.after_hex);need(hex(rebuilt.slice(r.offset,r.offset+p.length))===r.before_hex,"all original delta bytes");rebuilt.set(p,r.offset);}need(rebuilt.every((v,i)=>v===b[i]),"whole exact reconstruction");return{base:identity(a),result:identity(b),full_bytes_compared:a.length,complete_byte_differences:rows};}
 const results=[];
 for(const c of controls) {
  const state=Uint8Array.from(base);if(c.offset!==undefined)put(state,c.offset,c.value);
  const before=identity(state),oldState=Uint8Array.from(state),newState=Uint8Array.from(state);
  let oldValue,oldException=null,newValue,newException=null;
  try{oldValue=oldVM.run("command_argument",[oldState,32n,1n,c.handle],100000000);}catch(e){oldException=String(e);}
  try{newValue=newVM.run("command_argument",[newState,32n,1n,c.handle],100000000);}catch(e){newException=String(e);}
  const same=oldException===newException&&oldValue===newValue&&oldState.every((v,i)=>v===newState[i]);
  results.push({name:c.name,handle:String(c.handle),input_mutation:c.offset===undefined?null:{offset:c.offset,old_word:String(get(base,c.offset)),new_word:String(c.value)},complete_input_delta:delta(base,state),before,old:{value:oldValue===undefined?null:String(oldValue),exception:oldException,error:String(get(oldState,0)),whole_state_delta:delta(state,oldState)},current:{value:newValue===undefined?null:String(newValue),exception:newException,error:String(get(newState,0)),whole_state_delta:delta(state,newState)},whole_old_current_equal:same,not_admitted:newValue===0n&&newException===null});
 }
 return{schema:"heptatorch.scoped-main3204-typed2877.argument-invalid-controls.v1",status:results.every(x=>x.whole_old_current_equal&&x.not_admitted)?"PASS_COMPLETE_FINITE_OLD_CURRENT_EQUAL_REFUSALS_SOURCE_ONLY":"OBSERVED_DIFFERENCES_REQUIRE_REVIEW",baseline:baseline.complete_committed_state,baseline_recipe:baseline.recipe,baseline_node:baseline.node,baseline_handle:baseline.handle,controls:results,coverage:{blocks:[...newVM.coverage.blocks].sort(),edges:[...newVM.coverage.edges].sort(),calls:[...newVM.coverage.calls].sort()},source_model:true,native_executed:false};
}