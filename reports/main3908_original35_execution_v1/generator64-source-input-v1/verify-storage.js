async function verifyGenerator64ConsumerStorage(ready,readBlobRaw,U) {
  "use strict";
  const need=(ok,label)=>{if(!ok)throw Error("Generator64 consumer storage: "+label);};
  async function read(pin) {
    const raw=await readBlobRaw(pin.blob_sha);
    need(typeof raw==="string","entire Git UTF8 body");
    need(JSON.stringify(U.identity(raw))===JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}),
         "complete stored body identity");
    return raw;
  }
  const template=JSON.parse(await read(ready.complete_qualification_template));
  need(template.qualification.publication===null && template.native_or_Torch_execution_enabled===false,
       "pending publication is not filled with a fabricated value");
  const indices={};
  for(const row of ready.new_storage_indices) {
    const raw=await read(row),value=JSON.parse(raw);
    need(value.complete_original_reassembled_byte_equal===true &&
         value.original_report_lexemes_changed===false &&
         value.original_transport_streams_redecoded===0,"original whole/transport distinction");
    indices[row.original_name]=value;
  }
  let total=0,parts=0;
  const reports=[];
  for(const [name,entry] of Object.entries(template.qualification.complete_original_files)) {
    let at=0;
    const pieces=[];
    for(let i=0;i<entry.parts.length;i++) {
      const pin=entry.parts[i];
      need(pin.index===i && pin.byte_offset===at && pin.bytes<=900000 &&
           (pin.bytes>0 || entry.parts.length===1),"whole contiguous consumer storage part");
      pieces.push(await read(pin));
      at+=pin.bytes;parts++;
    }
    const whole=pieces.join("");
    need(JSON.stringify(U.identity(whole))===JSON.stringify(entry.identity) &&
         at===entry.identity.bytes,"complete original report reassembly without parsing or inflation");
    if(name in indices) {
      need(JSON.stringify(indices[name].identity)===JSON.stringify(entry.identity) &&
           JSON.stringify(indices[name].parts)===JSON.stringify(entry.parts),
           "new part index agrees with the complete original report entry");
    } else need(entry.parts.length===1,"nine smaller originals retain their original whole blobs");
    reports.push({name,identity:entry.identity,storage_parts:entry.parts.length,whole_lexemes_preserved:true});
    total+=at;
  }
  need(reports.length===11 && parts===25 && total===template.complete_original_report_bytes,
       "all original eleven bodies and exactly25 consumer storage parts");
  return {schema:"heptatorch.main3908.Generator64.consumer-storage-review.v1",
    status:"PASS_COMPLETE_ORIGINAL_REPORT_STORAGE_ONLY",complete_original_reports:reports,
    original_reports:11,storage_parts:parts,complete_bytes:total,
    original_transport_redecoded:0,native_executed:false,Torch_executed:false,
    actual_source_qualification_transferred_to_native:false,
    qualification_publication_still_pending:true};
}