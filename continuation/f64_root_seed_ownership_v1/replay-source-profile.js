(async function replayRootSeedProducer(readWholePinnedBlob,identityUTF8) {
"use strict";
const program={"path":"continuation/f64_root_seed_ownership_v1/review-source-profile.js","blob_sha":"a4f87b893c9b670f2a54682cb64d54a8b9a40198","bytes":12089,"sha256":"6d692b6d0d6459272ca55aaaca7f765b6f4cd5cec37b4cae3bb956c13e87774e"},expected={"path":"continuation/f64_root_seed_ownership_v1/complete-hosted-producer-review.json","blob_sha":"0f13fe5046ca96c2401f959589245d4ffaa4098e","bytes":102562,"sha256":"c9be8ac8b28f71cb4431181f9d7a1c4c210fe144dc41212d6faeaa64735b98c5"};
const fields=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const body=await readWholePinnedBlob(program);
if(!equal(identityUTF8(body),fields(program)))throw Error("complete review program identity");
const result=await Function("return "+body)()(readWholePinnedBlob,identityUTF8);
const sealed=await readWholePinnedBlob(expected);
if(!equal(identityUTF8(sealed),fields(expected))||JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete deterministic sealed producer finding differs");
return result;
})
