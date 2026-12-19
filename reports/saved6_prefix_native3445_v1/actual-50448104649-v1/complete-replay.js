async function replaySaved6Native3445Actual(rawByPath){
"use strict";
function need(v,m){if(!v)throw Error("Saved6 complete actual replay: "+m);}
need(typeof rawByPath["primitives/identity.js"]==="string","complete identity source");
const I=new Function(rawByPath["primitives/identity.js"])();
need(I.identity(rawByPath["primitives/identity.js"]).sha256==="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565","fixed whole identity implementation");
const checks=[];
function ck(v,m){need(v,m);checks.push({label:m,pass:true});}
function pin(raw,p,label){const id=I.identity(raw);ck(id.bytes===p.bytes&&id.sha256===p.sha256,label);return id;}
const mraw=rawByPath["complete-replay-inputs.json"];
pin(mraw,{bytes:60600,sha256:"28aef6a2231f31d479e755cea5cdd7613bc3148aa135345aa24d2598fc22793c"},"whole final129-input manifest");
const manifest=JSON.parse(mraw);
ck(manifest.complete_files.length===129&&new Set(manifest.complete_files.map(x=>x.path)).size===129,"all129 unique complete input records");
for(const row of manifest.complete_files){ck(typeof rawByPath[row.path]==="string","full frozen input "+row.path);pin(rawByPath[row.path],row,"whole input bytes "+row.path);}
const parse=new Function(rawByPath["primitives/strict-json.js"])();
function doc(path){const p=parse(rawByPath[path]);ck(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,"strict entire saved JSON "+path);return p.value;}
const prep=doc("semantic-source-preparation.json"),d=prep.original_native_reviewer;
let original=d.original_source_body,current=original;
pin(current,d.original,"complete original native report checker");
for(const e of d.complete_edits){pin(current,e.before_source,"complete forward reader stage before "+e.label);ck(current.slice(e.at,e.at+e.before.length)===e.before&&current.split(e.before).length===2,"exact source edit context "+e.label);current=current.slice(0,e.at)+e.after+current.slice(e.at+e.before.length);pin(current,e.after_source,"complete forward reader stage after "+e.label);}
ck(current===d.candidate_source_body&&current===rawByPath["semantic-native-base.js"],"whole38-edit current native reviewer");
let global=current,coordinate=current;
for(const e of [...d.complete_edits].reverse()){ck(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"both inverse reader contexts "+e.label);global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);}
ck(global===original&&coordinate===original,"whole original native reviewer double inverse");
ck(prep.complete_additional_report_reviewer===rawByPath["semantic-source-and-report-closure.js"],"original unexecuted closure source");
let ext=prep.complete_additional_report_reviewer;
for(const [path,want]of [["semantic-reader-correction.json","semantic-source-and-report-closure-v2.js"],["semantic-expected-build-field-correction.json","semantic-source-and-report-closure-v3.js"],["semantic-legacy-input-wrapper-correction.json","semantic-source-and-report-closure-v4.js"]]){
 const r=doc(path),start=ext;pin(start,r.original,"whole exact reader correction parent "+path);
 for(const e of r.complete_edits){ck(ext.slice(e.at,e.at+e.before.length)===e.before&&ext.split(e.before).length===2,"unique actual schema correction "+path);ext=ext.slice(0,e.at)+e.after+ext.slice(e.at+e.before.length);}
 pin(ext,r.candidate,"whole exact reader correction result "+path);ck(ext===rawByPath[want],"complete frozen current corrected reviewer "+path);
 let g=ext,c=ext;for(const e of [...r.complete_edits].reverse()){ck(g.split(e.after).length===2&&c.slice(e.at,e.at+e.after.length)===e.after,"exact actual correction inverse "+path);g=g.replace(e.after,e.before);c=c.slice(0,e.at)+e.before+c.slice(e.at+e.after.length);}ck(g===start&&c===start,"full actual correction double inverse "+path);
}
const index=doc("official/job-log-index.json");let log="",offset=0;
for(const [ordinal,row]of index.complete_parts.entries()){ck(row.ordinal===ordinal&&row.offset===offset,"exact original log part ordinal/offset "+ordinal);pin(rawByPath[row.path],row,"whole log part "+ordinal);log+=rawByPath[row.path];offset+=row.bytes;}
pin(log,index.whole_log,"whole actual original3252578-byte job log");
const saved=doc("transport-receipt.json"),receiver=new Function(rawByPath["receiver.js"]+"\nreturn receiveSaved6Native3445Actual;")();
const codec=new Function(rawByPath["primitives/codec.js"])(),utf8=new Function(rawByPath["primitives/strict-utf8.js"]+"\nreturn createStrictUtf8();")(),makeChunkReader=new Function(rawByPath["primitives/original-chunk-receiver.js"]+"\nreturn createShort32FailureReceiver;")();
const transport=await receiver({run_raw:rawByPath["official/run.json"],jobs_raw:rawByPath["official/jobs.json"],artifacts_raw:rawByPath["official/artifacts.json"],log_raw:log,workflow_raw:rawByPath["producer/workflow"]},{identity:I,parse,codec,utf8,makeChunkReader},async row=>{
 const prior=saved.complete_persisted_streams[row.ordinal];ck(prior&&prior.ordinal===row.ordinal&&prior.original_member===row.member&&prior.original_path===row.path&&prior.group===row.group,"whole exact saved stream ordinal "+row.ordinal);
 ck(rawByPath[prior.path]===row.raw,"full decoded bytes equal remote-readback payload "+row.ordinal);pin(row.raw,prior,"whole original saved stream "+row.ordinal);return prior;
});
const tr=JSON.stringify(transport.report,null,2)+"\n";
ck(tr===rawByPath["transport-receipt.json"],"whole original929-check actual transport receipt reproduced");
const nativeBase=new Function(rawByPath["semantic-native-base.js"]+"\nreturn reviewActualSaved6Native3445Base;")(),closure=new Function(ext+"\nreturn reviewSaved6ActualReportClosure;")();
const semantic=closure(transport,{contract_raw:rawByPath["producer/contract.json"],workflow_raw:rawByPath["producer/workflow"],run_raw:rawByPath["official/run.json"],jobs_raw:rawByPath["official/jobs.json"],partitioner_raw:rawByPath["producer/partition_portable.py"]},I,parse,nativeBase);
const sr=JSON.stringify(semantic,null,2)+"\n";
ck(sr===rawByPath["semantic-final-report.json"]&&semantic.checks===13205,"whole13205-check actual semantic result reproduced");
for(let n=1;n<=3;n++){const failure=doc("semantic-attempt"+n+"-failure.json");ck(failure.status==="FAIL_ACTUAL_REPORT_READER"&&failure.attempt===n&&failure.original_data_unchanged&&failure.transport_result_unchanged,"original host reader failure preserved "+n);}
return {schema:"heptatorch.saved6-native3445.complete-independent-replay-result.v1",status:"PASS_COMPLETE_FROZEN_ACTUAL_RECEIPT_REPLAY",checks:checks.length,complete_checks:checks,complete_input_count:129,complete_input_bytes:manifest.complete_bytes,transport_checks:transport.report.checks,semantic_checks:semantic.checks,complete_transport_receipt:I.identity(tr),complete_semantic_report:I.identity(sr),source:semantic.source,Owner:semantic.Owner,native_image_reported:semantic.actual_reported_image,reported_native_children:128,reported_physical_comparisons:130,all90_original_streams_equal:true,original_failure_reports_preserved:true,actual_ELF_bytes_received:false,original_ZIP_or_TAR_downloaded:false,new_native_executed:false,new_Torch_executed:false,qualification:"HOLD"};
}
