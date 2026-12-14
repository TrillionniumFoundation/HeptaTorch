function verifyAppendOnlyOriginalTerminal(f,job,req,expectedState,expectedExit){
 if(!["succeeded","failed"].includes(expectedState)||!Number.isSafeInteger(expectedExit)||(expectedState==="succeeded"?expectedExit!==0:expectedExit===0))throw Error("explicit expected terminal outcome");
 const a=JSON.parse(f.text),want=["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort();
 if(canon(Object.keys(a).sort())!==canon(want)||a.schema!=="heptatorch.original-H-authority.v1"||a.job_id!==job||canon(a.request)!==canon(req)||!Array.isArray(a.output_pages_raw)||!a.output_pages_raw.length)throw Error("exact original authority");
 const originalText=x=>{if(typeof x==="string")return x;if(!x||x.isError===true||!Array.isArray(x.content))throw Error("original successful SDK");const blocks=x.content.filter(b=>b.type==="text");if(blocks.length!==1)throw Error("one original SDK text");return blocks[0].text;};
 const launch=JSON.parse(originalText(a.launch_raw)),terminal=JSON.parse(originalText(a.terminal_raw));
 if(launch.reused!==false||launch.launch?.ok!==true||launch.job?.id!==job||launch.job.launch_state!=="launched")throw Error("original unique launch");
 for(const k of ["executable","args","cwd","host","idempotency_key"])if(canon(launch.job[k])!==canon(req[k]))throw Error("launch "+k);
 if(canon([...launch.job.env_keys].sort())!==canon(Object.keys(req.env).sort()))throw Error("environment keys");
 if(terminal.job_id!==job||terminal.state!==expectedState||terminal.exit_code!==expectedExit||terminal.output_complete!==true||terminal.output_durable!==true||terminal.terminal_publication_confirmed!==true||terminal.cancelled!==false||terminal.timed_out!==false||terminal.automatic_retry!==false)throw Error("complete original expected terminal");
 const texts={stdout:"",stderr:""},offsets={stdout:0,stderr:0},sizes={stdout:0,stderr:0},lastEOF={stdout:false,stderr:false};let prefixPages=0;
 for(const original of a.output_pages_raw){
  const page=JSON.parse(originalText(original));if(page.job_id!==job)throw Error("page identity");let prefix=false;
  for(const k of ["stdout","stderr"]){
   const r=page[k],bytes=h.utf8(r.text),total=terminal.log_bytes[k].stored;
   if(![r.offset,r.next_offset,r.size,total].every(n=>Number.isSafeInteger(n)&&n>=0)||r.offset!==offsets[k]||r.next_offset!==r.offset+bytes.length||r.next_offset>r.size||r.size<sizes[k]||r.size>total||r.bytes_hex!==Array.from(bytes,x=>x.toString(16).padStart(2,"0")).join("")||typeof r.eof!=="boolean"||r.eof!==(r.next_offset===r.size))throw Error("whole append-only original page");
   prefix||=r.size<total;offsets[k]=r.next_offset;sizes[k]=r.size;lastEOF[k]=r.eof;texts[k]+=r.text;
  }
  if(prefix)prefixPages++;
 }
 for(const k of ["stdout","stderr"])if(!lastEOF[k]||sizes[k]!==offsets[k]||offsets[k]!==terminal.log_bytes[k].stored||offsets[k]!==terminal.log_bytes[k].seen||terminal.log_synced[k]!==true||terminal.log_truncated[k]!==false||terminal.log_errors[k]!==null)throw Error("final complete durable EOF");
 return{proof:{job_id:job,terminal_state:expectedState,exit_code:expectedExit,authority_sha256:f.sha256,stdout_bytes:offsets.stdout,stderr_bytes:offsets.stderr,original_pages:a.output_pages_raw.length,pages_observed_before_final_log_extent:prefixPages,all_original_pages_retained:true,append_only_observed_sizes_and_contiguous_raw_bytes_verified:true,final_both_EOF_and_terminal_durability_verified:true,original_request_launch_terminal_and_all_pages_verified:true},stdout:texts.stdout,stderr:texts.stderr};
}

