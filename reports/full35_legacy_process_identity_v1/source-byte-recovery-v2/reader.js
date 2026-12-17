
function unzipFixed(raw){
  const u16=(p)=>{C.need(p>=0&&p+2<=raw.length,"ZIP u16 bounds");return raw[p]|(raw[p+1]<<8);};
  const u32=(p)=>{C.need(p>=0&&p+4<=raw.length,"ZIP u32 bounds");return (raw[p]|(raw[p+1]<<8)|(raw[p+2]<<16)|(raw[p+3]<<24))>>>0;};
  let end=raw.length-22;C.need(end>=0&&u32(end)===0x06054b50&&u16(end+20)===0,"exact ZIP end/no comment");
  C.need(u16(end+4)===0&&u16(end+6)===0&&u16(end+8)===u16(end+10),"single complete ZIP disk");
  const count=u16(end+10),size=u32(end+12),start=u32(end+16);C.need(count<65535&&start+size===end,"complete central directory");
  let p=start,local=0;const rows=[],members={};
  for(let i=0;i<count;i++){
    C.need(u32(p)===0x02014b50,"central signature");
    const flags=u16(p+8),method=u16(p+10),crc=u32(p+16),packed=u32(p+20),length=u32(p+24),nl=u16(p+28),el=u16(p+30),cl=u16(p+32),disk=u16(p+34),attrs=u32(p+38),offset=u32(p+42);
    C.need((flags&~0x800)===0&&(method===0||method===8)&&disk===0&&length<16*1024*1024,"bounded supported regular ZIP member");
    const name=C.utf8decode(raw.subarray(p+46,p+46+nl)),mode=(attrs>>>16)&65535;
    C.need(name&&!name.startsWith("/")&&!name.includes("\\")&&!name.split("/").some(x=>x===".."||x===""||x===".")&&!Object.hasOwn(members,name),"unique canonical relative ZIP name");
    C.need(((mode&0xf000)===0x8000||((mode&0xf000)===0&&name==="complete-original-manifest.json"&&mode===0o600))&&(mode&0xfff)<=0x1ff,"regular no-special-bit original ZIP member");
    C.need(offset===local&&u32(offset)===0x04034b50&&u16(offset+6)===flags&&u16(offset+8)===method&&u32(offset+14)===crc&&u32(offset+18)===packed&&u32(offset+22)===length,"complete contiguous original local header");
    const lnl=u16(offset+26),lel=u16(offset+28),payload=offset+30+lnl+lel;
    C.need(C.utf8decode(raw.subarray(offset+30,offset+30+lnl))===name&&payload+packed<=start,"complete matching local member name");
    const compressed=raw.subarray(payload,payload+packed);let bytes;
    if(method===0){C.need(packed===length,"stored ZIP member size");bytes=compressed;}
    else{const trailer=new Uint8Array(8);for(let j=0;j<4;j++){trailer[j]=(crc>>>(8*j))&255;trailer[j+4]=(length>>>(8*j))&255;}
      bytes=C.gunzip(C.concat([Uint8Array.from([31,139,8,0,0,0,0,0,0,255]),compressed,trailer]),length);}
    C.need(bytes.length===length&&C.crc32(bytes)===crc,"entire member CRC and length");
    members[name]=C.b64(bytes);rows.push({path:name,bytes:length,sha256:C.sha256(bytes),mode:mode&0xfff,crc32:crc});
    local=payload+packed;p+=46+nl+el+cl;
  }
  C.need(p===end&&local===start,"every ZIP input byte accounted and complete EOF");
  return {rows,members};
}
return {unzipFixed};
