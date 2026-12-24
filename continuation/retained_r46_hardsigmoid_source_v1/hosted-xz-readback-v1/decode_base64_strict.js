function decodeBase64Strict(text, expectedLength) {
  if(typeof text!=="string"||text.length%4!==0||!/^[A-Za-z0-9+/]*={0,2}$/.test(text))throw Error("noncanonical base64");
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  const table=new Int16Array(128);table.fill(-1);
  for(let i=0;i<64;i++)table[alphabet.charCodeAt(i)]=i;
  const pad=text.endsWith("==")?2:text.endsWith("=")?1:0;
  const size=text.length/4*3-pad;
  if(size!==expectedLength)throw Error("encoded decoded length");
  const out=new Uint8Array(size);let p=0;
  for(let i=0;i<text.length;i+=4){
    const a=table[text.charCodeAt(i)],b=table[text.charCodeAt(i+1)];
    const c=text[i+2]==="="?0:table[text.charCodeAt(i+2)],d=text[i+3]==="="?0:table[text.charCodeAt(i+3)];
    if(a<0||b<0||c<0||d<0)throw Error("invalid base64 alphabet");
    out[p++]=(a<<2)|(b>>>4);
    if(p<size)out[p++]=((b&15)<<4)|(c>>>2);
    if(p<size)out[p++]=((c&3)<<6)|d;
    if(i+4===text.length&&((pad===2&&(b&15)!==0)||(pad===1&&(c&3)!==0)))throw Error("nonzero base64 unused bits");
  }
  if(p!==size)throw Error("decoded bytes");
  return out;
}