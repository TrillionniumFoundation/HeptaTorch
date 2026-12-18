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

function joinCompletedDouble3353(inputs,config,custodyParts) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 const enc=s=>Uint8Array.from(unescape(encodeURIComponent(s)),c=>c.charCodeAt(0));
 const pin=s=>({bytes:enc(s).length,sha256:sha256Bytes(enc(s))});
 const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b),project=v=>({bytes:v.bytes,sha256:v.sha256});
 need(same(Object.keys(inputs).sort(),Object.keys(config.inputs).sort()),"complete frozen input population");
 for(const [name,text] of Object.entries(inputs))need(same(pin(text),project(config.inputs[name])),"whole frozen input "+name);
 const obj=name=>JSON.parse(inputs[name]);
 function inverse(codeName,inverseName) {
  const v=obj(inverseName);let text=v.complete_original;
  need(same(pin(text),v.original),"whole original controller bytes");
  for(const e of v.edits){need(text.slice(e.offset,e.offset+e.before.length)===e.before,"exact original derivation offset");text=text.slice(0,e.offset)+e.after+text.slice(e.offset+e.before.length);}
  need(text===inputs[codeName]&&same(pin(text),v.derived),"whole derived controller bytes");
  for(const e of v.edits.slice().reverse()){need(text.slice(e.offset,e.offset+e.after.length)===e.after,"exact whole inverse offset");text=text.slice(0,e.offset)+e.before+text.slice(e.offset+e.after.length);}
  need(text===v.complete_original&&v.whole_original_inverse===true,"whole original inverse");
 }
 inverse("cold/controller.py","cold/controller-inverse.json");
 inverse("native16/controller.py","native16/controller-inverse.json");
 inverse("comparison/original14-compare.py","comparison/whole-original-inverse.json");
 need(obj("cold/controller-inverse.json").all_paired_build_checks_preserved===true,"all original cold predicates preserved");
 need(obj("native16/controller-inverse.json").entire_original_observe_and_lifecycle_assertions_unchanged===true,"all original native observer checks preserved");
 need(obj("comparison/whole-original-inverse.json").whole_numeric_and_lifecycle_block_unchanged_except_observation_path===true,"whole original numeric and lifecycle block preserved");
 function authoritative(prefix,job) {
  const t=obj(prefix+"/authoritative-terminal.json"),out=inputs[prefix+"/complete-controller-stdout.txt"],err=inputs[prefix+"/complete-controller-stderr.txt"];
  need(t.job_id===job&&t.state==="succeeded"&&t.exit_code===0&&t.output_complete&&t.output_durable&&t.terminal_publication_confirmed&&!t.timed_out&&!t.cancelled,"actual durable successful job "+prefix);
  for(const [channel,text]of [["stdout",out],["stderr",err]])need(t.log_bytes[channel].seen===t.log_bytes[channel].stored&&t.log_bytes[channel].stored===pin(text).bytes&&t.log_synced[channel]&&!t.log_truncated[channel]&&t.log_errors[channel]===null,"whole durable stream "+prefix+" "+channel);
  need(err==="","empty actual stderr");
 }
 authoritative("cold","1a287704376-774e-4377");authoritative("native16","1a28773b2f6-774e-43a0");authoritative("comparison","1a28778da91-774e-43dc");authoritative("reference","1a2875d9645-774e-430e");
 function terminal(t,prefix) {
  need(t.started&&t.exit_code===0&&t.stdout_EOF&&t.stderr_EOF&&t.stderr_bytes===0,"original successful process "+prefix);
  for(const k of ["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!t[k]||(Array.isArray(t[k])&&t[k].length===0),"original exact process cleanup "+prefix);
  for(const channel of ["stdout","stderr"])need(same(pin(inputs[prefix+"-"+channel+".txt"]),{bytes:t[channel+"_bytes"],sha256:t[channel+"_sha256"]}),"complete original process stream "+prefix);
 }
 const admission=obj("source/source-admission.json"),sourceInverse=obj("source/whole-parent-inverse.json"),sourceIndex=obj("source-package/source-index.json"),changes=obj("source-package/whole-changes.json");
 need(admission.status==="PASS_COMPLETE_SOURCE_INVERSE"&&admission.functions===3353&&same(admission.source,config.source)&&same(admission.changed,["ranknf64double_inner","ranknf64double_inner_node"])&&admission.added.length===0&&admission.untouched_functions===3351,"exact source admission");
 for(const k of ["complete_parent_inverse","all3351_other_function_bodies_unchanged","all3353_function_SSA_checked","whole_call_arities_and_DAG_checked","all_inputs_unchanged","all_other_dtype_geometry_Saved_lifetime_incoming_census_conditions_preserved","original_dtype4_admission_preserved","dtype0_now_admitted","no_F64_compute_then_final_cast_added","no_expected_tensor_words_embedded"])need(admission[k]===true,"original source predicate "+k);
 need(admission.actual_source_highest_SSA_slot<=admission.original_native_highest_SSA_slot_limit&&admission.original_native_highest_SSA_slot_limit===2047,"original SSA ceiling");
 need(same(pin(inputs["source-package/source-index.json"]),admission.source_index)&&same(sourceIndex,admission.source_inputs),"whole exact source index");
 for(const[name,wanted]of Object.entries(sourceIndex.files))need(same(pin(inputs["source-package/"+name]),wanted),"complete source package "+name);
 need(same(sourceInverse.replacements,changes)&&same(sourceInverse.parent,sourceInverse.restored_parent)&&same(sourceInverse.parent,admission.parent)&&same(sourceInverse.source,config.source)&&sourceInverse.complete_parent_inverse===true&&sourceInverse.added.length===0&&same(pin(inputs["source/whole-parent-inverse.json"]),admission.whole_parent_inverse),"whole original executed parent inverse");
 let delta="";
 for(const name of admission.changed){const row=changes[name],e=row.edit;need(same(pin(row.original),row.original_identity)&&same(pin(row.replacement),row.replacement_identity),"complete changed function bytes");need(e.count===1&&row.original.split(e.before).length===2&&row.original.replace(e.before,e.after)===row.replacement&&row.replacement.replace(e.after,e.before)===row.original,"only dtype predicate changed");delta+=row.replacement;}
 need(same(pin(delta),admission.whole_delta)&&Object.keys(obj("source-package/unchanged-math-path.json")).length===21&&same(pin(inputs["source-package/unchanged-math-path.json"]),admission.selected21_typed_math_allocator_layout_bodies_unchanged),"entire unchanged typed math basis");
 const cold=obj("cold/report.json");
 need(cold.status==="PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY"&&cold.all_inputs_unchanged&&cold.complete_products_identical&&cold.functions===3353&&same(cold.source,config.source)&&same(cold.native,config.native),"complete original paired cold result");
 need(same(Object.keys(cold.builds).sort(),["native-first","native-second"])&&same(cold.builds["native-first"].products,cold.builds["native-second"].products),"whole paired product equality");
 need(same(cold.processes.map(p=>p.phase),["compose","partition","native-first","native-second"]),"all original cold phases");
 for(const phase of cold.processes){const t=phase.terminal;need(t.started&&t.exit_code===0&&t.stdout_EOF&&t.stderr_EOF&&t.stderr_bytes===0&&!t.timed_out&&!t.execution_error&&!t.forced_cleanup&&t.cleanup_errors.length===0&&t.terminated_process_groups.length===0&&t.running_descendants_after_cleanup.length===0,"whole original cold process completion");}
 for(const name of ["native-first","native-second"]){const b=obj("cold/"+name+"-build.json"),row=cold.builds[name];need(same(pin(inputs["cold/"+name+"-build.json"]),row.build)&&b.status==="PASS_NATIVE_BUILD_ONLY"&&b.functions===b.complete_core_bodies_matched&&b.functions===3353&&b.units.length===b.units_planned&&b.units_planned===row.units&&row.units===29&&Object.keys(row.products).length===94&&b.all_inputs_unchanged&&!b.objects_reused&&b.link_exit===0,"complete actual independent build");need(b.native_sha256===config.native.sha256&&b.native_bytes===config.native.bytes&&b.source_sha256===config.source.sha256&&same(row.native,config.native)&&same(project(row.products["runtime.hepta"]),config.source)&&same(project(row.products.heptatorch),config.native),"entire actual source and ELF identity");need(b.processes.length===30&&b.processes.every(p=>p.started&&p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.stderr_bytes===0),"all original29 compile processes and link");}
 const ns=obj("native16/actual-observation-summary.json"),native=obj("native16/complete-actual-observation.json");
 need(same(ns.identity,{functions:3353,native:config.native,source:config.source})&&same(pin(inputs["native16/complete-actual-observation.json"]),ns.observation_report)&&same(native.source,config.source)&&same(native.native,config.native),"whole actual native observation identity");
 need(native.status===ns.status&&ns.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&native.cases===16&&ns.cases===16&&native.rows.length===16&&native.observation_failed.length===0&&native.functionality_incomplete.length===0&&ns.observation_failed.length===0&&ns.functionality_incomplete.length===0&&native.frames===ns.frames&&ns.frames===1220&&native.complete_Owner_endpoints===ns.complete_Owner_endpoints&&ns.complete_Owner_endpoints===2440,"whole exact native16 observations");
 need(same(native.inputs,config.native_index)&&Object.keys(config.native_index).length===38&&ns.original31_basis_bytes_unchanged&&ns.source_observer_bytes_unchanged,"entire frozen38 native observer");
 need(same(ns.actual_process,obj("native16/actual-process-terminal.json")),"same entire native terminal");terminal(ns.actual_process,"native16/actual-process");
 const cmp=obj("comparison/report.json"),driver=obj("comparison/driver-report.json");
 need(cmp.status==="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY"&&cmp.cases===16&&cmp.tensor_snapshots===260&&cmp.field_comparisons===3640&&cmp.differences.length===0&&cmp.rows.length===16&&cmp.rows.every(r=>r.forward_and_backward_completed&&r.differing_fields===0)&&cmp.comparisons.every(r=>r.equal),"all original14 executed comparisons");
 need(cmp.original_numeric_and_lifecycle_comparator_block_unchanged&&cmp.fixed_reference_not_reexecuted&&cmp.numerically_qualified===false&&cmp.full_cold_and_custody_join_completed===false,"unchanged conservative original comparator");
 need(cmp.comparisons.reduce((s,r)=>s+r.fields,0)===3640&&cmp.comparisons.filter(r=>r.tensor).length===260&&cmp.comparisons.every(r=>r.tensor?r.fields===14:r.fields===0),"complete original14 comparison population");
 need(driver.status==="PASS_ORIGINAL14_AND_NATIVE_TRANSPORT_ONLY"&&driver.whole_original_comparator_inverse&&same(driver.comparison_report,pin(inputs["comparison/report.json"]))&&same(driver.terminal,obj("comparison/actual-process-terminal.json")),"complete actual unchanged comparator execution");terminal(driver.terminal,"comparison/actual-process");
 const ref=obj("reference/complete-native-reference.json"),outer=obj("reference/outer-report.json"),fixed=obj("reference/original-coordinator-report.json"),eleven=obj("reference/original-eleven-report.json"),rankn=obj("reference/original-rankn16-report.json"),refPin=pin(inputs["reference/complete-native-reference.json"]);
 need(outer.status==="PASS_COMPLETE_FIXED_TORCH_DOUBLE16_AND_CUSTODY"&&outer.all_inputs_unchanged&&outer.cases===16&&same(outer.original_report,pin(inputs["reference/original-coordinator-report.json"]))&&same(outer.reference,refPin)&&same(outer.actual_process,obj("reference/original-coordinator-terminal.json")),"whole actual original fixed coordinator");terminal(outer.actual_process,"reference/actual-coordinator");
 need(fixed.status==="PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY"&&fixed.Torch_executed&&fixed.all_inputs_unchanged&&fixed.entire_before_after_custody_equal&&fixed.lock_released_before_join&&fixed.actual_Torch_shape_or_dtype_exceptions===0&&same(fixed.process,obj("reference/actual-Torch-terminal.json")),"whole original fixed process and custody result");terminal(fixed.process,"reference/actual-Torch");
 need(same(fixed.actual_eleven_report,pin(inputs["reference/original-eleven-report.json"]))&&eleven.status==="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"&&eleven.all_complete_source_inputs_unchanged&&Object.keys(eleven.oracle_provenance.checks).length===11&&Object.values(eleven.oracle_provenance.checks).every(v=>v===true)&&eleven.oracle_provenance.status==="PASS","all original eleven predicates");
 need(same(fixed.actual_rankn16_report,pin(inputs["reference/original-rankn16-report.json"]))&&same(fixed.actual_native_reference,refPin)&&same(rankn.native_reference,refPin)&&refPin.bytes===523727&&refPin.sha256==="b66dd998db307f80f15f3734759de0f0419bb525c82c2f75258a1b22d2934d1d","whole original fixed reference bytes");
 need(ref.status==="PASS"&&ref.cases===16&&ref.rows.length===16&&ref.failed.length===0&&ref.actual_PyTorch_reference_executed&&ref.original_eleven_observe_unchanged&&rankn.all_inputs_unchanged&&rankn.observed_successes===16&&rankn.observed_exceptions===0&&rankn.rng_unchanged&&rankn.rng_before_hex===rankn.rng_after_hex&&!rankn.host_expected_numeric_values_computed,"complete independently observed original reference");
 need(same(rankn.actual_process,ref.actual_process)&&rankn.actual_process.pid===fixed.process.pid&&eleven.actual_process.pid===fixed.process.pid&&same(eleven.actual_process.argv,fixed.process.argv)&&same(rankn.actual_process.argv,fixed.process.argv),"same actual reference process");
 for(const[name,wanted]of Object.entries(config.reference_index))need(same(pin(inputs["fixed-source/"+name]),wanted),"all30 fixed source bytes "+name);
 need(Object.keys(config.reference_index).length===30&&same(fixed.source_manifest,pin(inputs["fixed-source/source-index.json"]))&&same(outer.source_index,fixed.source_manifest),"whole original fixed source manifest");
 const cases=obj("fixed-source/cases.json").cases,casePin=pin(inputs["fixed-source/cases.json"]),names=cases.map(c=>c.name);
 need(cases.length===16&&same(casePin,native.plan)&&same(casePin,ref.case_source)&&same(casePin,rankn.case_source)&&same(names,native.rows.map(r=>r.name))&&same(names,ref.rows.map(r=>r.name))&&same(names,cmp.rows.map(r=>r.name))&&same(names,rankn.row_names),"whole exact same-case population");
 const nativePath="/data/heptatorch-native-gap-r6-double3353-native16-r147-v1/native-f32-double16/actual/report.json",refPath="/data/heptatorch-native-gap-r6-double16-fixed-reference-r146-v1/actual/actual-provenance/native-reference.json";
 need(same(cmp.inputs[nativePath],pin(inputs["native16/complete-actual-observation.json"]))&&same(cmp.inputs[refPath],refPin),"original exact comparator bound to both whole observations");
 const recovery=obj("reference/complete-custody-reconstruction.json"),custody=obj("reference/complete-private-custody.json"),custodyPin=pin(inputs["reference/complete-private-custody.json"]),portable=obj("reference/complete-custody-portable-manifest.json");
 need(recovery.status==="PASS_ALL214_AND_COMPLETE_ACTUAL_CUSTODY_COMPARISONS"&&recovery.all_archive_files_verified===214&&recovery.actual_custody_file_count===6&&recovery.original_before_after_all_bytes_identical&&recovery.original_before_after_all_entries_identical,"original entire custody reconstruction");
 const recovered=verifyRecoveredCustody(custodyParts,recovery);need(recovered.text===inputs["reference/complete-private-custody.json"],"all reconstructed original custody bytes");
 need(same(custodyPin,{bytes:12636109,sha256:"0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"})&&same(custodyPin,project(recovery.original_complete_custody))&&same(custodyPin,project(portable.original_custody))&&same(custodyPin,project(fixed.before))&&same(custodyPin,project(fixed.after)),"whole original and actual custody identity");
 need(custody.status==="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX"&&custody.files===fixed.private_files&&fixed.private_files===recovery.original_private_files&&custody.files===17467&&custody.official_members===fixed.official_members&&fixed.official_members===recovery.original_official_members&&custody.official_members===12567,"complete original custody census");
 for(const phase of ["before","after"]){const path="/data/heptatorch-native-gap-r6-double16-fixed-reference-r146-v1/actual/complete-private-"+phase+".json",rows=recovery.actual_custody_comparisons.filter(r=>r.path===path);need(rows.length===1&&rows[0].all_bytes_identical&&rows[0].all_entries_identical&&same(project(rows[0].pin),custodyPin)&&same(rows[0].compared_json,recovery.complete_parsed_comparison_counts),"whole actual double16 custody bytes and every entry");}
 need(config.unobserved_remote_join.evidence_used===false&&config.unobserved_remote_join.replayed===false,"unknown441a never consumed");
 return {schema:"heptatorch.double3353.completed-original-evidence-scope-join.r147.v1",status:"PASS_SCOPED_DOUBLE16_ORIGINAL_SOURCE_COLD_NUMERICS_LIFECYCLE_AND_CUSTODY",scope:config.scope,source:config.source,native:config.native,functions:3353,cases:16,tensor_snapshots:260,field_comparisons:3640,differences:[],frames:1220,complete_Owner_endpoints:2440,paired_cold_units:29,paired_cold_products:94,source_replacement_functions:admission.changed,all3351_other_functions_unchanged:true,all21_typed_math_bodies_unchanged:true,whole_original_source_inverse_executed:true,whole_original_cold_controller_inverse:true,whole_original_native_controller_inverse:true,whole_original14_and_lifecycle_comparator_inverse:true,original_integer_lossless_Python_comparator_used:true,native_observer_files:38,reference_observer_files:30,full_native_observation:pin(inputs["native16/complete-actual-observation.json"]),full_fixed_reference:refPin,full_private_custody:custodyPin,complete_custody_counts:recovery.complete_parsed_comparison_counts,private_files:17467,official_members:12567,all11_original_reference_predicates:eleven.oracle_provenance.checks,all_original_actual_custody_bytes_and_entries_verified:true,frozen_input_count:Object.keys(inputs).length,all_complete_input_bytes_verified:true,new_native_execution:false,new_reference_execution:false,new_private_installation_scan:false,original_comparator_flags_unchanged:true,scoped_numerically_qualified:true,global_runtime_qualified:false,default_runtime_changed:false,global_accepted_counters_changed:false,full_pytorch_rewrite_complete:false,unobserved_remote_join:config.unobserved_remote_join};
}
