function(codec,sha256,sha1,indexRaw,donorRaws){
 const need=codec.need,start=Date.now(),pin=x=>sha256(typeof x==="string"?codec.bytes(x):x);
 function git(raw){const b=codec.bytes(raw),h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return sha1(v);}
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 const ip=pin(indexRaw);need(ip.bytes===26820&&ip.sha256==="5d3801edb44b0360f3e0cdd9bc51963a506564845358e263639593c68ce3800a","entire frozen original donor index");const index=JSON.parse(indexRaw);
 need(index.donor_count===57&&index.donor_bytes===16679642&&index.desired_known_template_bodies===66&&index.donors.length===57&&donorRaws.length===57,"complete template populations");
 const templates={},reads=[],decoded=[];
 for(let i=0;i<57;i++){
  const d=index.donors[i],raw=donorRaws[i];need(same(pin(raw),d)&&git(raw)===d.git_blob_sha,"entire original immutable Git donor");
  reads.push({git_blob_sha:d.git_blob_sha,bytes:d.bytes,sha256:d.sha256,whole_Git_identity_verified:true});
  const wanted=new Map(d.desired.map(x=>[x.sha256,x])),sizes=new Set(d.desired.map(x=>x.bytes));
  function take(value,path){const b=codec.bytes(value);if(!sizes.has(b.length))return;const p=pin(b),target=wanted.get(p.sha256);if(!target)return;need(target.bytes===p.bytes&&value.startsWith("hia-asm.v1 "),"complete original HIA unit text");
   if(templates[p.sha256])return;templates[p.sha256]={...p,raw_utf8:value,basenames:target.basenames,source_Git_blob:d.git_blob_sha,original_JSON_path:path,computed_git_blob_sha:git(value),raw_Git_blob_already_source:raw===value};
  }
  take(raw,[]);
  if(d.git_blob_sha==="f5b1e5537da4a57214cd856ef67380bb72da1d86"){
   need(raw.endsWith("\n")&&!raw.endsWith("\n\n"),"exact original one terminal LF");
   const zipped=codec.b64(raw.slice(0,-1));need(same(pin(zipped),{bytes:1116248,sha256:"c07f9c244fdd55134737369ac586300f65bbaae7af157dc3f32560c53f6c8345"}),"complete original canonical base64 inverse");
   const bytes=codec.inflate(zipped,6933712);need(same(pin(bytes),{bytes:6933712,sha256:"f41c55f97e9b4310f6b202933eec063356e0cd0ca9cde4cdf3eee404a40e3e2f"}),"complete original zlib EOF Adler32 and decoded identity");
   const text=codec.utf8(bytes),obj=JSON.parse(text),stack=[{value:obj,path:[]}];let nodes=0;
   while(stack.length){const{value,path}=stack.pop();need(++nodes<2000000&&path.length<=64,"bounded original declaration traversal");
    if(typeof value==="string")take(value,path);
    else if(Array.isArray(value)){for(let j=value.length-1;j>=0;j--)stack.push({value:value[j],path:[...path,j]});}
    else if(value&&typeof value==="object")for(const[k,v]of Object.entries(value))stack.push({value:v,path:[...path,k]});
   }
   decoded.push({source_Git_blob:d.git_blob_sha,compressed:pin(zipped),decoded:pin(bytes),single_zlib_complete_EOF:true,original_JSON_nodes:nodes});
  }
  for(const target of d.desired)need(!!templates[target.sha256],"every independently pinned original template recovered");
 }
 need(Object.keys(templates).length===66,"all66 exact known unit templates");
 return{schema:"heptatorch.source147.actual-complete-original-unit-templates.v1",status:"PASS_ALL66_ORIGINAL_TEMPLATES_FROM57_COMPLETE_DONORS",index:ip,reads,decoded,templates:Object.values(templates),observed_cloud_elapsed_ms:Date.now()-start,new_original_fixed_bodies:0,scope:"Existing known unit bytes as exact layout inputs; no runtime admission.",original_integer_lexemes_preserved:true,original_resource_gate_executed:false,SOURCE_executed:false,H_workload_started:false};
}
