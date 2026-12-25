return async function replayPowerEvidenceSourceReview(IO,H){
"use strict";
const FIXED={"review":{"path":"continuation/power_complete_evidence_reader_v1/review_source.js","blob_sha":"2852a08870c7761ad0d24491936868daec9f37a6","bytes":11203,"sha256":"98ccd575ac783ae52f7060f07896e412eb01fb8c3d1f1bf8c241f9bfa1da7aa9"},"derivation":{"path":"continuation/power_complete_evidence_reader_v1/complete-source-derivation.json","blob_sha":"f947b2233081d8494c8ea59bf39d5cb804a62fc2","bytes":94680,"sha256":"812b540d8ac6026c51f2870fa0810d90a26b0d440cfd0f532928cd0dd9706b12"},"external":{"path":"continuation/power_complete_evidence_reader_v1/external-admission-map.json","blob_sha":"e6e6eaabc29f8653018af714c937c8a1ec2cb50d","bytes":25818,"sha256":"74aad280a48b142440a40a0de03b4ae1ea23c8578cf8b7e477aa25aac853b5f4"},"finding":{"path":"continuation/power_complete_evidence_reader_v1/source-review-findings.json","blob_sha":"377ebda8e0a66cc87fd8b7070db13fc5cfdeddbd","bytes":15564,"sha256":"ba0c22db106327a733e1c9eb4d24f025daa10d928412cee472a44ff6f25869b8"}};
const raw=await IO.read(FIXED.review),id=H.identity(raw);
if(id.blob_sha!==FIXED.review.blob_sha||id.bytes!==FIXED.review.bytes||id.sha256!==FIXED.review.sha256)throw Error("whole new source reviewer");
const result=await Function("return ("+raw+"\n)")()(IO,H,FIXED.derivation,FIXED.external);
const saved=await IO.read(FIXED.finding),actual=JSON.stringify(result,null,2)+"\n";
if(actual!==saved)throw Error("whole sealed finite source finding differs");
return result;
};
