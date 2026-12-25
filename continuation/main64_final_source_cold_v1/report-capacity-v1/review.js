return async function reviewReportCapacity(IO,H,config) {
  const checks=[],whole=[],raws={},definitions={};
  function need(ok,label){if(!ok)throw Error("static report capacity: "+label);checks.push(label);}
  function same(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
  function verified(raw,pin,label){const got=H.identity(raw);for(const key of ["blob_sha","bytes","sha256"])same(got[key],pin[key],label+" "+key);return got;}
  function defs(raw){const lines=raw.split("\n"),out={};for(let i=0;i<lines.length;i++){const m=/^(?:def|class) ([A-Za-z_]\w*)[(:]/.exec(lines[i]);if(!m)continue;let j=i+1;while(j<lines.length&&(!lines[j]||/^\s/.test(lines[j])))j++;out[m[1]]=lines.slice(i,j).join("\n").replace(/\n+$/,"")+"\n";i=j-1;}return out;}
  const ar=await IO.read(config.analysis);verified(ar,config.analysis,"analysis");
  const a=JSON.parse(ar);
  const rows=Object.entries(a.sources);
  const results=await Promise.allSettled(rows.map(async([role,pin])=>({role,pin,raw:await IO.read(pin)})));
  for(let i=0;i<rows.length;i++){
    need(results[i].status==="fulfilled","complete selected read "+rows[i][0]);
    const {role,pin,raw}=results[i].value;verified(raw,pin,role);
    raws[role]=raw;whole.push({role,...pin});
    if(role!=="W"&&role!=="gzip_decoder")definitions[role]=defs(raw);
  }
  const evidence={};
  function fn(role,name){const text=definitions[role][name];need(typeof text==="string"&&text.endsWith("\n"),role+" complete definition "+name);evidence[role+"."+name]=H.identity(text);return text;}
  function has(role,name,text,label){need(fn(role,name).includes(text),label||role+"."+name+" retained "+text);}
  function not(role,name,text,label){need(!fn(role,name).includes(text),label);}
  const Pput=fn("P","put"),Prpt=fn("P","put_report"),Pcust=fn("P","Custody");
  same(Pput,a.complete_original_definitions.P_put,"complete original P.put body");
  same(Prpt,a.complete_original_definitions.P_put_report,"complete original P.put_report body");
  same(Pcust,a.complete_original_definitions.P_Custody,"complete original Custody class including read and stable");
  need(Pput.includes('check.read(path, identity(raw))'),"P.put does not pass a larger explicit cap");
  need(Pcust.includes('def read(self, path, expected=None, limit=32 << 20):'),"Custody default32MiB");
  need(Pcust.includes('0 <= before.st_size <= limit'),"complete pre-read size gate");
  need(Pcust.includes('stream.read(limit + 1)'),"bounded whole read");
  need(Pcust.includes('max(32 << 20, fact["identity"]["bytes"])'),"stable does not change the original successful writeback requirement");
  need(Prpt.includes('len(raw) <= REPORT_LIMIT')&&Prpt.includes('check.read(path, identity(raw), REPORT_LIMIT)'),"put_report prewrite and reread use same explicit report limit");
  need(/^REPORT_LIMIT = 64 << 20$/m.test(raws.P),"fixed report limit64MiB");
  has("P","encode",'json.dumps(value, sort_keys=True, indent=2, allow_nan=False)',"canonical pretty JSON with repeated values");
  has("P","encode",'+ "\\n"',"one final LF contributes to encoded cap");
  has("M","run_source",'P.put(output / REPORT, P.encode(value))',"M admission written by default-cap P.put");
  has("M","run_source",'P.put(output / "FAILURE.json", P.encode(failure))',"M failure written by same default-cap P.put");
  has("M","read_source",'custody.read(output / REPORT, limit=64 << 20)',"M downstream read explicit64");
  has("M","read_source",'saved == P.encode(complete)',"M complete raw-value equality retained");
  const mEdges={
    C:'original_source_state=original,',F:'complete_final_SOURCE=final_read,',
    B:'complete_independent_batch_readback=batch_read,',O:'original_object_admission=admission, original_object_domain=domain,',
    T:'object_domain_transfer=dict('
  };
  for(const [name,text]of Object.entries(mEdges))has("M","calculate",text,"M value contains complete "+name);
  has("M","read_source",'report=dict(fact=custody.files[str(output / REPORT)], value=value)',"M return embeds saved complete M value once");
  for(const key of ["original_source_state","complete_final_SOURCE","original_object_domain","original_object_admission","object_domain_transfer"])has("M","read_source",key+'=value["'+key+'"]',"M return separately repeats "+key);
  has("Q","source_state",'admission = M.read_source(*binding, output, output / "observing-source")',"Q source obtains actual full M result");
  has("Q","source_state",'return dict(original_SOURCE_state=original, observing_SOURCE_admission=admission,',"Q source embeds M return and extra C");
  for(const x of ['final_SOURCE_authority=authority, complete_final_SOURCE=final_read,','original_object_admission=object_admission, original_object_domain=domain,','object_domain_transfer=transfer,'])has("Q","source_state",x,"Q source extra complete fields "+x);
  has("Q","calculate",'profile=PROFILE, source=source, terminals=terminal_rows, builds=builds,',"Q saved report embeds source exactly at source");
  has("O","admit_original_object_domain",'"domain": domain, "physical_source82_whole_read": True,',"O complete admission itself contains one complete D");
  has("B","report_row",'complete_original_report=result["report"]["fact"]',"batch row stores report fact");
  not("B","report_row",'["value"]',"batch row does not copy each full original SOURCE value");
  has("B","calculate",'complete.append(report_row(row, result))',"independent batch read reuses fact-only report_row");
  has("B","assemble_value",'len(complete) == 8',"batch has exact eight original report facts");
  function expand(name,trail=[]){need(!trail.includes(name),"acyclic abstract capacity graph "+name);const total={[name]:1};for(const [child,n]of Object.entries(a.graph[name]||{})){need(Number.isSafeInteger(n)&&n>0,"positive structural edge "+name+"."+child);for(const [k,v]of Object.entries(expand(child,trail.concat(name))))total[k]=(total[k]||0)+n*v;}return total;}
  const occ={};for(const name of ["M_value","M_readback","Q_source","Q_report"])occ[name]=expand(name);
  same(occ,a.new_layer_occurrences,"all new-layer occurrence counts independently expanded");
  for(const name of ["C","F","O","T"])same(occ.Q_report[name],3,"three complete occurrences "+name);
  same(occ.Q_report.D,6,"three direct domain plus three inside admissions");
  same(occ.Q_report.B,1,"one full independent batch readback");
  same(occ.Q_report.U,1,"one Q full final authority");
  for(const name of ["C","F","O","T","D_direct"])same(a.direct_Q_value_paths[name].length,3,"three precise direct serialized paths "+name);
  has("Q","read_complete",'limit=64 << 20',"Q complete report64 reader");
  has("Q","read_complete",'raw == P.encode(result)',"Q whole independently recomputed bytes retained");
  has("Q","output_tree",'name not in ("REPORT.json", "FAILURE.json")',"only Q root report/failure excluded from output tree");
  has("Q","output_tree",'custody.read(path, limit=64 << 20)',"each output-tree file64");
  has("Q","output_tree",'rows[name] = dict(path=str(path), **P.identity(raw))',"output tree contains identities not raw bodies");
  has("Q","output_tree",'total += len(raw)',"physical output bytes counted once per included file");
  has("Q","output_tree",'require(total <= 1 << 30',"physical output subtree1GiB");
  has("R","complete",'raw = stream.read()',"R.complete reads whole bytes without numeric cap in helper");
  not("R","complete","limit=","R.complete has no numeric limit argument");
  has("R","write_new",'reread, _ = complete(path)',"batch writer uses complete unbounded helper");
  not("R","write_new","REPORT_LIMIT","R.write_new does not impose a report limit");
  has("Q","main",'report=result["report"]',"Q stdout is report identity");
  not("Q","main",'value=result["value"]',"Q stdout does not embed full complete report value");
  has("outer","complete_result",'return dict(report=dict(path=str(path), **P.identity(complete)), value=value)',"outer in-memory result pairs identity and complete value");
  has("outer","run_workflow",'for phase in ("run", "read"):',"outer checks both stopped results");
  has("outer","run_workflow",'P.same(reports[0], reports[1])',"outer compares complete two readbacks");
  has("outer","run_workflow",'complete_cold_report=reports[1]["report"]',"outer saved report carries only Q identity");
  not("outer","run_workflow",'reports[1]["value"]',"outer success report does not duplicate complete Q value");
  has("outer","retain_failed_tool",'row["complete_value_in_successful_cold_report"] = True',"success retention references complete Q carrier");
  has("outer","retain_failed_tool",'row["value"] = value',"failure retention may carry complete separate admission value");
  has("outer","seal_common_report",'custody.read(scope / "build/REPORT.json", limit=64 << 20)',"common raw input64");
  has("outer","seal_common_report",'P.put(scope / "complete-cold-report.json.gz", body)',"common compressed successful write uses default32");
  has("outer","seal_common_report",'gzip.decompress(actual) == raw',"whole common gzip inverse remains enforced");
  has("outer","seal_common_report",'original_file_retained=True',"original Q report retained");
  need(/^LIMIT=2\*1024\*1024$/m.test(raws.E),"emitter2MiB original fixed limit");
  has("E","read_complete",'blocks=[] if before.st_size<=LIMIT else None',"only logical originals<=2MiB buffered");
  has("E","read_complete",'return None if blocks is None else b"".join(blocks),fact',"larger originals return full identity but no payload");
  has("E","emit_complete_or_index",'if raw is not None:',"wire gzip is unavailable for larger unbuffered originals");
  has("E","whole_file_packets",'type(raw) is bytes and len(raw) <= LIMIT',"whole original per-file buffering gate before gzip");
  has("E","whole_file_packets",'payload[i:i + 24576]',"complete packets use original24576 chunks");
  has("E","whole_file_packets",'if len(candidate) < len(original):',"gzip chosen only if complete framed packet is smaller");
  has("E","emit_complete_or_index",'used=sum(len(row["index"]) for row in entries)',"reserve all index frames");
  has("E","emit_complete_or_index",'assert used<=LIMIT',"initial total index budget gate");
  has("E","emit_complete_or_index",'if used+extra<=LIMIT:',"whole priority packet fit gate");
  has("E","emit_complete_or_index",'assert actual<=LIMIT',"actual whole emitted console gate");
  has("outer","emit_workflow",'E.LIMIT == W["console_bytes"] == 2 << 20',"outer binds original2MiB");
  has("outer","emit_workflow",'modes.get(role) == "complete" for role in W["required_success_whole_roles"]',"success requires all original complete roles");
  const W=JSON.parse(raws.W);
  same(W.console_bytes,2<<20,"W same2MiB");
  same(W.required_success_whole_roles,a.required_success.roles,"required23 role list intact");
  same(W.required_success_whole_roles.length,23,"required23 count");
  same(W.priority_roles.length,181,"priority181 count");
  same(W.emission_roles.length,508,"complete508 role descriptors only");
  need(!W.required_success_whole_roles.includes("complete-cold-report"),"raw Q role not required");
  need(W.required_success_whole_roles.includes("complete-cold-report-json-gz"),"whole gzip role required");
  need(raws.gzip_decoder.includes('expected.bytes<=(64<<20)'),"fixed common reader expanded64 cap");
  need(raws.gzip_decoder.includes('used===expected.bytes'),"fixed common reader exact expanded size");
  const caps={default_custody:32<<20,complete_report:64<<20,output_tree:1<<30,console_and_emitter_buffer:2<<20,gzip_decoder_expanded:64<<20};
  same(caps,a.caps_bytes,"all effective cap arithmetic");
  same(Math.floor(caps.complete_report/3)+1,22369622,"conditional three-F threshold exact");
  same(a.size_algebra.conditional_F_threshold_for_Q_failure,22369622,"recorded conditional threshold");
  need(22369622*3>caps.complete_report,"threshold alone suffices conditionally");
  need(22369621*3<=caps.complete_report,"integer threshold minimal for this direct lower bound");
  for(const [key,value]of Object.entries(a.actual_sizes))same(value,null,"actual size remains unobserved "+key);
  same(a.actual_overflow_conclusion,null,"no fabricated actual overflow conclusion");
  same(a.measured_successful_runtime_reports,0,"no synthetic successful reports");
  same(a.scope.changes_to_execution_code_or_limits,false,"no implementation changes");
  return {
    schema:"heptatorch.final-source-report-capacity.source-review.v1",
    status:"PASS_FIXED_SMALL_SOURCE_CAPACITY_MAPPING",
    analysis:config.analysis,checks:checks.length,
    whole_source_count:whole.length,whole_source_bytes:whole.reduce((n,p)=>n+p.bytes,0),
    whole:whole,complete_function_evidence:evidence,
    occurrence_counts:occ,caps_bytes:caps,
    required_success_role_count:23,all_role_descriptors:508,priority_role_count:181,
    confirmed_conditional_rejections:a.confirmed_conditional_rejections,
    actual_sizes:a.actual_sizes,actual_overflow_conclusion:null,
    scope:a.scope,qualification:a.qualification,
    conclusion:"M admission successful initial write-back is32MiB; Q/outer put_report is64MiB; the1GiB gate excludes Q's own report; required whole common gzip must itself fit the original2MiB buffering and shared framed-console contract. No actual final report lengths or compression fit were evaluated."
  };
};
