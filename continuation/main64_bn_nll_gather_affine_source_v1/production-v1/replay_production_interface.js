return async function runFourComponentProductionInterfaceReview(IO,H){
 const pins={"reviewer":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/review_production_interface.js","blob_sha":"fce0152907afb47b08b861afa5acee0a85c1f640","bytes":22421,"sha256":"3e1b5e6cd517f3fe13a1d8a583a215653d74dc5f59aa0aca09be32539341c1ac"},"input":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/review-input.json","blob_sha":"5b448bb6fb11b78b9b2ff3b28573782b086a42fc","bytes":12786,"sha256":"69bd21439c3ef3efd862294497b1601931c05c3ca0d2db36fb98a8405d83980c"},"finding":{"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/production-interface-review.json","blob_sha":"70d5e9840071ba48b841f4174b341a4497366b64","bytes":13654,"sha256":"cf1174871b12add21b4e648054dfef7b481691f75882c1db715b40af690299b4"}};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function whole(p){const s=await IO.read(p);if(typeof s!=="string"||!same(H.identity(s),p))throw Error("complete review input identity");return s;}
 const input=JSON.parse(await whole(pins.input));
 const code=await whole(pins.reviewer);
 const expected=await whole(pins.finding);
 const result=await Function(code+";return reviewFourComponentProductionInterface;")()(IO,H,input);
 if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("entire production-interface review differs from sealed finding");
 return result;
};
