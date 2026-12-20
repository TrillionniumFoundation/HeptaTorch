function createMain3908GlobalCaptureCodec(U,parseJSON) {
 "use strict";
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function need(value,message){if(!value)throw Error("main3908 global durable capture: "+message);}
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 function encodeBase64(bytes){
  need(bytes instanceof Uint8Array,"complete Uint8Array");
  let out="",block="";
  for(let i=0;i<bytes.length;i+=3){
   const left=bytes.length-i,a=bytes[i],b=left>1?bytes[i+1]:0,c=left>2?bytes[i+2]:0;
   block+=alphabet[a>>>2]+alphabet[((a&3)<<4)|(b>>>4)]+(left>1?alphabet[((b&15)<<2)|(c>>>6)]:"=")+(left>2?alphabet[c&63]:"=");
   if(block.length>=16384){out+=block;block="";}
  }
  return out+block;
 }
 function decodeBase64(raw,expected){
  need(typeof raw==="string"&&raw.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(raw),"canonical complete base64 grammar");
  const padding=raw.endsWith("==")?2:raw.endsWith("=")?1:0;
  const bytes=new Uint8Array(raw.length/4*3-padding);
  let at=0;
  for(let i=0;i<raw.length;i+=4){
   const a=alphabet.indexOf(raw[i]),b=alphabet.indexOf(raw[i+1]),c=raw[i+2]==="="?0:alphabet.indexOf(raw[i+2]),d=raw[i+3]==="="?0:alphabet.indexOf(raw[i+3]);
   if(at<bytes.length)bytes[at++]=(a<<2)|(b>>>4);
   if(at<bytes.length)bytes[at++]=((b&15)<<4)|(c>>>2);
   if(at<bytes.length)bytes[at++]=((c&3)<<6)|d;
  }
  need(at===bytes.length&&encodeBase64(bytes)===raw,"complete base64 EOF and zero unused pad bits");
  if(expected)need(same(U.identity(bytes),expected),"whole decoded binary identity");
  return bytes;
 }
 function pack(record){
  const binary_fields=[],scalar_fields=[],seen=new Set();
  function visit(value,path){
   if(value instanceof Uint8Array){const bytes=value.slice(),base64=encodeBase64(bytes);binary_fields.push({path:path.slice(),encoding:"base64-raw",identity:U.identity(bytes),base64_identity:U.identity(base64),base64});return null;}
   if(typeof value==="bigint"){scalar_fields.push({path:path.slice(),kind:"bigint",decimal:value.toString()});return null;}
   if(value===undefined){scalar_fields.push({path:path.slice(),kind:"undefined"});return null;}
   if(typeof value==="number"){if(Object.is(value,-0)){scalar_fields.push({path:path.slice(),kind:"negative-zero"});return null;}if(!Number.isSafeInteger(value)){
    const bytes=new Uint8Array(8);new DataView(bytes.buffer).setFloat64(0,value,false);
    scalar_fields.push({path:path.slice(),kind:"number-f64-bits",hex:Array.from(bytes,b=>b.toString(16).padStart(2,"0")).join("")});return null;
   }return value;}
   if(value===null||typeof value==="string"||typeof value==="boolean")return value;
   need(value&&typeof value==="object"&&(Array.isArray(value)||Object.getPrototypeOf(value)===Object.prototype||Object.getPrototypeOf(value)===null),"only complete plain values and explicit binary/scalar mappings");
   need(!seen.has(value),"no cyclic captured object");seen.add(value);
   let out;
   if(Array.isArray(value)){out=[];for(let i=0;i<value.length;i++){need(Object.hasOwn(value,i),"no sparse capture array");out.push(visit(value[i],path.concat(i)));}}
   else{out=Object.create(null);for(const key of Object.keys(value)){const descriptor=Object.getOwnPropertyDescriptor(value,key);need(descriptor&&Object.hasOwn(descriptor,"value"),"capture does not invoke property accessors");out[key]=visit(descriptor.value,path.concat(key));}}
   seen.delete(value);return out;
  }
  const complete_value=visit(record,[]);
  return {schema:"heptatorch.main3908.complete-global.lossless-capture-envelope.v1",complete_value,binary_fields,scalar_fields,all_binary_bytes_preserved:true,unsafe_integer_lexemes_coerced_to_Number:false};
 }
 function unpack(envelope){
  need(envelope&&envelope.schema==="heptatorch.main3908.complete-global.lossless-capture-envelope.v1"&&envelope.all_binary_bytes_preserved===true&&envelope.unsafe_integer_lexemes_coerced_to_Number===false,"exact complete capture schema");
  need(Array.isArray(envelope.binary_fields)&&Array.isArray(envelope.scalar_fields),"complete typed path arrays");
  function clone(v){
   if(v===null||typeof v==="string"||typeof v==="boolean")return v;
   if(typeof v==="number"){need(Number.isSafeInteger(v)&&!Object.is(v,-0),"safe direct captured integer");return v;}
   need(v&&typeof v==="object","plain capture tree");
   if(Array.isArray(v))return v.map(clone);
   const out=Object.create(null);for(const key of Object.keys(v))out[key]=clone(v[key]);return out;
  }
  let root=clone(envelope.complete_value);const paths=new Set();
  function assign(path,value){
   need(Array.isArray(path),"explicit typed field path");const label=JSON.stringify(path);need(!paths.has(label),"unique typed path");paths.add(label);
   if(path.length===0){need(root===null,"whole typed placeholder");root=value;return;}
   let parent=root;
   for(let i=0;i<path.length-1;i++){const key=path[i];need(parent&&typeof parent==="object"&&Object.hasOwn(parent,key),"existing typed path parent");parent=parent[key];}
   const key=path[path.length-1];need(parent&&typeof parent==="object"&&Object.hasOwn(parent,key)&&parent[key]===null,"exact typed null placeholder");parent[key]=value;
  }
  for(const row of envelope.binary_fields){need(row.encoding==="base64-raw"&&same(U.identity(row.base64),row.base64_identity),"entire binary capture encoding identity");assign(row.path,decodeBase64(row.base64,row.identity));}
  for(const row of envelope.scalar_fields){
   if(row.kind==="bigint"){need(typeof row.decimal==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(row.decimal),"exact bigint capture spelling");assign(row.path,BigInt(row.decimal));}
   else if(row.kind==="undefined")assign(row.path,undefined);
   else if(row.kind==="number-f64-bits"){
    need(typeof row.hex==="string"&&/^[0-9a-f]{16}$/.test(row.hex),"complete captured binary64 word");
    const bytes=new Uint8Array(8);for(let i=0;i<8;i++)bytes[i]=parseInt(row.hex.slice(i*2,i*2+2),16);
    assign(row.path,new DataView(bytes.buffer).getFloat64(0,false));
   }
   else{need(row.kind==="negative-zero","only explicit scalar tags");assign(row.path,-0);}
  }
  return root;
 }
 function render(envelope){unpack(envelope);return JSON.stringify(envelope).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n";}
 function parse(raw){need(typeof raw==="string","complete capture JSON text");const p=parseJSON(raw);need(p.stats.complete_parse===true&&p.stats.duplicate_keys_rejected===true&&p.stats.all_unsafe_numeric_lexemes_preserved===true&&p.stats.exact_nonfinite_number_tokens===0,"complete lossless envelope parse");const value=unpack(p.value);need(render(p.value)===raw,"entire canonical capture envelope");return value;}
 return Object.freeze({encodeBase64,decodeBase64,pack,unpack,render,parse});
}