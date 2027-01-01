async function(index,expected){
 const L=eval("("+load("where-read-local-utf8")+")"),U=eval("("+load("upload")+")"),B=eval("("+load("hashsource")+")")();
 const local="/tmp/heptatorch-where-scalar-promotion-recovery-attempt2-v1",label="case-"+String(index).padStart(2,"0");
 const raw=(await L(local+"/transport/"+label+"/INDEX.json",expected)).text,idx=JSON.parse(raw);
 if(idx.case!==index||idx.status!=="PASS_COMPLETE_CASE_AND_PROCESS_BODY_CUSTODY")throw Error("case index");
 const base="tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/"+label;
 const rows=[];
 for(const part of idx.parts){const p=(await L(local+"/transport/"+label+"/"+part.file,{bytes:part.bytes,sha256:part.sha256})).text;
 const j=JSON.parse(p),D=eval("("+load("b64decode")+")"),decoded=D(j.data_base64);
 if(B.pin(decoded).bytes!==part.decoded.bytes||B.pin(decoded).sha256!==part.decoded.sha256||j.offset!==part.offset)throw Error("whole carrier part decoded pin");
 rows.push(await U(base+"/"+part.file,p));}
 const report=(await L(local+"/actual/case-recovery-v1-"+String(index).padStart(2,"0")+"/REPORT.json",idx.original_report)).text;
 rows.push(await U(base+"/REPORT.json",report));rows.push(await U(base+"/INDEX.json",raw));
 const rec={index,source_case_status:idx.actual_original_case_status,case_CPU_seconds:idx.actual_original_case_CPU_seconds,case_wall_seconds:idx.actual_original_case_wall_seconds,terminal_child_CPU_seconds:idx.actual_terminal_child_CPU_seconds,terminal_wall_seconds:idx.actual_terminal_wall_seconds,original_files:idx.files_count,archive:idx.archive,original_report:idx.original_report,index_pin:expected,files:rows,whole_Git_readback_equal:true};
 store("where-recovery-attempt2-case-"+String(index).padStart(2,"0"),rec);
 return rec;
}
