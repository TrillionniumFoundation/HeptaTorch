function assembleOriginal94ReportReceiver(input,U) {
  "use strict";
  const identity=typeof U==="function"?U:U.identity,checks=[];
  const canonical=x=>JSON.stringify(x,null,2)+"\n";
  const need=(ok,name)=>{if(!ok)throw Error(name);checks.push({name,pass:true});};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const S=input.source_inputs;
  for(const [name,row]of Object.entries(S))need(same(identity(row.raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"whole input "+name);
  const run=JSON.parse(S.run.raw),jobs=JSON.parse(S.jobs.raw),artifacts=JSON.parse(S.artifacts.raw);
  const application=JSON.parse(S.application_contract.raw),native=JSON.parse(S.gate_contract.raw);
  const index=JSON.parse(S.log_index.raw),workflow=JSON.parse(S.workflow.raw);
  need(run.id===50443760887&&run.head_sha==="c9eec592419bc9cce4ac41c91e16c5513159de6f"&&run.conclusion==="success"&&run.run_attempt===1,"fixed actual original94 run");
  need(jobs.total_count===1&&jobs.jobs[0].id===155645922011&&jobs.jobs[0].steps.length===31,"complete actual original31-step job");
  need(artifacts.total_count===2&&artifacts.artifacts.length===2,"both original artifacts retained");
  const artifact=artifacts.artifacts.find(x=>x.id===17294009674);
  need(artifact&&artifact.size_in_bytes===177627655&&artifact.digest==="sha256:82e856f4d0359d169b1280676e84667f6fcf32698bc33caa11afb93c187c326b","fixed application ZIP only");
  need(index.whole.bytes===2528133&&index.whole.sha256==="b9916b970362228e690fef106d654aa9d21b53436d2db07675303b9fb08baa7d"&&index.parts.length===4,"frozen full original log index; log bytes not reread during this source assembly");
  let cursor=0;for(const row of index.parts){need(row.offset_bytes===cursor,"complete log part offset");cursor+=row.bytes;}
  need(cursor===index.whole.bytes,"complete log partition EOF");
  need(application.source.bytes===11299969&&application.source.sha256==="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"&&same(application.source,native.candidate),"actual original3439 source both contracts");
  need(native.functions===3439&&native.units===62&&native.cold_builds===2&&application.Torch_executed_this_run===false,"original execution scope unchanged");
  const NS="tools/original94_combined3439_report_receive_v1",WF=".github/workflows/hia-original94-combined3439-report-receive.yml";
  const oldNS="tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1";
  const workspace="/home/runner/work/HeptaTorch/HeptaTorch";
  const expected={};
  for(const [root,key]of [[workspace+"/.toolchain/public32-fixed-base/","base_inputs"],[workspace+"/"+oldNS+"/","local_inputs"],[workspace+"/","repository_inputs"]])
    for(const [name,pin]of Object.entries(native[key])){need(!Object.hasOwn(expected,root+name),"unique original native input "+key+"/"+name);expected[root+name]=pin;}
  expected[workspace+"/"+oldNS+"/contract.json"]=identity(S.gate_contract.raw);
  need(Object.keys(expected).length===327,"all327 original native inputs");
  const knownReports={
    "original94/admission/result.json":{bytes:372483,sha256:"724116bbca3ec1b548e56a167caf89baa7de26c86ab52210030ed2ac7878b287"},
    "original94/a/report.json":{bytes:145589,sha256:"49d9933ee6b59ac87f705fac9da0e29b0a7f740f103f3054c59be924e7a0c0b6"},
    "original94/b/report.json":{bytes:145587,sha256:"5adc9e7c4c709fed4b0078314d3aacbc5b84fd9d9a806ad1492c2189831fa9c1"},
    "original94/qualification/report.json":{bytes:1516282,sha256:"62cd5a188d4eeaa75ecd70bc9ad6c39ad342027983610c3dd332cfefeb32d2ba"}
  };
  const gzip={bytes:179420792,sha256:"d5ba64b8e4e32427959c7f369024ad79be898cc0bb29ae262cc4f29f67a219ca"};
  const required=Object.keys(knownReports).concat(["original94/admission/cold-binding/binding.json","original94/admission/reference/report.json","original94/admission/image-a.json","original94/admission/image-b.json"]);
  for(const side of ["a","b"])for(const name of ["prepared/source-admission.json","UInt64-factory-control/report.json","native94/report.json","pure94/report.json","strict92/report.json"])required.push("original94/"+side+"/"+name);
  const contract={
    schema:"heptatorch.original94-combined3439-report-receive.source-contract.v1",
    repository:"TrillionniumFoundation/HeptaTorch",repository_id:run.repository.id,
    run_id:run.id,job_id:jobs.jobs[0].id,run_attempt:1,run_head:run.head_sha,
    branch:run.head_branch,workflow_id:run.workflow_id,original_workflow:run.path,original_conclusion:"success",
    complete_original_steps:jobs.jobs[0].steps,current_namespace:NS,current_workflow:WF,
    artifact_id:artifact.id,complete_fixed_artifact:artifact,complete_fixed_artifacts:artifacts,
    zip:{bytes:177627655,sha256:"82e856f4d0359d169b1280676e84667f6fcf32698bc33caa11afb93c187c326b"},
    zip_members:["complete-archive.json","complete-evidence.tar.gz"],gzip,complete_original_file_count:7817,
    original_manifest_identity_previously_received:false,
    complete_original_archive_log_receipt:{application_executed_by_archiver:false,archive:gzip,complete_files:7817,qualification:"HOLD",status:"PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"},
    complete_original_report_locator:{
      files:Object.entries(knownReports).map(([path,identity])=>({complete_payload_inline:false,identity,path})),
      historical_Torch_execution_repeated:false,numerical_execution_by_archiver:false,
      payload_received_by_host:false,qualification:"HOLD",status:"COMPLETE_ORIGINAL94_ARCHIVED_REPORT_LOCATORS_ONLY"},
    original_report_pins:knownReports,required_original_members:required.sort(),
    additional_original_selection:{whole_process_files_below:["original94/a/processes/","original94/b/processes/","original94/admission/processes/"],
      historical_reference_reports_by_whole_identity:{actual_matmul:application.fixed_reference.actual_matmul_report,actual_eleven:application.fixed_reference.actual_eleven_report},
      historical_reference_prefix:"original94/admission/reference/"},
    original_source:application.source,original_source_functions:3439,original_Owner:application.native_gate.Owner_source,
    original_application_contract:identity(S.application_contract.raw),original_native_contract:identity(S.gate_contract.raw),
    original_archive_source:identity(S.archive_source.raw),original_common_source:identity(S.common_source.raw),
    original_qualifier_source:identity(S.qualifier_source.raw),original_workflow_source:identity(S.workflow.raw),
    original_workspace:workspace,original_native_namespace:oldNS,original_native_input_pins:expected,
    original_evidence_root:"/home/runner/work/_temp/hia-retained-int643439-affinity-native",
    original_log_index:index,original_log_index_identity:identity(S.log_index.raw),original_complete_log:index.whole,
    original_snapshots:Object.fromEntries(["run","jobs","artifacts"].map(n=>[n,identity(S[n].raw)])),
    limits:{maximum_outer_member_bytes:536870912,maximum_manifest_bytes:16777216,
      maximum_original_member_bytes:16777216,maximum_selected_original_bytes:67108864,
      maximum_selected_file_count:512,maximum_total_export_bytes:100663296,
      maximum_complete_TAR_proof_bytes:67108864,maximum_encoded_characters:16777216,
      maximum_complete_log_bytes:33554432,maximum_part_bytes:900000,
      maximum_original_stream_bytes:1048576,chunk_characters:16384,maximum_tar_bytes:8589934592},
    limits_scope:"Independent profile: unchanged16MiB selected member/64MiB selected total/96MiB export total/16MiB encoded transport. Complete generated7817-header TAR proof alone has explicit64MiB limit. No prior recovery or execution profile is modified.",
    earlier_archive_failures_preserved:true,original_native_and_reference_rerun:false,
    actual_Torch_execution_this_run:false,original_qualification_recomputed_by_receiver:false,qualification:"HOLD"
  };
  need(contract.required_original_members.length===18,"eighteen whole named application reports before dynamic process/reference selections");
  const contractRaw=canonical(contract),contractPin=identity(contractRaw);
  const functions=raw=>{const ms=[...raw.matchAll(/^def ([a-z_]+)\(/gm)],out={};for(let i=0;i<ms.length;i++)out[ms[i][1]]=raw.slice(ms[i].index,i+1<ms.length?ms[i+1].index:raw.length);return out;};
  const basisDefs=functions(S.bool_driver.raw),copiedNames=["identity","pairs","parse","stable","dump","write","module","official"];
  const copied=copiedNames.map(n=>{need(typeof basisDefs[n]==="string","whole copied bootstrap "+n);return basisDefs[n];});
  const header='#!/usr/bin/env python3\n"""Receive complete fixed original94 archived reports without executing archived code."""\nimport argparse\nimport hashlib\nimport importlib.util\nimport json\nimport os\nfrom pathlib import Path\nimport stat\nimport sys\nimport traceback\n\nHERE = Path(__file__).resolve(strict=True).parent\nROOT = HERE.parents[1]\nNAMESPACE = '+JSON.stringify(NS)+'\nCONTRACT_PIN = '+JSON.stringify(contractPin)+'\nPREFIX = "original94-report-receive/"\nFIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")\n\ndef need(value, message):\n    if not value:\n        raise ValueError("fixed Original94 report receipt: " + message)\n\n';
  const literal=input.literal_admission_metadata+input.literal_archive_cross_bindings+input.export_derivation.complete_current+input.literal_main;
  const driver=header+copied.join("")+literal;
  need(Object.keys(functions(driver)).length===16,"complete driver function roster");
  const archive=input.archive_derivation;
  need(archive.complete_original===S.archive_reader.raw&&same(identity(archive.complete_current),archive.current),"whole archive derivation exact input/output");
  function replayEdits(before,edits,after){
    let cur=before;
    for(const e of edits){need(same(identity(cur),e.original)&&cur.slice(e.at,e.at+e.before.length)===e.before,"exact whole source forward context");cur=cur.slice(0,e.at)+e.after+cur.slice(e.at+e.before.length);need(same(identity(cur),e.current),"exact whole source stage identity");}
    need(cur===after,"complete source derivation");
    for(const e of [...edits].reverse()){need(cur.slice(e.at,e.at+e.after.length)===e.after,"whole coordinate inverse");cur=cur.slice(0,e.at)+e.before+cur.slice(e.at+e.after.length);}
    need(cur===before,"whole exact original restored");
  }
  replayEdits(archive.complete_original,archive.edits,archive.complete_current);
  replayEdits(input.export_derivation.complete_original,input.export_derivation.edits,input.export_derivation.complete_current);
  need(basisDefs.export===input.export_derivation.complete_original,"complete export basis tied to actual corrected Bool driver");
  const construction={schema:"heptatorch.original94-receiving-source-construction.v1",
    basis_driver:identity(S.bool_driver.raw),complete_header:header,complete_copied_functions:copied,
    copied_function_names:copiedNames,complete_new_literal:literal,archive_reader:archive,
    complete_export_derivation:input.export_derivation,authoring_events:input.authoring_events,
    source_only:true,Python_executed:false,artifact_received:false};
  const files={
    "receive.py":driver,"archive_reader.py":archive.complete_current,
    "original_zip.py":S.zip.raw,"original_download.py":S.download.raw,
    "basis-driver.py":S.bool_driver.raw,"source-contract.json":contractRaw,
    "source-construction.json":canonical(construction),
    "original-application-contract.json":S.application_contract.raw,
    "original-native-contract.json":S.gate_contract.raw,
    "original-workflow.json":S.workflow.raw,"original-archive.py":S.archive_source.raw,
    "original-common.py":S.common_source.raw,"original-qualify.py":S.qualifier_source.raw,
    "original-run.json":S.run.raw,"original-jobs.json":S.jobs.raw,"original-artifacts.json":S.artifacts.raw,
    "original-log-index.json":S.log_index.raw
  };
  files["README.md"]="# Complete Original94 archived report receipt\n\nThis isolated workflow receives artifact17294009674 from run50443760887, job155645922011, exact head c9eec592419bc9cce4ac41c91e16c5513159de6f. The prior execution/archive failures remain unchanged. The official successful step status is not treated as delivery of the four original report bodies.\n\nThe fixed177627655-byte ZIP and179420792-byte gzip are fully authenticated. The unchanged strict ZIP parser and metadata-adapted gzip/PAX reader verify all7817 original files, full generated PAX headers, modes, every payload SHA, complete padding and physical EOF. No archived program is imported or executed. Full selected originals are independently reread and checked against the original manifest before900000-byte zlib/base64 parts are emitted. The archive inventory was not previously received; its first SHA is derived only after full fixed ZIP validation.\n\nThe four independently log-pinned reports, their complete child/config/reference reports and original process files are exported without field removal. Full native ELF and all original Owner CAS bodies are not exported. All archive member bytes, including unselected bytes, are validated during receipt. Original finite report outcomes are retained; no numerical, Owner or original qualifier replay occurs. The historical92 Torch reference is not rerun.\n\nLimits apply only to this read-only receiver: original selected files16MiB each, selected total64MiB, complete export96MiB, encoded16MiB, each original stream1MiB and chunks16KiB. The generated full7817-header TAR proof may use64MiB within the same96MiB total. Existing execution budgets and older recovery profiles are unchanged.\n\nSource preparation is not runtime qualification. The retained2 positive/8 rejection gzip/PAX controls run once inside source admission in the eventual CI. This authoring session ran no Python/VM/native/Torch or actual receiver. Every actual error is saved in result.json and the complete attempted output is always uploaded.\n";
  const external=index.parts.map((r,i)=>({path:NS+"/original-job.part-"+i+".log",blob:r.blob,bytes:r.bytes,sha256:r.sha256,encoding:"utf-8",previous_complete_remote_readback:true,current_source_assembly_reread:false}));
  const lock={schema:"heptatorch.original94-combined3439-report-receive.source-lock.v1",
    files:Object.fromEntries(Object.entries(files).map(([n,r])=>[NS+"/"+n,identity(r)]).concat(external.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]))),
    source_only:true,previous_execution_budgets_changed:false,archived_code_executed:false};
  files["source-lock.json"]=canonical(lock);
  const lockPin=identity(files["source-lock.json"]),driverPin=identity(driver),gh=x=>"$"+"{{ "+x+" }}";
  const out=gh("runner.temp")+"/hia-original94-report-receive",cache=gh("runner.temp")+"/hia-original94-report-cache";
  const pinScript="set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B - <<'PY'\nimport hashlib,sys\nfrom pathlib import Path\nassert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\nexpected="+JSON.stringify({[NS+"/receive.py"]:driverPin,[NS+"/source-lock.json"]:lockPin})+"\nfor name,pin in expected.items():\n p=Path(name).resolve(strict=True);raw=p.read_bytes()\n assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==pin\nprint('PASS_FIXED_RECEIVER_ENTRY_AND_COMPLETE_LOCK')\nPY\n";
  const wf={name:"Receive complete original94 reports without replay",
    on:{push:{branches:["hia/continuation-20261215"],paths:[NS+"/**",WF]},workflow_dispatch:{}},
    permissions:{contents:"read",actions:"read"},
    concurrency:{group:"hia-original94-report-receive-"+gh("github.ref"),"cancel-in-progress":false},
    jobs:{receive:{"runs-on":"ubuntu-24.04","timeout-minutes":90,defaults:{run:{shell:"bash"}},steps:[
      {name:"Checkout only exact original94 read-only recovery sources",uses:"actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",with:{"persist-credentials":false,"sparse-checkout":NS+"\n","sparse-checkout-cone-mode":true,"fetch-depth":1}},
      {name:"Verify whole receiving entry and complete source lock",run:pinScript},
      {name:"Receive exact original ZIP and every gzip/PAX member; export full reports",env:{GH_TOKEN:gh("github.token"),ORIGINAL94_RECEIPT_OUTPUT:out,ORIGINAL94_RECEIPT_CACHE:cache},
       run:'set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+NS+'/receive.py --source-lock-sha256 '+lockPin.sha256+' --output "$ORIGINAL94_RECEIPT_OUTPUT" --cache "$ORIGINAL94_RECEIPT_CACHE"\n'},
      {name:"Always preserve all attempted complete receiver outputs",if:"always()",id:"receipt",uses:"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",with:{name:"hia-original94-report-receive-"+gh("github.run_id")+"-"+gh("github.run_attempt"),path:out+"/","include-hidden-files":true,"if-no-files-found":"error","retention-days":30,"compression-level":6}},
      {name:"Record complete receipt artifact identity",if:"always() && steps.receipt.outcome == 'success'",
       env:{RECEIPT_ID:gh("steps.receipt.outputs.artifact-id"),RECEIPT_DIGEST:gh("steps.receipt.outputs.artifact-digest")},
       run:"python3.12 -I -S -B - <<'PY'\nimport json,os,re\nassert re.fullmatch('[1-9][0-9]*',os.environ['RECEIPT_ID'])\nassert re.fullmatch('[0-9a-f]{64}',os.environ['RECEIPT_DIGEST'])\nprint(json.dumps(dict(status='ORIGINAL94_REPORT_RECEIPT_ARTIFACT',artifact_id=int(os.environ['RECEIPT_ID']),sha256=os.environ['RECEIPT_DIGEST']),sort_keys=True))\nPY\n"}
    ]}}};
  need(!canonical(wf).includes("workflow_dispatch\":{\"inputs\""),"no configurable alternate source or execution target");
  const production=Object.fromEntries(Object.entries(files).map(([n,r])=>[NS+"/"+n,r]));
  production[WF]=canonical(wf);
  const result={schema:"heptatorch.original94-receiver-source-assembly-result.v1",
    status:"PASS_SOURCE_ASSEMBLY_ONLY_ACTUAL_REPORT_RECEIPT_PENDING",
    checks,check_count:checks.length,complete_production_identities:Object.fromEntries(Object.entries(production).map(([n,r])=>[n,identity(r)])),
    external_previously_readback_original_log_parts:external,
    production_text_files:Object.keys(production).length,external_log_files:external.length,
    exact_archive_metadata_edits:archive.edits.length,exact_export_source_edits:input.export_derivation.edits.length,
    copied_whole_bootstrap_definitions:copiedNames,
    complete_original_file_count:7817,whole_native_input_count:327,required_report_count:18,
    Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,
    original_artifact_received:false,old_failures_preserved:true,qualification:"HOLD"};
  return {complete_files:production,external_files:external,complete_contract:contract,complete_workflow:wf,complete_construction:construction,complete_result:result};
}
