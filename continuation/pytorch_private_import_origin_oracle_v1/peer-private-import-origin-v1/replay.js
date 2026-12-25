return async function (IO,H) {
"use strict";
const review={"path":"continuation/pytorch_private_import_origin_oracle_v1/peer-private-import-origin-v1/review.js","blob_sha":"634b367c76e2acc7f9a5f73f25037e4b5ede1135","bytes":24524,"sha256":"590722f1b151baed866a5efed179ed730fbe26e343d2e19fc226321b66e05233"};
const finding={"path":"continuation/pytorch_private_import_origin_oracle_v1/peer-private-import-origin-v1/findings.json","blob_sha":"a85d301d25ca7483e72bf698fd2428a05b50321e","bytes":19980,"sha256":"3b77e8ab20f348302146433fe5044acf84f41c07938042a168cac1ab393f8634"};
function same(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
const source=await IO.read(review);
if(!same(H.identity(source),review))throw Error("whole independent review identity");
const expected=await IO.read(finding);
if(!same(H.identity(expected),finding))throw Error("whole sealed finding identity");
const observed=await Function(source)()(IO,H);
if(JSON.stringify(observed,null,2)+"\n"!==expected)throw Error("complete independent finding replay differs");
return observed;
};
