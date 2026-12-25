async function replayActualF64Case14(IO,H) {
 const reviewer={"path":"continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/review_observed.js","blob_sha":"3d7634a72e8dba78a916b6df582dc5e0be5da6ab","bytes":17621,"sha256":"534e3f7d3f7031c3759585fcefd58437a8dd13edd6e1206549305f05bf8b9bf1"},finding={"path":"continuation/actual_collector_terminal_recovery_v1/actual-f64-v867/complete-observed-finding.json","blob_sha":"5545b86e2f4a966c6c431608792f2799ef659339","bytes":93975,"sha256":"fd29f598376c1790e9fadad27dbdb0c1fc6065f49018ef2abaefad16a91117dd"};
 const sources=await Promise.allSettled([IO.read(reviewer),IO.read(finding)]);
 for(const r of sources)if(r.status!=="fulfilled")throw r.reason;
 const run=Function(sources[0].value+";return reviewActualF64Case14")();
 const observed=await run(IO,H);
 if(JSON.stringify(observed,null,2)+"\n"!==sources[1].value)throw Error("complete original F64 failure review differs");
 return observed;
}
