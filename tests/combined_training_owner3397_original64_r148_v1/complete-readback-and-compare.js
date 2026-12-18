function asciiBytes(s){const a=new Uint8Array(s.length);for(let i=0;i<s.length;i++){const v=s.charCodeAt(i);if(v>127)throw Error("expected original ASCII JSON/base64 transport");a[i]=v;}return a;}
function sha256Bytes(a){
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64);
 const total=(Math.ceil((a.length+9)/64)*64),buf=new Uint8Array(total);buf.set(a);buf[a.length]=128;
 const bits=a.length*8,view=new DataView(buf.buffer);view.setUint32(total-8,Math.floor(bits/4294967296));view.setUint32(total-4,bits>>>0);
 const rr=(x,n)=>(x>>>n)|(x<<(32-n));
 for(let off=0;off<total;off+=64){for(let j=0;j<16;j++)W[j]=view.getUint32(off+4*j);for(let j=16;j<64;j++){const x=W[j-15],y=W[j-2],s0=rr(x,7)^rr(x,18)^(x>>>3),s1=rr(y,17)^rr(y,19)^(y>>>10);W[j]=(W[j-16]+s0+W[j-7]+s1)>>>0;}let [h0,h1,h2,h3,h4,h5,h6,h7]=H;for(let j=0;j<64;j++){const t1=(h7+(rr(h4,6)^rr(h4,11)^rr(h4,25))+((h4&h5)^(~h4&h6))+K[j]+W[j])>>>0,t2=((rr(h0,2)^rr(h0,13)^rr(h0,22))+((h0&h1)^(h0&h2)^(h1&h2)))>>>0;h7=h6;h6=h5;h5=h4;h4=(h3+t1)>>>0;h3=h2;h2=h1;h1=h0;h0=(t1+t2)>>>0;}const hs=[h0,h1,h2,h3,h4,h5,h6,h7];for(let j=0;j<8;j++)H[j]=(H[j]+hs[j])>>>0;}
 return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
