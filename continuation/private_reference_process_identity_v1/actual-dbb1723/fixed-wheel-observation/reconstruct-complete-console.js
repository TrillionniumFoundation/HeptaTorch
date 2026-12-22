function createWholeConsoleDecoder(H){
 function need(v,m){if(!v)throw Error(m);}
 const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function base64(s){
  need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64");
  const pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let p=0;
  for(let i=0;i<s.length;i+=4){const a=abc.indexOf(s[i]),b=abc.indexOf(s[i+1]),c=s[i+2]==="="?0:abc.indexOf(s[i+2]),d=s[i+3]==="="?0:abc.indexOf(s[i+3]);out[p++]=(a<<2)|(b>>4);if(p<out.length)out[p++]=((b&15)<<4)|(c>>2);if(p<out.length)out[p++]=((c&3)<<6)|d;if(i===s.length-4){need(pad!==2||(b&15)===0,"canonical2padding");need(pad!==1||(c&3)===0,"canonical1padding");}}
  need(p===out.length,"base64 extent");return out;
 }
 function decodeUTF8(a){
  let units=[],chunks=[];function add(c){if(c>65535){c-=65536;units.push(55296+(c>>10),56320+(c&1023));}else units.push(c);if(units.length>=8192){chunks.push(String.fromCharCode(...units));units=[];}}
  for(let i=0;i<a.length;){const b=a[i++];let cp,n,min;if(b<128){add(b);continue;}if(b>=194&&b<=223){cp=b&31;n=1;min=128;}else if(b>=224&&b<=239){cp=b&15;n=2;min=2048;}else if(b>=240&&b<=244){cp=b&7;n=3;min=65536;}else throw Error("invalid UTF8 lead");
   need(i+n<=a.length,"complete UTF8");for(let k=0;k<n;k++){const x=a[i++];need((x&192)===128,"UTF8 continuation");cp=(cp<<6)|(x&63);}need(cp>=min&&cp<=1114111&&!(cp>=55296&&cp<=57343),"canonical UTF8");add(cp);
  }if(units.length)chunks.push(String.fromCharCode(...units));const raw=chunks.join(""),back=H.utf8(raw);need(back.length===a.length&&back.every((v,i)=>v===a[i]),"UTF8 roundtrip");return raw;
 }
 function decode(log){
  const groups=new Map(),recognized=[],stem="heptatorch.private-reference.complete-json-console-";
  for(const [lineIndex,line]of log.split("\n").entries()){const at=line.indexOf("{");if(at<0)continue;let value;try{value=JSON.parse(line.slice(at));}catch{continue;}
   if(!value||typeof value.schema!=="string"||!value.schema.startsWith(stem))continue;
   need(["original-child-report","candidate-child-report","collector-report"].includes(value.role),"fixed actual role");
   if(!groups.has(value.role))groups.set(value.role,{manifest:null,end:null,parts:[]});const g=groups.get(value.role);
   if(value.schema===stem+"manifest.v1"){need(g.manifest===null&&g.parts.length===0&&g.end===null,"unique manifest");g.manifest=value;}
   else if(value.schema===stem+"part.v1"){need(g.manifest!==null&&g.end===null,"part frame");g.parts.push(value);}
   else if(value.schema===stem+"end.v1"){need(g.manifest!==null&&g.end===null,"unique terminator");g.end=value;}
   else throw Error("unknown transport schema");recognized.push({line:lineIndex+1,role:value.role,schema:value.schema});
  }
  const results=[];
  for(const [role,g]of groups){need(g.manifest&&g.end&&g.end.complete===true,"complete transport");const m=g.manifest,id=m.complete_identity;need(id.bytes>0&&id.bytes<=16777216,"bounded original JSON");need(m.part_count===Math.ceil(id.bytes/32768)&&g.parts.length===m.part_count&&g.end.part_count===m.part_count,"exact chunk census");
   need(JSON.stringify(g.end.complete_identity)===JSON.stringify(id),"end identity");const bytes=new Uint8Array(id.bytes);let offset=0;const parts=[];
   for(const [ordinal,p]of g.parts.entries()){need(p.ordinal===ordinal&&p.offset_bytes===offset&&p.part_count===m.part_count&&JSON.stringify(p.complete_identity)===JSON.stringify(id),"chunk ordinal offset identity");const b=base64(p.complete_base64);need(b.length===p.bytes&&b.length===Math.min(32768,id.bytes-offset)&&H.digest(b)===p.sha256,"whole chunk bytes and SHA256");bytes.set(b,offset);parts.push({ordinal,offset_bytes:offset,bytes:p.bytes,sha256:p.sha256});offset+=b.length;}
   need(offset===id.bytes,"complete JSON extent");const raw=decodeUTF8(bytes),whole=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>whole[k]===id[k]),"whole JSON all3 identities");JSON.parse(raw);results.push({role,raw,whole,parts,original_raw_not_reserialized:true});
  }return{results,recognized_transport_lines:recognized,complete_roles:results.map(x=>x.role)};
 }
 return{base64,decodeUTF8,decode};
}
