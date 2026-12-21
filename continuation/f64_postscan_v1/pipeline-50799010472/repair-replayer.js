function createSourceReportBudgetReplay(U) {
  "use strict";
  const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  let state=null;
  async function run(fixed,readSource,capture) {
    state={phase:"READING_COMPLETE_FIXED_SOURCE",reads:[],checks:[],complete_original_return_raw:null,error:null};
    function need(ok,label){if(!ok)throw Error("receipt repair replay: "+label);state.checks.push({label,passed:true});}
    async function read(pin,label){
      const row={ordinal:state.reads.length,label,pin,status:"PENDING"};
      state.reads.push(row);
      const raw=await readSource(pin);
      need(typeof raw==="string"&&same(U.identity(raw),pin),"whole identity "+label);
      row.status="COMPLETE";
      return raw;
    }
    try {
      need(fixed.schema==="heptatorch.training3963.report-budget-replay-input.v1","one fixed replay schema");
      const program=await read(fixed.generator,"generator");
      const inputRaw=await read(fixed.input,"input");const input=JSON.parse(inputRaw);
      const expectedRaw=await read(fixed.expected_return,"complete expected generated return");
      need(input.base_commit==="88c097302d19e732bf8ed74d58f12e344fd3a7d7"
        &&input.complete_ordered_before.length===8&&fixed.after.length===8,"exact failed publication and8path scope");
      const before={},pins={};
      for(const pin of input.complete_ordered_before){before[pin.path]=await read(pin,"before "+pin.path);pins[pin.path]=pin;}
      const derive=new Function(program+";return deriveSourceReportBudgetRepair;")();
      const returned=derive(U,before,pins);
      const returnedRaw=JSON.stringify(returned,null,2)+"\n";
      state.complete_original_return_raw=returnedRaw;
      state.phase="COMPLETE_ORIGINAL_RETURN_CAPTURED_BEFORE_EQUALITY";
      await capture({phase:state.phase,complete_original_return_raw:returnedRaw,identity:U.identity(returnedRaw)});
      need(returnedRaw===expectedRaw,"entire original SOURCE return byte-equals frozen expected");
      need(returned.checks===210&&returned.rows.length===8&&returned.actual_CPython_controls===false
        &&returned.actual_native===false&&returned.actual_Torch===false,"210 SOURCE derivation checks; no execution claim");
      const affected=new Set();
      for(let i=0;i<fixed.after.length;i++){
        const pin=fixed.after[i],row=returned.rows[i];
        need(pin.path===row.path&&!affected.has(pin.path),"unique exact after order "+i);affected.add(pin.path);
        const raw=await read(pin,"after "+pin.path);
        need(raw===row.after.complete_utf8,"whole generated and physical after equal "+pin.path);
      }
      const publicRaw=await read(input.unchanged_public_contract,"unchanged public contract");
      const publicC=JSON.parse(publicRaw);
      need(Object.keys(publicC.production_files).length===56
        &&![...affected].some(path=>JSON.stringify(publicC).includes(path)),
        "unchanged56 public production bindings do not contain any of8transport paths");
      const manifestRaw=await read(input.public_derivation_manifest,"unchanged public derivation index");
      const m=JSON.parse(manifestRaw);
      let total=0,parts=[];
      for(let i=0;i<m.parts.length;i++){
        const p=m.parts[i];need(p.ordinal===i&&p.offset===total&&p.bytes<=600000,"ordered complete historical derivation piece "+i);
        const raw=await read(p,"unchanged public derivation part "+i);parts.push(raw);total+=p.bytes;
      }
      const ledgerRaw=parts.join("");need(same(U.identity(ledgerRaw),m.whole),"whole historical derivation identity");
      const ledger=JSON.parse(ledgerRaw);
      need(!ledger.rows.some(r=>affected.has(r.path))&&!ledger.unchanged_complete_files.some(r=>affected.has(r.path)),
        "all complete public historical current rows disjoint from8transport modifications");

      const actual={};
      for(const row of fixed.actual_evidence)actual[row.role]=await read(row,"actual saved "+row.role);
      function sdk(role){
        const value=JSON.parse(actual[role]);
        need(value.isError===false&&typeof value.structuredContent?.content==="string","complete successful original SDK envelope "+role);
        return value.structuredContent.content;
      }
      const run=JSON.parse(sdk("run")),jobs=JSON.parse(sdk("jobs")),artifacts=JSON.parse(sdk("artifacts"));
      need(run.id===50799010472&&run.run_attempt===1&&run.head_sha===input.base_commit
        &&run.status==="completed"&&run.conclusion==="failure","actual failed run tuple");
      need(jobs.total_count===4&&jobs.jobs.length===4,"all4 official jobs page complete");
      const expectedJobs=[
        [156768031267,"source","success"],
        [156780105432,"Preserve complete SOURCE reports as immutable blobs","failure"],
        [156798044438,"Admit complete unified3963 SOURCE from this run","skipped"],
        [156798045034,"native","skipped"]
      ];
      for(const [id,name,outcome]of expectedJobs){
        const matches=jobs.jobs.filter(j=>j.id===id);
        need(matches.length===1&&matches[0].name===name&&matches[0].status==="completed"
          &&matches[0].conclusion===outcome&&matches[0].head_sha===input.base_commit,"actual exact job "+name);
        if(outcome==="skipped")need(matches[0].steps.length===0,"no runner steps for skipped "+name);
      }
      need(sdk("source_sdk")===actual.source_log&&sdk("receipt_sdk")===actual.receipt_log,"both entire logs equal their original SDK decoded return");
      need(actual.source_log.includes("PASS_COMPLETE_UNIFIED3963_PUBLIC_SOURCE_INTERFACE_ONLY")
        &&actual.source_log.includes("PASS_COMPLETE3963_NATIVE_SOURCE_PREPARATION_ONLY"),
        "actual SOURCE logs retain both completed producer statuses");
      need(actual.receipt_log.includes("PASS_SOURCE_EXPORT_OFFLINE_CONTROLS_ONLY 188")
        &&actual.receipt_log.includes("Artifact download completed successfully."),
        "actual original188 controls and artifact download succeeded");
      const marker="HEPTA_SOURCE_RECEIPT_TERMINAL ";
      const lines=actual.receipt_log.split("\n").filter(l=>l.includes(marker));
      need(lines.length===1,"one complete actual exporter terminal in original log");
      const logged=JSON.parse(lines[0].slice(lines[0].indexOf(marker)+marker.length).replace(/\r$/,""));
      const terminal=JSON.parse(actual.terminal);
      const reconstruction={...logged};delete reconstruction.local_terminal_file;
      need(JSON.stringify(reconstruction)===JSON.stringify(terminal)
        &&same(U.identity(actual.terminal),logged.local_terminal_file.expected_identity)
        &&logged.local_terminal_file.complete_write_readback===true,
        "full reconstructed terminal exactly equals logged file identity; no ZIP-member claim");
      need(terminal.error_code==="WHOLE_FILE_LIMIT"&&terminal.error_type==="ReceiptError"
        &&terminal.status==="FAIL_SOURCE_RECEIPT_EXPORT"&&terminal.journal_events===0
        &&terminal.primary_io_failure===null&&terminal.last_io_outcome===null
        &&terminal.qualification_granted===false&&terminal.refs_written===false,
        "exact original local bound failure before any journaled Git IO");
      need(artifacts.total_count===2&&artifacts.artifacts.length===2,"complete2artifact population");
      for(const [id,bytes,digest]of[
        [17438642137,8816758,"a4962257d48112e16fcd08ae82b28ada3857dba205a61254a27cbb88a0fabe19"],
        [17439697905,4197,"3bd06a26704b208985e1b605a13ed0af302b1f0586d711d650d112816b294ac0"]]){
        const row=artifacts.artifacts.find(a=>a.id===id);
        need(row&&row.size_in_bytes===bytes&&row.digest==="sha256:"+digest,"exact original artifact tuple "+id);
      }
      const exporter=returned.rows.find(r=>r.path.endsWith("/receipts/export.py"));
      need(exporter.before.complete_utf8.split('"WHOLE_FILE_LIMIT"').length===2
        &&exporter.before.complete_utf8.indexOf("snap = snapshot(source)") <
          exporter.before.complete_utf8.indexOf("terminal = export_snapshot"),
        "single original WHOLE_FILE_LIMIT predicate is reached during local snapshot before export");
      const c=returned.rows.find(r=>r.path.endsWith("/activation/common.py"));
      const originalActive=c.before.complete_utf8.slice(c.before.complete_utf8.indexOf("def active_contract("));
      need(c.after.complete_utf8.endsWith(originalActive),"complete original native activation and inverse unmodified");
      state.phase="PASS_FINITE_SOURCE_REPLAY_WITH_ORIGINAL_ACTUAL_FAILURE_PRESERVED";
      return {schema:"heptatorch.training3963.report-budget-fresh-source-replay.v1",status:state.phase,
        complete_original_generated_return:returned,original_generated_return_identity:U.identity(returnedRaw),
        whole_byte_equality:true,complete_read_roster:state.reads,complete_replay_checks:state.checks,
        replay_checks:state.checks.length,whole_reads:state.reads.length,
        whole_read_bytes:state.reads.reduce((n,r)=>n+r.pin.bytes,0),
        actual_failure_preserved:{run:run.id,head:run.head_sha,jobs:expectedJobs,
          source_job:"success",receipt_job:"failure",native_job:"skipped",
          terminal_identity:U.identity(actual.terminal),error_code:"WHOLE_FILE_LIMIT",
          exact_oversized_member_name:null,exact_oversized_member_bytes:null},
        actual_CPython_repair_controls_executed:false,actual_native:false,actual_Torch:false,
        original_actual_source_success_transferred_to_repair:false,refs_written:false};
    } catch(error) {
      state.phase="SOURCE_REPLAY_FAILED";
      state.error={name:error?.name??null,message:error?.message??String(error),stack:error?.stack??null};
      try {await capture({phase:state.phase,complete_failure:state});}
      catch(secondary){state.capture_secondary={name:secondary?.name??null,message:secondary?.message??String(secondary),stack:secondary?.stack??null};}
      throw error;
    }
  }
  return {run,snapshot:()=>state};
}
