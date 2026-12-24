/* Bounded complete gzip/DEFLATE and base64 decoder; pure ECMAScript, no host codecs. */
function createOwnerGzipDecoder() {
  function need(ok, message) { if (!ok) throw Error("whole Owner gzip: " + message); }
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  function base64Encode(bytes) {
    need(bytes instanceof Uint8Array, "byte array for base64");
    const out=[];
    for(let i=0;i<bytes.length;i+=3){
      const n=(bytes[i]<<16)|((bytes[i+1]||0)<<8)|(bytes[i+2]||0);
      out.push(alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]
        +(i+1<bytes.length?alphabet[(n>>>6)&63]:"=")+(i+2<bytes.length?alphabet[n&63]:"="));
    }
    return out.join("");
  }
  function base64Decode(value) {
    need(typeof value==="string"&&value.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(value),
      "complete canonical base64 syntax");
    const pad=value.endsWith("==")?2:value.endsWith("=")?1:0;
    const out=new Uint8Array(value.length/4*3-pad); let at=0;
    for(let i=0;i<value.length;i+=4){
      const a=alphabet.indexOf(value[i]),b=alphabet.indexOf(value[i+1]);
      const c=value[i+2]==="="?0:alphabet.indexOf(value[i+2]),d=value[i+3]==="="?0:alphabet.indexOf(value[i+3]);
      const n=(a<<18)|(b<<12)|(c<<6)|d;
      if(at<out.length)out[at++]=(n>>>16)&255;
      if(at<out.length)out[at++]=(n>>>8)&255;
      if(at<out.length)out[at++]=n&255;
    }
    need(base64Encode(out)===value,"canonical base64 pad bits"); return out;
  }
  const crcTable=new Uint32Array(256);
  for(let i=0;i<256;i++){let c=i;for(let b=0;b<8;b++)c=(c&1)?0xedb88320^(c>>>1):c>>>1;crcTable[i]=c>>>0;}
  function crc32(bytes) {let c=0xffffffff;for(const v of bytes)c=crcTable[(c^v)&255]^(c>>>8);return (c^0xffffffff)>>>0;}
  function le32(bytes, at) {need(Number.isInteger(at)&&at>=0&&at+4<=bytes.length,"whole little-endian32 field");
    return (bytes[at]|(bytes[at+1]<<8)|(bytes[at+2]<<16)|(bytes[at+3]<<24))>>>0;}
  function u64(bytes, at) {need(Number.isInteger(at)&&at>=0&&at+8<=bytes.length,"whole little-endian64 field");
    let value=0n;for(let i=7;i>=0;i--)value=(value<<8n)|BigInt(bytes[at+i]);return value;}
  function huffman(lengths, limit, kind) {
    need(Array.isArray(lengths)&&lengths.every(n=>Number.isInteger(n)&&n>=0&&n<=limit),"bounded "+kind+" code lengths");
    const counts=new Array(limit+1).fill(0);
    for(const n of lengths)if(n)counts[n]++;
    const symbols=counts.reduce((a,b)=>a+b,0),max=Math.max(0,...lengths);
    let left=1;
    for(let n=1;n<=limit;n++){left=2*left-counts[n];need(left>=0,"not oversubscribed "+kind+" Huffman tree");}
    if(!symbols){need(kind==="distance","only distance table may be unused");return {tables:[],max:0,counts,lengths};}
    need(left===0||(kind!=="code-length"&&symbols===1&&max===1),"complete or one-symbol "+kind+" Huffman tree");
    const next=new Array(limit+1).fill(0),tables=Array.from({length:limit+1},()=>new Map());let code=0;
    for(let n=1;n<=limit;n++){code=(code+counts[n-1])<<1;next[n]=code;}
    for(let symbol=0;symbol<lengths.length;symbol++){const n=lengths[symbol];if(n)tables[n].set(next[n]++,symbol);}
    return {tables,max,counts,lengths};
  }
  function gunzip(bytes, expectedBytes) {
    need(bytes instanceof Uint8Array&&bytes.length>=18,"complete single gzip member");
    need(Number.isSafeInteger(expectedBytes)&&expectedBytes>=0&&expectedBytes<=64*1024*1024,"explicit finite output bound");
    need(bytes[0]===31&&bytes[1]===139&&bytes[2]===8,"gzip magic and DEFLATE method");
    const flags=bytes[3];need((flags&224)===0,"no reserved gzip flags");
    let start=10;const trailer=bytes.length-8;
    function headerByte(){need(start<trailer,"whole optional gzip header");return bytes[start++];}
    if(flags&4){const n=headerByte()|(headerByte()<<8);need(start+n<=trailer,"whole gzip extra bytes");start+=n;}
    if(flags&8)while(headerByte()!==0){}
    if(flags&16)while(headerByte()!==0){}
    let headerCrc=null;
    if(flags&2){const before=start;headerCrc=headerByte()|(headerByte()<<8);need((crc32(bytes.subarray(0,before))&65535)===headerCrc,"gzip header CRC16");}
    need(start<trailer,"nonempty complete DEFLATE member");
    let bit=start*8,outAt=0;const out=new Uint8Array(expectedBytes),blocks=[];
    function bits(n){need(Number.isInteger(n)&&n>=0&&n<=16&&bit+n<=trailer*8,"complete bounded bit field");
      let v=0;for(let i=0;i<n;i++,bit++)v|=((bytes[bit>>>3]>>>(bit&7))&1)<<i;return v;}
    function decode(tree){let code=0;for(let n=1;n<=tree.max;n++){code=(code<<1)|bits(1);const value=tree.tables[n].get(code);if(value!==undefined)return value;}
      throw Error("whole Owner gzip: invalid complete Huffman code");}
    const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
    const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
    const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
    const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
    let final=0;
    do {
      const begin=bit,outputStart=outAt;final=bits(1);const type=bits(2);let literals=0,copies=0,maxDistance=0,trees=null;
      need(type!==3,"reserved DEFLATE block type");
      if(type===0){
        bit=Math.ceil(bit/8)*8;const length=bits(16),complement=bits(16);
        need((length^complement)===65535,"stored-block LEN/NLEN");
        need(outAt+length<=out.length&&bit+length*8<=trailer*8,"complete stored bytes fit exact output");
        for(let i=0;i<length;i++)out[outAt++]=bits(8);literals=length;
      } else {
        let ll,dd;
        if(type===1){
          ll=Array.from({length:288},(_,i)=>i<=143?8:i<=255?9:i<=279?7:8);
          dd=new Array(32).fill(5);
        } else {
          const hlit=bits(5)+257,hdist=bits(5)+1,hclen=bits(4)+4;
          need(hlit<=286&&hdist<=32,"bounded dynamic alphabet");
          const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);
          for(let i=0;i<hclen;i++)cl[order[i]]=bits(3);
          const ct=huffman(cl,7,"code-length"),all=[];
          while(all.length<hlit+hdist){
            const symbol=decode(ct);
            if(symbol<=15)all.push(symbol);
            else {
              let value=0,count;
              if(symbol===16){need(all.length>0,"repeat requires a previous code length");value=all[all.length-1];count=bits(2)+3;}
              else if(symbol===17)count=bits(3)+3;
              else {need(symbol===18,"valid repeat symbol");count=bits(7)+11;}
              need(all.length+count<=hlit+hdist,"repeat stays inside complete dynamic alphabet");
              for(let i=0;i<count;i++)all.push(value);
            }
          }
          ll=all.slice(0,hlit);dd=all.slice(hlit);
          trees={literal_length_code_lengths:ll,distance_code_lengths:dd,code_length_code_lengths:cl};
        }
        need(ll[256]>0,"mandatory end-of-block code");
        const lt=huffman(ll,15,"literal-length"),dt=huffman(dd,15,"distance");
        while(true){
          const symbol=decode(lt);
          if(symbol<256){need(outAt<out.length,"literal within fixed output");out[outAt++]=symbol;literals++;}
          else if(symbol===256)break;
          else {
            need(symbol>=257&&symbol<=285,"no reserved length symbols");
            const index=symbol-257,length=lb[index]+bits(le[index]),dcode=decode(dt);
            need(dcode<=29,"no reserved distance symbols");
            const distance=db[dcode]+bits(de[dcode]);
            need(distance>0&&distance<=32768&&distance<=outAt&&outAt+length<=out.length,"valid backward match inside fixed output");
            for(let i=0;i<length;i++){out[outAt]=out[outAt-distance];outAt++;}
            copies++;maxDistance=Math.max(maxDistance,distance);
          }
        }
      }
      blocks.push({type,final:!!final,compressed_bit_start:begin,compressed_bit_end:bit,
        output_start:outputStart,output_end:outAt,literals,copies,maximum_distance:maxDistance,dynamic_trees:trees});
    } while(!final);
    need(Math.ceil(bit/8)===trailer,"exact member extent with no trailing or concatenated bytes");
    need(outAt===expectedBytes,"complete exact declared output bytes");
    const expectedCrc=le32(bytes,trailer),actualCrc=crc32(out),isize=le32(bytes,trailer+4);
    need(actualCrc===expectedCrc,"whole uncompressed CRC32");
    need((outAt>>>0)===isize,"whole gzip ISIZE");
    return {bytes:out,report:{flags,mtime:le32(bytes,4),extra_flags:bytes[8],os:bytes[9],header_bytes:start,header_crc16:headerCrc,
      compressed_deflate_bytes:trailer-start,member_bytes:bytes.length,output_bytes:outAt,trailer_offset:trailer,
      crc32:actualCrc.toString(16).padStart(8,"0"),isize,unused_last_byte_bits:trailer*8-bit,blocks}};
  }
  return {base64Encode,base64Decode,crc32,gunzip,u64,le32};
}
