return function recoverLastFragment() {
 const H=Function(load("g157.hash_source"))(),decode=Function(load("g157.base64_source"))();
 const cfg=load("c160.tail26.bridge_config"),get=r=>r.structuredContent||JSON.parse(r.content[0].text);
 function need(x,why){if(!x)throw Error(why);}
 need(H.pin(load("c160.tail26.copy-tail26.py")).sha256===cfg.copy_source.sha256,"whole fixed copy source");
 need(H.pin(load("c160.tail26.pty-tail26-request.json")).sha256===cfg.request.sha256,"whole fixed request");
 const launchRaw=load("c160.tail26.launch_raw");need(H.pin(launchRaw).sha256===cfg.launch.sha256,"whole launch");
 const launched=get(JSON.parse(launchRaw));need(launched.session_id===cfg.session_id&&launched.reused===false,"original new readonly session");
 const complete=[];let at=0;const records=[];
 for(const p of cfg.pages){
  const raw=load("c160.tail26.page_raw."+p.offset);need(JSON.stringify(H.pin(raw))===JSON.stringify({bytes:p.row.bytes,sha256:p.row.sha256}),"whole original PTY response");
  const wrapper=JSON.parse(raw);need(wrapper.isError===false,"successful PTY page");
  const v=get(wrapper);need(v.host==="desktop"&&v.session_id===cfg.session_id&&v.offset===at&&v.offset===p.offset,"exact session and contiguous page");
  need(typeof v.bytes_hex==="string"&&/^(?:[0-9a-f]{2})+$/.test(v.bytes_hex),"whole raw hexadecimal page");
  const bytes=[];for(let i=0;i<v.bytes_hex.length;i+=2)bytes.push(parseInt(v.bytes_hex.slice(i,i+2),16));
  need(v.next_offset===at+bytes.length&&H.sha256(bytes)===v.chunk_sha256,"whole independent raw page hash");
  need(v.truncated_before_offset===false&&v.utf8_pending===false&&v.text_is_lossy===false&&v.storage==="target_archive","no capture truncation or lossy text");
  const s=v.status;need(v.output_complete===true&&s.output_complete===true&&s.state==="exited"&&s.exit_code===0&&s.capture_error===null&&s.bytes_seen===cfg.capture_bytes&&s.bytes_stored===cfg.capture_bytes&&v.available_end===cfg.capture_bytes&&s.pid===launched.status.pid&&s.owner_pid===launched.status.owner_pid,"complete original readonly process and archive");
  complete.push(...bytes);at=v.next_offset;records.push({offset:v.offset,next_offset:v.next_offset,sha256:v.chunk_sha256});
 }
 need(at===cfg.capture_bytes&&complete.every(x=>x<128),"whole exact ASCII capture");
 let line=String.fromCharCode(...complete);need(line.endsWith("\r\n")&&line.slice(0,-2).indexOf("\n")===-1&&line.slice(0,-2).indexOf("\r")===-1,"one original JSON line and terminal CRLF");
 line=line.slice(0,-2);const data=JSON.parse(line);
 need(data.schema==="heptatorch.completed-pure160.final-fragment-readonly.r158.v1"&&data.status==="PASS_COMPLETE_FIXED_GZIP_AND_FINAL_FRAGMENT"&&data.native_Torch_or_observer_executed===false,"fixed pure-data copy outcome");
 need(data.path===cfg.file.path&&data.version===cfg.version&&data.size===cfg.file.gzip.bytes&&data.whole_sha256===cfg.file.gzip.sha256&&data.offset===cfg.offset&&data.next_offset===data.size&&data.eof===true,"entire fixed gzip and final fragment");
 const b=/"identity_before":(\[[0-9,]+\])/.exec(line),a=/"identity_after":(\[[0-9,]+\])/.exec(line);
 need(b&&a&&b[1]===a[1],"all exact original integer stat values unchanged");
 const ids=b[1].slice(1,-1).split(","),ver=cfg.version.split(":");
 need(ids.length===7&&ids[0]===ver[0]&&ids[1]===ver[1]&&ids[2]===ver[2]&&ids[4]===ver[3]&&ids[5]===ver[4]&&ids[6]==="1"&&(Number(ids[3])&61440)===32768,"exact integer version and regular single-link mode");
 need(JSON.stringify(data.file_fields)===JSON.stringify(["st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink"]),"entire identity field order");
 const last=decode(data.data_base64);need(last.length===cfg.bytes&&H.sha256(last)===data.chunk_sha256,"entire final 15539 byte fragment");
 const whole=[];for(let part=0;part<26;part++){const s=load("c160.chunk.pure."+part);need(typeof s==="string","all prior immutable slices");whole.push(...decode(s));}whole.push(...last);
 need(whole.length===cfg.file.gzip.bytes&&H.sha256(whole)===cfg.file.gzip.sha256,"whole original compressed replay report");
 const payload=line+"\n";store("c160.tail26.payload_raw",payload);store("c160.tail26.chunk",data.data_base64);
 const report={schema:"heptatorch.completed-pure160.last-fragment-independent-readback.r158.v1",status:"PASS_COMPLETE_PTY_CAPTURE_EXACT_FINAL_FRAGMENT_AND_WHOLE_GZIP",source:H.pin(load("c160.tail26.bridge_source")),configuration:H.pin(load("c160.tail26.bridge_config_raw")),session_id:cfg.session_id,actual_copy_exit_code:0,all_raw_pages:records,complete_raw_capture:{bytes:complete.length,sha256:H.sha256(complete)},payload:H.pin(payload),payload_derivation:"Only the single terminal CRLF is represented as one JSON-file LF; every original JSON byte and all large integer spellings are unchanged.",original_exact_stat_values:ids,whole_gzip:{bytes:whole.length,sha256:H.sha256(whole)},final_fragment:{offset:cfg.offset,bytes:last.length,sha256:H.sha256(last)},original_failed_binary_reads_preserved:true,original_native_Torch_observer_or_archive_job_reexecuted:false};
 store("c160.tail26.bridge_report",report);text(report);return report;
};