function base64Bytes(text){
 const clean=text.replace(/\s/g,"");if(clean.length%4!==0||!/^[A-Za-z0-9+/]*={0,2}$/.test(clean))throw Error("canonical base64 alphabet");
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",pad=clean.endsWith("==")?2:clean.endsWith("=")?1:0,out=new Uint8Array(clean.length/4*3-pad);
 let at=0;for(let i=0;i<clean.length;i+=4){const n=(alphabet.indexOf(clean[i])<<18)|(alphabet.indexOf(clean[i+1])<<12)|((clean[i+2]==="="?0:alphabet.indexOf(clean[i+2]))<<6)|(clean[i+3]==="="?0:alphabet.indexOf(clean[i+3]));if(at<out.length)out[at++]=(n>>>16)&255;if(at<out.length)out[at++]=(n>>>8)&255;if(at<out.length)out[at++]=n&255;}return out;
}
function bytesAscii(a){const chunks=[];for(let i=0;i<a.length;i+=8192){const block=a.subarray(i,i+8192);for(const b of block)if(b>127)throw Error("original custody must be ASCII JSON");chunks.push(String.fromCharCode(...block));}return chunks.join("");}
function inflateBoundGzip(g,expectedSize){
 if(!(g instanceof Uint8Array)||g.length<18||g[0]!==31||g[1]!==139||g[2]!==8||g[3]!==0)throw Error("fixed gzip header");
 const u32=p=>(g[p]|g[p+1]<<8|g[p+2]<<16|g[p+3]<<24)>>>0;
 const end=g.length-8;if(u32(end+4)!==expectedSize||expectedSize>16777216)throw Error("bounded gzip size");
 let p=10,hold=0,n=0,o=0;const out=new Uint8Array(expectedSize);
 function bits(k){while(n<k){if(p>=end)throw Error("deflate truncated");hold|=g[p++]<<n;n+=8;}const v=hold&((1<<k)-1);hold>>>=k;n-=k;return v;}
 function tree(lengths){const count=new Array(16).fill(0),next=new Array(16).fill(0),maps=Array.from({length:16},()=>new Map());let code=0,total=0;
  for(const l of lengths){if(l<0||l>15)throw Error("Huffman length");if(l)count[l]++;}
  for(let i=1;i<=15;i++){code=(code+count[i-1])<<1;next[i]=code;total=(total<<1)+count[i];if(code+count[i]>(1<<i))throw Error("oversubscribed Huffman");}
  lengths.forEach((l,s)=>{if(!l)return;let c=next[l]++,r=0;for(let j=0;j<l;j++){r=(r<<1)|(c&1);c>>>=1;}if(maps[l].has(r))throw Error("duplicate Huffman");maps[l].set(r,s);});return maps;
 }
 function symbol(t){let c=0;for(let l=1;l<=15;l++){c|=bits(1)<<(l-1);const s=t[l].get(c);if(s!==undefined)return s;}throw Error("invalid Huffman symbol");}
 function put(v){if(o>=out.length)throw Error("deflate exceeds binding");out[o++]=v;}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
 let final=0;
 while(!final){final=bits(1);const type=bits(2);if(type===0){hold=0;n=0;if(p+4>end)throw Error("stored header");const len=g[p]|g[p+1]<<8,inv=g[p+2]|g[p+3]<<8;p+=4;if((len^65535)!==inv||p+len>end)throw Error("stored length");for(let i=0;i<len;i++)put(g[p++]);continue;}if(type===3)throw Error("reserved deflate block");
  let lt,dt;if(type===1){lt=tree(Array.from({length:288},(_,s)=>s<144?8:s<256?9:s<280?7:8));dt=tree(new Array(32).fill(5));}
  else{const hlit=bits(5)+257,hdist=bits(5)+1,hclen=bits(4)+4,cl=new Array(19).fill(0);for(let i=0;i<hclen;i++)cl[order[i]]=bits(3);const ct=tree(cl),lengths=[];while(lengths.length<hlit+hdist){const s=symbol(ct);if(s<16){lengths.push(s);continue;}let length,value=0;if(s===16){if(!lengths.length)throw Error("initial repeat");length=bits(2)+3;value=lengths[lengths.length-1];}else if(s===17)length=bits(3)+3;else if(s===18)length=bits(7)+11;else throw Error("repeat symbol");if(lengths.length+length>hlit+hdist)throw Error("repeat overflow");for(let i=0;i<length;i++)lengths.push(value);}if(!lengths[256])throw Error("missing end symbol");lt=tree(lengths.slice(0,hlit));dt=tree(lengths.slice(hlit));}
  for(;;){const s=symbol(lt);if(s<256){put(s);continue;}if(s===256)break;if(s<257||s>285)throw Error("length symbol");const ix=s-257,len=lb[ix]+bits(le[ix]),di=symbol(dt);if(di>=30)throw Error("distance symbol");const distance=db[di]+bits(de[di]);if(distance>o)throw Error("invalid distance");for(let i=0;i<len;i++)put(out[o-distance]);}
 }
 if(p!==end||o!==expectedSize)throw Error("complete compressed stream");
 let crc=4294967295;const table=new Uint32Array(256);for(let i=0;i<256;i++){let x=i;for(let j=0;j<8;j++)x=(x>>>1)^((x&1)?3988292384:0);table[i]=x>>>0;}for(const x of out)crc=(crc>>>8)^table[(crc^x)&255];crc=(crc^4294967295)>>>0;if(crc!==u32(end))throw Error("gzip CRC32");return out;
}

