return function composeCold35(input,U,G){
"use strict";
const checks=[];
function need(x,label){checks.push({label,pass:!!x});if(!x)throw Error("Cold35 SOURCE: "+label);}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function ident(raw){return U.identity(raw);}
need(input.schema==="heptatorch.main3908.original35.cold-failure.source-input.v1","fixed input schema");
const NS="tools/main3908_original35_cold_failure_receive_v1",WF=".github/workflows/hia-main3908-original35-cold-failure-receive.yml";
need(input.namespace===NS&&input.workflow_path===WF&&input.branch==="hia/continuation-20261215","fixed new namespace and branch");
const expected=["original_controller.py","original_download.py","original_zip.py","original-run.json","original-jobs.json","original-artifacts.json","original-archive-writer.py.txt","original-execution-run.py.txt","original-execution-common.py.txt","original-execution-contract.json","original-workflow.yml.txt","original-source-check.py.txt","original-public-cli.py.txt","original-upload-search.ts.txt","original-upload-entry.ts.txt"];
need(same(Object.keys(input.dependencies),expected),"all15 whole source/provenance inputs");
const deps={};
for(const name of expected){
 const item=input.dependencies[name],raw=item.complete_raw,pin=item.pin;
 need(typeof raw==="string"&&same(ident(raw),{bytes:pin.bytes,sha256:pin.sha256})&&G(raw,U)===pin.blob_sha,"whole immutable input "+name);
 deps[name]=raw;
}
const c=JSON.parse(input.complete_contract),r=JSON.parse(deps["original-run.json"]),j=JSON.parse(deps["original-jobs.json"]),a=JSON.parse(deps["original-artifacts.json"]),prod=JSON.parse(deps["original-execution-contract.json"]);
need(c.schema==="heptatorch.main3908.original35.cold-failure.receive-contract.v1","new exact receipt contract");
need(c.repository==="TrillionniumFoundation/HeptaTorch"&&c.original.run_id===50626739859&&c.original.job_id===156216260220&&c.original.head==="b3dbba44f8cca20a1596b575043ac4f8ec9823b2"&&c.original.attempt===1,"fixed actual failed tuple");
for(const key of ["id","head_sha","run_attempt","workflow_id","path","event","status","conclusion"]){
 const value={id:c.original.run_id,head_sha:c.original.head,run_attempt:1,workflow_id:461051578,path:".github/workflows/hia-main3908-original35-native.yml",event:"push",status:"completed",conclusion:"failure"}[key];
 need(r[key]===value,"complete original run "+key);
}
need(j.total_count===1&&j.jobs.length===1&&j.jobs[0].id===c.original.job_id,"whole one-job original population");
need(same(c.original.complete_step_numbers,j.jobs[0].steps.map(x=>x.number)),"all original step numbers");
for(const step of j.jobs[0].steps)need(step.status==="completed"&&c.original.step_conclusions[String(step.number)]===step.conclusion,"original step outcome "+step.number);
need(c.original.step_conclusions["11"]==="failure"&&c.original.step_conclusions["17"]==="failure"&&[12,13,14,15,16].every(n=>c.original.step_conclusions[n]==="skipped"),"cold/finalize failures and application skips preserved");
need(a.total_count===1&&a.artifacts.length===1&&a.artifacts[0].id===c.artifact_id&&c.artifact_id===17370392672&&a.artifacts[0].name===c.artifact_name&&a.artifacts[0].size_in_bytes===c.zip.bytes&&a.artifacts[0].digest==="sha256:"+c.zip.sha256&&a.artifacts[0].expired===false,"one fixed whole original artifact");
need(c.zip.bytes===2478883&&c.zip.sha256==="97f3e72d90b1084f5ed73f6361a4a2996d1ec0c3b8c2f209f2713923ea4f91c0","whole original ZIP bytes and SHA");
for(const [key,name]of[["archive_writer","original-archive-writer.py.txt"],["run","original-execution-run.py.txt"],["contract","original-execution-contract.json"],["workflow","original-workflow.yml.txt"],["source_checker","original-source-check.py.txt"],["public_cli","original-public-cli.py.txt"]]){
 need(same({bytes:c.producer[key].bytes,sha256:c.producer[key].sha256},ident(deps[name]))&&c.producer[key].blob_sha===input.dependencies[name].pin.blob_sha,"whole producer provenance "+key);
}
need(same(c.producer.candidate_source,prod.candidate_source)&&same(c.producer.candidate_image,prod.candidate_image),"source/image bound to original producer");
const writer=deps["original-archive-writer.py.txt"],run=deps["original-execution-run.py.txt"],oldWF=deps["original-workflow.yml.txt"],common=deps["original-execution-common.py.txt"],search=deps["original-upload-search.ts.txt"];
for(const token of ['for path in sorted(root.rglob("*"))','tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT)','tarfile.TarInfo("evidence/" + name)','member.uid = member.gid = member.mtime = 0','member.uname = member.gname = ""','physical(path) == row','gzip_EOF_and_full_TAR_payload_readback','st_nlink >= 1'])need(writer.includes(token),"original archive predicate "+token);
for(const token of ['directory = root / "invocations" / name','directory / "intent.json"','directory / "result.json"','directory / "stdout.bin"','directory / "stderr.bin"','invoke("original-public-eight-phases"','args.output / ("phase-"+args.phase+".json")','args.output / "complete-execution.json"'])need(run.includes(token),"original output path "+token);
need(oldWF.includes('main3908-original35-artifact/')&&oldWF.includes('main3908-original35-execution-source/'),"two original uploaded sibling roots");
need(search.includes("const lcaSearchPath = getMultiPathLCA(searchPaths)")&&search.includes("rootDirectory: lcaSearchPath")&&search.includes("if (searchPaths.length > 1)"),"pinned original upload common ancestor implementation");
need(common.includes('name = path.name + ".parts/part-%04d.json" % index')&&common.includes('Path(str(path) + ".index.json")')&&common.includes("900000"),"original source-report storage companions");
const required=["invocations/original-public-eight-phases/intent.json","invocations/original-public-eight-phases/result.json","invocations/original-public-eight-phases/stdout.bin","invocations/original-public-eight-phases/stderr.bin","phase-cold.json"];
need(same(c.required_original_paths,required)&&same(c.optional_original_paths,["phase-finalize.json","complete-execution.json","native/public-cli.json","native/run.json"]),"five required plus four optional originals");
for(const [key,value]of Object.entries({maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384,maximum_encoded_characters:4194304,maximum_export_raw_bytes:402653184}))need(c.limits[key]===value,"unchanged original bound "+key);
need(c.limits.maximum_expanded_TAR_bytes===8589934592&&c.limits.maximum_expanded_ZIP_total_bytes===67108864,"bounded ZIP and streaming TAR extents");
const receive=input.complete_new_receive,control=input.complete_new_check;
need(receive.startsWith("#!/usr/bin/env python3\n")&&control.startsWith("#!/usr/bin/env python3\n"),"two complete new executable sources");
for(const [name,args]of Object.entries({official:"R, D, contract, token, output, label",zip_names:"raw, contract",archive_metadata:"D, contract, manifest_raw, summary_raw",selection:"contract, files",original_header:"name, row",tar_receive:"R, contract, manifest, gzip_path, output, selected",diagnose:"R, D, contract, output, manifest, selected",receive:"R, D, Z, contract, output, cache"}))need(receive.includes("def "+name+"("+args+"):"),"real callable signature "+name);
for(const token of ['Z.whole_zip(raw, names, {}, contract["limits"]["maximum_expanded_ZIP_total_bytes"], output=cache)','sorted(files, key=lambda name: PurePosixPath(name).parts)','reader.exact(len(header)) == header','pin == row["identity"]','reader.exact(padding) == b"\\0" * padding','tail = 1024 + (-(position + 1024)) % 10240','reader.exact(tail) == b"\\0" * tail','zlib.decompressobj(31)','not self.decoder.unused_data','self.decoder.eof','not self.pending and not self.stream.read(1)','self.expanded_count <= self.maximum','original_TAR_whole_hash_was_not_separately_pinned=True','phase["complete_outer_invocations"] == [result]','result["stderr"] == identity(originals[prefix + "stderr.bin"])','return R.export_complete(D, contract, output)','complete_traceback=original','error.add_note('])need(receive.includes(token),"complete byte/failure interface "+token);
need(!receive.includes("subprocess")&&!receive.includes("import torch")&&!receive.includes("from torch")&&!receive.includes('"/logs"')&&!receive.includes(".extractall("),"no process/Torch/log API/unsafe archive extraction");
need(receive.match(/load_module\("/g).length===3,"only three unchanged helpers loaded for receipt");
for(const token of ['"gzip-crc"','"gzip-isize"','"gzip-truncated"','"gzip-trailing"','"gzip-second-member"','"header-mode"','"payload-sha"','"nonzero-payload-padding"','"nonzero-final-padding"','"additional-TAR-record"','"missing-required"','"whole-member-cap"','"whole-selection-cap"','"bare-archive-template"','"unexpected-ZIP-member"','1771234567890123456','b"\\x00\\x01\\x80\\xff" * 262144','original_archive_bytes_read=False'])need(control.includes(token),"future bounded CPython control "+token);
const basenames={"receive.py":receive,"check_source.py":control,"contract.json":input.complete_contract,...deps,"README.md":input.complete_README};
const lock={schema:"heptatorch.main3908.original35.cold-failure.source-lock.v1",files:Object.fromEntries(Object.entries(basenames).map(([name,raw])=>[name,ident(raw)]))};
basenames["source-lock.json"]=JSON.stringify(lock,null,2)+"\n";
const files=Object.fromEntries(Object.entries(basenames).map(([name,raw])=>[NS+"/"+name,raw]));
const pins=Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,ident(raw)])),lockSHA=ident(basenames["source-lock.json"]).sha256;
const preflight='set -euo pipefail\npython3.12 -I -S -B - <<\'PY\'\nimport hashlib,json,os,stat,sys\nfrom pathlib import Path\nPINS='+JSON.stringify(pins)+'\nassert __debug__ and sys.implementation.name=="cpython" and tuple(sys.version_info[:3])==(3,12,3)\nassert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize\nroot=Path.cwd().resolve(strict=True)\nfields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")\nfor name,pin in PINS.items():\n    path=root/name\n    before=path.lstat()\n    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1\n    with path.open("rb") as stream:\n        opened=os.fstat(stream.fileno())\n        raw=stream.read()\n        after=os.fstat(stream.fileno())\n    final=path.lstat()\n    assert all(getattr(before,k)==getattr(opened,k)==getattr(after,k)==getattr(final,k) for k in fields)\n    assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==pin,name\n    if name.endswith(".py"):\n        compile(raw,str(path),"exec",dont_inherit=True,optimize=0)\nprint(json.dumps({"status":"PASS_FIXED_ORIGINAL35_COLD_RECEIVER_SOURCE_ONLY","files":len(PINS),"native_executed":False},sort_keys=True))\nPY\n';
const args=' --source-lock-sha256 '+lockSHA+' --output "$RUNNER_TEMP/hia-main3908-original35-cold-failure-receipt" --cache "$RUNNER_TEMP/hia-main3908-original35-cold-failure-cache"';
const exp=s=>"$"+"{{ "+s+" }}";
const wf={name:"Receive fixed Original35 failed cold invocation bytes",on:{workflow_dispatch:{},push:{branches:[input.branch],paths:[WF,NS+"/**"]}},permissions:{contents:"read",actions:"read"},jobs:{receive:{"runs-on":"ubuntu-24.04","timeout-minutes":20,steps:[
{name:"Checkout exact fixed artifact receiver sources",uses:"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",with:{ref:exp("github.sha"),"persist-credentials":false,"sparse-checkout":NS+"\n"+WF,"sparse-checkout-cone-mode":false}},
{name:"Bind every complete receiver and original provenance source",run:preflight},
{name:"Exercise exact new reader with bounded synthetic bytes only",run:'set -euo pipefail\npython3.12 -I -S -B '+NS+'/check_source.py --source-lock-sha256 '+lockSHA+' --output "$RUNNER_TEMP/hia-main3908-original35-cold-failure-controls.json"\n'},
{name:"Receive only the fixed original failed cold artifact",env:{GH_TOKEN:exp("github.token")},run:'set -euo pipefail\npython3.12 -I -S -B '+NS+'/receive.py'+args+' --phase receive\n'},
{name:"Export every complete selected original and receiver success or failure",if:"always()",run:'set -euo pipefail\npython3.12 -I -S -B '+NS+'/receive.py'+args+' --phase export\n'},
{name:"Retain full original ZIP, cache, controls and all failure bytes",if:"always()",uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",with:{name:"hia-main3908-original35-cold-failure-"+exp("github.run_id")+"-"+exp("github.run_attempt"),path:exp("runner.temp")+"/hia-main3908-original35-cold-failure-receipt\n"+exp("runner.temp")+"/hia-main3908-original35-cold-failure-cache\n"+exp("runner.temp")+"/hia-main3908-original35-cold-failure-controls.json","include-hidden-files":true,"if-no-files-found":"error","retention-days":30}}
]}}};
files[WF]=JSON.stringify(wf,null,2)+"\n";
need(Object.keys(files).length===21,"21 new immutable source/provenance/workflow paths");
need(wf.jobs.receive.steps.length===6&&wf.jobs.receive.steps[4].if==="always()"&&wf.jobs.receive.steps[5].if==="always()","six steps, always export and complete upload");
need(same(wf.permissions,{contents:"read",actions:"read"}),"read-only source and artifact permissions");
need(!Object.keys(files).some(p=>p.includes("main3908_original35_execution_v1")||p==="README.md"),"no existing production or root documentation edited");
const roster=Object.entries(files).map(([path,raw])=>({path,blob_sha:G(raw,U),...ident(raw)}));
return{schema:"heptatorch.main3908.original35.cold-failure.source-result.v1",status:"PASS_COMPLETE_RECEIVER_SOURCE_CONSTRUCTION_ONLY",checks,check_count:checks.length,files,complete_production_roster:roster,source_lock:ident(basenames["source-lock.json"]),unchanged_helper_identities:Object.fromEntries(["original_controller.py","original_download.py","original_zip.py"].map(n=>[n,ident(deps[n])])),original_tuple:c.original,artifact:{id:c.artifact_id,name:c.artifact_name,...c.zip},required_paths:c.required_original_paths,optional_paths:c.optional_original_paths,original_failure_reclassified:false,actual_Python_controls_executed:false,actual_artifact_downloaded:false,actual_archive_decoded:false,original_job_log_read:false,native_reexecuted:false,full_original_qualification:false};
};