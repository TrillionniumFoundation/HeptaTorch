async function replayBool25ExactLargeReport(fetchBlob,U){
"use strict";
async function read(p){const raw=await fetchBlob(p.blob);if(typeof raw!=="string")throw Error("fetchBlob must return complete raw string");const v=U.identity(raw);if(v.bytes!==p.bytes||v.sha256!==p.sha256)throw Error("whole fixed input mismatch: "+p.blob);return raw;}
const pins={
input:{blob:"50d1e50168ec13d34647bedd123782ab96bcc272",bytes:230486,sha256:"6a945b469145f719cd8b440cf8b014d56a9e17df5798f9018ec0ebe73c4232b6"},
generator:{blob:"a6a67b5026d02caf29819097e24096c6c2461947",bytes:10476,sha256:"b93d5c367f04b4c04e4f9f4ed463c98c3aa47ac3e457fb5c6b37f13cb69467fb"},
candidate:{blob:"37aed106730f6824886c9a26d7dcb4d071ef0e37",bytes:256704,sha256:"f660b5e11f2198566bbb66f7db606fb1a87e0a616e8e3217e43c825d004a1d73"},
reviewer:{blob:"13c4902751c1fc876220b4165ccc562d32bc0948",bytes:9617,sha256:"71f4d2bce4ea028e8bd371d9280eae892603a389796a0bbf3100b6a2387a4a45"},
report:{blob:"6df47f0cca6755d454f44fe29660d24157dec7bc",bytes:19874,sha256:"e293bcdffd72132e2b2e119b2f9a2094eb45c927f991404191b17be5856f1804"}
};
const all=await Promise.allSettled(Object.entries(pins).map(async([k,p])=>[k,await read(p)])),raw={};
for(const result of all){if(result.status!=="fulfilled")throw result.reason;raw[result.value[0]]=result.value[1];}
const input=JSON.parse(raw.input),candidate=JSON.parse(raw.candidate);
const result=new Function("return ("+raw.reviewer+");")()(input,candidate,raw.generator,U);
if(JSON.stringify(result,null,2)+"\n"!==raw.report)throw Error("complete finite review result differs");
return result;
}