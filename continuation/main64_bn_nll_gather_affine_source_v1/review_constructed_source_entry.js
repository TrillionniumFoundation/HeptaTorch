return async function runFourComponentSourceArtifactReview(IO,H) {
 const P={"path":"continuation/main64_bn_nll_gather_affine_source_v1/review_constructed_source.js","blob_sha":"226eb84b80135437ba66f5f011b6142627a3a09c","bytes":4871,"sha256":"5394d708efea2db9f5e59cce2ea0f2fcf85708a6418b445d718426ee51d7e207"};
 const raw=await IO.read(P),got=H.identity(raw);
 for(const key of ["blob_sha","bytes","sha256"])if(got[key]!==P[key])throw Error("complete new SOURCE reviewer identity mismatch");
 return await Function(raw+";return reviewFourComponentConstructedSource;")()(IO,H);
};
