return async function(IO,H){
 const program={"path":"continuation/actual_collector_terminal_recovery_v1/actual-integrated86-F64-success-v1/peer-numeric-readback-v1/review.js","blob_sha":"125b60350ecfa06c66632d3bc938c9ef1e4cb440","bytes":42249,"sha256":"522250c72b77d6330a43e2c46a37f639543f7159508179e52b12f5bfef8f3bc3"};
 const finding={"path":"continuation/actual_collector_terminal_recovery_v1/actual-integrated86-F64-success-v1/peer-numeric-readback-v1/findings.json","blob_sha":"851037c1bb186061ee3aafe3e9e72f113027c626","bytes":226091,"sha256":"8fc3790729fc6d7d0fa1ecc9c6d57a0e7b37460216cf7b8793807953037c2453"};
 const raw=await IO.read(program);
 const actual=await Function(raw)()(IO,H);
 const actualRaw=JSON.stringify(actual,null,2)+"\n";
 const expected=await IO.read(finding);
 if(actualRaw!==expected)throw Error("integrated86 observed numeric peer sealed replay mismatch");
 return actual;
}
