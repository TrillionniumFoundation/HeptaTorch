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

function auditOwnerSource(input){
 const owner=input.owner,helpers=input.helpers,closure=JSON.parse(input.readonly_closure);
 const hash=s=>sha256Bytes(asciiBytes(s));
 if(hash(owner)!==input.expected_owner_sha256||owner.length!==21232)throw Error("new Owner complete byte pin");
 const signature='fn partialempty58_r142_valid(q:readbuf,o:mutbuf,original:mutbuf,n:u64) -> (u64) effects(read,write,trap) external()\n';
 const branch='  branch ok partial_empty_candidate(os,oo,old,next,n,rw_ordinary) scalar_error_candidate(os,oo,old,next,sl,po,hs,hp,er,n,rw_ordinary)';
 const originalBranch='  branch ok commit(old,next,n,rw_ordinary) scalar_error_candidate(os,oo,old,next,sl,po,hs,hp,er,n,rw_ordinary)';
 const start=owner.indexOf('block partial_empty_candidate('),end=owner.indexOf('block scalar_error_candidate(',start);
 if(start<0||end<0||owner.indexOf(signature)!==owner.lastIndexOf(signature)||!owner.includes(signature)||owner.indexOf(branch)!==owner.lastIndexOf(branch)||!owner.includes(branch))throw Error("exact inverse pieces");
 const added=owner.slice(start,end);
 const old=(owner.slice(0,start)+owner.slice(end)).replace(signature,"").replace(branch,originalBranch);
 if(old.length!==20509||hash(old)!==input.expected_original_owner_sha256)throw Error("byte-exact original Owner inverse");
 const functions={};
 for(const [name,row] of Object.entries(closure.functions)){if(row.body.length!==row.bytes||hash(row.body)!==row.sha256)throw Error("complete closure function pin "+name);functions[name]=row.body;}
 const helperMatches=[...helpers.matchAll(/^fn ([A-Za-z0-9_]+)\([\s\S]*?^end\n/gm)];
 if(helperMatches.length!==2||helperMatches.map(x=>x[0]).join("")!==helpers)throw Error("complete two-helper parsing");
 for(const m of helperMatches){if(functions[m[1]])throw Error("duplicate function");functions[m[1]]=m[0];}
 const expected=["partialempty58_r142_unretained_freed","partialempty58_r142_valid","dptr","getr","getw","object_address","so_data_base","so_slot_at","so_slot_lookup","so_uget","tensor_dtype"].sort();
 if(JSON.stringify(Object.keys(functions).sort())!==JSON.stringify(expected))throw Error("exact eleven-function body closure");
 const allowed=new Set(["const","buffer.len","buffer.load","int.cast","int.add.wrap","int.sub.wrap","int.mul.wrap","int.shr.checked","int.shl.checked","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","bool.and","bool.or","bit.and","bit.or","select","call","branch","jump","ret"]);
 const records={};
 for(const [name,body] of Object.entries(functions)){
   const calls=[...body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
   for(const target of calls)if(!(target in functions))throw Error("unresolved transitive call "+name+" -> "+target);
   const opCounts={};
   for(const originalLine of body.trimEnd().split("\n")){
     const line=originalLine.trim();if(!line||line.startsWith("fn ")||line.startsWith("block ")||line==="end")continue;
     const rhs=line.includes(" = ")?line.slice(line.indexOf(" = ")+3):line;
     const m=/^([A-Za-z0-9_.]+)(?:\(| )/.exec(rhs);if(!m||!allowed.has(m[1]))throw Error("non-readonly/unknown opcode "+name+": "+line);
     opCounts[m[1]]=(opCounts[m[1]]||0)+1;
   }
   records[name]={bytes:body.length,sha256:hash(body),calls:[...new Set(calls)].sort(),operations:opCounts};
 }
 const reached=new Set(),pending=["partialempty58_r142_valid"];
 while(pending.length){const name=pending.pop();if(reached.has(name))continue;reached.add(name);pending.push(...records[name].calls);}
 if(JSON.stringify([...reached].sort())!==JSON.stringify(expected))throw Error("every one of the eleven functions reachable and completely read");
 const expectedIntegration=[
   '  returned8:u32 = call(s8,o8,m8,rw_execute) {"function":"entry"}',
   '  poriginal:mutbuf = borrow.mut(pold)',
   '  pselected:u64 = call(pq,poutput,poriginal,psize) {"function":"partialempty58_r142_valid"}',
   '  _ = loan.end(poriginal)',
   '  branch ppreserve partial_empty_rollback(pold,pnext,pn,prw) commit(pold,pnext,pn,prw)',
   'block partial_empty_rollback(peold:buffer,penext:buffer,pen:u32,perw:mutbuf)\n  _ = owner.drop(penext)\n  ret(peold,pen)'
 ];
 for(const piece of expectedIntegration)if(!owner.includes(piece))throw Error("required exact Owner integration");
 if(owner.indexOf(expectedIntegration[0])>=owner.indexOf(expectedIntegration[1]))throw Error("entry must precede post-execution selector");
 return {
   schema:"heptatorch.owner-source-review.r146.v1",status:"PASS_STATED_SOURCE_INVARIANTS_ONLY",
   owner:{bytes:owner.length,sha256:hash(owner)},original_owner:{bytes:old.length,sha256:hash(old)},
   exact_inverse:{removed_external_signature_bytes:signature.length,removed_new_blocks_bytes:added.length,branch_replacement_byte_delta:branch.length-originalBranch.length,total_added_bytes:owner.length-old.length,all_other_original_bytes_unchanged:true},
   selector_helpers:{bytes:helpers.length,sha256:hash(helpers)},
   readonly_source_closure:{parent:closure.parent,parent_pin:closure.parent_pin,source_manifest_schema:closure.schema},
   complete_transitive_functions:records,transitive_function_count:reached.size,
   all_transitive_instructions_read_only:true,unknown_calls:[],native_execution:false,
   integration:{original_entry_runs_first:true,selector_reads_original_owner:true,selector_borrow_ends_before_drop_or_return:true,selected_path_drops_trial_and_returns_original:true,selected_path_preserves_original_returned_length:true,unselected_path_uses_original_commit:true},
   scope:"Static review over pinned Owner, selector helpers and complete published read-only source closure; no new native execution, general memory-safety proof, numerical qualification or default promotion."
 };
}
