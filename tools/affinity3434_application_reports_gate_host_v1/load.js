async function loadFixedAffinity3434GateReportHost(readWholeBlob) {
"use strict";
if(typeof readWholeBlob!=="function")throw Error("fixed whole-blob reader required");
const IDENTITY_SOURCE="\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
const bootstrap=new Function(IDENTITY_SOURCE)();
const FILES=[
  {
    "path": "tools/affinity3434_application_reports_gate_host_v1/identity.js",
    "blob": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565",
    "role": "identity"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_host_v1/receive.js",
    "blob": "34c5e0a73dc7b042a322d692342b51cbde1cd8af",
    "bytes": 62392,
    "sha256": "b4769716d2907354f88b2212381d517a4964da84b98db9bb4ff8cd972f1d2e4a",
    "role": "factory"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/receive.py",
    "blob": "df604666186fa98aee9aa45e950af63479fd9958",
    "bytes": 38878,
    "sha256": "6f041de031a0a98748fc66cd872cf1f8bb513be000c6dcf26969ca3d2a8935f2",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/archive_reader.py",
    "blob": "72631e5c45f360d1ea7ffad4c15d313087fdc554",
    "bytes": 15685,
    "sha256": "60903bd20ae20acb792756d66450f413daa82d77a037720094fea1049a06c47e",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_zip_receiver.py",
    "blob": "29647e617c2730c93acf18c708dff6f49cea2f07",
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_download_codec.py",
    "blob": "c5c4224595b69ed9560ed01386f4e73028dc0912",
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_archive.py",
    "blob": "6ba182660c36226a27d773ef3a837126dddd0f95",
    "bytes": 8722,
    "sha256": "56987dfdd33abf224291d6a43d6376ced00cdfdfceae7066022e01adc8771580",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_archive_common.py",
    "blob": "554030ae758c52eb0089e06d0a386918341f0d77",
    "bytes": 6136,
    "sha256": "b18faa8ca7aee08517f4854a93590800990594999705a79359e87f131ccc1b55",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_join.py",
    "blob": "ef92ceb46eaee62d355aa0464c372d12e4e62984",
    "bytes": 32871,
    "sha256": "d8cc34b9d04b13ddd19dd57c57b08d64f62b0f76f640bffddd978b22e5658037",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_workflow.json",
    "blob": "a904b7517f0c098d2690c998ca665ef448a03e76",
    "bytes": 77633,
    "sha256": "5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original_gate_contract.json",
    "blob": "03de3e01113c085182a62b4c331043e9797b4be1",
    "bytes": 47589,
    "sha256": "5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original-run.json",
    "blob": "ba1b70c25817194b136482d9e1309eabe5d29474",
    "bytes": 13820,
    "sha256": "ad610a6229d09ce7af90142ef4e62bfca79758963e8262b5b6203324eb83c078",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original-jobs.json",
    "blob": "4f07c139559796e164e2a069b5e6933f915e36e2",
    "bytes": 9378,
    "sha256": "2064e3b8e186f6d88b429b61625854a05273bd06855bae723e4dbd302b22d857",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/original-artifacts.json",
    "blob": "40e1abda3c5dd982dcd4bd1cc23adad7af444a70",
    "bytes": 794,
    "sha256": "2ede61e6bd83194a0657dcdd71e5929b7c6cdb728649393392958960d39c9573",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/archive-derivation.json",
    "blob": "d363849330386f03e4c630731b12a218dd163f89",
    "bytes": 18222,
    "sha256": "e2025473e1112aeb3e4594e3ee9e4d852fe85f0ea6ca9559f9cf87c2893dc7f2",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/source-contract.json",
    "blob": "042ed1fb5a69f14b05975039f43a64f8dfe6e60e",
    "bytes": 19290,
    "sha256": "f5baf6b9cff04e6dd917418498413910987d56a088e94bff13c130e6821fa9b9",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/README.md",
    "blob": "ae10a67298c09a5e8031ac5c7b493ef7e17c499c",
    "bytes": 5831,
    "sha256": "573423b921d6bfc6bad948dcae8ede6cbf40e8b4266b695f3d97c8cbc18e6d56",
    "role": "admitted-source"
  },
  {
    "path": "tools/affinity3434_application_reports_gate_v1/source-lock.json",
    "blob": "e1ff50a2ee7816fb8222d3577c1b9bd333a77848",
    "bytes": 3051,
    "sha256": "c18049a396981e723c880e447a0a80b8a266306de18e45f3663e684e037aee97",
    "role": "admitted-source"
  },
  {
    "path": ".github/workflows/hia-affinity3434-gate-report-receipt.yml",
    "blob": "22f6c51632015578a147a5522e7fd405b821d766",
    "bytes": 9790,
    "sha256": "b40f54a7300d19c5d304d9483c1d8059af8a6a1e0ec7de563fd7b40260c91c3f",
    "role": "admitted-source"
  },
  {
    "path": "tools/complete_original_job_logs_host_v1/strict-json.js",
    "blob": "851945886d191bd33ef28657c50041462abdf29b",
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212",
    "role": "admitted-source"
  },
  {
    "path": "tools/complete_original_job_logs_host_v1/utf8.js",
    "blob": "0818d7a67e16fccc0c25aef21639e698082bfe11",
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb",
    "role": "admitted-source"
  },
  {
    "path": "tools/explicit2492_short32_failure_host_v1/transport.js",
    "blob": "8bfa268686ee974e00bf0cf45cc50357945d3b6b",
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76",
    "role": "admitted-source"
  },
  {
    "path": "tools/whole_payload_host_v2/dependencies.json",
    "blob": "0ed351d2523fdf6d50560de649fcbb5278deb445",
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f",
    "role": "admitted-source"
  },
  {
    "path": "tools/whole_payload_host_v2/streaming-sha256.js",
    "blob": "bf26d78d1cd622f72e30dfa89fb0b16f66bf2046",
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934",
    "role": "admitted-source"
  }
];

const identity=bootstrap.identity;
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
async function pass() {
 const results=await Promise.allSettled(FILES.map(row=>readWholeBlob(Object.freeze({...row}))));
 const values={};
 for(let i=0;i<FILES.length;i++){
  const row=FILES[i],result=results[i];
  if(result.status!=="fulfilled")throw Error("complete immutable blob read failed: "+row.path+": "+String(result.reason));
  const raw=result.value;
  if(typeof raw!=="string"||!same(identity(raw),row))throw Error("complete immutable source identity mismatch: "+row.path);
  values[row.path]=raw;
 }
 return values;
}
const first=await pass(),second=await pass();
for(const row of FILES)if(first[row.path]!==second[row.path])throw Error("complete immutable source readback differs: "+row.path);
const identityRow=FILES.find(r=>r.role==="identity"),factoryRow=FILES.find(r=>r.role==="factory");
if(first[identityRow.path]!==IDENTITY_SOURCE)throw Error("original identity source changed");
const factory=new Function("return ("+first[factoryRow.path]+");")();
const host=factory(identity),sources=Object.fromEntries(FILES.filter(r=>r.role==="admitted-source").map(r=>[r.path,first[r.path]]));
const admitted=host.admitSources(sources);
const receipt={schema:"heptatorch.affinity3434.application-gate.fixed-host-loader.v1",status:"PASS_COMPLETE_FIXED_HOST_AND_ALL_SOURCE_READBACKS_ONLY",fixed_receiving_run:50394965219,fixed_receiving_head:"7e2ef959889d50360537aec4c8d26d58417471f3",complete_file_count:FILES.length,complete_reads:2*FILES.length,complete_files:FILES,source_admission:admitted,caller_profile_override_accepted:false,original_archive_received:false,actual_receive_invoked:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
return Object.freeze({receipt,receive:args=>host.receive(admitted,args)});
}
