function reviewPrepared(bundle) {
 const H=function hashesASCII(s) {
  if ([...s].some(c => c.charCodeAt(0) > 127)) throw new Error("ASCII identity input required");
  const b = Array.from(s,c=>c.charCodeAt(0));
  function words(a) {
    const n=a.length, out=a.slice(); out.push(128);
    while(out.length%64!==56) out.push(0);
    const bits=BigInt(n)*8n;
    for(let i=7;i>=0;i--) out.push(Number((bits>>BigInt(i*8))&255n));
    const w=[]; for(let i=0;i<out.length;i+=4) w.push(((out[i]<<24)|(out[i+1]<<16)|(out[i+2]<<8)|out[i+3])>>>0);
    return w;
  }
  const hex=a=>a.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
  const rol=(x,n)=>(x<<n)|(x>>>(32-n)), ror=(x,n)=>(x>>>n)|(x<<(32-n));
  function sha1(a) {
    const data=words(a),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16); for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
      let [a,b,c,d,e]=h;
      for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(i<40){f=b^c^d;k=0x6ed9eba1;}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}
        const t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(b,30);b=a;a=t;
      }
      [a,b,c,d,e].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    } return hex(h);
  }
  function sha256(a) {
    const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
    const data=words(a),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    for(let p=0;p<data.length;p+=16){
      const w=data.slice(p,p+16);
      for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))>>>0;}
      let [a,b,c,d,e,f,g,z]=h;
      for(let i=0;i<64;i++){const t1=(z+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,t2=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))>>>0;z=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}
      [a,b,c,d,e,f,g,z].forEach((v,i)=>h[i]=(h[i]+v)>>>0);
    }return hex(h);
  }
  const header=Array.from("blob "+b.length+"\0",c=>c.charCodeAt(0));
  return {bytes:b.length,sha256:sha256(b),sha1:sha1(b),git_blob_sha:sha1(header.concat(b))};
};
 function need(v,m){if(!v)throw new Error(m);}
 const manifest=JSON.parse(bundle.manifest), workflow=JSON.parse(bundle.workflow), inverse=JSON.parse(bundle.inverse);
 const rows=[];for(const [name,want] of Object.entries(manifest.files)){const b=bundle.files[name];need(typeof b==="string","complete source "+name);const actual=H(b);need(actual.bytes===want.bytes&&actual.sha256===want.sha256,"whole exact source "+name);rows.push({name,...actual});}
 need(rows.length===manifest.complete_files&&rows.length===8,"entire eight-file source closure");
 const scope=JSON.parse(bundle.files["COMPLETE_PROOF_LIMIT_SCOPE_INVERSE.json"]);let scopeText=scope.before.whole_utf8;need(scope.edits.length===4,"four whole proof-scope edits");for(const e of scope.edits){need(scopeText.split(e.before).length-1===1,"one scope forward occurrence");scopeText=scopeText.replace(e.before,e.after);}need(scopeText===scope.after.whole_utf8&&scopeText===bundle.files["AUDIT_COMPLETE_READBACK_ARTIFACT.py"],"whole exact scoped source");for(const e of [...scope.edits].reverse()){need(scopeText.split(e.after).length-1===1,"one scope inverse occurrence");scopeText=scopeText.replace(e.after,e.before);}need(scopeText===scope.before.whole_utf8,"complete proof-scope inverse");
 let text=inverse.original.whole_utf8;let sites=0;
 for(const e of inverse.edits){need(text.split(e.before).length-1===e.count,"exact forward occurrence count");sites+=e.count;text=text.split(e.before).join(e.replacement);}
 need(text===bundle.files["DOWNLOAD_FIXED_READBACK.py"]&&text===inverse.derived.whole_utf8,"whole forward downloader source");
 for(const e of [...inverse.edits].reverse()){need(text.split(e.replacement).length-1===e.count,"exact inverse occurrence count");text=text.split(e.replacement).join(e.before);}
 need(text===inverse.original.whole_utf8&&inverse.edits.length===9&&sites===10,"complete nine-record ten-site inverse");
 need(bundle.workflow===bundle.files["scalar-result-readback-artifact-audit.yml"],"whole workflow copy");need(JSON.stringify(workflow.permissions)===JSON.stringify({contents:"read",actions:"read"}),"read-only API permissions");
 need(Object.keys(workflow.jobs).join()==="scalar-readback-artifact-audit"&&Object.keys(workflow.on).join()==="push,workflow_dispatch","sole separate read-only workflow");
 const job=workflow.jobs["scalar-readback-artifact-audit"];need(job.steps[1].with.ref==="${{ github.sha }}"&&job.steps.at(-1).if==="${{ always() }}","same head and complete failure preservation");
 need(manifest.source_run===53015340656&&manifest.source_job===164155012069&&manifest.source_artifact.id===18355874644&&manifest.source_artifact.bytes===144870543&&manifest.source_artifact.sha256==="709c14c89e815b6cb21dae89c9f93251d318bbffe66c93e3012b4bc3d3aa32eb","sole fixed official artifact");
 need(JSON.stringify(manifest.budgets)===JSON.stringify({child_seconds:1500,outer_seconds:1800,aggregate_MemoryMax_bytes:4294967296,nice:19,additional_CPU_quota:false}),"all original declared limits");
 return {schema:"heptatorch.scalar-result.readback-artifact-prepared-source-relationship.v1",status:"PASS_COMPLETE_PREPARED_SOURCE_RELATIONS_ONLY",rows,downloader_edit_records:9,downloader_literal_sites:10,whole_forward_and_reverse_equal:true,separate_same_head_workflow:true,permissions:workflow.permissions,all_complete_failure_outputs_preserved:true,python_preflight_executed:false,artifact_audit_executed:false,formal_resources_observed_here:false,native_executed:false,Torch_executed:false,runtime_qualified:false,production_registry_changed:false};
}
