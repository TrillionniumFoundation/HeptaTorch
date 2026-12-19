function createStreamedLinkerFailureReceiver(U, codec, parseJSON, streamingSHA256, UTF8, transportFactory) {
  "use strict";
  const identity=U.identity, R=transportFactory(identity,codec,parseJSON,streamingSHA256);
  const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
  const expected={run:50450120809,attempt:1,job:155666110968,head:"45caa9fa0efead05028cb1b1480abf4888e3f765",workflow:460078825,artifact:17295194696};
  const pins={
    run:{bytes:14298,sha256:"7b087b86cf59ac893912b088fd02dbf81aba4c7374217115269cd5241b68956a"},
    jobs:{bytes:4972,sha256:"a71d86fa06e669681e3384871d8c5fef78fbd115959353fc630d087e63dd0c60"},
    artifacts:{bytes:787,sha256:"d252a2731c9238f6059764aae22c2520c3dfd22829719bef86e367c8091b564b"},
    log:{bytes:730308,sha256:"35c5b0552914494a31049896081dba9d246de001d560aad08bb217bc64dde8e3"}
  };
  const checks=[];
  function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
  function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
  function same(a,b,label){need(JSON.stringify(norm(a))===JSON.stringify(norm(b)),label);}
  function fact(x,max,label){need(x&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&x.bytes<=max&&/^[0-9a-f]{64}$/.test(x.sha256),label);}
  function prepare(input){
    for(const [name,pin]of Object.entries(pins)){need(typeof input[name]==="string","complete original "+name);same(identity(input[name]),pin,"whole actual "+name+" byte/SHA identity");}
    const run=parseJSON(input.run).value,jobs=parseJSON(input.jobs).value,artifacts=parseJSON(input.artifacts).value;
    need(run.id===expected.run&&run.run_attempt===1&&run.head_sha===expected.head&&run.workflow_id===expected.workflow
      &&run.status==="completed"&&run.conclusion==="failure"&&run.event==="push","official immutable failed push run");
    need(jobs.total_count===1&&jobs.jobs.length===1,"complete one-job official population");
    const job=jobs.jobs[0];
    need(job.id===expected.job&&job.run_id===expected.run&&job.run_attempt===1&&job.head_sha===expected.head
      &&job.status==="completed"&&job.conclusion==="failure","official terminal failed job binding");
    const failed=job.steps.filter(s=>s.conclusion==="failure");
    need(failed.length===1&&failed[0].number===11,"exact first and sole failed behavior step11");
    for(let n=1;n<=16;n++){const s=job.steps.filter(s=>s.number===n);need(s.length===1&&s[0].status==="completed"
      &&s[0].conclusion===(n===11?"failure":n===15?"skipped":"success"),"complete original official step "+n);}
    same(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,30,31,32,33],"whole actual step ordinal census");
    need(job.steps.filter(s=>s.number>=30).every(s=>s.status==="completed"&&s.conclusion==="success"),"all official final post steps");
    need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete original artifact metadata population");
    const artifact=artifacts.artifacts[0];
    need(artifact.id===expected.artifact&&artifact.size_in_bytes===78168388
      &&artifact.digest==="sha256:baaf8c5723c91fe90bd1bdaecf673d99008ce36294f12a58973ea54179cf2606"
      &&artifact.expired===false&&artifact.workflow_run.id===expected.run&&artifact.workflow_run.head_sha===expected.head,
      "original uploaded ZIP metadata only; no ZIP download claim");
    const rows=R.records(input.log),chunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
    const summaries=rows.filter(r=>r.value.status==="PASS_COMPLETE_STREAMED_LINKER_REPORT_EXPORT");
    need(summaries.length===1,"one complete export summary");
    const summary=summaries[0].value;
    need(summary.complete_files===68&&summary.streams===69&&summary.whole_selected_bytes===6482894
      &&summary.encoded_characters===593256&&summary.qualification==="TRANSPORT_ONLY"&&summary.earlier_failures_unchanged===true,
      "exact original export outcome and retained failure");
    fact(summary.plan,1048576,"complete bounded plan identity");
    const d=R.decodeChunks(rows,"streamed-linker-complete-export-plan.json","streamed-linker-complete-report-index",summary.plan,format);
    const planRaw=UTF8.decode(d.bytes),plan=parseJSON(planRaw).value;
    same(identity(planRaw),summary.plan,"lossless full UTF8 plan");
    need(plan.schema==="heptatorch.streamed-linker.complete-report-export-plan.v1"&&plan.qualification==="TRANSPORT_ONLY"
      &&plan.all_whole_file_bytes_retained===true&&plan.no_native_execution_in_export===true&&plan.no_qualification_promoted===true,
      "original plan schema and no application qualification transfer");
    same([plan.raw_part_bytes,plan.original_raw_stream_cap,plan.original_global_encoded_character_cap,plan.original_chunk_characters],
      [900000,1048576,4194304,16384],"all unchanged original transport caps");
    same(plan.missing_intended_reports,[],"no intended original report missing");
    need(plan.complete_files.length===68&&plan.complete_part_streams===68&&plan.whole_selected_bytes===6482894,
      "whole selected-file and stream census");
    const paths=plan.complete_files.map(f=>f.path);
    need(new Set(paths).size===paths.length&&paths.every(p=>typeof p==="string"&&p&&!p.startsWith("/")
      &&p.split("/").every(x=>x&&x!=="."&&x!=="..")&&!p.includes("\\")),"unique canonical original relative report names");
    same(paths,[...paths].sort(),"complete producer sorted report order");
    let totalRaw=0,totalEncoded=4*Math.ceil(d.proof.compressed_identity.bytes/3),partCount=0;
    const sequence=[{member:"streamed-linker-complete-export-plan.json",role:"streamed-linker-complete-report-index",chunks:d.proof.chunks}];
    for(const f of plan.complete_files){
      fact(f.complete_identity,16<<20,"original whole file bounded identity "+f.path);totalRaw+=f.complete_identity.bytes;
      need(totalRaw<=(64<<20),"unchanged total selected raw cap");
      need(f.complete_original_physical&&f.complete_original_physical.st_size===f.complete_identity.bytes,
        "complete original physical size retained "+f.path);
      need(Array.isArray(f.complete_parts)&&f.complete_parts.length>=1,"all original file parts present");
      let at=0;
      for(let k=0;k<f.complete_parts.length;k++){
        const p=f.complete_parts[k];fact(p.complete_identity,900000,"complete raw part bound");
        fact(p.compressed_identity,4194304,"complete compressed part bound");
        need(p.part_index===k&&p.start===at&&p.end_exclusive===at+p.complete_identity.bytes
          &&p.member==="reports/"+f.path+".part-"+String(k).padStart(4,"0")+".utf8"
          &&p.role==="streamed-linker-complete-report-part","exact original UTF8 part naming and contiguous range");
        need(f.complete_identity.bytes===0?f.complete_parts.length===1&&p.complete_identity.bytes===0:p.complete_identity.bytes>0,
          "original empty file retains its unique whole zero-byte part");
        need(p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3)&&p.compressed_identity.bytes>=6,
          "exact Base64 length including nonempty zlib for empty raw");
        sequence.push({member:p.member,role:p.role,chunks:Math.ceil(p.encoded_characters/16384)});
        at=p.end_exclusive;totalEncoded+=p.encoded_characters;partCount++;
      }
      need(at===f.complete_identity.bytes,"complete original whole file extent "+f.path);
    }
    need(totalRaw===plan.whole_selected_bytes&&partCount===plan.complete_part_streams
      &&totalEncoded===summary.encoded_characters&&totalEncoded<=4194304,"whole raw/encoded original census and caps");
    need(new Set(sequence.map(x=>x.member)).size===sequence.length,"no stream name aliases");
    const expectedPopulation=sequence.flatMap(s=>Array.from({length:s.chunks},(_,i)=>({member:s.member,role:s.role,index:i})));
    need(chunks.length===87&&expectedPopulation.length===chunks.length,"all87 actual chunks received");
    for(let i=0;i<chunks.length;i++){
      const c=chunks[i],e=expectedPopulation[i];
      need(c.value.original_member===e.member&&c.value.role===e.role&&c.value.chunk_index===e.index
        &&(i===0||c.line>chunks[i-1].line),"global original chunk/stream order "+i);
    }
    need(summaries[0].line>chunks[chunks.length-1].line,"complete final export summary follows every chunk");
    return{rows,plan,planRaw,summary,plan_proof:d.proof,run,job,artifact,globalChecks:[...checks]};
  }
  function decodeFile(prepared,file){
    let raw="",at=0;const proofs=[];
    for(const part of file.complete_parts){
      const d=R.decodeChunks(prepared.rows,part.member,part.role,part.complete_identity,format);
      same(d.proof.compressed_identity,part.compressed_identity,"whole original compressed identity");
      const text=UTF8.decode(d.bytes);same(identity(text),part.complete_identity,"lossless strict UTF8 original part");
      need(at===part.start,"actual decoded whole range starts contiguously");at+=d.bytes.length;raw+=text;proofs.push(d.proof);
    }
    need(at===file.complete_identity.bytes,"actual decoded whole file length");
    same(identity(raw),file.complete_identity,"complete original whole decoded file SHA");
    return{raw,proof:{path:file.path,complete_identity:file.complete_identity,
      complete_original_physical:file.complete_original_physical,complete_parts:file.complete_parts,transport:proofs,
      whole_file_SHA256_recomputed:true,strict_UTF8_roundtrip:true}};
  }
  function finish(prepared,received){
    same(received.map(r=>r.path),prepared.plan.complete_files.map(f=>f.path),"every original whole decoded file retained in order");
    for(let i=0;i<received.length;i++){
      same(received[i].complete_identity,prepared.plan.complete_files[i].complete_identity,"whole report custody equality "+i);
      need(received[i].whole_file_SHA256_recomputed===true&&received[i].strict_UTF8_roundtrip===true,"complete actual decode proof "+i);
      const p=received[i].origin;
      need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha),"immutable whole original report blob "+i);
      same({bytes:p.bytes,sha256:p.sha256},received[i].complete_identity,"immutable whole blob equality "+i);
    }
    return{schema:"heptatorch.streamed-linker.failed-run-complete-receipt.v1",
      status:"PASS_COMPLETE_ORIGINAL_REPORT_TRANSPORT_FAILURE_PRESERVED",qualification:"TRANSPORT_ONLY",
      official:expected,official_run_conclusion:"failure",official_job_conclusion:"failure",
      whole_input_identities:pins,original_zip_metadata:{artifact_id:prepared.artifact.id,bytes:prepared.artifact.size_in_bytes,digest:prepared.artifact.digest},
      original_ZIP_downloaded:false,original_TAR_downloaded:false,original_native_outcome_reclassified:false,
      receiver_native_executed:false,receiver_HIA_executed:false,receiver_Python_executed:false,receiver_Torch_executed:false,
      complete_original_export_summary:prepared.summary,complete_original_plan:prepared.plan,
      complete_index_transport:prepared.plan_proof,complete_received_original_reports:received,
      complete_checks:[...checks],checks:checks.length};
  }
  return{prepare,decodeFile,finish};
}