function createMain3870DurableReceiptPersistence(U, gitBlobSHA1, readBlobMaybe, createBlobRaw, notifyCheckpoint) {
  "use strict";
  const fixed = {
    receiver: {blob_sha:"f73e1cf438cbc92f8a86cd751a37377fc1d342e2",bytes:18318,sha256:"81da4939494b394542289a4942f3e874bc8cf8a1d168f18aad2c7894d0bf2337"},
    interruption: {blob_sha:"f34ff651ca2a01bb155a3da4c9f9337ecef58804",bytes:1532,sha256:"40fda3da2ea6007701bc8a23bc590cbb46fcac624599b6c408f3fef4b2d63147"},
    producing_identity: {run:50485801261,job:155777459816,head:"c6da90ef5a264c324a63b80be136e3e5e0e9a58c",attempt:1}
  };
  const pinEqual=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
  const need=(ok,why)=>{if(!ok)throw Error("main3870 durable original receipt: "+why);};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const freeze=x=>{if(x&&typeof x==="object"){for(const v of Object.values(x))freeze(v);Object.freeze(x);}return x;};
  const records=[], checkpoints=[];
  need(typeof U.identity==="function"&&typeof U.utf8==="function"&&typeof gitBlobSHA1==="function"
    &&typeof readBlobMaybe==="function"&&typeof createBlobRaw==="function","explicit source-independent complete-byte callbacks");
  async function saveRaw(label,raw,expected) {
    need(typeof raw==="string","complete original UTF8 raw text");
    const before=U.identity(raw), wanted=freeze({bytes:expected.bytes,sha256:expected.sha256});
    need(pinEqual(before,wanted),"full bytes and SHA before persistence");
    const sha=gitBlobSHA1(raw,U.utf8);
    need(/^[a-f0-9]{40}$/.test(sha),"exact Git content-addressed identity");
    let first=await readBlobMaybe(sha);
    need(first&&typeof first.found==="boolean","read explicitly distinguishes missing from transport failure");
    let disposition="EXISTING_IDENTICAL_BLOB_READ_BACK", creationError=null;
    if(!first.found) {
      need(!Object.hasOwn(first,"raw"),"missing result has no fabricated bytes");
      disposition="CREATED_AND_INDEPENDENTLY_READ_BACK";
      try {
        const created=await createBlobRaw(raw);
        need(created&&created.blob_sha===sha,"new Git blob SHA equals exact entire input bytes");
      } catch(error) {
        creationError={name:String(error&&error.name||"Error"),message:String(error&&error.message||error)};
        disposition="CREATE_CALL_FAILED_BUT_EXACT_BLOB_READ_BACK";
      }
      first=await readBlobMaybe(sha);
      need(first&&first.found===true,"new or uncertain write resolved by exact immutable full readback");
    }
    need(typeof first.raw==="string"&&first.raw===raw&&pinEqual(U.identity(first.raw),wanted)
      &&pinEqual(U.identity(raw),wanted),"complete remote bytes, immutable local bytes and both identities agree");
    const row=freeze({label,blob_sha:sha,bytes:wanted.bytes,sha256:wanted.sha256,whole_readback:true,
      disposition,creation_error:creationError});
    records.push(row);
    return row;
  }
  async function savePart(member,raw,expected) {
    const row=await saveRaw(member,raw,expected);
    return freeze({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256,whole_readback:true});
  }
  async function saveJSON(label,value) {
    const raw=JSON.stringify(value,null,2)+"\n";
    return saveRaw(label,raw,U.identity(raw));
  }
  async function onProgress(event) {
    need(event&&event.phase==="complete_original_file"&&Number.isSafeInteger(event.completed)
      &&event.completed===checkpoints.length+1&&event.completed<=79&&event.total===79,
      "original receiver reports each whole file exactly once in sequence");
    const snapshot=clone(event);
    need(snapshot.file&&snapshot.file.all_original_bytes_received===true
      &&Array.isArray(snapshot.complete_saved_parts),"whole-file result follows original complete-byte verification");
    const document={schema:"heptatorch.main3870.actual-inline-durable-checkpoint.v1",
      fixed,original_execution_status:"UNKNOWN_NO_TERMINAL_RESULT",recovery_execution_status:"IN_PROGRESS",
      native_or_Torch_reexecuted:false,complete_original_progress:snapshot,
      complete_previous_checkpoint:checkpoints.length?checkpoints[checkpoints.length-1]:null};
    const pin=await saveJSON("checkpoints/file-"+String(event.completed).padStart(3,"0")+".json",document);
    const immutable=freeze({ordinal:event.completed,original_path:snapshot.file.path,...pin});
    checkpoints.push(immutable);
    if(typeof notifyCheckpoint==="function")await notifyCheckpoint(freeze(clone(immutable)));
  }
  async function finish(result) {
    need(checkpoints.length===79&&result&&result.status==="PASS_COMPLETE_79_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY"
      &&result.received_original_file_count===79&&result.application_full_reports_received===false
      &&result.full_archive_received===false&&result.new_native_execution===false&&result.new_Torch_execution===false,
      "only the unchanged completed original receiver can finalize this transport");
    const resultPin=await saveJSON("complete-original-inline-receipt.json",result);
    const final={schema:"heptatorch.main3870.actual-inline-durable-final.v1",
      fixed,prior_interrupted_execution_remains_unknown:true,status:result.status,
      complete_result:resultPin,complete_checkpoints:clone(checkpoints),
      complete_external_storage_calls:clone(records),native_or_Torch_reexecuted:false,
      full_application_or_archive_qualification:false};
    const finalPin=await saveJSON("durable-final.json",final);
    return freeze({complete_result:resultPin,complete_execution:finalPin,checkpoint_count:79,
      original_receiver_changed:false,new_native_or_Torch_executed:false});
  }
  return Object.freeze({savePart,onProgress,finish});
}
