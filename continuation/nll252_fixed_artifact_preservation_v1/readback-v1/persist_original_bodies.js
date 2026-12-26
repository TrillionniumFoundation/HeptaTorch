function createFixedArtifactBodyPersistence(H, decodeBase64) {
"use strict";
const LIMIT=400000;
function need(ok,message){if(!ok)throw Error("fixed-artifact-persistence: "+message);}
function sameID(a,b){return a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
function relative(p){return typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&p.split("/").every(x=>x!==""&&x!=="."&&x!=="..");}
function split(raw){
 const chunks=[];let start=0,size=0;
 for(let i=0;i<raw.length;){
  const cp=raw.codePointAt(i),units=cp>65535?2:1,bytes=cp<128?1:cp<2048?2:cp<65536?3:4;
  if(size+bytes>LIMIT){chunks.push(raw.slice(start,i));start=i;size=0;}
  size+=bytes;i+=units;
 }
 if(start<raw.length||raw.length===0)chunks.push(raw.slice(start));
 need(chunks.length>0&&chunks.join("")===raw&&chunks.every(x=>H.identity(x).bytes<=LIMIT),"complete codepoint-safe parts");
 return chunks;
}
async function persist(IO,result,prefix,onSeal=()=>{}){
 need(IO&&typeof IO.put==="function"&&typeof IO.json==="function","verified immutable writer");
 need(typeof decodeBase64==="function"&&H&&typeof H.identity==="function","complete byte identity and pure base64 decoder");
 need(typeof prefix==="string"&&prefix.endsWith("/")&&relative(prefix.slice(0,-1)),"fixed relative output prefix");
 need(result&&result.schema==="heptatorch.fixed-Control-artifact-complete-readback.v1","exact plain result");
 need(["PASS_COMPLETE_FIXED_ARTIFACT_ORIGINAL_BYTES_READBACK","INCOMPLETE_FIXED_ARTIFACT_ORIGINAL_BYTES_READBACK"].includes(result.status),"preserve original result status");
 need(Array.isArray(result.raw_bodies)&&result.raw_body_count===result.raw_bodies.length,"complete actual row count");
 const seen=new Set(),rows=[],files=[];
 async function sealed(pin,kind){files.push(pin);await onSeal(pin,{kind});}
 for(let ordinal=0;ordinal<result.raw_bodies.length;ordinal++){
  const body=result.raw_bodies[ordinal];
  need(body&&relative(body.path)&&!seen.has(body.path),"distinct safe actual body path");seen.add(body.path);
  need(["returned_physical_piece","returned_manifest_or_receipt","original_artifact_file","complete_current_API_body","actual_finite_result"].includes(body.domain),"fixed returned body domain");
  need(body.encoding==="utf8"||body.encoding==="base64","explicit actual body encoding");
  const encoded=body.encoding==="utf8"?body.raw:body.base64;
  need(typeof encoded==="string","complete actual encoded string");
  if(body.encoding==="utf8")need(!Object.prototype.hasOwnProperty.call(body,"base64"),"unambiguous UTF8 body");
  else{
   need(!Object.prototype.hasOwnProperty.call(body,"raw")&&encoded.length===4*Math.ceil(body.identity.bytes/3)&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(encoded),"complete base64 body");
  }
  const original=body.encoding==="utf8"?encoded:decodeBase64(encoded);
  need(sameID(H.identity(original),body.identity),"all original bytes and three identities");
  const storedEncodedIdentity=H.identity(encoded),chunks=split(encoded),parts=[];
  let offset=0;
  for(let start=0;start<chunks.length;start+=4){
   const batch=chunks.slice(start,start+4);
   const completed=await Promise.allSettled(batch.map((part,j)=>IO.put(prefix+"bodies/"+String(ordinal).padStart(4,"0")+"/"+String(start+j).padStart(4,"0")+(body.encoding==="utf8"?".utf8.txt":".base64.txt"),part)));
   let failure=null;
   for(let j=0;j<completed.length;j++){
    const item=completed[j];if(item.status!=="fulfilled"){failure??=item.reason;continue;}
    const pin=item.value;need(sameID(pin,H.identity(batch[j])),"saved complete part identity");
    await sealed(pin,"body-part");parts.push({ordinal:start+j,byte_offset:offset,pin});offset+=pin.bytes;
   }
   if(failure)throw failure;
  }
  need(offset===storedEncodedIdentity.bytes&&parts.length===chunks.length&&chunks.join("")===encoded&&sameID(H.identity(chunks.join("")),storedEncodedIdentity),"complete stored encoded join");
  const metadata={};for(const [key,value]of Object.entries(body))if(key!=="raw"&&key!=="base64")metadata[key]=value;
  rows.push({ordinal,body_metadata:metadata,storage:{encoding:body.encoding==="utf8"?"original-utf8":"original-canonical-base64-text",stored_encoded_identity:storedEncodedIdentity,physical_part_limit_bytes:LIMIT,parts,complete_forward_join_verified:true,original_bytes_not_reserialized:true}});
 }
 const metadata={};for(const [key,value]of Object.entries(result))if(key!=="raw_bodies")metadata[key]=value;
 const metadataPin=await IO.json(prefix+"RESULT-metadata.json",metadata);await sealed(metadataPin,"result-metadata");
 const index={schema:"heptatorch.fixed-Control-artifact.complete-body-index.v1",original_result_schema:result.schema,original_result_status:result.status,original_result_metadata:metadataPin,raw_body_count:rows.length,rows,reconstruction:"Read each ordered physical part, verify stored_encoded_identity, restore body_metadata plus raw or base64, and insert that original ordered array as RESULT-metadata.raw_bodies.",original_array_order_preserved:true,all_nonbody_result_properties_preserved:true,all_original_body_properties_preserved:true,all_raw_bodies_complete:true,no_reader_or_transport_called_by_saver:true};
 const indexPin=await IO.json(prefix+"BODY-INDEX.json",index);await sealed(indexPin,"body-index");
 const originals=rows.filter(x=>x.body_metadata.domain==="original_artifact_file"),api=rows.filter(x=>x.body_metadata.domain==="complete_current_API_body");
 return{schema:"heptatorch.fixed-Control-artifact.original-body-persistence.v1",status:"ALL_RETURNED_COMPLETE_BODIES_SAVED",source_status:result.status,metadata:metadataPin,index:indexPin,row_count:rows.length,original_count:originals.length,original_bytes:originals.reduce((n,x)=>n+x.body_metadata.identity.bytes,0),API_count:api.length,files,qualification:result.qualification};
}
return Object.freeze({persist});
}
