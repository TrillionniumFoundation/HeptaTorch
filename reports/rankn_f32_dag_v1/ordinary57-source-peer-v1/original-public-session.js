function hosted_source_session(definitions, engineCode, initialState, identity, tracked=[]) {
 const need=(ok,why)=>{if(!ok)throw Error("whole-source session: "+why);};
 const vm=eval("("+engineCode+")")(definitions,tracked),U=(1n<<64n)-1n;
 let state=Uint8Array.from(initialState),lastTrial=null;const history=[];
 const put=(bytes,offset,value)=>{let n=BigInt(value)&U;need(Number.isSafeInteger(offset)&&offset>=0&&offset+8<=bytes.length,"write word extent");for(let j=0;j<8;j++){bytes[offset+j]=Number(n&255n);n>>=8n;}};
 const get=(bytes,offset)=>{need(Number.isSafeInteger(offset)&&offset>=0&&offset+8<=bytes.length,"read word extent");let n=0n;for(let j=7;j>=0;j--)n=(n<<8n)|BigInt(bytes[offset+j]);return n;};
 const hex=bytes=>Array.from(bytes,n=>n.toString(16).padStart(2,"0")).join("");
 function packet(records,payload=new Uint8Array(0)) {
   need(records.length>0&&records.every(r=>r.length===8),"complete request records");
   const bytes=new Uint8Array(32+64*records.length+payload.length);
   [3688527548797375560n,BigInt(records.length),BigInt(bytes.length),0n,...records.flat().map(BigInt)].forEach((v,i)=>put(bytes,i*8,v));
   bytes.set(payload,32+64*records.length);return bytes;
 }
 function batch(records,payload,label,expected=0){
   const request=packet(records,payload),before=identity(state),attempts=[];
   need(vm.run("frame_valid",[request])===0n,"original complete request envelope");
   need(vm.run("state_header",[state])===0n,"original committed state admission");
   need(JSON.stringify(identity(state))===JSON.stringify(before),"valid original header admits without state changes");
   let slots=vm.run("so_rget",[state,16n]),pool=vm.run("so_rget",[state,24n]);
   for(let ordinal=0;ordinal<8;ordinal++){
     const trial=new Uint8Array(Number(139264n+vm.run("so_state_size",[slots,pool])));
     need(vm.run("clone_state",[state,trial,slots,pool])===0n,"whole original committed clone/migrate");
     const cloned=identity(trial),output=new Uint8Array(1<<20);
     vm.run("native_targeted_grad_error_clear_reply",[output]);
     lastTrial=trial;
     const extent=vm.run("entry",[request,output,trial,new Uint8Array(5056)],1000000000),entryInstructions=vm.steps;
     need(extent>=32n&&extent<=BigInt(output.length),"entire entry reply bounds");
     const status=get(output,24),inner=output.slice(0,Number(extent));
     const hintSlots=get(trial,48),hintPool=get(trial,56);
     const semantic=vm.run("native_targeted_grad_commit_error",[request,output,extent]);
     need(semantic===0n,"population excludes original special semantic-error commit");
     const attempt={ordinal,slots:String(slots),pool:String(pool),cloned,entry_returned:String(extent),entry_status:String(status),entry_response:identity(inner),entry_response_hex:hex(inner),complete_trial_state:identity(trial),hint_slots:String(hintSlots),hint_pool:String(hintPool),semantic_error_commit:String(semantic),entry_source_instructions:entryInstructions};
     attempts.push(attempt);
     if(status===3n&&(hintSlots>slots||hintPool>pool)){
       slots=hintSlots>slots?hintSlots:slots;pool=hintPool>pool?hintPool:pool;
       attempt.discarded_trial_retry_from_original_committed=true;continue;
     }
     let response;
     if(status===0n){state=trial;response=inner;attempt.committed=true;}
     else {
       const refusedExtent=vm.run("reply_error",[output,status]);need(refusedExtent===32n,"original complete public refusal reply");
       response=output.slice(0,Number(refusedExtent));attempt.discarded_trial=true;
       need(JSON.stringify(identity(state))===JSON.stringify(before),"whole committed state atomic refusal");
     }
     const row={label,request_words:records.map(r=>r.map(String)),request:identity(request),request_hex:hex(request),before,after:identity(state),attempts,status:String(status),response:identity(response),response_hex:hex(response),value:status===0n&&response.length>=64?String(get(response,48)):null,error:String(get(state,0)),family:String(get(state,4088))};
     history.push(row);if(expected!==null)need(status===BigInt(expected),label+" observed "+status+" expected "+expected);return row;
   }
   throw Error("bounded source-model retry count exceeded");
 }
 const enter=(words,payload,label,expected=0)=>batch([words],payload,label,expected);
 function geometry(row){const words=[row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides],bytes=new Uint8Array(8*words.length);words.forEach((v,i)=>put(bytes,8*i,v));return bytes;}
 function create(row,label){const geo=geometry(row),raw=Uint8Array.from((row.physical_hex.match(/../g)||[]).map(x=>parseInt(x,16))),payload=new Uint8Array(geo.length+raw.length);payload.set(geo);payload.set(raw,geo.length);return enter([147,1,1,96,geo.length,96+geo.length,raw.length,0],payload,label);}
 return{vm,batch,enter,geometry,create,packet,put,get,hex,history,get state(){return state;},get last_trial(){return lastTrial;}};
}