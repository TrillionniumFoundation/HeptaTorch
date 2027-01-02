function verifyCompleteNativeArchive(C, carrierBase64, indexRaw) {
  const archive=C.b64(carrierBase64), index=JSON.parse(indexRaw), pin=C.pin(archive);
  C.need(pin.bytes===index.archive.bytes&&pin.sha256===index.archive.sha256&&pin.git_blob_sha===index.archive.git_blob_sha,"full archive identity");
  C.need(index.member_count===358&&index.decoded_bytes===18864295,"fixed population");
  const wanted=new Map(index.members.map(x=>[x.path,x]));
  C.need(wanted.size===index.member_count,"unique original inventory");
  const records=C.zip(archive,{ZIP_members:index.member_count,expanded_bytes:index.decoded_bytes},(name,bytes,row)=>{
    const w=wanted.get(name);C.need(w,"unexpected archive member");
    C.need(row.content.bytes===w.content.bytes&&row.content.sha256===w.content.sha256&&row.content.git_blob_sha===w.content.git_blob_sha,"member complete content "+name);
    C.need(row.mode===(32768|Number(w.mode)),"member original mode "+name);
    C.need(Array.isArray(w.physical_decimal_strings)&&w.physical_decimal_strings.every(v=>typeof v==="string"&&/^\d+$/.test(v)),"lossless physical inventory "+name);
    wanted.delete(name);
  });
  C.need(wanted.size===0,"all inventoried originals present");
  return {schema:"heptatorch.noarg44.complete358.zip-whole-v8-readback.v1",status:"PASS_COMPLETE358",archive:pin,index:C.pin(C.bytes(indexRaw)),decoded_bytes:index.decoded_bytes,members:records.length,all_member_CRC_and_content_and_Git_and_mode:true,all_raw_DEFLATE_EOF:true,complete_local_and_central_directory_EOF:true,physical_fields_remain_original_decimal_strings:true,no_original_tensor_or_reference_execution:true,records};
}
