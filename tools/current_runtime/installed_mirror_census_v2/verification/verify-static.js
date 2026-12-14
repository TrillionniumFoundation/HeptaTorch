(function verify(U,x){
const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>U.canon(a)===U.canon(b),raw=sdk=>{need(!sdk.isError,"positive original SDK");return sdk.content.find(r=>r.type==="text").text};
const a=x.original_config,b=x.revised_config,old=x.original_controller,now=x.revised_controller;
need(Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>k in b),"same complete config schema");
need(eq(Object.keys(a).filter(k=>!eq(a[k],b[k])).sort(),["failed_output_expected_payloads","out"]),"only exact CFG changes");
const oldLine="CFG=json.loads("+JSON.stringify(U.canon(a))+")",newLine="CFG=json.loads("+JSON.stringify(U.canon(b))+")";
need(old.split(oldLine).length===2&&old.replace(oldLine,newLine)===now&&now.replace(newLine,oldLine)===old,"whole controller bidirectional single-line replacement");
const lines=t=>t.split("\n"),body=t=>lines(t).filter(l=>!l.startsWith("CFG=json.loads(")).join("\n");
need(body(old)===body(now),"every helper/main/import/guard remains byte-identical");
const req=JSON.parse(JSON.stringify(x.revised_request));req.args[4]=x.original_request.args[4];req.idempotency_key=x.original_request.idempotency_key;
need(eq(req,x.original_request)&&x.revised_request.args[4]===now&&x.original_request.args[4]===old,"only args[4] and new key request difference");
need(x.revised_request.timeout_seconds===600&&x.revised_request.cpu_quota_percent===100&&x.revised_request.memory_max_bytes===1073741824&&eq(x.revised_request.env,{})&&x.Session_timeout_seconds===120,"unchanged resource envelope");
const rec=x.original_failed_reference.files.find(r=>r.path.endsWith("/reference-capsule/reference-inputs.json"));
need(rec&&U.pin(rec.text).sha256===rec.sha256&&U.pin(rec.text).bytes===rec.bytes,"complete immutable original runtime receipt");
const runtime=JSON.parse(rec.text).inputs;need(Object.keys(runtime).length===15,"all15 captured inputs");
const strict=x.original_failed_reference.shared_framework.find(r=>r.path.endsWith("/parameterized_elu_layout_f32/qualify.py"));
const custody=x.original_failed_reference.shared_framework.find(r=>r.path.endsWith("/tests/pinned_reference_custody.py"));
for(const row of [strict,custody])need(row&&U.pin(row.text).sha256===row.sha256&&U.pin(row.text).bytes===row.bytes&&U.pin(row.text).git_blob_sha1===row.git_blob_sha1,"whole unchanged capture source");
need(strict.text.includes('capsule = output / "reference-capsule"')&&strict.text.includes("custody.record_reference(REPOSITORY, capsule, torch, provenance, False)")&&custody.text.includes("destination = out/'reference-inputs'")&&custody.text.includes("(destination/name).write_bytes(raw)"),"original complete capture path rule");
const corrected=JSON.parse(JSON.stringify(a.failed_output_expected_payloads)),moved=[];
for(const [name,row]of Object.entries(runtime)){
 const from="reference-capsule/"+name,to="reference-capsule/reference-inputs/"+name;
 need(eq(corrected[from],{bytes:row.bytes,sha256:row.sha256})&&!(to in corrected),"same complete original runtime payload");
 delete corrected[from];corrected[to]={bytes:row.bytes,sha256:row.sha256};moved.push({name,from,to,bytes:row.bytes,sha256:row.sha256});
}
need(eq(corrected,b.failed_output_expected_payloads)&&Object.keys(corrected).length===90,"entire corrected90 set, no broadening");
const unchanged=Object.keys(a.failed_output_expected_payloads).filter(k=>k in corrected);need(unchanged.length===75&&unchanged.every(k=>eq(a.failed_output_expected_payloads[k],corrected[k])),"75 whole entries unchanged");
need(Object.values(corrected).reduce((s,r)=>s+r.bytes,0)===67681068,"same full90 byte denominator");
const before=raw(x.original_failed_reference.directory_listing.response),after=raw(x.current_listing.response);
need(before===after,"current complete returned listing text byte-equals original17e6e listing");
const listing=after.trim().split("\n").map(l=>l.split("\t")[0]);need(new Set(listing).size===90&&eq(listing.slice().sort(),Object.keys(corrected).sort()),"all returned90 paths exactly match; listing remains gitignore-aware, not a filesystem metadata census");
need(x.independent15.length===15,"all15 independent file_infos");
let sum=0;for(const row of moved){
 const actual=x.independent15.find(r=>r.to===row.to);need(actual&&actual.name===row.name,"unique actual runtime row");
 const sdk=actual.original_info_sdk,text=raw(sdk),info=U.lossless(text);
 need(text===actual.original_info_text&&info.path===a.failed_output+"/"+row.to&&info.size===row.bytes&&info.sha256===row.sha256,"whole file_info binds true destination");
 need(info.mode===384&&info.metadata.mode===384&&info.metadata.link_count===1&&info.metadata.uid===1000&&info.metadata.gid===1000,"actual regular0600 singlelink owner");
 need(typeof info.version==="string"&&info.version.split(":").length===5&&info.version.split(":")[2]===String(row.bytes),"exact uint64 version string retained");
 if(actual.closed_operation){
  const op=JSON.parse(raw(actual.closed_operation.result.response));
  const c=eval(x.transport_codec_text)(),bytes=c.base64(op.data_base64),original=c.ascii(bytes);
  need(op.eof&&op.offset===0&&op.next_offset===op.total_bytes&&bytes.length===op.total_bytes&&U.sha256(Array.from(bytes))===op.result_sha256,"whole immutable original SDK result");
  need(original===actual.closed_operation.original_sdk_serialization&&JSON.parse(original).content[0].text===text,"operation text exact linkage");
 }
 sum+=row.bytes;
}
need(sum===33041633,"all15 original payload bytes");
const H=JSON.parse(x.original_census_H),term=U.lossless(H.terminal_raw),launch=U.lossless(H.launch_raw);
need(eq(H.request,x.original_request)&&H.job_id==="1a2743387c9-10ced-18607"&&launch.job.id===H.job_id&&launch.reused===false,"one exact original18607");
need(term.state==="failed"&&term.exit_code===1&&!term.cancelled&&!term.timed_out&&!term.automatic_retry&&term.output_complete&&term.output_durable&&term.terminal_publication_confirmed,"original failed terminal retained");
need(H.output_pages_raw.length===1,"one whole original page");const page=U.lossless(H.output_pages_raw[0]);
for(const ch of ["stdout","stderr"]){
 const p=page[ch],bytes=U.utf8(p.text);need(p.offset===0&&p.next_offset===p.size&&p.size===term.log_bytes[ch].stored&&p.eof&&bytes.map(n=>n.toString(16).padStart(2,"0")).join("")===p.bytes_hex,"full original "+ch);
}
need(page.stdout.size===0&&page.stderr.size===984&&page.stderr.text.includes("only original expected ordinary failed output files"),"exact original failure location");
const absent=x.new_output_probe.response;need(absent.isError&&absent.content[0].text.includes("FileNotFoundError")&&absent.content[0].text.includes(b.out.split("/").pop())&&!absent.content[0].text.includes("failed with 255"),"positive new output absence, no SSH error inference");
return{schema:"scope.installed-census18607-path-only-successor-static-proof.v1",status:"PASS_STATIC_EXACT15_PATH_CORRECTION",original_H:U.pin(x.original_census_H),original_failed_job:H.job_id,old_census_is_failed:true,
controller_before:U.pin(old),controller_after:U.pin(now),request_canonical_sha256:U.sha256(U.utf8(U.canon(x.revised_request))),Session_timeout_seconds:120,
changed_config_keys:["failed_output_expected_payloads","out"],all_existing_executable_code_unchanged:true,request_changed_fields:["args[4]","idempotency_key"],
complete_original_payload_count:90,complete_original_payload_bytes:67681068,unchanged75:75,exact_relocated15:moved,independent15_bytes:sum,complete_capture_rules_retained:true,
original_two_complete_census_guards_and_modes_unchanged:true,current_missing_set:null,restoration_request:null,Oracle_request:null,new_H_executed:false,
listing_boundary:"Original and current native listings are byte-identical and gitignore-aware. The unchanged whole descriptor census remains required in the new job; no listing-only pass is claimed."};
})