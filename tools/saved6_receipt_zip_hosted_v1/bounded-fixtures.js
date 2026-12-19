function createBoundedReceiptZipFixtures(UTF8) {
 const concat=parts=>{const n=parts.reduce((a,b)=>a+b.length,0),out=new Uint8Array(n);let at=0;for(const p of parts){out.set(p,at);at+=p.length;}return out;};
 const le=(n,width)=>{if(!Number.isSafeInteger(n)||n<0)throw Error("fixture integer");const a=new Uint8Array(width);for(let i=0;i<width;i++){a[i]=n%256;n=Math.floor(n/256);}if(n)throw Error("fixture width");return a;};
 const crc=bytes=>{let c=0xffffffff;for(const byte of bytes){c^=byte;for(let j=0;j<8;j++)c=(c&1)?(c>>>1)^0xedb88320:c>>>1;}return(c^0xffffffff)>>>0;};
 function rawStored(bytes){if(bytes.length>1024)throw Error("bounded fixture");return concat([Uint8Array.of(1),le(bytes.length,2),le(65535-bytes.length,2),bytes]);}
 function rawFixed(bytes,repeatA){
  const bits=[];const write=(v,n)=>{for(let i=0;i<n;i++)bits.push((v>>i)&1);};
  const symbol=n=>{const width=n<144?8:n<256?9:n<280?7:8,code=n<144?n+48:n<256?n+256:n<280?n-256:n-88;for(let i=width-1;i>=0;i--)write((code>>i)&1,1);};
  write(1,1);write(1,2);
  if(repeatA){if(UTF8.decode(bytes)!=="AAAAAAAAA")throw Error("one bounded overlap fixture");symbol(65);symbol(262);write(0,5);}
  else for(const b of bytes)symbol(b);
  symbol(256);const out=new Uint8Array(Math.ceil(bits.length/8));bits.forEach((b,i)=>{out[i>>3]|=b<<(i&7);});return out;
 }
 function zlib(raw,bytes){let a=1,b=0;for(const c of bytes){a=(a+c)%65521;b=(b+a)%65521;}const sum=((b<<16)|a)>>>0;return concat([Uint8Array.of(0x78,0x01),raw,Uint8Array.of(sum>>>24,(sum>>>16)&255,(sum>>>8)&255,sum&255)]);}
 function make(entries,options={}){
  if(entries.length>8)throw Error("bounded fixture population");const local=[],records=[];let offset=0;
  for(const e of entries){
   const name=UTF8.encode(e.name),body=UTF8.encode(e.text),method=e.method??0,flags=(e.utf8?2048:0)|(e.descriptor?8:0),wide=!!e.zip64,version=wide?45:method===8||e.descriptor?20:10;
   if(body.length>1024||name.length>128)throw Error("bounded fixture extent");
   const compressed=method===0?body:e.stored?rawStored(body):rawFixed(body,e.repeatA),checksum=crc(body);
   const lex=wide?concat([le(1,2),le(16,2),le(e.descriptor?0:body.length,8),le(e.descriptor?0:compressed.length,8)]):new Uint8Array();
   const lh=concat([le(0x04034b50,4),le(version,2),le(flags,2),le(method,2),le(0,2),le(0,2),le(e.descriptor?0:checksum,4),le(wide?4294967295:e.descriptor?0:compressed.length,4),le(wide?4294967295:e.descriptor?0:body.length,4),le(name.length,2),le(lex.length,2),name,lex]);
   const dd=e.descriptor?concat([...(e.signed?[le(0x08074b50,4)]:[]),le(checksum,4),le(compressed.length,wide?8:4),le(body.length,wide?8:4)]):new Uint8Array();
   const chunk=concat([lh,compressed,dd]);local.push(chunk);records.push({name:e.name,body:Array.from(body),CRC32:checksum,method,flags,version,wide,local_offset:offset,local_bytes:lh.length,data_offset:offset+lh.length,compressed_bytes:compressed.length,expanded_bytes:body.length,descriptor_offset:offset+lh.length+compressed.length,descriptor_bytes:dd.length,name_bytes:name});offset+=chunk.length;
  }
  const centralOffset=offset,order=options.reverseCentral?records.slice().reverse():records,central=[];
  for(const row of order){
   const extra=row.wide?concat([le(1,2),le(24,2),le(row.expanded_bytes,8),le(row.compressed_bytes,8),le(row.local_offset,8)]):new Uint8Array();
   const h=concat([le(0x02014b50,4),le(768+row.version,2),le(row.version,2),le(row.flags,2),le(row.method,2),le(0,2),le(0,2),le(row.CRC32,4),le(row.wide?4294967295:row.compressed_bytes,4),le(row.wide?4294967295:row.expanded_bytes,4),le(row.name_bytes.length,2),le(extra.length,2),le(0,2),le(0,2),le(0,2),le(0x81a40000,4),le(row.wide?4294967295:row.local_offset,4),row.name_bytes,extra]);
   row.central_offset=offset;central.push(h);offset+=h.length;
  }
  const centralBytes=offset-centralOffset,wide=records.some(r=>r.wide),tail=[];
  if(wide){const at=offset;tail.push(concat([le(0x06064b50,4),le(44,8),le(813,2),le(45,2),le(0,4),le(0,4),le(records.length,8),le(records.length,8),le(centralBytes,8),le(centralOffset,8)]));tail.push(concat([le(0x07064b50,4),le(0,4),le(at,8),le(1,4)]));}
  tail.push(concat([le(0x06054b50,4),le(0,2),le(0,2),le(wide?65535:records.length,2),le(wide?65535:records.length,2),le(wide?4294967295:centralBytes,4),le(wide?4294967295:centralOffset,4),le(0,2)]));
  const bytes=concat([...local,...central,...tail]);if(bytes.length>8192)throw Error("strict tiny fixture capacity");return{bytes,records,central_order:order.map(r=>r.name),central_offset:centralOffset,central_bytes:centralBytes,zip64:wide};
 }
 return{make,rawStored,rawFixed,zlib,crc,concat,le};
}