function verifyRecoveredCustody(parts,report){
 if(sha256Bytes(asciiBytes(""))!=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"||sha256Bytes(asciiBytes("abc"))!=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")throw Error("SHA256 fixed vectors");
 if(parts.length!==report.gzip_parts.length)throw Error("complete transport part census");
 const decoded=[];let total=0;
 for(let i=0;i<parts.length;i++){const text=parts[i],row=report.gzip_parts[i],encoded=asciiBytes(text);if(encoded.length!==row.bytes||sha256Bytes(encoded)!==row.sha256)throw Error("complete encoded part "+i);const raw=base64Bytes(text);if(raw.length!==row.raw.bytes||sha256Bytes(raw)!==row.raw.sha256)throw Error("complete raw part "+i);decoded.push(raw);total+=raw.length;}
 if(total!==report.gzip.bytes)throw Error("gzip total extent");
 const gzip=new Uint8Array(total);let offset=0;for(const raw of decoded){gzip.set(raw,offset);offset+=raw.length;}
 const gzipSHA=sha256Bytes(gzip);if(gzipSHA!==report.gzip.sha256)throw Error("whole gzip SHA256");
 const raw=inflateBoundGzip(gzip,report.original_complete_custody.bytes),rawSHA=sha256Bytes(raw);
 if(rawSHA!==report.original_complete_custody.sha256)throw Error("whole original custody SHA256");
 const text=bytesAscii(raw),doc=JSON.parse(text);
 const counts={objects:0,arrays:0,mapping_entries:0,array_entries:0,scalar_values:0},pending=[doc];
 while(pending.length){const v=pending.pop();if(v!==null&&typeof v==="object"){if(Array.isArray(v)){counts.arrays++;counts.array_entries+=v.length;pending.push(...v);}else{counts.objects++;const keys=Object.keys(v);counts.mapping_entries+=keys.length;for(const key of keys)pending.push(v[key]);}}else counts.scalar_values++;}
 for(const key of Object.keys(counts))if(counts[key]!==report.complete_parsed_comparison_counts[key])throw Error("full parsed shape "+key);
 if(doc.files!==17467||doc.official_members!==12567||doc.status!=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX")throw Error("original custody fields");
 return {text,report:{status:"PASS_ALL43_PARTS_FULL_GZIP_AND_ORIGINAL_CUSTODY",parts:parts.length,gzip_bytes:gzip.length,gzip_sha256:gzipSHA,custody_bytes:raw.length,custody_sha256:rawSHA,complete_parsed_counts:counts,files:doc.files,official_members:doc.official_members,existing_frozen_gzip_decoder_blob:"64204ca9c4ebe7a3e7cd46d0955b55fcea7dc649",new_numerical_execution:false}};
}

function compareFrozenReports(N,T,C,P,bind){
 const need=(x,m)=>{if(!x)throw Error(m);};
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 need(C.status==="PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY"&&C.all_inputs_unchanged&&C.entire_before_after_custody_equal&&same(C.actual_native_reference,bind.reference),"complete actual reference custody");
 need(T.status==="PASS"&&T.cases===16&&T.failed.length===0&&T.actual_PyTorch_reference_executed,"actual complete reference");
 need(T.original_eleven_observe_unchanged&&T.original_tensor_observer_thirteen_fields_unchanged&&T.actual_dtype_observed&&!T.original_observe_unchanged,"unaltered original eleven and actual dtype observer");
 need(T.cpu_capability==="AVX2"&&T.threads===1&&same(T.source_manifest,bind.reference_source_index),"exact reference execution profile");
 need(N.cases===16&&P.cases.length===16&&same(N.plan,T.case_source)&&same(N.plan,bind.cases),"complete frozen population");
 need(same(N.source,bind.source)&&same(N.native,bind.native),"whole selected native image");
 need(same(N.rows.map(r=>r.name),T.rows.map(r=>r.name))&&same(N.rows.map(r=>r.name),P.cases.map(r=>r.name)),"original ordered cases");
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"];
 let snapshots=0,compared=0;const differences=[],missing=[];
 function snap(name,stage,a,b){
  if(a==null||b==null){if(a!=b)missing.push({case:name,stage,actual_present:a!=null,reference_present:b!=null});return;}
  snapshots++;
  for(const f of fields){need(Object.prototype.hasOwnProperty.call(a,f)&&Object.prototype.hasOwnProperty.call(b,f),"whole tensor field "+f);compared++;if(!same(a[f],b[f]))differences.push({case:name,stage,field:f,native:a[f],reference:b[f]});}
 }
 for(let i=0;i<P.cases.length;i++){
  const p=P.cases[i],n=N.rows[i],t=T.rows[i];need(same(n.spec,t.spec)&&same(n.spec,p),"complete original spec");
  for(const name of Object.keys(p.inputs))snap(n.name,"input/"+name,n.inputs?.[name],t.inputs[name]);
  snap(n.name,"seed",n.seed,t.seed);need(n.operations.length===t.operations.length,"original operation population");
  for(let j=0;j<n.operations.length;j++){const a=n.operations[j],b=t.operations[j];need(same(a.operation,b.operation),"exact operation");snap(n.name,"forward/"+a.operation.name,a.tensor,b.tensor);}
  for(const [label,index] of [["gradients",0],["second_gradients",1]])for(const name of Object.keys(p.inputs))if(p.inputs[name].requires)snap(n.name,label+"/"+name,n[label]?.[name],t.cycles[index].gradients[name]);
  for(const name of Object.keys(t.held))snap(n.name,"held/"+name,n.held?.[name],t.held[name]);
  snap(n.name,"seed_after",n.seed_after,t.seed_after);
 }
 return {schema:"heptatorch.complete-readback-fourteen-field-diagnostic.r141.v1",status:"COMPLETE_DIAGNOSTIC_LIFECYCLE_INCOMPLETE",fields,snapshots,compared_fields:compared,differences,missing_snapshots:missing,original_observation_status:N.status,original_observation_failed:N.observation_failed,original_functionality_incomplete:N.functionality_incomplete,observed_snapshot_values_match:differences.length===0,full_lifecycle_qualified:false,binding:bind,reference_values_or_tolerance_changed:false,full_pytorch_rewrite_complete:false};
}

function qualifyFrozenPopulation(N,T,C,P,O,terminal,stdout,stderr,bind,compare,pin){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const comparison=compare(N,T,C,P,bind);
 need(comparison.differences.length===0&&comparison.missing_snapshots.length===0,"all original fourteen fields present and equal");
 need(N.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&N.native_executed===true&&!N.observation_failed.length&&!N.functionality_incomplete.length,"complete original native observer PASS");
 need(O.status===N.status&&O.all_inputs_unchanged&&same(O.actual_report,bind.native_report)&&same(O.identity,{source:bind.source,native:bind.native}),"entire native observation envelope");
 need(same(O.source_index,bind.native_source_index)&&O.original_full_Owner_byte_equality_assertions_unchanged&&O.original_observe_body_only_two_ordinary57_error_codes_changed,"frozen complete observer lineage");
 need(same(O.terminal,terminal)&&terminal.started&&terminal.exit_code===0&&terminal.stdout_EOF&&terminal.stderr_EOF,"complete actual native process");
 need(same(pin(stdout),{bytes:terminal.stdout_bytes,sha256:terminal.stdout_sha256})&&same(pin(stderr),{bytes:terminal.stderr_bytes,sha256:terminal.stderr_sha256})&&stderr==="","whole process streams");
 for(const k of ["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!terminal[k]||(Array.isArray(terminal[k])&&terminal[k].length===0),"clean process completion "+k);
 let frames=0,endpoints=0;const rows=[];
 for(let i=0;i<P.cases.length;i++){
  const p=P.cases[i],n=N.rows[i],t=T.rows[i];
  need(n.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&n.error===null&&n.native_exit_code===0&&n.forward_chain_completed,"whole native case completion");
  need(n.operations.every(x=>x.executed&&x.status===0),"actual forward execution");
  for(const b of [n.backward,n.second_backward])need(b.executed&&b.status===0&&b.opcode===p.backward_opcode,"both actual backward rounds");
  need(n.after_free.complete_Owner_equal&&same(n.after_free.before,n.after_free.after),"freed error preserves the complete original Owner");
  if(p.backward_opcode===57)need(n.after_free.status===10&&n.after_free.payload===null,"unchanged ordinary57 freed error");
  else need(p.backward_opcode===58&&n.after_free.status===0&&n.after_free.value===10&&same(n.after_free.payload,[10,0,0,p.unary_operation]),"unchanged exact partial58 empty freed response");
  need(n.transactional_after_free.status===10&&n.transactional_after_free.complete_Owner_rollback_verified&&same(n.transactional_after_free.before,n.transactional_after_free.after),"original transactional freed-error rollback");
  need(t.after_free_exception?.type==="RuntimeError"&&t.cycles.length===2,"actual reference lifecycle");
  need(same(n.final_lifetime.counts,[0,1,0,0,0,1,0,0]),"original release leaves only the descriptor page and its hold");
  need(n.complete_Owner_endpoints===2*n.frames,"complete Owner endpoint population");
  frames+=n.frames;endpoints+=n.complete_Owner_endpoints;
  rows.push({name:n.name,backward_opcode:p.backward_opcode,frames:n.frames,complete_Owner_endpoints:n.complete_Owner_endpoints,after_free:n.after_free,transactional_after_free:n.transactional_after_free,final_lifetime_counts:n.final_lifetime.counts});
 }
 need(frames===N.frames&&endpoints===N.complete_Owner_endpoints&&comparison.snapshots===112&&comparison.compared_fields===1568,"entire frozen sixteen-case population");
 return {schema:"heptatorch.original-lowrank-f32-frozen-population-join.r145.v1",status:"PASS_EXACT_FROZEN16_FIELDS_AND_LIFECYCLE",cases:16,fields:comparison.fields,snapshots:comparison.snapshots,compared_fields:comparison.compared_fields,differences:[],missing_snapshots:[],frames,complete_Owner_endpoints:endpoints,rows,binding:bind,scope:"Only the complete original frozen sixteen-case population and its unchanged observer assertions.",full_f32_operator_domain_qualified:false,global_registry_counts_changed:false,default_runtime_promoted:false,full_pytorch_rewrite_complete:false,reference_values_or_tolerance_changed:false};
}

function qualifyNativeFrozenPopulation(N,T,C,P,O,terminal,stdout,stderr,bind,compare,pin){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const comparison=compare(N,T,C,P,bind);
 need(comparison.differences.length===0&&comparison.missing_snapshots.length===0,"all original fourteen fields present and equal");
 need(N.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&N.native_executed===true&&!N.observation_failed.length&&!N.functionality_incomplete.length,"complete original native observer PASS");
 need(O.status===N.status&&O.all_inputs_unchanged&&same(O.actual_report,bind.native_report)&&same(O.identity,{source:bind.source,native:bind.native}),"entire native observation envelope");
 need(same(O.source_index,bind.native_source_index)&&O.original_full_Owner_byte_equality_assertions_unchanged&&O.original_complete_observe_body_unchanged&&!O.original_observe_body_only_two_ordinary57_error_codes_changed,"frozen complete observer lineage");
 need(same(O.terminal,terminal)&&terminal.started&&terminal.exit_code===0&&terminal.stdout_EOF&&terminal.stderr_EOF,"complete actual native process");
 need(same(pin(stdout),{bytes:terminal.stdout_bytes,sha256:terminal.stdout_sha256})&&same(pin(stderr),{bytes:terminal.stderr_bytes,sha256:terminal.stderr_sha256})&&stderr==="","whole process streams");
 for(const k of ["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!terminal[k]||(Array.isArray(terminal[k])&&terminal[k].length===0),"clean process completion "+k);
 let frames=0,endpoints=0;const rows=[];
 for(let i=0;i<P.cases.length;i++){
  const p=P.cases[i],n=N.rows[i],t=T.rows[i];
  need(n.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&n.error===null&&n.native_exit_code===0&&n.forward_chain_completed,"whole native case completion");
  need(n.operations.every(x=>x.executed&&x.status===0),"actual forward execution");
  for(const b of [n.backward,n.second_backward])need(b.executed&&b.status===0&&b.opcode===p.backward_opcode,"both actual backward rounds");
  const operationMap=Object.fromEntries(p.operations.map(op=>[op.name,op])),reachable=new Set(),leaves=new Set(),pending=[p.operations[p.operations.length-1].name];
  while(pending.length){const node=pending.pop();if(reachable.has(node))continue;reachable.add(node);if(Object.prototype.hasOwnProperty.call(p.inputs,node)){need(p.inputs[node].requires===1,"original required literal leaf");leaves.add(node);}else{const op=operationMap[node];need(op,"literal operation exists");pending.push(op.a);if(op.kind==="matmul")pending.push(op.b);}}
  need(same(n.literal_reachable_nodes,[...reachable].sort())&&same(n.literal_required_leaves,[...leaves].sort()),"whole original graph accounting");
  for(const b of [n.backward,n.second_backward]){if(p.backward_opcode===58)need(b.value===0&&same(b.payload,[0,reachable.size,leaves.size,0]),"both exact partial58 visited populations");else need(b.value===1&&b.payload===null&&b.complete_payload_hex==="","both ordinary57 complete original success responses");}
  need(t.cycles.length===2&&t.cycles.every(c=>c.exception===null),"both actual reference backwards succeeded");
  const last=p.operations[p.operations.length-1],kind=last.kind==="matmul"?25:last.operation;
  need(n.after_free.complete_Owner_equal&&same(n.after_free.before,n.after_free.after),"freed error preserves the complete original Owner");
  if(p.backward_opcode===57)need(n.after_free.status===7&&n.after_free.value===null&&n.after_free.payload===null,"unchanged ordinary57 freed error");
  else need(p.backward_opcode===58&&n.after_free.status===0&&n.after_free.value===10&&same(n.after_free.payload,[10,0,0,kind]),"unchanged exact partial58 empty freed response");
  need(n.transactional_after_free.status===7&&n.transactional_after_free.complete_Owner_rollback_verified&&same(n.transactional_after_free.before,n.transactional_after_free.after),"original transactional freed-error rollback");
  need(t.after_free_exception?.type==="RuntimeError"&&t.cycles.length===2,"actual reference lifecycle");
  need(same(n.final_lifetime.counts,[0,1,0,0,0,1,0,0]),"original release leaves only the descriptor page and its hold");
  need(n.complete_Owner_endpoints===2*n.frames,"complete Owner endpoint population");
  frames+=n.frames;endpoints+=n.complete_Owner_endpoints;
  rows.push({name:n.name,backward_opcode:p.backward_opcode,frames:n.frames,complete_Owner_endpoints:n.complete_Owner_endpoints,after_free:n.after_free,transactional_after_free:n.transactional_after_free,final_lifetime_counts:n.final_lifetime.counts});
 }
 need(frames===N.frames&&endpoints===N.complete_Owner_endpoints&&comparison.snapshots===192&&comparison.compared_fields===2688,"entire frozen sixteen-case population");
 return {schema:"heptatorch.original-rankn-f32-frozen-population-join.r146.v1",status:"PASS_EXACT_FROZEN16_FIELDS_AND_LIFECYCLE",cases:16,fields:comparison.fields,snapshots:comparison.snapshots,compared_fields:comparison.compared_fields,differences:[],missing_snapshots:[],frames,complete_Owner_endpoints:endpoints,rows,binding:bind,scope:"Only the complete original frozen sixteen-case population and its unchanged observer assertions.",full_f32_operator_domain_qualified:false,global_registry_counts_changed:false,default_runtime_promoted:false,full_pytorch_rewrite_complete:false,reference_values_or_tolerance_changed:false};
}

function qualifyDoubleFrozenPopulation(N,T,C,P,O,terminal,stdout,stderr,bind,compare,pin){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const comparison=compare(N,T,C,P,bind);
 need(comparison.differences.length===0&&comparison.missing_snapshots.length===0,"all original fourteen fields present and equal");
 need(N.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&N.native_executed===true&&!N.observation_failed.length&&!N.functionality_incomplete.length,"complete original native observer PASS");
 need(O.status===N.status&&O.all_inputs_unchanged&&same(O.actual_report,bind.native_report)&&same(O.identity,{source:bind.source,native:bind.native}),"entire native observation envelope");
 need(same(O.source_index,bind.native_source_index)&&O.original_full_Owner_byte_equality_assertions_unchanged&&O.original_complete_observe_body_unchanged&&!O.original_observe_body_only_two_ordinary57_error_codes_changed,"frozen complete observer lineage");
 need(same(O.terminal,terminal)&&terminal.started&&terminal.exit_code===0&&terminal.stdout_EOF&&terminal.stderr_EOF,"complete actual native process");
 need(same(pin(stdout),{bytes:terminal.stdout_bytes,sha256:terminal.stdout_sha256})&&same(pin(stderr),{bytes:terminal.stderr_bytes,sha256:terminal.stderr_sha256})&&stderr==="","whole process streams");
 for(const k of ["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!terminal[k]||(Array.isArray(terminal[k])&&terminal[k].length===0),"clean process completion "+k);
 let frames=0,endpoints=0;const rows=[];
 for(let i=0;i<P.cases.length;i++){
  const p=P.cases[i],n=N.rows[i],t=T.rows[i];
  need(n.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&n.error===null&&n.native_exit_code===0&&n.forward_chain_completed,"whole native case completion");
  need(n.operations.every(x=>x.executed&&x.status===0),"actual forward execution");
  for(const b of [n.backward,n.second_backward])need(b.executed&&b.status===0&&b.opcode===p.backward_opcode,"both actual backward rounds");
  const operationMap=Object.fromEntries(p.operations.map(op=>[op.name,op])),reachable=new Set(),leaves=new Set(),pending=[p.operations[p.operations.length-1].name];
  while(pending.length){const node=pending.pop();if(reachable.has(node))continue;reachable.add(node);if(Object.prototype.hasOwnProperty.call(p.inputs,node)){need(p.inputs[node].requires===1,"original required literal leaf");leaves.add(node);}else{const op=operationMap[node];need(op,"literal operation exists");pending.push(op.a);if(op.kind==="matmul")pending.push(op.b);}}
  need(same(n.literal_reachable_nodes,[...reachable].sort())&&same(n.literal_required_leaves,[...leaves].sort()),"whole original graph accounting");
  for(const b of [n.backward,n.second_backward]){if(p.backward_opcode===58)need(b.value===0&&same(b.payload,[0,reachable.size,leaves.size,0]),"both exact partial58 visited populations");else need(b.value===1&&b.payload===null&&b.complete_payload_hex==="","both ordinary57 complete original success responses");}
  need(t.cycles.length===2&&t.cycles.every(c=>c.exception===null),"both actual reference backwards succeeded");
  const last=p.operations[p.operations.length-1],kind=last.kind==="matmul"?25:last.operation;
  need(n.after_free.complete_Owner_equal&&same(n.after_free.before,n.after_free.after),"freed error preserves the complete original Owner");
  if(p.backward_opcode===57)need(n.after_free.status===7&&n.after_free.value===null&&n.after_free.payload===null,"unchanged ordinary57 freed error");
  else need(p.backward_opcode===58&&n.after_free.status===0&&n.after_free.value===10&&same(n.after_free.payload,[10,0,0,kind]),"unchanged exact partial58 empty freed response");
  need(n.transactional_after_free.status===7&&n.transactional_after_free.complete_Owner_rollback_verified&&same(n.transactional_after_free.before,n.transactional_after_free.after),"original transactional freed-error rollback");
  need(t.after_free_exception?.type==="RuntimeError"&&t.cycles.length===2,"actual reference lifecycle");
  need(same(n.final_lifetime.counts,[0,1,0,0,0,1,0,0]),"original release leaves only the descriptor page and its hold");
  need(n.complete_Owner_endpoints===2*n.frames,"complete Owner endpoint population");
  frames+=n.frames;endpoints+=n.complete_Owner_endpoints;
  rows.push({name:n.name,backward_opcode:p.backward_opcode,frames:n.frames,complete_Owner_endpoints:n.complete_Owner_endpoints,after_free:n.after_free,transactional_after_free:n.transactional_after_free,final_lifetime_counts:n.final_lifetime.counts});
 }
 need(frames===N.frames&&endpoints===N.complete_Owner_endpoints&&comparison.snapshots===260&&comparison.compared_fields===3640,"entire frozen sixteen-case population");
 return {schema:"heptatorch.original-double-f32-frozen-population-join.r148.v1",status:"PASS_EXACT_FROZEN16_FIELDS_AND_LIFECYCLE",cases:16,fields:comparison.fields,snapshots:comparison.snapshots,compared_fields:comparison.compared_fields,differences:[],missing_snapshots:[],frames,complete_Owner_endpoints:endpoints,rows,binding:bind,scope:"Only the complete original frozen sixteen-case population and its unchanged observer assertions.",full_f32_operator_domain_qualified:false,global_registry_counts_changed:false,default_runtime_promoted:false,full_pytorch_rewrite_complete:false,reference_values_or_tolerance_changed:false};
}

function decodeOriginal64Population(chunks,row,label,root) {
 const need=(v,m)=>{if(!v)throw Error(m);},transport=row.complete_readback;
 let total=0;const packed=new Uint8Array(transport.gzip.bytes);
 for(const c of chunks){need(c.offset===total&&c.size===packed.length&&c.path===transport.path&&c.version===chunks[0].version,"whole fixed-version complete64 transport");const b=base64Bytes(c.data_base64);need(sha256Bytes(b)===c.chunk_sha256&&total+b.length===c.next_offset,"whole64 chunk bytes");packed.set(b,total);total=c.next_offset;need(c.eof===(total===packed.length),"original64 exact EOF");}
 need(total===packed.length&&sha256Bytes(packed)===transport.gzip.sha256,"complete64 gzip bytes");
 const bytes=inflateBoundGzip(packed,transport.payload.bytes);need(sha256Bytes(bytes)===transport.payload.sha256,"complete64 lossless payload");
 const payload=bytesAscii(bytes),files=JSON.parse(payload),expected=["report.json","actual/report.json","source-index.json","process/terminal.json","process/runner.stdout","process/runner.stderr"];
 need(files.length===expected.length,"complete original six-file population");const result={};
 for(let i=0;i<files.length;i++){const f=files[i],rel=expected[i];need(f.name===label+"/"+rel&&f.path===root+"/"+label+"/"+rel,"whole exact frozen file name");const raw=asciiBytes(f.text);need(raw.length===f.pin.bytes&&sha256Bytes(raw)===f.pin.sha256,"entire original64 file bytes");result[rel]=f.text;}
 return {files:result,payload,report:{schema:"heptatorch.combined3397.original64.complete-population-readback.r148.v1",status:"PASS_COMPLETE_ORIGINAL_SIX_FILES",label,gzip:transport.gzip,payload:transport.payload,version:chunks[0].version,files:files.map(f=>({name:f.name,path:f.path,pin:f.pin})),chunks:chunks.map(c=>({offset:c.offset,next_offset:c.next_offset,chunk_sha256:c.chunk_sha256,eof:c.eof}))}};
}
function compareOriginal64Populations(populations,references,outer,config) {
 const need=(v,m)=>{if(!v)throw Error(m);},canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),pin=s=>{const b=asciiBytes(s);return{bytes:b.length,sha256:sha256Bytes(b)};};
 const labels=["native","sigmoid","tanh","double"];
 need(same(Object.keys(populations).sort(),labels.slice().sort())&&same(Object.keys(references).sort(),labels.slice().sort()),"all original four populations");
 need(outer.status==="PASS_ORIGINAL_FROZEN64_OBSERVATION_ONLY"&&outer.error===null&&outer.cases===64&&same(outer.identity,config.identity)&&same(Object.keys(outer.rows).sort(),labels.slice().sort()),"complete actual original64 envelope");
 const results={},failures=[];
 for(const label of labels) {
  const raw=populations[label].files,ref=references[label],N=JSON.parse(raw["actual/report.json"]),T=JSON.parse(ref.reference),C=JSON.parse(ref.custody),P=JSON.parse(ref.cases),O=JSON.parse(raw["report.json"]),terminal=JSON.parse(raw["process/terminal.json"]);
  for(const[name,key]of [["reference","reference"],["custody","custody"],["cases","cases"]])need(same(pin(ref[name]),config.references[label][key]),"whole unchanged original "+label+" "+name);
  const bind={source:config.identity.source,native:config.identity.native,native_report:pin(raw["actual/report.json"]),native_source_index:pin(raw["source-index.json"]),reference:pin(ref.reference),reference_source_index:T.source_manifest,cases:pin(ref.cases)};
  need(same(O.actual_report,outer.rows[label].native_report)&&same(pin(raw["report.json"]),outer.rows[label].report)&&same(bind.native_source_index,outer.rows[label].source_index),"all original64 outer-to-inner byte bindings");
  const comparison=compareFrozenReports(N,T,C,P,bind);
  let qualification=null,error=null;
  try {const fn=label==="double"?qualifyDoubleFrozenPopulation:label==="native"?qualifyNativeFrozenPopulation:qualifyFrozenPopulation;qualification=fn(N,T,C,P,O,terminal,raw["process/runner.stdout"],raw["process/runner.stderr"],bind,compareFrozenReports,pin);}
  catch(e){error=String(e&&e.stack||e);failures.push({label,error,differences:comparison.differences,missing_snapshots:comparison.missing_snapshots});}
  results[label]={comparison,qualification,error,readback:populations[label].report};
 }
 const completed=Object.values(results).filter(r=>r.qualification),snapshots=completed.reduce((s,r)=>s+r.qualification.snapshots,0),fields=completed.reduce((s,r)=>s+r.qualification.compared_fields,0),frames=completed.reduce((s,r)=>s+r.qualification.frames,0),endpoints=completed.reduce((s,r)=>s+r.qualification.complete_Owner_endpoints,0);
 if(!failures.length)need(completed.length===4&&snapshots===676&&fields===9464&&frames===outer.frames&&frames===3492&&endpoints===outer.complete_Owner_endpoints&&endpoints===6984,"entire frozen64 actual population");
 return {schema:"heptatorch.combined3397.original64.fields-and-lifecycle.r148.v1",status:failures.length?"FAIL_ORIGINAL64_FIELDS_OR_LIFECYCLE":"PASS_ALL_ORIGINAL64_FIELDS_AND_LIFECYCLE",identity:config.identity,cases:completed.length*16,snapshots,compared_fields:fields,frames,complete_Owner_endpoints:endpoints,failures,results,all_original_observers_and_source_cases_unchanged:true,reference_values_or_tolerance_changed:false,reference_reexecuted:false,full_cold_and_custody_join_completed:false,global_registry_counts_changed:false,default_runtime_promoted:false,full_pytorch_rewrite_complete:false};
}
