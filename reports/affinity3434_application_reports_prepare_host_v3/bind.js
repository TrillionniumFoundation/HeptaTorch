function bindV2SourceCorrectedHost(input,identity) {
"use strict";
function need(x,n){if(!x)throw Error("corrected prepare host binding: "+n);}
function canon(x){return Array.isArray(x)?"["+x.map(canon).join(",")+"]":x!==null&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);}
const eq=(a,b)=>canon(a)===canon(b),pretty=x=>JSON.stringify(x,null,2)+"\n";
const packet=input.complete_original_host_packet,original=packet.complete_subject,old=original.complete_source;
need(eq(identity(old),{bytes:52286,sha256:"9d53391dd93f8042190c741b4c34482a78b9f851e0570f41cd59fa4b08abaa26"}),"exact old failed-run host factory");
const NS="tools/affinity3434_application_reports_prepare_v2",WF=".github/workflows/hia-affinity3434-application-report-prepare-v2.yml";
const correction=input.complete_source_correction;
need(correction.schema==="heptatorch.affinity3434.prepare-v2.source-shape-correction.complete.v1"&&correction.complete_expected_report.original_failed_run===50404835444&&correction.complete_changed_files.length===5,"fixed source correction package");
const expectedChanges=[
 [NS+"/README.md",{bytes:7937,sha256:"6a0675dbd0a602627888c23ffd528fd621e3e7eb7f55f01e33037972d70efbbe"}],
 [NS+"/receive.py",{bytes:76557,sha256:"53832a1109673077254fb41091f560e6d645bb3a1de973a059acf1c9f460d50e"}],
 [NS+"/receiver-derivation.json",{bytes:95152,sha256:"294de497db997b3488c36981c39ff9df0720a808d7c49273bfcdbaddaafcf879"}],
 [NS+"/source-lock.json",{bytes:4770,sha256:"85649b4d8ab41a142780e44e1302ff7b454efb9b0370595dcfd6557ac4f12d0d"}],
 [WF,{bytes:13677,sha256:"82f653a6b1b716ab48c068933a560ec734bde94a006ca24b61935f6160fd9334"}]
];
need(eq(correction.complete_changed_files.map(r=>[r.path,identity(r.content)]),expectedChanges),"exact five complete corrected files");
need(typeof input.complete_official_new_run==="string"&&input.complete_official_new_run.length>0,"complete actual new official run required, never a guessed run");
const run=JSON.parse(input.complete_official_new_run),publication=input.actual_published_head;
need(typeof publication==="string"&&/^[0-9a-f]{40}$/.test(publication)&&publication!=="92c8e9334f58983e8cbb0e1d9d820a61ae5e0f64","new actual publication head");
need(Number.isSafeInteger(run.id)&&run.id>0&&run.id!==50404835444&&run.id!==50383691952&&run.head_sha===publication&&run.path===WF&&run.run_attempt===1&&run.event==="push"&&run.head_branch==="hia/continuation-20261215"&&run.repository?.full_name==="TrillionniumFoundation/HeptaTorch"&&run.repository?.id===1458991568&&["queued","in_progress","completed"].includes(run.status),"observed new receiving run bound to exact published workflow");
const sources={...original.complete_source_inputs},index=JSON.parse(JSON.stringify(original.source_input_index));
need(index.file_count===31&&index.files.length===31&&Object.keys(sources).length===31,"all31 original source inputs");
need(eq(identity(pretty(original.source_input_index)),{bytes:12476,sha256:"0a1a2613f02109ca5c3332f74ed9dcc03743f8a490856b8d2d5c1c6de25144aa"}),"whole original immutable source index");
const oldPinsStart=old.indexOf("const PINS=")+11,oldPinsEnd=old.indexOf(";\nfor(const p of Object.values(PINS))",oldPinsStart),oldPins=JSON.parse(old.slice(oldPinsStart,oldPinsEnd));
need(eq(Object.keys(sources).sort(),Object.keys(oldPins).sort()),"all and only exact original31 sources");
for(const[name,pin]of Object.entries(oldPins))need(eq(identity(sources[name]),pin),"whole independently fixed original source "+name);
need(Array.isArray(input.complete_published_changed_files)&&input.complete_published_changed_files.length===5,"five complete fixed-commit remote publication readbacks");
const reads=new Map(input.complete_published_changed_files.map(r=>[r.path,r]));need(reads.size===5,"distinct publication paths");
for(const r of correction.complete_changed_files){
 const read=reads.get(r.path);
 need(read&&read.commit===publication&&typeof read.blob==="string"&&/^[0-9a-f]{40}$/.test(read.blob)&&read.content===r.content&&eq(identity(read.content),r.identity),"whole corrected file from actual publication "+r.path);
 const at=index.files.findIndex(x=>x.path===r.path);need(at>=0,"original host input exists "+r.path);
 sources[r.path]=r.content;index.files[at]={...index.files[at],blob:read.blob,...identity(read.content),origin_commit:publication,whole_remote_readback:true};
}
index.receiving_run=run.id;index.receiving_head=publication;
const pins={};for(const r of index.files){need(typeof sources[r.path]==="string"&&eq(identity(sources[r.path]),{bytes:r.bytes,sha256:r.sha256}),"complete final31 source pin "+r.path);pins[r.path]={bytes:r.bytes,sha256:r.sha256};}
const a=old.indexOf("const PINS="),b=old.indexOf(";\nfor(const p of Object.values(PINS))",a);need(a>=0&&b>a,"unique complete pins constant");
const beforePins=old.slice(a,b+1),afterPins="const PINS="+JSON.stringify(pins,null,2)+";";
const beforeReceiving='const RECEIVING=Object.freeze({run_id:50404835444,head:"92c8e9334f58983e8cbb0e1d9d820a61ae5e0f64"});';
const afterReceiving="const RECEIVING=Object.freeze({run_id:"+run.id+',head:"'+publication+'"});';
let source=old;const edits=[];
for(const [label,before,after]of [["exact corrected31 complete source pins",beforePins,afterPins],["observed single new run and publication head",beforeReceiving,afterReceiving]]){
 need(source.split(before).length===2&&source.split(after).length===1,"single source delta "+label);
 const start=source.indexOf(before),out=source.replace(before,after);
 need(out.replace(after,before)===source&&out.slice(0,start)+before+out.slice(start+after.length)===source,"whole global and coordinate inverse "+label);
 edits.push({label,before,after,input:identity(source),output:identity(out),position:start,count:1});source=out;
}
const beforeFunctions=[...old.matchAll(/^(?:async )?function (\w+)\(/gm)].filter(r=>r[1]!=="createAffinity3434PrepareV2Host");
for(let i=0;i<beforeFunctions.length;i++){
 const name=beforeFunctions[i][1],start=beforeFunctions[i].index,end=i+1<beforeFunctions.length?beforeFunctions[i+1].index:old.indexOf("\nreturn Object.freeze",start);
 const body=old.slice(start,end),at=source.indexOf(body);need(at>=0&&source.split(body).length===2,"entire unchanged host function "+name);
}
const host=new Function("return ("+source+");")()(identity),admitted=host.admitSources(sources);
need(admitted.status==="PASS_COMPLETE_FIXED_PREPARE_HOST_SOURCE_ONLY"&&admitted.complete_input_count===31&&admitted.actual_diagnostics_received===false&&admitted.all_original_reports_received===false&&admitted.qualification==="HOLD","actual source admission only");
return {complete_source:source,source_identity:identity(source),complete_source_inputs:sources,source_input_index:index,source_input_index_text:pretty(index),whole_source_edits:edits,complete_source_admission:admitted,observed_official_run_identity:identity(input.complete_official_new_run),observed_receiving_run:run.id,observed_receiving_head:publication,observed_status:run.status,observed_conclusion:run.conclusion,complete_fixed_publication_readback:input.complete_published_changed_files.map(({content,...r})=>({...r,identity:identity(content)})),unchanged_whole_host_function_count:beforeFunctions.length,actual_receive_called:false,actual_diagnostics_received:false,full_original_report_intervals_received:false,qualification:"HOLD"};
}
