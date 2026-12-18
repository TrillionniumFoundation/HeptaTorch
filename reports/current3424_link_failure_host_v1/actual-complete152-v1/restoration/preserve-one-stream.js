async function preserveOneAcceptedOriginalStream(item,io,identity,decodeBase64,receiptPin,originalOrdinal){
 function need(ok,why){if(!ok)throw Error("accepted original custody: "+why);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(item.bytes instanceof Uint8Array&&same(identity(item.bytes),item.original_identity),"whole accepted raw payload identity");
 function encode(bytes){const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",parts=[];for(let start=0;start<bytes.length;start+=49152){const end=Math.min(start+49152,bytes.length);let out="";for(let i=start;i<end;i+=3){const a=bytes[i],b=i+1<end?bytes[i+1]:0,c=i+2<end?bytes[i+2]:0,n=(a<<16)|(b<<8)|c;out+=chars[n>>>18&63]+chars[n>>>12&63]+(i+1<end?chars[n>>>6&63]:"=")+(i+2<end?chars[n&63]:"=");}parts.push(out);}return parts.join("");}
 const parts=[];let start=0;
 do{
  const end=Math.min(item.bytes.length,start+750000),raw=item.bytes.subarray(start,end),rawPin=identity(raw),text=encode(raw),encodedPin=identity(text);
  need(same(identity(decodeBase64(text)),rawPin),"every complete binary slice encoding roundtrip");
  const blob=await io.writeBlob(text),read=await io.readBlob(blob);
  need(read===text&&same(identity(read),encodedPin),"whole remote encoded slice");
  parts.push({ordinal:parts.length,original_byte_start:start,original_byte_end:end,original_slice_identity:rawPin,stored_text_encoding:"base64",stored_text_identity:encodedPin,blob,whole_remote_readback_equal:true});
  await io.partCheckpoint?.({member:item.member,original_identity:item.original_identity,complete_frozen_parts:parts});
  start=end;
 }while(start<item.bytes.length);
 need(parts[0].original_byte_start===0&&parts[parts.length-1].original_byte_end===item.original_identity.bytes,"complete original byte intervals");
 const row={member:item.member,storage_ordinal_from_successful_receipt:originalOrdinal,original_identity:item.original_identity,complete_accepted_transport_proof:item.complete_accepted_transport_proof,storage:{encoding:"independently-base64-encoded-original-byte-parts",complete_parts:parts,part_join:"decode each complete base64 text independently, then concatenate exact decoded bytes in original-byte interval order with no separator"},custody_origin:{kind:"fixed-original-log-transport-restoration-after-successful-full-receive",successful_receipt:receiptPin},prior_complete_remote_readback:false,current_restoration_redecode:true,current_fresh_payload_readback:true,whole_original_raw_identity_checked_before_storage:true,original_native_failure_preserved:true,full_strict152_reexecuted:false,qualification:"HOLD"};
 const raw=JSON.stringify(row,null,2)+"\n",pin=identity(raw),blob=await io.writeBlob(raw),back=await io.readBlob(blob);
 need(back===raw&&same(identity(back),pin),"whole complete-stream custody manifest");
 const locator={blob,...pin,whole_remote_readback_equal:true};
 await io.streamCheckpoint?.({member:item.member,original_identity:item.original_identity,manifest:locator});
 return{row,manifest:locator};
}