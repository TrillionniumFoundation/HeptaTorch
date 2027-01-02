function readOriginalsCarrier(C,carrierRaw,want){
  function same(actual,expected,label){C.need(actual.bytes===expected.bytes&&actual.sha256===expected.sha256&&actual.git_blob_sha===expected.git_blob_sha,label);}
  same(C.pin(C.bytes(carrierRaw)),want,"complete carrier identity");
  const j=JSON.parse(carrierRaw);
  C.need(j.schema==="heptatorch.adagrad-on2817.complete-source-originals-carrier.v1"&&j.originals_unchanged===true&&j.no_original_program_executed===true,"carrier contract");
  C.need(j.source_root==="/home/qq/HeptaTorch-work/source-adagrad-f64-on2817-r71-v1","fixed original source root");
  const expected=["MATERIALIZATION_REPORT.json","complete113-v1/REPORT.json","complete113-v1/PATCH.json","complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json","complete113-v1/ENTRY.py","complete113-v1/package/PROFILE.json","complete113-v1/package/source82/tools/current_runtime/source/manifest.json"];
  for(const d of ["prepare-process-v1","source-gate-process-v1"]) for(const n of ["REQUEST.json","STARTED.json","stdout","stderr","TERMINAL.json"])expected.push(d+"/"+n);
  C.need(j.files.length===17,"all original members");
  const originals=[], seen=new Set();let total=0;
  for(const row of j.files){
    C.need(expected.includes(row.path)&&!seen.has(row.path)&&!row.path.startsWith("/")&&!row.path.split("/").includes(".."),"unique exact relative member");
    seen.add(row.path);C.need(row.encoding==="zlib+base64","fixed encoding");
    C.need(row.original_physical_decimal_strings.length===6&&row.original_physical_decimal_strings.every(x=>typeof x==="string"&&/^\d+$/.test(x)),"original physical metadata retained as decimal strings");
    const z=C.b64(row.data_base64);same(C.pin(z),row.compressed,"complete compressed member pin");
    C.need(z.length>=8&&(z[0]&15)===8&&(z[0]>>>4)<=7&&(((z[0]<<8)|z[1])%31)===0&&(z[1]&32)===0,"zlib header without dictionary");
    C.need(Number.isSafeInteger(row.original.bytes)&&row.original.bytes>=0&&row.original.bytes<=8388608,"bounded original length");
    const d=C.inflate(z.subarray(2,z.length-4),row.original.bytes);
    C.need(d.bytes.length===row.original.bytes&&Math.ceil(d.consumed_bits/8)===z.length-6,"complete raw DEFLATE EOF");
    let a=1,b=0;for(const v of d.bytes){a=(a+v)%65521;b=(b+a)%65521;}
    const adler=(b*65536+a)>>>0, tail=(z[z.length-4]*16777216+z[z.length-3]*65536+z[z.length-2]*256+z[z.length-1])>>>0;
    C.need(adler===tail,"full Adler32 trailer");same(C.pin(d.bytes),row.original,"whole original body pin");
    const raw=C.string(d.bytes);C.need(C.bytes(raw).length===d.bytes.length&&C.sha256(C.bytes(raw))===row.original.sha256,"original UTF8 byte roundtrip");
    originals.push({path:row.path,pin:row.original,raw,original_physical_decimal_strings:row.original_physical_decimal_strings});
    total+=d.bytes.length;
  }
  return {originals,report:{status:"PASS_COMPLETE_CARRIER_17_ORIGINALS",carrier:want,members:17,expanded_bytes:total,all_complete_deflate_eof:true,all_adler32_sha256_git_blob_pins:true,original_json_text_preserved:true,original_physical_decimal_strings_preserved:true,no_original_program_executed:true,rows:originals.map(({path,pin,original_physical_decimal_strings})=>({path,pin,original_physical_decimal_strings}))}};
}
