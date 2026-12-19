function createSaved6CompleteUTF8GitPersistence(createRawBlob,readRawBlob,U,onStored){
"use strict";
const need=(v,l)=>{if(!v)throw Error(l);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),saved=[],roster=[],names=new Set();
const prefix="reports/saved6_native22_semantics_v1/actual-50449630902-attempt1";
need(typeof createRawBlob==="function"&&typeof readRawBlob==="function"&&(onStored===undefined||typeof onStored==="function"),"complete immutable blob creation/readback callbacks");
async function freeze(path,raw){
 const expected=U.identity(raw),blob=await createRawBlob(raw);
 need(typeof blob==="string"&&/^[0-9a-f]{40}$/.test(blob),"complete returned immutable Git address");
 const whole=await readRawBlob(blob);
 need(whole===raw&&same(U.identity(whole),expected),"entire new report blob readback "+path);
 const row={path,blob,...expected,encoding:"UTF-8"};roster.push(row);
 if(onStored)await onStored({kind:"complete-output-blob",...row});return row;
}
function slices(raw){
 const result=[];let start=0,at=0,bytes=0,wholeOffset=0;
 while(at<raw.length){
  const c=raw.charCodeAt(at);let step=1,n;
  if(c<128)n=1;else if(c<2048)n=2;else if(c>=0xd800&&c<=0xdbff){need(at+1<raw.length&&raw.charCodeAt(at+1)>=0xdc00&&raw.charCodeAt(at+1)<=0xdfff,"whole valid UTF8 surrogate pair");step=2;n=4;}else{need(c<0xdc00||c>0xdfff,"no lone UTF8 surrogate");n=3;}
  if(bytes+n>900000){result.push({start,end:at,byte_offset:wholeOffset,bytes});wholeOffset+=bytes;start=at;bytes=0;}
  bytes+=n;at+=step;
 }
 if(at>start||result.length===0)result.push({start,end:at,byte_offset:wholeOffset,bytes});
 return result;
}
async function persist(name,raw,expected){
 need(typeof name==="string"&&name.length>0&&name.length<240&&name.split("/").every(p=>/^[A-Za-z0-9_.-]+$/.test(p)&&p!=="."&&p!=="..")&&!names.has(name),"one exact safe original report output name");
 need(typeof raw==="string"&&same(U.identity(raw),expected),"complete original report bytes before persistence");
 names.add(name);const chunks=slices(raw),parts=[];let total=0;
 for(let i=0;i<chunks.length;i++){
  const c=chunks[i],piece=raw.slice(c.start,c.end);need(c.byte_offset===total&&U.identity(piece).bytes===c.bytes&&c.bytes<=900000,"complete consecutive UTF8 piece");
  const row=await freeze(prefix+"/"+name+".parts/part-"+String(i).padStart(4,"0")+".utf8",piece);
  parts.push({index:i,byte_offset:c.byte_offset,...row});total+=c.bytes;
 }
 need(total===expected.bytes,"all original report bytes persisted without separators");
 const manifest={schema:"heptatorch.complete-UTF8-result-parts.v1",logical_file:name,whole:expected,part_count:parts.length,part_bytes_maximum:900000,parts,concatenation:"ordered exact UTF-8 bytes, no inserted separators",all_complete_new_blobs_read_back:true,original_report_content_changed:false};
 const mraw=JSON.stringify(manifest,null,2)+"\n",m=await freeze(prefix+"/"+name+".manifest.json",mraw);
 const receipt={logical_file:name,whole:expected,manifest:{blob:m.blob,bytes:m.bytes,sha256:m.sha256},part_count:parts.length,all_complete_new_blobs_read_back:true};saved.push(receipt);
 if(onStored)await onStored({kind:"complete-logical-report",...receipt});
 return receipt;
}
return Object.freeze({persist,completed:()=>JSON.parse(JSON.stringify(saved)),roster:()=>JSON.parse(JSON.stringify(roster))});
}
return createSaved6CompleteUTF8GitPersistence;
