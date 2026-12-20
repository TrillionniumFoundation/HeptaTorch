async function prepareTensor3908IndependentSaved188Batches(input,readSource){
"use strict";
const originalPins={
  "profile": {
    "blob_sha": "8d4cae61ac6caec001817405a41422e9def7800d",
    "bytes": 11644,
    "sha256": "56c72fb25b354ae9e415b44175d82ba531e9585f20f8f8627efb4b9f79abe0f9"
  },
  "identity": {
    "blob_sha": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "utf8": {
    "blob_sha": "0818d7a67e16fccc0c25aef21639e698082bfe11",
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "git_publisher": {
    "blob_sha": "fb0fee1e50f410f3bfadee030db46ed764ad2239",
    "bytes": 2738,
    "sha256": "0a956c4db709efc098a474160ea95456931b2b3437f6e435fd78a89db0bba7fd"
  },
  "immutable_io": {
    "blob_sha": "e1672d3fea5001b174a8e98910dd0b168d4c851e",
    "bytes": 4124,
    "sha256": "d015d9ea74fc7d6537795a883583ab6fc05242780672ad2ed663f2b697a6dede"
  },
  "lossless_json": {
    "blob_sha": "851945886d191bd33ef28657c50041462abdf29b",
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "raw_codec": {
    "blob_sha": "800a2b7e03c55c2b82a0bf9d1a9fb285af084fdc",
    "bytes": 9401,
    "sha256": "a6af879dfd7b1c5ffd27bbc6c3c421d28980f0ebbefb47363adb60f3f38b82b9"
  },
  "zip_reader": {
    "blob_sha": "fc2e124c6722026f6f0bf868fd6c9d0d50b707a3",
    "bytes": 15283,
    "sha256": "1d2f67d3913f4212a057e3c31c3f606d321ebe5cacc3899c269ab5c84e67218c"
  },
  "stream_sha": {
    "blob_sha": "bf26d78d1cd622f72e30dfa89fb0b16f66bf2046",
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "prior_bindings": {
    "blob_sha": "696b6d9b842bed4e606e13e8cac5e97c0707c9c4",
    "bytes": 24381,
    "sha256": "0e09f7ea2f3a4f6bdf52f85ac082a489383ee1e093c0000eec86527639f60e61"
  },
  "prior_profile": {
    "blob_sha": "61a25cff03262564c800e0dcbd245d276bf22003",
    "bytes": 5176,
    "sha256": "996697db1a57e1239e2a45a46a47b38472cd2fbb33206145827c1c94cf1864a9"
  },
  "prior_join_source": {
    "blob_sha": "106e6e84350449f317dc492c1eb509bdf3eb8819",
    "bytes": 8465,
    "sha256": "430dfc2eb846d676477487f91ae905ad84dc6539c90379ce4ef032e189f8825a"
  },
  "prior_executor_source": {
    "blob_sha": "65d68ab3c7394eef1df6072cbdc55acfe198549d",
    "bytes": 7008,
    "sha256": "16ea0da82f617c828ca3686960d156042a1861cb46f12938afb75f523e2aa055"
  },
  "original_receiver_source": {
    "blob_sha": "d24d5b042ca38d9c50cac51282af7de496078593",
    "bytes": 22874,
    "sha256": "4a5fafa74922e9ec9bf41b4d96424151935601538258430c64a916dbe4701231"
  },
  "producer/contract.json": {
    "blob_sha": "05f6f7e12b92026285fca89bd47a8ed3feb78971",
    "bytes": 32840,
    "sha256": "553fecee623298b83469b10335cec9747d83b77626ae0f80007fe054c0dee662"
  },
  "producer/source-lock.json": {
    "blob_sha": "2eb04ca151aad5062109082fe1c4c1ea8e1d1fc5",
    "bytes": 2332,
    "sha256": "aadc209f58135bbbfbea49b42317932da7a42a037a197c9c244cc542cd7f7517"
  },
  "producer/original-contract.json": {
    "blob_sha": "b8ed7735ca4f549e093a18b0e3227083ff8c2a92",
    "bytes": 121107,
    "sha256": "d23cf24a732bdb92ba005423d4e7bb41be1b2956eec6c0a3890b6ee6399cebff"
  },
  "producer/original-run.json": {
    "blob_sha": "c24630ba256b56f4b798451a4065c492c6dcd4b6",
    "bytes": 13747,
    "sha256": "cfaa145703cb1dfcad308dc8e239f120d7792633683dabccb220cea092fbfe7c"
  },
  "producer/original-jobs.json": {
    "blob_sha": "2115a27f44070dd718fc290586bc27c3c2b7616b",
    "bytes": 2459,
    "sha256": "cacb8e13166bd80519cb671715b7f2d60d7ef4cb49420f4971cc051b673072ca"
  },
  "producer/original-artifacts.json": {
    "blob_sha": "45bf7563bdb41c50bbb7f97077dbc761b1bb4914",
    "bytes": 800,
    "sha256": "98766e40c3a2eea08f0fbaa7be9e8058f877935cf9e75004b0a9927b537e87f3"
  },
  "producer/receive.py": {
    "blob_sha": "177cd1f2ff8d5712119d7b3e21576c890ecb8f14",
    "bytes": 23900,
    "sha256": "648de0bf7123c0679203028bcbce8269680605c1cb2c49992a506bea9ec490a9"
  },
  "producer/check.py": {
    "blob_sha": "6c4289a278a1ae5665a5ac3928d928721a16ef7d",
    "bytes": 8135,
    "sha256": "d1484de64c3391dd6e2d0731ee1308a928720634e13a7159255cfead82a87515"
  },
  "saved/join_ready": {
    "blob_sha": "fadc8333a0affb0270bc44599a421de55ee6ccd6",
    "bytes": 3316,
    "sha256": "d6c0efb9cb3337e570280a2d6dfaab6280d1bcc85fffbfab9355a603ae162b02"
  },
  "saved/join_result": {
    "blob_sha": "9489f9ed66d3ba36940394918a6b2cf300c68dfa",
    "bytes": 18923,
    "sha256": "6f211907f2dbc742cff0b8235af20c81d8de110806bdb9e3b8c6df15eb23487b"
  },
  "saved/directory": {
    "blob_sha": "8d140f0093dddbb504f94fe8b0c74d92fdd00fd7",
    "bytes": 219755,
    "sha256": "fc5da45dd80048f274beaccb038496a6e8949541d365fbdc69792b50d7b548d3"
  },
  "saved/window0_binding": {
    "blob_sha": "5d7a456a65b9ad569a562024b205ed8a0db43630",
    "bytes": 1122842,
    "sha256": "af1c3e9b0fc03709e95d38b091cc29bcfdeaa5de027aa86c664f04401514cfc1"
  },
  "saved/window1_binding": {
    "blob_sha": "64107b1f1c66496c8f17c7789997ca9cfe307ace",
    "bytes": 1122866,
    "sha256": "69f0d566700822c173bad4ec9268513e3522871dff0d17faac7b6e550adf3900"
  },
  "saved/window0_terminal": {
    "blob_sha": "743957b726528c270cb03c60cdb926943408ccb0",
    "bytes": 22587,
    "sha256": "d7a0ceda8eeba4091ca571f940d52cc7b48dc926a811a4900243ca6ac43a1e19"
  },
  "saved/window1_terminal": {
    "blob_sha": "a4f585b0164e8b89b54585a3c5825caef09a41e8",
    "bytes": 22586,
    "sha256": "7380ab06b7c5699b5a61be3819a3cf03209d55084b9c9413801e802a87779315"
  },
  "saved/window0_receipt": {
    "blob_sha": "64f94190628e3e066871a3b1785c203e1009adc1",
    "bytes": 537322,
    "sha256": "e5057fd24cdbdefccd96a33ec3e984275b51e1fef3e69dc7f58f05082b63d5fb"
  },
  "saved/window1_receipt": {
    "blob_sha": "951fa1dd3e9a2e764e62ab22ac944bcf695a5195",
    "bytes": 537343,
    "sha256": "09411fbd4acc1cd012b6b9564d4e12a8612356834e9de811a435a01cbaa3695b"
  },
  "saved188_bindings": {
    "blob_sha": "8e8cc89a5e479ecd009a278238e7ed6c873553b3",
    "bytes": 26815,
    "sha256": "ba1aefde22f84ea9f2f8bddd2c4378217f97c798ea0b61a9ebf4fa217631edbf"
  },
  "saved188_receive": {
    "blob_sha": "76f81c3ac092987053c97bab9104e782a4e1d55e",
    "bytes": 19324,
    "sha256": "5cb449bf611c15abef88a4b7dbf4718dab2012cfa00226d22e7d119201f59f59"
  },
  "expected_plan": {
    "blob_sha": "6f2ac9d3ffe667aba67c4eaf0a1c56048174d2bd",
    "bytes": 745409,
    "sha256": "fbe4117fffd45b6f066ee1c1c4839a9f4db421f4fbfbaf481698e12c1b329a9d"
  },
  "loader": {
    "blob_sha": "c83ff950981e984c5a6daa19aec547ec27f3dac3",
    "bytes": 13589,
    "sha256": "5e3942bc4d49d19b0c8a646164687acfa7c5041b9bf774a500fd7dafec07b5ae"
  }
};
const ancillaryPins={
  "git_identity": {
    "blob_sha": "b571c825e9933f2685f82dd4f7dc8ef97f3e4c90",
    "bytes": 1648,
    "sha256": "2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914"
  },
  "capture_codec": {
    "blob_sha": "96dda126a1569da8495961823a110ebd08252154",
    "bytes": 6297,
    "sha256": "1f203ebc9e785cbb0df51a0d026e46a49d9a7135f78e8cce84a48fa76c129355"
  },
  "original_base_IO": {
    "blob_sha": "4e7c306761895df10954a0fd722e0bfe0b4bb1b6",
    "bytes": 8413,
    "sha256": "60f00821820a3096ace858b6a13b0e9129edb4a353ab670d68baebab30b2020e"
  }
};
const embeddedIdentity="\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
const U=new Function(embeddedIdentity)(),rows=[],raws=Object.create(null),readBySHA=new Map();
function need(v,s){if(!v)throw Error("Tensor3908 independent saved188 source: "+s);}
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&eq(a[k],b[k]));}
function fixedPin(p){need(p&&eq(Object.keys(p).sort(),["blob_sha","bytes","sha256"])&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"whole source identity");return p;}
need(input&&input.schema==="heptatorch.public.tensor3908.independent-saved188-source-input.v1"&&input.mode==="SOURCE_ONLY_PREPARE"&&typeof readSource==="function","explicit SOURCE-only input and reader");
need(eq(Object.keys(input).sort(),["schema","mode","source_manifest","new_source_publication"].sort())&&(input.new_source_publication===null||/^[0-9a-f]{40}$/.test(input.new_source_publication)),"no actual request or implicit publication");
fixedPin(input.source_manifest);
async function get(role,p){
 fixedPin(p);let raw;if(readBySHA.has(p.blob_sha))raw=readBySHA.get(p.blob_sha);else{raw=await readSource({...p});need(typeof raw==="string","complete source raw "+role);readBySHA.set(p.blob_sha,raw);}
 need(eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"complete source length/SHA "+role);rows.push({role,...p});raws[role]=raw;return raw;
}
for(const role of ["identity","utf8","lossless_json"])await get(role,originalPins[role]);
need(raws.identity===embeddedIdentity,"unaltered identity implementation");
await get("git_identity",ancillaryPins.git_identity);
const UTF8=new Function(raws.utf8+";return createStrictUtf8();")(),parseJSON=new Function(raws.lossless_json)(),Git=new Function(raws.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8),git=raw=>Git.gitBlob(UTF8.encode(raw));
function parse(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"full lossless source metadata");return p.value;}
function full(role,p){need(git(raws[role])===p.blob_sha,"complete Git source identity "+role);}
for(const role of ["identity","utf8","lossless_json"])full(role,originalPins[role]);full("git_identity",ancillaryPins.git_identity);
const manifest=parse(await get("source_manifest",input.source_manifest));full("source_manifest",input.source_manifest);
need(manifest.schema==="heptatorch.public.tensor3908.independent-saved188-source-manifest.v1"&&manifest.status==="SOURCE_ONLY_NEW_INDEPENDENT_BATCHES"&&manifest.original_source_publication==="3157985e034f4b3842c96e74ae6d5982974bd2e3"&&eq(manifest.complete_original_sources,originalPins)&&eq(manifest.ancillary_sources,ancillaryPins),"complete exact original35 and independent source lineage");
need(eq(Object.keys(manifest.programs).sort(),["capture","storage","durable_io","receive_one","collection","prepare"].sort()),"six new independent programs only");
need(manifest.original_execution_id==="tensor3908-saved188-root-once-01"&&manifest.original_execution_status==="UNKNOWN"&&manifest.original_failure_reclassified===false&&manifest.old_loader_or_guard_restarted===false&&manifest.actual_member_reads===0&&manifest.actual_native_or_Torch_executed===false&&manifest.public_tensor_qualified===false,"old unknown and SOURCE-only evidence");
need(eq(manifest.storage_bounds,{raw_part_bytes:675000,canonical_base64_bytes:900000,container_bytes:1048576,member_bytes:16777216,total_expanded_bytes:67108864,maximum_parts_per_member:25})&&manifest.members_per_batch===1&&manifest.total_members===188&&manifest.phases.join(",")==="prepare-one-new-independent-member,publish-one-new-independent-captured-member","fixed one-member two-phase boundary");
for(const[role,p]of Object.entries(originalPins)){if(!Object.hasOwn(raws,role))await get(role,p);full(role,p);}
for(const[role,p]of Object.entries(ancillaryPins)){if(!Object.hasOwn(raws,role))await get(role,p);full(role,p);}
for(const[role,p]of Object.entries(manifest.programs)){await get("new/"+role,p);full("new/"+role,p);}
need(raws["new/prepare"]===prepareTensor3908IndependentSaved188Batches.toString()+"\n","whole currently executed preparation source");
const profile=parse(raws.profile),required=Object.create(null);for(const role of profile.required_input_order)required[role]=raws[role];
const PriorB=new Function(raws.prior_bindings+";return createTensor3908TwoWindowBindings;")()(U,parseJSON,git);
const B=new Function(raws.saved188_bindings+";return createTensor3908Saved188Bindings;")()(U,UTF8,parseJSON,git,PriorB);
const token=B.prepare(raws.profile,required),d=B.data(token);
need(d.planRaw===raws.expected_plan&&eq(d.planPin,originalPins.expected_plan),"entire unchanged original188 plan reproduced without payload");
const C=new Function(raws.capture_codec+";return createDptrMetadataCaptureCodec;")()(U,parseJSON);
const Capture=new Function(raws["new/capture"]+";return createTensor3908IndependentBatchCapture;")();
const Storage=new Function(raws["new/storage"]+";return createTensor3908IndependentMemberStorage;")()(U,UTF8,git,parseJSON,C);
const IOFactory=new Function(raws["new/durable_io"]+";return createTensor3908IndependentBatchGithubIO;")();
const Receive=new Function(raws["new/receive_one"]+";return createTensor3908IndependentSaved188Batch;")();
const Collection=new Function(raws["new/collection"]+";return createTensor3908IndependentBatchCollection;")();
const codec=new Function(raws.raw_codec+";return createReceiptZipCodec();")();
const zipReader=new Function(raws.zip_reader+";return createFixedReceiptZipReader;")()(codec,UTF8,U);
const deps={B,token,U,UTF8,codec,zipReader,Storage,C,Capture,IOFactory,sourceManifest:input.source_manifest,newSourcePublication:input.new_source_publication,git,parseJSON};
const opened=new Set();
function openBatch(memberOrdinal,environment){
 need(Number.isSafeInteger(memberOrdinal)&&memberOrdinal>=0&&memberOrdinal<188&&!opened.has(memberOrdinal),"one retained batch instance per member in this prepared SOURCE session");
 opened.add(memberOrdinal);return Receive({...deps,memberOrdinal},environment);
}
const source={schema:"heptatorch.public.tensor3908.independent-saved188-prepared-source.v1",status:input.new_source_publication===null?"HOLD_SOURCE_PUBLICATION_AND_NEW_ROOT_GO":"SOURCE_BOUND_NEW_ROOT_GO_AND_BATCH_START_REQUIRED",complete_source_manifest:input.source_manifest,new_source_publication:input.new_source_publication,complete_source_reads:rows,complete_source_read_count:rows.length,unique_source_reads:readBySHA.size,complete_unchanged_plan:d.planPin,complete_original_census:d.plan.census,complete_original_SOURCE_checks:d.checks,original_source_publication:manifest.original_source_publication,original_execution_status:"UNKNOWN",old_loader_or_receiver_called:false,original_ZIP_payload_reads:0,original_member_decodes:0,actual_GO:null,actual_START:null,actual_blob_CREATES:0,ref_writes:0,public_tensor_qualified:false};
function freeze(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;}
return Object.freeze({source:freeze(source),openBatch,collection:Collection({B,token,S:Storage,U,sourceManifest:input.source_manifest,newSourcePublication:input.new_source_publication,templateFactory:memberOrdinal=>Receive({...deps,memberOrdinal},null)})});
}
