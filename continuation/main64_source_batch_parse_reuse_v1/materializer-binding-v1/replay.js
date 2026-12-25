return async function(IO,H){
 const R={"path":"continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/review.js","blob_sha":"fb458765628413a22de2ffb0eacf40bb0f57cb68","bytes":18738,"sha256":"34716ddcd2e986240bb6bb7c3dc8d3aa3e786f01c2658d97ab8d9d0c2ad46684"};
 const F={"path":"continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/findings.json","blob_sha":"456ce1b6de5cb5413ec9d039246e4c9e38f88b44","bytes":120453,"sha256":"490fcd191af381b558b932992058cb5739676627fa9eebaf537a2214a64b2b2c"};
 const source=await IO.read(R), sr=H.identity(source);
 if(sr.blob_sha!==R.blob_sha||sr.bytes!==R.bytes||sr.sha256!==R.sha256)throw Error('complete materializer reviewer identity differs');
 const expected=await IO.read(F), ef=H.identity(expected);
 if(ef.blob_sha!==F.blob_sha||ef.bytes!==F.bytes||ef.sha256!==F.sha256)throw Error('complete sealed materializer finding differs');
 const got=await Function('return '+source)()(IO,H);
 if(JSON.stringify(got,null,2)+'\n'!==expected)throw Error('complete materializer finding differs');
 return got;
};
