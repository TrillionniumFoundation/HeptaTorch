function(factory,originalZlib,expectedDecoded,expectedSHA256,hash){
 const c=factory(),need=c.need,results=[];
 function equal(a,b){return a.length===b.length&&a.every((x,i)=>x===b[i]);}
 function u32(v){return[v&255,v>>>8&255,v>>>16&255,v>>>24&255];}
 function gzip(raw,deflate,optional=false){let h=[31,139,8,optional?30:0,0,0,0,0,0,255];if(optional){h.push(3,0,1,2,3,110,97,109,101,0,110,111,116,101,0);const crc=c.crc32(Uint8Array.from(h));h.push(crc&255,crc>>>8&255);}return Uint8Array.from([...h,...deflate,...u32(c.crc32(raw)),...u32(raw.length)]);}
 function stored(raw){need(raw.length<=65535,"fixture size");const n=raw.length;return Uint8Array.from([1,n&255,n>>>8,(n^65535)&255,(n^65535)>>>8,...raw]);}
 function valid(name,raw,deflate,optional=false){const z=gzip(raw,deflate,optional),out=c.gunzip(z,raw.length);need(equal(out,raw),"valid fixture "+name);results.push({name,status:"PASS",gzip:hash(z),decoded:hash(out)});return z;}
 function reject(name,z,n,fn=c.gunzip){let error=null;try{fn(z,n);}catch(e){error=String(e.message||e);}need(error!==null,"must reject "+name);results.push({name,status:"REJECTED",error});}
 need(c.crc32(c.bytes("123456789"))===0xcbf43926&&c.crc32(new Uint8Array())===0,"independent known CRC32 vectors");
 const empty=valid("empty fixed Huffman",new Uint8Array(),Uint8Array.from([3,0]));
 valid("hello fixed Huffman",c.bytes("hello"),Uint8Array.from([203,72,205,201,201,7,0]));
 const abc=c.bytes("123456789"),base=valid("known CRC stored block",abc,stored(abc));
 const utf=c.bytes("HeptaTorch 源恢复");valid("UTF8 stored block",utf,stored(utf));
 const all=Uint8Array.from({length:256},(_,i)=>i);valid("all256 byte values",all,stored(all));
 const optional=valid("all optional gzip headers",abc,stored(abc),true);
 let x=base.slice();x[x.length-8]^=1;reject("CRC32 byte",x,abc.length);
 x=base.slice();x[x.length-4]^=1;reject("ISIZE byte",x,abc.length);
 x=base.slice();x[3]|=32;reject("reserved flags",x,abc.length);
 x=base.slice();x[2]=7;reject("wrong compression method",x,abc.length);
 x=base.slice();x[3]|=4;x[10]=255;x[11]=255;reject("truncated FEXTRA",x,abc.length);
 x=optional.slice();x[24]^=1;reject("comment terminator mutation with FHCRC",x,abc.length);
 x=optional.slice();x[25]^=1;reject("exact FHCRC low byte",x,abc.length);
 x=Uint8Array.from([31,139,8,8,0,0,0,0,0,255,255,255,255,255,...u32(0),...u32(0)]);reject("unterminated FNAME",x,0);
 reject("truncated trailer",base.slice(0,-1),abc.length);
 x=new Uint8Array(base.length+1);x.set(base.subarray(0,base.length-8));x[base.length-8]=0;x.set(base.subarray(base.length-8),base.length-7);reject("extra DEFLATE byte",x,abc.length);
 x=Uint8Array.from([...empty,...empty]);reject("concatenated members",x,0);
 x=base.slice();x[13]^=1;reject("stored NLEN mismatch",x,abc.length);
 reject("wrong expected decoded length",base,abc.length+1);
 reject("noninteger expected decoded cap",base,1.5);
 reject("oversize decoded cap",base,536870913);
 reject("negative decoded cap",base,-1);
 const decoded=c.inflate(originalZlib,expectedDecoded);need(hash(decoded).sha256===expectedSHA256,"whole original zlib decoded identity");
 const n=originalZlib.length-6,header=Uint8Array.from([31,139,8,0,0,0,0,0,0,255]),large=new Uint8Array(n+18);large.set(header);large.set(originalZlib.subarray(2,originalZlib.length-4),10);large.set(u32(c.crc32(decoded)),10+n);large.set(u32(decoded.length),14+n);
 const back=c.gunzip(large,expectedDecoded);need(equal(back,decoded)&&hash(back).sha256===expectedSHA256,"complete actual DEFLATE rewrap inverse");
 results.push({name:"complete original r54 zlib payload rewrapped as a synthetic single-member gzip",status:"PASS",original_zlib:hash(originalZlib),synthetic_gzip:hash(large),decoded:hash(back),historical_gzip_archive_claimed:false});
 x=originalZlib.slice();x[x.length-1]^=1;reject("original zlib Adler32 still enforced",x,expectedDecoded,c.inflate);
 return{schema:"heptatorch.strict-single-gzip-zlib.actual-pure-V8-controls.v1",status:"PASS",surface:"functions V8",results,valid_cases:results.filter(x=>x.status==="PASS").length,rejected_cases:results.filter(x=>x.status==="REJECTED").length,original_zlib_deflate_core_unchanged:true,Python_resource_gate_executed:false,native_executed:false,SOURCE_executed:false};
}
