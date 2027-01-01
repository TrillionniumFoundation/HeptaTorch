(function auditCompleteWhere(readWholeUtf8) {
const H=(function ownerFusionHashBytes(){
const sha256=(function(input){const n=input.length,l=Math.ceil((n+9)/64)*64,a=new Uint8Array(l);a.set(input);a[n]=128;const dv=new DataView(a.buffer);dv.setUint32(l-8,Math.floor(n/536870912),false);dv.setUint32(l-4,(n*8)>>>0,false);const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],w=new Uint32Array(64),rr=(v,j)=>(v>>>j)|(v<<(32-j));for(let off=0;off<l;off+=64){for(let j=0;j<16;j++)w[j]=dv.getUint32(off+j*4,false);for(let j=16;j<64;j++){const s0=rr(w[j-15],7)^rr(w[j-15],18)^(w[j-15]>>>3),s1=rr(w[j-2],17)^rr(w[j-2],19)^(w[j-2]>>>10);w[j]=(w[j-16]+s0+w[j-7]+s1)>>>0;}let [aa,b,c,d,e,f,g,hh]=h;for(let j=0;j<64;j++){const s1=rr(e,6)^rr(e,11)^rr(e,25),ch=(e&f)^((~e)&g),t1=(hh+s1+ch+K[j]+w[j])>>>0,s0=rr(aa,2)^rr(aa,13)^rr(aa,22),maj=(aa&b)^(aa&c)^(b&c),t2=(s0+maj)>>>0;hh=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=aa;aa=(t1+t2)>>>0;}const v=[aa,b,c,d,e,f,g,hh];for(let j=0;j<8;j++)h[j]=(h[j]+v[j])>>>0;}return {bytes:n,sha256:h.map(x=>x.toString(16).padStart(8,"0")).join("")};}
),sha1=(function(a){const n=a.length,l=Math.ceil((n+9)/64)*64,b=new Uint8Array(l);b.set(a);b[n]=128;const d=new DataView(b.buffer);d.setUint32(l-8,Math.floor(n/536870912),false);d.setUint32(l-4,(n*8)>>>0,false);let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;const w=new Uint32Array(80),rol=(x,s)=>(x<<s)|(x>>>(32-s));for(let off=0;off<l;off+=64){for(let i=0;i<16;i++)w[i]=d.getUint32(off+i*4,false);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);let A=h0,B=h1,C=h2,D=h3,E=h4;for(let i=0;i<80;i++){let f,k;if(i<20){f=(B&C)|(~B&D);k=0x5a827999;}else if(i<40){f=B^C^D;k=0x6ed9eba1;}else if(i<60){f=(B&C)|(B&D)|(C&D);k=0x8f1bbcdc;}else{f=B^C^D;k=0xca62c1d6;}const t=(rol(A,5)+f+E+k+w[i])>>>0;E=D;D=C;C=rol(B,30);B=A;A=t;}h0=(h0+A)>>>0;h1=(h1+B)>>>0;h2=(h2+C)>>>0;h3=(h3+D)>>>0;h4=(h4+E)>>>0;}return [h0,h1,h2,h3,h4].map(x=>x.toString(16).padStart(8,"0")).join("");}
);

function utf8(s){const out=[];for(const c of s){const n=c.codePointAt(0);if(n>=55296&&n<=57343)throw Error("unpaired surrogate");if(n<128)out.push(n);else if(n<2048)out.push(192|n>>>6,128|n&63);else if(n<65536)out.push(224|n>>>12,128|n>>>6&63,128|n&63);else out.push(240|n>>>18,128|n>>>12&63,128|n>>>6&63,128|n&63);}return Uint8Array.from(out);}
const bytes=x=>typeof x==="string"?utf8(x):x;
return{utf8,pin:x=>sha256(bytes(x)),gitsha(x){const b=bytes(x),h=utf8("blob "+b.length+"\0"),all=new Uint8Array(h.length+b.length);all.set(h);all.set(b,h.length);return sha1(all);}};
}
)();
const D=(function decode(s){const tab="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",a=new Uint8Array(s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0));let k=0;for(let i=0;i<s.length;i+=4){const n=tab.indexOf(s[i])*262144+tab.indexOf(s[i+1])*4096+(s[i+2]==="="?0:tab.indexOf(s[i+2]))*64+(s[i+3]==="="?0:tab.indexOf(s[i+3]));if(k<a.length)a[k++]=(n>>>16)&255;if(k<a.length)a[k++]=(n>>>8)&255;if(k<a.length)a[k++]=n&255;}return a;});
const SPEC={
  "population": {
    "git_blob_sha": "17084e07ec99dce87a8bc1802772fb97062d453d",
    "bytes": 27581,
    "sha256": "960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"
  },
  "oracle": {
    "git_blob_sha": "239f0a9858aaf9a3b458b5fe536e65fed3d81ebb",
    "bytes": 142371,
    "sha256": "2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca"
  },
  "original_public": {
    "git_blob_sha": "6b8ed42c77a1f6e2054617d78508ed17e907ed17",
    "bytes": 13590,
    "sha256": "a21bf0c21a8b51b02e1f0e3b24b1f2c24691e39faea1e9e69a11165a7447f11b"
  },
  "public": {
    "git_blob_sha": "a9a01192b0b04007ce9f2a6eb7c679751db70584",
    "bytes": 13594,
    "sha256": "20e4d35a7b68f30ac43e71f83242383cee1768fd0dc6b87d1a4f325188a7bc67"
  },
  "original_controls": {
    "git_blob_sha": "b0a7dc31dc7d8f94becb6b4e7a32ab4b27f99dfd",
    "bytes": 7803,
    "sha256": "5010203e37c11d813c1668bc26477652500ba11d599d6e477bd02ff30a9d5d81"
  },
  "controls": {
    "git_blob_sha": "c89ba5e295098708cbb9321da751a23e646b6fef",
    "bytes": 7803,
    "sha256": "60044b38a1bb1d1f2ece31af0dd725e9064dc0eb28b6f09bf19d4cd06cba4a9d"
  },
  "path_relation": {
    "git_blob_sha": "81765d3a0ecff26f950c5bc74c9d25748ffe6563",
    "bytes": 47670,
    "sha256": "741962f3aafeb706a2ff747089e4c84ef1a0aac1212096c39a972e6136732855"
  },
  "function_before": {
    "git_blob_sha": "cac3eb38470d2a2ec2a73e4f4efa639575de29d0",
    "bytes": 3834,
    "sha256": "e0e4145ea0216855565f1d215f8df2325cbb16c350739c5e5c9da104fc4216b3"
  },
  "function_after": {
    "git_blob_sha": "21a5595e5bcf55435834153428330a4da77af5c4",
    "bytes": 3968,
    "sha256": "46ceb057549c572e20d7ba4381ad9eb1e19a14d29d5ee4a4ef0286756e92253e"
  },
  "unit_before": {
    "git_blob_sha": "950f041878a72af98034abe45f258d14c0e87df8",
    "bytes": 527641,
    "sha256": "0e17b8bf33b399dfd6f6f6b747aaaba87c8c971d9cc570756fd84821bb116536"
  },
  "unit_after": {
    "git_blob_sha": "73e84f2ce986e82af827fff8fb5d3468e43e7292",
    "bytes": 527775,
    "sha256": "4ebceeb48da34a5b94a64b6e1839705fbf90273c6ad0fee81a1bb0842c22840e"
  },
  "vm": {
    "git_blob_sha": "be8f6ebdd2f7eed5d037abc773f4ba2374912f0e",
    "bytes": 7092,
    "sha256": "35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"
  },
  "builder": {
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376",
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"
  },
  "apply": {
    "git_blob_sha": "90327305075501f9925fc54fdc88b44fb91f48a3",
    "bytes": 6459,
    "sha256": "85028a399efc858a00a651e1daeb3bc965a1bfdbad0369ea77f620f34d958bfc"
  },
  "run_one": {
    "git_blob_sha": "4a642fa7df577bd0a2075a2e1b1ebfd3c9e644fa",
    "bytes": 2388,
    "sha256": "135f3c3a6a26f1eec10111b009c5269ace8cf5db696be1b633750d632d7e6032"
  },
  "case_sealer": {
    "git_blob_sha": "7bf17697e5aa13157e7467c0340d435fde76cf3f",
    "bytes": 6002,
    "sha256": "275324a7c036025a870b02c71a65311c7351f6ddf7be2285ad8ba06979ba30c3"
  },
  "controls_sealer": {
    "git_blob_sha": "0e82e84e90c86194be305c20cf135f5cef3df55b",
    "bytes": 6747,
    "sha256": "621bbbc393448432a24d118ea59237a290ee31b9c4500236e6e6e7b6dc1f433e"
  },
  "sealer_relation": {
    "git_blob_sha": "6d3038f86d2390a7088a9f674c6fc5205cfc7194",
    "bytes": 17281,
    "sha256": "58d80190ee9f94a3752cdd3c113aa4e1d68bbc897efec6e13540b8f48caa5e91"
  },
  "execution_plan": {
    "git_blob_sha": "d012bb88bcf05242357cb03bcbbee1d5b243be13",
    "bytes": 2331,
    "sha256": "f8c9665d1efe0c3e2351d70dbb4c0cfe39cf908a4a0fb1d6202ada18ad54eb69"
  },
  "restoration": {
    "git_blob_sha": "a8d08e880d217d289a9ee3b279f11a173b907384",
    "bytes": 23016,
    "sha256": "fc5766adcaec81a35f8ce172f7ae36563623116911660d99596f4faa4b7b6761"
  },
  "application": {
    "git_blob_sha": "3b8be801061fddf3aee94657c2ad772cd09233cd",
    "bytes": 85084,
    "sha256": "57f434110bed0b192dfa6c00351243e92e605a31ace940f806896478581ea98e"
  },
  "model_protocol": {
    "git_blob_sha": "74802d0859ce3be66cf17c2a919fd2c21c7795be",
    "bytes": 75975,
    "sha256": "aa0c59cb6acfb704a35680aaa55df3fba3072aee467dcc9eba124e4a7242b9e1"
  },
  "custody_protocol": {
    "git_blob_sha": "4b4a1496e2e6be232a5b6a7668568891cfe1d23e",
    "bytes": 86500,
    "sha256": "3cdfc966ec664179959be61f6a5ba500cae201c3fb943a46c5d18a9978b04798"
  },
  "old_core_ledger": {
    "git_blob_sha": "1a0574a4ef46f4a4ca191bc4a4a794b4c3cd6386",
    "bytes": 17204,
    "sha256": "bfcb2e418bd8478a63864ff222fb6b326727e947ae06fc440ca242980083caf0"
  },
  "old_initial_ledger": {
    "git_blob_sha": "72b2a68bd15d8f8c6d39387dc0be30d2c94a7a1e",
    "bytes": 12467,
    "sha256": "d9709ef3734aefa01cd545124c8a1b63f6244005358e3851447962da72eb298d"
  },
  "old_partial_ledger": {
    "git_blob_sha": "e28593eb0f3c849cd30a677f5465a4e20fa999b9",
    "bytes": 27951,
    "sha256": "4061794f94920c5177ccaffcdb7fd98c5a91d36ee2c32d4c991e20baeb3767bf"
  },
  "old_reference_ledger": {
    "git_blob_sha": "3034696b8ebebe6f28843baa336ee181165d036f",
    "bytes": 7177,
    "sha256": "b4156b8f0fec525ca0751179dfd017517ce8d118a0fbfe2297255f81f2732281"
  },
  "old_cleanup_ledger": {
    "git_blob_sha": "ef7e729d07e55b576441975f50e3cfd481e4d343",
    "bytes": 7642,
    "sha256": "79e87571d0cf7f1d6836403b132c138222d2bc75e40a0827db357191f8e22b38"
  },
  "case_0": {
    "git_blob_sha": "d703701e491b5611064ef82dcb7209f32445e5d2",
    "bytes": 53051,
    "sha256": "bc9ed1d76183170f18ae77b380f1cc93f30d845cc97cc993bd6cf98d5d606c06",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/actual/case-00/REPORT.json"
  },
  "case_1": {
    "git_blob_sha": "7fe148ef5958e03be47eec702de92f3ed4fc3b65",
    "bytes": 53049,
    "sha256": "34e695bb7cde94c102bf3dac3a3cf3b9a96a0a6e8eb6a442a2fe2f1dd0a7b83e",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/actual/case-01/REPORT.json"
  },
  "case_2": {
    "git_blob_sha": "ebdab2ff88b71c8f8ccdd5e9ef358c09f7b21f97",
    "bytes": 53457,
    "sha256": "f82d19d8a75738540dc204f12556ad4cc505561b65534809a15e8e1f1f6562e5",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/actual/case-02/REPORT.json"
  },
  "case_3": {
    "git_blob_sha": "8e1d4b87280aaaff446d727c49040e9cf7aab7d7",
    "bytes": 53586,
    "sha256": "76e1c177aedce488d0a362345bbe3c4d156a745cd8bf59e37cb9422cb3755338",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-03/REPORT.json"
  },
  "case_4": {
    "git_blob_sha": "541880cebd0fb01e5b590277ee725bbea94ee636",
    "bytes": 53157,
    "sha256": "7f8c8eaa692d299d534e2aaaac18beb65760fef7e01001a2e96a9c81df47552d",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-04/REPORT.json"
  },
  "case_5": {
    "git_blob_sha": "e1ba4c8dad24e00347d6ca59c7866b2904aadcef",
    "bytes": 54330,
    "sha256": "c728dbd76318e6aca9b1f16b33ed3bbc1da17348bdaffe1005db12344c886569",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-05/REPORT.json"
  },
  "case_6": {
    "git_blob_sha": "188b011cf03bc294958a8a451404df7a1b6da0e0",
    "bytes": 53105,
    "sha256": "844fbe4083bb0fe5686ab76ce1c3fbfe4186f814b0aea2e8112a5437023b6712",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-06/REPORT.json"
  },
  "case_7": {
    "git_blob_sha": "f134a6fcf6e82b61a385e21a08f8cb3f7da79cb3",
    "bytes": 53518,
    "sha256": "e07a091ccc61545aee505c2f390dad1f84e2c619cbaa2e90da7d0707333ea661",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-07/REPORT.json"
  },
  "case_8": {
    "git_blob_sha": "a7211c4432407a2178ef3b294a72614b2f9ddee3",
    "bytes": 53435,
    "sha256": "1e56397e76fb785b5ba6086cceed1f1a6236cac1728c5fee20807b8b36d3500c",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-08/REPORT.json"
  },
  "case_9": {
    "git_blob_sha": "9813ad2bcae8f8391b1b9213bbb87c8990a99edb",
    "bytes": 53028,
    "sha256": "dfe057d98cba0b9ce2956e8c60158b935ec1971c32366d4b02dad21c255292e3",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-09/REPORT.json"
  },
  "case_10": {
    "git_blob_sha": "b269f73308caeaa3545d22d2dde13da8b0d13647",
    "bytes": 53041,
    "sha256": "eed3f278df685c5af28edc6d0fbac47de684bd134e70332493534eb88bc3a433",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-10/REPORT.json"
  },
  "case_11": {
    "git_blob_sha": "ec4b72ec3acdaeed08de7972d6ff2fbd79b4027c",
    "bytes": 53045,
    "sha256": "763134905480806de17b9b59cc1a1d576ee0ce71c514b9876028b2068c5378a1",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-11/REPORT.json"
  },
  "case_12": {
    "git_blob_sha": "e9cc292a567a7b63a72d6e26e23545d09ba5b27a",
    "bytes": 66560,
    "sha256": "2942eac5270d2a047c38d06443f15792e21f120f1c0fc1c65e34b9ed06ec3142",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-12/REPORT.json"
  },
  "case_13": {
    "git_blob_sha": "41f1c40b047ecd014a306583113418b68497a767",
    "bytes": 67366,
    "sha256": "185f6a04f5d40e44c976ae01955584ac33130f00d84f6ce454da9415ef9ada4e",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-13/REPORT.json"
  },
  "case_14": {
    "git_blob_sha": "f0ffde2dd3daf60a097dd390d87d78e1a392bc2f",
    "bytes": 67358,
    "sha256": "ec68d61dbde98342403c1b339ccfd965e4cc3f4c34ce411d8a875edc330ac629",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/recovery-cohort-v1/attempt2/actual/case-14/REPORT.json"
  },
  "case_15": {
    "git_blob_sha": "29175098d371abf02a9a02b16c802c437b05bcfe",
    "bytes": 67464,
    "sha256": "5d1f8142551f451ab09bb40bc7b81285596a9bc1a6ac02981274415bc0f6497f",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-15/REPORT.json"
  },
  "index_15": {
    "git_blob_sha": "b883e3742cef0f63fea8763f47af6a90acaf2709",
    "bytes": 40488,
    "sha256": "7bbc11a1fd3b4c2ae9d5f0eaa4d2f987c7d4f33be165d3f53560c5f5196d5edc",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-15/INDEX.json"
  },
  "part_15_0": {
    "git_blob_sha": "53d5c3b1adc7b99f82540d401504779967f2c9c0",
    "bytes": 262503,
    "sha256": "f145ad15f98b26d35eef293c4c63b90ebe5c320bef5da5fb38bac19a4cf4aaf7",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-15/PART000.json"
  },
  "part_15_1": {
    "git_blob_sha": "8af16451966fe3209f98cdd933b53600bd405105",
    "bytes": 262508,
    "sha256": "e1638894a3f12aa1f4a2173158b090837e067ce75cd977aeb642f99b2edce3d5",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-15/PART001.json"
  },
  "part_15_2": {
    "git_blob_sha": "f892c6862282b5c1606a3172368fb67bad711f4d",
    "bytes": 7326,
    "sha256": "fda5ba16efa4621eb9bbcf5cab9d5bb1bb085a26e6dc55c664ab01ae677461a7",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-15/PART002.json"
  },
  "pages_15": {
    "git_blob_sha": "ce23fc0d5385ba50c14d954025de53218c9ee70a",
    "bytes": 11813,
    "sha256": "1d442661680b3baf892bea2180b6390e39e087ae3691f1c85bcd9185c1bc8793",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-15/READBACK_PAGES_MANIFEST.json"
  },
  "case_16": {
    "git_blob_sha": "1c692b1480f9ac833e3681be009a652a13e94fe4",
    "bytes": 67259,
    "sha256": "8036281c1633185398d9ee7d096ced176dca4c8e181f0f6dc4ae193a979c30f4",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-16/REPORT.json"
  },
  "index_16": {
    "git_blob_sha": "df9462a5414a1b405397225221b795096f9443c3",
    "bytes": 40489,
    "sha256": "6da25650707422883136f5215ff8c78187130f39e42afcb3af5b45af33be4f06",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-16/INDEX.json"
  },
  "part_16_0": {
    "git_blob_sha": "291d3abe5698a5e5db2c5e06a715c411686b241c",
    "bytes": 262503,
    "sha256": "19283e882c911eb0dc7d26a8c8202d143f8c31ce44e12f0a1279ef668511d7ee",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-16/PART000.json"
  },
  "part_16_1": {
    "git_blob_sha": "f3d68c81693355b77ec59985bdd538c7f7e324be",
    "bytes": 262508,
    "sha256": "98c5d7537d4946b5b9b99870884abd41699f5cb290b2d4e0540ce82fae795160",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-16/PART001.json"
  },
  "part_16_2": {
    "git_blob_sha": "79b231edb4357ae98bc21ee7ae3ec17eeab9c16b",
    "bytes": 10166,
    "sha256": "2aff9e74cc8d69d2d9cc2050f782ca5f8fe3e9f1fb9272b30336891874701388",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-16/PART002.json"
  },
  "pages_16": {
    "git_blob_sha": "1d8ea93fea59ab4f49405880fa899bf426d1bdc8",
    "bytes": 11809,
    "sha256": "da379de4ff098d0376dd3546dc696d2027901bc61f272a720337d694fc566875",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-16/READBACK_PAGES_MANIFEST.json"
  },
  "case_17": {
    "git_blob_sha": "cc2b02a601a1c620143bd3f1b3314ba8b2006dce",
    "bytes": 67414,
    "sha256": "75c9fb4dc8fa0507c9fabc1cc8c7549112c71b3c95c94c85df104d652490e3cd",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-17/REPORT.json"
  },
  "index_17": {
    "git_blob_sha": "8e906ba0ee87b8d4020a81634476c9bf0c293c35",
    "bytes": 40490,
    "sha256": "0ca229365520b11a1727da1fce589a65f517455ca91363c0e5700ad68ebc11dd",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-17/INDEX.json"
  },
  "part_17_0": {
    "git_blob_sha": "b65141f5d331ec8c20abe19261b311669220afc1",
    "bytes": 262503,
    "sha256": "be7aa2479a41e3c74b06dd4c61d5947fab984a30054d6cfb74d97da0cee26ec3",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-17/PART000.json"
  },
  "part_17_1": {
    "git_blob_sha": "d8752fdd2d8c4f4fe0825dd8bb95d3a76f839ad3",
    "bytes": 262508,
    "sha256": "cfb7864616bc812815613607f267a30f4602b15f0ff2e233d126a289e6bd5bb6",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-17/PART001.json"
  },
  "part_17_2": {
    "git_blob_sha": "20bdcbff9f01838d2aa958e2bceef7421cb2d0b9",
    "bytes": 76579,
    "sha256": "a32b0fdbb31d9a10feaf556b4951fe864aaf83346d9b084ab73bb5236b0430d7",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-17/PART002.json"
  },
  "pages_17": {
    "git_blob_sha": "a265989c74c612c1d187abb3031a084672d0df8d",
    "bytes": 12384,
    "sha256": "9272dfe3714ac29aa63f7def9e3db203fa29dc9586b15831de7a66246a2a6d6b",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-17/READBACK_PAGES_MANIFEST.json"
  },
  "case_18": {
    "git_blob_sha": "7c3f6228e692c8579090f8d7b8258ac51c101ea7",
    "bytes": 38905,
    "sha256": "3ce2ccba2a31a771100cb3c90dfc02043bdab743626b0acba9865c403e65c17c",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-18/REPORT.json"
  },
  "index_18": {
    "git_blob_sha": "357c40004664c6d7af7148d189c0a3bf2926246a",
    "bytes": 22009,
    "sha256": "b8f6ce717a44716bc173fe00dacd9d37cf953058a2c8d2bb32394c7c611ac203",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-18/INDEX.json"
  },
  "part_18_0": {
    "git_blob_sha": "071090b8c21b668592c886e6dc096a0a6e269a65",
    "bytes": 262503,
    "sha256": "80d767870467d57e1e7a124d9a74aa0377a383e75ba26a52db66ff9fe6a4edfd",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-18/PART000.json"
  },
  "part_18_1": {
    "git_blob_sha": "42c11a7d4fc3a67e5a7056ce0557d27edebb1286",
    "bytes": 47679,
    "sha256": "1716beb02a26da5552e15cb8155dc79ab9b91bb04b12bcdcaea4b2113888187d",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-18/PART001.json"
  },
  "pages_18": {
    "git_blob_sha": "98e863b183289340075512ed00f152924f8ee859",
    "bytes": 7838,
    "sha256": "e899fba90de867f165e05d0900d209d294d641adbd6ccf731782e1c3c53940b6",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-18/READBACK_PAGES_MANIFEST.json"
  },
  "case_19": {
    "git_blob_sha": "04ca166d394cabbbde71ef604f45f8e7450cf2aa",
    "bytes": 38922,
    "sha256": "a462f9bb7cce69368215bc0d4493e743a084b1a9eeab9e26c617b70c22171d54",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-19/REPORT.json"
  },
  "index_19": {
    "git_blob_sha": "e88154288826a0b6ee534ba35209f2ddd31cc5dc",
    "bytes": 21998,
    "sha256": "eb2063df511770778af0f38995ecc5831c13a00f425bae71cbc0257696809cab",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-19/INDEX.json"
  },
  "part_19_0": {
    "git_blob_sha": "560b0305a7ed6b40244a7d66f68617cebb51292d",
    "bytes": 262503,
    "sha256": "2610c198744624d09483f8b8ae04e8b39938f8491129f0abf674d262bfa2dfc0",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-19/PART000.json"
  },
  "part_19_1": {
    "git_blob_sha": "59ef8e7cb2e3862549b81ce0efcc3c8392a2d100",
    "bytes": 48359,
    "sha256": "4cc24751b95f6de73735dbe0b0bf1e3d47ce21a572293ab84b4232309c28dcc8",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-19/PART001.json"
  },
  "pages_19": {
    "git_blob_sha": "eb09d4e8f71493093133628dbcc3ed03132021b3",
    "bytes": 7828,
    "sha256": "0ae9234e691b8e7102c644cdd40b382d17918540aa3cb32bb1d92ef58de0f3d0",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-19/READBACK_PAGES_MANIFEST.json"
  },
  "case_20": {
    "git_blob_sha": "50e8b469c04e6fbe4e6eef3c12040cc49e0ab786",
    "bytes": 38536,
    "sha256": "eed413d92bcb3142316b11fa92606b75d5fdc5ab04898b8b18c5d738b1ab62bb",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-20/REPORT.json"
  },
  "index_20": {
    "git_blob_sha": "40f626f6e5d8848e2201196a2c96ee75fa57dbf5",
    "bytes": 21997,
    "sha256": "7ac09c23656beccccc2621028e7af619513d3ec9c223a01c28aa211743a866dd",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-20/INDEX.json"
  },
  "part_20_0": {
    "git_blob_sha": "20362bb66fc48f93487bd23cee88006f9d22c845",
    "bytes": 262503,
    "sha256": "2c85ef6b21fc737a11bd3f212fd12eb60e3d1cda88325330d7fa622eed3f1728",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-20/PART000.json"
  },
  "part_20_1": {
    "git_blob_sha": "9d0cf590af58de0cbc05d4fdb8f97172b29750f9",
    "bytes": 7578,
    "sha256": "39c733b952cdd834517d65ffe4896dc4c4bc8a01f20dd6bc4edaa017103e0835",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-20/PART001.json"
  },
  "pages_20": {
    "git_blob_sha": "2a8b4940d0d55ab70cbd5b5130a10cbe5beecf36",
    "bytes": 7824,
    "sha256": "eddeba83a0e46447a1cba02438d49b2988e7ff3b524eaae651894499312f226c",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-20/READBACK_PAGES_MANIFEST.json"
  },
  "case_21": {
    "git_blob_sha": "31895c782cb3659afb5a1104491c9d943af30640",
    "bytes": 38553,
    "sha256": "8f718b4b8f38bfe7e87d2ee73f50dd152abc7d16a02849c5f6c1f6aa122eb16c",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-21/REPORT.json"
  },
  "index_21": {
    "git_blob_sha": "299194e58f1d7e418702d3bfc5d2486f31f6ee70",
    "bytes": 21695,
    "sha256": "7a1031cebb940b01d64cc91fb0f3c843da2dfed27d4cb972b3019ee3e29b516b",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-21/INDEX.json"
  },
  "part_21_0": {
    "git_blob_sha": "daa7db6be589a82acb332c3cc1d3e6c7e5566c4c",
    "bytes": 222771,
    "sha256": "b9cf3a33fc28577e721dfe74820212d6cc9bfca55e8df92a8070bfe20b5f0011",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-21/PART000.json"
  },
  "pages_21": {
    "git_blob_sha": "019f9537b2da064950812efa4edf8d91e7f3bbdc",
    "bytes": 6122,
    "sha256": "3572e9498f9f4e6c7460d52ebef6e88e14c33f3c592390eef946b16dcdd8792b",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/case-21/READBACK_PAGES_MANIFEST.json"
  },
  "controls_report": {
    "git_blob_sha": "037582fa18c2439baa21e51a7126636f55f0e06f",
    "bytes": 187430,
    "sha256": "ae0493c70acf4a0064c8a141734d27d5182e37a24105693b73782a2df2fd5fc7",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/controls/REPORT.json"
  },
  "index_controls": {
    "git_blob_sha": "0f86e05d40b4a08a7f01538a93948c0aa65bc47b",
    "bytes": 94185,
    "sha256": "895ba2d60bd6e1515c7dbbd49230c2bb041519edf4b4e4d972c3b22b2e69edfd",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/controls/INDEX.json"
  },
  "part_controls_0": {
    "git_blob_sha": "2a6587cccc7e1a5c94ede4e455f0065d096a9eeb",
    "bytes": 262503,
    "sha256": "cbd1fcd49469cfe1738f443b499b5b0cee43f4a5bea3f5739975943dd0aefdfa",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/controls/PART000.json"
  },
  "part_controls_1": {
    "git_blob_sha": "a353db5b92f13a246c39dc7f1afac82ab94df8e8",
    "bytes": 262508,
    "sha256": "8ba2149ed267f929e6b6a199f672b192b681b7e16f980a17259653b4b84a0954",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/controls/PART001.json"
  },
  "part_controls_2": {
    "git_blob_sha": "aabec8f3b8b5bd13bebbb434ef26d7baab0bf5d7",
    "bytes": 230956,
    "sha256": "7788e7c0ef0b2e7879f4cc73a9f072f870856506c904fc2824cbc2f4e9e57536",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/controls/PART002.json"
  },
  "pages_controls": {
    "git_blob_sha": "362d241a804ca318cac5c450c4cdcad19012a583",
    "bytes": 15253,
    "sha256": "72513d4644181284930416d2ea7f3eb3ecdbc8473b3149860cf95e80fc32f207",
    "path": "tools/current_runtime/where_scalar_promotion_candidate_v1/ai395-continuation-v1/actual/controls/READBACK_PAGES_MANIFEST.json"
  }
};
return (function aggregate(readWholeUtf8,SPEC,H,D){
 "use strict";
 let assertions=0;const A=(x,m)=>{assertions++;if(!x)throw Error(m);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const eq=(a,b,m)=>A(canonical(a)===canonical(b),m);
 const loss=s=>JSON.parse(s.replace(/("(?:\\.|[^"\\])*")|(-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?)/g,(all,str,num)=>{if(str||/[.eE]/.test(num)||Number.isSafeInteger(Number(num)))return all;return JSON.stringify({exact_json_integer:num});}));
 const bytePin=r=>({bytes:r.bytes,sha256:r.sha256});
 const raw={},doc={};
 for(const[role,p]of Object.entries(SPEC)){const s=readWholeUtf8(p.git_blob_sha);A(typeof s==="string","missing raw "+role);eq(H.pin(s),bytePin(p),"whole bytes/SHA "+role);A(H.gitsha(s)===p.git_blob_sha,"whole Git "+role);raw[role]=s;if(/^\s*[\[{]/.test(s))doc[role]=loss(s);}
 const p=doc.population,o=doc.oracle;
 A(p.case_count===22&&p.cases.length===22&&o.cases.length===22,"all22 fixed population");
 A(p.cast_population===256&&p.cast_source_words_hex.length===256&&p.controls.length===13,"fixed controls population");
 A(o.status==="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS"&&o.cast_words.length===256,"complete fixed actual Torch reference");
 eq(o.population,bytePin(SPEC.population),"oracle fixed population");
 const oldRT={bytes:15674964,sha256:"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"};
 const newRT={bytes:15675098,sha256:"0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0"};
 const bindings={old_runtime:oldRT,new_runtime:newRT,VM:bytePin(SPEC.vm),population:bytePin(SPEC.population),actual_reference:bytePin(SPEC.oracle)};
 A(p.baseline_runtime_sha256===oldRT.sha256&&p.candidate_runtime_sha256===newRT.sha256,"fixed runtime pair");
 eq(p.source_VM_per_case_plan,{RLIMIT_AS_bytes:2147483648,RLIMIT_CPU_seconds:90,aggregate_cgroup_qualification:false,alarm_seconds:120,maximum_steps_per_VM:20000000,nice:19,outer_timeout_seconds:150},"original per-case limits");
 function single(s,a,b,m){A(s.split(a).length===2,"unique literal "+m);return s.replace(a,b);}
 const relation=doc.path_relation;A(relation.changes.length===2,"two portability changes");
 for(const c of relation.changes){const oldRole=c.name.startsWith("CHECK_PUBLIC")?"original_public":"original_controls",newRole=c.name.startsWith("CHECK_PUBLIC")?"public":"controls";A(c.before.whole_utf8===raw[oldRole]&&c.after.whole_utf8===raw[newRole],"independent whole controller binding");A(c.edits.length===1&&c.full_inverse===true,"one exact portability edit");const e=c.edits[0];A(single(raw[oldRole],e.before,e.after,c.name)===raw[newRole],"controller forward");A(single(raw[newRole],e.after,e.before,c.name)===raw[oldRole],"controller inverse");}
 A(single(raw.unit_before,raw.function_before,raw.function_after,"full HIA unit")===raw.unit_after,"complete HIA unit forward");
 A(single(raw.unit_after,raw.function_after,raw.function_before,"full HIA unit inverse")===raw.unit_before,"complete HIA unit inverse");
 const a=doc.application;
 A(a.status==="PASS_FIXED_SOURCE_APPLICATION_AND_FULL64_ORIGINAL_BUILDER"&&a.exact_full_function_unit_runtime_inverse===true,"actual full64 gate");
 eq(a.runtime_before,oldRT,"full64 old runtime");eq(a.runtime_after,newRT,"full64 new runtime");eq(a.program,bytePin(SPEC.apply),"unchanged original APPLY");
 A(a.units.length===64&&a.unchanged_units===63&&a.unchanged_functions===4482,"full64 unchanged counts");
 A(a.before.functions===4483&&a.after.functions===4483&&a.before.complete_core_bodies_matched===4483&&a.after.complete_core_bodies_matched===4483,"all function source bodies");
 A(a.after.instructions===a.before.instructions+3,"three new HIA instructions");
 for(const k of ["blocks","functions","global_exports","module_dependencies","units_planned"])eq(a.before[k],a.after[k],"full64 unchanged "+k);
 const caps={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
 eq(a.all14_original_limits,caps,"all14 fixed limits");
 const changed=a.units.filter(u=>canonical(u.before)!==canonical(u.after));A(changed.length===1&&changed[0].name==="scan3920v1_12","only unit12 changed");
 for(const u of a.units){A(u.full_ABI_calls_exports_equal===true,"unit ABI "+u.name);A(u.instruction_before<=8192&&u.instruction_after<=8192&&u.before.bytes<=1048576&&u.after.bytes<=1048576,"unit budgets "+u.name);}
 A(changed[0].instruction_before===6211&&changed[0].instruction_after===6214,"unit instruction count");
 eq(changed[0].before,bytePin(SPEC.unit_before),"unit before body");eq(changed[0].after,bytePin(SPEC.unit_after),"unit after body");
 function bytesHex(h){A(typeof h==="string"&&/^(?:[0-9a-f]{2})*$/.test(h),"valid whole hex");return Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));}
 function exactNumber(n){return n<=BigInt(Number.MAX_SAFE_INTEGER)?Number(n):{exact_json_integer:n.toString()};}
 function words(h){const b=bytesHex(h);A(b.length%8===0,"word-aligned body");const out=[];for(let i=0;i<b.length;i+=8){let v=0n;for(let j=7;j>=0;j--)v=(v<<8n)|BigInt(b[i+j]);out.push(exactNumber(v));}return out;}
 function maxSteps(x){let n=0;function walk(v){if(!v||typeof v!=="object")return;if(Object.prototype.hasOwnProperty.call(v,"end_steps")){A(Number.isSafeInteger(v.end_steps)&&v.end_steps>=0&&v.end_steps<=20000000,"full VM step bound");n=Math.max(n,v.end_steps);}for(const w of Object.values(v))walk(w);}walk(x);return n;}
 function frame(f){eq(words(f.response_hex.slice(0,64)),f.header,"response header exact");A(f.return*2===f.response_hex.length,"return byte count");A(f.trace.end_steps-f.trace.start_steps===f.trace.delta_steps,"step delta");}
 function snapshot(s){A(s.requires_grad_field===0&&s.operation_kind===0,"no AD claim");const seen=new Set();for(const i of s.intervals){A(!seen.has(i.kind),"unique snapshot interval");seen.add(i.kind);eq(H.pin(bytesHex(i.hex)),{bytes:i.bytes,sha256:i.sha256},"complete snapshot interval "+i.kind);}return s;}
 const caseRows=[];let matchingReturned=0,retained=0,newSuccess=0;const residual=[];
 for(let i=0;i<22;i++){
  const r=doc["case_"+i],c=p.cases[i],ref=o.cases[i];
  A(r.status==="PASS_FIXED_FINITE_PUBLIC_SOURCE_VM_CASE"&&r.index===i&&c.index===i&&ref.index===i,"case complete "+i);
  eq(r.case,c,"whole fixed case "+i);eq(r.oracle,ref,"whole independent reference "+i);eq(r.inputs,bindings,"case inputs "+i);
  eq(r.program,bytePin(SPEC[i<15?"original_public":"public"]),"fixed checker per execution identity "+i);
  A(c.Python_scalar_operands===false&&c.public_opcode===200,"Tensor/Tensor public scope");
  A(r.cpu_seconds>=0&&r.cpu_seconds<=90&&r.wall_seconds>=0&&r.wall_seconds<=120,"case observed original resources");
  eq(r.limits_readback,{AS:[2147483648,2147483648],CPU:[90,90],nice:19},"case limit readback");
  A(r.resource_enforcement_claimed===false&&r.cgroup_qualification===false&&r.native_qualification===false&&r.full_SOURCE_admission===false&&r.where_AD_added===false,"case scope");
  const n=maxSteps(r);A(n===r.maximum_VM_steps,"case maximum VM step exact");
  A(r.input_snapshots.length===3&&r.versions.length===2,"complete input/version population");
  for(let k=0;k<3;k++){const s=snapshot(r.input_snapshots[k]),spec=c[["condition","left","right"][k]];A(s.rank===spec.shape.length&&s.dtype===spec.dtype,"input snapshot rank/dtype");eq(words(s.intervals.find(x=>x.kind==="shape").hex),spec.shape,"input whole shape");eq(words(s.intervals.find(x=>x.kind==="strides").hex),spec.strides,"input whole strides");}
  for(const f of r.phases){A(f.first_trap===null,"expected public frame trap");frame(f);}
  for(let k=0;k<2;k++){
   const v=r.versions[k],label=k?"candidate":"old",expected=k?c.expected_new_status:c.expected_old_status;
   A(v.label===label&&v.status===expected&&v.whole_input_intervals_preserved===true,"case public status/input state");
   eq(v.where_frame,r.phases.find(x=>x.name===label+"-where"),"same public frame");A(v.where_frame.header[0]===200&&v.where_frame.header[1]===expected,"public response");
   if(expected===0){
    A(ref.status==="RETURNED"&&v.actual_fixed_Torch_bits_and_geometry_equal===true&&v.output_drop_and_input_retention===true&&v.result_storage_and_version_independent===true,"complete successful output obligations");
    for(const key of ["dtype","shape","strides","numel","storage_offset","logical_hex","version"])eq(v.result[key],ref.result[key],"independent Torch output "+key);
    A(v.result.storage_elements*ref.result.element_size===ref.result.storage_nbytes,"output complete storage size");
    A(!r.input_snapshots.some(s=>s.storage_handle===v.result.storage_handle||s.version_handle===v.result.version_handle),"independent output storage/version");
    snapshot(v.result_snapshot);
    for(const suffix of ["query","read","drop"]){const f=r.phases.find(f=>f.name===label+"-"+suffix);A(!!f&&f.header[0]===147&&f.header[1]===0,"complete output lifecycle");}
   }else eq(v.where_frame.header.slice(2),[0,0],"refusal zero output handles");
  }
  if(c.category.startsWith("retained_")){
   A(r.retained_whole_state_response_firsttrap_and_trace_equal===true,"retained flag");
   eq(r.versions[0].final_state,r.versions[1].final_state,"retained entire final state");
   for(const k of ["return","response_hex","header","before_state","after_state","first_trap"])eq(r.versions[0].where_frame[k],r.versions[1].where_frame[k],"retained whole observation "+k);
   const ot=r.versions[0].where_frame.trace,nt=r.versions[1].where_frame.trace;
   for(const k of ["complete_original_VM_observation","call_count","store_count","return_count"])eq(ot[k],nt[k],"retained full original return/store/call/block trace "+k);
   const expectedAddedSteps=(i>=12&&i<=15)?3:0;
   A(nt.start_steps===ot.start_steps&&nt.end_steps-ot.end_steps===expectedAddedSteps&&nt.delta_steps-ot.delta_steps===expectedAddedSteps,"exact retained instruction-step difference");
   retained++;
  }else A(r.retained_whole_state_response_firsttrap_and_trace_equal===null,"no false retained-trace claim");
  if(c.category==="new_success"){A(c.expected_old_status===2&&c.expected_new_status===0,"new gap reproduced and fixed");newSuccess++;}
  if(c.expected_new_status===0){matchingReturned++;A(ref.all_input_metadata_storage_versions_equal===true&&ref.result_storage_distinct===true,"reference storage/version invariants");}
  else if(ref.status==="RETURNED")residual.push({index:i,name:c.name,HIA_status:c.expected_new_status,Torch_status:ref.status});
  caseRows.push({index:i,name:c.name,category:c.category,report:SPEC["case_"+i],old_status:r.versions[0].status,candidate_status:r.versions[1].status,Torch_status:ref.status,matching_returned_value:c.expected_new_status===0,retained_whole_state_response_firsttrap_trace:r.retained_whole_state_response_firsttrap_and_trace_equal,cpu_seconds:r.cpu_seconds,wall_seconds:r.wall_seconds,maximum_VM_steps:n,old_where_delta_steps:r.versions[0].where_frame.trace.delta_steps,candidate_where_delta_steps:r.versions[1].where_frame.trace.delta_steps});
 }
 A(newSuccess===12&&matchingReturned===18&&retained===9,"exact case category totals");eq(residual.map(r=>r.index),[18,19],"explicit unimplemented acceptance domains");
 const c=doc.controls_report;A(c.status==="PASS_ALL13_GUARDS_256_CASTS_AND2_SEMANTIC_MUTANTS","complete control result");eq(c.inputs,bindings,"control full inputs");eq(c.program,bytePin(SPEC.controls),"control checker body");
 A(c.cpu_seconds<=90&&c.wall_seconds<=120&&c.resource_enforcement_claimed===false&&c.cgroup_qualification===false&&c.native_qualification===false&&c.full_SOURCE_admission===false,"control resource/scope");
 A(c.controls.length===13&&c.casts.length===2&&c.semantic_mutants.length===2,"control populations exact");
 const guardRows=[];
 for(let i=0;i<13;i++){const x=c.controls[i];A(x.index===i&&x.name===p.controls[i],"fixed guard order");A(x.whole_state_response_first_trap_return_store_call_block_trace_equal===true,"complete guard equality");for(const k of ["return","response_hex","header","before_state","after_state","trace","first_trap"])eq(x.old[k],x.candidate[k],"guard exact "+k);A(x.old.first_trap!==null||x.old.header[1]!==0,"guard rejects");A(x.target_reached_before_refusal===false,"guard before promotion");guardRows.push({index:i,name:x.name,first_trap:x.old.first_trap,status:x.old.header?.[1]??null,whole_observation_equal:true});}
 for(let side=0;side<2;side++){const x=c.casts[side];A(x.label===(side?"candidate":"old")&&x.population===256&&x.observations.length===256&&x.all_actual_fixed_Torch_equal===true,"cast side");for(let j=0;j<256;j++){const v=x.observations[j],ref=o.cast_words[j];A(v.source_word_hex===p.cast_source_words_hex[j]&&v.source_word_hex===ref.source_word_hex&&v.actual_Torch_bytes===ref.cast_hex,"cast source/reference ordering");A(v.HIA_word_hex.match(/../g).reverse().join("")===ref.cast_hex,"cast little-endian exact bits");}}
 eq(c.casts[0].observations,c.casts[1].observations,"old/new complete cast observations");eq(c.casts[0].trace,c.casts[1].trace,"old/new complete cast trace");
 const mutant=single(raw.function_after,"choose(w_s,w_left,w_right,w_left_dtype,w_result)","choose(w_s,w_left,w_right,w_left_dtype,w_target)","target mutant");
 eq(c.semantic_mutants.map(m=>m.name),["target_constant4","original_refusal"],"mutant identities");
 eq(c.semantic_mutants[0].function_body,H.pin(mutant),"complete wrong target source");eq(c.semantic_mutants[1].function_body,bytePin(SPEC.function_before),"complete old refusal source");
 for(const m of c.semantic_mutants)A(m.semantic_checker_detected_wrong_source===true,"mutant detected");
 eq(c.semantic_mutants[1].frame.header,[200,2,0,0],"actual original gap");A(c.semantic_mutants[0].frame.header[1]===0&&words(c.semantic_mutants[0].query.response_hex.slice(64))[1]===4,"actual wrong dtype produced");
 eq(c.AD_scope,{HIA_where_AD_implemented:false,actual_Torch_backward_dtype_reference_in_oracle:true,public_F32_requires_grad_control_executed:true,where_AD_still_refused:true},"AD boundary unchanged");
 A(o.AD_reference_only.length===2&&o.AD_reference_only.every(x=>x.HIA_AD_support_added===false)&&o.Python_scalar_reference_only.not_encoded_in_public_200===true,"separate reference-only scopes");
 const controlSteps=maxSteps(c);
 const r=doc.restoration;A(r.status==="PASS_EXACT_SOURCE_INPUTS_AND_COMPLETE_HISTORICAL_CASE00_RESTORATION"&&r.all_Python_AST===true&&r.complete_two_controller_forward_inverse===true&&r.parent_observations_unchanged===true&&r.original_historical_physical_identities_not_inherited===true&&r.old_case15_SIGKILL_not_erased===true,"actual restoration/inverse identities");
 function tool(v){if(v?.status==="fulfilled")v=v.value;A(!v?.isError&&Array.isArray(v?.content),"whole successful H response");const ts=v.content.filter(c=>c.type==="text");A(ts.length===1,"one full H JSON body");return loss(ts[0].text);}
 function process(x,wrapped){
  const l=tool(x.launch),t=tool(x.terminal),s=tool(x.complete_H_streams||x.streams);A(l.job.id===t.job_id&&t.job_id===s.job_id,"same durable H identity");
  A(l.job.host==="ai395"&&x.request.host==="ai395"&&l.job.executable===x.request.executable,"H host/executable");eq(l.job.args,x.request.args,"H argv");
  A(t.exit_code===0&&t.state==="succeeded"&&!t.timed_out&&!t.cancelled&&t.output_complete&&t.output_durable&&t.terminal_publication_confirmed,"actual H terminal");
  for(const k of ["stdout","stderr"]){const q=s[k];A(q.eof===true&&q.offset===0&&q.next_offset===q.size&&t.log_bytes[k].seen===q.size&&t.log_bytes[k].stored===q.size,"complete H range "+k);A(t.log_synced[k]===true&&t.log_truncated[k]===false&&t.log_errors[k]===null,"H stream durability "+k);eq(H.pin(bytesHex(q.bytes_hex)),H.pin(q.text),"H exact hex/text "+k);}
  A(s.stderr.size===0,"empty H stderr");const out=wrapped?loss(s.stdout.text):null;
  if(wrapped){A(out.returncode===0&&out.wait_returned===true&&out.stdout_eof===true&&out.stderr_eof===true&&out.process_group_absent===true&&!out.timed_out,"actual child wait/pipes/group");A(out.child_user_cpu_seconds+out.child_system_cpu_seconds<=90&&out.wall_seconds<=150&&out.stderr.bytes===0&&out.cgroup_qualification===false,"original outer child budget");}
  return {job_id:t.job_id,stdout:s.stdout.text,terminal:t,child:out};
 }
 const mp=doc.model_protocol,cp=doc.custody_protocol,labels=["15","16","17","18","19","20","21","controls"];
 A(mp.maximum_parallel_model_children===2&&mp.new_model_cases.length===7,"fixed concurrency and population");
 const modelRows=[],custodyRows=[];
 let archiveBytes=0,originalFiles=0,memberBytes=0,pageCount=0;
 const allJobs=new Set();
 for(const label of labels){
  const role=label==="controls"?"controls_report":"case_"+label,report=doc[role],model=label==="controls"?mp.controls:mp.new_model_cases.find(x=>x.index===Number(label));
  eq(bytePin(model.full_report),bytePin(SPEC[role]),"H report role binding");A(model.full_report.git_blob_sha===SPEC[role].git_blob_sha,"H report Git binding");
  A(model.request.timeout_seconds===175&&model.request.memory_max_bytes===2147483648&&model.request.nice===19,"unchanged H outer request");
  const proc=process(model,true);A(!allJobs.has(proc.job_id),"one model execution identity");allJobs.add(proc.job_id);
  const wanted=["/usr/bin/python3","-I","-S","-B",mp.root+"/controls/"+(label==="controls"?"CHECK_CONTROLS.recovery-v1.py":"CHECK_PUBLIC_CASE.recovery-v1.py"),...(label==="controls"?[]:[label])];eq(proc.child.argv,wanted,"actual original inner argv");
  const ix=doc["index_"+label];eq(ix.original_report,bytePin(SPEC[role]),"original full report to archive");
  A(ix.status==="PASS_COMPLETE_CASE_AND_PROCESS_BODY_CUSTODY"&&ix.files_count===ix.files.length&&ix.files_count===Object.keys(report.files).length+5,"entire original directory census");
  for(const k of ["all_original_files_and_inner_gzip_bodies_verified","all_part_json_base64_whole_reassembly_equal","all_zip_members_crc_and_exact_body_verified","whole_report_request_stdout_terminal_role_binding"])A(ix[k]===true,"actual sealer "+k);
  A(ix.model_executed_by_this_sealer===false&&ix.native_or_full_SOURCE_qualification===false&&ix.cgroup_or_hard_resource_qualification===false,"sealer scope");
  A(ix.actual_original_case_CPU_seconds===report.cpu_seconds&&ix.actual_original_case_wall_seconds===report.wall_seconds&&ix.actual_terminal_child_CPU_seconds===proc.child.child_user_cpu_seconds+proc.child.child_system_cpu_seconds&&ix.actual_terminal_wall_seconds===proc.child.wall_seconds,"actual model resource binding");
  const fn=new Set(ix.files.map(f=>f.path));A(fn.size===ix.files_count,"unique complete original members");
  for(const[name,v]of Object.entries(report.files)){const row=ix.files.find(f=>f.path==="case/"+name);A(!!row&&row.complete_original_payload_verified===true,"actual payload present "+name);eq(bytePin(row),v.stored,"stored body binding");eq(row.decoded,v.decoded,"whole decoded binding");A(row.compression===v.compression&&row.bytes<=24*1024*1024&&row.decoded.bytes<=64*1024*1024,"original evidence caps");}
  for(const name of ["case/REPORT.json","process/REQUEST.json","process/TERMINAL.json","process/stdout.original.log","process/stderr.original.log"])A(fn.has(name),"process custody "+name);
  eq(bytePin(ix.files.find(f=>f.path==="case/REPORT.json")),bytePin(SPEC[role]),"archive report whole body");
  const body=new Uint8Array(ix.archive.bytes);let at=0;
  for(let i=0;i<ix.parts.length;i++){const part=doc["part_"+label+"_"+i],pr=ix.parts[i];eq(bytePin(SPEC["part_"+label+"_"+i]),bytePin(pr),"whole original part JSON");A(part.index===i&&part.offset===at&&pr.offset===at,"ordered part coverage");eq(part.whole_archive,ix.archive,"part archive identity");const b=D(part.data_base64);eq(H.pin(b),part.decoded,"whole base64 decode");eq(part.decoded,pr.decoded,"indexed chunk body");body.set(b,at);at+=b.length;}
  A(at===body.length,"archive exact EOF");eq(H.pin(body),ix.archive,"complete ZIP carrier reassembly");
  const seal=cp.sealers.find(x=>x.label===label),sp=process(seal,false),summary=loss(sp.stdout);eq(summary.index,bytePin(SPEC["index_"+label]),"actual sealer whole index stdout");eq(summary.archive,ix.archive,"actual sealer archive stdout");eq(summary.report,bytePin(SPEC[role]),"actual sealer report stdout");A(summary.files_count===ix.files_count,"actual sealer population");
  eq(ix.sealer_program,bytePin(SPEC[label==="controls"?"controls_sealer":"case_sealer"]),"actual sealer source");A(ix.sealer_CPU_seconds<=60&&ix.sealer_wall_seconds<=90,"original sealer budget");
  const pm=doc["pages_"+label];A(pm.status==="PASS_EXACT_ASCII_PAGE_REASSEMBLY"&&pm.label===label&&pm.files_count===ix.parts.length+2&&pm.source_model_or_native_executed===false,"complete transport page manifest");
  eq(pm.source_archive,ix.archive,"page source archive");
  for(const f of pm.files){let key=f.role==="INDEX.json"?"index_"+label:f.role==="REPORT.json"?role:"part_"+label+"_"+Number(f.role.match(/^PART(\d+)\.json$/)?.[1]);A(!!SPEC[key],"page source role");eq(bytePin(f),bytePin(SPEC[key]),"page source whole bytes");A(f.git_blob_sha===SPEC[key].git_blob_sha&&f.complete_page_reassembly_equal===true,"page source Git identity");let pos=0;for(let n=0;n<f.pages.length;n++){const q=f.pages[n];A(q.index===n&&q.offset===pos&&q.whole_EOF===true&&q.bytes>0&&q.bytes<=60000,"exact bounded page coverage");eq(H.pin(raw[key].slice(pos,pos+q.bytes)),bytePin(q),"page body from complete original Git bytes");A(q.new_physical_fields.length===9&&q.new_physical_fields[6]===q.bytes,"new page identity only");pos+=q.bytes;pageCount++;}A(pos===f.bytes,"page exact original EOF");}
  archiveBytes+=ix.archive.bytes;originalFiles+=ix.files_count;memberBytes+=ix.decoded_member_bytes;
  modelRows.push({label,job_id:proc.job_id,report:SPEC[role],child_CPU_seconds:ix.actual_terminal_child_CPU_seconds,child_wall_seconds:ix.actual_terminal_wall_seconds,wait_both_EOF_process_group_absent:true});
  custodyRows.push({label,index:SPEC["index_"+label],archive:ix.archive,original_files:ix.files_count,original_member_bytes:ix.decoded_member_bytes,sealer_job_id:sp.job_id,complete_body_custody:true});
 }
 A(originalFiles===517,"new complete original file population");
 const exp=process(cp.page_export,false);const lines=exp.stdout.trimEnd().split("\n");A(lines.length===8&&cp.page_export.initial_launch_unknown_reconciled_using_same_job===true,"single reconciled export job");
 for(let i=0;i<labels.length;i++){const s=loss(lines[i]);A(s.label===labels[i]&&s.status==="PASS_EXACT_ASCII_PAGE_REASSEMBLY","export stdout order");eq(s.manifest,bytePin(SPEC["pages_"+labels[i]]),"export manifest body stdout");}
 process(mp.preparation,false);process(mp.source_application,false);
 A(doc.old_initial_ledger.all22_success===false&&doc.old_partial_ledger.all22_success===false,"historical incomplete records remain incomplete");
 A(mp.old_failures_retained===true&&mp.new_native_application_Torch_or_Core_fullSOURCE_qualification===false,"no historical erasure/qualification inheritance");
 return {schema:"heptatorch.where.complete22-original-controls-aggregate-audit.v1",status:"PASS_COMPLETE_FIXED22_AND13_GUARDS_512_CAST_OBSERVATIONS_2_MUTANTS",audit_engine:"actual functions V8; evidence relation checks only; no model/native/Torch execution by this audit",input_files:Object.keys(SPEC).length,input_bytes:Object.values(SPEC).reduce((s,r)=>s+r.bytes,0),assertions,cases:caseRows,case_counts:{fixed:22,new_success:12,retained_success:6,retained_refusal:3,new_domain_shape_refusal:1,candidate_returns_matching_fixed_Torch:18,retained_full_observation_equality:9},explicit_residual_acceptance_gaps:residual,controls:{report:SPEC.controls_report,guards:guardRows,cast_population:256,old_and_candidate_observations:512,exact_Torch_bits:true,complete_old_candidate_cast_trace_equal:true,semantic_mutants:c.semantic_mutants.map(x=>({name:x.name,function_body:x.function_body,detected:true})),maximum_VM_steps:controlSteps,cpu_seconds:c.cpu_seconds,wall_seconds:c.wall_seconds},source_application:{report:SPEC.application,functions:4483,units:64,unchanged_functions:4482,unchanged_units:63,unit12_instruction_before:6211,unit12_instruction_after:6214,full_ABI_calls_exports_equal:true,all14_original_limits:caps},new_actual_model_processes:modelRows,new_complete_raw_custody:{files:originalFiles,whole_ZIP_carrier_bytes:archiveBytes,original_member_bytes:memberBytes,exact_page_segments:pageCount,archives:custodyRows,complete_V8_Git_part_and_ZIP_hash_reassembly:true,complete_original_members_and_inner_gzip_verified_by_actual_ai395_sealers:true},original_failures_retained:[SPEC.old_initial_ledger,SPEC.old_partial_ledger],path_only_controller_relation:SPEC.path_relation,scope:{finite_original_HIA_source_VM:true,per_case_original_limits_unchanged:true,hard_resource_enforcement_claimed:false,cgroup_qualification:false,Python_scalar_HIA_support:false,HIA_where_AD_implemented:false,native:false,application_or_outer_entry_transaction:false,Core:false,full_SOURCE:false,complete_PyTorch_coverage:false,registry_or_default_changed:false}};
})(readWholeUtf8,SPEC,H,D);
})
