function runSavedTerminalStorageChecks(H, exact, createAdapter) {
  const A=createAdapter(H,exact),rows=[];let checks=0;
  function ok(v,label){checks++;if(!v)throw Error("storage-check: "+label);}
  function reject(f,label){let stopped=false;try{f();}catch(_){stopped=true;}ok(stopped,label);}
  const spec={run:1,job:2,head:"0".repeat(40),workflow_path:".github/workflows/synthetic-storage-only.yml",
    job_name:"storage-only",prefix:"synthetic/storage-only/capture/"};
  const absent={source_capture_path_state:"UNPUBLISHED_SOURCE_CAPTURE",expected_current_capture:null};
  function fixture(body,extraRaw="") {
    const terminalPin={path:spec.prefix+"complete-terminal.txt",...H.identity(body)};
    const cap={schema:"heptatorch.actual-completed-job.capture.v1",run:spec.run,job:spec.job,head:spec.head,
      workflow_path:spec.workflow_path,job_name:spec.job_name,run_attempt:1,prefix:spec.prefix,
      observed_run_status:"completed",status:"COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION",
      qualification_claimed:false,maximum_log_GETs:1,log_GET_count:1,
      note:{terminal:"a nested key is not the top-level member",text:'escaped "terminal": { text }'},
      terminal:{identity:H.identity(body),storage:"whole-file",pin:terminalPin},
      original_run_conclusion:"failure",original_job_conclusion:"failure",original_failure_steps:[]};
    let raw=JSON.stringify(cap,null,2)+"\n";
    if(extraRaw)raw=raw.slice(0,raw.lastIndexOf("}"))+","+extraRaw+"\n}\n";
    return {raw,pin:{path:spec.prefix+"capture.json",...H.identity(raw)},terminalPin,cap};
  }
  const strings=[
    ["empty",""],["ascii-below","a".repeat(399999)],["ascii-exact","a".repeat(400000)],
    ["ascii-over","a".repeat(400001)],["helper-whole-maximum","a".repeat(550000)],
    ["two-byte","é".repeat(200001)],["three-byte","中".repeat(133334)],
    ["astral-at-boundary","a".repeat(399999)+"😀z"],["astral-exact","😀".repeat(100001)],
    ["mixed-combining","a".repeat(399990)+"e\u0301👩‍💻中é\r\n"]
  ];
  for(const[label,raw]of strings){
    const parts=A.splitUTF8(raw);ok(parts.join("")===raw,label+" exact join");
    ok(parts.every(x=>H.identity(x).bytes<=400000),label+" bounded byte size");
    ok(parts.reduce((n,x)=>n+H.identity(x).bytes,0)===H.identity(raw).bytes,label+" full byte count");
    for(const p of parts)ok(!/[\uD800-\uDBFF]$/.test(p)&&!/^[\uDC00-\uDFFF]/.test(p),label+" no broken pair");
    rows.push({case:label,input_bytes:H.identity(raw).bytes,part_bytes:parts.map(x=>H.identity(x).bytes)});
  }
  reject(()=>A.splitUTF8("\ud800"),"unpaired high surrogate rejected");
  reject(()=>A.splitUTF8("\udc00"),"unpaired low surrogate rejected");
  const raw="a".repeat(399999)+"😀"+"é".repeat(25000);
  const f=fixture(raw,'"unsafe_integer":9007199254740993,"negative_zero":-0.0,"spelling":1e+0');
  const p=A.plan(f.raw,f.pin,raw,spec,absent);
  const newRaw=p.files.find(x=>x.pin.path===f.pin.path).raw;
  const parsed=exact.parseBody(newRaw).value;
  ok(newRaw.includes('"unsafe_integer":9007199254740993'),"unsafe integer lexeme untouched");
  ok(newRaw.includes('"negative_zero":-0.0'),"negative zero lexeme untouched");
  ok(newRaw.includes('"spelling":1e+0'),"number spelling untouched");
  ok(parsed.original_run_conclusion==="failure"&&parsed.original_job_conclusion==="failure",
     "failure and availability not upgraded");
  ok(p.original_capture_alias.path!==f.pin.path&&p.original_capture_alias.blob_sha===f.pin.blob_sha,
     "whole original capture distinct alias identity");
  ok(p.capture.path===f.pin.path&&p.capture.blob_sha!==f.pin.blob_sha,"explicit required-path new identity");
  ok(p.source_capture_path_replacement.before===null&&
     p.source_capture_path_replacement.remove_original_from_unpublished_payload===true,
     "unpublished original removal and absent-path lease explicit");
  const joined=p.terminal.parts.map(x=>p.files.find(f=>f.pin.path===x.pin.path).raw).join("");
  ok(joined===raw&&H.identity(joined).sha256===f.terminalPin.sha256,"all body bytes preserved");
  ok(!p.files.some(x=>x.pin.path===f.terminalPin.path),"original whole terminal never overwritten");
  ok(p.additional_log_GETs===0&&p.actual_reader_invocations===0&&p.refs_written===false,
     "pure plan has no capture/reader/ref action");
  const published=A.plan(f.raw,f.pin,raw,spec,{
    source_capture_path_state:"PUBLISHED_SOURCE_CAPTURE",expected_current_capture:f.pin});
  ok(published.source_capture_path_replacement.before===f.pin.blob_sha&&
     published.source_capture_path_replacement.remove_original_from_unpublished_payload===false,
     "published replacement explicitly leases original capture");
  reject(()=>A.plan(f.raw,f.pin,raw,spec,{source_capture_path_state:"PUBLISHED_SOURCE_CAPTURE",
    expected_current_capture:null}),"published path without exact before rejected");
  reject(()=>A.plan(f.raw,f.pin,raw,spec,{source_capture_path_state:"UNPUBLISHED_SOURCE_CAPTURE",
    expected_current_capture:f.pin}),"unpublished path with contradictory before rejected");
  reject(()=>A.plan(f.raw,f.pin,raw+"x",spec,absent),"terminal identity mismatch rejected");
  reject(()=>A.plan(f.raw+" ",f.pin,raw,spec,absent),"capture identity mismatch rejected");
  reject(()=>A.plan(f.raw,f.pin,raw,{...spec,job:3},absent),"different target rejected");
  function changed(change,body=raw) {
    const x=fixture(body);change(x.cap);x.raw=JSON.stringify(x.cap,null,2)+"\n";
    x.pin={path:spec.prefix+"capture.json",...H.identity(x.raw)};return x;
  }
  for(const[label,change]of [
    ["repeat GET",c=>c.log_GET_count=2],["run not completed",c=>c.observed_run_status="in_progress"],
    ["qualification",c=>c.qualification_claimed=true],["different schema",c=>c.schema="other"],
    ["already parts",c=>c.terminal.storage="complete-UTF8-parts"]
  ]){
    const x=changed(change);reject(()=>A.plan(x.raw,x.pin,raw,spec,absent),label+" rejected");
  }
  const empty=fixture("");reject(()=>A.plan(empty.raw,empty.pin,"",spec,absent),
    "empty successful terminal outside original helper domain rejected");
  const oversized=fixture("x".repeat(550001));
  reject(()=>A.plan(oversized.raw,oversized.pin,"x".repeat(550001),spec,absent),
    "above original whole-file threshold rejected");
  const reordered=fixture("small");
  const orderedRaw='{\n "terminal": '+JSON.stringify(reordered.cap.terminal)+',\n '+
    Object.entries(reordered.cap).filter(([k])=>k!=="terminal").map(([k,v])=>
      JSON.stringify(k)+" : "+JSON.stringify(v)).join(",\n ")+"\n}\r\n";
  const op={path:f.pin.path,...H.identity(orderedRaw)};
  const orderPlan=A.plan(orderedRaw,op,"small",spec,absent);
  const orderAfter=orderPlan.files.find(x=>x.pin.path===op.path).raw;
  ok(orderAfter.endsWith("\n}\r\n"),"original CRLF suffix preserved");
  ok(orderAfter.includes('"schema" : '),"nonterminal original formatting preserved");
  const large=fixture("small",'"large_metadata":'+JSON.stringify("z".repeat(350000)));
  const largePlan=A.plan(large.raw,large.pin,"small",spec,absent);
  ok(largePlan.derivation.storage==="complete-UTF8-parts","large derived metadata uses physical parts");
  const dr=largePlan.derivation.parts.map(r=>largePlan.files.find(x=>x.pin.path===r.pin.path).raw).join("");
  ok(H.identity(dr).blob_sha===largePlan.derivation.identity.blob_sha,"large derivation whole identity");
  ok(largePlan.derivation.parts.every(x=>x.pin.bytes<=400000),"large derivation bounded parts");
  const duplicate=f.raw.replace('"run": 1,','"run": 1,\n "run": 1,');
  reject(()=>A.plan(duplicate,{path:f.pin.path,...H.identity(duplicate)},raw,spec,absent),
    "strict duplicate capture key rejection retained");
  return {schema:"heptatorch.saved-terminal-storage.synthetic-js-checks.v1",
    status:"PASS_FINITE_PURE_STORAGE_CHECKS",assertions:checks,unicode_cases:rows,
    successful_plan_examples:4,async_adapter_calls:0,actual_capture_reads:0,log_GETs:0,
    original_reader_or_entry_calls:0,Python_or_NATIVE_calls:0,refs_written:false,
    qualification_promoted:false,actual_workflow_or_storage_fit_claimed:false};
}
