function verifyEmptyEvidenceParts(parts,expected,byteAPI){
 const table="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 if(!Array.isArray(parts)||parts.length!==31)throw Error("exact 31-part population");
 const output=new Uint8Array(expected.bytes),records=[];let offset=0;
 for(let index=0;index<parts.length;index++){
  const p=parts[index],s=p.base64;
  if(p.index!==index||p.offset!==offset||typeof s!=="string"||s.length%4||/[^A-Za-z0-9+/=]/.test(s)||s.slice(0,-2).includes("="))throw Error("ordered contiguous base64 part");
  const length=s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0),raw=new Uint8Array(length);let k=0;
  for(let j=0;j<s.length;j+=4){const n=table.indexOf(s[j])*262144+table.indexOf(s[j+1])*4096+(s[j+2]==="="?0:table.indexOf(s[j+2]))*64+(s[j+3]==="="?0:table.indexOf(s[j+3]));if(k<length)raw[k++]=(n>>>16)&255;if(k<length)raw[k++]=(n>>>8)&255;if(k<length)raw[k++]=n&255;}
  const pin=byteAPI.pin(raw);
  if(pin.bytes!==p.bytes||pin.sha256!==p.sha256||offset+length>output.length||length!==Math.min(524288,output.length-offset))throw Error("complete part identity/cap");
  output.set(raw,offset);records.push({index,offset,...pin,git_blob_sha:p.git_blob_sha,whole_Git_readback_equal:p.whole_git_readback_equal});offset+=length;
 }
 const pin=byteAPI.pin(output);
 if(offset!==output.length||pin.bytes!==expected.bytes||pin.sha256!==expected.sha256||parts.some(x=>x.whole_git_readback_equal!==true))throw Error("complete archive SHA and prior Git readback");
 return {schema:"current4483.complete-empty-evidence.transport-reconstruction.v1",status:"PASS_WHOLE31_PART_RECONSTRUCTION_SHA",archive:pin,parts:records,parts_count:31,all_parts_complete_Git_readback:true,complete_H_binary_file_EOF:true,compressed_archive_decompressed_in_this_V8_check:false,model_or_native_executed:false};
}
