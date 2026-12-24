async function replayExpandedTruth(H,IO){
  const input={"path":"continuation/i64_expanded_truth_client_v1/input.json","blob_sha":"a02d572d375a0878cf0bdd0317f20780aa5d2e65","bytes":41038,"sha256":"1b84b5ca698f13fccacb3483d698655655ef01700495d0f82b8e2f629fce1970"};
  const reviewer={"path":"continuation/i64_expanded_truth_client_v1/review.js","blob_sha":"15f9b842917b51d295627e38c95a300992c74e7c","bytes":9779,"sha256":"fdc407caa3646fc14bb53c3970ed852cc3d0b6a26dd7b9cd9fd35d3867aa19ed"};
  const expected={"path":"continuation/i64_expanded_truth_client_v1/construction-review.json","blob_sha":"381ad6661d62c5f39ea3b58caa131436461dfe60","bytes":71923,"sha256":"8b27c4924e4f53ddf1011f576230c6630324ea62b017c435fc417c1bf5c9ff91"};
  const code=await IO.read(reviewer);
  const actual=await Function(code)()(H,IO,input);
  const raw=JSON.stringify(actual,null,2)+"\n";
  const old=await IO.read(expected);
  if(raw!==old)throw Error("complete sealed hosted finding differs");
  return actual;
}
return replayExpandedTruth;
