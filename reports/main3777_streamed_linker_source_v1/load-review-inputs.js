async function loadMain3777PortableReview(fetchBlob, identity) {
 const manifestPin={blob:"255c302dd612b29924c46a32ce6cdde4823afe6e",bytes:4347,sha256:"d7b69aa1cf85e4f3bc8f1cbc249ddb48cb7d97e1967ba91d216f4a462ced917c"};
 async function fixed(pin){const raw=await fetchBlob(pin.blob);if(typeof raw!=="string")throw Error("fetchBlob must return complete raw UTF8 string");const a=identity(raw);if(a.bytes!==pin.bytes||a.sha256!==pin.sha256)throw Error("whole input mismatch "+pin.blob);return raw;}
 const manifest=JSON.parse(await fixed(manifestPin));if(manifest.schema!=="heptatorch.main3777.portable-source-review-inputs.v1")throw Error("fixed input schema");
 const raw={};for(const[name,pin]of Object.entries(manifest.inputs))raw[name]=await fixed(pin);
 return {raw,pins:manifest.inputs};
}