async function boundedBool0IO(operation,label,timeoutMs=45000){
 let timer;
 try{return await Promise.race([Promise.resolve().then(operation),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error("BOOL0_IO_TIMEOUT_UNKNOWN_INFLIGHT "+label+" after "+timeoutMs+"ms; no retry")),timeoutMs);})]);}
 finally{if(timer!==undefined)clearTimeout(timer);}
}