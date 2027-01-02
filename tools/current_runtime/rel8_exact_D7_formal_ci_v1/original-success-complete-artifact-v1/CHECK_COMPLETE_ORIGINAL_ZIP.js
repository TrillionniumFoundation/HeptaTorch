(() => {
"use strict";
const RUN=53261004416,ART=18450713747,SIZE=106689933,N=543,STEP=196608;
const SHA="cad100c89f97b789254d1074ea854b99122c1096197500aae6898e7e2d11496b",GIT="622728b3e4c70b29787daab3ae1c5cefe936023a";
const INFO={sha:"11e512f2c6380d2ed4fc560296df8c8126bd1855",bytes:505,sha256:"daf2d005e16fbd72a54fc3ca2f27fc5d7af266e3e4d5531741d39e77b11c1ca6"};
const PATH="/home/qq/HeptaTorch-work/rel8-d7-formal-ci53261004416-r68-v1/download/REL8_D7_FORMAL_53261004416_ORIGINAL.zip";
const VERSION="66306:68682827:106689933:1798872631469574786:1798872631469574786";
const PHYS={st_ctime_ns:"1798873568375858901",st_dev:"39",st_ino:"6218",st_mode:"33152",st_mtime_ns:"1798873568219860056",st_nlink:"1",st_size:"106689933"};
const need=(x,m)=>{if(!x)throw Error(m)};
const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
const keys=(o,ks)=>need(o&&typeof o==="object"&&!Array.isArray(o)&&canon(Object.keys(o).sort())===canon(ks.slice().sort()),"exact object fields");
const eq=(a,b,m)=>need(canon(a)===canon(b),m);
const pin=(actual,expected,m)=>need(actual.bytes===expected.bytes&&actual.sha256===expected.sha256&&actual.git_blob_sha===(expected.sha||expected.git_blob_sha),m);
function validateIndex(raw,expected,C) {
  pin(C.pin(C.bytes(raw)),expected,"complete INDEX pin");
  const x=JSON.parse(raw);
  need(x.schema==="heptatorch.rel8-ci53261004416.original-complete-ZIP-transport.v1"&&x.run_id===RUN&&x.run_attempt===1&&x.artifact_id===ART,"INDEX identity");
  need(x.archive.bytes===SIZE&&x.archive.sha256===SHA&&x.archive.git_blob_sha===GIT&&x.part_count===N&&x.decoded_part_bytes===STEP,"INDEX archive");
  need(Array.isArray(x.parts)&&x.parts.length===N,"all 543 parts");
  let n=0;
  for(let i=0;i<N;i++){const r=x.parts[i];need(r.index===i&&r.path==="zip-transport/parts/part"+String(i).padStart(4,"0")+".json"&&r.offset===i*STEP&&r.EOF===(i===N-1),"INDEX ordinal/path/EOF");
    need(Number.isSafeInteger(r.bytes)&&r.bytes>0&&/^[0-9a-f]{40}$/.test(r.sha)&&/^[0-9a-f]{64}$/.test(r.sha256),"INDEX payload pin");
    need(r.chunk.bytes===Math.min(STEP,SIZE-i*STEP)&&/^[0-9a-f]{40}$/.test(r.chunk.git_blob_sha)&&/^[0-9a-f]{64}$/.test(r.chunk.sha256),"INDEX decoded pin");n+=r.bytes;}
  need(n===x.transported_UTF8_bytes,"INDEX whole transport byte census");
  return x;
}
function decodePart(raw,row,i,C,to64) {
  need(Number.isSafeInteger(i)&&i>=0&&i<N&&row.index===i,"part index");
  pin(C.pin(C.bytes(raw)),row,"complete part UTF8/Git/SHA");
  const x=JSON.parse(raw),len=Math.min(STEP,SIZE-i*STEP),off=i*STEP;
  need(x.run_id===RUN&&x.artifact_id===ART&&x.part_index===i&&x.part_count===N&&x.offset===off&&x.EOF===(i===N-1),"part role/ordinal/extent/EOF");
  eq(x.archive,{bytes:SIZE,sha256:SHA},"part archive identity");eq(x.chunk,row.chunk,"INDEX/part full decoded pin");
  let b,pages=0;
  if(i<479){
    keys(x,["EOF","archive","artifact_id","chunk","data_base64","offset","part_count","part_index","run_id","schema","source_physical"]);
    need(x.schema==="heptatorch.rel8-ci53261004416.original-ZIP-interval.v1","first-entity schema");eq(x.source_physical,PHYS,"exact first physical entity");eq(row.source_physical,PHYS,"INDEX physical entity");
    need(typeof x.data_base64==="string","base64 text");b=C.b64(x.data_base64);need(to64(b)===x.data_base64,"canonical base64");
  } else {
    keys(x,["schema","run_id","artifact_id","archive","part_index","part_count","offset","chunk","source_file_info","source_host","source_path","source_immutable_version","pages","original_h_binary_read_responses","EOF"]);
    need(x.schema==="heptatorch.rel8-ci53261004416.original-ZIP-H-pages.v2"&&x.source_host==="ai395"&&x.source_path===PATH&&x.source_immutable_version===VERSION,"H entity role/version");
    eq(x.source_file_info,INFO,"whole file-info pin");eq(row.source_file_info,INFO,"INDEX file-info");
    need(row.transport_variant==="original_H_page_responses.v2"&&row.source_immutable_version===VERSION,"INDEX H variant/version");
    pages=Math.ceil(len/65536);need(Array.isArray(x.pages)&&Array.isArray(x.original_h_binary_read_responses)&&x.pages.length===pages&&x.original_h_binary_read_responses.length===pages,"complete H pages");
    b=new Uint8Array(len);let p=0;
    for(let j=0;j<pages;j++){
      const r=x.pages[j],rr=x.original_h_binary_read_responses[j];
      need(typeof rr==="string","original H raw JSON");pin(C.pin(C.bytes(rr)),r.raw,"original page response full pin");
      const z=JSON.parse(rr);keys(z,["chunk_sha256","data_base64","eof","next_offset","offset","path","size","version"]);
      need(z.path===PATH&&z.version===VERSION&&z.size===SIZE&&z.offset===off+p,"original H page entity/position");
      const want=Math.min(65536,len-p);need(r.offset===off+p&&r.bytes===want&&z.next_offset===off+p+want&&z.eof===(off+p+want===SIZE),"H page exact length/next/EOF");
      need(typeof z.data_base64==="string","H base64 text");const q=C.b64(z.data_base64);
      need(q.length===want&&to64(q)===z.data_base64,"H exact canonical base64");const h=C.sha256(q);
      need(h===z.chunk_sha256&&h===r.sha256,"H independent decoded SHA256");b.set(q,p);p+=want;
    }
    need(p===len,"H full interval length");
  }
  need(b.length===len&&row.chunk.bytes===len,"decoded part exact extent");const cp=C.pin(b);pin(cp,row.chunk,"complete decoded interval SHA/Git");
  return {bytes:b,observation:{index:i,path:row.path,transport:{sha:row.sha,bytes:row.bytes,sha256:row.sha256},offset:off,chunk:cp,H_pages:pages,EOF:i===N-1}};
}
function start(M,C) {
 const h=M.create("sha1");h.update(C.bytes("blob "+SIZE+"\0"));
 return {next:0,total:0,pages:0,sha256:M.create("sha256").snapshot(),git_sha1:h.snapshot()};
}
function advance(state,decoded,M) {
 need(decoded.observation.index===state.next&&decoded.observation.offset===state.total,"stream order");
 const h=M.create("sha256",state.sha256),g=M.create("sha1",state.git_sha1);
 h.update(decoded.bytes);g.update(decoded.bytes);
 return {next:state.next+1,total:state.total+decoded.bytes.length,pages:state.pages+decoded.observation.H_pages,sha256:h.snapshot(),git_sha1:g.snapshot()};
}
function finish(state,M) {
 need(state.next===N&&state.total===SIZE&&state.pages===191,"complete part/page/byte census");
 const sha=M.create("sha256",state.sha256).digest(),git=M.create("sha1",state.git_sha1).digest();
 need(sha===SHA&&git===GIT,"whole original binary identity");
 return {status:"PASS_COMPLETE_543_GIT_PARTS_AND_ORIGINAL_ZIP_BYTE_INVERSE",parts:N,transported_decoded_bytes:SIZE,original_H_page_responses:191,archive:{bytes:SIZE,sha256:sha,git_blob_sha:git},logical_byte_inverse:true,new_physical_ZIP_materialized:false,new_ZIP_member_decompression_performed:false,CI_rerun:false,native_executed:false,model_executed:false,default_promoted:false,SOURCE_Core:false};
}
return {validateIndex,decodePart,start,advance,finish};
})()
