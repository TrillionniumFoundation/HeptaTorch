async function freezeRootCompleteRaw41(raw,path,io,U,G,T){
 if(typeof raw!=="string"||typeof path!=="string"||!path)throw Error("complete raw and fixed path required");
 const whole={blob_sha:G(raw,U),...U.identity(raw)},maximum=800000,files=[],receipts=[];
 async function save(s,p){const pin={blob_sha:G(s,U),...U.identity(s)};if(pin.bytes>maximum)throw Error("bounded complete piece required");const original=await io.publish(p.length<=180?p:"Root41/complete/"+pin.blob_sha,s,pin);receipts.push({path:p,pin,complete_original_publication_return:original});files.push({path:p,...pin});return pin;}
 if(whole.bytes<=maximum){await save(raw,path);return{whole,storage:"whole",path,files,receipts};}
 const bytes=T.encode(raw),parts=[],raws=[];let at=0,chars=0;
 while(at<bytes.length){let end=Math.min(at+maximum,bytes.length);while(end<bytes.length&&(bytes[end]&0xc0)===0x80)end--;if(end<=at)throw Error("UTF8 boundary did not advance");const s=T.decode(bytes.slice(at,end)),pin={blob_sha:G(s,U),...U.identity(s)};if(pin.bytes!==end-at)throw Error("complete UTF8 piece extent");const ordinal=parts.length,p=path+".parts/part-"+String(ordinal).padStart(4,"0")+".txt";parts.push({ordinal,path:p,byte_offset:at,byte_end:end,character_offset:chars,character_end:chars+s.length,...pin});raws.push(s);at=end;chars+=s.length;}
 if(raws.join("")!==raw||at!==whole.bytes||chars!==raw.length)throw Error("entire reconstruction and EOF required");
 for(let i=0;i<parts.length;i++)await save(raws[i],parts[i].path);
 const manifest={schema:"heptatorch.Root.complete-raw-bounded-storage.v1",whole,logical_path:path,max_piece_bytes:maximum,complete_parts:parts,part_count:parts.length,whole_reconstruction_byte_equal:true,all_bytes_through_EOF_preserved:true,aggregate_GET_or_CREATE_performed:false},manifestRaw=JSON.stringify(manifest,null,2)+"\n",manifestPath=path+".parts/manifest.json",pin=await save(manifestRaw,manifestPath);
 return{whole,storage:"bounded-UTF8-pieces",manifest:{path:manifestPath,...pin},files,receipts};
}