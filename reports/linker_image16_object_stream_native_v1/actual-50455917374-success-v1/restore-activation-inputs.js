async function restoreActualQualifiedStreamedLinkerInputs(bundle,identity,readBlobRawString){
"use strict";
const names=["run","jobs","artifacts","source","comparison","behavior","whole_log","complete_transport_receipt"];
const actual={evidence:{},object_reports:{}},q=bundle.complete_qualification;
if(q.run_id!==50455917374||q.job_id!==155684330402||q.attempt!==1||q.head_sha!=="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70")throw Error("fixed original official tuple");
if(bundle.complete_26_historical_inputs.length!==26)throw Error("complete eight plus eighteen source population");
for(const row of bundle.complete_26_historical_inputs){
 const raw=await readBlobRawString(row.blob_sha),pin=identity(raw);
 if(pin.bytes!==row.bytes||pin.sha256!==row.sha256)throw Error("whole original input "+row.name);
 const origin={blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};
 const group=names.includes(row.name)?actual.evidence:actual.object_reports;
 if(Object.hasOwn(group,row.name))throw Error("duplicate actual original role "+row.name);
 const expected=names.includes(row.name)?q.evidence[row.name]:q.object_reports[row.name];
 if(!expected||expected.path!==row.qualified_path||expected.bytes!==row.bytes||expected.sha256!==row.sha256)throw Error("qualified path and complete original pin "+row.name);
 group[row.name]={raw,origin};
}
if(Object.keys(actual.evidence).length!==8||Object.keys(actual.object_reports).length!==18)throw Error("complete activation input populations");
return actual;
}
