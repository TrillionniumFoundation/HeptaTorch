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

function recoverCompleteNative(chunks,transport) {
 if(chunks.length!==2)throw Error("whole exact two-chunk population");
 if(sha256Bytes(asciiBytes("abc"))!=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")throw Error("fixed SHA256 vector");
 const compressed=new Uint8Array(transport.gzip.bytes);let offset=0;
 for(const chunk of chunks) {
  if(chunk.offset!==offset||chunk.size!==transport.gzip.bytes||chunk.path!==transport.gzip_path||chunk.version!==chunks[0].version)throw Error("complete fixed-version chunk sequence");
  const bytes=base64Bytes(chunk.data_base64);
  if(sha256Bytes(bytes)!==chunk.chunk_sha256||offset+bytes.length!==chunk.next_offset)throw Error("whole chunk bytes");
  compressed.set(bytes,offset);offset=chunk.next_offset;
  if(chunk.eof!==(offset===compressed.length))throw Error("exact EOF");
 }
 if(offset!==compressed.length||sha256Bytes(compressed)!==transport.gzip.sha256)throw Error("whole gzip bytes");
 const original=inflateBoundGzip(compressed,transport.original.bytes);
 if(sha256Bytes(original)!==transport.original.sha256)throw Error("whole original bytes");
 const text=bytesAscii(original),doc=JSON.parse(text);
 if(doc.cases!==16||doc.status!=="PASS_COMPLETE_OBSERVATION_ONLY"||doc.rows.length!==16||doc.observation_failed.length||doc.functionality_incomplete.length)throw Error("whole original actual16 population");
 return {text,report:{schema:"heptatorch.double3353.native-full-readback.r147.v1",status:"PASS_COMPLETE_NATIVE_BYTES_GZIP_CRC_AND_SHA256",native_original:transport.original,compressed:transport.gzip,version:chunks[0].version,chunks:chunks.map(c=>({offset:c.offset,next_offset:c.next_offset,chunk_sha256:c.chunk_sha256,eof:c.eof})),original_row_count:doc.rows.length,original_names:doc.rows.map(r=>r.name),decoder_basis_blob:"96e1377a50846114fab457a2625a89f8000060b9",new_native_execution:false,new_reference_execution:false}};
}
