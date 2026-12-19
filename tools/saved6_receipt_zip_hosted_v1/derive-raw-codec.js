function deriveReceiptZipRawCodec(parent,U) {
 const want={bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"},got=U.identity(parent);
 if(got.bytes!==want.bytes||got.sha256!==want.sha256)throw Error("whole original codec pin");
 const start=parent.indexOf("function inflateZlib("),end=parent.indexOf("function ascii(",start);
 if(start<0||end<0)throw Error("whole original inflater");
 const original=parent.slice(start,end);let raw=original;const ledger=[];
 function edit(before,after,label){
  const at=raw.indexOf(before);if(at<0||raw.lastIndexOf(before)!==at||raw.includes(after))throw Error("exact unique raw edit "+label);
  const previous=raw,current=raw.slice(0,at)+after+raw.slice(at+before.length);
  if(current.split(after).join(before)!==previous||current.slice(0,at)+before+current.slice(at+after.length)!==previous)throw Error("whole raw inverse "+label);
  ledger.push({label,at,before,after,before_source:U.identity(previous),after_source:U.identity(current)});raw=current;
 }
 edit("function inflateZlib(input,expected){","function inflateRawDeflate(input,expected){","independent raw entry name");
 edit(' if(!(input instanceof Uint8Array)||input.length<6||!Number.isInteger(expected)||expected<0||expected>268435456)throw Error("bounded input");',
 ' if(!(input instanceof Uint8Array)||input.length<1||input.length>268435455||!Number.isInteger(expected)||expected<0||expected>268435456)throw Error("bounded raw input");',
 "raw framing and inherited output capacity with safe signed-bit index");
 edit(' if((input[0]&15)!==8||(input[0]>>4)>7||((input[0]<<8)|input[1])%31||(input[1]&32))throw Error("zlib header");\n let bit=16,pos=0;const end=(input.length-4)*8,out=new Uint8Array(expected);',
 ' let bit=0,pos=0;const end=input.length*8,out=new Uint8Array(expected);',"raw interval has no wrapper bytes");
 edit(' if(pos!==expected||Math.ceil(bit/8)!==input.length-4)throw Error("whole deflate extent");',
 ' if(pos!==expected||Math.ceil(bit/8)!==input.length)throw Error("whole raw deflate extent");',"exact raw final-block EOF and output length");
 edit(' let a=1,b=0;for(const value of out){a=(a+value)%65521;b=(b+a)%65521;}\n const checksum=((b<<16)|a)>>>0,at=input.length-4,wanted=((input[at]<<24)|(input[at+1]<<16)|(input[at+2]<<8)|input[at+3])>>>0;\n if(checksum!==wanted)throw Error("Adler32");\n return out;',
 ' return {bytes:out,consumed_bits:bit,consumed_bytes:Math.ceil(bit/8)};',
 "outer ZIP owns CRC32; expose actual raw terminal bit interval");
 let inverse=raw;for(let i=ledger.length-1;i>=0;i--)inverse=inverse.split(ledger[i].after).join(ledger[i].before);
 if(inverse!==original)throw Error("whole original inflater inverse");
 const crc='function crc32(bytes) {\n if(!(bytes instanceof Uint8Array))throw Error("CRC32 exact byte array");\n let table=crc32.table;\n if(!table){table=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let k=0;k<8;k++)c=(c&1)?(0xedb88320^(c>>>1)):(c>>>1);table[i]=c>>>0;}crc32.table=table;}\n let c=0xffffffff;for(let i=0;i<bytes.length;i++)c=table[(c^bytes[i])&255]^(c>>>8);return(c^0xffffffff)>>>0;\n}\n';
 const code='function createReceiptZipCodec(){\n"use strict";\nconst original=(function(){\n'+parent+'\n})();\n'+raw+crc+'\nreturn Object.freeze({decodeBase64:original.decodeBase64,inflateZlib:original.inflateZlib,ascii:original.ascii,inflateRawDeflate,crc32});\n}\n';
 if(!code.includes(parent)||!code.includes(raw))throw Error("complete source inclusion");
 return{schema:"heptatorch.saved6-receipt-zip.raw-deflate-derivation.v1",complete_original_codec:parent,complete_original_inflater:original,complete_raw_inflater:raw,complete_crc32:crc,complete_current_codec:code,complete_edits:ledger,whole_original_codec_preserved:true,whole_original_inflater_inverse:true,original_pin:want,current_pin:U.identity(code),source_only:true,actual_ZIP_received:false};
}