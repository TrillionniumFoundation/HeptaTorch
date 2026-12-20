async function loadTensor3908PublicCliCopyRepair(read, U) {
"use strict";
const fixed={
  "program": {
    "path": "reports/public_tensor3908_original_report_receive_v1/public-cli-archive-copy-fix-v1/derive.js",
    "blob_sha": "0c924143902d00642cea231f8cb059019ccb94ca",
    "bytes": 14577,
    "sha256": "b9be36abdc6d41de6af43daf8e9aa4924990938555cf7cae24bc96d5552eda31"
  },
  "input": {
    "path": "reports/public_tensor3908_original_report_receive_v1/public-cli-archive-copy-fix-v1/complete-input.json",
    "blob_sha": "aef01e95814854d7dddb09a3f44866e8ce814728",
    "bytes": 724219,
    "sha256": "edb9e07ca6a0d760b6b3fd11d89deccd4180842cd6c6a797c4382f628910f603"
  },
  "result": {
    "path": "reports/public_tensor3908_original_report_receive_v1/public-cli-archive-copy-fix-v1/complete-result.json",
    "blob_sha": "a0e4fcc1ac8a31489306ec2a01eeb048344b9e50",
    "bytes": 1058013,
    "sha256": "cbf57e13800984e0bb310849beda6c7474399919684ffedd0c08d9cb0e84c4cb"
  },
  "production": [
    {
      "path": "tools/public_tensor3908_original_report_receive_v1/receive.py",
      "blob_sha": "d24d5b042ca38d9c50cac51282af7de496078593",
      "bytes": 22874,
      "sha256": "4a5fafa74922e9ec9bf41b4d96424151935601538258430c64a916dbe4701231"
    },
    {
      "path": "tools/public_tensor3908_original_report_receive_v1/contract.json",
      "blob_sha": "b8ed7735ca4f549e093a18b0e3227083ff8c2a92",
      "bytes": 121107,
      "sha256": "d23cf24a732bdb92ba005423d4e7bb41be1b2956eec6c0a3890b6ee6399cebff"
    },
    {
      "path": "tools/public_tensor3908_original_report_receive_v1/README.md",
      "blob_sha": "f12cf610b26c00650831214d81289450d55d324b",
      "bytes": 5832,
      "sha256": "5c253f6cf945ff9d53ea91fdccf921e068393269a9efec82774aa0843350ff5e"
    },
    {
      "path": "tools/public_tensor3908_original_report_receive_v1/source-lock.json",
      "blob_sha": "99b83999bb5e94855dbd3af1164272b40ca309ce",
      "bytes": 2049,
      "sha256": "54f5297436f12ed30f46abeaf214b8661a9e111c93db4a11ae961ae302e88037"
    },
    {
      "path": ".github/workflows/hia-public-tensor3908-original-report-receive.yml",
      "blob_sha": "86ede0d0eb42d78cfbaa0d3b04f013e1f14d1f1e",
      "bytes": 7417,
      "sha256": "4eb430f5ac5247f0ea19691765ba633bf9029ca74006791bcfe2481dcc48a588"
    }
  ]
};
const readRoster=[];
function need(ok,message){if(!ok)throw Error("Tensor3908 copy repair replay: "+message);}
async function one(pin){
 const raw=await read(pin);need(typeof raw==="string","complete original blob text "+pin.blob_sha);
 const id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole blob identity "+pin.blob_sha);
 return {raw,pin};
}
async function group(pins){
 const results=await Promise.allSettled(pins.map(one)),out=[];
 for(let i=0;i<results.length;i++){const r=results[i];if(r.status!=="fulfilled")throw r.reason;out.push(r.value.raw);readRoster.push(r.value.pin);}
 return out;
}
const first=await group([fixed.program,fixed.input,fixed.result]);
const input=JSON.parse(first[1]),expected=first[2],beforeNames=Object.keys(input.complete_before_files);
for(let start=0;start<beforeNames.length;start+=4){
 const names=beforeNames.slice(start,start+4),raws=await group(names.map(n=>input.complete_before_files[n].origin));
 for(let i=0;i<names.length;i++)need(raws[i]===input.complete_before_files[names[i]].raw,"whole embedded before image equals independent immutable source "+names[i]);
}
const evidenceNames=["complete_manifest_review","complete_metadata_join","original_receiver_jobs"];
const evidence=await group(evidenceNames.map(n=>input[n].origin));
for(let i=0;i<evidenceNames.length;i++)need(evidence[i]===input[evidenceNames[i]].raw,"complete actual basis equals original evidence "+evidenceNames[i]);
const derive=new Function(first[0]+";return deriveTensor3908PublicCliCopyRepair;")();
const result=derive(input,U),actual=JSON.stringify(result,null,2)+"\n";
need(actual===expected,"entire1058013-byte source derivation, all checks and all whole inverses byte-for-byte");
const current=await group(fixed.production);
for(let i=0;i<fixed.production.length;i++){
 const item=Object.values(result.complete_after_files).find(x=>x.production_path===fixed.production[i].path);
 need(item&&current[i]===item.raw,"entire repaired production blob "+fixed.production[i].path);
}
return {schema:"heptatorch.tensor3908.public-cli-copy-repair.fresh-replay.v1",
 status:"PASS_ALL_COMPLETE_SOURCE_BLOBS_AND_DERIVATION_REPLAY_ONLY",complete_derived_identity:U.identity(actual),
 complete_source_checks:result.checks,complete_edits:result.complete_coordinate_edits.length,
 complete_before_count:beforeNames.length,changed_files:result.complete_changed_files,
 unchanged_count:result.complete_unchanged_files.length,workflow_lock_edges:result.workflow_lock_edges,
 complete_production:fixed.production,complete_read_roster_in_declared_input_order:readRoster,
 actual_read_count:readRoster.length,source_validation:true,Python_executed:false,ZIP_read:false,
 native_or_Torch_executed:false,actual_future_receiver_qualification:false,refs_written:false};
}
