function checkMainThreadJSONLMetadata(H, inspect, authority) {
  "use strict";
  const findings=[];let assertions=0;
  function need(ok,message){assertions++;if(!ok)throw Error(message);}
  const clone=v=>JSON.parse(JSON.stringify(v));
  function encode(v) {
    if(typeof v==="bigint")return v.toString();
    if(v===null||typeof v!=="object")return JSON.stringify(v).replace(/[\u007f-\uffff]/g,
      c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
    if(Array.isArray(v))return"["+v.map(encode).join(",")+"]";
    return"{"+Object.keys(v).sort().map(k=>encode(k)+":"+encode(v[k])).join(",")+"}";
  }
  const schema="heptatorch.fixed-source-batch.own-main-thread-diagnostic.v1";
  const repository="/TEST_ONLY/repository",output="/TEST_ONLY/build";
  const argv=[repository+"/"+authority.original_batch.path,"--repository",repository,
    "--input",repository+"/"+authority.original_input.path,"--input-sha256",authority.original_input.sha256,
    "--scope",output,"--output",output+"/source-cascade","--mode","run"];
  const inputID=Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,authority.input[k]]));
  const header={kind:"header",schema,phase:"source-batch",pid:123,
    own_main_thread_ident:10001,input_identity:inputID,
    original_batch_sha256:authority.original_batch.sha256,
    original_input_sha256:authority.original_input.sha256,
    original_argv_sha256:H.identity(encode(argv)+"\n").sha256,
    interval_seconds:30,maximum_samples:20,first_scheduled_second:0,last_scheduled_second:570,
    maximum_file_bytes:65536,maximum_sample_bytes:3072,diagnostic_only:true,SOURCE_qualification:false};
  function sample(slot=0, observed=1000) {
    return {kind:"sample",slot,scheduled_microseconds:slot*30000000,
      observed_microseconds:observed,lateness_microseconds:observed-slot*30000000,
      main_thread_available:true,frames:[{filename:"/TEST_ONLY/source.py",function:"test_only",line:1}],
      frame_order:"current_to_callers",text_truncated:false,depth_limit_reached:false,
      record_limit_reached:false,complete_stack:true};
  }
  function body(h=header, samples=[sample()], elapsed=10000, reasons=[], withFooter=true) {
    const prefix=[h,...samples].map(v=>encode(v)+"\n").join("");
    if(!withFooter)return prefix;
    const slots=samples.map(v=>v.slot),due=Math.min(20,Math.floor(elapsed/30000000)+1),
      missed=Array.from({length:due},(_,i)=>i).filter(x=>!slots.includes(x)),
      late=samples.filter(v=>v.lateness_microseconds>=1000000).map(v=>v.slot);
    const footer={kind:"footer",schema,status:reasons.length?"INCOMPLETE_SAMPLES":"COMPLETE_OBSERVED_WINDOW_ONLY",
      reason_flags:reasons,original_outcome_category:"SystemExit",observed_microseconds:elapsed,
      slots,missed_slots:missed,late_slots:late,sample_count:samples.length,
      file_bytes_before_footer:H.utf8(prefix).length,
      diagnostic_only:true,SOURCE_qualification:false,native_qualification:false,
      numerical_qualification:false,sampling_delay_cause_known:false};
    return prefix+encode(footer)+"\n";
  }
  function check(name, raw, status, modify=()=>{}, extra=()=>{}) {
    const expected={role:"TEST_ONLY-sidecar",path:"TEST_ONLY/main-thread-samples.jsonl",
      phase:"source-batch",availability:"WHOLE_UTF8",
      identity:raw===null?null:H.identity(raw),diagnostic_input_identity:inputID,
      original_batch:authority.original_batch,original_input:authority.original_input,
      original_argv:argv,runner_pid:123,context_verified:true};
    modify(expected);
    const value=inspect(raw,expected);
    need(value.status===status,name+" expected status");
    need(value.SOURCE_qualification===false && value.native_qualification===false &&
      value.numerical_qualification===false && value.sampling_delay_cause_known===false,
      name+" never qualification/cause");
    need(value.cannot_fail_or_qualify_underlying_SOURCE===true,name+" independent optional domain");
    if(raw!==null)need(value.original_identity.sha256===H.identity(raw).sha256,name+" whole raw identity");
    extra(value);
    findings.push({name,status:value.status,issues:value.issues.map(r=>r.code)});
  }
  const good=body();
  check("one_complete_observed_window",good,"COMPLETE_OBSERVED_WINDOW_ONLY");
  check("exact_I64_main_ident",body({...header,own_main_thread_ident:9223372036854775807n}),
    "COMPLETE_OBSERVED_WINDOW_ONLY",()=>{},v=>
      need(v.header.own_main_thread_ident.__exact_decimal_integer__==="9223372036854775807","I64 exact marker"));
  check("empty_original_utf8","", "INCOMPLETE",()=>{},v=>
    need(v.original_body_verified && v.original_raw_available_via_getWhole,"empty raw not lost"));
  check("missing_footer",body(header,[sample()],10000,[],false),"INCOMPLETE");
  check("partial_footer",good.slice(0,-12),"INCOMPLETE",()=>{},v=>
    need(!!v.trailing_partial_record,"partial original suffix retained"));
  check("late_observation",body(header,[sample(0,1000000)],1000100,["late_sample_observations"]),"INCOMPLETE");
  check("missed_slot",body(header,[sample(1,30000000)],31000000,["scheduled_slots_unobserved"]),"INCOMPLETE");
  check("explicit_stack_truncation",body(header,[{...sample(),text_truncated:true,complete_stack:false}],
    10000,["stack_or_text_truncated"]),"INCOMPLETE");
  check("main_thread_unavailable",body(header,[{...sample(),main_thread_available:false,frames:[],complete_stack:false}],
    10000,["stack_or_text_truncated"]),"INCOMPLETE");
  const twenty=Array.from({length:20},(_,n)=>sample(n,n*30000000));
  check("twenty_samples_reach_horizon",body(header,twenty,570000000,["sampling_horizon_reached"]),"INCOMPLETE");
  check("twenty_without_footer",body(header,twenty,570000000,[],false),"INCOMPLETE");
  check("incorrect_footer_byte_prefix",good.replace(/"file_bytes_before_footer":[0-9]+/,'"file_bytes_before_footer":0'),"INCOMPLETE");
  check("wrong_runner_PID",good,"INCOMPLETE",e=>e.runner_pid=124);
  check("wrong_original_argv",good,"INCOMPLETE",e=>{e.original_argv=e.original_argv.slice();e.original_argv[12]="read";});
  check("unobserved_context",good,"INCOMPLETE",e=>e.context_verified=false);
  check("wrong_phase",good,"INCOMPLETE",e=>e.phase="source-batch-read");
  check("wrong_body_identity",good,"INCOMPLETE",e=>e.identity={...e.identity,bytes:e.identity.bytes+1},v=>
    need(v.original_body_verified===false,"wrong identity not upgraded"));
  check("negative_zero_record",good.replace('"pid":123','"pid":-0'),"INCOMPLETE");
  check("bad_complete_JSON_line",body(header,[sample()],10000,[],false)+"{broken}\n","INCOMPLETE");
  check("unexpected_complete_record_key",body({...header,unexpected:true}),"INCOMPLETE");
  check("literal_nonASCII_body",good.replace("/TEST_ONLY/source.py","/TEST_ONLY/é.py"),"INCOMPLETE");
  check("too_large_original_body"," ".repeat(65537),"INCOMPLETE");
  check("index_only_no_body",null,"INCOMPLETE",e=>e.availability="INDEX_ONLY",v=>
    need(v.original_body_verified===false && v.observed_samples.length===0,"no descriptor reconstruction"));
  check("missing_no_body",null,"INCOMPLETE",e=>e.availability="MISSING");
  check("binary_not_invented_UTF8",null,"INCOMPLETE",e=>e.availability="WHOLE_BINARY");
  return {schema:"heptatorch.main-thread-jsonl.synthetic-metadata-checks.v1",
    status:"PASS_BOUNDED_SYNTHETIC_METADATA_CHECKS_ONLY",assertions,cases:findings,
    source_wrapper_calls:0,Python_calls:0,actual_capture_reads:0,actual_readback_calls:0,
    SOURCE_qualification:false,native_qualification:false,numerical_qualification:false};
}
