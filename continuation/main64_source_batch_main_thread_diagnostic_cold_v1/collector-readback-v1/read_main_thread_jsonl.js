function createMainThreadDiagnosticJSONL(H, codec) {
  "use strict";
  const SCHEMA = "heptatorch.fixed-source-batch.own-main-thread-diagnostic.v1";
  const IDS = ["blob_sha", "bytes", "sha256"];
  const HEADER = ["kind","schema","phase","pid","own_main_thread_ident","input_identity",
    "original_batch_sha256","original_input_sha256","original_argv_sha256",
    "interval_seconds","maximum_samples","first_scheduled_second","last_scheduled_second",
    "maximum_file_bytes","maximum_sample_bytes","diagnostic_only","SOURCE_qualification"];
  const SAMPLE = ["kind","slot","scheduled_microseconds","observed_microseconds",
    "lateness_microseconds","main_thread_available","frames","frame_order","text_truncated",
    "depth_limit_reached","record_limit_reached","complete_stack"];
  const FOOTER = ["kind","schema","status","reason_flags","original_outcome_category",
    "observed_microseconds","slots","missed_slots","late_slots","sample_count",
    "file_bytes_before_footer","diagnostic_only","SOURCE_qualification",
    "native_qualification","numerical_qualification","sampling_delay_cause_known"];
  const REASONS = ["scheduled_slots_unobserved","late_sample_observations",
    "stack_or_text_truncated","snapshot_failed","partial_or_failed_file_write",
    "byte_or_record_limit_reached","sampling_horizon_reached"];
  function need(ok, message) { if (!ok) throw Error(message); }
  function same(a,b) {
    if (Object.is(a,b)) return true;
    if (!a || !b || typeof a !== "object" || typeof b !== "object" ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return ak.length===bk.length && ak.every((key,i)=>key===bk[i] && same(a[key],b[key]));
  }
  function keys(value, names) {
    need(value && typeof value==="object" && !Array.isArray(value) &&
      same(Object.keys(value).sort(),names.slice().sort()), "exact "+names[0]+" record fields");
  }
  function integer(value) {
    if (typeof value==="number") {
      need(Number.isSafeInteger(value) && value>=0 && !Object.is(value,-0),
        "nonnegative exact integer, never negative zero");
      return BigInt(value);
    }
    if (typeof value==="bigint") { need(value>=0n,"nonnegative exact bigint"); return value; }
    need(value && typeof value==="object" && !Array.isArray(value) &&
      same(Object.keys(value),["__exact_decimal_integer__"]) &&
      typeof value.__exact_decimal_integer__==="string" &&
      /^(0|[1-9][0-9]*)$/.test(value.__exact_decimal_integer__),
      "original exact-decimal integer marker");
    return BigInt(value.__exact_decimal_integer__);
  }
  function boundedInteger(value, maximum) {
    const n=integer(value);
    need(n<=BigInt(maximum),"bounded exact integer");
    return Number(n);
  }
  function bool(value) { need(typeof value==="boolean","original boolean"); return value; }
  function id(value) {
    keys(value, IDS);
    need(/^[0-9a-f]{40}$/.test(value.blob_sha) && /^[0-9a-f]{64}$/.test(value.sha256),
      "complete lowercase three identities");
    boundedInteger(value.bytes,65536);
    return value;
  }
  function validText(value, maximum) {
    need(typeof value==="string","frame text");
    for(let i=0;i<value.length;i++) {
      const c=value.charCodeAt(i);
      if(c>=0xd800&&c<=0xdbff) {
        const d=value.charCodeAt(++i);
        need(d>=0xdc00&&d<=0xdfff,"complete Unicode scalar");
      } else need(!(c>=0xdc00&&c<=0xdfff),"complete Unicode scalar");
    }
    need(H.utf8(value).length<=maximum,"original frame text UTF8 byte limit");
  }
  function pythonArgvBytes(argv) {
    need(Array.isArray(argv) && argv.length===13 &&
      argv.every(value=>typeof value==="string" && !value.includes("\0")),"original full13 argv");
    return JSON.stringify(argv).replace(/[\u007f-\uffff]/g,
      value=>"\\u"+value.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";
  }
  function canonicalRecord(value) {
    if (value===null || typeof value==="boolean") return JSON.stringify(value);
    if (typeof value==="string") return JSON.stringify(value).replace(/[\u007f-\uffff]/g,
      c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
    if (typeof value==="number" || typeof value==="bigint" ||
        (value && typeof value==="object" && !Array.isArray(value) &&
         same(Object.keys(value),["__exact_decimal_integer__"])))
      return integer(value).toString();
    if (Array.isArray(value)) return "["+value.map(canonicalRecord).join(",")+"]";
    need(value && typeof value==="object","plain original record value");
    return "{"+Object.keys(value).sort().map(key=>
      canonicalRecord(key)+":"+canonicalRecord(value[key])).join(",")+"}";
  }
  function inspect(raw, expected) {
    need(expected && typeof expected==="object","fixed diagnostic context");
    const result={
      schema:"heptatorch.own-main-thread-jsonl.readback.v1",
      role:expected.role, path:expected.path, availability:expected.availability,
      status:"INCOMPLETE", diagnostic_only:true, SOURCE_qualification:false,
      native_qualification:false,numerical_qualification:false,
      cannot_fail_or_qualify_underlying_SOURCE:true,
      sampling_delay_cause_known:false, runtime_hotspot_attribution_claimed:false,
      original_body_verified:false, original_identity:null, records:[],
      header:null,footer:null,observed_samples:[],issues:[],
      trailing_partial_record:null, original_raw_available_via_getWhole:false,
      physical_mode_and_nlink_source_contract_only:true,
      live_physical_file_reread:false,
      complete_observed_window_is_not_complete_runtime_trace:true
    };
    if(typeof raw!=="string") {
      result.issues.push({code:"NO_COMPLETE_UTF8_BODY",
        availability:expected.availability,
        descriptor_is_not_a_body:true,absence_does_not_prove_unexecuted:true});
      return result;
    }
    result.original_identity=H.identity(raw);
    result.original_body_verified=!!expected.identity && same(result.original_identity,expected.identity);
    result.original_raw_available_via_getWhole=true;
    let header=null,footer=null, beforeFooter=0, offset=0, stopped=false;
    const samples=[];
    function issue(code,message,extra={}) { result.issues.push({code,message,...extra}); }
    try {
      need(raw.length<=65536 && H.utf8(raw).length<=65536,"original65536B total bound");
      need(/^[\x00-\x7f]*$/.test(raw),"producer ensure_ascii JSONL bytes");
      need(result.original_body_verified,"whole source identity already established by complete transport");
      const lastLF=raw.lastIndexOf("\n"),complete=lastLF<0?"":raw.slice(0,lastLF+1);
      const partial=raw.slice(lastLF+1);
      if(partial.length) {
        result.trailing_partial_record={byte_offset:H.utf8(complete).length,
          identity:H.identity(partial),original_bytes_retained:true};
        issue("PARTIAL_FINAL_RECORD","original bytes are retained without JSON repair");
      }
      const lines=complete?complete.slice(0,-1).split("\n"):[];
      need(lines.length<=22,"one header, at most20 samples, one footer");
      for(let ordinal=0;ordinal<lines.length;ordinal++) {
        const line=lines[ordinal]+"\n",row={ordinal,byte_offset:offset,
          identity:H.identity(line),bytes:H.utf8(line).length};
        offset+=row.bytes;
        result.records.push(row);
        try {
          need(lines[ordinal].length>0,"no fabricated empty JSONL records");
          const parsed=codec.parseBody(lines[ordinal]),v=parsed.value;
          need(canonicalRecord(v)+"\n"===line,"complete original sorted ASCII integer JSONL encoding");
          row.kind=v && v.kind;row.value=v;
          row.unsafe_integer_lexemes=parsed.unsafe_integer_lexemes;
          if(ordinal===0) {
            keys(v,HEADER);need(v.kind==="header","header is first");
            need(row.bytes<=2048 && v.schema===SCHEMA && v.phase===expected.phase,
              "bounded exact header schema and phase");
            need(v.interval_seconds===30 && v.maximum_samples===20 &&
              v.first_scheduled_second===0 && v.last_scheduled_second===570 &&
              v.maximum_file_bytes===65536 && v.maximum_sample_bytes===3072 &&
              v.diagnostic_only===true && v.SOURCE_qualification===false,
              "original diagnostic-only header policy");
            need(integer(v.pid)>0n && integer(v.own_main_thread_ident)>0n,
              "positive exact process/main-thread identities");
            need(same(id(v.input_identity),expected.diagnostic_input_identity) &&
              v.original_batch_sha256===expected.original_batch.sha256 &&
              v.original_input_sha256===expected.original_input.sha256 &&
              /^[0-9a-f]{64}$/.test(v.original_argv_sha256),
              "whole fixed diagnostic input and untouched Batch authorities");
            header=v;
            if(expected.original_argv) {
              need(v.original_argv_sha256===H.identity(pythonArgvBytes(expected.original_argv)).sha256,
                "original thirteen argv bytes identity");
            }
            if(expected.runner_pid!==null && expected.runner_pid!==undefined)
              need(integer(v.pid)===integer(expected.runner_pid),"header agrees with whole original runner PID");
          } else if(v && v.kind==="sample") {
            need(header && !footer,"sample strictly between header and footer");
            keys(v,SAMPLE);
            need(row.bytes<=3072 && samples.length<20,"bounded complete sample record");
            const slot=boundedInteger(v.slot,19),
              observed=boundedInteger(v.observed_microseconds,599999999),
              scheduled=boundedInteger(v.scheduled_microseconds,570000000),
              late=boundedInteger(v.lateness_microseconds,599999999);
            need(slot===(observed-observed%30000000)/30000000 && scheduled===slot*30000000 &&
              late===observed-scheduled &&
              (!samples.length || slot>samples[samples.length-1].slot),
              "original monotonic schedule, exact lateness and no replayed slots");
            need(Array.isArray(v.frames) && v.frames.length<=64 &&
              v.frame_order==="current_to_callers","bounded own-main frame order");
            for(const frame of v.frames) {
              keys(frame,["filename","function","line"]);
              validText(frame.filename,240);validText(frame.function,80);
              integer(frame.line);
            }
            const available=bool(v.main_thread_available),text=bool(v.text_truncated),
              depth=bool(v.depth_limit_reached),record=bool(v.record_limit_reached),
              completeStack=bool(v.complete_stack);
            need((available || v.frames.length===0) &&
              (!available || v.frames.length>0 || record) &&
              completeStack===(available && !text && !depth && !record),
              "explicit incomplete stack/text/record state");
            samples.push(v);
          } else {
            keys(v,FOOTER);
            need(v.kind==="footer" && header && !footer && ordinal===lines.length-1,
              "one final footer after header/samples");
            need(row.bytes<=2048 && v.schema===SCHEMA,"bounded complete footer schema");
            need(["not_entered","entered","returned","SystemExit","exception"].includes(v.original_outcome_category),
              "original outcome category without invented exit code");
            const elapsed=boundedInteger(v.observed_microseconds,Number.MAX_SAFE_INTEGER);
            need(!samples.length || elapsed>=samples[samples.length-1].observed_microseconds,
              "footer follows every observed sample");
            const slots=samples.map(x=>x.slot),due=Math.min(20,Math.floor(elapsed/30000000)+1),
              missed=Array.from({length:due},(_,i)=>i).filter(x=>!slots.includes(x)),
              late=samples.filter(x=>x.lateness_microseconds>=1000000).map(x=>x.slot);
            need(same(v.slots,slots) && same(v.missed_slots,missed) && same(v.late_slots,late) &&
              boundedInteger(v.sample_count,20)===samples.length &&
              boundedInteger(v.file_bytes_before_footer,65536)===row.byte_offset,
              "exact complete record count, slots, missed/late lists and byte prefix");
            need(Array.isArray(v.reason_flags) && new Set(v.reason_flags).size===v.reason_flags.length &&
              same(v.reason_flags,REASONS.filter(x=>v.reason_flags.includes(x))),
              "ordered original reason flags");
            need(v.reason_flags.includes("scheduled_slots_unobserved")===(missed.length>0) &&
              v.reason_flags.includes("late_sample_observations")===(late.length>0) &&
              v.reason_flags.includes("stack_or_text_truncated")===samples.some(x=>!x.complete_stack),
              "observed reasons retain exact incomplete semantics");
            if(samples.length===20) need(v.reason_flags.includes("sampling_horizon_reached"),
              "all20 samples still reach the bounded horizon");
            if(v.reason_flags.includes("sampling_horizon_reached"))
              need(samples.length===20 || elapsed>=600000000,"actual bounded sampling horizon");
            need(v.status===(v.reason_flags.length?"INCOMPLETE_SAMPLES":"COMPLETE_OBSERVED_WINDOW_ONLY") &&
              v.diagnostic_only===true && v.SOURCE_qualification===false &&
              v.native_qualification===false && v.numerical_qualification===false &&
              v.sampling_delay_cause_known===false,"no diagnostic qualification or cause inference");
            footer=v;beforeFooter=row.byte_offset;
          }
          row.structurally_valid=true;
        } catch(error) {
          row.structurally_valid=false;row.error=String(error.message||error);
          issue("INVALID_COMPLETE_RECORD",row.error,{ordinal,byte_offset:row.byte_offset});
          stopped=true;break;
        }
      }
      if(!header) issue("NO_VALID_HEADER","no complete valid bound header");
      if(!footer) issue("NO_VALID_FOOTER","missing or invalid footer remains INCOMPLETE");
      if(footer && footer.reason_flags.length)
        issue("PRODUCER_REPORTED_INCOMPLETE","complete original footer reports incomplete observations",
          {reason_flags:footer.reason_flags});
      if(expected.context_verified!==true)
        issue("CONTEXT_NOT_COMPLETELY_OBSERVED","whole original context, wrapper argv and runner PID are required");
      if(!stopped && header && footer && !partial.length &&
         !footer.reason_flags.length && expected.context_verified===true && result.issues.length===0)
        result.status="COMPLETE_OBSERVED_WINDOW_ONLY";
    } catch(error) {issue("INVALID_DIAGNOSTIC_BODY",String(error.message||error));}
    result.header=header;result.footer=footer;result.observed_samples=samples;
    result.valid_observed_sample_count=samples.length;
    result.complete_record_count=result.records.filter(r=>r.structurally_valid).length;
    result.inspected_complete_line_prefix_bytes=offset;
    result.footer_prefix_bytes=footer?beforeFooter:null;
    result.record_metadata_is_derived_original_raw_is_not_reencoded=true;
    return result;
  }
  return Object.freeze({inspect});
}
