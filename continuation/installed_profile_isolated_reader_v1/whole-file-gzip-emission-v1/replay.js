(async function(IO,H){
const R={"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/review.js","blob_sha":"7bd10ebaacaa2338769929d1a0ff24da3f97e7b2","bytes":15414,"sha256":"ddcc8a711c9fdc0ee1953205c1661da5ac354cde798ad977d82fc962c4e85dd1"},F={"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/findings.json","blob_sha":"4cd3689b1d2cb178bf60fda036f3f83435ca4728","bytes":88044,"sha256":"bcb10b9e5ebc4d1050a9396867814f7e2bfef2ff271fb20c9df1a23fcc9cb160"};
function need(ok,message){if(!ok)throw Error(message);}
function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const raw=await IO.read(R);need(equal(H.identity(raw),id3(R)),"complete fixed reviewer");
const result=await Function("return "+raw)()(IO,H),sealed=await IO.read(F);
need(equal(H.identity(sealed),id3(F)),"complete sealed finding");
need(JSON.stringify(result,null,2)+"\n"===sealed,"all complete replayed evidence equals sealed finding");
return{status:"PASS_COMPLETE_STATIC_GZIP_COMPONENT_REPLAY",checks:result.checks,whole_files:result.whole_file_count,whole_bytes:result.whole_file_bytes,finding:F,CPython_executed:false,all49_runtime_compression_fit_pending:true};
})
