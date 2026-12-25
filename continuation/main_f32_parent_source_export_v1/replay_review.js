(async function replayMainF32SourceExport(readWholePinnedBlob, identityUTF8) {
"use strict";
const PROGRAM={"path":"continuation/main_f32_parent_source_export_v1/review_source_export.js","blob_sha":"3f2daf5fa360a3b500c9fd5ab880fa3582e59652","bytes":19788,"sha256":"eabd6f8eba97c0ac6c7ed3572c5fb0b9ca32dd0d4c95b4a9ee95d96df4ac19fe"}, FINDING={"path":"continuation/main_f32_parent_source_export_v1/complete-hosted-review.json","blob_sha":"385e52a40a035731e38d0527c233d857e2e33460","bytes":42184,"sha256":"b7ec860f274f0f659dbc24331f33a0bbcb797f6bfbab6ac31dcf3e26e4fd0b9a"};
async function whole(pin) {
 const raw=await readWholePinnedBlob(pin);
 if(typeof raw!=="string")throw Error("complete original UTF8");
 const id=await identityUTF8(raw);
 for(const k of ["bytes","sha256","blob_sha"])if(id[k]!==pin[k])throw Error("complete immutable identity "+pin.path);
 return raw;
}
const raw=await whole(PROGRAM);
const observed=await Function("return "+raw)()(readWholePinnedBlob,identityUTF8);
const actual=JSON.stringify(observed,null,2)+"\n";
const sealed=await whole(FINDING);
if(actual!==sealed)throw Error("complete deterministic hosted finding differs");
return observed;
})