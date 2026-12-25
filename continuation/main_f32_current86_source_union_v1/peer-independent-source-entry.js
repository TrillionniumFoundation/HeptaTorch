return async function(IO,H){
 const P={"reviewer":{"path":"continuation/main_f32_current86_source_union_v1/peer-independent-source-review.js","blob_sha":"f7612332d306f125bd39d6ebba4617f3f9002863","bytes":66643,"sha256":"aa3ad67c1b5da2b989f95647bbee4be39c432e69455d6241f19911b2e9368ff7"},"finding":{"path":"continuation/main_f32_current86_source_union_v1/peer-independent-source-review.json","blob_sha":"c99dc7a48527b832614e246ee1b07a63d3c5c044","bytes":273944,"sha256":"637f5ab479d56cad06c15217127a8bc29caa94ad3ce0d7971fbb841d1a177181"}};
 const raw=await IO.read(P.reviewer),sealed=await IO.read(P.finding);
 function exact(s,p){const q=H.identity(s);for(const k of ["blob_sha","bytes","sha256"])if(q[k]!==p[k])throw Error("whole peer identity "+k);}
 exact(raw,P.reviewer);exact(sealed,P.finding);
 const result=await Function("return "+raw)()(IO,H);
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete independent peer replay differs");
 return result;
};
