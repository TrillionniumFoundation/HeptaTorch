function reviewTensor3908FailedReceiptWindows(I,U,gitBlob){
 "use strict";
 const checks=[],observations=[];
 function need(v,label,details=null){if(!v)throw Error("independent SOURCE peer: "+label);checks.push({label,pass:true,...(details===null?{}:{details})});}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 const rows=I.complete_files,files=Object.fromEntries(rows.map(x=>[x.path.split("/").pop(),x]));
 need(rows.length===18&&Object.keys(files).length===18,"all eighteen complete production files supplied once");
 for(const x of rows){need(same(U.identity(x.raw),x.identity)&&gitBlob(x.raw)===x.blob_sha,"whole immutable source "+x.path);}
 for(const [name,p] of Object.entries(I.complete_parent_pins)){need(files[name]&&same(files[name].identity,p.identity)&&files[name].blob_sha===p.blob_sha,"unchanged complete original parent "+name);}
 const s=files["receive.py"].raw,check=files["check.py"].raw,R=files["original_controller.py"].raw,D=files["original_download.py"].raw,Z=files["original_zip.py"].raw;
 const old=files["original-receiver.py"].raw,oldcheck=files["original-check.py"].raw,c=JSON.parse(files["contract.json"].raw),p=JSON.parse(files["original-contract.json"].raw),lock=JSON.parse(files["source-lock.json"].raw),wf=JSON.parse(files["hia-public-tensor3908-receipt-zip-windows.yml"].raw);
 function has(body,term,label){need(body.includes(term),label);}
 function def(body,name){const start=body.indexOf("def "+name+"(");need(start>=0,"complete function "+name+" exists");const re=/^(?:def |if __name__)/gm;re.lastIndex=start+1;const match=re.exec(body);return body.slice(start,match?match.index:body.length);}
 need(same(c.limits,p.limits),"all original numeric limits preserved in the new fixed profile",c.limits);
 for(const [key,value] of Object.entries({maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384})){need(c.limits[key]===value,"original bound "+key);}
 need(c.zip.bytes===4757234&&c.zip.sha256==="4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"&&c.artifact_id===17347049206,"one fixed failed-receipt ZIP, distinct from the original large application artifact");
 need(c.original.run_id===50570877795&&c.original.job_id===156042288008&&c.original.attempt===1&&c.original.head==="9bfcef3f81e43fbf2601c0f7dd0318a0fd6a59b4","original failed receiver identity");
 const originalRun=JSON.parse(files["original-run.json"].raw),originalJobs=JSON.parse(files["original-jobs.json"].raw),originalArtifacts=JSON.parse(files["original-artifacts.json"].raw);
 need(originalRun.id===c.original.run_id&&originalRun.head_sha===c.original.head&&originalRun.status==="completed"&&originalRun.conclusion==="failure","complete frozen original run retains failure");
 need(originalJobs.total_count===1&&originalJobs.jobs.length===1&&originalJobs.jobs[0].id===c.original.job_id&&originalJobs.jobs[0].conclusion==="failure","complete frozen single job");
 need(same(originalJobs.jobs[0].steps.filter(x=>x.conclusion==="failure").map(x=>x.number),[5])&&originalJobs.jobs[0].steps.find(x=>x.number===4).conclusion==="success","receipt step success separate from global exporter failure");
 need(originalArtifacts.total_count===1&&originalArtifacts.artifacts.length===1&&originalArtifacts.artifacts[0].id===c.artifact_id&&originalArtifacts.artifacts[0].digest==="sha256:"+c.zip.sha256&&originalArtifacts.artifacts[0].size_in_bytes===c.zip.bytes,"entire original artifact descriptor supplies fixed small ZIP identity");
 const selected=p.original_public_cli_copy.complete_selected_identities;
 need(selected.length===158&&selected.reduce((n,x)=>n+x.bytes,0)===33880354&&new Set(selected.map(x=>x.path)).size===158,"all original selected identities and bytes retained");
 need(p.required_members.length===16&&new Set(p.required_members).size===16&&p.required_members.every(n=>selected.some(x=>x.path===n)),"all sixteen original required reports remain in 158 selected files");
 for(let n=0;n<selected.length;n++){const x=selected[n];need(Number.isSafeInteger(x.bytes)&&x.bytes>=0&&x.bytes<=16777216&&/^[a-f0-9]{64}$/.test(x.sha256)&&typeof x.path==="string","fixed selected whole identity "+n);}
 need(c.complete_receipt_metadata_names.length===18&&new Set(c.complete_receipt_metadata_names).size===18&&c.complete_control_member_names.length===12&&new Set(c.complete_control_member_names).size===12,"eighteen original receipt metadata plus twelve control files");
 const expected=[...c.complete_receipt_metadata_names.map(n=>c.receipt_prefix+n),...selected.map((_,i)=>c.receipt_prefix+"selected/"+String(i).padStart(4,"0")+".bin"),...c.complete_control_member_names.map(n=>c.controls_prefix+n)].sort();
 need(expected.length===188&&new Set(expected).size===188&&same(expected,c.complete_expected_ZIP_names),"entire expected ZIP name list derived from actual original writers and all selected slots");
 const controls=["ordinary-deflate","streaming-descriptors","streaming-ZIP64-descriptors","high-expansion-bounded-output","stored-block-boundary","whole-fixed-ZIP-identity","trailing-whole-ZIP-byte","truncated-final-ZIP-record","reserved-raw-DEFLATE-block","wrong-complete-member-name","original-expanded-extent-limit"];
 need(same([...controls.map(n=>n+".zip"),"result.json"].sort(),[...c.complete_control_member_names].sort()),"twelve control member names are eleven generated ZIP fixtures plus one complete result");
 for(const name of controls)has(oldcheck,'"'+name+'"',"original control writer contains "+name);
 has(oldcheck,'dict(name="single-disk-read-over-one-MiB"', "original disk-size refusal remains a report entry, not a fabricated twelfth ZIP");
 for(const n of ["before-run.json","before-jobs.json","before-artifacts.json","before-binding.json","after-run.json","after-jobs.json","after-artifacts.json","after-binding.json","download.json","complete-ZIP-readback.json","original-manifest.json","original-SHA256SUMS","selection.json","result.json","source-before.json","source-after.json","workflow-context.json","transport-inventory.json"]){need(c.complete_receipt_metadata_names.includes(n),"all original receipt metadata named "+n);}
 for(const x of ["result[\"complete_selected_file_count\"] == 158","result[\"complete_selected_bytes\"] == 33880354","result[\"complete_actual_source_manifest_bindings\"] == parent[\"source_pins\"]","row[\"original_path\"] == fixed[\"path\"]","row[\"stored_path\"] == stored","complete[prefix + stored][\"identity\"] == pin","row[\"every_original_payload_byte_received\"] is True","source_before[\"complete_sources\"] == source_after[\"complete_sources\"]","source_after[\"complete_source_bytes_unchanged\"] is True"]){has(s,x,"new reader retains original receipt binding: "+x);}
 has(old,'complete_selected_files=received',"original receipt writes complete selected rows");
 has(old,'complete_actual_source_manifest_bindings=contract["source_pins"]',"original receipt writes source manifest bindings");
 has(old,'complete_source_bytes_unchanged=True',"original writer supplies source-after field");
 has(s,'len(files) == inventory["file_count"] == 175',"original proposed inventory is 158 selected plus seventeen other records");
 has(s,'names == sorted(names, key=lambda name: PurePosixPath(name).parts)',"original Path component sort retained, not flat string sorting");
 has(R,'paths = sorted(path for path in output.rglob("*") if path.is_file()', "original exporter actually uses pathlib component ordering");
 has(s,'old["raw_identity"] == identity(payload)',"all original inventory parts whole identities");
 has(s,'old["encoded_characters"] == encoded and old["chunk_count"] == len(chunks)',"original encoded census recalculated through original codec");
 has(s,'D.binary_chunks(old["member"], payload, old["role"])',"original codec API passed original member, raw bytes, role");
 has(s,'need(not all(predicates.values())',"original complete-global export failure remains a required historical fact");
 has(s,'total_raw = raw_total + len(inventory_raw)',"original inventory contributes to the retained raw total");
 has(s,'encoded_total += sum(len(chunk["encoded"]) for chunk in inv_chunks)',"original inventory contributes to the retained encoded total");
 need(c.raw_part_bytes===675000&&c.whole_part_count===8&&same(c.window_part_ranges,[[0,4],[4,8]]),"exact eight-part and two-window plan");
 const intervals=Array.from({length:8},(_,i)=>({index:i,start:i*675000,end:Math.min((i+1)*675000,4757234)}));
 need(intervals.reduce((n,x)=>n+x.end-x.start,0)===4757234&&intervals[3].end===intervals[4].start&&intervals[7].end===4757234,"two windows cover original ZIP once with no gap or overlapping new part",intervals);
 has(s,'path = cache / "original.zip"',"whole downloaded ZIP kept outside exported output");
 has(s,'downloaded = D.download(contract, token, path)',"original downloader exact signature");
 has(D,'def download(contract, token, destination):',"original downloader API");
 has(D,'need(actual == contract["zip"]',"whole downloaded bytes and SHA required");
 has(s,'raw, physical = R.stable(path, contract["zip"], contract["zip"]["bytes"])',"complete fixed ZIP physical re-read");
 has(s,'directory, geometry = Z.zip_directory(raw, names, contract["limits"]["maximum_export_raw_bytes"])',"whole ZIP directory uses explicit original total bound");
 has(s,'expanded <= contract["limits"]["maximum_export_raw_bytes"]',"sum of all188 expanded extents checked before inflation");
 has(s,'if row["name"] == contract["receipt_prefix"] + "original-manifest.json"',"only fixed original manifest has its inherited manifest-size allowance");
 has(s,'else contract["limits"]["maximum_selected_member_bytes"]',"every other member retains original16MiB bound");
 has(s,'report = Z.whole_zip(raw, names, known, contract["limits"]["maximum_export_raw_bytes"], admitted)',"wholeZIP API passes exact names, independently pinned selected members, cap and retained output");
 has(Z,'def whole_zip(raw, expected_names, known_pins, maximum, output=None):',"wholeZIP original signature");
 for(const x of ['raw.rfind(b"PK\\x05\\x06"','end + 22 + comment == len(raw)','name not in seen and name in expected_names','flags & 1 == 0','stat.S_IFMT(mode) in (0, stat.S_IFREG)','ordered[0]["local"] == 0','finish == boundary','decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail','size == row["expanded"] and crc & 4294967295 == row["crc32"]','fact == known_pins[row["name"]]','read_stable(destination, fact)'])has(Z,x,"unchanged complete ZIP structural/payload predicate "+x);
 has(s,'final_zip = R.stable_digest(path, contract["zip"], physical)',"whole ZIP finally rehashed with original physical state");
 has(R,'def stable_digest(path, expected, before):',"final whole-byte reader API");
 has(R,'dict(bytes=count, sha256=state.hexdigest()) == expected',"final streaming whole hash and EOF");
 has(s,'need(before == after',"whole official binding before and after retained");
 has(s,'actual == raw_sources[name] and state == item["physical"]',"whole source bytes and physical state read back");
 const ex=def(R,"export_complete");
 for(const x of ['raw_total + len(inventory_raw)','encoded_total + sum(len(row["encoded"]) for row in inventory_chunks)','write_raw(output / "transport-inventory.json", inventory_raw)','total_encoded <= limits["maximum_encoded_characters"]','total_raw <= limits["maximum_export_raw_bytes"]','for row in inventory_chunks:'])has(ex,x,"unchanged exporter full-budget interface "+x);
 need(ex.indexOf('write_raw(output / "transport-inventory.json", inventory_raw)')<ex.indexOf('need(total_encoded <=')&&ex.indexOf('need(total_encoded <=')<ex.indexOf('for row in inventory_chunks:'),"complete proposed inventory persists and both limits pass before first output chunk");
 has(s,'return R.export_complete(D, contract, output)',"both new windows use the entire unchanged original exporter");
 has(s,'R.save(output / "new-window-export-failure.json"', "new export failure trace persisted without altering original failure");
 has(s,'R.save(output / "new-window-receive-failure.json"', "new receive failure trace persisted");
 has(s,'complete_traceback=traceback.format_exc()', "complete exception traceback retained");
 has(s,'need(not output.exists() and not cache.exists()', "one fresh execution per exact output/cache namespace");
 has(s,'resource.setrlimit(resource.RLIMIT_AS, (limit, limit))',"512MiB address-space cap active in receive and export");
 has(s,'limit = 512 << 20',"exact address-space cap");
 has(s,'v == resource.RLIM_INFINITY or v >= limit',"existing restriction never raised");
 has(s,'sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)',"source-owned CPython3.12 runtime");
 has(s,'sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode',"isolated no-site no-pycache flags");
 for(const [n,pin] of Object.entries(lock.files)){need(files[n]&&same(files[n].identity,pin),"whole current source lock "+n);}
 need(Object.keys(lock.files).length===16&&rows.filter(x=>x.path.startsWith("tools/")).length===17,"complete source directory census including lock itself");
 need(wf.permissions.contents==="read"&&wf.permissions.actions==="read"&&Object.keys(wf.permissions).length===2,"read-only workflow permissions");
 const job=wf.jobs.receive,steps=job.steps;
 need(job["timeout-minutes"]===30&&job.strategy["max-parallel"]===1&&job.strategy["fail-fast"]===false&&same(job.strategy.matrix.window,[0,1])&&steps.length===5,"five source-owned steps and serial two-window matrix");
 need(steps[0].with.ref==="${{ github.sha }}"&&steps[0].with["persist-credentials"]===false,"same-commit source checkout without persisted credentials");
 need(job.env.RECEIPT_WINDOW==="${{ matrix.window }}","exact per-job window value");
 need(steps.filter(x=>x.env&&x.env.GH_TOKEN).length===1&&steps[2].env.GH_TOKEN==="${{ github.token }}","credential confined to fixed download step");
 need(steps[3].if==="${{ always() }}"&&steps[4].if==="${{ always() }}","export and full artifact retention both run after failure");
 need(steps[4].with.path.includes("receipt-zip-window-")&&steps[4].with.path.includes("receipt-window-controls-")&&!steps[4].with.path.includes("receipt-zip-cache-"),"complete report/control outputs retained while expanded cache excluded");
 for(const step of steps.filter(x=>x.run)){has(step.run,lock.files["receive.py"].sha256?files["source-lock.json"].identity.sha256:"MISSING","each executable source step fixes whole source-lock SHA");has(step.run,"python3 -I -S -B","each actual source/receive/export invocation isolated");}
 for(const phase of ["receive","export"]){has(steps[phase==="receive"?2:3].run,'"--phase", "'+phase+'"',"actual receive.py CLI phase "+phase);has(steps[phase==="receive"?2:3].run,'"--window", os.environ["RECEIPT_WINDOW"]',"actual window CLI "+phase);}
 has(steps[1].run,"/check.py --source-lock-sha256","workflow actually invokes new controls after full source compilation");
 const acts=[...check.matchAll(/^    (accepted|rejected)\("([^"]+)"/gm)].map(m=>({kind:m[1],label:m[2]}));
 need(acts.length===13&&acts.filter(x=>x.kind==="accepted").length===4&&acts.filter(x=>x.kind==="rejected").length===9,"all thirteen actual CPython control call sites; four accepts and nine exact refusals",acts);
 has(check,'exec(compile(body, M.__file__, "exec", dont_inherit=True, optimize=0), M.__dict__)',"controls load exact production receive module, not mirrored logic");
 has(check,'M.source_inputs(args.source_lock_sha256)',"controls call production source admission");
 has(check,'M.layout(4757234, 675000)',"controls use actual production part-layout function");
 has(check,'M.official(R, FixtureAPI, contract, target, "fixture", "synthetic-no-network-token")',"official negative controls replace only network API and call real official validator");
 has(check,'result = R.export_complete(D, contract, target)',"binary and empty positive controls call original exporter");
 has(check,'b"\\x00\\xff\\x80complete arbitrary bytes\\n"',"arbitrary bytes exercised by actual CPython control source");
 has(check,'restricted["limits"]["maximum_encoded_characters"] = 1',"single control-only cap mutation produces precise original rejection");
 has(check,'assert captured.getvalue() == ""',"export refusal checks no partial chunks");
 has(check,'assert (target / "transport-inventory.json").is_file()',"export refusal checks complete proposed inventory survives");
 has(check,'R.stable(target / "bytes.bin")[0] == b"all proposed bytes must survive rejection"',"export refusal checks original bytes survive");
 has(check,'R.stable(HERE / name, row["identity"])[1] == row["physical"]',"controls require unchanged complete input physical facts");
 for(const key of ["original_global_export_passed","original_failure_reclassified","whole_original_ZIP_received_here","compiler_executed","native_reexecuted","Torch_reexecuted","archived_application_code_executed","public_tensor_qualified"]){need(c[key]===false,"source contract preserves false qualification/boundary "+key);}
 need(c.actual_current_window_encoded_characters===null&&c.actual_expanded_original_ZIP_bytes===null,"actual per-window encoding and full expanded census remain null before real execution");
 observations.push("The original R/D/Z sources are retained whole. The independently reviewed call arguments match their actual signatures; new code requires all188 members, all158 fixed selected identities and the175-row original proposed inventory.");
 observations.push("This peer does not execute the thirteen CPython controls. It binds their production function call sites, four acceptance cases, nine rejection cases and failure-retention assertions to the exact scheduled workflow.");
 observations.push("Each fixed window must pass the unchanged exporter including all current metadata and its complete inventory. SOURCE review does not establish actual encoded totals or authorize reclassifying the original global failure.");
 observations.push("Only the fixed4757234-byte receipt ZIP is buffered; original1.6GB application ZIP is not downloaded by this profile. No archive payload is executed.");
 return {schema:"heptatorch.tensor3908.failed-receipt-two-window.independent-source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_source_roster:rows.map(({raw,...x})=>x),original_case_files:158,original_case_bytes:33880354,whole_ZIP_bytes:4757234,whole_ZIP_members:188,original_proposed_export_files:175,planned_windows:2,complete_control_call_sites:acts,observations,complete_inspector_history:I.complete_inspector_history,actual_Python_controls_executed:false,original_artifact_read:false,original_job_log_read:false,ZIP_or_stream_decoded:false,native_or_Torch_executed:false,original_failure_reclassified:false,production_changed:false,actual_receive_qualified:false};
}