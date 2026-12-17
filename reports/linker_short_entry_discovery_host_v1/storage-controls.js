async function checkGitBlobEnvelopeStore(createStore, identity, codec, parseJSON) {
  "use strict";
  const need = (ok,message) => { if (!ok) throw Error(message); };
  const contents = new Map();
  let count = 0;
  const io = {
    async createTextBlob(raw) {
      const sha = (++count).toString(16).padStart(40,"0");
      contents.set(sha,raw); return sha;
    },
    async readTextBlob(sha) {
      need(contents.has(sha),"whole controlled immutable blob exists");
      return contents.get(sha);
    }
  };
  const store = createStore(io,identity,codec,parseJSON);
  const originals = [
    new Uint8Array(),
    new Uint8Array([0xff,0xc0,0x80,0,0xfe,0x7f,0x45,0x4c,0x46]),
    Uint8Array.from({length:16385},(_,i) => i & 255)
  ];
  const passed = [];
  for (let i=0;i<originals.length;i++) {
    const bytes=originals[i], token=await store.saveBytes("finite/raw-"+i+".bin",bytes);
    const back=await store.readSavedBytes(token);
    need(back.length===bytes.length && back.every((b,at)=>b===bytes[at]),
      "every controlled original byte after whole envelope readback");
    passed.push({identity:identity(bytes),complete_byte_equal:true,storage_encoding:token.storage_encoding});
  }
  const token=await store.saveBytes("finite/reject.bin",new Uint8Array([0xff,0,0x80,1]));
  const original=contents.get(token.blob), rejected=[];
  async function reject(label,body,newToken=token) {
    contents.set(token.blob,body);
    let error=null;try{await store.readSavedBytes(newToken);}catch(e){error=String(e.message||e);}
    need(error!==null,"must reject "+label);rejected.push({label,error});
    contents.set(token.blob,original);
  }
  await reject("changed original encoded byte",original.replace("/wCAAQ==","/gCAAQ=="));
  const altered=JSON.parse(original);altered.encoded="/gCAAQ==";
  const raw=JSON.stringify(altered)+"\n";
  await reject("changed byte with updated envelope identity",raw,
    {...token,envelope_identity:identity(raw)});
  const duplicate=original.replace('"encoding":"base64"','"encoding":"base64","encoding":"base64"');
  await reject("duplicate raw JSON envelope key",duplicate,
    {...token,envelope_identity:identity(duplicate)});
  const empty=await store.saveBytes("finite/decimal-count.bin",new Uint8Array());
  const emptyOriginal=contents.get(empty.blob), decimal=emptyOriginal.replace('"bytes":0','"bytes":0.0');
  contents.set(empty.blob,decimal);
  let decimalError=null;
  try{await store.readSavedBytes({...empty,envelope_identity:identity(decimal)});}
  catch(e){decimalError=String(e.message||e);}
  need(decimalError!==null,"raw decimal byte count must be rejected");
  rejected.push({label:"raw JSON decimal original byte count",error:decimalError});
  return {schema:"heptatorch.complete-byte-git-blob-envelope.finite-controls.v1",
    status:"PASS_FINITE_LOSSLESS_ENVELOPE_BYTE_CONTROLS",
    positives:passed, negatives:rejected,
    exact_original_bytes_including_invalid_utf8_preserved:true,
    actual_GitHub_reads_in_this_control:false, actual_native_received:false,
    native_or_Torch_executed:false, application_qualified:false};
}
