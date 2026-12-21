function verifyOriginal597EvidenceTar(allowlist, readCachedPart, U, G, Codec, Utf8, parseLossless) {
"use strict";
const checks=[];function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Object.assign(new Error(label),{complete_checks:checks});}
function same(raw,p,label){const got=U.identity(raw);need(got.bytes===p.bytes&&got.sha256===p.sha256,label+" complete bytes/SHA256");if(p.blob_sha)need(G(raw,U)===p.blob_sha,label+" complete Git identity");return got;}
function base64(b){const A="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];let s="";for(let i=0;i<b.length;i+=3){const n=b[i]*65536+(b[i+1]||0)*256+(b[i+2]||0);s+=A[(n>>>18)&63]+A[(n>>>12)&63]+(i+1<b.length?A[(n>>>6)&63]:"=")+(i+2<b.length?A[n&63]:"=");if(s.length>=16384){out.push(s);s="";}}if(s)out.push(s);return out.join("");}
need(allowlist.scope==="original597-reference-evidence-readonly-v1","explicit independent old-evidence scope");
need(allowlist.parts.length===29&&allowlist.files.length===20,"fixed 29 parts and 20 reports");
need(allowlist.whole_archive.bytes===7536640,"fixed bounded TAR bytes");
const tar=new Uint8Array(allowlist.whole_archive.bytes),partReceipts=[];let offset=0;
for(const [i,row] of allowlist.parts.entries()){
 need(row.ordinal===i&&row.offset===offset,"part "+i+" contiguous ordinal/offset");
 const raw=readCachedPart(row.storage);need(typeof raw==="string","part "+i+" complete already-read string");
 same(raw,row.storage,"part "+i+" encoded");need(raw.endsWith("\n")&&!raw.slice(0,-1).includes("\n"),"part "+i+" exact one trailing LF");
 const b=Codec.decodeBase64(raw.slice(0,-1));same(b,row.decoded,"part "+i+" decoded");
 need(base64(b)+"\n"===raw,"part "+i+" canonical base64 unchanged");
 need(offset+b.length<=tar.length,"part "+i+" bounded range");tar.set(b,offset);
 partReceipts.push({ordinal:i,offset,storage:row.storage,decoded:row.decoded});offset+=b.length;
}
need(offset===tar.length,"complete TAR part EOF");same(tar,allowlist.whole_archive,"whole original TAR");
const byName=new Map(allowlist.files.map(r=>[r.complete_original_metadata.compressed.name,r]));
need(byName.size===20,"complete compressed member names unique");
const members=[],selected=[],seen=new Set();let at=0,manifestRaw=null,manifestView=null,zeroStart=null;
function ascii(b){let s="";for(const x of b){need(x<128,"TAR ASCII field");s+=String.fromCharCode(x);}return s;}
function field(h,a,n){const b=h.subarray(a,a+n),z=b.indexOf(0);if(z>=0){need(b.subarray(z).every(x=>x===0),"TAR NUL field padding");return ascii(b.subarray(0,z));}return ascii(b);}
function octal(h,a,n,label){const raw=ascii(h.subarray(a,a+n));need(/^[0-7]+[\0 ]*$/.test(raw),label+" canonical octal");const v=parseInt(raw.replace(/[\0 ]+$/,""),8);need(Number.isSafeInteger(v)&&v>=0,label+" safe value");return v;}
while(at+512<=tar.length){
 const h=tar.subarray(at,at+512);
 if(h.every(x=>x===0)){zeroStart=at;need(tar.length-at>=1024&&tar.subarray(at).every(x=>x===0),"two TAR EOF blocks and only zero remainder");at=tar.length;break;}
 const name=field(h,0,100),prefix=field(h,345,155);need(prefix===""&&/^[A-Za-z0-9_.-]+$/.test(name)&&name!=="."&&name!=="..","plain fixed TAR member name");
 need(!seen.has(name),"unique TAR member "+name);seen.add(name);
 const size=octal(h,124,12,"TAR size "+name),stored=octal(h,148,8,"TAR header checksum "+name);
 let actual=0;for(let i=0;i<512;i++)actual+=(i>=148&&i<156)?32:h[i];
 need(stored===actual,"TAR complete header checksum "+name);
 need(field(h,257,6)==="ustar"&&ascii(h.subarray(263,265))==="00","TAR USTAR version "+name);
 need(h[156]===48&&field(h,157,100)==="","TAR regular file and no links "+name);
 need(octal(h,108,8,"uid "+name)===0&&octal(h,116,8,"gid "+name)===0&&octal(h,136,12,"mtime "+name)===0,"TAR fixed uid/gid/mtime "+name);
 const mode=octal(h,100,8,"mode "+name);need(mode===384,"TAR original mode 0600 "+name);
 const start=at+512,end=start+size,next=start+Math.ceil(size/512)*512;need(end<=tar.length&&next<=tar.length,"bounded member "+name);
 need(tar.subarray(end,next).every(x=>x===0),"TAR zero member padding "+name);const body=tar.subarray(start,end);
 if(name==="manifest.json"){
  need(members.length===0&&manifestRaw===null,"original manifest first and unique");same(body,allowlist.whole_original_manifest,"original manifest");
  manifestRaw=Utf8.decode(body);need(U.identity(manifestRaw).sha256===allowlist.whole_original_manifest.sha256,"manifest UTF8 roundtrip");
  manifestView=parseLossless(manifestRaw);
 } else {
  const row=byName.get(name);need(!!row,"compressed member in frozen allowlist "+name);same(body,row.complete_original_metadata.compressed,"compressed "+name);
  if(allowlist.first_selection.includes(row.complete_original_metadata.name)){
   selected.push({ordinal:row.ordinal,name:row.complete_original_metadata.name,original_metadata:row.complete_original_metadata,tar_byte_offset:start,compressed_base64:base64(body)});
  }
 }
 members.push({ordinal:members.length,name,header_byte_offset:at,data_byte_offset:start,size,mode,header_base64:base64(h),identity:U.identity(body)});
 at=next;
}
need(at===tar.length&&zeroStart!==null,"complete original TAR EOF");
need(members.length===21&&seen.size===21&&[...byName.keys()].every(n=>seen.has(n)),"all 21 original regular members exactly");
need(selected.length===2&&allowlist.first_selection.every(n=>selected.some(r=>r.name===n)),"only two original597 reference reports selected");
return {schema:"heptatorch.original597.complete-old-evidence-tar-verification.v1",status:"PASS_COMPLETE_FIXED_TAR_20_XZ_IDENTITIES_ONLY",
 scope:allowlist.scope,whole_tar:allowlist.whole_archive,part_receipts:partReceipts,members,zero_eof_offset:zeroStart,
 complete_original_manifest_raw:manifestRaw,complete_original_manifest_lossless:manifestView,selected,complete_checks:checks,
 XZ_streams_decoded:0,original597_numerical_qualified:false,current_native_qualified:false,old_execution_restarted:false};
}
