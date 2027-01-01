async function readLocalUtf8(path,maxBytes=2097152){
 if(!/^\/[A-Za-z0-9_.\/:-]+$/.test(path)||!Number.isSafeInteger(maxBytes)||maxBytes<0)throw Error("bounded fixed path");
 const B=eval("("+load("r67:bytes")+")")();let all=null,first=null;
 function base64(s){
  if(typeof s!=="string"||s.length%4||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("canonical base64");
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  let n=s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0),out=new Uint8Array(n),j=0;
  for(let i=0;i<s.length;i+=4){const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);
   if(s[i+2]==="="&&(b&15)||s[i+3]==="="&&s[i+2]!=="="&&(c&3))throw Error("base64 unused bits");
   if(j<n)out[j++]=(a<<2)|(b>>4);if(j<n)out[j++]=((b&15)<<4)|(c>>2);if(j<n)out[j++]=((c&3)<<6)|d;}
  if(j!==n)throw Error("base64 full length");return out;
 }
 for(let offset=0;;offset+=65536){
  const code="import os,json,hashlib,base64\np="+JSON.stringify(path)+"\nf=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)\ndef fields(s): return [str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]\na=fields(os.fstat(f));n=os.fstat(f).st_size\nassert n <= "+maxBytes+"\nx=os.pread(f,65536,"+offset+")\nassert a==fields(os.fstat(f))\nh=None\nif "+offset+"==0:\n h=hashlib.sha256()\n for off in range(0,n,65536):h.update(os.pread(f,65536,off))\n h=h.hexdigest()\nassert a==fields(os.fstat(f));os.close(f)\nprint(json.dumps({'path':p,'offset':"+offset+",'size':n,'fields':a,'whole_sha256':h,'chunk_sha256':hashlib.sha256(x).hexdigest(),'base64':base64.b64encode(x).decode('ascii')},ensure_ascii=True))\n";
  let r=await tools.exec_command({cmd:"python3 - <<'PY'\n"+code+"PY",workdir:"/",shell:"bash",login:false,yield_time_ms:10000,max_output_tokens:70000});
  let accumulated=r.output;const initialSession=r.session_id;
  while(r.session_id){const z=await tools.write_stdin({session_id:r.session_id,chars:"",yield_time_ms:1000,max_output_tokens:70000});accumulated+=z.output;r=z;}
  r={...r,output:accumulated};
  if(r.exit_code!==0||r.output.startsWith("Warning: truncated")){store("source:lastUtf8ReadFailure",{path,offset,initialSession,result:r});throw Error("incomplete local binary page");}
  const q=JSON.parse(r.output),part=base64(q.base64);
  if(q.path!==path||q.offset!==offset||q.size>maxBytes||part.length!==Math.min(65536,q.size-offset)||B.sha256(part)!==q.chunk_sha256)throw Error("local byte page identity");
  if(first===null){first=q;all=new Uint8Array(q.size);}else if(JSON.stringify(q.fields)!==JSON.stringify(first.fields)||q.size!==first.size)throw Error("physical version changed");
  all.set(part,offset);if(offset+part.length===q.size)break;
 }
 if(B.sha256(all)!==first.whole_sha256)throw Error("whole original bytes");
 const pieces=[];let chars=[];
 for(let i=0;i<all.length;){
  const a=all[i++];let cp,n,min;
  if(a<128){cp=a;n=0;min=0;}else if(a>=194&&a<=223){cp=a&31;n=1;min=128;}else if(a>=224&&a<=239){cp=a&15;n=2;min=2048;}else if(a>=240&&a<=244){cp=a&7;n=3;min=65536;}else throw Error("invalid UTF8 lead");
  if(i+n>all.length)throw Error("UTF8 truncated");for(let k=0;k<n;k++){const b=all[i++];if((b&192)!==128)throw Error("UTF8 continuation");cp=(cp<<6)|(b&63);}
  if(cp<min||cp>1114111||(cp>=55296&&cp<=57343))throw Error("noncanonical UTF8");
  if(cp<=65535)chars.push(cp);else{cp-=65536;chars.push(55296+(cp>>10),56320+(cp&1023));}
  if(chars.length>=8192){pieces.push(String.fromCharCode(...chars));chars=[];}
 }
 if(chars.length)pieces.push(String.fromCharCode(...chars));const raw=pieces.join(""),p=B.pin(raw);
 if(p.bytes!==first.size||p.sha256!==first.whole_sha256)throw Error("full UTF8 roundtrip");
 return {raw,pin:{sha:B.gitsha(raw),...p},physical_fields_decimal:first.fields};
}
