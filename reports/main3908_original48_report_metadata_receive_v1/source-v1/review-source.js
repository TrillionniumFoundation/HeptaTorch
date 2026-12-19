function reviewMain3908Original48MetadataSource(I,O,U){
"use strict";const rows=[];
function need(v,k){if(!v)throw Error("new3908 metadata finite source: "+k);rows.push(k);}
const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
const equal=(a,b)=>canon(a)===canon(b);
const files=O.complete_files,ns=I.namespace,driver=files[ns+"/receive.py"],contract=JSON.parse(files[ns+"/contract.json"]),wf=JSON.parse(files[I.workflow_path]),writer=I.original_producer.complete_archive_writer;
function originalDict(marker){
 const start=writer.indexOf(marker);need(start>=0&&writer.lastIndexOf(marker)===start,"unique original whole dictionary: "+marker);
 let at=writer.indexOf("(",start),level=0,quote=null,esc=false,comment=false,keys=[];
 for(;at<writer.length;at++){
  const c=writer[at];if(comment){if(c==="\n")comment=false;continue;}
  if(quote){if(esc){esc=false;continue;}if(c==="\\"){esc=true;continue;}if(c===quote)quote=null;continue;}
  if(c==="#" ){comment=true;continue;}
  if(c==="'"||c==='"'){quote=c;continue;}
  if("([{".includes(c)){level++;continue;}
  if(")]}".includes(c)){level--;if(level===0)return keys;continue;}
  if(level===1&&/[A-Za-z_]/.test(c)){
   const m=writer.slice(at).match(/^([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)/);
   if(m){keys.push(m[1]);at+=m[0].length-1;}else{const t=writer.slice(at).match(/^[A-Za-z_][A-Za-z0-9_]*/);at+=t[0].length-1;}
  }
 }
 throw Error("unterminated original whole dict");
}
const structures={
 attempt:{marker:"original_attempt = dict(",read:["schema","outcome","exception_type","exception_message","complete_traceback","complete_stdout","complete_stderr","original_global_encoded_cap","original_function_unchanged","original_failure_reclassified","runtime_qualified"]},
 index:{marker:"index = dict(schema=WINDOW_SCHEMA",read:["schema","qualification","window","windows","original_complete_plan","preserved_original_inline_attempt","complete_original_archive_report","original_selected_file_count","original_part_stream_count","original_whole_selected_bytes","original_global_encoded_characters","original_global_encoded_cap","original_global_encoded_predicate_passed","original_failure_reclassified","data_stream_ordinals","complete_streams","unchanged_original_limits","explicit_window_limits","data_plus_whole_plan_plus_whole_index_required","application_bytes_remain_in_original_complete_TAR","host_received_complete_reports","runtime_qualified"]},
 collection:{marker:'result = dict(schema="heptatorch.main3908.original48.complete-window-collection.v1"',read:["schema","status","qualification","original_complete_plan","complete_original_archive_report","preserved_original_inline_attempt","original_global_encoded_characters","original_global_encoded_cap","original_global_predicate_passed","original_global_refusal_preserved","original_failure_reclassified","complete_windows","window_count","complete_original_files","original_part_stream_count","original_whole_selected_bytes","all_original_parts_covered_once","all_window_metadata_counted","all_application_bytes_in_complete_TAR","host_received_complete_reports","runtime_qualified","native_execution_in_transport","Torch_execution_in_transport"]},
 eof:{marker:'eof = dict(status="COMPLETE_MAIN3908_ORIGINAL48_WINDOW_EOF"',read:["status","schema","window","windows","complete_window_index","original_complete_plan","data_stream_ordinals","streams","encoded_characters","encoded_cap","all_indices_counted","original_global_predicate_passed","original_failure_reclassified","qualification"]}
};
const dictionaryFact=[];
for(const[name,v]of Object.entries(structures)){
 const actual=originalDict(v.marker);
 for(const key of v.read)need(actual.includes(key),"producer writes complete "+name+"."+key);
 dictionaryFact.push({name,complete_original_keys:actual,all_receiver_key_reads:v.read});
}
need(driver.includes('with zipfile.ZipFile(path, "r") as archive:')&&!driver.includes("tarfile")&&!driver.includes("gzip."),"metadata ZIP opened without gzip/TAR decoding");
need(driver.includes('sum(row["expanded"] for row in rows) <= contract["limits"]["maximum_expanded_ZIP_total_bytes"]'),"whole aggregate expanded bound checked before metadata extraction");
need(driver.indexOf("metadata_raw, known, window_summary = complete_window_metadata(")<driver.indexOf("whole = Z.whole_zip("),"complete original known identities passed to independent wholeZIP verification");
need(driver.includes('Z.whole_zip(raw, contract["ZIP_members"], known,')&&!driver.includes("output=output"),"all members through EOF without expanded payload retention");
need(driver.includes('set(known) == set(contract["ZIP_members"])'),"all eleven complete ZIP members receive known identities");
need(driver.includes('covered == list(range(len(streams)))'),"complete ordered stream coverage without gaps/duplicates");
need(driver.includes('index["complete_streams"] == [streams[n] for n in ordinals]'),"complete stream objects retained instead of counts");
need(driver.includes('original["original-inline.stdout"] == original["original-inline.stderr"] == b""'),"both complete original empty binary streams retained");
need(driver.includes('R.write_raw(output / ("original-" + name.replace("/", "__")), value)'),"every whole additional original metadata file saved");
need(driver.includes('list(original) == sorted(original)')&&driver.includes('name not in original'),"whole archive manifest exact order and unique original paths");
need(driver.includes('app_groups.setdefault(group, dict(files=0, declared_bytes=0))')&&!driver.includes("case_count == 96"),"application file census derived only from actual manifest");
need(driver.includes('no_qualification_promoted')&&driver.includes('runtime_qualified=False'),"original qualification boundary retained");
need(driver.includes('after = official(R, D, contract, token, output, "after")')&&driver.includes('need(before == after,'),"all complete official custody before and after");
need(driver.includes('final_zip = R.stable_digest(path, contract["zip"], physical)'),"whole exact ZIP rehashed after metadata checks");
need(driver.includes('current == value and state == source[name]["physical"]'),"whole source before-and-after physical custody");
need(driver.includes('except BaseException as error:')&&driver.includes('complete_traceback=traceback.format_exc()')&&driver.includes("\n        raise\n"),"full failure saved without success reclassification");
need(driver.includes('return R.export_complete(D, contract, output)'),"complete unchanged strict12 export API");
need((driver.match(/= load_module\(/g)||[]).length===3&&!driver.includes('load_module("original-archive-writer.py"'),"exact three reviewed modules only; producer writer not executed");
const oldContract=JSON.parse(I.original_receiver.complete_files["contract.json"]);
for(const[k,v]of Object.entries(oldContract.limits))if(k!=="whole_ZIP_bytes")need(contract.limits[k]===v,"unchanged receiver limit "+k);
need(contract.ZIP_members.length===11&&new Set(contract.ZIP_members).size===11,"exact separate eleven-member fixed ZIP");
need(Object.keys(contract.metadata_members).length===8&&Object.values(contract.metadata_members).reduce((a,b)=>a+b,0)<=contract.limits.maximum_selected_total_bytes,"all selected member bounds within original aggregate");
need(contract.metadata_members["original-inline.stdout"]===0&&contract.metadata_members["original-inline.stderr"]===0,"empty streams retained as original selected members");
need(contract.original_TAR_member_count===4467&&contract.original_window_logs.length===2,"known actual metadata count and exact two native window logs");
need(contract.original.run_id===50545500536&&contract.artifact_id===17332949059,"independent current successful original tuple");
need(contract.zip.bytes===174544980&&contract.original_gzip.bytes===170870438,"fixed whole ZIP/gzip exact target extents");
need(equal(contract.original_report_limits,JSON.parse(I.original_producer.complete_window_contract).original_limits)&&equal(contract.original_window_limits,JSON.parse(I.original_producer.complete_window_contract).window_limits),"both complete original producer limit dictionaries unchanged");
need(wf.jobs.receive.steps.length===5&&!wf.jobs.receive.env,"five explicit steps and no job runner env");
need(equal(wf.permissions,{contents:"read",actions:"read"}),"only read permissions");
need(wf.jobs.receive.steps[0].with.ref==="${{ github.sha }}"&&wf.jobs.receive.steps[0].with["persist-credentials"]===false,"exact current receiver checkout without persistent credentials");
for(const i of[2,3]){
 const command=wf.jobs.receive.steps[i].run;
 need(command.includes("python3.12 -I -S -B ")&&command.includes("--source-lock-sha256 "+U.identity(files[ns+"/source-lock.json"]).sha256),"exact source lock and CPython CLI "+i);
 need(command.includes("--phase "+(i===2?"receive":"export")),"explicit independent phase "+i);
}
need(wf.jobs.receive.steps[3].if==="always()"&&wf.jobs.receive.steps[4].if==="always()","full failed receipt export and artifact retained");
const pinMap=JSON.parse(wf.jobs.receive.steps[1].run.match(/^PINS=(.+)$/m)[1]),lock=JSON.parse(files[ns+"/source-lock.json"]);
for(const[name,pin]of Object.entries(pinMap))need(equal(pin,U.identity(files[name])),"current complete workflow source pin "+name);
for(const[name,pin]of Object.entries(lock.files))need(equal(pin,U.identity(files[ns+"/"+name])),"exact current source lock "+name);
for(const name of["original_controller.py","original_download.py","original_zip.py"])need(files[ns+"/"+name]===I.original_receiver.complete_files[name],"entire unchanged reviewed API helper "+name);
need(files[ns+"/original-archive-writer.py"]===I.original_producer.complete_archive_writer,"entire original producer writer retained for source-only inspection");
return{schema:"heptatorch.main3908.original48.metadata-receiver-finite-review.v1",status:"PASS_LIMITED_SOURCE_INTERFACE_ONLY",checks:rows.length,complete_checks:rows,complete_original_dictionary_shapes:dictionaryFact,complete_original_input:U.identity(JSON.stringify(I,null,2)+"\n"),complete_production:O.report.complete_production_roster,Python_executed:false,metadata_received:false,ZIP_received:false,TAR_decoded:false,native_executed:false,Torch_executed:false,full_original_qualification:false};
}