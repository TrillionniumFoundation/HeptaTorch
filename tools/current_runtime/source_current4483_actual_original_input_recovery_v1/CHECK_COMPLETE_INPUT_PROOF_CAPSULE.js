function(input,codec,sha256){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const pin=b=>({bytes:b.length,sha256:sha256(b).sha256});
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const m=JSON.parse(input.manifest);
 need(m.schema==="heptatorch.complete-original-input-proof-capsule.v1"&&m.parts.length===27&&m.members.length===10,"all exact original transport roles");
 need(input.parts.length===27,"all27 full original parts");
 const z=new Uint8Array(m.compressed.bytes);let offset=0;
 for(let i=0;i<27;i++){
  const text=input.parts[i],r=m.parts[i],j=JSON.parse(text),b=codec.b64(j.data_base64);
  need(same(pin(codec.bytes(text)),r)&&j.index===i&&j.offset===offset&&r.index===i&&r.offset===offset,"entire ordered pinned part and role");
  need(codec.to64(b)===j.data_base64&&same(pin(b),j.raw)&&same(pin(b),r.raw),"canonical complete compressed part");
  z.set(b,offset);offset+=b.length;
 }
 need(offset===z.length&&same(pin(z),m.compressed),"complete compressed EOF and pin");
 const tar=codec.gunzip(z,m.archive.bytes);need(same(pin(tar),m.archive),"complete bounded gzip CRC/ISIZE/EOF and decoded pin");
 const ascii=b=>String.fromCharCode(...b);
 const field=(p,n)=>{const a=tar.subarray(p,p+n);let end=a.indexOf(0);if(end<0)end=n;need(a.subarray(end).every(x=>x===0),"canonical NUL field");return ascii(a.subarray(0,end));};
 const oct=(p,n)=>{const s=ascii(tar.subarray(p,p+n)).replace(/\0/g,"").trim();need(/^[0-7]+$/.test(s),"ordinary octal tar integer");const v=parseInt(s,8);need(Number.isSafeInteger(v)&&v>=0,"safe tar integer");return v;};
 let p=0,index=0;const out=[];
 while(p+512<=tar.length&&!tar.subarray(p,p+512).every(x=>x===0)){
  need(index<m.members.length,"no undeclared archive member");
  const row=m.members[index],header=tar.subarray(p,p+512),name=field(p,100);
  let sum=0;for(let k=0;k<512;k++)sum+=k>=148&&k<156?32:header[k];
  need(sum===oct(p+148,8)&&field(p+257,6)==="ustar"&&field(p+345,155)==="","whole ordinary USTAR header");
  need(header[156]===48&&name===row.name&&!name.startsWith("/")&&!name.split("/").includes(".."),"exact unique safe ordinary member");
  const n=oct(p+124,12),begin=p+512,end=begin+n,next=begin+Math.ceil(n/512)*512;
  need(n===row.bytes&&end<=tar.length&&next<=tar.length,"entire member body and padding");
  const b=tar.subarray(begin,end);need(same(pin(b),row)&&tar.subarray(end,next).every(x=>x===0),"whole member hash/EOF and canonical padding");
  out.push({name,bytes:n,sha256:row.sha256,whole_original_bytes_equal:true});
  p=next;index++;
 }
 need(index===10&&p+1024<=tar.length&&tar.subarray(p).every(x=>x===0),"whole exact population and complete tar zero EOF");
 need(out.reduce((s,r)=>s+r.bytes,0)===9864353&&m.total_member_bytes===9864353,"all actual proof bytes retained");
 return {schema:"heptatorch.original-source-input-proof-independent-byte-inverse.v1",status:"PASS_COMPLETE27_GIT_PARTS_GZIP_AND_ALL10_ACTUAL_PROOF_BODIES",compressed:pin(z),archive:pin(tar),members:out,whole_original_proof_bytes:9864353,all_original_raw_nine_field_decimal_text_preserved:true,numeric_nine_field_values_reinterpreted:false,prior_python_work_reexecuted:false,original_INPUT_byte_gap_reported:0,SOURCE_executed:false,models_executed:false,native_executed:false,full_SOURCE_admission:null};
}