function verifyCanonicalPrefixArchive(A,B,E){
 const need=(x,m)=>{if(!x)throw Error(m);}, eq=(a,b)=>E(a)===E(b), pin=(raw,row)=>{const p=B.pin(raw);need(p.bytes===row.bytes&&p.sha256===row.sha256,"whole pin");};
 const P=JSON.parse;
 for(const [name,entry] of Object.entries(A.files)){pin(entry.raw,entry.row);need(B.gitsha(entry.raw)===entry.row.sha,"Git identity "+name);}
 const get=n=>A.files[n].raw,r=P(get("report")),pr=P(get("prefix_request"));
 const expectedStatus="PASS_COMPLETE_ORIGINAL3043_PREFIX_ONLY";
 need(r.status===expectedStatus&&hand.status===expectedStatus,"prefix-only status");
 need(r.client_kind==="canonical"&&r.original_functions===13&&r.historical_population_and_comparer_checks_preserved===true,"original prefix scope");
 for(const k of ["Torch_executed","native_executed","compiler_executed","numerical_tail_executed","cgroup_claim"])need(r[k]===false,"report execution flag "+k);
 need(r.selected3043_ids.length===3043&&r.selected3043_ids.every((v,i)=>v===i),"complete ordered3043");
 need(Object.keys(r.read_inputs).length===2456,"complete input catalog");
 for(const [path,row]of Object.entries(r.read_inputs))need(row.path===path&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),"input row");
 need(r.declared_outer_timeout_seconds===600&&r.posix_address_space_max_bytes===4294967296,"prefix resource declaration");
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

 const expected=P(get("expected")).expected_outputs,names=["projection_inverse","request_inverse","projection","controller","prefix_request"];
 need(expected.length===5,"five predicted rows");
 expected.forEach((row,i)=>{const f=A.files[names[i]];need(f.path===row.path,"actual output path");pin(f.raw,row);need(B.gitsha(f.raw)===row.git_blob_sha1,"actual full bytes equal prediction");});
 pin(get("controller"),r.prefix_controller);need(A.files.controller.path===r.prefix_controller.path,"actual controller path");
 pin(get("prefix_request"),r.prefix_request);need(A.files.prefix_request.path===r.prefix_request.path,"actual request path");
 need(eq(r.original_request,ri.original),"report original request");
 const noPin={...pr};delete noPin.current_request_projection;
 need(eq(project.after_without_projection_pin,noPin)&&project.whole_after_without_projection_pin_utf8===E(noPin),"complete projected request");
 need(project.full_field_forward_inverse===true&&project.historical_execution_qualification_transferred===false&&project.historical_proofs_restored===false,"no historical qualification transfer");
 need(r.source_cold_fact.full3043_qualification===null&&r.source_cold_fact.full_PyTorch_qualification===null,"numerical qualifications remain null");
 need(A.transport.length===46,"complete report page population");let offset=0;
 for(let i=0;i<46;i++){const row=A.transport[i];need(row.index===i&&row.offset===offset&&row.bytes===Math.min(65536,2960594-offset)&&row.next_offset===offset+row.bytes&&row.eof===(i===45),"complete page sequence");offset=row.next_offset;}
 need(offset===2960594&&A.parent_pages===12&&A.new_pages===34,"exact inherited/resumed split");
 return {schema:"r54.c8fd.canonical-prefix.archive-verification.v1",status:"PASS_CANONICAL_PREFIX_REPORT_AND_FIVE_ACTUAL_METADATA",report:B.pin(get("report")),actual_metadata_files:5,report_pages:46,parent_retained_pages:12,new_H_pages:34,prefix_selected_ids:3043,read_input_rows:2456,original_functions:13,request_complete_forward_inverse:true,projection_complete_forward_inverse:true,actual_five_full_files_equal_predicted_bytes:true,reported_elapsed_seconds:r.elapsed_seconds,native_executed:false,Torch_executed:false,compiler_executed:false,numerical_tail_executed:false,no_H_process_started_by_archive:true,full3043_qualification:null};
}
