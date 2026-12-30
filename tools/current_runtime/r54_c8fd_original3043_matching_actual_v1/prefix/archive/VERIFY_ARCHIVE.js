function verifyMatchingPrefixArchive(A,B,E){
 const need=(x,m)=>{if(!x)throw Error(m);}, eq=(a,b)=>E(a)===E(b), pin=(raw,row)=>{const p=B.pin(raw);need(p.bytes===row.bytes&&p.sha256===row.sha256,"whole pin");};
 const P=JSON.parse;
 for(const [name,entry] of Object.entries(A.files)){pin(entry.raw,entry.row);need(B.gitsha(entry.raw)===entry.row.sha,"Git identity "+name);}
 const get=n=>A.files[n].raw,r=P(get("report")),act=P(get("actual")),req=P(get("request")),hand=P(get("handoff")),pr=P(get("prefix_request")),contract=P(get("contract")),launch=P(get("prefix_launch")),outer=P(get("outer_launch"));
 const expectedStatus="PASS_COMPLETE_ORIGINAL3043_PREFIX_ONLY";
 need(r.status===expectedStatus&&hand.status===expectedStatus,"prefix-only status");
 need(r.client_kind==="matching"&&r.original_functions===13&&r.historical_population_and_comparer_checks_preserved===true,"original prefix scope");
 for(const k of ["Torch_executed","native_executed","compiler_executed","numerical_tail_executed","cgroup_claim"])need(r[k]===false,"report execution flag "+k);
 need(r.selected3043_ids.length===3043&&r.selected3043_ids.every((v,i)=>v===i),"complete ordered3043");
 need(Object.keys(r.read_inputs).length===2456,"complete input catalog");
 for(const [path,row]of Object.entries(r.read_inputs))need(row.path===path&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),"input row");
 need(r.declared_outer_timeout_seconds===600&&r.posix_address_space_max_bytes===4294967296,"prefix resource declaration");
 need(act.exit_code===0&&act.timed_out===false&&act.error===null&&act.output_complete===true,"actual terminal");
 for(const k of ["Torch_executed","native_executed","compiler_executed","cgroup_limit_claimed"])need(act[k]===false,"actual execution flag "+k);
 need(req.timeout_seconds===600&&req.address_space_limit_bytes===4294967296&&req.cgroup_limit_claimed===false,"request resource declaration");
 pin(get("request"),act.request);pin(get("child_stdout"),act.streams["stdout.log"]);pin(get("child_stderr"),act.streams["stderr.log"]);
 need(get("child_stderr")==="","empty child stderr");
 const line=P(get("child_stdout"));need(line.status===expectedStatus&&eq(line.report,hand.report),"child stdout report");pin(get("report"),line.report);pin(get("handoff"),line.handoff);
 need(outer.timeout_seconds===625&&outer.memory_max_bytes===4294967296&&outer.nice===0,"outer resource request");
 need(outer.args[4]===A.files.prefix_launch.path&&outer.args[5]===B.pin(get("prefix_launch")).sha256,"outer launch binding");
 need(launch.request===undefined||typeof launch.request==="object","launch metadata form");
 const status=A.status,stream=A.stream;
 need(status.job_id==="1a2c539ab3d-49c7-1d155"&&status.state==="succeeded"&&status.exit_code===0&&!status.timed_out&&!status.cancelled&&status.output_complete&&status.output_durable&&status.terminal_publication_confirmed,"durable terminal");
 need(stream.job_id===status.job_id&&stream.stdout.eof&&stream.stderr.eof&&stream.stdout.offset===0&&stream.stderr.offset===0&&stream.stdout.next_offset===stream.stdout.size&&stream.stderr.next_offset===stream.stderr.size,"durable complete streams");
 need(stream.stdout.size===824&&stream.stderr.size===0&&stream.stderr.text==="","durable stream sizes");
 const hex=s=>Array.from(B.utf8(s),b=>b.toString(16).padStart(2,"0")).join("");
 need(hex(stream.stdout.text)===stream.stdout.bytes_hex&&hex(stream.stderr.text)===stream.stderr.bytes_hex,"lossless stream hex");
 const result=P(stream.stdout.text);pin(get("actual"),result.actual);need(result.exit_code===0&&eq(result.streams,act.streams),"durable result actual");
 const ri=P(get("request_inverse")),pi=P(get("projection_inverse")),project=P(get("projection"));
 pin(ri.whole_before_utf8,ri.original);pin(ri.whole_after_utf8,ri.new);need(ri.whole_after_utf8===get("prefix_request"),"exact prefix request");
 pin(pi.whole_before_utf8,pi.before);pin(pi.whole_after_utf8,pi.after);need(pi.whole_after_utf8===get("projection"),"exact projection");
 pin(get("projection_inverse"),ri.projection_inverse);need(eq(pr.current_request_projection,pi.after),"projection request row");
 let before=P(ri.whole_before_utf8),after=P(ri.whole_after_utf8);
 need(ri.changes.length===2&&ri.changes[0].key==="current_request_projection"&&ri.changes[1].key==="output","only two request changes");
 for(const c of ri.changes){need(eq(before[c.key],c.before)&&eq(after[c.key],c.after),"request change endpoints");before[c.key]=c.after;}
 need(E(before)===ri.whole_after_utf8,"complete request forward");
 for(const c of [...ri.changes].reverse())before[c.key]=c.before;
 need(E(before)===ri.whole_before_utf8,"complete request inverse");
 const pb=P(pi.whole_before_utf8),pa=P(pi.whole_after_utf8),oldOutput=P(ri.whole_before_utf8).output,newOutput=pr.output;
 need(pb.after_without_projection_pin.output===oldOutput&&pa.after_without_projection_pin.output===newOutput,"projection output");
 pb.after_without_projection_pin.output=newOutput;
 for(const key of ["field_changes","actual_544_field_changes"]){const matches=pb[key].filter(x=>x.key==="output");need(matches.length===1&&matches[0].after===oldOutput,"projection exact output record");matches[0].after=newOutput;}
 pb.whole_after_without_projection_pin_utf8=E(pb.after_without_projection_pin);
 need(E(pb)===pi.whole_after_utf8,"complete projection forward");
 pb.after_without_projection_pin.output=oldOutput;
 for(const key of ["field_changes","actual_544_field_changes"])pb[key].find(x=>x.key==="output").after=oldOutput;
 pb.whole_after_without_projection_pin_utf8=E(pb.after_without_projection_pin);
 need(E(pb)===pi.whole_before_utf8,"complete projection inverse");
 need(get("prefix_raw")===get("prefix_request"),"actual raw request copy");
 need(contract.selected_population===3043&&contract.reference_population===3043&&contract.unchanged_original_functions_and_classes===13&&contract.whole_original_numerical_tail_equal===true,"contract original population");
 need(eq(contract.unchanged_whole_numerical_owner_tail,r.whole_original_numerical_owner_tail)&&eq(contract.native,r.native)&&eq(contract.source_index,r.source_index),"contract/report fixed identities");
 need(contract.historical_archives_restored===false&&contract.historical_execution_qualification_transferred===false,"no inherited qualification");
 need(r.source_cold_fact.full3043_qualification===null&&r.source_cold_fact.full_PyTorch_qualification===null,"numerical scope remains unqualified");
 return {schema:"r54.c8fd.matching-prefix.archive-verification.v1",status:"PASS_COMPLETE_MATCHING_PREFIX_ARCHIVE",report:B.pin(get("report")),job_id:status.job_id,selected_ids:3043,complete_read_input_rows:2456,original_functions:13,request_full_forward_and_inverse:true,projection_full_forward_and_inverse:true,durable_terminal_and_streams_verified:true,report_elapsed_seconds:r.elapsed_seconds,outer_actual_elapsed_seconds:act.elapsed_seconds,native_executed:false,Torch_executed:false,compiler_executed:false,numerical_tail_executed:false,initial_start_original_mcp_available:false,initial_start_reconstructed:false,no_H_process_started_by_archive:true};
}
