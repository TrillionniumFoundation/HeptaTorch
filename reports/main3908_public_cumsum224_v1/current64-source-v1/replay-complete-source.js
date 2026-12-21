async function replayCumsum224Current64(packet,readWholePin){
 const receipts=[];let failure=null;
 replayCumsum224Current64.getLastReadReceipt=()=>({schema:"heptatorch.main3908.public-cumsum224.fresh-read-receipt.v1",reads:receipts,read_count:receipts.length,failure,scope:"fixed complete SOURCE and saved author result only"});
 async function read(pin,role){
  const row={ordinal:receipts.length,role,pin,status:"ENTERED"};receipts.push(row);
  try{const raw=await readWholePin({...pin,role});if(typeof raw!=="string")throw Error("whole UTF8 source required "+role);row.returned_characters=raw.length;row.status="COMPLETE_TEXT_RETURNED";return raw;}
  catch(error){row.status="FAILED";row.original_throw=error;failure={role,pin,original_throw:error};throw error;}
 }
 function need(v,m){if(!v)throw Error(m);}
 const bootstrap=await Promise.allSettled([read(packet.identity_factory,"identity factory"),read(packet.git_factory,"Git factory")]);
 for(const r of bootstrap)if(r.status!=="fulfilled")throw r.reason;
 const U=new Function(bootstrap[0].value)(),G=new Function(bootstrap[1].value+";return gitBlobSha;")();
 function verify(raw,p){const i=U.identity(raw);need(i.bytes===p.bytes&&i.sha256===p.sha256&&G(raw,U)===p.blob_sha,"entire source identity "+p.blob_sha);return i;}
 verify(bootstrap[0].value,packet.identity_factory);verify(bootstrap[1].value,packet.git_factory);
 const setup=await Promise.allSettled([read(packet.reviewer,"complete reviewer"),read(packet.input,"complete fixed input"),read(packet.expected_result,"complete saved author result")]);
 for(const r of setup)if(r.status!=="fulfilled")throw r.reason;
 const [program,inputRaw,wanted]=setup.map(r=>r.value);
 verify(program,packet.reviewer);verify(inputRaw,packet.input);verify(wanted,packet.expected_result);
 const input=JSON.parse(inputRaw),rows=Object.entries(input.sources),complete={};
 for(let at=0;at<rows.length;at+=4){
  const batch=rows.slice(at,at+4),values=await Promise.allSettled(batch.map(([role,p])=>read(p,role)));
  let first=null;
  for(let i=0;i<values.length;i++){
   const result=values[i],[role,p]=batch[i];
   if(result.status==="fulfilled"){verify(result.value,p);complete[role]=result.value;}
   else if(first===null)first={present:true,value:result.reason};
  }
  if(first!==null)throw first.value;
 }
 let used=0;
 const result=await new Function(program+";return reviewCumsum224Current64;")()(input,async p=>{
  need(Object.prototype.hasOwnProperty.call(complete,p.role),"fixed SOURCE role");const raw=complete[p.role];verify(raw,p);used++;return raw;
 },U,G);
 const raw=JSON.stringify(result,null,2)+"\n";verify(raw,packet.expected_result);
 need(raw===wanted&&used===rows.length,"complete original author result byte-for-byte and all whole inputs consumed");
 for(const row of receipts)row.verified_whole_identity={bytes:row.pin.bytes,sha256:row.pin.sha256,blob_sha:row.pin.blob_sha};
 replayCumsum224Current64.getLastReadReceipt=()=>({schema:"heptatorch.main3908.public-cumsum224.fresh-read-receipt.v1",status:"PASS_COMPLETE_SOURCE_FRESH_REPLAY",reads:receipts,read_count:receipts.length,reviewed_source_roles:used,source_checks:result.checks_count,complete_result:{...packet.expected_result},entire_result_byte_equal:true,scope:"SOURCE only; no old gzip/archive/actual payload, Python, Torch, native or refs"});
 return result;
}