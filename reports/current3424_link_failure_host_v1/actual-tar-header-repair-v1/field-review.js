function reviewOriginalCurrent3424TARFieldRepair(input,identity){
 function need(ok,why){if(!ok)throw Error("original TAR field repair review: "+why);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function pin(raw,p,name){need(typeof raw==="string"&&same(identity(raw),p),name+" complete identity");}
 const pins={
 original_receiver:{bytes:66069,sha256:"77f095f5d4141a3c77ba43bd66e1cb3deed3b695f4329dff23081df365a1cdde"},
 repaired_receiver:{bytes:66323,sha256:"3fa886b88b488907664a053960d0bf15ef851c1554a43a49ef0cb931f1999087"},
 complete_archive_metadata:{bytes:1458867,sha256:"a9d0548ded67f76456633307bea7e81a31869a6b7a116997f94ab3abb4a82f0a"},
 complete_TAR_readback:{bytes:7440839,sha256:"bf53d296265a6161a1c50eb23652c4763be916aad70104a26bf632a459199ee3"},
 complete_CPython_tarfile:{bytes:106883,sha256:"5dd00cc68e88d9581551b1a457398c5b63d87ae1152fa03ef298743485d12cc8"},
 complete_original_archive_reader:{bytes:15662,sha256:"b13e7ec3417f0ea1da9e50218af7b0de9f16e06a7a7583d90e3e6fb220245333"},
 complete_strict_json:{bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"},
 complete_utf8:{bytes:2921,sha256:"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"}};
 for(const[k,p]of Object.entries(pins))pin(input[k],p,k);
 const parse=new Function(input.complete_strict_json)(),utf8=new Function("return ("+input.complete_utf8+")")()();
 const archive=parse(input.complete_archive_metadata).value,tar=parse(input.complete_TAR_readback).value,old=input.original_receiver,current=input.repaired_receiver,d=input.complete_derivation;
 need(archive.complete_files.length===2628&&tar.complete_original_files.length===2628,"all original file records");
 need(d.complete_original===old&&d.current===current&&d.ledger.edits.length===3,"complete before/after and three edits");
 let f=old;for(const e of d.ledger.edits){pin(f,e.original,"edit original");need(f.split(e.before).length===2&&f.indexOf(e.before)===e.at,"unique forward position");f=f.replace(e.before,e.after);pin(f,e.current,"edit current");}need(f===current,"whole forward");
 let g=current,p=current;for(const e of [...d.ledger.edits].reverse()){need(g.split(e.after).length===2&&p.slice(e.at,e.at+e.after.length)===e.after,"two inverse coordinates");g=g.replace(e.after,e.before);p=p.slice(0,e.at)+e.before+p.slice(e.at+e.after.length);pin(g,e.original,"whole inverse");need(g===p,"global and positional inverse equality");}need(g===old&&p===old,"whole original restored twice");
 function segment(raw){const at=raw.indexOf("function tarHeader("),end=raw.indexOf("\nfunction wholeArchive(",at);need(at>0&&end>at&&raw.indexOf("function tarHeader(",at+1)<0,"unique whole TAR function");return{at,end,body:raw.slice(at,end)};}
 const a=segment(old),b=segment(current);need(old.slice(0,a.at)===current.slice(0,b.at)&&old.slice(a.end)===current.slice(b.end),"every byte outside tarHeader unchanged");
 const oldOctal=old.split("\n").find(x=>x.trim().startsWith("function octal(v){"));need(current.split("\n").filter(x=>x===oldOctal).length===1,"ordinary octal helper remains exact");
 need(d.ledger.edits[1].before==="need(octal(h.subarray(148,156))===sum&&"&&d.ledger.edits[1].after==="need(checksumOctal(h.subarray(148,156))===sum&&","checksum-only call site");
 need(d.ledger.edits[2].before==="&&octal(h.subarray(329,337))===0&&octal(h.subarray(337,345))===0,"&&d.ledger.edits[2].after==="&&zero(h.subarray(329,337))&&zero(h.subarray(337,345)),","regular-file device-only intervals");
 for(const text of['has_device_fields = info.get("type") in (CHRTYPE, BLKTYPE)','devmajor = stn("", 8, encoding, errors)','devminor = stn("", 8, encoding, errors)','buf = buf[:-364] + bytes("%06o\\0" % chksum, "ascii") + buf[-357:]','b"        ", # checksum field','return s[:length] + (length - len(s)) * NUL'])need(input.complete_CPython_tarfile.includes(text),"upstream encoder "+text);
 for(const text of['member = tarfile.TarInfo("evidence/" + row["path"])','member.uid = member.gid = member.mtime = 0','header = member.tobuf(tarfile.PAX_FORMAT, "utf-8", "surrogateescape")','require(actual_header == expected_header, "whole original header, including all PAX records: " + row["path"])'])need(input.complete_original_archive_reader.includes(text),"fixed actual CI header equality "+text);
 function ascii(raw){need(raw.every(x=>x<=127),"canonical ASCII");return Array.from(raw,x=>String.fromCharCode(x)).join("");}
 function slice(raw,at,len){need(Number.isSafeInteger(at)&&Number.isSafeInteger(len)&&at>=0&&len>=0&&at+len<=raw.length,"bounded header interval");return raw.subarray(at,at+len);}
 const zero=raw=>raw.every(x=>x===0),nul=raw=>{const at=raw.indexOf(0);return at<0?raw:raw.subarray(0,at);};
 const make=body=>new Function("need","slice","ascii","zero","nul","return ("+body+")")(need,slice,ascii,zero,nul);
 const originalHeader=make(a.body),repairedHeader=make(b.body),s={utf8};
 function unhex(raw){need(typeof raw==="string"&&raw.length%2===0&&/^[0-9a-f]*$/.test(raw),"complete lowercase header hex");const out=new Uint8Array(raw.length/2);for(let i=0;i<out.length;i++)out[i]=parseInt(raw.slice(i*2,i*2+2),16);return out;}
 const first=unhex(tar.complete_original_files[0].complete_header_hex);let originalFailure;
 try{originalHeader(s,first,archive.complete_files[0]);}catch(e){originalFailure={name:e.name,message:e.message};}
 need(originalFailure&&originalFailure.message.endsWith("canonical original TAR octal"),"same actual first header fails in original decoder");
 const fields=[["mode",100,108],["uid",108,116],["gid",116,124],["size",124,136],["mtime",136,148],["checksum",148,156],["devmajor",329,337],["devminor",337,345]],forms=Object.fromEntries(fields.map(([n])=>[n,{}])),all=[];
 let regular=0,pax=0;
 for(let i=0;i<2628;i++){
  const row=archive.complete_files[i],got=tar.complete_original_files[i],raw=unhex(got.complete_header_hex);
  need(row.path===got.path,"actual metadata/header path "+i);
  const consumed=repairedHeader(s,raw,row);need(consumed===raw.length,"complete original header bytes consumed "+i);
  let at=0,headers=0;
  while(at<raw.length){const h=raw.subarray(at,at+512),type=h[156];need(type===48||type===120,"only original PAX/regular records");headers++;if(type===48)regular++;else pax++;
   for(const[name,left,right]of fields){const value=ascii(h.subarray(left,right)),shape=value.replace(/[0-7]/g,"o").replace(/\0/g,"N").replace(/ /g,"S"),key=type+":"+shape;forms[name][key]=(forms[name][key]||0)+1;}
   const size=parseInt(ascii(h.subarray(124,136)),8);need(Number.isSafeInteger(size)&&size>=0,"bounded original size");at+=512;if(type===120)at+=Math.ceil(size/512)*512;
  }
  need(at===raw.length,"complete PAX physical extent");
  all.push({ordinal:i,path:row.path,header_identity:identity(raw),complete_header_records:headers,complete_header_bytes_consumed:consumed,all_original_header_predicates_passed:true});
 }
 need(regular===2628&&pax===1369,"all actual regular and PAX header census");
 for(const[name]of fields){const expected=name==="checksum"?"ooooooNS":name.startsWith("dev")?"NNNNNNNN":name==="size"||name==="mtime"?"oooooooooooN":"oooooooN";need(forms[name]["48:"+expected]===2628&&forms[name]["120:"+expected]===1369&&Object.keys(forms[name]).length===2,"all actual field shapes "+name);}
 const refusals=[];
 function reject(name,mutate,rechecksum){const x=new Uint8Array(first);mutate(x);if(rechecksum){let sum=0;for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:x[i];const text=sum.toString(8).padStart(6,"0")+"\0 ";for(let i=0;i<8;i++)x[148+i]=text.charCodeAt(i);}
  let error;try{repairedHeader(s,x,archive.complete_files[0]);}catch(e){error={name:e.name,message:e.message};}need(error,"must reject "+name);refusals.push({name,whole_mutant_header_identity:identity(x),complete_mutant_header_hex:Array.from(x,v=>v.toString(16).padStart(2,"0")).join(""),recomputed_valid_checksum:!!rechecksum,error,synthetic_mutation_of_actual_header:true});}
 reject("checksum final byte remains ASCII space",x=>{x[155]=0;},false);
 reject("checksum byte six remains NUL",x=>{x[154]=32;},false);
 reject("checksum digits remain octal",x=>{x[148]=56;},false);
 reject("checksum numeric sum remains exact",x=>{x[149]=x[149]===55?54:x[149]+1;},false);
 reject("regular devmajor remains exactly eight NUL bytes",x=>{x.set([48,48,48,48,48,48,48,0],329);},true);
 reject("regular devminor remains exactly eight NUL bytes",x=>{x.set([48,48,48,48,48,48,48,0],337);},true);
 return{schema:"heptatorch.current3424.complete-original-TAR-field-repair-review.v1",status:"PASS_COMPLETE_ORIGINAL_HEADER_FIELD_REPAIR_ONLY",complete_input_identities:pins,whole_forward:true,whole_global_inverse:true,whole_positional_inverse:true,whole_source_edit_count:3,all_source_outside_tarHeader_unchanged:true,original_octals_unchanged:true,first_actual_original_failure:originalFailure,complete_first_original_header_hex:tar.complete_original_files[0].complete_header_hex,upstream_reference_scope:"Official complete CPython v3.12.3 encoder reference; actual workflow asserts Python 3.12, but actual micro-version is not separately established.",complete_field_shapes:forms,complete_original_regular_header_count:regular,complete_original_PAX_header_count:pax,complete_original_file_header_results:all,positive_whole_original_headers:all.length,concrete_field_refusals:refusals.length,complete_concrete_field_refusals:refusals,full_strict152_receive_executed:false,all152_original_payloads_received:false,actual_original_ELF_relocations_independently_counted:false,compiler_executed:false,native_executed:false,qualification:"HOLD"};
}