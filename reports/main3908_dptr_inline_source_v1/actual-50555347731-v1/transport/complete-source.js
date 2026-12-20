function createMain3908DptrSourceTransport(U, codec, UTF8, parseJSON) {
  "use strict";
  const REPORT_NAMES = ["input-custody-before.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/source/source-admission.json.parts/index.json","prepared/partition/manifest.json","prepared/partition/partition.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json","prepared/report.json","prepared/report.json.parts/index.json","prepared/failure.json","input-custody-after.json","result.json","workflow-context.json","prepared/parent-preparation/report.json","prepared/parent-preparation/source/composition.json","prepared/parent-preparation/source/source-admission.json","prepared/parent-preparation/source/source-admission.json.parts/index.json"];
  const LIMITS = {single_report_bytes:8388608,total_report_bytes:33554432,part_bytes:900000,chunk_characters:16384,total_encoded_characters:16777216};
  const META = "heptatorch.main3908.dptr-inline.source-preflight.complete-export.v1";
  const CHUNK = "heptatorch.main3908.dptr-inline.source-preflight.complete-chunk.v1";
  const EOF = "COMPLETE_MAIN3908_DPTR_INLINE_SOURCE_PREFLIGHT_EXPORT_EOF";
  let checks = 0;
  function need(ok, why) { checks++; if (!ok) throw new Error("main3908 complete transport: " + why); }
  function exactKeys(v, keys, why) { need(v !== null && typeof v === "object" && !Array.isArray(v) && Object.keys(v).sort().join("\0") === keys.slice().sort().join("\0"), why); }
  function canonical(v) {
    if (v === null || typeof v === "boolean" || typeof v === "string") return JSON.stringify(v);
    if (typeof v === "number") { need(Number.isSafeInteger(v) && !Object.is(v,-0),"safe canonical integer"); return String(v); }
    if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
    need(v !== null && typeof v === "object","canonical JSON object");
    return "{" + Object.keys(v).sort().map(k => JSON.stringify(k)+":"+canonical(v[k])).join(",") + "}";
  }
  function same(a,b,why) { need(canonical(a) === canonical(b),why); }
  function pin(v, why) { exactKeys(v,["bytes","sha256"],why+" identity keys"); need(Number.isSafeInteger(v.bytes) && v.bytes >= 0 && /^[0-9a-f]{64}$/.test(v.sha256),why+" complete identity"); }
  function bytesIdentity(bytes) { return {bytes:bytes.length,sha256:U.digest(bytes)}; }
  function asciiString(v) { return JSON.stringify(v).replace(/[\u007f-\uffff]/g,c => "\\u"+c.charCodeAt(0).toString(16).padStart(4,"0")); }
  function pythonPretty(v, depth) {
    depth = depth || 0;
    if (v === null || typeof v === "boolean") return JSON.stringify(v);
    if (typeof v === "string") return asciiString(v);
    if (typeof v === "number") { need(Number.isSafeInteger(v) && !Object.is(v,-0),"Python metadata has safe integer values"); return String(v); }
    const prefix = "  ".repeat(depth+1), close = "  ".repeat(depth);
    if (Array.isArray(v)) return v.length ? "[\n"+v.map(x=>prefix+pythonPretty(x,depth+1)).join(",\n")+"\n"+close+"]" : "[]";
    need(v !== null && typeof v === "object","Python metadata object");
    const keys = Object.keys(v).sort();
    return keys.length ? "{\n"+keys.map(k=>prefix+asciiString(k)+": "+pythonPretty(v[k],depth+1)).join(",\n")+"\n"+close+"}" : "{}";
  }
  function physical(v, size, why) {
    exactKeys(v,["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"],why+" physical keys");
    for (const k of Object.keys(v)) need(typeof v[k]==="string" && /^(?:0|[1-9][0-9]*)$/.test(v[k]),why+" exact decimal "+k);
    need(v.st_nlink === "1" && BigInt(v.st_size) === BigInt(size) && (BigInt(v.st_mode)&61440n) === 32768n,why+" regular single-link exact extent");
  }
  function receive(logRaw, expectedLogIdentity, onFile) {
    checks=0;
    need(typeof logRaw==="string","complete original job log string");
    pin(expectedLogIdentity,"whole job log"); same(U.identity(logRaw),expectedLogIdentity,"whole original job log identity");
    let metadata=null,eof=null,artifactRecord=null,metadataLine=null,eofLine=null;
    let totalBytes=0,totalEncoded=0,totalChunks=0,jsonRecords=0;
    const files=Object.create(null), receipts=[], logRows=[];
    let expected=[], cursor=0, chunkIndex=0, encoded=[], fileBytes=null, fileIndex=0, filePosition=0;
    function begin(v,line,start,end) {
      need(metadata===null && eof===null,"one original export inventory");
      exactKeys(v,["schema","status","files","missing","total_report_bytes","total_encoded_characters","limits","result_exists","native_executed"],"complete original export keys");
      need(v.status==="COMPLETE_MAIN3908_DPTR_INLINE_SOURCE_PREFLIGHT_REPORT_EXPORT" && v.native_executed===false && typeof v.result_exists==="boolean","original export status and scope");
      same(v.limits,LIMITS,"all original producer export limits");
      need(Array.isArray(v.files) && v.files.length>0 && v.files.length<=REPORT_NAMES.length && Array.isArray(v.missing),"bounded complete file inventory");
      let prior=-1; const present=new Set();
      for (let fi=0;fi<v.files.length;fi++) {
        const row=v.files[fi]; exactKeys(row,["path","identity","physical","parts"],"whole file metadata");
        const ordinal=REPORT_NAMES.indexOf(row.path);
        need(ordinal>prior && !present.has(row.path),"exact original report order and unique allowed paths"); prior=ordinal; present.add(row.path);
        pin(row.identity,row.path); need(row.identity.bytes>0 && row.identity.bytes<=LIMITS.single_report_bytes,"original per-report bound");
        physical(row.physical,row.identity.bytes,row.path);
        need(Array.isArray(row.parts) && row.parts.length===Math.ceil(row.identity.bytes/LIMITS.part_bytes),"complete ordered report parts");
        let at=0;
        for (let pi=0;pi<row.parts.length;pi++) {
          const part=row.parts[pi];
          exactKeys(part,["index","start","end","identity","compressed_identity","encoded_characters","chunk_count"],"part metadata keys");
          pin(part.identity,row.path+" part"); pin(part.compressed_identity,row.path+" compressed part");
          need(part.index===pi && part.start===at && part.end===Math.min(at+LIMITS.part_bytes,row.identity.bytes) && part.identity.bytes===part.end-part.start,"exact original byte slicing");
          need(part.compressed_identity.bytes>=8 && Number.isSafeInteger(part.encoded_characters) && part.encoded_characters===4*Math.ceil(part.compressed_identity.bytes/3) && part.chunk_count===Math.ceil(part.encoded_characters/LIMITS.chunk_characters),"exact compressed/base64/chunk extents");
          totalEncoded+=part.encoded_characters; expected.push({file:fi,part:pi,row,meta:part}); at=part.end;
        }
        need(at===row.identity.bytes,"entire report extent"); totalBytes+=at;
      }
      same(v.missing,REPORT_NAMES.filter(n=>!present.has(n)),"complete original missing-report array");
      need(v.result_exists===present.has("result.json"),"result existence equals complete inventory");
      need(totalBytes===v.total_report_bytes && totalBytes<=LIMITS.total_report_bytes && totalEncoded===v.total_encoded_characters && totalEncoded<=LIMITS.total_encoded_characters,"all original raw and encoded totals");
      metadata=v;metadataLine={line,start,end};fileBytes=new Uint8Array(v.files[0].identity.bytes);
    }
    function chunk(v,line,start,end) {
      need(metadata!==null && eof===null && cursor<expected.length,"chunk inside complete export before EOF");
      exactKeys(v,["schema","path","part","index","count","encoding","data"],"all seven original chunk fields");
      const x=expected[cursor],m=x.meta;
      need(v.path===x.row.path && v.part===x.part && v.index===chunkIndex && v.count===m.chunk_count && v.encoding==="base64-zlib","exact file/part/chunk sequence");
      const wanted=Math.min(LIMITS.chunk_characters,m.encoded_characters-chunkIndex*LIMITS.chunk_characters);
      need(typeof v.data==="string" && v.data.length===wanted && /^[A-Za-z0-9+/]*={0,2}$/.test(v.data),"full bounded original chunk characters");
      if (chunkIndex+1<m.chunk_count) need(!v.data.includes("="),"base64 padding only in last chunk");
      encoded.push(v.data);totalChunks++;logRows.push({line,start,end,path:v.path,part:v.part,index:v.index,characters:v.data.length,sha256:U.identity(v.data).sha256});chunkIndex++;
      if(chunkIndex===m.chunk_count) {
        const text=encoded.join(""); need(text.length===m.encoded_characters,"entire original compressed payload");
        const compressed=codec.decodeBase64(text);same(bytesIdentity(compressed),m.compressed_identity,"whole compressed part SHA and length");
        const part=codec.inflateZlib(compressed,m.identity.bytes);same(bytesIdentity(part),m.identity,"complete zlib EOF/Adler and raw part identity");
        need(fileIndex===x.file && filePosition===m.start,"whole file destination range");
        fileBytes.set(part,filePosition);filePosition+=part.length;
        encoded=[];chunkIndex=0;cursor++;
        if(x.part+1===x.row.parts.length) {
          need(filePosition===x.row.identity.bytes,"whole decoded file EOF");same(bytesIdentity(fileBytes),x.row.identity,"entire original report bytes");
          const raw=UTF8.decode(fileBytes);same(U.identity(raw),x.row.identity,"lossless complete report UTF8");
          const parsed=parseJSON(raw);
          need(parsed.stats.complete_parse===true,"complete duplicate-safe lossless JSON");
          const entry={path:x.row.path,raw,value:parsed.value,identity:x.row.identity,physical:x.row.physical,parse_stats:parsed.stats};
          files[x.row.path]=entry;
          receipts.push({path:x.row.path,identity:x.row.identity,physical:x.row.physical,parts:x.row.parts,parse_stats:parsed.stats,complete_original_bytes_received:true});
          if(onFile!==undefined){need(typeof onFile==="function","synchronous original report callback");const r=onFile(entry);need(!r || typeof r.then!=="function","callback may not start unawaited async persistence");}
          fileIndex++;filePosition=0;fileBytes=fileIndex<metadata.files.length?new Uint8Array(metadata.files[fileIndex].identity.bytes):null;
        }
      }
    }
    function finish(v,line,start,end) {
      need(metadata!==null && eof===null && cursor===expected.length && chunkIndex===0 && fileBytes===null,"EOF after all complete ordered report payloads");
      exactKeys(v,["status","manifest","files","all_exported_bytes_unchanged"],"original complete EOF fields");
      pin(v.manifest,"original export manifest");
      const raw=pythonPretty(metadata)+"\n";same(U.identity(raw),v.manifest,"full exact Python sorted ASCII export manifest identity");
      need(v.files===metadata.files.length && v.all_exported_bytes_unchanged===true,"all original exported sources reread unchanged");
      eof=v;eofLine={line,start,end};
    }
    let line=0,start=0;
    while(start<logRaw.length) {
      let end=logRaw.indexOf("\n",start);if(end<0)end=logRaw.length;line++;
      let text=logRaw.slice(start,end);if(text.endsWith("\r"))text=text.slice(0,-1);
      text=text.replace(/^\uFEFF?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z /,"");
      if(text.startsWith("{")) {
        const p=parseJSON(text),v=p.value;jsonRecords++;
        if(v && typeof v==="object" && !Array.isArray(v)) {
          if(v.schema===META)begin(v,line,start,end);
          else if(v.schema===CHUNK)chunk(v,line,start,end);
          else if(v.status===EOF)finish(v,line,start,end);
          else if(v.status==="COMPLETE_MAIN3908_DPTR_INLINE_SOURCE_PREFLIGHT_ARTIFACT") { need(artifactRecord===null && eof!==null,"one final artifact identity after export EOF");artifactRecord=v; }
          else if(typeof v.schema==="string" && v.schema.startsWith("heptatorch.main3908.dptr-inline.source-preflight.complete-"))need(false,"unknown complete export schema");
        }
      }
      start=end<logRaw.length?end+1:end;
    }
    need(metadata!==null && eof!==null,"complete original inventory and whole-export EOF required");
    return {schema:"heptatorch.main3908.dptr-inline.source-preflight.hosted-complete-transport.v1",status:"PASS_COMPLETE_ORIGINAL_SOURCE_REPORT_TRANSPORT",whole_log:expectedLogIdentity,checks,json_records:jsonRecords,complete_export:metadata,complete_export_original_identity:eof.manifest,complete_export_EOF:eof,inventory_log_range:metadataLine,EOF_log_range:eofLine,complete_chunk_ranges:logRows,complete_files:receipts,decoded_files:files,artifact_record:artifactRecord,counts:{files:receipts.length,parts:expected.length,chunks:totalChunks,report_bytes:totalBytes,encoded_characters:totalEncoded},actual_native_executed:false,actual_archive_ZIP_received:false,whole_HIA_source_received_by_this_transport:false,runtime_qualification:"HOLD"};
  }
  return Object.freeze({receive,REPORT_NAMES:REPORT_NAMES.slice(),LIMITS:{...LIMITS},canonical,pythonPretty,physical});
}