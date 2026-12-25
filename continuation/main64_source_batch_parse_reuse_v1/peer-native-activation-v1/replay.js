return async function(IO,H){
 const reviewer={"path":"continuation/main64_source_batch_parse_reuse_v1/peer-native-activation-v1/review.js","blob_sha":"2fbb1aab535171e72f036558e661e20824b9fafa","bytes":36963,"sha256":"dd926febb1ba5c07666f340fa577215ad4866dcc90a724b1576a1417c47485a5"};
 const sealed={"path":"continuation/main64_source_batch_parse_reuse_v1/peer-native-activation-v1/findings.json","blob_sha":"1faa8499703340232b53fafee46bc2831cf54519","bytes":489506,"sha256":"016008cda47ff2ef0f1d38524285a97ea96f3dde8255525ad280108521cdf3c5"};
 const raw=await IO.read(reviewer);
 const got=H.identity(raw);
 if(got.blob_sha!==reviewer.blob_sha||got.bytes!==reviewer.bytes||got.sha256!==reviewer.sha256)throw Error('whole peer reviewer identity differs');
 const expected=await IO.read(sealed), expectedId=H.identity(expected);
 if(expectedId.blob_sha!==sealed.blob_sha||expectedId.bytes!==sealed.bytes||expectedId.sha256!==sealed.sha256)throw Error('whole sealed peer finding identity differs');
 const result=await Function('return '+raw)()(IO,H);
 if(JSON.stringify(result,null,2)+'\n'!==expected)throw Error('complete independent unit-parse finding differs');
 return result;
};
