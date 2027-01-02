function(){
const C=eval(load("source:codec:raw")),Z=eval(load("r70:codec:strict-zip-v2-raw")),canon=eval("("+load("r70:canonical-JSON-function")+")"),typedDiff=eval("("+load("r71:typed-original-differences-function")+")");
const need=(v,m)=>{if(!v)throw Error(m);},eq=(a,b)=>canon(a)===canon(b),typed=s=>JSON.parse(s,(k,v,c)=>typeof v==="number"?{__json_number__:c.source}:v);
const car=JSON.parse(load("r75:clone3714-complete-zip-carrier").raw),idx=JSON.parse(load("r75:clone3714-complete-index").raw),archive=C.b64(car.complete_base64),members=new Map();
need(eq(C.pin(archive),car.archive),"whole archive identity");Z.zip(archive,{ZIP_members:325,expanded_bytes:14033119},(name,bytes,row)=>{need(!members.has(name),"unique archive member");members.set(name,{bytes,pin:row.content,mode:row.mode});});
need(idx.member_count===325&&idx.decoded_bytes===14033119&&idx.members.length===325,"325 original files");
for(const x of idx.members){const m=members.get(x.path);need(m&&eq(m.pin,x.content)&&(m.mode&4095)===Number(x.mode),"full original pin/mode "+x.path);}
const raw=p=>{need(members.has(p),"required original "+p);return C.string(members.get(p).bytes);};
const reportRaw=raw("run-v1/result/REPORT.json"),report=JSON.parse(reportRaw),rt=typed(reportRaw),termRaw=raw("run-v1/process/TERMINAL.json"),term=JSON.parse(termRaw);
need(reportRaw===load("r75:clone3714-report").raw&&termRaw===load("r75:clone3714-terminal").raw,"exact original report/terminal");
need(C.pin(C.bytes(raw("REQUEST.json"))).git_blob_sha==="f0454cac92847e98bd5d629e8a7d2ae8f6bbf7c8","actual final request");
need(report.status==="FAIL_COMPLETE_CLONE_COHORT"&&report.completed_cases===44&&report.passed_cases===32&&report.completed_stages===132,"actual finite result preserved");
need(rt.input_bindings_before.length===346&&typedDiff(rt.input_bindings_before,rt.input_bindings_after).length===0,"all346 physical input identities");
const stageReview=eval("("+load("r75:clone3714-typed-review-function")+")")();need(stageReview.differences.length===12,"exact previously established typed observations");
need(term.exit_code===1&&term.stdout_EOF&&term.stderr_EOF&&term.cleanup_complete&&term.all_owned_process_identities_gone&&!term.timed_out&&term.retry_count===0&&report.final_children.length===0,"original application cleanup");
need(term.whole_request_after_equal&&term.whole_worker_after_equal&&term.whole_supervisor_after_equal&&term.whole_controls_after_equal,"fixed controls unchanged");
const u64=(b,o)=>{need(o+8<=b.length,"u64 boundary");return new DataView(b.buffer,b.byteOffset,b.byteLength).getBigUint64(o,true);},small=(b,o)=>{const n=u64(b,o);need(n<=BigInt(Number.MAX_SAFE_INTEGER),"bounded number");return Number(n);},ascii=b=>String.fromCharCode(...b);
const frames=(b,magic)=>{const out=[];let at=0;while(at<b.length){need(at+16<=b.length&&ascii(b.subarray(at,at+8))===magic,"outer frame magic");const n=small(b,at+8);need(n>=32&&at+16+n<=b.length,"outer frame length");out.push({whole:b.subarray(at,at+16+n),body:b.subarray(at+16,at+16+n)});at+=16+n;}need(at===b.length,"full outer EOF");return out;};
const rows=[];let total=0,queries=0,copies=0,audits=0,backwards=0,rankErrors=0;
for(let i=0;i<44;i++){
 const row=report.cases[i],pre="run-v1/result/case-"+String(i+1).padStart(3,"0");
 need(row.case===i+1&&row.stages.length===3&&row.finish_ok,"all original cases finished");
 need(typedDiff(rt.cases[i],typed(raw(pre+".RESULT.json"))).length===0,"whole original case report");
 for(const [n,p]of Object.entries(row.complete_saved_files)){const m=members.get(pre+"/"+n);need(m&&eq(m.pin,p),"whole case file "+n);}
 const qs=frames(members.get(pre+"/requests.frames.bin").bytes,"HTOWNR01"),rs=frames(members.get(pre+"/responses.frames.bin").bytes,"HTOWNS01"),events=raw(pre+"/frames.jsonl").trimEnd().split("\n").map(JSON.parse),copy=[],query=[],audit=[],backs=[],errors=[],opcodes={};
 need(qs.length===rs.length&&rs.length===events.length&&qs.length===row.wire.frames,"complete original frame count");
 for(let j=0;j<qs.length;j++){
  const q=qs[j].body,r=rs[j].body,e=events[j],count=small(q,8),rcount=small(r,16),status=small(r,24),frame=j+1;
  need(e.frame===frame&&eq(e.request,{bytes:qs[j].whole.length,sha256:C.sha256(qs[j].whole)})&&eq(e.response,{bytes:rs[j].whole.length,sha256:C.sha256(rs[j].whole)})&&e.status===status,"exact full frame event");
  need(["HTORCH03","HTINSP01","HTSTOR01","HTOPT066","HTOPT067"].includes(ascii(q.subarray(0,8)))&&small(q,16)===q.length&&q.length>=32+64*count,"request command envelope");
  need(ascii(r.subarray(0,8))==="HTORSP03"&&small(r,8)===3,"response header");
  const commands=Array.from({length:count},(_,n)=>Array.from({length:8},(_,w)=>u64(q,32+64*n+8*w)));
  for(const w of commands)opcodes[String(w[0])]=(opcodes[String(w[0])]||0)+1;
  need(row.wire.statuses[j]===status,"original status vector");
  if(status){
   need(count===1&&rcount===0&&r.length===32&&status===1&&commands[0][0]===143n,"only ordinary clone rank refusals");
   const w=commands[0],interval=row.layout_intervals.filter(x=>x.before<frame&&frame<=x.after);
   need(interval.length===1&&interval[0].kind==="clone"&&interval[0].exception?.type==="RuntimeError"&&((w[2]===2n&&row.spec.shape.length!==4)||(w[2]===3n&&row.spec.shape.length!==5)),"exact expected format rank");
   const x={frame,words:w.map(String),status,value:null};copy.push(x);errors.push(x);continue;
  }
  need(rcount===count,"successful response cardinality");let at=32;
  for(const w of commands){
   need(at+32<=r.length,"reply header boundary");const op=small(r,at),error=small(r,at+8),value=u64(r,at+16),n=small(r,at+24);at+=32;
   need(BigInt(op)===w[0]&&error===0&&at+n<=r.length,"reply association and payload boundary");at+=n;need(op!==18&&op!==145,"explicit clone commands only");
   if(op===53){need(value===1n&&n===0,"public53 success");audit.push(frame);}
   if(op===144){need((value===0n||value===1n)&&n===0,"boolean format query");query.push({frame,words:w.map(String),value:String(value)});}
   if(op===143){need(n===0&&value>0n,"clone handle");copy.push({frame,words:w.map(String),status:0,value:String(value)});}
   if(op===57||op===58){const saved=row.wire.actual_backwards.filter(x=>x.frame===frame&&x.words[0]===op);need(saved.length===1&&eq(saved[0].words.map(String),w.map(String))&&String(saved[0].value)===String(value)&&eq(saved[0].payload,C.pin(r.subarray(at-n,at))),"exact backward result and whole payload");need(op===57?(value===1n&&n===0):(value===0n&&n===32),"backward and grad have distinct response contracts");backs.push({frame,words:w.map(String)});}
  }
  need(at===r.length,"reply exact EOF");
 }

 need(eq(opcodes,row.wire.opcodes),"all original opcodes");
 need(query.length===4&&copy.length===6&&row.layout_intervals.length===10,"all ten layout operations");
 for(const x of row.layout_intervals){
  const qu=query.filter(y=>x.before<y.frame&&y.frame<=x.after),co=copy.filter(y=>x.before<y.frame&&y.frame<=x.after),cmd=op=>[String(op),String(x.input_handle),String(x.format_code),"0","0","0","0","0"];
  if(x.kind==="query")need(qu.length===1&&co.length===0&&eq(qu[0].words,cmd(144))&&Boolean(Number(qu[0].value))===x.boolean,"exact layout query");
  else {need(co.length===1&&qu.length===0&&eq(co[0].words,cmd(143)),"exact clone request");if(co[0].status===0)need(!x.exception&&!x.identity&&co[0].value===String(x.output_handle)&&co[0].value!==String(x.input_handle),"fresh clone handle");else need(x.exception?.type==="RuntimeError"&&x.output_handle===null,"expected clone error");}
 }
 need(audit.length===3&&row.public53.length===3,"three original audits");for(let j=0;j<3;j++)need(row.public53[j].before<audit[j]&&audit[j]<=row.public53[j].after&&row.public53[j].actual_frame===audit[j],"audit exact interval");
 need(row.argument_intervals.length===4&&row.argument_intervals.every(x=>x.before===x.after&&x.exception?.type==="TypeError"),"argument errors before native calls");
 need(backs.length===Number(row.backward_executed),"backward command count");if(backs.length)need(backs[0].words[1]===String(row.output_handle)&&backs[0].words[2]===String(row.seed_handle),"backward exact output/seed");
 const t=JSON.parse(raw(pre+"/transport.json"));
 need(t.binary_before.bytes===16551936&&t.binary_before.sha256==="5274628800727e6c8fb315c0f9cb3abbd8faa3a7a51fe9fd7ffeeb59cada930c"&&eq(t.binary_before,t.binary_after),"actual3714 whole image before/after");
 need(t.automatic_request_retry===false&&t.attempted_frames===t.completed_frames&&t.completed_frames===qs.length&&t.process_stopped&&t.exit_code===0&&t.clean_eof,"all44 native sessions cleanly finished");
 need(members.get(pre+"/stderr.bin").bytes.length===0&&members.get(pre+"/stdout-after-responses.bin").bytes.length===0,"no trailing native bytes");
 need(row.terminal.exit_code===0&&row.terminal.child_reaped&&row.terminal.pid_absent&&row.terminal.process_group_absent&&row.terminal.direct_children_unchanged,"native process cleanup");
 total+=qs.length;queries+=query.length;copies+=copy.length;audits+=audit.length;backwards+=backs.length;rankErrors+=errors.length;
 rows.push({case:row.case,status:row.status,complete_stages:3,raw_frame_pairs:qs.length,clone_commands:copy.length,format_queries:query.length,successful_public53:audit.length,backward_calls:backs.length,expected_rank_errors:errors.length,native_exit_code:0,clean_native_EOF:true});
}
need(total===15364&&queries===176&&copies===264&&audits===132&&backwards===24,"all original wire counts");
need(report.frames===total&&report.actual_clone_copies===copies&&report.actual_format_queries===queries&&report.actual_public53===audits&&report.actual_backwards===backwards&&report.actual_expected_format_refusals===rankErrors,"whole report aggregates");
return {schema:"heptatorch.root.clone3714.complete325-originals-and15364frames.v1",status:"PASS_ORIGINAL_CUSTODY_AND_EXACT_DIFFERENCE_LOCALIZATION_APPLICATION_FAIL",application_job:"1a2d7b4f4d8-2493-2ef1",original_report:load("r75:clone3714-report").pin,original_terminal:load("r75:clone3714-terminal").pin,archive:car.archive,archive_index:load("r75:clone3714-complete-index").pin,whole_original_files:325,decoded_bytes:14033119,all_member_hashes_modes_CRC_and_EOF:true,original_input_files:346,cases:44,passed_cases:32,complete_observed_stages:132,typed_differences:stageReview.differences,all_raw_frame_pairs:total,actual_queries:queries,actual_clone_commands:copies,successful_public53:audits,backward_calls:backwards,ordinary_rank_errors:rankErrors,unexpected_protocol_refusals:0,all44_native_sessions_clean:true,case_results:rows,terminal:{exit_code:term.exit_code,dual_EOF:true,cleanup_complete:true,CPU_seconds:term.actual_child_CPU_seconds,wall_seconds:term.elapsed_seconds},native_or_reference_rerun:false,full_rewrite_complete:false};
}