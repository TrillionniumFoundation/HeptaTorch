async function runMainF32SourceRecoveryEntry(IO,H) {
 const REVIEW={"path":"continuation/main_f32_actual_source_recovery_v1/review_recovery.js","blob_sha":"0de5f06832dd94d61ae4e7805411c70bac0941ba","bytes":15629,"sha256":"c17beac1e0a82ffa84205926a6679954ad05e5ef4d153f2d7f9e368580e2aa40"}, FINDING={"path":"continuation/main_f32_actual_source_recovery_v1/complete-hosted-finding.json","blob_sha":"a3c82f6362130a44d70d48c541991db485a97a45","bytes":825450,"sha256":"a4a40a2ea4667bdb6b0747aafc13f6def3f856bf0b763b5cc1bc91d786958b40"};
 const raw=await IO.read(REVIEW),expected=await IO.read(FINDING);
 const identity=H.identity(raw);
 for(const k of ["blob_sha","bytes","sha256"])if(identity[k]!==REVIEW[k])throw Error("complete review program identity");
 const actual=await Function(raw+";return runMainF32RecoveryReview")()(IO,H);
 const encoded=JSON.stringify(actual,null,2)+"\n";
 if(encoded!==expected)throw Error("complete independent source recovery finding differs");
 return {status:"PASS_COMPLETE_ROOT_REPLAY",review:REVIEW,finding:FINDING,check_count:actual.check_count,whole_read_count:actual.whole_read_count,whole_read_bytes:actual.whole_read_bytes,source_only:true,numerical_qualification:false,qualification_transferred:false};
}
