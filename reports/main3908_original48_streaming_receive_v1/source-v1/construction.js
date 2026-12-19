function generateMain3908Fixed1071Streaming(input,U){
 const checks=[];function need(ok,why){if(!ok)throw Error("fixed1071 construction: "+why);checks.push(why);}
 const NS="tools/main3908_original48_streaming_receive_v1",WP=".github/workflows/hia-main3908-original48-streaming-receive.yml";
 const originals=input.complete_original_sources,templates=input.complete_templates,files={};
 const fixedParents={
 "original_controller.py":{bytes:44356,sha256:"08f4b831f63da8273513e3724547c096ae7e26ca3600be352ec8d3556f60b171"},
 "original_download.py":{bytes:51045,sha256:"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"},
 "original_zip.py":{bytes:37225,sha256:"8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"},
 "archive_reader.py":{bytes:15702,sha256:"42be400238195b80275effb453bf2b48b894d00e25592cf4fcad1daf8ddd29f1"}};
 for(const [name,pin] of Object.entries(fixedParents))need(JSON.stringify(U.identity(originals[name]))===JSON.stringify(pin),"whole unchanged original helper "+name);
 for(const [name,raw] of Object.entries(originals)){need(typeof raw==="string"&&!name.includes("/"),"complete original input "+name);files[NS+"/"+name]=raw;}
 for(const [name,raw] of Object.entries(templates)){need(typeof raw==="string"&&!name.includes("/")&&!(name in originals),"complete independent source "+name);files[NS+"/"+name]=raw;}
 const parseJSON=new Function(input.complete_lossless_json_source)();
 const select=new Function(input.complete_selection_generator+";return makeMain3908Original48FixedSelection;")();
 const selection=select(originals["original-complete-archive.json"],originals["original-complete-export-plan.json"],U,parseJSON);
 files[NS+"/fixed-selection.json"]=JSON.stringify(selection,null,2)+"\n";
 const contract=JSON.parse(templates["contract.json"]),old=JSON.parse(input.complete_parent_metadata_contract);
 need(JSON.stringify(U.identity(files[NS+"/fixed-selection.json"]))===JSON.stringify(contract.fixed_selection),"whole fixed selection identity rebuilt from actual4467 manifest");
 for(const row of selection.complete_ordered_originals){
  need(row.ordinal>=0&&row.ordinal<1071&&row.raw_part_bytes===675000,"exact arbitrary-byte original "+row.path);
  let at=0;for(let i=0;i<row.complete_raw_part_count;i++){const end=Math.min(at+675000,row.identity.bytes);need(at<=end&&end-at<=675000,"complete fixed original range "+row.ordinal+"/"+i);at=end;}
  need(at===row.identity.bytes,"entire original EOF "+row.path);
 }
 for(const name of Object.keys(old.limits))need(contract.limits[name]===old.limits[name],"unchanged original source limit "+name);
 for(const k of ["original","zip","ZIP_members","original_gzip","original_collection","original_window_logs","original_TAR_member_count","original_report_limits","original_window_limits"])
  need(JSON.stringify(contract[k])===JSON.stringify(old[k]),"complete original source contract "+k);
 need(contract.limits.maximum_windows===64&&contract.limits.maximum_process_address_space_bytes===536870912,"original window count limit and explicit new address-space cap");
 need(contract.original16MiB_global_file_predicate_passed===false&&contract.original64MiB_global_selected_predicate_passed===false&&contract.original4MiB_global_inline_predicate_passed===false,"all historical global refusals explicit");
 need(contract.actual_window_count===null&&contract.actual_new_encoded_bytes===null&&contract.runtime_qualified===false,"no invented actual new window census or qualification");
 const guard='    need(type(raw) is bytes and len(raw) >= 22, "whole ordinary ZIP byte string")';
 const mapped='    need(isinstance(raw, mmap.mmap) and len(raw) >= 22, "whole fixed read-only memory-mapped ZIP extent")';
 need(originals["original_zip.py"].split(guard).length===2&&templates["zip_directory.py"]==="import mmap\n"+originals["original_zip.py"].replace(guard,mapped),"complete one-type-guard and one-import ZIP derivation");
 need(templates["zip_directory.py"].slice("import mmap\n".length).replace(mapped,guard)===originals["original_zip.py"],"entire original ZIP source inverse");
 function definition(raw,name){const at=raw.indexOf("def "+name+"("),end=raw.indexOf("\ndef ",at+1);need(at>=0,"complete function "+name);return raw.slice(at,end<0?raw.length:end).trimEnd();}
 need(definition(templates["receive.py"],"official")===definition(input.complete_parent_metadata_driver,"official"),"entire original official run/job/artifact binding function unchanged");
 const clauses={
 "stream_archive.py":["IO = 1048576","ACCESS_READ","Z.zip_directory(mapped","decoder.unconsumed_tail","decoder.unused_data","decoder.flush() == b\"\"","A.consume_tar(","os.chmod(target","whole_selected_bytes_in_memory=False"],
 "transport.py":["RAW_PART = 675000","DATA_RAW_ALLOCATION = MAX_SELECTED - 2 * RAW_PART","MAX_STREAM = 1048576","MAX_ENCODED = 4194304","DATA_ALLOCATION = 3145728","INDEX_ALLOCATION = 524288","DELIVERY_ALLOCATION = 524288","MAX_FILES = 256","MAX_WINDOWS = 64","D.binary_chunks(member, raw, role)","original16MiB_global_predicate_passed=False","complete_file_bytes_referenced","source[\"actual_path\"].open(\"rb\")","sum(len(f[\"complete_parts\"]) for f in files[:1071]) == 1301"],
 "delivery.py":["recovery/window-","complete_handoff_readbacks=readbacks","before_official[\"fixed_binding\"] == after_official[\"fixed_binding\"]","base64.b64decode(encoded, validate=True)","decoder.decompress(compressed, T.RAW_PART + 1)","whole_original_file_completion_requires_all_parts=True","full_native_or_application_qualification=False"],
 "receive.py":["resource.setrlimit(resource.RLIMIT_AS, (memory, memory))","signal.signal(signal.SIGTERM","complete_generated","native_or_Torch_executed=False","export-window-failure"],
 "check.py":["len(files) == 1071 and len(intervals) == 1301","len(rejected) == 8","original_ZIP_or_TAR_read=False"]
 };
 clauses["receive.py"]=clauses["receive.py"].filter(x=>x!=="complete_generated");
 for(const [name,items] of Object.entries(clauses))for(const s of items)need(templates[name].includes(s),"exact bounded interface "+name+" / "+s);
 for(const name of ["receive.py","stream_archive.py","transport.py","delivery.py","check.py"])need(!/\b(?:subprocess|ctypes|numpy|pickle)\b/.test(templates[name]),"no native/archived-code execution mechanism in new "+name);
 const lock={schema:"heptatorch.main3908.original48.fixed1071-streaming-source-lock.v1",files:{}};
 for(const name of Object.keys(files).sort())lock.files[name.slice(NS.length+1)]=U.identity(files[name]);
 files[NS+"/source-lock.json"]=JSON.stringify(lock,null,2)+"\n";
 const lp=U.identity(files[NS+"/source-lock.json"]),pins={};for(const [path,raw] of Object.entries(files))pins[path]=U.identity(raw);
 const oldWF=JSON.parse(input.complete_parent_workflow);
 const checkout=JSON.parse(JSON.stringify(oldWF.jobs.receive.steps[0]));checkout.name="Checkout exact complete fixed1071 streaming receiver";checkout.with["sparse-checkout"]=NS+"\n"+WP;
 let preflight=oldWF.jobs.receive.steps[1].run.replace(/^PINS=.*$/m,"PINS="+JSON.stringify(pins)).replace("PASS_COMPLETE_FIXED_NATIVE3908_ORIGINAL48_METADATA_SOURCE_ONLY","PASS_COMPLETE_FIXED1071_STREAMING_SOURCE_ONLY");
 const admit={name:"Admit all complete source files and exact CPython before any original bytes",id:"source",run:preflight};
 const base='python3.12 -I -S -B '+NS+'/receive.py --source-lock-sha256 '+lp.sha256+' --cache "$RUNNER_TEMP/hia-main3908-original48-streaming-cache" --handoff "$RUNNER_TEMP/hia-main3908-original48-streaming-handoff"';
 const check='python3.12 -I -S -B '+NS+'/check.py --source-lock-sha256 '+lp.sha256;
 const prefix="set -euo pipefail\n",upload="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02";
 const outputs={};for(const k of ["matrix","plan_sha","collection_sha","handoff_sha","window_count"])outputs[k]="${{ steps.prepare.outputs."+k+" }}";
 outputs.artifact_id="${{ steps.handoff.outputs.artifact-id }}";outputs.artifact_digest="${{ steps.handoff.outputs.artifact-digest }}";
 const prep={ "runs-on":"ubuntu-24.04","timeout-minutes":45,outputs,steps:[
  checkout,admit,
  {name:"Check every original interval and exact oversized metadata refusals",id:"check",run:prefix+check+' --output "$RUNNER_TEMP/hia-main3908-original48-streaming-receive/checks-prepare"\n'},
  {name:"Read original ZIP and entire TAR once; prepare all1071 originals",id:"prepare",env:{GH_TOKEN:"${{ github.token }}"},run:prefix+base+' --phase prepare --output "$RUNNER_TEMP/hia-main3908-original48-streaming-receive/prepare"\n'},
  {name:"Export complete measured plan and success or failure metadata",if:"always() && steps.source.outcome == 'success' && steps.prepare.outcome != 'skipped'",run:prefix+base+' --phase export-prepare --output "$RUNNER_TEMP/hia-main3908-original48-streaming-receive/prepare"\n'},
  {name:"Preserve the complete or partial same-run handoff",id:"handoff",if:"always() && steps.source.outcome == 'success' && steps.prepare.outcome != 'skipped'",uses:upload,with:{name:"hia-main3908-original48-streaming-handoff-${{ github.run_id }}-${{ github.run_attempt }}",path:"${{ runner.temp }}/hia-main3908-original48-streaming-handoff","include-hidden-files":true,"if-no-files-found":"error","retention-days":30}},
  {name:"Always preserve complete source/prepare/failure evidence",if:"always()",uses:upload,with:{name:"hia-main3908-original48-streaming-prepare-${{ github.run_id }}-${{ github.run_attempt }}",path:"${{ runner.temp }}/hia-main3908-original48-streaming-receive","include-hidden-files":true,"if-no-files-found":"error","retention-days":30}}
 ]};
 const env={GH_TOKEN:"${{ github.token }}",STREAM_WINDOW:"${{ matrix.window }}",PLAN_SHA:"${{ needs.prepare.outputs.plan_sha }}",COLLECTION_SHA:"${{ needs.prepare.outputs.collection_sha }}",HANDOFF_SHA:"${{ needs.prepare.outputs.handoff_sha }}",HANDOFF_ID:"${{ needs.prepare.outputs.artifact_id }}",HANDOFF_DIGEST:"${{ needs.prepare.outputs.artifact_digest }}"};
 const out='"$RUNNER_TEMP/hia-main3908-original48-streaming-receive/window-$(printf \'%04d\' "$STREAM_WINDOW")"';
 const deliver={"runs-on":"ubuntu-24.04","timeout-minutes":20,needs:["prepare"],strategy:{"fail-fast":false,"max-parallel":2,matrix:"${{ fromJSON(needs.prepare.outputs.matrix) }}"},steps:[
  JSON.parse(JSON.stringify(checkout)),JSON.parse(JSON.stringify(admit)),
  {name:"Check the same complete fixed source and original selection",env:{STREAM_WINDOW:"${{ matrix.window }}"},run:prefix+check+' --output "$RUNNER_TEMP/hia-main3908-original48-streaming-receive/checks-window-$(printf \'%04d\' "$STREAM_WINDOW")"\n'},
  {name:"Download exactly the prepared artifact ID from this run",uses:"actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093",with:{"artifact-ids":"${{ needs.prepare.outputs.artifact_id }}",path:"${{ runner.temp }}/hia-main3908-original48-streaming-handoff","merge-multiple":true}},
  {name:"Validate all handoff bytes and emit this full bounded original window",id:"deliver",env,run:prefix+base+' --phase deliver --output '+out+' --window "$STREAM_WINDOW" --plan-sha256 "$PLAN_SHA" --collection-sha256 "$COLLECTION_SHA" --handoff-sha256 "$HANDOFF_SHA" --handoff-artifact-id "$HANDOFF_ID" --handoff-artifact-digest "$HANDOFF_DIGEST"\n'},
  {name:"Retain complete failure metadata without repeating successful original windows",if:"always() && steps.deliver.outcome == 'failure'",env:{STREAM_WINDOW:"${{ matrix.window }}"},run:prefix+base+' --phase export-window-failure --output '+out+' --window "$STREAM_WINDOW"\n'},
  {name:"Always preserve complete delivery and failure evidence",if:"always()",uses:upload,with:{name:"hia-main3908-original48-streaming-window-${{ matrix.window }}-${{ github.run_id }}-${{ github.run_attempt }}",path:"${{ runner.temp }}/hia-main3908-original48-streaming-receive","include-hidden-files":true,"if-no-files-found":"error","retention-days":30}}
 ]};
 const wf={name:"HIA complete fixed1071 original48/native arbitrary-byte streaming recovery",on:{push:{branches:["hia/continuation-20261215"],paths:[WP,NS+"/**"]}},permissions:{contents:"read",actions:"read"},jobs:{prepare:prep,deliver}};
 files[WP]=JSON.stringify(wf,null,2)+"\n";
 need(!Object.values(wf.jobs).some(j=>"env" in j),"no invalid job-level runner context");
 need(prep.steps.length===7&&deliver.steps.length===7&&wf.permissions.contents==="read","complete two-job14-step read-only workflow");
 need(deliver.steps[3].with["merge-multiple"]===true&&deliver.steps[3].with["artifact-ids"].includes("artifact_id"),"exact by-ID download restores single handoff root");
 need(templates["delivery.py"].includes('manifest["complete_source_lock"] == S.identity(lock_raw)'),"same source lock on both independent workspace executions");
 const production=Object.entries(files).map(([path,raw])=>({path,...U.identity(raw)}));
 need(production.length===28&&Object.keys(lock.files).length===26,"all28 production files and26 whole locked inputs");
 return{complete_files:files,report:{schema:"heptatorch.main3908.original48.fixed1071-source-construction.v1",status:"PASS_COMPLETE_FIXED1071_STREAMING_SOURCE_CONSTRUCTION_ONLY",checks:checks.length,complete_checks:checks,complete_production:production,complete_selection:U.identity(files[NS+"/fixed-selection.json"]),complete_source_lock:lp,declared_workflow_jobs:2,declared_workflow_steps:14,required_originals:1071,original_bytes:231463063,original_parts:1301,all_case_files:672,raw_part_bytes:675000,old16MiB_passed:false,actual_new_windows:null,actual_Python_executed:false,actual_archive_or_native_executed:false,all_original_payload_bytes_received:false}};
}