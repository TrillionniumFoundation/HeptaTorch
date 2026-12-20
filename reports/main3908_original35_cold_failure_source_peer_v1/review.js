function reviewColdFailureSource(I,O,Q,U,git) {
"use strict";
const checks=[], bodies=[];
function need(ok,label){checks.push({label,status:ok?"PASS":"FAIL"});if(!ok){const e=new Error(label);e.complete_checks=checks;throw e;}}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function pin(raw,p,label){need(typeof raw==="string",label+": complete raw text");need(eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),label+": complete UTF8 identity");need(git(raw)===p.blob_sha,label+": complete Git identity");}
function block(raw,kind,name,label){
 const re=new RegExp("^"+kind+" "+name+"(?:\\(|:)","gm"), m=[...raw.matchAll(re)];need(m.length===1,label+": unique complete "+kind+" "+name);
 const at=m[0].index,tail=raw.slice(at+1), next=tail.search(/^(?:def |class |if __name__)/m),end=next<0?raw.length:at+1+next;
 const complete=raw.slice(at,end);bodies.push({source:label,definition:kind+" "+name,character_offset:at,identity:U.identity(complete),complete_body:complete});return complete;
}
function contains(raw,values,label){for(const value of values)need(raw.includes(value),label+": "+value);}
function params(raw,name,expected,label){const m=raw.match(new RegExp("^def "+name+"\\(([^\\n]*)\\):","m"));need(Boolean(m),label+": callable "+name);need(eq(m[1].split(",").map(x=>x.trim()),expected),label+": entire "+name+" parameter order");}
function literalObjectKeys(raw,marker,label){
 let at=raw.indexOf(marker);need(at>=0&&raw.indexOf(marker,at+marker.length)<0,label+": unique dictionary assignment");
 at=raw.indexOf("{",at+marker.length);const start=at;let depth=0,quoted=null,escaped=false,keys=[];
 for(;at<raw.length;at++){const c=raw[at];if(quoted!==null){if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c===quoted){quoted=null;}continue;}
  if(c==="'"||c==='"'){let end=at+1;for(;end<raw.length;end++){if(raw[end]==="\\"){end++;continue;}if(raw[end]===c)break;}
   need(end<raw.length,label+": complete literal string");if(depth===1){let x=end+1;while(/\s/.test(raw[x]||"")&&x<raw.length)x++;if(raw[x]===":")keys.push(raw.slice(at+1,end));}at=end;continue;
  }if(c==="{"||c==="["||c==="(")depth++;else if(c==="}"||c==="]"||c===")"){depth--;if(depth===0)return {keys,complete:raw.slice(start,at+1)};}
 }throw Error(label+": unclosed dictionary");
}
const NS="tools/main3908_original35_cold_failure_receive_v1",WF=".github/workflows/hia-main3908-original35-cold-failure-receive.yml";
need(I.namespace===NS&&I.workflow_path===WF,"one new namespace and workflow");
need(Object.keys(I.dependencies).length===15,"all fifteen complete original dependencies");
need(Object.keys(O.files).length===21&&O.complete_production_roster.length===21,"all twenty-one production sources");
need(new Set(O.complete_production_roster.map(x=>x.path)).size===21,"unique entire production path population");
for(const row of O.complete_production_roster)pin(O.files[row.path],row,row.path);
for(const [name,row] of Object.entries(I.dependencies)){pin(row.complete_raw,row.pin,"original "+name);need(O.files[NS+"/"+name]===row.complete_raw,"original dependency copied byte-for-byte "+name);}
need(O.files[NS+"/receive.py"]===I.complete_new_receive&&O.files[NS+"/check_source.py"]===I.complete_new_check&&O.files[NS+"/contract.json"]===I.complete_contract&&O.files[NS+"/README.md"]===I.complete_README,"new bodies bind complete author inputs");
const N=I.complete_new_receive,C=JSON.parse(I.complete_contract),K=I.complete_new_check,D=I.dependencies;
const R=D["original_controller.py"].complete_raw,DL=D["original_download.py"].complete_raw,Z=D["original_zip.py"].complete_raw;
const A=D["original-archive-writer.py.txt"].complete_raw,Run=D["original-execution-run.py.txt"].complete_raw,Common=D["original-execution-common.py.txt"].complete_raw;
const lock=JSON.parse(O.files[NS+"/source-lock.json"]),wf=JSON.parse(O.files[WF]),steps=wf.jobs.receive.steps;
need(Object.keys(lock.files).length===19&&lock.schema==="heptatorch.main3908.original35.cold-failure.source-lock.v1","entire nineteen-file lock");
for(const [name,p] of Object.entries(lock.files))need(eq(U.identity(O.files[NS+"/"+name]),p),"whole lock source "+name);
const bound=steps[1].run.match(/\nPINS=(\{[^\n]+\})\n/);need(Boolean(bound),"workflow complete original PINS assignment");
const pins=JSON.parse(bound[1]);need(Object.keys(pins).length===20,"workflow checks all twenty namespace bodies");
for(const [path,p] of Object.entries(pins))need(eq(U.identity(O.files[path]),p),"workflow whole source "+path);
need(eq(wf.permissions,{contents:"read",actions:"read"})&&Object.keys(wf.jobs).length===1,"read-only contents/actions job");
need(wf.jobs.receive["runs-on"]==="ubuntu-24.04"&&wf.jobs.receive["timeout-minutes"]===20,"fixed bounded runner and deadline");
need(steps.length===6,"exact six workflow steps");
need(steps[0].uses==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[0].with["persist-credentials"]===false,"immutable checkout without credentials");
need(steps[5].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","immutable upload action");
need(steps[4].if==="always()"&&steps[5].if==="always()","export and full artifact upload run after failure");
need(steps[3].env.GH_TOKEN==="${{ github.token }}"&&!steps[4].env,"token only actual read-only receive step");
need(steps[2].run.includes("/check_source.py ")&&steps[3].run.includes("--phase receive")&&steps[4].run.includes("--phase export"),"controls then receive then always export exact phases");
need(steps.slice(1,5).every(s=>(s.run||"").includes("python3.12 -I -S -B")),"all execution entry points isolated");
const lockHash=U.identity(O.files[NS+"/source-lock.json"]).sha256;
for(const index of [2,3,4])need(steps[index].run.includes("--source-lock-sha256 "+lockHash),"current complete lock argument "+index);
need(eq(steps[5].with.path.split("\n"),["${{ runner.temp }}/hia-main3908-original35-cold-failure-receipt","${{ runner.temp }}/hia-main3908-original35-cold-failure-cache","${{ runner.temp }}/hia-main3908-original35-cold-failure-controls.json"]),"full receipt/cache/control artifact preservation");
need(steps[5].with["include-hidden-files"]===true&&steps[5].with["if-no-files-found"]==="error","complete artifact upload failure policy");
need(steps.filter(s=>s.run).every(s=>!/(?:subprocess|torch|--phase cold|rerun|workflow run|gh run)/i.test(s.run)),"no native/Torch/rerun command in new workflow");
const expectedLimits={whole_ZIP_bytes:2478883,maximum_ZIP_files:256,maximum_expanded_ZIP_total_bytes:67108864,maximum_manifest_bytes:16777216,maximum_TAR_files:65536,maximum_expanded_TAR_bytes:8589934592,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384,official_metadata_bytes:33554432};
need(eq(C.limits,expectedLimits),"all original complete byte/count bounds unchanged");
const fr=JSON.parse(D["original-run.json"].complete_raw),fj=JSON.parse(D["original-jobs.json"].complete_raw),fa=JSON.parse(D["original-artifacts.json"].complete_raw);
need(fr.id===50626739859&&fr.head_sha==="b3dbba44f8cca20a1596b575043ac4f8ec9823b2"&&fr.status==="completed"&&fr.conclusion==="failure","whole actual original run remains failed");
need(fj.total_count===1&&fj.jobs.length===1&&fj.jobs[0].id===156216260220,"complete actual job population");
need(fa.total_count===1&&fa.artifacts.length===1&&fa.artifacts[0].id===17370392672,"complete actual single artifact population");
const job=fj.jobs[0],art=fa.artifacts[0];for(const [k,v] of Object.entries({run_id:fr.id,job_id:job.id,head:fr.head_sha,attempt:fr.run_attempt,workflow_id:fr.workflow_id,path:fr.path,event:fr.event,conclusion:fr.conclusion}))need(C.original[k]===v,"fixed original contract "+k);
need(eq(C.original.complete_step_numbers,job.steps.map(x=>x.number)),"entire original step order");
for(const s of job.steps)need(s.status==="completed"&&C.original.step_conclusions[s.number]===s.conclusion,"entire original step "+s.number);
need(C.artifact_id===art.id&&C.artifact_name===art.name&&C.zip.bytes===art.size_in_bytes&&"sha256:"+C.zip.sha256===art.digest,"entire artifact length/digest identity");
need(art.expired===false&&art.workflow_run.id===fr.id&&art.workflow_run.head_sha===fr.head_sha,"artifact original run association");
const oldContract=JSON.parse(D["original-execution-contract.json"].complete_raw);
need(eq(C.producer.candidate_source,oldContract.candidate_source)&&eq(C.producer.candidate_image,oldContract.candidate_image),"source/image claims derive original producer contract");
for(const [key,file] of Object.entries({archive_writer:"original-archive-writer.py.txt",run:"original-execution-run.py.txt",contract:"original-execution-contract.json",workflow:"original-workflow.yml.txt",source_checker:"original-source-check.py.txt",public_cli:"original-public-cli.py.txt"}))need(eq(C.producer[key],D[file].pin),"complete original producer pin "+key);
const oldWF=D["original-workflow.yml.txt"].complete_raw,uploadSearch=D["original-upload-search.ts.txt"].complete_raw,uploadEntry=D["original-upload-entry.ts.txt"].complete_raw;
contains(oldWF,['uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"','${{ runner.temp }}/main3908-original35-artifact/','${{ runner.temp }}/main3908-original35-execution-source/'],"original actual two-directory upload");
contains(uploadSearch,["searchPaths.length > 1","getMultiPathLCA(searchPaths)","rootDirectory: lcaSearchPath","if (!fileStats.isDirectory())"],"whole immutable upload-search behavior");
contains(uploadEntry,["searchResult.filesToUpload","searchResult.rootDirectory"],"whole immutable uploader actual arguments");
need(C.archive_prefix==="main3908-original35-artifact"&&C.source_output_prefix==="main3908-original35-execution-source","two actual ZIP namespaces");
need(eq(C.required_ZIP_members,["main3908-original35-artifact/complete-evidence.tar.gz","main3908-original35-artifact/complete-archive.json","main3908-original35-artifact/archive-summary.json","main3908-original35-execution-source/report.json"]),"entire four required ZIP members");
need(eq(C.required_original_paths,["invocations/original-public-eight-phases/intent.json","invocations/original-public-eight-phases/result.json","invocations/original-public-eight-phases/stdout.bin","invocations/original-public-eight-phases/stderr.bin","phase-cold.json"]),"exact five mandatory original diagnostic files");
need(eq(C.optional_original_paths,["phase-finalize.json","complete-execution.json","native/public-cli.json","native/run.json"]),"exact four optional original files");
const packageBody=block(A,"def","package","original archive");
const manifest=literalObjectKeys(packageBody,"manifest = ","original manifest"),summary=literalObjectKeys(packageBody,"summary = ","original summary");
need(eq(manifest.keys,C.manifest_keys),"every complete original manifest key");
need(eq(summary.keys,C.summary_keys),"every complete original summary key");
const originalInventory=block(A,"def","inventory","original archive"), originalPhysical=block(A,"def","physical","original archive"), originalReport=block(Common,"def","report","original common");
contains(originalInventory,['sorted(root.rglob("*"))','name = path.relative_to(root).as_posix()','result[name] = physical(path)'],"original Path order and full input population");
contains(originalPhysical,["before.st_nlink >= 1","stat.S_IMODE(before.st_mode)",'"physical":old'],"original hardlinks and seven-field/mode record retained");
contains(originalReport,["if len(raw) > 900000",'path.name + ".parts/part-%04d.json"','Path(str(path) + ".index.json")'],"only allowed original source-report companions");
for(const [raw,name,expected,label] of [[R,"stable",["path","expected=None","maximum=None"],"R"],[R,"stable_digest",["path","expected","before"],"R"],[R,"write_raw",["path","raw"],"R"],[R,"save",["path","value"],"R"],[R,"export_complete",["D","contract","output"],"R"],[DL,"api_json",["contract","suffix","token","destination"],"D"],[DL,"download",["contract","token","destination"],"D"],[DL,"parse_json",["raw"],"D"],[DL,"binary_chunks",["member","raw","role"],"D"],[Z,"zip_directory",["raw","expected_names","maximum"],"Z"],[Z,"whole_zip",["raw","expected_names","known_pins","maximum","output=None"],"Z"]]){params(raw,name,expected,label);block(raw,"def",name,label);}
const f={};for(const name of ["inputs","official","zip_names","original_row","archive_metadata","selection","original_header","tar_receive","diagnose","receive","main"])f[name]=block(N,"def",name,"new receive");
const gz=block(N,"class","GzipReader","new receive");block(K,"def","controls","new future controls");block(K,"def","main","new future controls");
const cold=block(Run,"def","cold","original execution"),invoke=block(Run,"def","subprocess_runner","original execution"),originalMain=block(Run,"def","main","original execution");
contains(cold,['"--profile", "main3908", "--baseline-root"','"--upstream-root"','str(args.output / "native")','invoke("original-public-eight-phases"'],"actual original cold command");
contains(invoke,['directory = root / "invocations" / name','C.report(directory / "intent.json", record)','C.report(directory / "result.json", record)','for channel in ("stdout","stderr")','invocations.append(record)'],"five selected outputs derive original invocation");
contains(originalMain,['C.report(args.output / ("phase-"+args.phase+".json"),result)','"complete_outer_invocations":invocations','result["error"] = traceback.format_exc()'],"complete cold phase output exists even on recorded phase failure");
contains(f.official,['prefix + "/attempts/1/jobs?per_page=100"','"completed", "failure"','jobs == frozen[1] and artifacts == frozen[2]'],"complete live/frozen original failure custody");
contains(f.zip_names,['row.orig_filename','required <= set(names)','report.json.index.json',String.raw`r"/report\.json\.parts/part-[0-9]{4}\.json"`],"full actual ZIP namespace allowlist");
contains(f.original_row,['set(physical) == set(FIELDS)','all(type(physical[key]) is int for key in FIELDS)','physical["st_nlink"] >= 1','row["mode"] == stat.S_IMODE(physical["st_mode"])'],"lossless seven Python integer fields and original mode");
contains(f.archive_metadata,['set(manifest) == set(contract["manifest_keys"])','set(summary) == set(contract["summary_keys"])','summary["manifest"] == identity(manifest_raw)','(terminal is None) == (manifest["terminal_identity"] is None)'],"entire manifest/summary/terminal identities");
contains(f.selection,['set(required) <= set(files)','set(optional) & set(files)','PurePosixPath(name).parts','maximum_selected_member_bytes','maximum_selected_total_bytes','if name not in files'],"strict complete selection and explicit optional absences");
const headerLines=['member = tarfile.TarInfo("evidence/" + name)','member.size = row["identity"]["bytes"]','member.mode = row["mode"]','member.uid = member.gid = member.mtime = 0','member.uname = member.gname = ""'];for(const line of headerLines){need(packageBody.includes(line)&&f.original_header.includes(line),"exact original header construction "+line);}
contains(f.original_header,['format=tarfile.PAX_FORMAT, encoding="utf-8", errors="strict"'],"strict complete PAX header emission");
contains(gz,['BLOCK','self.decoder = zlib.decompressobj(31)','self.decoder.decompress(self.pending, amount - total)','self.pending = self.decoder.unconsumed_tail','not self.decoder.unused_data','not self.pending and not self.stream.read(1)','sha256=self.compressed_hash.hexdigest()) == self.expected','self.expanded_count <= self.maximum','self.read(1) == b"" and self.ended','after == self.before =='], "single gzip bounded read/checksum/ISIZE/EOF/physical custody");
contains(f.tar_receive,['sorted(files, key=lambda name: PurePosixPath(name).parts)','reader.exact(len(header)) == header','min(BLOCK, row["identity"]["bytes"] - count)','pin == row["identity"]','reader.exact(padding) == b"\\0" * padding','tail = 1024 + (-(position + 1024)) % 10240','reader.exact(tail) == b"\\0" * tail','complete_tar = reader.finish()','set(received) == set(selected)','reader.close()'],"whole TAR traversal in exact original order, all bodies and EOF");
contains(f.tar_receive,['destination.open("xb")','target.flush()','os.fsync(target.fileno())','R.stable(destination, pin,','original_physical=row["physical"]','original_mode=row["mode"]'],"fresh selected binary outputs and independent complete readback");
contains(f.diagnose,['len(argv) == 13','argv[1:4] == ["-I", "-S", "-B"]','argv[11:] == ["--output", manifest["complete_output_root"] + "/native"]','phase["complete_outer_invocations"] == [result]','result["stdout"] == identity(originals[prefix + "stdout.bin"])','result["stderr"] == identity(originals[prefix + "stderr.bin"])','child_stderr_not_decoded_or_rewritten=True','underlying_failure_cause_inferred=False','public_qualification="HOLD"'],"original diagnostic argv/context/arbitrary stream identities without inferred child cause");
contains(f.receive,['D.download(contract, token, zip_path)','Z.zip_directory(raw, names, contract["limits"]["maximum_expanded_ZIP_total_bytes"])','sum(row["expanded"] for row in rows)','Z.whole_zip(raw, names, {}, contract["limits"]["maximum_expanded_ZIP_total_bytes"], output=cache)','cache / "complete-members"','whole["complete_members"][ap + "complete-evidence.tar.gz"]["identity"]','manifest["archive"]["identity"]','R.stable_digest(zip_path, contract["zip"], physical)','before == after'],"real unchanged D/R/Z return schemas and whole fixed archive identities");
contains(f.main,['choices=("receive", "export")','not output.exists() and not cache.exists()','return R.export_complete(D, contract, output)','except BaseException as recording:','error.add_note("Complete failure recording also failed: " + repr(recording))','error.add_note("Complete export failure recording also failed: " + repr(recording))','all_prior_original_bytes_preserved=True'],"one fresh attempt, strict export, primary failure and secondary recording error");
const exp=block(R,"def","export_complete","unchanged exporter duplicate interface capture");
contains(exp,['offsets = list(range(0, len(raw), limits["raw_part_bytes"])) or [0]','len(row) == 12','total_encoded = encoded_total + sum(len(row["encoded"]) for row in inventory_chunks)','write_raw(output / "transport-inventory.json", inventory_raw)','total_encoded <= limits["maximum_encoded_characters"]','state == fact["current_physical"]'],"empty file/strict12/all inventory/full 4MiB refusal and stable bytes");
need(exp.indexOf('write_raw(output / "transport-inventory.json", inventory_raw)')<exp.indexOf('total_encoded <= limits["maximum_encoded_characters"]'),"full proposed inventory retained before budget refusal");
need(exp.indexOf('total_encoded <= limits["maximum_encoded_characters"]')<exp.indexOf('for row in inventory_chunks:\n        print('),"no partial transport before aggregate admission");
need(!/\bsubprocess\.|\bos\.system|\btorch\.|\.extractall\(/i.test(N.replace(/original_native_rerun/g,"").replace(/native_reexecuted/g,"")),"receiver contains no process/Torch or extractall invocation");
contains(K,['M.tar_receive(R, fake','M.selection(fake, files)','M.zip_names(make_zip(exact), contract)','M.isolated()','M.inputs(args.source_lock_sha256)'],'future controls invoke real reviewed entry points');
for(const name of ["gzip-crc","gzip-isize","gzip-truncated","gzip-trailing","gzip-second-member","header-mode","payload-sha","nonzero-payload-padding","nonzero-final-padding","additional-TAR-record","missing-required","whole-member-cap","whole-selection-cap","bare-archive-template","unexpected-ZIP-member"])need(K.includes('"'+name+'"'),"future explicit rejection control "+name);
need(K.includes('("../escape", "/absolute", "double//slash", "trailing/", "back\\\\slash")'),"future five canonical path refusals");
need(C.original_failure_reclassified===false&&C.runtime_qualified===false&&C.full_original_qualification===false&&C.actual_selected_population===null&&C.actual_selected_bytes===null,"SOURCE contract preserves all pending/failed qualification boundaries");
need(Q.qualification.SOURCE_only===true&&Q.qualification.actual_Python_executed===false&&Q.qualification.actual_artifact_downloaded===false&&Q.future_CPythonsynthetic_controls.executed===false,"author claims SOURCE only and future controls unexecuted");
return {schema:"heptatorch.main3908.original35.cold-failure.independent-source-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_ONLY",check_count:checks.length,complete_checks:checks,complete_production_roster:O.complete_production_roster,complete_function_bodies:bodies,original_manifest_fields:manifest,original_summary_fields:summary,complete_new_workflow:wf,complete_fixed_contract:C,official_sources:Object.fromEntries(["original-run.json","original-jobs.json","original-artifacts.json"].map(k=>[k,D[k].pin])),findings:[],scope:{actual_child_error:"UNKNOWN_UNTIL_ORIGINAL_BYTES_RECEIVED",original_run_conclusion:"failure",actual_payload_read:false,Python_executed:false,ZIP_or_TAR_decoded:false,native_or_Torch_executed:false,original_job_logs_read:false,author_suite_reexecuted:false,producer_source_modified:false,qualification:"SOURCE_ONLY_HOLD_ACTUAL"}};
}