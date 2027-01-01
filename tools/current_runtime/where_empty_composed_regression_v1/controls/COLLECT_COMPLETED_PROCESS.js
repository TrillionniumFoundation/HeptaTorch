async function(entry){
 const tag="where-composed-"+entry.label,root=load("where-composed-root"),pref=load("where-composed-prefix"),job=load(tag+"-job");
 if(!job)throw Error("missing job "+entry.label);
 const P=r=>{if(r.isError)throw Error(JSON.stringify(r));return JSON.parse(r.content.find(x=>x.type==="text").text)};
 const both=await Promise.allSettled([tools.mcp__codex_apps__h_process_status({host:"ai395",job_id:job}),tools.mcp__codex_apps__h_process_read({host:"ai395",job_id:job,limit:16384})]);
 if(both.some(x=>x.status!=="fulfilled"))throw Error("status/stream transport "+entry.label);
 const sr=both[0].value,lr=both[1].value,s=P(sr),l=P(lr);store(tag+"-status",sr);store(tag+"-streams",lr);
 if(!["succeeded","failed"].includes(s.state))return{label:entry.label,job,state:s.state,pending:true};
 if(!s.output_complete||!s.output_durable||s.log_truncated.stdout||s.log_truncated.stderr||!l.stdout.eof||!l.stderr.eof||l.stdout.offset!==0||l.stderr.offset!==0||l.stdout.next_offset!==l.stdout.size||l.stderr.next_offset!==l.stderr.size)throw Error("incomplete H EOF "+entry.label);
 const names=["REQUEST.json","TERMINAL.json","stdout.original.log","stderr.original.log"],filesResult=await tools.mcp__codex_apps__h_read_multiple_files({host:"ai395",paths:names.map(n=>root+"/actual/process-"+entry.process_label+"/"+n),max_file_bytes:65536,max_response_bytes:131072});
 store(tag+"-child-files-result",filesResult);const files=P(filesResult).files;
 const H=eval("("+load("hashsource")+")")(),D=eval("("+load("b64decode")+")");
 for(const f of files){const pin=H.pin(f.text);if(!f.eof||pin.bytes!==f.size||pin.sha256!==f.sha256)throw Error("child whole file");}
 const get=n=>files.find(f=>f.path.endsWith("/"+n)),request=JSON.parse(get("REQUEST.json").text),terminal=JSON.parse(get("TERMINAL.json").text),stdout=get("stdout.original.log").text,stderr=get("stderr.original.log").text;
 if(JSON.stringify(request.argv)!==JSON.stringify(terminal.argv)||request.argv[4]!==root+"/controls/"+entry.script||request.program.sha256!==load("where-composed-control-rows").find(x=>x.path.endsWith("/"+entry.script)).sha256)throw Error("role binding");
 if(H.pin(stdout).sha256!==terminal.stdout.sha256||H.pin(stdout).bytes!==terminal.stdout.bytes||H.pin(stderr).sha256!==terminal.stderr.sha256||stderr!=="")throw Error("stdout/stderr binding");
 const summary=JSON.parse(stdout.trim());store(tag+"-stdout-summary",summary);
 let offset=0,version=null,parts=[],observations=[],totalSize=null;
 while(true){const rr=await tools.mcp__codex_apps__h_binary_read({host:"ai395",path:root+"/"+entry.result+"/REPORT.json",offset,limit:65536,...(version?{expected_version:version}:{})});const o=P(rr);
  if(!version){version=o.version;totalSize=o.size;}if(o.version!==version||o.size!==totalSize||o.offset!==offset)throw Error("report version/offset");
  const b=D(o.data_base64);if(H.pin(b).sha256!==o.chunk_sha256||o.next_offset!==offset+b.length)throw Error("report chunk");
  parts.push(b);observations.push({...o,data_base64:undefined});offset=o.next_offset;
  if(o.eof){if(offset!==totalSize)throw Error("early EOF");break}
 }
 const body=new Uint8Array(offset);let at=0;for(const b of parts){body.set(b,at);at+=b.length;}
 const raw=String.fromCharCode(...[])+Array.from(body).map(x=>String.fromCharCode(x)).join("");
 const rp=H.pin(body);if(rp.bytes!==summary.report.bytes||rp.sha256!==summary.report.sha256)throw Error("stdout report binding");
 if(H.pin(raw).sha256!==rp.sha256)throw Error("non-ASCII report unsupported");
 const report=JSON.parse(raw);store(tag+"-report",report);store(tag+"-report-raw",raw);
 if(report.inputs.new_runtime.sha256!=="7cd235d71e46c6745a6ed085716cd7dca081fc17fb0b2cb305f42b636af55cd3"||report.program.sha256!==request.program.sha256)throw Error("actual model source binding");
 const pass=s.exit_code===0&&terminal.returncode===0&&terminal.wait_returned===true&&terminal.stdout_eof===true&&terminal.stderr_eof===true&&terminal.process_group_absent===true&&!terminal.timed_out&&report.cpu_seconds<=90&&report.wall_seconds<=120&&report.status.startsWith("PASS_");
 const U=eval("("+load("upload")+")"),rrow=await U(pref+"/actual/"+entry.label+"/REPORT.json",raw);store(tag+"-report-row",rrow);
 const protocol={schema:"heptatorch.where.composed.one-process.protocol.v1",entry,request:load(tag+"-request"),start:load(tag+"-start"),H_status:sr,H_streams:lr,complete_child_files:filesResult,report_readback:observations,report:rrow,actual_pass:pass,old_physical_identity_inherited:false,hard_resource_enforcement_claimed:false,cgroup_qualification:false,native_or_application_qualification:false};
 const prow=await U(pref+"/actual/"+entry.label+"/PROCESS_PROTOCOL.json",JSON.stringify(protocol,null,2)+"\n");store(tag+"-protocol-row",prow);
 if(!pass){store("where-composed-failed-entry",entry);throw Error("actual failed "+entry.label+" "+report.status+" "+JSON.stringify(report.exception));}
 const completed=load("where-composed-completed")||[];if(!completed.includes(entry.label))completed.push(entry.label);store("where-composed-completed",completed);
 return{label:entry.label,job,status:report.status,CPU:report.cpu_seconds,wall:report.wall_seconds,report:rrow,protocol:prow};
}
