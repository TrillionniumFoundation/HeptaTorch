return function verify(input,h){
 const need=(v,m)=>{if(!v)throw new Error(m);};
 const eq=(a,b,m)=>need(h.canonical(a)===h.canonical(b),m);
 const plan=JSON.parse(input.plan_raw),decision=JSON.parse(input.decision_raw),calls=input.calls;
 const data=c=>{need(c.response.isError!==true,c.step+" success");const texts=c.response.content.filter(x=>x.type==="text");need(texts.length===1,c.step+" one text");return JSON.parse(texts[0].text);};
 const by=s=>{const rows=calls.filter(x=>x.step===s);need(rows.length===1,s+" unique");return rows[0];};
 const absent=c=>need(c.response.isError===true&&c.response.content.some(x=>x.type==="text"&&x.text.includes("FileNotFoundError: [Errno 2]")&&x.text.includes(c.request.path.split("/").pop())),c.step+" explicit ENOENT");
 need(plan.total_bytes===322120&&plan.chunks===5&&plan.commits===4,"plan totals");
 need(plan.process_start_authorized===false&&decision.process_start_authorized===false,"no H authorization");
 const results=[];
 for(let i=0;i<4;i++){
  const p=plan.four_C_inputs[i],prefix="C"+i;
  const a=by(prefix+"-initial-absence");eq(a.request,{host:"ai395",path:p.path},"absence request");absent(a);
  const expected=new Uint8Array(p.expected.bytes);let offset=0;
  for(let j=0;j<p.chunks.length;j++){
   const q=p.chunks[j].request;need(q.expected_version==="absent"&&q.offset===offset&&q.upload_id===p.upload_id&&q.path===p.path,"frozen chunk");
   const bytes=h.unb64(q.data_base64);expected.set(bytes,offset);offset+=bytes.length;
   const rows=calls.filter(x=>x.tool==="h_binary_upload"&&x.request.action==="chunk"&&x.request.upload_id===p.upload_id&&x.request.offset===q.offset);
   need(rows.length===(i===2?2:1),"chunk attempts");
   for(const r of rows)eq(r.request,q,"exact chunk request");
   const positives=rows.filter(x=>x.response.isError!==true);need(positives.length===1,"single positive chunk");
   const r=data(positives[0]);need(r.upload_id===p.upload_id&&r.next_offset===offset&&r.visible===false,"stage acknowledgement");
   if(i===2){const first=rows[0];need(first.response.isError===true&&first.response.content[0].text.includes("failed with 255"),"retained SSH failure");absent(by("C2-after-unknown-chunk-destination-info"));}
  }
  need(offset===p.expected.bytes&&h.sha256(expected)===p.expected.sha256&&h.git(expected)===p.expected.git_blob_sha1,"original full bytes");
  const commit=by(prefix+"-commit");eq(commit.request,p.commit,"exact commit");
  const c=data(commit);need(c.committed===true&&c.reused===false&&c.mode===384&&c.size===p.expected.bytes&&c.sha256===p.expected.sha256,"commit positive");
  const info=by(prefix+"-info");eq(info.request,{host:"ai395",path:p.path},"info request");const f=data(info);
  need(f.path===p.path&&f.size===p.expected.bytes&&f.sha256===p.expected.sha256&&f.mode===384&&f.metadata.mode===384&&f.metadata.link_count===1&&f.version===c.version,"independent identity");
  const reads=calls.filter(x=>x.step.startsWith(prefix+"-read"));const actual=new Uint8Array(f.size);let end=0;
  for(const call of reads){
   eq(call.request,{host:"ai395",path:p.path,offset:end,limit:65536,expected_version:f.version},"same version full read request");
   const r=data(call),b=h.unb64(r.data_base64);
   need(r.offset===end&&r.version===f.version&&r.size===f.size&&r.next_offset===end+b.length&&r.chunk_sha256===h.sha256(b),"original page identity");
   actual.set(b,end);end+=b.length;need(r.eof===(end===f.size),"EOF");
  }
  need(end===f.size&&h.sha256(actual)===p.expected.sha256&&h.git(actual)===p.expected.git_blob_sha1,"whole read hash");
  need(actual.length===expected.length&&actual.every((v,k)=>v===expected[k]),"exact whole original bytes");
  results.push({path:p.path,bytes:f.size,sha256:f.sha256,git_blob_sha1:p.expected.git_blob_sha1,mode:f.mode,link_count:f.metadata.link_count,version:f.version,pages:reads.length});
 }
 const py=by("fresh-Python"),pf=data(py),expected=input.python;
 need(py.request.path===expected.path&&pf.path===expected.path&&pf.size===expected.bytes&&pf.sha256===expected.sha256&&pf.mode===expected.mode&&pf.metadata.link_count===1,"fresh original Python");
 eq(by("fresh-Q-absence").request,{host:"ai395",path:input.Q},"Q request");absent(by("fresh-Q-absence"));
 eq(by("fresh-O-absence").request,{host:"ai395",path:input.O},"O request");absent(by("fresh-O-absence"));
 need(calls.every(x=>["h_file_info","h_binary_upload","h_binary_read"].includes(x.tool)),"no process");
 need(calls.length===30,"all thirty original SDK calls");
 need(h.sha256(h.utf8(h.canonical(decision.original_SOURCE_request)))===decision.request_sha256,"original SOURCE request unchanged");
 return {schema:"heptatorch.nativeops.fixed24-reference-four-C-complete-validation.v1",status:"PASS_FOUR_CREATE_ONLY_FILES_FULL_BYTES_AND_FRESH_READONLY_PREFLIGHT_ONLY",calls:calls.length,unique_chunks:5,chunk_attempts:6,commits:4,independent_C_infos:4,read_pages:8,total_C_bytes:322120,retained_transfer_errors:1,files:results,fresh_python:{path:pf.path,bytes:pf.size,sha256:pf.sha256,mode:pf.mode,link_count:pf.metadata.link_count,version:pf.version},fresh_Q_absent:true,fresh_O_absent:true,SOURCE_H_started:false,Oracle_started:false,native_started:false};
};