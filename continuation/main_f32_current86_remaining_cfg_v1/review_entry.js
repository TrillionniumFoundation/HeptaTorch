return async function(IO,H) {
 const PROGRAM={"path":"continuation/main_f32_current86_remaining_cfg_v1/review_source.js","blob_sha":"bd08da252cdf8899375c7cc4cf421337634320c9","bytes":49565,"sha256":"81c9da212de00de35be4a7765cb26a54db1512fa869719a61367cefa6c4054ca"};
 const FINDING={"path":"continuation/main_f32_current86_remaining_cfg_v1/complete-hosted-finding.json","blob_sha":"c91cda602a9b6bd56b9c5df3012edee946893806","bytes":253222,"sha256":"502db958db1d77739680547fb4f0b20501d00e1c6d50e0e68bf70471143b401c"};
 const expected=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const check=(raw,p)=>{if(JSON.stringify(H.identity(raw))!==JSON.stringify(expected(p)))throw Error("complete review artifact identity");};
 const raw=await IO.read(PROGRAM);check(raw,PROGRAM);
 const result=await Function(raw+";return reviewRemainingCFGSource;")()(IO,H);
 const sealed=await IO.read(FINDING);check(sealed,FINDING);
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete remaining-CFG finding differs");
 return {status:"PASS_COMPLETE_REMAINING_CFG_REPLAY",check_count:result.check_count,whole_read_count:result.whole_read_count,whole_read_bytes:result.whole_read_bytes,finding:FINDING,complete_finding_byte_equal:true,actual_CPython_executed:false,actual_native_executed:false,qualification_transferred:false};
};
