async function loadTensor3908TwoWindowHost(request,readRaw,environment){
"use strict";
const embeddedIdentity="\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};";
const inputs={
  "profile": {
    "blob_sha": "61a25cff03262564c800e0dcbd245d276bf22003",
    "bytes": 5176,
    "sha256": "996697db1a57e1239e2a45a46a47b38472cd2fbb33206145827c1c94cf1864a9"
  },
  "identity": {
    "blob_sha": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "git_publisher": {
    "blob_sha": "fb0fee1e50f410f3bfadee030db46ed764ad2239",
    "bytes": 2738,
    "sha256": "0a956c4db709efc098a474160ea95456931b2b3437f6e435fd78a89db0bba7fd"
  },
  "parent_caller": {
    "blob_sha": "5ff40d12d03595a950f6ad80eb4570c90984df96",
    "bytes": 16936,
    "sha256": "f6f8b58fcee513af914c6ecc6df61ad691fe1544796db8e14f714720cfb51cc2"
  },
  "bindings": {
    "blob_sha": "696b6d9b842bed4e606e13e8cac5e97c0707c9c4",
    "bytes": 24381,
    "sha256": "0e09f7ea2f3a4f6bdf52f85ac082a489383ee1e093c0000eec86527639f60e61"
  },
  "receive": {
    "blob_sha": "f541d57d442d8e3010646fb6f2863990058e406e",
    "bytes": 14267,
    "sha256": "36b0951151c2a5971905e775f4e729c729d916fc3e0d427a1cd24ca68894591c"
  },
  "io": {
    "blob_sha": "e1672d3fea5001b174a8e98910dd0b168d4c851e",
    "bytes": 4124,
    "sha256": "d015d9ea74fc7d6537795a883583ab6fc05242780672ad2ed663f2b697a6dede"
  },
  "executor": {
    "blob_sha": "65d68ab3c7394eef1df6072cbdc55acfe198549d",
    "bytes": 7008,
    "sha256": "16ea0da82f617c828ca3686960d156042a1861cb46f12938afb75f523e2aa055"
  },
  "join": {
    "blob_sha": "106e6e84350449f317dc492c1eb509bdf3eb8819",
    "bytes": 8465,
    "sha256": "430dfc2eb846d676477487f91ae905ad84dc6539c90379ce4ef032e189f8825a"
  },
  "dependency/strict12": {
    "blob_sha": "8bfa268686ee974e00bf0cf45cc50357945d3b6b",
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "dependency/codec": {
    "blob_sha": "2f6d1bda2be3cd8f73f33cd0cf0f788f3cd7b1d2",
    "bytes": 5115,
    "sha256": "4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"
  },
  "dependency/json": {
    "blob_sha": "851945886d191bd33ef28657c50041462abdf29b",
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "dependency/utf8": {
    "blob_sha": "0818d7a67e16fccc0c25aef21639e698082bfe11",
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "dependency/streamsha": {
    "blob_sha": "bf26d78d1cd622f72e30dfa89fb0b16f66bf2046",
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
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
  }
};
const U=new Function(embeddedIdentity)();
function need(v,s){if(!v)throw Error("Tensor3908 host loader: "+s);}
function freeze(value){if(value&&typeof value==="object"&&!Object.isFrozen(value)){for(const x of Object.values(value))freeze(x);Object.freeze(value);}return value;}
freeze(inputs);need(typeof readRaw==="function","complete immutable source reader");
const names=Object.keys(inputs),raws={},readRoster=[];
const received=await Promise.allSettled(names.map(name=>readRaw({...inputs[name]})));
for(let i=0;i<names.length;i++){const name=names[i],r=received[i];need(r.status==="fulfilled"&&typeof r.value==="string","complete fixed source "+name);const id=U.identity(r.value);need(id.bytes===inputs[name].bytes&&id.sha256===inputs[name].sha256,"whole source identity "+name);raws[name]=r.value;readRoster.push({role:name,...inputs[name]});}
need(raws.identity===embeddedIdentity,"unchanged complete identity dependency");
const UTF8=new Function(raws["dependency/utf8"]+";return createStrictUtf8();")();
const Original=new Function(raws.git_publisher+";return createMain3908MetadataPublisher;")()(U,UTF8,{},()=>undefined,()=>undefined);
for(const name of names)need(Original.gitBlobSha(raws[name])===inputs[name].blob_sha,"whole Git blob identity "+name);
const ownRaw=loadTensor3908TwoWindowHost.toString()+"\n",ownPin={blob_sha:Original.gitBlobSha(ownRaw),...U.identity(ownRaw)};
const hostSourcePins=freeze({...inputs,loader:ownPin});
const parseJSON=new Function(raws["dependency/json"])(),codec=new Function(raws["dependency/codec"])(),streamingSHA256=new Function(raws["dependency/streamsha"]+";return createStreamingSHA256();")();
const Strict=new Function(raws["dependency/strict12"]+";return createShort32FailureReceiver;")()(U.identity,codec,parseJSON,streamingSHA256);
const B=new Function(raws.bindings+";return createTensor3908TwoWindowBindings;")()(U,parseJSON,Original.gitBlobSha),producer={};
for(const name of names.filter(n=>n.startsWith("producer/")))producer[name.slice(9)]=raws[name];
const token=B.admit(raws.profile,producer),receive=new Function(raws.receive+";return receiveTensor3908WindowBytes;")();
const Executor=new Function(raws.executor+";return createTensor3908WindowExecutor;")(),Join=new Function(raws.join+";return createTensor3908PublishedZIPJoin;")();
const base={B,token,U,UTF8,parseJSON,Strict,streamingSHA256,codec,receive,hostSourcePins};
if(!request||request.mode==="pending"){
 const noLoad=()=>undefined,noStore=()=>{throw Error("pending source must not create state");};
 return{schema:"heptatorch.public.tensor3908.two-window-loader-source.v1",status:"SOURCE_ONLY_COMPLETE_FIXED_MODULES_ADMITTED",complete_read_roster:[...readRoster,{role:"loader",...ownPin}],complete_host_source_pins:hostSourcePins,windows:Executor(base,noLoad,noStore).pending(),join:Join(base,noLoad,noStore).pending(),new_official_pins:null,Root_START:null,actual_logs_read:0,actual_streams_decoded:0,actual_ZIP_members_decoded:false,public_tensor_qualified:false};
}
need(environment&&environment.tools&&typeof environment.load==="function"&&typeof environment.store==="function","explicit actual bounded tool and persistent state interface");
const IOFactory=new Function(raws.io+";return createTensor3908WholeTextIO;")(),IO=IOFactory(U,UTF8,Original.gitBlobSha,environment.tools,environment.load,environment.store),deps={...base,IO};
if(request.mode==="receive-fixed-window-once")return await Executor(deps,environment.load,environment.store).execute(request);
if(request.mode==="join-eight-published-parts-once")return await Join(deps,environment.load,environment.store).execute(request);
throw Error("unsupported mode; no actual read or publication");
}
