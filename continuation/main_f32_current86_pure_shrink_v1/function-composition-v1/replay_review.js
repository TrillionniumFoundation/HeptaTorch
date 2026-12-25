return async function(IO,H){
 const R={"path":"continuation/main_f32_current86_pure_shrink_v1/function-composition-v1/review.js","blob_sha":"641eec99ed89a8bff81adc99641349ce2a14d9e3","bytes":23328,"sha256":"7e07fc488c4fffaa7bf3d5a6519a0321fffa8cb93cead1805c8e842b145a9eea"},I={"path":"continuation/main_f32_current86_pure_shrink_v1/function-composition-v1/input.json","blob_sha":"24442146dc1ffbd08fe47d0a5dfe58acad388c35","bytes":48380,"sha256":"93282426fe867f17f065b706b5295251f98287c17842eb33001cc869c910cc2c"},F={"path":"continuation/main_f32_current86_pure_shrink_v1/function-composition-v1/findings.json","blob_sha":"5da2a6b352fe815cad97db98d704840a62e9963e","bytes":50314,"sha256":"fa55409fab98c906d807105637d6ab388e646bd192d85bcbb15d0de60b705bdd"};
 async function whole(p){const raw=await IO.read(p),id=H.identity(raw);if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("complete entry identity "+p.path);return raw;}
 const reviewer=await whole(R);await whole(I);
 const result=await Function(reviewer)()(IO,H,I,R),actual=JSON.stringify(result,null,2)+"\n",expected=await whole(F);
 if(actual!==expected)throw Error("complete independent pure-Shrink function finding differs");
 return result;
};
