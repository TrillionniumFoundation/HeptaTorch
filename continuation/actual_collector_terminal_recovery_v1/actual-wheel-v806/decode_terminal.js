function decodeCapturedWheelTerminal(terminal,H) {
 const rows=new Map(),packets=[];
 function need(ok,msg){if(!ok)throw Error(msg);}
 function b64(s){
   need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64");
   const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];
   for(let i=0;i<s.length;i+=4){const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);out.push((a<<2)|(b>>4));if(s[i+2]!=="=")out.push(((b&15)<<4)|(c>>2));else need((b&15)===0,"base64 pad bits");if(s[i+3]!=="=")out.push(((c&3)<<6)|d);else if(s[i+2]!=="=")need((c&3)===0,"base64 pad bits");}
   return new Uint8Array(out);
 }
 function utf8(data){
   let s="";
   for(let i=0;i<data.length;){const a=data[i++];let n,v,min;
     if(a<128){s+=String.fromCharCode(a);continue;}
     if(a>=194&&a<=223){n=1;v=a&31;min=128;}
     else if(a>=224&&a<=239){n=2;v=a&15;min=2048;}
     else if(a>=240&&a<=244){n=3;v=a&7;min=65536;}
     else throw Error("non UTF8");
     need(i+n<=data.length,"UTF8 length");
     while(n--){const b=data[i++];need((b&192)===128,"UTF8 continuation");v=(v<<6)|(b&63);}
     need(v>=min&&v<=1114111&&!(v>=55296&&v<=57343),"UTF8 scalar");s+=String.fromCodePoint(v);
   }return s;
 }
 for(const line of terminal.split(/\r?\n/)){
   const m=line.match(/^(?:\ufeff)?\d{4}-\d\d-\d\dT[^ ]+ OWNED_LEAF-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/);
   if(!m)continue;
   const value=JSON.parse(m[2]);need(typeof value.role==="string","fixed packet role");packets.push({kind:m[1],value});
   let row=rows.get(value.role);if(!row){row={role:value.role,parts:[]};rows.set(value.role,row);}
   if(m[1]==="PART")row.parts.push(value);
   else {need(!row.kind,"one role header");row.kind=m[1];row.header=value;}
 }
 const output=[];
 for(const row of rows.values()){
   need(row.kind,"all packets have a role header");
   if(row.kind!=="COMPLETE"){need(row.parts.length===0,"noncomplete no fabricated parts");output.push(row);continue;}
   need(Number.isInteger(row.header.parts)&&row.header.parts>=0&&row.header.parts===row.parts.length,"all complete parts present");
   const pieces=[];let length=0;
   row.parts.forEach((part,i)=>{need(part.index===i,"part order");const data=b64(part.base64);need(data.length===part.bytes&&H.digest(data)===part.sha256,"entire decoded part identity");pieces.push(data);length+=data.length;});
   const data=new Uint8Array(length);let n=0;for(const p of pieces){data.set(p,n);n+=p.length;}
   const fact=H.identity(data);need(["bytes","sha256","blob_sha"].every(k=>fact[k]===row.header.identity[k]),"whole original file identity");
   const result={role:row.role,kind:row.kind,identity:fact,bytes:Array.from(data),parts:row.header.parts};
   try{result.text=utf8(data);try{result.value=JSON.parse(result.text);}catch(_error){}}catch(_error){result.binary=true;}output.push(result);
 }
 return {packet_count:packets.length,roles:output,counts:output.reduce((a,x)=>(a[x.kind]=(a[x.kind]||0)+1,a),{})};
}