function auditNative24Originals(C,textFile,binaryFile,index){
 const need=C.need, pin=t=>C.pin(C.bytes(t));
 function exact(raw){need(!raw.includes('"__exact_json_number__"'),"reserved exact-number marker");return JSON.parse(raw.replace(/"(?:[^"\\]|\\.)*"|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/g,t=>t[0]==='"'?t:'{"__exact_json_number__":'+JSON.stringify(t)+'}'));}
 function diffs(a,b,path,out){if(a===b)return;if(a===null||b===null||typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b)){out.push({path,expected:a,actual:b});return;}if(typeof a!=="object"){out.push({path,expected:a,actual:b});return;}const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();if(JSON.stringify(ka)!==JSON.stringify(kb)){out.push({path,expected_keys:ka,actual_keys:kb});return;}for(const k of ka)diffs(a[k],b[k],path+(Array.isArray(a)?"["+k+"]":"."+k),out);}
 function same(a,b,label){const d=[];diffs(a,b,"$",d);need(d.length===0,label);}
 const base="actual-native24-v1/result/",reportRaw=textFile(base+"REPORT.json"),refRaw=textFile("inputs/06-REPORT.json"),termRaw=textFile("actual-native24-v1/process/TERMINAL.json");
 const r=JSON.parse(reportRaw),ref=JSON.parse(refRaw),term=JSON.parse(termRaw),er=exact(reportRaw),ef=exact(refRaw),plan=JSON.parse(textFile("inputs/05-PLAN24_SOFTMAX.json")),eplan=exact(textFile("inputs/05-PLAN24_SOFTMAX.json")),requestRaw=textFile("request/REQUEST_NATIVE.v1.json"),request=JSON.parse(requestRaw);
 need(r.completed_cases===24&&r.completed_stages===72&&r.cases.length===24&&ref.completed_cases===24&&ref.passed_cases===24&&ref.completed_stages===72,"complete 24/72 populations");
 need(term.exit_code===1&&term.stdout_EOF&&term.stderr_EOF&&term.cleanup_complete&&term.retry_count===0&&!term.timed_out&&term.child_reaped&&term.process_group_gone&&term.all_owned_process_identities_gone,"original failed application complete terminal");
 same(term.worker_report,pin(reportRaw),"terminal full REPORT pin");same(term.request,pin(requestRaw),"terminal original REQUEST pin");
 need(textFile("persistent/ACTUAL_NATIVE24_REPORT.v1.json")===reportRaw,"whole persistent REPORT identical");
 same(er.input_bindings_before,er.input_bindings_after,"all exact before/after input identities");
 need(r.input_bindings_before.length===348&&r.image_binding.checked_inputs.length===316,"all original inputs");
 same(exact(textFile("inputs/11-NATIVE_IMAGE_BINDING.json")),er.image_binding,"whole actual image binding");
 const machine=JSON.parse(textFile("inputs/12-REPORT.json"));need(machine.native.sha256===r.image_binding.image.content.sha256&&machine.imported_call_occurrences===28467&&machine.all64_machine_frames_decoded===true,"same-image MACHINE");
 const failures=[],cases=[],allStages=[];let frameCount=0,auditCount=0,normalizations=0;
 function frames(bytes,magic){const out=[];let p=0;while(p<bytes.length){need(p+16<=bytes.length,"outer header");const v=new DataView(bytes.buffer,bytes.byteOffset+p,bytes.length-p),n=v.getBigUint64(8,true);need(C.string(bytes.slice(p,p+8))===magic&&n<=BigInt(Number.MAX_SAFE_INTEGER),"outer identity/size");const end=p+16+Number(n);need(end<=bytes.length,"outer extent");out.push({body:bytes.slice(p+16,end),whole:bytes.slice(p,end)});p=end;}need(p===bytes.length,"outer exact EOF");return out;}
 function q64(b,o){need(o+8<=b.length,"word extent");return new DataView(b.buffer,b.byteOffset,b.byteLength).getBigUint64(o,true);}
 for(let i=0;i<24;i++){
  const a=r.cases[i],b=ref.cases[i],ea=er.cases[i],eb=ef.cases[i];need(a.case===i&&b.case===i&&a.stages.length===3&&b.stages.length===3,"case identity/stages");
  same(ea.spec,eb.spec,"full actual/reference case spec");same(ea.spec,eplan.cases[i],"full original PLAN case spec");
  same(ea,exact(textFile(base+"case-"+String(i).padStart(2,"0")+".RESULT.json")),"whole per-case original equals REPORT");
  let mismatch=false;
  for(let s=0;s<3;s++){const d=[];diffs(eb.stages[s],ea.stages[s],"$",d);const row={case:i,stage:s,label:a.stages[s].label,matching:d.length===0,differences:d};allStages.push(row);if(d.length){mismatch=true;failures.push(row);}same(a.comparisons[s].differences,d,"independent complete stage comparator agrees");}
  need(a.finish_ok===true&&(a.status==="PASS_COMPLETE_NATIVE_CASE")===!mismatch,"case status agrees");
  const dir=base+"case-"+String(i).padStart(2,"0")+"/";
  const qs=frames(binaryFile(dir+"requests.frames.bin"),"HTOWNR01"),rs=frames(binaryFile(dir+"responses.frames.bin"),"HTOWNS01"),events=textFile(dir+"frames.jsonl").trimEnd().split("\n").map(JSON.parse),transport=JSON.parse(textFile(dir+"transport.json"));
  need(qs.length===rs.length&&qs.length===events.length,"all binary frame/event populations");
  need(transport.process_stopped&&transport.clean_eof&&transport.exit_code===0&&transport.cleanup_errors.length===0&&!transport.automatic_request_retry&&transport.attempted_frames===qs.length&&transport.completed_frames===qs.length,"complete child EOF/cleanup/no retry");
  same(transport.binary_before,transport.binary_after,"original native binary stable");need(transport.binary_before.bytes===16613376&&transport.binary_before.sha256==="78d583b3e21e89f4d56a082044257ddf4275cbf5529b53dcec87f754fa440dfb","exact native image");
  need(binaryFile(dir+"stderr.bin").length===0&&binaryFile(dir+"stdout-after-responses.bin").length===0,"empty trailing streams");
  const audits=[],norms=[],ops={};
  for(let n=0;n<qs.length;n++){
   const q=qs[n].body,s=rs[n].body,e=events[n];need(e.frame===n+1&&e.status===0,"frame monotonic identity/status");
   for(const [x,p]of [[qs[n].whole,e.request],[rs[n].whole,e.response]]){const got=C.pin(x);need(got.bytes===p.bytes&&got.sha256===p.sha256,"complete outer bytes/event hash");}
   need(["HTORCH03","HTINSP01","HTSTOR01","HTOPT066","HTOPT067"].includes(C.string(q.slice(0,8)))&&q64(q,16)===BigInt(q.length),"request original header");
   const count=q64(q,8);need(count*64n<=BigInt(q.length-32)&&C.string(s.slice(0,8))==="HTORSP03"&&q64(s,8)===3n&&q64(s,16)===count&&q64(s,24)===0n,"response full header");
   let at=32;
   for(let j=0;j<Number(count);j++){
    const w=Array.from({length:8},(_,k)=>q64(q,32+64*j+8*k)),op=q64(s,at),error=q64(s,at+8),value=q64(s,at+16),size=q64(s,at+24);at+=32;
    need(op===w[0]&&error===0n&&size<=BigInt(s.length-at),"record correspondence");const payload=s.slice(at,at+Number(size));at+=Number(size);ops[String(op)]=(ops[String(op)]||0)+1;
    need(op!==57n&&op!==58n,"no backward operation");
    if(op===53n){need(value===1n&&size===0n,"full successful public53");audits.push(n+1);}
    if(op===63329n||(op===4n&&(w[1]===20n||w[1]===21n)))norms.push({frame:n+1,words:w,value,payload:C.pin(payload)});
   }
   need(at===s.length,"response exact EOF");
  }
  need(norms.length===2&&audits.length===3&&a.output_handles.length===2&&new Set(a.output_handles).size===2,"exact two normalizations/three audits");
  for(let n=0;n<2;n++){
   const x=norms[n],w=[63329n,1n,BigInt(a.input_handle),BigInt(20+n),BigInt.asUintN(64,BigInt(a.spec.axis)),0n,0n,0n],iv=a.normalization_call_intervals[n];
   need(x.words.every((v,k)=>v===w[k])&&x.value===BigInt(a.output_handles[n])&&x.payload.bytes===0,"exact normalization record full UInt64 signed axis/output");
   need(iv.before<x.frame&&x.frame<=iv.after&&iv.label===["softmax_explicit","logsoftmax_explicit"][n],"normalization interval");
  }
  for(let n=0;n<3;n++){const iv=a.public53[n],fr=audits[n];need(iv.actual_frame===fr&&iv.before<fr&&fr<=iv.after&&iv.label===["initial","softmax_explicit","logsoftmax_explicit"][n],"public53 exact observation interval");for(let k=fr;k<iv.after;k++)need(q64(qs[k].body,8)===1n&&q64(qs[k].body,32)===96n&&q64(qs[k].body,48)===2n,"only trailing classification observation");}
  frameCount+=qs.length;auditCount+=audits.length;normalizations+=norms.length;
  cases.push({case:i,matching:!mismatch,stages:3,frames:qs.length,actual_public53:audits,normalizations:norms.map(x=>({frame:x.frame,words:x.words.map(String),value:String(x.value),payload:x.payload})),opcodes:ops,complete_binary_and_event_association:true,EOF_cleanup_and_no_retry:true});
 }
 need(frameCount===r.frames&&auditCount===r.actual_public53&&normalizations===48,"full aggregate wire counts");
 const passed=cases.filter(x=>x.matching).length,matched=allStages.filter(x=>x.matching).length;
 need(passed===r.passed_cases&&failures.reduce((n,x)=>n+x.differences.length,0)===r.differences,"independent aggregate differences");
 return{schema:"heptatorch.rankn-softmax-native24-independent-original-readback.v1",status:"PASS_COMPLETE_CUSTODY_AND_INDEPENDENT_REPRODUCTION_OF_ORIGINAL_FAIL",original_application_status:r.status,original_exit_code:term.exit_code,original_job:"1a2d8236ff2-2493-35f2",original_REPORT:pin(reportRaw),original_TERMINAL:pin(termRaw),fixed_reference:pin(refRaw),request:pin(requestRaw),complete_archive_members:index.ZIP_members,expanded_bytes:index.expanded_bytes,completed_cases:24,matching_cases:passed,completed_stages:72,matching_stages:matched,difference_fields:r.differences,frames:frameCount,actual_public53:auditCount,actual_normalizations:normalizations,complete_inputs_before_after:348,complete_native_inputs:316,all_cases:cases,all_stages:allStages,failures,numeric_tokens_preserved:true,comparison_tolerance_changed:false,original_execution_replayed:false};
}
