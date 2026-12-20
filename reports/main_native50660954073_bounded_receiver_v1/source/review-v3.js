function reviewMainNativeReportReceiver(fixed,U,G){
 const checks=[],models=[];
 const canon=v=>Array.isArray(v)?"["+v.map(canon).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}":JSON.stringify(v);
 const same=(a,b)=>canon(a)===canon(b),id=s=>U.identity(s);
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
 const input=fixed.assembly_input,result=fixed.assembly_result,src=Object.fromEntries(input.complete_inputs.map(x=>[x.name,x.raw]));
 const prod=Object.fromEntries(result.complete_production.map(x=>[x.path.split("/").at(-1),x])),get=n=>prod[n].raw;
 const c=JSON.parse(get("contract.json")),lock=JSON.parse(get("source-lock.json"));
 function section(text,name){const m=new RegExp("^def "+name+"\\(","m").exec(text);need(!!m,"complete function "+name);const tail=text.slice(m.index),end=/\n(?:def |if __name__)/.exec(tail.slice(1));return tail.slice(0,end?end.index+1:tail.length);}
 need(result.status==="PASS_SOURCE_CONSTRUCTION_ONLY"&&!result.actual_Python_executed&&!result.actual_original_ZIP_downloaded&&!result.actual_original_ZIP_decoded&&!result.actual_job_log_requested&&!result.actual_native_or_Torch_executed&&!result.refs_written,"no actual qualification inferred");
 need(result.complete_production.length===15&&new Set(result.complete_production.map(x=>x.path)).size===15,"15 unique new paths");
 for(const p of result.complete_production){need(p.before===null,"new path "+p.path);need(p.bytes===id(p.raw).bytes&&p.sha256===id(p.raw).sha256&&p.blob_sha===G(p.raw,U),"complete candidate "+p.path);}
 need(Object.keys(lock.files).length===13,"13 full runtime inputs");
 for(const [n,p]of Object.entries(lock.files))need(same(p,id(get(n))),"whole runtime lock "+n);
 for(const n of ["original_controller.py","original_download.py","original_zip.py"])need(get(n)===src[n],"unchanged entire helper "+n);
 need(same(c.limits,JSON.parse(src["parent-contract.json"]).limits)&&same(c.limits,JSON.parse(get("original-limits.json"))),"all original limits exact");
 for(const [k,v]of Object.entries({maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256}))need(c.limits[k]===v,"original bound "+k);
 need(c.maximum_whole_expanded_bytes===268435456&&c.maximum_process_address_space_bytes===536870912&&c.maximum_original_members===256,"separate expansion/memory/population caps");
 need(c.zip.bytes===6309183&&c.whole_part_count===10&&same(c.window_part_ranges,[[0,4],[4,8],[8,10]]),"fixed ten parts/three windows");
 need(c.actual_original_member_count===null&&c.actual_original_report_bytes===null&&c.actual_window_encoded_counts===null&&c.public_qualification==="HOLD","unknown populations remain null/HOLD");
 need(c.original_job_log_requests_permitted===0&&c.independent_readonly_ZIP_downloads_planned===3&&!c.same_run_handoff_available,"no log retry; three explicit future bounded ZIP reads");
 const r=get("receive.py"),check=get("check.py"),R=get("original_controller.py"),D=get("original_download.py"),Z=get("original_zip.py"),functions={};
 for(const n of ["need","identity","json_raw","module","source_inputs","layout","retain_failure","official","report_names","manifest_binding","receive","export_window","main"])functions[n]=section(r,n);
 need((r.match(/^def /gm)||[]).length===13,"all13 receiver functions");
 const calls=p=>[...new Set([...r.matchAll(new RegExp("\\b"+p+"\\.([A-Za-z_]+)\\(","g"))].map(x=>x[1]))].sort();
 need(same(calls("R"),["export_complete","save","stable","stable_digest","write_raw"]),"actual R API");
 need(same(calls("D"),["api_json","download","parse_json"]),"actual D API");
 need(same(calls("Z"),["whole_zip","zip_directory"]),"actual Z API");

 const loaded=[...functions.source_inputs.matchAll(/module\("([^"]+)", raw\["([^"]+)"\]\)/g)].map(x=>[x[1],x[2]]);
 need(same(loaded,[["original_controller.py","original_controller.py"],["original_download.py","original_download.py"],["original_zip.py","original_zip.py"]]),"only3 unchanged helper definitions loaded");
 need(functions.module.includes('types.ModuleType("main_native506609_"')&&!functions.module.includes('"__main__"'),"original helper main cannot execute");
 const predicates={
 source_inputs:['state.st_nlink == 1','source.resolve(strict=True) == source','identity(value) == pin','for key in PHYSICAL_FIELDS','R.stable(HERE / name, identity(value))[1]'],
 official:['original-artifacts-http.json','jobs == frozen_jobs','len(job["steps"]) == 115','artifacts == frozen_artifacts','artifact["expired"] is False','"head_branch"] == "main"'],
 report_names:['Z.zip_directory(raw, names','sum(row["expanded"]','maximum_whole_expanded_bytes','PurePosixPath(name).name == name','maximum_stream_bytes'],
 manifest_binding:['m["github"] == expected_github','names == sorted(names)','len(names) == len(set(names))','set(names) == set(members) - {"ci-report-manifest.json"}','type(row["bytes"]) is int','members[row["path"]]["identity"] == dict(bytes=row["bytes"], sha256=row["sha256"])','m["original_report_bytes_reserialized"] is False'],
 receive:['D.download(contract, token, path)','R.stable(path, contract["zip"], contract["zip"]["bytes"])','Z.whole_zip(raw, names, {}, contract["limits"]["maximum_selected_member_bytes"], admitted)','R.stable_digest(path, contract["zip"], physical)','need(before == after','now == raw_sources[name] and state == row["physical"]'],
 export_window:['report["complete_this_window_parts"] == all_parts[first:end]','"ZIP-parts/" + format(row["index"], "04d")','return R.export_complete(D, contract, output)'],
 main:['sys.implementation.name == "cpython"','sys.version_info[:2] == (3, 12)','sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode','resource.setrlimit(resource.RLIMIT_AS, (limit, limit))','not output.exists() and not cache.exists()','refs/heads/hia/continuation-20261215']};
 for(const [n,ps]of Object.entries(predicates))for(const t of ps)need(functions[n].includes(t),"whole interface "+n+": "+t);
 need(!functions.official.includes("original-artifacts-envelope.json"),"HTTP original not SDK-normalized");
 need(!functions.official.includes('"/logs"')&&!functions.receive.includes("exec(")&&!functions.receive.includes("D.parse_json(raw)"),"no log API/archive execution/original report parsing");
 need((functions.main.match(/except BaseException:\n\s+pass\n\s+raise/g)||[]).length===2,"capture cannot replace primary receive/export exception");
 need(functions.retain_failure.indexOf("record = dict(")<functions.retain_failure.indexOf("R.save(destination, record)")&&functions.retain_failure.includes('"failure_report_storage_error"'),"primary before capture; secondary separate");
 const keys=["schema","status","job_status_before_export","checkout_commit","checkout_tree","tracked_worktree_dirty","github","workflow_sha256","collector_sha256","required_envelope_reports","missing_envelope_reports","reports","original_report_bytes_reserialized"];
 const shape=/need\(set\(m\) == \{([\s\S]*?)\}, "complete original thirteen-field/.exec(functions.manifest_binding);
 need(!!shape&&same([...shape[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]).sort(),keys.slice().sort()),"all original13 manifest fields");
 const exporter=section(R,"export_complete"),download=section(D,"download"),binary=section(D,"binary_chunks"),directory=section(Z,"zip_directory"),whole=section(Z,"whole_zip");
 need(exporter.indexOf("total_encoded = encoded_total + sum(")<exporter.indexOf("for row in inventory_chunks:\n        print"),"whole inventory budget before first emission");
 need(exporter.indexOf('write_raw(output / "transport-inventory.json"')<exporter.indexOf('need(total_encoded <= limits["maximum_encoded_characters"]'),"complete proposal before budget refusal");
 for(const t of ['len(row) == 12','limits["maximum_export_files"]','limits["maximum_export_raw_bytes"]'])need(exporter.includes(t),"unchanged total transport gate "+t);
 for(const t of ['size <= contract["zip"]["bytes"]','actual == contract["zip"]','destination.open("xb")','headers={"User-Agent": "HeptaTorch-artifact-recovery"}'])need(download.includes(t),"whole ZIP download boundary "+t);
 for(const k of ["status","original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"])need(new RegExp("\\b"+k+"=").test(binary),"original12field "+k);
 for(const t of ["offset + size == central_end","not name.endswith","flags & 1 == 0","stat.S_IFMT(mode)","no hidden inter-member bytes"])need(directory.includes(t),"original directory predicate "+t);
 for(const t of ["not decoder.unused_data","not decoder.unconsumed_tail","decoder.eof","crc & 4294967295","read_stable(destination, fact)"])need(whole.includes(t),"original member EOF predicate "+t);

 need((check.match(/\n    (?:accepted|rejected)\(/g)||[]).length===37&&!check.includes("M.receive(")&&!check.includes("D.download("),"37 future CPython synthetic controls/no actual download");
 for(const t of ["whole manifest field","changed complete step conclusion","HTTP node_id","whole expansion cap","negative-zero bytes","encoded cap includes inventory","primary and secondary storage"])need(check.includes(t),"future control "+t);
 const wf=JSON.parse(get("hia-main-native506609-report-receive.yml")),before=JSON.parse(src["parent-workflow.json"]),reverse=JSON.parse(JSON.stringify(wf));
 for(const e of [...result.complete_workflow_edits].reverse()){let o=reverse;for(const k of e.path.slice(0,-1))o=o[k];need(same(o[e.path.at(-1)],e.after),"WF after "+e.path.join("."));o[e.path.at(-1)]=e.before;}
 need(same(reverse,before)&&same(JSON.parse(result.complete_workflow_reversed),before),"whole original workflow inverse");
 for(const n of [1,2,3])need(wf.jobs.receive.steps[n].run.includes(id(get("source-lock.json")).sha256)&&wf.jobs.receive.steps[n].run.includes("python3 -I -S -B")&&wf.jobs.receive.steps[n].run.includes("compile(value"),"whole source prelude step"+n);
 need(wf.jobs.receive.steps[2].env.GH_TOKEN==="$"+"{{ github.token }}"&&!wf.jobs.receive.steps[1].env&&!wf.jobs.receive.steps[3].env,"token only receive");
 need(same(wf.permissions,{contents:"read",actions:"read"})&&same(wf.jobs.receive.strategy.matrix.window,[0,1,2])&&wf.jobs.receive.strategy["max-parallel"]===1&&wf.jobs.receive.steps.length===5,"readonly finite matrix");
 need(wf.jobs.receive.steps[3].if==="$"+"{{ always() }}"&&wf.jobs.receive.steps[4].if==="$"+"{{ always() }}","always export and retention");
 const req=[...new Set([...src["original-native-workflow.yml"].matchAll(/tools\/emit_ci_report\.py (build\/[A-Za-z0-9_.-]+\.json)(?:\s|$)/g)].map(m=>m[1].slice(6)))].sort();
 need(same(req,c.required_envelope_reports)&&req.length===53&&c.additional_required_reports.length===9,"53 envelopes and9 other original literal reports");
 function layout(total,size){if(!Number.isSafeInteger(total)||typeof total!=="number"||total<0||!Number.isSafeInteger(size)||size<=0)throw Error("invalid extent");const out=[];for(let at=0;at<total||(!total&&!out.length);at+=size)out.push({index:out.length,start:at,end:Math.min(at+size,total)});return out;}
 function model(label,accept,fn){let value=null,error=null;try{value=fn();}catch(e){error={name:e.name,message:e.message};}need(accept?!error:!!error,"NON_NATIVE "+label);models.push({label,expected_accept:accept,complete_result:value,complete_error:error,NON_NATIVE:true,Python_executed:false,original_artifact_read:false});}
 model("all three exact byte windows",true,()=>{const parts=layout(c.zip.bytes,c.limits.raw_part_bytes),windows=c.window_part_ranges.map(([a,b])=>parts.slice(a,b));
 if(!same(windows.map(x=>x.length),[4,4,2])||!same(windows.map(w=>w.reduce((n,r)=>n+r.end-r.start,0)),[2700000,2700000,909183])||parts.at(-1).end-parts.at(-1).start!==234183)throw Error("part boundaries");return{parts,windows};});
 for(const [label,n,size]of [["zero stream",0,675000],["negative extent",-1,675000],["boolean extent",true,675000],["zero size",1,0]])model(label,label==="zero stream",()=>layout(n,size));
 const payload='{"ns":18446744073709551615,"zero":-0.0,"decimal":1.00000000000000000001}\n',names=[...new Set(c.required_envelope_reports.concat(c.additional_required_reports))].sort();
 const m={schema:"heptatorch.ci-report-artifact.v1",status:"COMPLETE",job_status_before_export:"success",checkout_commit:c.original.head,checkout_tree:c.original.tree,tracked_worktree_dirty:false,
 github:{GITHUB_REPOSITORY:c.repository,GITHUB_RUN_ID:"50660954073",GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"native",GITHUB_SHA:c.original.head,GITHUB_EVENT_NAME:"push",GITHUB_REF:"refs/heads/main",HEPTATORCH_SOURCE_HEAD_SHA:c.original.head},
 workflow_sha256:id(src["original-native-workflow.yml"]).sha256,collector_sha256:id(src["original-collect-ci-reports.py"]).sha256,
 required_envelope_reports:c.required_envelope_reports,missing_envelope_reports:[],reports:names.map(path=>({path,...id(payload)})),original_report_bytes_reserialized:false};
 const members=Object.fromEntries(names.map(n=>[n,{identity:id(payload)}]));

 function bindManifest(v){
  if(!same(Object.keys(v).sort(),keys.slice().sort()))throw Error("complete13keys");
  for(const k of keys.filter(k=>k!=="reports"))if(!same(v[k],m[k]))throw Error("fixed field "+k);
  if(!Array.isArray(v.reports)||v.reports.length!==names.length)throw Error("whole count");
  if(!same(v.reports.map(x=>x.path),names))throw Error("ordered unique population");
  for(const row of v.reports)if(!same(Object.keys(row).sort(),["bytes","path","sha256"])||!Number.isSafeInteger(row.bytes)||row.bytes<0||row.bytes>16777216||typeof row.sha256!=="string"||!/^[0-9a-f]{64}$/.test(row.sha256)||!same(members[row.path].identity,{bytes:row.bytes,sha256:row.sha256}))throw Error("complete row identity");
  return{report_count:v.reports.length,raw_bytes:v.reports.reduce((n,x)=>n+x.bytes,0),complete_rows:v.reports,unparsed_payload:payload};
 }
 model("complete synthetic manifest and original opaque payload identity",true,()=>bindManifest(m));
 const mutations=[
 ["missing field",v=>{delete v.github;}],["wrong head",v=>{v.checkout_commit="0".repeat(40);}],
 ["wrong tree",v=>{v.checkout_tree="0".repeat(40);}],["dirty tree",v=>{v.tracked_worktree_dirty=true;}],
 ["foreign workflow",v=>{v.workflow_sha256="0".repeat(64);}],["foreign collector",v=>{v.collector_sha256="0".repeat(64);}],
 ["wrong attempt",v=>{v.github.GITHUB_RUN_ATTEMPT="2";}],["reordered required",v=>{v.required_envelope_reports.reverse();}],
 ["missing report",v=>{v.reports.pop();}],["duplicate report",v=>{v.reports[1]=v.reports[0];}],
 ["wrong extent",v=>{v.reports[0].bytes++;}],["wrong SHA",v=>{v.reports[0].sha256="0".repeat(64);}],
 ["boolean extent",v=>{v.reports[0].bytes=true;}],["extra field",v=>{v.reports[0].extra=true;}],
 ["reordered reports",v=>{v.reports.reverse();}],["reserialized reports",v=>{v.original_report_bytes_reserialized=true;}]];
 for(const [label,mutate]of mutations)model(label,false,()=>{const v=JSON.parse(JSON.stringify(m));mutate(v);return bindManifest(v);});
 const prior=fixed.complete_beforeimages;
 need(prior.files.length===15&&prior.all_explicit404===true,"all15 exact new paths absent");
 for(const row of prior.files)need(row.response.isError===true&&row.response.structuredContent.error_code==="NOT_FOUND"&&row.response.structuredContent.error_data.status==="404","explicit complete404 "+row.path);
 return {schema:"heptatorch.main-native506609.complete-source-review.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_MODELS_ONLY",
 complete_checks:checks,check_count:checks.length,NON_NATIVE_model_count:models.length,complete_NON_NATIVE_models:models,
 complete_function_identities:Object.fromEntries(Object.entries(functions).map(([n,s])=>[n,id(s)])),
 future_CPython_controls:37,future_CPython_controls_executed:false,
 unchanged_helper_identities:Object.fromEntries(["original_controller.py","original_download.py","original_zip.py"].map(n=>[n,id(get(n))])),
 complete_source_parent:prior.source_parent,complete_production_roster:result.complete_production.map(({raw,...p})=>p),
 required_envelope_reports:req,additional_required_reports:c.additional_required_reports,
 actual_artifact_downloaded:false,actual_original_ZIP_decoded:false,actual_job_log_requested:false,
 actual_NATIVE_or_Torch_executed:false,actual_GO_or_START_created:false,refs_written:false,
 original_manifest_population:null,original_mathematical_or_Owner_qualification:"HOLD",
 limitations:["No Python runtime was invoked by this SOURCE review.","All37 CPython controls are executable future CI source, not actual passes.","All3 byte windows require host wholeZIP and original report admission.","Actual encoded totals remain unknown and subject to unchanged4MiB refusal."]};
}
