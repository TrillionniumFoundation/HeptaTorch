function verifyOriginal32FailureParts(plan, parts, helpers) {
 const need=(v,m)=>{if(!v)throw Error(m);};
 for(const [name,item] of Object.entries(helpers)){need(typeof item.whole_utf8==="string","whole helper "+name);}
 const B=eval("("+helpers.byteTools.whole_utf8+")")(),D=eval("("+helpers.decodeBase64.whole_utf8+")"),Z=eval("("+helpers.inflateZlibExact.whole_utf8+")"),V=eval("("+helpers.validateJSONBytes.whole_utf8+")"),U=eval("("+helpers.decodeUTF8.whole_utf8+")");
 for(const [name,item]of Object.entries(helpers))need(B.pin(item.whole_utf8).bytes===item.bytes&&B.sha256(item.whole_utf8)===item.sha256,"complete helper identity "+name);
 need(load("decodeUTF8")===helpers.decodeUTF8.whole_utf8,"validator complete UTF8 dependency");
 const r=plan.files[0];need(plan.files.length===1&&r.name==="COMPLETE_RESULT.json.zlib"&&r.bytes===3326509&&r.sha256==="be69cccddcf3cfd831bc38c5b0b9f1e21d389b9aa3ddf941bd9b779244ba29a4"&&r.decoded.bytes===5447230&&r.decoded.sha256==="279bef3fa5a589c16cf99ab088a33d3673301e7716c07dd7d9923b96c8108095","one exact actual failed result and whole REPORT bound");
 need(parts.length===7,"all seven compressed transport parts");const input=new Uint8Array(r.bytes),part_rows=[];let at=0,version=null;
 for(let i=0;i<parts.length;i++){const p=JSON.parse(parts[i]);need(p.schema==="r54.c8fd.original32-failure-complete-zlib-part.v1"&&p.index===i&&p.parts===7&&p.artifact.path===plan.root+"/"+r.name&&p.artifact.bytes===r.bytes&&p.artifact.sha256===r.sha256&&p.decoded.bytes===r.decoded.bytes&&p.decoded.sha256===r.decoded.sha256,"entire fixed artifact part declaration");
 if(version===null)version=p.version;need(p.version===version,"same immutable read version");
 const b=D(p.data_base64);need(p.part.offset===at&&p.part.bytes===Math.min(524288,r.bytes-at)&&b.length===p.part.bytes&&B.sha256(b)===p.part.sha256,"contiguous complete exact transport part");input.set(b,at);at+=b.length;part_rows.push(p.part);}
 need(at===r.bytes&&B.sha256(input)===r.sha256,"whole original compressed SHA256");
 const decoded=Z(input,r.decoded.bytes);need(decoded.length===r.decoded.bytes&&B.sha256(decoded)===r.decoded.sha256,"whole exact decoded SHA256 and bounded length");
 const json=V(decoded),whole_utf8=U(decoded);need(B.utf8(whole_utf8).length===decoded.length&&B.sha256(whole_utf8)===r.decoded.sha256,"whole original UTF8 roundtrip");
 return {verification:{schema:"r54.c8fd.original32-failure-strict-decode-actual.v1",job_id:plan.job_id,artifact:{path:plan.root+"/"+r.name,bytes:r.bytes,sha256:r.sha256},decoded:r.decoded,immutable_version:version,parts:part_rows,complete_zlib_extent:true,complete_Adler32:true,whole_compressed_SHA256:true,whole_decoded_SHA256:true,complete_UTF8_roundtrip:true,complete_JSON_byte_validation:json,actual_integer_lexemes_preserved:true,result_tree_JSON_parsed:false,model_or_binder_executed:false},whole_utf8};
}
